#!/bin/bash
cd "$(dirname "$0")"; python3 audio.py && ffmpeg -v error -y -i audio_raw.wav -af "loudnorm=I=-14:TP=-1:LRA=9:linear=true" -ar 48000 audio.wav
