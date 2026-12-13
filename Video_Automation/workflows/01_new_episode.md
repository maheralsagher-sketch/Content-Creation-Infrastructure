# وركفلو: حلقة جديدة من الصفر

الخطوات دي بتتعمل بالترتيب. كل خطوة بتطلع ملف بياكله اللي بعده.

## قبل ما تبدأ

- Ollama شغال: `ollama serve`
- الموديل موجود: `ollama pull qwen2.5:7b`
- الصوت العربي متحمّل: `python3 -m piper_tts.download_voices ar_JO-kareem-medium --data-dir voices`
- المكتبات: `pip install piper-tts faster-whisper`

## الخطوات

### 1. الفكرة
سطر واحد. مثال: "قصة أرنب صغير خايف من الضلمة وبيتعلم إن الضلمة مش وحشة".

### 2. السكريبت

```bash
python3 Scripts/write_story.py "قصة أرنب صغير خايف من الضلمة" \
  --scenes 8 --age 5 --out work/ep01
```

بيطلع `work/ep01/script.json`. **اقرأه قبل ما تكمل.** عدّل الكلام بإيدك لو مش عاجبك، السكريبت بيكمل من الملف ده زي ما هو.

### 3. الصوت

```bash
./Audio/tts_piper.sh work/ep01/script.json work/ep01/audio
./Audio/clean_voice.sh work/ep01/audio/narration.wav work/ep01/audio/narration_clean.wav
```

**اسمع الملف المجمّع** قبل ما تكمل. لو فيه مشهد كلامه مقطوع أو غلط، عدّله في `script.json` وأعد الخطوة.

### 4. الصور

```bash
python3 Visuals/generate_images.py work/ep01/script.json --out work/ep01/images
```

شوف الصور. اللي مش عاجبك، غيّر وصفه في `script.json` وأعد المشهد لوحده:

```bash
python3 Visuals/generate_images.py work/ep01/script.json --out work/ep01/images --only 3
```

### 5. الترجمة

```bash
python3 Audio/transcribe_ar.py work/ep01/audio/narration_clean.wav --out work/ep01/words.json
python3 Video_Automation/make_srt.py work/ep01/words.json
```

افتح `work/ep01/subs.srt` وشوف الكلام. لو الترجمة فيها غلط، صححها بإيدك في الملف ده، هي اللي هتتحرق على الفيديو.

### 6. الفيديو

```bash
./Video_Automation/build_video.sh \
  --images work/ep01/images \
  --audio work/ep01/audio \
  --srt work/ep01/subs.srt \
  --out work/ep01/episode.mp4
```

### 7. المراجعة
اتفرج على الفيديو كامل قبل الرفع. راجع تلات حاجات: الترجمة متطابقة مع الكلام، الصور مش فيها حاجة غريبة، والصوت واضح.

### 8. الرفع
من حسابك بإيدك. المستودع ده مبيدخلش على يوتيوب ولا بيعمل رفع لوحده.

## لو عايز تعيد الخطوات كلها بأمر واحد

```bash
./pipeline.sh "قصة أرنب صغير خايف من الضلمة" ep01
```
