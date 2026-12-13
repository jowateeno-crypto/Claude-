# Wateeno — علّق بصوتك أو بموسيقى

فيديو موشن جرافيك (19.5 ث، 1080×1920) يشرح ميزة التعليق الصوتي والتعليق بالموسيقى في تطبيق وتينو:

1. فتح التعليقات (القائمة تطلع من تحت)
2. تعليق صوتي بالمايك (حتى 30 ثانية)
3. تعليق بموسيقى من الألبوم: قص المقطع واختيار تصميم البطاقة (آيرس / فقاعة / موجة صوتية)
4. التفاعل بالإيموجي على بطاقة الموسيقى فقط، وليس على التعليق النصي أو الصوتي

الفيديو: [`wateeno-voice-comments.mp4`](./wateeno-voice-comments.mp4)

## إعادة الريندر

```bash
cd project
npm i remotion@4 @remotion/cli@4 react@18 react-dom@18
python3 synth-audio.py public/audio.wav   # optional: regenerate the soundtrack
npx remotion render src/index.ts Main out/wateeno-voice-comments.mp4
```
