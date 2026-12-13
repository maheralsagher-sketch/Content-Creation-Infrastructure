# وركفلو: شورت عمودي من حلقة موجودة

بناخد أحسن 30-45 ثانية من الحلقة ونطلعها 9:16.

## 1. اختار المقطع

افتح `work/ep01/subs.srt` وشوف التوقيت. اختار مقطع بيبدأ وينتهي في نص جملة مفهومة.

## 2. قص

```bash
ffmpeg -y -i work/ep01/episode.mp4 -ss 00:00:12 -to 00:00:48 \
  -c:v libx264 -preset veryfast -crf 20 -c:a aac work/ep01/short_raw.mp4
```

## 3. حوّله عمودي 9:16

الطريقة دي بتحط الصورة الأصلية في النص بخلفية مموّهة، وده أنضف من القص اللي بيقطع الصورة.

```bash
ffmpeg -y -i work/ep01/short_raw.mp4 \
  -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" \
  -c:v libx264 -preset veryfast -crf 20 -c:a copy work/ep01/short_vertical.mp4
```

## 4. الترجمة للشورت

الترجمة الكبيرة في النص أحسن للمشاهدة من الموبايل:

```bash
ffmpeg -y -i work/ep01/short_vertical.mp4 \
  -vf "subtitles=work/ep01/subs.srt:force_style='FontName=Noto Naskh Arabic,FontSize=64,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2,MarginV=200'" \
  -c:v libx264 -preset veryfast -crf 20 -c:a copy work/ep01/short_final.mp4
```

## ملاحظة

التوقيت في ملف الترجمة بيبدأ من أول الحلقة، مش من أول الشورت. فلو الشورت بيبدأ عند الدقيقة 12 ثانية، الترجمة هتبقى متأخرة. الحل: اعمل ملف ترجمة للشورت لوحده من الصوت المقصوص:

```bash
python3 Audio/transcribe_ar.py work/ep01/short_raw.mp4 --out work/ep01/short_words.json
python3 Video_Automation/make_srt.py work/ep01/short_words.json
```
