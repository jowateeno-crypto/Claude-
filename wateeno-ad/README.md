# وتينو WATEENO — إعلان سينمائي تشويقي (9:16)

**الملف النهائي:** `out/wateeno-ad-1080x1920.mp4`. المقاس 1080×1920، 30 إطاراً في الثانية، المدة 82 ثانية، H.264 بجودة عالية، والصوت AAC بمعدل 320k وبمستوى ‎−14 LUFS.
**نسخة بلا صوت للمونتاج:** `out/wateeno-ad-silent.mp4`

هذه النسخة الرابعة (v4) بأسلوب تريلر سينمائي تشويقي. النسخة السابقة محفوظة في `out/ad.v3.html`.

الإعلان كله مبني بالكود. كل حركة وكل توقيت موجود في الكتلة `T` أعلى ملف `ad.html`، لذلك يكفي تعديل سطر واحد لتغيير توقيت أي مشهد ثم إعادة الرسم.

## تسلسل المشاهد (120 BPM، والتقطيع على الإيقاع)

| # | الوقت | المشهد |
|---|---|---|
| 0 | 0–9 | افتتاحية سوداء بنبض قلب وشظايا من شاشات التطبيق متفرقة: «تطبيق للتواصل... وآخر للبث... وثالث للألعاب... كل شيء متفرّق»، ثم «ماذا لو... اجتمع كل ذلك» فتنجذب الشظايا إلى نقطة وتنفجر ضوءاً، ثم «في مكان واحد؟» |
| 1 | 9–14.5 | «تعرّف على»، والشعار يظهر بإضاءة خلفية وأشعة ووميض أفقي، ثم «عالم كامل... بين يديك»، ثم الكاميرا تدخل في الأيقونة |
| 2 | 14.5–27 | بطاقة «01 تواصل وشارك»، ثم لقطة قريبة «شارك لحظاتك»، ثم الهاتف يدور («تصفّح · تفاعل · اكتشف»)، ثم الصفحة الشخصية «انشر كل ما تحب»، ثم صفوف الشخصيات تطفو وتستقر داخل شاشة البحث |
| 3 | 27–38 | بطاقة «02 البث المباشر»، ثم قائمة المنصات وشارة LIVE، ثم غرفة المتحدثين، ثم غرفة فيها لعبة، ثم عدّ تنازلي ٣-٢-١ |
| 4 | 38–52.5 | بطاقة «03 العب وتحدَّ» مع انفجار الإيقاع، ثم لودو، جاكارو، الكيرم، البلياردو، الشطرنج، أوه نو، المافيا، ثم مونتاج سريع |
| 5 | 52.5–58 | لوحات الصدارة تحت أضواء المسرح: «من يتصدر القمة؟» |
| 6 | 58–65.75 | بطاقة «04 مجتمع يجمعنا»، ثم ثلاثة هواتف: «دردشات · مجموعات · قنوات»، ثم التبديل بين المظهرين والدخول في القمر |
| 7 | 65.75–75 | غموض وتكتكة ساعة: «وهذا... ليس كل شيء»، ثم صف الخدمات من شاشة البحث، كل خدمة مع «قريباً»، ثم «قريباً» الكبيرة |
| 8 | 75–82 | الشعار يتكوّن من الضوء، ثم «وتينو... عالمك الاجتماعي في مكان واحد» و«اكتشفه الآن» |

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
python3 scripts/music4.py out/music.wav   # trailer score (music.py = the v3 score)
python3 scripts/cues.py
python3 scripts/mix.py sounds/cues.json out/sfx.wav --lib sounds/sfx-pack --events out/events.json --len 82
ffmpeg -i out/music.wav -i out/sfx.wav -filter_complex "[0]volume=-7dB[m];[1]volume=-4.5dB[s];[m][s]amix=inputs=2:normalize=0,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=14[a]" -map "[a]" out/final_mix.wav
ffmpeg -i out/wateeno-ad-silent.mp4 -i out/final_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k out/wateeno-ad-1080x1920.mp4
```

## المصادر والتراخيص

- **الشعار والواجهات والفيديوهات:** ملفات وتينو المرفقة كما هي. قُصّ شريط حالة الهاتف وشريط التنقل فقط، حتى لا تظهر إشعارات شخصية.
- **الخط:** Alexandria، برخصة SIL Open Font License (`fonts/OFL-alexandria.txt`).
- **المؤثرات الصوتية:** Ihsan Free SFX Pack، برخصة CC0 (`sounds/sfx-pack/CREDITS-CC0.md`).
- **الموسيقى:** مؤلفة أصلية بالكود في `scripts/music4.py`، بلا عينات وبلا رخص خارجية.
- **أسماء الألعاب:** مأخوذة حرفياً من تبويبات لوحة الصدارة داخل التطبيق.
- **الخدمات القادمة:** مأخوذة من صف الخدمات في شاشة البحث كما هو في التطبيق، وعلى كل خدمة شارتها «قريباً».
