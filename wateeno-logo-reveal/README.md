# Wateeno — Logo reveal

فيديو موشن (17.6 ث، 1080×1920، 30fps) لشعار وتينو: رسم الـW، الزجاج النيون، الاسم، لوحة الألوان، ثم جوال تنطلق منه تفاعلات التطبيق.

الفيديو: [`wateeno-logo-reveal.mp4`](./wateeno-logo-reveal.mp4)

```bash
cd project
pip install bpy skia-python opencv-python-headless scikit-image scipy shapely
python3 logo.py <logo.png>   # optional: re-trace the logo into logo.json
python3 audio.py             # optional: regenerates the soundtrack as audio_raw.wav
./render.sh
```
