#!/usr/bin/env bash
# بيركّب الصور على الصوت ويطلّع فيديو، وبيكتب الترجمة جوه الصورة لو موجودة.
#
# الاستخدام:
#   ./build_video.sh --images work/ep01/images --audio work/ep01/audio \
#                    --out work/ep01/episode.mp4 [--srt work/ep01/subs.srt] \
#                    [--music path.mp3] [--size 1920x1080] [--fps 30] [--no-zoom]
set -euo pipefail

IMAGES=""; AUDIO=""; OUT="work/episode.mp4"; SRT=""; MUSIC=""
SIZE="1920x1080"; FPS=30; ZOOM=1; FONT="${SUB_FONT:-Noto Naskh Arabic}"; FONTSIZE="${SUB_SIZE:-54}"

while [ $# -gt 0 ]; do
  case "$1" in
    --images) IMAGES="${2:-}"; shift 2 ;;
    --audio)  AUDIO="${2:-}"; shift 2 ;;
    --out)    OUT="${2:-}"; shift 2 ;;
    --srt)    SRT="${2:-}"; shift 2 ;;
    --music)  MUSIC="${2:-}"; shift 2 ;;
    --size)   SIZE="${2:-}"; shift 2 ;;
    --fps)    FPS="${2:-}"; shift 2 ;;
    --font)   FONT="${2:-}"; shift 2 ;;
    --no-zoom) ZOOM=0; shift ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "خيار مش معروف: $1" >&2; exit 1 ;;
  esac
done

[ -n "$IMAGES" ] && [ -n "$AUDIO" ] || { echo "لازم --images و --audio" >&2; exit 1; }
[ -d "$IMAGES" ] || { echo "مفيش فولدر صور: $IMAGES" >&2; exit 1; }
[ -d "$AUDIO" ]  || { echo "مفيش فولدر صوت: $AUDIO" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "FFmpeg مش متسطّب." >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ffprobe مش موجود (بييجي مع FFmpeg)." >&2; exit 1; }

W="${SIZE%x*}"; H="${SIZE#*x}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
CONCAT="$WORK/list.txt"; : > "$CONCAT"

find_image() {
  local n="$1" base
  base="$(printf "scene_%02d" "$n")"
  for ext in png jpg jpeg webp PNG JPG JPEG WEBP; do
    [ -f "$IMAGES/$base.$ext" ] && { echo "$IMAGES/$base.$ext"; return 0; }
  done
  return 1
}

count=0
for wav in "$AUDIO"/scene_*.wav; do
  [ -f "$wav" ] || continue
  name="$(basename "$wav" .wav)"
  n="${name#scene_}"
  img="$(find_image "$n")" || { echo "مفيش صورة للمشهد $n في $IMAGES" >&2; exit 1; }

  dur="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$wav")"
  frames="$(awk -v d="$dur" -v f="$FPS" 'BEGIN{printf "%d", int(d*f)+1}')"
  fade_out="$(awk -v d="$dur" 'BEGIN{s=d-0.4; if(s<0) s=0; printf "%.3f", s}')"

  if [ "$ZOOM" -eq 1 ]; then
    VF="scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},"
    VF="${VF}zoompan=z='min(1.0+0.0009*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${frames}:s=${W}x${H}:fps=${FPS},"
  else
    VF="scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},fps=${FPS},"
  fi
  VF="${VF}fade=t=in:st=0:d=0.4,fade=t=out:st=${fade_out}:d=0.4,setsar=1,format=yuv420p"

  seg="$WORK/seg_$(printf %03d "$count").mp4"
  ffmpeg -y -loglevel error -loop 1 -i "$img" -i "$wav" \
    -filter_complex "[0:v]${VF}[v]" -map "[v]" -map 1:a \
    -t "$dur" -r "$FPS" -c:v libx264 -preset veryfast -crf 20 \
    -c:a aac -b:a 192k -ar 48000 -ac 1 -shortest "$seg"
  printf "file '%s'\n" "$seg" >> "$CONCAT"
  printf "  مشهد %s: %.1f ثانية\n" "$n" "$dur"
  count=$((count+1))
done

[ "$count" -gt 0 ] || { echo "مفيش ملفات scene_*.wav في $AUDIO" >&2; exit 1; }

echo "بنركّب $count مشهد..."
ffmpeg -y -loglevel error -f concat -safe 0 -i "$CONCAT" -c copy "$WORK/joined.mp4"

FINAL="$WORK/final.mp4"
TOTAL="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$WORK/joined.mp4")"

if [ -n "$MUSIC" ] && [ -f "$MUSIC" ]; then
  echo "بنضيف الموسيقى..."
  duck="$(awk -v d="$TOTAL" 'BEGIN{s=d-3; if(s<0) s=0; printf "%.3f", s}')"
  ffmpeg -y -loglevel error -i "$WORK/joined.mp4" -stream_loop -1 -i "$MUSIC" \
    -filter_complex "[1:a]volume=0.08,afade=t=out:st=${duck}:d=3[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$FINAL"
else
  cp "$WORK/joined.mp4" "$FINAL"
fi

if [ -n "$SRT" ] && [ -f "$SRT" ]; then
  echo "بنكتب الترجمة جوه الصورة..."
  STYLE="FontName=${FONT},FontSize=${FONTSIZE},PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=60"
  ffmpeg -y -loglevel error -i "$FINAL" \
    -vf "subtitles=${SRT}:force_style='${STYLE}'" \
    -c:v libx264 -preset veryfast -crf 20 -c:a copy "$WORK/subbed.mp4"
  FINAL="$WORK/subbed.mp4"
elif [ -n "$SRT" ]; then
  echo "تنبيه: ملف الترجمة مش موجود: $SRT — بنكمل من غيره." >&2
fi

mkdir -p "$(dirname "$OUT")"
ffmpeg -y -loglevel error -i "$FINAL" -c copy -movflags +faststart "$OUT"

echo
echo "تم: $OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" | \
  awk '{printf "المدة: %.1f ثانية (%.1f دقيقة)\n", $1, $1/60}'
