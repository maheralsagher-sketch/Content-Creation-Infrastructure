# Audio: الصوت

الفولدر ده بيعمل تلات حاجات:

1. **التعليق الصوتي**: بيحوّل كلام كل مشهد لملف صوت عربي بـ **Piper** (GPL-3.0).
2. **تنضيف الصوت**: بيشيل الدوشة ويظبّط مستوى الصوت بـ **FFmpeg** (LGPL) و **DeepFilterNet** (MIT/Apache-2.0) لو حبيت.
3. **الكتابة والتوقيت**: بيكتب اللي في الصوت ويدّي توقيت كل كلمة بـ **faster-whisper** (MIT)، وده اللي بتتبني عليه الترجمة.

## التشغيل

```bash
# نزّل صوت عربي مرة واحدة
python3 -m piper_tts.download_voices ar_JO-kareem-medium --data-dir voices

# صوت لكل مشهد + ملف مجمّع
./Audio/tts_piper.sh work/ep01/script.json work/ep01/audio

# تنضيف الصوت
./Audio/clean_voice.sh work/ep01/audio/narration.wav work/ep01/audio/narration_clean.wav

# كتابة النص وتوقيته
python3 Audio/transcribe_ar.py work/ep01/audio/narration_clean.wav --out work/ep01/words.json
```

## الأصوات العربية المتاحة

| الصوت | الجودة | ملاحظة |
|---|---|---|
| `ar_JO-kareem-medium` | متوسطة | الأفضل المتاح حاليا، وبيشتغل على المعالج بسرعة معقولة |
| `ar_JO-kareem-low` | أقل | أسرع، مناسب للتجربة |

تشوف كل الأصوات: `python3 -m piper_tts.download_voices`

**قبل ما تستخدم أي صوت في قناة بتكسب منها**: راجع رخصة الصوت نفسه. محرّك Piper رخصته GPL-3.0، لكن كل صوت ليه رخصة مجموعة البيانات اللي اتدرب عليها، وصوت kareem مكتوب فيه "شوف اللينك".

## ليه مش بنستخدم Coqui أو Chatterbox

- **Coqui TTS**: رخصته MPL-2.0 وآخر تحديث أغسطس 2024.
- **Chatterbox**: كود MIT وصوته أحلى في العربية، بس المستودع محفوظ كأرشيف من غير دعم ولا تحديثات، فمش أساس نعتمد عليه.

## لو الصوت طلع بطيء أو سريع

عدّل `--sentence-silence` في `tts_piper.sh` (الوقفة بين الجمل). افتراضي 0.25 ثانية.
