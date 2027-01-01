#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p v4/build/tour41/shots v41/media
export HOME="$PWD/v4/build/tour41"
godot --path HutorReborn --verbose --audio-driver Dummy --fixed-fps 12 --write-movie "$HOME/tour.avi" --script "$PWD/v41/tools/tour.gd" -- "$HOME/shots" >"$HOME/tour.log" 2>&1
grep 'TAKE .*END' "$HOME/tour.log"
ffmpeg -loglevel error -y -i "$HOME/tour.avi" -an -threads 2 -c:v libx264 -crf 19 -preset veryfast -maxrate 3200k -bufsize 6M -pix_fmt yuv420p -movflags +faststart v41/media/gameplay.mp4
ffmpeg -loglevel error -xerror -i v41/media/gameplay.mp4 -f null -
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration v41/media/gameplay.mp4
