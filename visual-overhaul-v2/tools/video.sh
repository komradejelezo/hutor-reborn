#!/bin/bash
# Run from visual-overhaul-v2 after the Godot Movie Maker captures.
set -euo pipefail
for name in "$@"; do
  ffmpeg -v error -y -i "build/$name.avi" -an -c:v libx264 -threads 2 -preset veryfast -crf 16 -pix_fmt yuv420p -movflags +faststart "media/$name.mp4"
  ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration "media/$name.mp4"
done
