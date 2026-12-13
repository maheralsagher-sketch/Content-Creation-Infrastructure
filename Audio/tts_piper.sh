#!/usr/bin/env bash
# من script.json لملف صوت لكل مشهد + ملف واحد مجمّع.
# الاستخدام: ./tts_piper.sh work/ep01/script.json work/ep01/audio [voice]
set -euo pipefail

SCRIPT_JSON="${1:-}"
OUTDIR="${2:-work/audio}"
VOICE="${3:-${PIPER_VOICE:-ar_JO-kareem-medium}}"
DATA_DIR="${PIPER_DATA_DIR:-voices}"
SILENCE="${PIPER_SILENCE:-0.25}"

if [ -z "$SCRIPT_JSON" ] || [ ! -f "$SCRIPT_JSON" ]; then
  echo "الاستخدام: $0 <script.json> [فولدر المخرجات] [الصوت]" >&2
  echo "مثال: $0 work/ep01/script.json work/ep01/audio ar_JO-kareem-medium" >&2
  exit 1
fi

if ! python3 -c "import piper_tts" >/dev/null 2>&1; then
  echo "Piper مش متسطّب. سطّبه الأول:" >&2
  echo "  pip install piper-tts" >&2
  echo "  python3 -m piper_tts.download_voices $VOICE --data-dir $DATA_DIR" >&2
  exit 2
fi

mkdir -p "$OUTDIR"

# بنقرأ المشاهد من الـ JSON بمكتبة بايثون القياسية، عشان مفيش اعتماد على jq
mapfile -t LINES < <(python3 - "$SCRIPT_JSON" <<'PY'
import json, sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
for i, scene in enumerate(data["scenes"], 1):
    text = " ".join(scene["narration"].split())
    print("%d\t%s" % (i, text))
PY
)

if [ "${#LINES[@]}" -eq 0 ]; then
  echo "مفيش مشاهد في $SCRIPT_JSON" >&2
  exit 1
fi

LIST="$OUTDIR/_concat.txt"
: > "$LIST"
count=0

for line in "${LINES[@]}"; do
  n="${line%%$'\t'*}"
  text="${line#*$'\t'}"
  [ -z "$text" ] && continue
  out=$(printf "%s/scene_%02d.wav" "$OUTDIR" "$n")
  printf "  مشهد %s ... " "$n"
  python3 -m piper_tts -m "$VOICE" --data-dir "$DATA_DIR" \
    --sentence-silence "$SILENCE" -f "$out" -- "$text" >/dev/null
  printf "تم (%s)\n" "$(basename "$out")"
  printf "file '%s'\n" "$(basename "$out")" >> "$LIST"
  count=$((count+1))
done

if [ "$count" -eq 0 ]; then
  echo "مفيش كلام في المشاهد." >&2
  exit 1
fi

# دمج كل المشاهد في ملف واحد، بمعدل 48 كيلو عشان يبقى جاهز للفيديو
( cd "$OUTDIR" && ffmpeg -y -loglevel error -f concat -safe 0 -i _concat.txt \
    -ar 48000 -ac 1 -c:a pcm_s16le narration.wav )
rm -f "$LIST"

echo
echo "تم: $count ملف صوت في $OUTDIR"
echo "الملف المجمّع: $OUTDIR/narration.wav"
