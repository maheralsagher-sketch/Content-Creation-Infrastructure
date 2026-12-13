#!/usr/bin/env bash
# تنضيف الصوت: قطع الهدير الواطي، تقليل الدوشة، وتظبيط مستوى الصوت.
# الاستخدام: ./clean_voice.sh in.wav out.wav [--dfn]
set -euo pipefail

IN="${1:-}"; OUT="${2:-}"; USE_DFN=0
for arg in "$@"; do [ "$arg" = "--dfn" ] && USE_DFN=1; done

if [ -z "$IN" ] || [ -z "$OUT" ]; then
  echo "الاستخدام: $0 in.wav out.wav [--dfn]" >&2
  exit 1
fi
[ -f "$IN" ] || { echo "مفيش ملف بالاسم ده: $IN" >&2; exit 1; }

TMP="${OUT%.wav}_dfn.wav"
SRC="$IN"

if [ "$USE_DFN" -eq 1 ]; then
  if command -v deepFilter >/dev/null 2>&1; then
    echo "بنشيل الدوشة بـ DeepFilterNet..."
    deepFilter "$IN" -o "$(dirname "$TMP")" >/dev/null
    DFN_OUT="$(dirname "$TMP")/$(basename "${IN%.wav}_DeepFilterNet3.wav")"
    if [ -f "$DFN_OUT" ]; then SRC="$DFN_OUT"; else echo "DeepFilterNet مطلعش ملف، مكمل من غيره." >&2; fi
  else
    echo "deepFilter مش متسطّب، مكمل بـ FFmpeg لوحده." >&2
  fi
fi

ffmpeg -y -loglevel error -i "$SRC" \
  -af "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11" \
  -ar 48000 -ac 1 -c:a pcm_s16le "$OUT"

rm -f "$TMP" "$(dirname "$TMP")/$(basename "${IN%.wav}_DeepFilterNet3.wav")" 2>/dev/null || true
echo "تم: $OUT"
