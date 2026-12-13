#!/usr/bin/env python3
"""صورة لكل مشهد من script.json، باستخدام diffusers.

بيستخدم نفس الـ seed لكل حلقة عشان تقدر تعيد نفس النتيجة.
"""
import argparse
import json
import os
import sys

STYLE = ("children's storybook illustration, soft warm colors, gentle lighting, "
         "flat vector style with subtle texture, wide composition, "
         "no text, no letters, no watermark")
NEGATIVE = ("text, letters, words, watermark, signature, logo, scary, dark horror, "
            "realistic photo, deformed faces, extra fingers, low quality, blurry")


def main():
    parser = argparse.ArgumentParser(description="توليد صور المشاهد")
    parser.add_argument("script", help="ملف script.json")
    parser.add_argument("--out", default="work/images")
    parser.add_argument("--model", default="stabilityai/stable-diffusion-xl-base-1.0")
    parser.add_argument("--style", default=STYLE)
    parser.add_argument("--negative", default=NEGATIVE)
    parser.add_argument("--width", type=int, default=1344)
    parser.add_argument("--height", type=int, default=768)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--guidance", type=float, default=6.0)
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--device", default=None, help="cpu أو cuda، افتراضي تلقائي")
    parser.add_argument("--only", type=int, default=0, help="اعمل مشهد واحد بس برقمه")
    args = parser.parse_args()

    if not os.path.isfile(args.script):
        sys.exit("مفيش ملف بالاسم ده: %s" % args.script)

    try:
        import torch
        from diffusers import AutoPipelineForText2Image
    except ImportError:
        sys.exit("المكتبات مش متسطّبة:\n"
                 "  pip install torch diffusers transformers accelerate pillow")

    with open(args.script, encoding="utf-8") as f:
        data = json.load(f)
    scenes = data.get("scenes", [])
    if not scenes:
        sys.exit("مفيش مشاهد في %s" % args.script)

    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    dtype = torch.float16 if device == "cuda" else torch.float32
    print("بنحمّل %s على %s... أول مرة بتنزل من الإنترنت." % (args.model, device))
    pipe = AutoPipelineForText2Image.from_pretrained(args.model, torch_dtype=dtype)
    pipe = pipe.to(device)
    if device == "cuda":
        pipe.enable_attention_slicing()

    os.makedirs(args.out, exist_ok=True)
    made = 0
    for scene in scenes:
        n = scene["n"]
        if args.only and n != args.only:
            continue
        visual = (scene.get("visual") or "").strip()
        if not visual:
            print("مشهد %s من غير وصف صورة، بنعديه." % n, file=sys.stderr)
            continue
        prompt = "%s, %s" % (visual, args.style)
        generator = torch.Generator(device="cpu").manual_seed(args.seed + n)
        print("مشهد %s: %s" % (n, visual[:70]))
        image = pipe(
            prompt=prompt,
            negative_prompt=args.negative,
            width=args.width,
            height=args.height,
            num_inference_steps=args.steps,
            guidance_scale=args.guidance,
            generator=generator,
        ).images[0]
        path = os.path.join(args.out, "scene_%02d.png" % n)
        image.save(path)
        made += 1
        print("  اتحفظ: %s" % path)

    print()
    print("تم %d صورة في %s" % (made, args.out))


if __name__ == "__main__":
    main()
