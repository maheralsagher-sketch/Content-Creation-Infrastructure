#!/usr/bin/env bash
# الحلقة كاملة بأمر واحد: فكرة -> سكريبت -> صوت -> صور -> ترجمة -> فيديو.
#
# الاستخدام: ./pipeline.sh "فكرة الحلقة" [اسم المشروع] [عدد المشاهد]
set -euo pipefail

IDEA="${1:-}"; PROJECT="${2:-work/episode}"; SCENES="${3:-8}"
[ -n "$IDEA" ] || { echo "الاستخدام: $0 \"فكرة الحلقة\" [اسم المشروع] [عدد المشاهد]" >&2; exit 1; }

step() { printf "\n=== %s ===\n" "$1"; }

step "1/5 السكريبت"
python3 Scripts/write_story.py "$IDEA" --scenes "$SCENES" --out "$PROJECT"

step "2/5 الصوت"
./Audio/tts_piper.sh "$PROJECT/script.json" "$PROJECT/audio"
./Audio/clean_voice.sh "$PROJECT/audio/narration.wav" "$PROJECT/audio/narration_clean.wav"

step "3/5 الصور"
python3 Visuals/generate_images.py "$PROJECT/script.json" --out "$PROJECT/images"

step "4/5 الترجمة"
python3 Audio/transcribe_ar.py "$PROJECT/audio/narration_clean.wav" --out "$PROJECT/words.json"
python3 Video_Automation/make_srt.py "$PROJECT/words.json"

step "5/5 الفيديو"
./Video_Automation/build_video.sh \
  --images "$PROJECT/images" \
  --audio "$PROJECT/audio" \
  --srt "$PROJECT/subs.srt" \
  --out "$PROJECT/episode.mp4"

printf "\nخلصت. الفيديو: %s/episode.mp4\n" "$PROJECT"
echo "راجعه قبل الرفع. الرفع بيتم من حسابك بإيدك."
