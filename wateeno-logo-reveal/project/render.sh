#!/bin/bash
# Full build: logo.json + audio.wav already generated (logo.py / audio.py)
set -e; cd "$(dirname "$0")"; mkdir -p frames
[ -n "$SKIP3D" ] || { python3 texture.py; python3 scenes3d.py neon 149 211; python3 scenes3d.py word 283 316; }
[ -n "$SKIPPHONE" ] || python3 scenes3d.py phone 418 478
rm -rf frames/out
for i in 0 1 2 3; do python3 comp.py $i 527 4 out & done; wait
ffmpeg -v error -y -framerate 30 -i frames/out/%04d.png -i audio.wav -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" -c:a aac -b:a 256k -shortest -movflags +faststart ../wateeno-logo-reveal.mp4
