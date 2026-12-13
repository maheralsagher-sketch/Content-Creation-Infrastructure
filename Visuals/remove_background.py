#!/usr/bin/env python3
"""يشيل خلفية صور المشاهد ويحفظها PNG شفافة، باستخدام rembg."""
import argparse
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="شيل خلفية الصور")
    parser.add_argument("folder", help="فولدر الصور")
    parser.add_argument("--out", default=None, help="فولدر المخرجات")
    parser.add_argument("--model", default="u2net", help="u2net أو isnet-general-use")
    args = parser.parse_args()

    if not os.path.isdir(args.folder):
        sys.exit("مفيش فولدر بالاسم ده: %s" % args.folder)

    try:
        from rembg import remove, new_session
        from PIL import Image
    except ImportError:
        sys.exit("المكتبات مش متسطّبة:\n  pip install rembg onnxruntime pillow")

    out = args.out or (args.folder.rstrip("/") + "_nobg")
    os.makedirs(out, exist_ok=True)
    session = new_session(args.model)

    files = sorted(f for f in os.listdir(args.folder)
                   if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
    if not files:
        sys.exit("مفيش صور في %s" % args.folder)

    for name in files:
        src = os.path.join(args.folder, name)
        dst = os.path.join(out, os.path.splitext(name)[0] + ".png")
        with Image.open(src) as img:
            result = remove(img, session=session)
            result.save(dst)
        print("  %s -> %s" % (name, dst))

    print()
    print("تم %d صورة في %s" % (len(files), out))


if __name__ == "__main__":
    main()
