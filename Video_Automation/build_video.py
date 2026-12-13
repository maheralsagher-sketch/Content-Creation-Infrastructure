#!/usr/bin/env python3
"""نسخة MoviePy: نفس التركيب بس بتحكّم أدق في الحركة والانتقالات.

بتعمل zoom بطيء لكل صورة، وتنعيم بين المشاهد، وبتاخد مدة كل مشهد من ملف الصوت.
الترجمة بتتحرق بعد كده بـ build_video.sh أو بأمر FFmpeg لوحده.
"""
import argparse
import json
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="تركيب الفيديو بـ MoviePy")
    parser.add_argument("--images", required=True)
    parser.add_argument("--audio", required=True)
    parser.add_argument("--out", default="work/episode.mp4")
    parser.add_argument("--size", default="1920x1080")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--zoom", type=float, default=0.06,
                        help="مقدار التقريب البطيء (0 يوقفها)")
    parser.add_argument("--crossfade", type=float, default=0.4)
    args = parser.parse_args()

    try:
        from moviepy import (AudioFileClip, CompositeVideoClip, ImageClip,
                             concatenate_videoclips, vfx)
    except ImportError:
        sys.exit("MoviePy مش متسطّب:\n  pip install moviepy")

    if not os.path.isdir(args.images) or not os.path.isdir(args.audio):
        sys.exit("تأكد من فولدرات الصور والصوت")

    width, height = (int(v) for v in args.size.lower().split("x"))
    wavs = sorted(f for f in os.listdir(args.audio)
                  if f.startswith("scene_") and f.endswith(".wav"))
    if not wavs:
        sys.exit("مفيش ملفات scene_*.wav في %s" % args.audio)

    clips = []
    for name in wavs:
        n = name[len("scene_"):-len(".wav")]
        image_path = None
        for ext in ("png", "jpg", "jpeg", "webp"):
            candidate = os.path.join(args.images, "scene_%s.%s" % (n, ext))
            if os.path.isfile(candidate):
                image_path = candidate
                break
        if not image_path:
            sys.exit("مفيش صورة للمشهد %s" % n)

        audio = AudioFileClip(os.path.join(args.audio, name))
        clip = ImageClip(image_path).with_duration(audio.duration)
        clip = clip.resized(height=height)
        if clip.w < width:
            clip = clip.resized(width=width)
        clip = clip.cropped(x_center=clip.w / 2, y_center=clip.h / 2,
                            width=width, height=height)
        if args.zoom > 0:
            clip = clip.resized(lambda t: 1 + args.zoom * (t / max(audio.duration, 0.1)))
            clip = clip.cropped(x_center=clip.w / 2, y_center=clip.h / 2,
                                width=width, height=height)
        clip = clip.with_audio(audio).with_fps(args.fps)
        clips.append(clip)
        print("  مشهد %s: %.1f ثانية" % (n, audio.duration))

    final = concatenate_videoclips(clips, method="compose",
                                   padding=-args.crossfade)
    final = final.with_effects([vfx.CrossFadeIn(args.crossfade)])
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    final.write_videofile(args.out, codec="libx264", audio_codec="aac",
                          preset="medium", threads=4)
    print("تم: %s" % args.out)


if __name__ == "__main__":
    main()
