# وتينو WATEENO — إعلان سينمائي تشويقي (9:16)

**الملف النهائي:** `out/wateeno-ad-1080x1920.mp4`. المقاس 1080×1920، 30 إطاراً في الثانية، المدة 88 ثانية، H.264 بجودة عالية، والصوت AAC بمعدل 320k وبمستوى ‎−14 LUFS.
**نسخة بلا صوت للمونتاج:** `out/wateeno-ad-silent.mp4`

الإعلان كله مبني بالكود. كل حركة وكل توقيت موجود في الكتلة `T` أعلى ملف `ad.html`، لذلك يكفي تعديل سطر واحد لتغيير توقيت أي مشهد ثم إعادة الرسم.

## تسلسل المشاهد (120 BPM، والتقطيع على الإيقاع)

| # | الوقت | المشهد |
|---|---|---|
| 0 | 0–4.5 | كلام ترويجي بلا شعار: «تواصل · شارك · العب · نافس»، ثم «كل ما تحبه... في مكان واحد» |
| 1 | 4.75–11.75 | «تعرّف على»، ثم خط ضوء يرسم الأيقونة، ثم الشعار و«عالم واحد... تجارب بلا حدود» |
| 2 | 11.75–30 | التصفح والاستكشاف («تصفّح · تفاعل · اكتشف»)، ثم مقطع الصفحة الشخصية «صفحتك... بأسلوبك»، ثم الصفحة الشخصية «انشر كل ما تحب»، ثم البحث «ابحث عن أصدقائك... وتابع من تحب» وقائمة الشخصيات تظهر صفاً صفاً، ثم دائرة LIVE |
| 3 | 29–40 | قائمة المنصات كاملة بلا قص، ثم ضغطة «انضمام»، ثم غرفة المتحدثين، ثم غرفة فيها لعبة، ثم زر الألعاب |
| 4 | 40–55 | لودو، جاكارو، الكيرم، البلياردو، الشطرنج، أوه نو، المافيا، ثم مونتاج سريع |
| 5 | 55–61 | لوحات الصدارة |
| 6 | 61–69 | المحادثات والمجموعات والقنوات، ثم التبديل بين المظهرين |
| 7 | 69–80 | صف الخدمات من شاشة البحث كما هو في التطبيق: كل خدمة تُضاء بدورها مع اسمها و«قريباً»، ثم «وتينو... والمزيد قادم» و«قريباً» |
| 8 | 80–88 | الأيقونة على الهاتف، ثم الشعار، ثم «اكتشفه الآن» |

## إعادة البناء

```bash
# 1) استخراج إطارات الفيديوهات المصدرية (مرة واحدة)
for v in 1 2 3 4; do mkdir -p frames/v$v; done
ffmpeg -i assets/video/v1-*.mp4 -vf fps=30 -q:v 3 -start_number 0 frames/v1/%05d.jpg
ffmpeg -i assets/video/v2-*.mp4 -vf fps=30,scale=720:-2 -q:v 3 -start_number 0 frames/v2/%05d.jpg
ffmpeg -i assets/video/v3-*.mp4 -vf fps=30,scale=720:-2 -q:v 3 -start_number 0 frames/v3/%05d.jpg
ffmpeg -i assets/video/v4-*.mp4 -vf fps=30 -q:v 3 -start_number 0 frames/v4/%05d.jpg
# 2) رسم الإطارات (متوازٍ، ويمكن استئنافه إن توقف)
node scripts/render_frames.mjs ad.html out/frames 30 3
ffmpeg -framerate 30 -i out/frames/%05d.jpg -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p out/wateeno-ad-silent.mp4
# 3) الصوت: الموسيقى مؤلفة بالكود، والمؤثرات موضوعة على أحداث الصفحة نفسها
node scripts/word_events.mjs ad.html out/events.json out/words.json   # scene events + one event per word (each word gets a sound)
python3 scripts/music.py out/music.wav
python3 scripts/cues.py
python3 scripts/mix.py sounds/cues.json out/sfx.wav --lib sounds/sfx-pack --events out/events.json --len 88
ffmpeg -i out/music.wav -i out/sfx.wav -filter_complex "[0]volume=-7dB[m];[1]volume=0dB[s];[m][s]amix=inputs=2:normalize=0,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=14[a]" -map "[a]" out/final_mix.wav
ffmpeg -i out/wateeno-ad-silent.mp4 -i out/final_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k out/wateeno-ad-1080x1920.mp4
```

## المصادر والتراخيص

- **الشعار والواجهات والفيديوهات:** ملفات وتينو المرفقة كما هي. قُصّ شريط حالة الهاتف وشريط التنقل فقط، حتى لا تظهر إشعارات شخصية.
- **الخط:** Alexandria، برخصة SIL Open Font License (`fonts/OFL-alexandria.txt`).
- **المؤثرات الصوتية:** Ihsan Free SFX Pack، برخصة CC0 (`sounds/sfx-pack/CREDITS-CC0.md`).
- **الموسيقى:** مؤلفة أصلية بالكود في `scripts/music.py`، بلا عينات وبلا رخص خارجية.
- **أسماء الألعاب:** مأخوذة حرفياً من تبويبات لوحة الصدارة داخل التطبيق.
- **الخدمات القادمة:** مأخوذة من صف الخدمات في شاشة البحث كما هو في التطبيق، وعلى كل خدمة شارتها «قريباً».
