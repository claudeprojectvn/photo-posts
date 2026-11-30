#!/bin/bash
# usage: build.sh <voice_dir> <tempo> <out.mp4>
set -e
cd /home/claude/msapple
rm -f voice/*.wav timing.json
for f in "$1"/*.wav; do ffmpeg -v error -y -i "$f" -af atempo=$2 voice/$(basename "$f"); done
python3 timing.py >/dev/null
python3 render.py all >/dev/null
python3 audio.py >/dev/null
printf "file 'scenes/%02d.mp4'\n" $(seq 1 10) > concat.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i concat.txt -c copy video_only.mp4
ffmpeg -y -loglevel error -i video_only.mp4 -i voice_track.wav -i music.wav -filter_complex "[2:a]volume=0.32[m];[1:a]aformat=channel_layouts=stereo[v];[m][v]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[md];[1:a]aformat=channel_layouts=stereo[v2];[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart out.tmp.mp4
mv out.tmp.mp4 "$3"
cp timing.json "$3.timing.json"
echo "$3 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$3")"
