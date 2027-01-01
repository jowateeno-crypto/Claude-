# وتينو — تهنئة العام الجديد 2027

فيديو موشن جرافيك ثلاثي الأبعاد (26 ث، 1080×1920، 30fps) بعبارات تهنئة إدارة تطبيق Wateeno:

1. **2027** مباشرة — تهنئة بمناسبة حلول العام الجديد
2. حرف W من أيقونات التطبيق — باسم إدارة تطبيق Wateeno
3. هدية نيون داخل الجوال — نتقدم بأجمل التهاني والتبريكات لجميع مستخدمينا الأعزاء
4. نجمة ترسمها موجة صوتية — نتمنى لكم عامًا مليئًا بالسعادة والنجاح
5. قلب سائل — وأن تبقى أيامكم عامرة بالمحبة والاحترام
6. تاج على المسرح — شكرًا لكونكم جزءًا من عائلة وتينو
7. 2027 ثم الشعار — كل عام وأنتم بخير، وعام 2027 أجمل بوجودكم معنا

الفيديو: [`wateeno-new-year-2027.mp4`](./wateeno-new-year-2027.mp4)

## التعديل وإعادة الريندر

كل النصوص في `COPY` أعلى `project/film.js`.

```bash
cd project && npm i
pip install numpy scipy opencv-python-headless shapely
npm run assets && npm run audio   # optional: regenerate shapes, logo layers and soundtrack
npm run render                    # needs playwright + ffmpeg
```
