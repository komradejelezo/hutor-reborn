#!/usr/bin/env bash
# $1 is the temporary directory printed by film.py.
set -eu
cd "$(dirname "$0")/../.."
src="$1/demo.avi"
out="${HUTOR_BUILD:-$PWD/v4/build/v6}/HUTOR-V6.0.mp4"
grep -q '^END ' "$1/capture.log"
ffmpeg -nostdin -v error -n -threads 2 -i "$src" -map 0:v:0 -map 0:a:0 -pix_fmt yuv420p -c:v libx264 -threads 2 -preset veryfast -crf 18 -af volume=17dB -c:a aac -b:a 144k -movflags +faststart "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,sample_rate,channels:format=duration,size "$out" >v6/reports/video.txt
ffmpeg -nostdin -i "$out" -vn -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume' | sed 's/^.*] //' >>v6/reports/video.txt
# Outside the tavern, after the 19:35 journal screen.
if [ ! -e v6/media/dusk.png ]; then ffmpeg -nostdin -v error -n -ss 142 -i "$src" -frames:v 1 v6/media/dusk.png; fi
cat v6/reports/video.txt
