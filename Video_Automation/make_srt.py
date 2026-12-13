#!/usr/bin/env python3
"""من words.json لملف ترجمة SRT، مقسّم لسطرين بالكتير وبوقت مريح للقراية."""
import argparse
import json
import os
import sys

MAX_CHARS = 84        # سطرين × 42 حرف
MAX_CUE_SECONDS = 7.0
MAX_GAP = 0.7         # وقفة أطول من كده = مقطع جديد
MIN_CUE_SECONDS = 1.2


def stamp(seconds):
    if seconds < 0:
        seconds = 0
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def split_two_lines(text):
    if len(text) <= 42:
        return [text]
    words = text.split()
    if len(words) < 2:
        return [text]
    best = None
    for i in range(1, len(words)):
        left, right = " ".join(words[:i]), " ".join(words[i:])
        score = abs(len(left) - len(right))
        if best is None or score < best[0]:
            best = (score, left, right)
    return [best[1], best[2]]


def cues_from_words(words):
    cues = []
    current = []
    for word in words:
        text = word["word"].strip()
        if not text:
            continue
        if not current:
            current = [dict(word, word=text)]
            continue
        gap = word["start"] - current[-1]["end"]
        joined = " ".join(w["word"] for w in current) + " " + text
        too_long = len(joined) > MAX_CHARS
        too_slow = word["end"] - current[0]["start"] > MAX_CUE_SECONDS
        if gap > MAX_GAP or too_long or too_slow:
            cues.append(current)
            current = [dict(word, word=text)]
        else:
            current.append(dict(word, word=text))
    if current:
        cues.append(current)
    return cues


def main():
    parser = argparse.ArgumentParser(description="words.json -> subs.srt")
    parser.add_argument("words", help="ملف words.json من transcribe_ar.py")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    if not os.path.isfile(args.words):
        sys.exit("مفيش ملف بالاسم ده: %s" % args.words)

    with open(args.words, encoding="utf-8") as f:
        data = json.load(f)

    words = []
    for seg in data.get("segments", []):
        words.extend(seg.get("words") or [])

    if words:
        cues = cues_from_words(words)
    else:
        # مفيش توقيت كلمات: بنستخدم المقاطع نفسها
        cues = []
        for seg in data.get("segments", []):
            text = seg.get("text", "").strip()
            if text:
                cues.append([{"start": seg["start"], "end": seg["end"], "word": text}])

    if not cues:
        sys.exit("مفيش كلام في الملف ده")

    out = args.out or os.path.splitext(args.words)[0] + ".srt"
    lines = []
    for i, cue in enumerate(cues, 1):
        start = cue[0]["start"]
        end = cue[-1]["end"]
        if end - start < MIN_CUE_SECONDS:
            end = start + MIN_CUE_SECONDS
        text = " ".join(w["word"] for w in cue)
        parts = split_two_lines(text)
        lines.append(str(i))
        lines.append("%s --> %s" % (stamp(start), stamp(end)))
        lines.extend(parts)
        lines.append("")

    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("تم: %s (%d مقطع ترجمة)" % (out, len(cues)))


if __name__ == "__main__":
    main()
