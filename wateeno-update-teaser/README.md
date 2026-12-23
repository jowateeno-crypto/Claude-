# Wateeno — تيزر التحديث الجديد

فيديو موشن جرافيك تشويقي (15 ث، 1080×1920، 60fps): قريبًا ← تحديث ← جديد ← تغييرات ← مميزة ← ألعاب ← جديدة ← مفاجآت ← حلوة ← الشعار.

الفيديو: [`wateeno-teaser.mp4`](./wateeno-teaser.mp4)

- `project/anim.js`: المشاهد (canvas 2D، كل إطار دالة في الزمن)
- `project/shape.py`: يحوّل الكلمات إلى مسارات حروف (`glyphs.json`) ليكون التمديد بالكشيدة
- `project/audio.py`: الموسيقى (مولّدة بالكود) والمكساج. ملفات المؤثرات من Epidemic Sound غير مرفقة لأنها مرخّصة؛ يتوقعها السكربت في `sfx/*.npy`
- `project/r.js`: `node r.js fr 6 range 0 1` يصدّر الإطارات، ثم تُجمع مع الصوت بـ ffmpeg

المتطلبات: `npm i playwright @fontsource/alexandria @fontsource/lalezar @fontsource/cairo @fontsource/rubik` و `pip install numpy scipy uharfbuzz fonttools brotli`
