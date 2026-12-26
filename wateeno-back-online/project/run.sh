while [ $(ls ../OC | wc -l) -lt 491 ]; do sleep 3; done; sleep 12
mkdir -p sg; rm -f sg/*
for i in $(seq 0 19); do echo $i $((i*60)) $((i*60+60)); done | xargs -P4 -L1 sh -c 'node film.js v sg/$(printf %02d $0).mp4 $1 $2'
for i in $(seq 0 19); do printf "file '%02d.mp4'\n" $i; done > sg/l.txt
ffmpeg -y -v error -f concat -safe 0 -i sg/l.txt -c copy sg/all.mp4
C="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart"
ffmpeg -y -v error -i sg/all.mp4 -i ../mix4.wav -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset medium -crf 15 -maxrate 25M -bufsize 40M $C ../wateeno-back-1080p.mp4
ffmpeg -y -v error -i sg/all.mp4 -i ../mix4.wav -c:v libx264 -preset fast -crf 18 -maxrate 50M -bufsize 80M $C ../wateeno-back-4K.mp4
echo done
