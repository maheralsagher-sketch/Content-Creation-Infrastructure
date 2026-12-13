#!/usr/bin/env python3
"""يكتب اللي في ملف الصوت ويدّي توقيت كل كلمة، باستخدام faster-whisper.

المخرجات: JSON فيه المقاطع والكلمات بتوقيتها، وده اللي الترجمة بتتبني عليه.
"""
import argparse
import json
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="تحويل الصوت لنص بتوقيت")
    parser.add_argument("audio", help="ملف الصوت (wav أو mp3 أو mp4)")
    parser.add_argument("--out", default="work/words.json")
    parser.add_argument("--model", default="large-v3",
                        help="large-v3 أدق، medium أسرع")
    parser.add_argument("--language", default="ar")
    parser.add_argument("--device", default="cpu", help="cpu أو cuda")
    parser.add_argument("--compute-type", default="int8",
                        help="int8 على المعالج، float16 على الكارت")
    args = parser.parse_args()

    if not os.path.isfile(args.audio):
        sys.exit("مفيش ملف بالاسم ده: %s" % args.audio)

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper مش متسطّب:\n  pip install faster-whisper")

    print("بنحمّل موديل %s (%s)... أول مرة بتنزل من الإنترنت." % (args.model, args.device))
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)

    print("بنسمع الصوت...")
    segments, info = model.transcribe(
        args.audio,
        language=args.language,
        word_timestamps=True,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 300},
        beam_size=5,
    )

    out = {
        "audio": args.audio,
        "language": info.language,
        "duration": info.duration,
        "segments": [],
    }
    words_total = 0
    for seg in segments:
        words = []
        for word in (seg.words or []):
            words.append({
                "start": round(word.start, 3),
                "end": round(word.end, 3),
                "word": word.word,
            })
        words_total += len(words)
        out["segments"].append({
            "start": round(seg.start, 3),
            "end": round(seg.end, 3),
            "text": seg.text.strip(),
            "words": words,
        })
        print("  [%6.2f - %6.2f] %s" % (seg.start, seg.end, seg.text.strip()))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print()
    print("%d مقطع، %d كلمة" % (len(out["segments"]), words_total))
    print("اتحفظ في: %s" % args.out)


if __name__ == "__main__":
    main()
