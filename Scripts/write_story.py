#!/usr/bin/env python3
"""من فكرة لسكريبت حلقة، باستخدام Ollama المحلي.

بيطلع script.json فيه المشاهد، و narration.txt فيه الكلام بس.
مش محتاج إنترنت ومش محتاج أي مفتاح.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "prompts", "story_ar.md")


def build_prompt(idea, age, scenes, moral):
    with open(TEMPLATE, encoding="utf-8") as f:
        prompt = f.read()
    for key, value in {
        "{{IDEA}}": idea,
        "{{AGE}}": str(age),
        "{{SCENES}}": str(scenes),
        "{{MORAL}}": moral,
    }.items():
        prompt = prompt.replace(key, value)
    return prompt


def call_ollama(url, model, prompt, timeout):
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.8, "num_ctx": 8192},
    }).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8")).get("response", "")
    except urllib.error.URLError as exc:
        sys.exit(
            "مش قادر أوصل لـ Ollama على %s.\n"
            "شغّله الأول في تيرمنال تاني:  ollama serve\n"
            "وتأكد إن الموديل موجود:  ollama pull %s\n"
            "التفاصيل: %s" % (url, model, exc)
        )


def extract_json(text):
    """الموديل أحيانا بيلف الـ JSON بكلام. بنطلع أول قوسين متوازنين."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    for i, ch in enumerate(text[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None


def validate(data, want_scenes):
    if not isinstance(data, dict):
        return None, "الرد مش JSON على شكل object"
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        return None, "مفيش قايمة scenes في الرد"
    clean = []
    for i, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            continue
        narration = str(scene.get("narration", "")).strip()
        visual = str(scene.get("visual", "")).strip()
        if not narration:
            continue
        clean.append({"n": len(clean) + 1, "narration": narration, "visual": visual})
    if not clean:
        return None, "كل المشاهد فاضية"
    if len(clean) != want_scenes:
        print("تنبيه: طلبت %d مشهد والموديل رجّع %d. ماشي باللي رجع."
              % (want_scenes, len(clean)), file=sys.stderr)
    return {"title": str(data.get("title", "")).strip(), "scenes": clean}, None


def main():
    parser = argparse.ArgumentParser(description="فكرة -> سكريبت حلقة")
    parser.add_argument("idea", help="الفكرة في سطر واحد")
    parser.add_argument("--scenes", type=int, default=8, help="عدد المشاهد")
    parser.add_argument("--age", type=int, default=5, help="سن الطفل")
    parser.add_argument("--moral", default="من غير وعظ مباشر", help="الدرس")
    parser.add_argument("--model", default="qwen2.5:7b")
    parser.add_argument("--url", default="http://127.0.0.1:11434/api/generate")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--out", default="work/episode", help="فولدر المخرجات")
    args = parser.parse_args()

    prompt = build_prompt(args.idea, args.age, args.scenes, args.moral)
    print("بنسأل %s... (ممكن ياخد دقيقة أو دقيقتين)" % args.model)
    raw = call_ollama(args.url, args.model, prompt, args.timeout)

    data, error = validate(extract_json(raw), args.scenes)
    if error:
        sys.exit("الموديل مرجّعش سكريبت سليم: %s\nجرّب تاني، أو قلل --scenes." % error)

    os.makedirs(args.out, exist_ok=True)
    script_path = os.path.join(args.out, "script.json")
    with open(script_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    narration_path = os.path.join(args.out, "narration.txt")
    with open(narration_path, "w", encoding="utf-8") as f:
        for scene in data["scenes"]:
            f.write(scene["narration"].replace("\n", " ") + "\n")

    print("العنوان: %s" % (data["title"] or "(من غير عنوان)"))
    print("%d مشهد" % len(data["scenes"]))
    print("اتحفظ في: %s" % script_path)
    print("الكلام في: %s" % narration_path)


if __name__ == "__main__":
    main()
