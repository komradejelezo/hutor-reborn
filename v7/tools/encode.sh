#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
src="$1/demo.avi"
out="$1/HUTOR-V7.0.mp4"
peak=$(ffmpeg -nostdin -i "$src" -vn -af volumedetect -f null - 2>&1 |awk '/max_volume:/ {print $(NF-1)}')
gain=$(awk -v peak="$peak" 'BEGIN {if (peak < -85) exit 1; print -2-peak}')
ffmpeg -nostdin -v error -n -threads 2 -i "$src" -map 0:v:0 -map 0:a:0 -pix_fmt yuv420p -c:v libx264 -threads 2 -preset veryfast -crf 18 -af volume="${gain}dB" -c:a aac -b:a 144k -movflags +faststart "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,sample_rate,channels:format=duration,size "$out" >v7/reports/video.txt
ffmpeg -nostdin -i "$out" -vn -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume' | sed 's/^.*] //' >>v7/reports/video.txt
ffmpeg -nostdin -v error -xerror -i "$out" -f null -
cat v7/reports/video.txt
