# Wateeno — تيزر التحديث الجديد

فيديو موشن جرافيك تشويقي (15 ث، 1080×1920، 60fps): قريبًا ← تحديث ← جديد ← تغييرات ← مميزة ← ألعاب ← جديدة ← مفاجآت ← حلوة ← الشعار.

الفيديو: [`wateeno-teaser.mp4`](./wateeno-teaser.mp4)

- `project/anim.js`: المشاهد (canvas 2D، كل إطار دالة في الزمن)
- `project/shape.py`: يحوّل الكلمات إلى مسارات حروف (`glyphs.json`) ليكون التمديد بالكشيدة
- `project/audio.py`: الموسيقى (مولّدة بالكود) والمكساج. ملفات المؤثرات من Epidemic Sound غير مرفقة لأنها مرخّصة؛ يتوقعها السكربت في `sfx/*.npy`
- `project/r.js`: `node r.js fr 6 range 0 1` يصدّر الإطارات، ثم تُجمع مع الصوت بـ ffmpeg

المتطلبات: `npm i playwright @fontsource/alexandria @fontsource/lalezar @fontsource/cairo @fontsource/rubik` و `pip install numpy scipy uharfbuzz fonttools brotli`

## النسخة الثانية (v2)

الفيديو: [`wateeno-teaser-v2.mp4`](./wateeno-teaser-v2.mp4) (20 ث). مثلث الشعار يسحب خيطًا من كلمة إلى كلمة والكاميرا تتبعه، وينتهي برسم إطار الشعار.

- الخط: IBM Plex Sans Arabic
- المؤثرات: Ihsan Free SFX Pack (CC0) فقط؛ فك الحزمة داخل `project-v2/pack` ثم شغّل `python3 load-sfx.py` ثم `python3 audio.py`
- الصورة: `npm i playwright @fontsource/ibm-plex-sans-arabic` ثم `node r.js fr 8 range 0 1`
- تغيير الجمل: عدّل `shape.py` وشغّله

## النسخة الثالثة (v3): واقعية ثلاثية الأبعاد

الفيديو: [`wateeno-teaser-v3.mp4`](./wateeno-teaser-v3.mp4) (18.75 ث، 24 إطارًا). مشاهد Blender/Cycles، والملفات في `project-v3/`.

- المشاهد والإضاءة والتوقيت: `shots.py`. الرندر: بيئة Python 3.11 باسم `bv` فيها `bpy==4.5.18`، ثم `bash all.sh` (نحو ساعة ونصف على 4 أنوية)
- الجمل الصغيرة: `sub.js`. التلوين والمونتاج: `python3 comp.py out.mp4`
- الموسيقى: `audio.py` (يحتاج المؤثرات المفكوكة في `project-v2/sfx2`)، والناتج الجاهز `mix.wav`
