#!/usr/bin/env bash
# Run in a graphical session. No input, microphone or desktop capture.
set -eu
cd "$(dirname "$0")/.."
mkdir -p media build
godot --headless --path demo --import >build/reimport.log 2>&1
godot --path demo --audio-driver Dummy --fixed-fps 16 --write-movie "$PWD/build/gameplay.avi" --quit-after 1152 -- --tour --shots="$PWD/media" >build/game.log 2>&1
tail -8 build/game.log
ffmpeg -v error -y -i build/gameplay.avi -an -c:v libx264 -threads 2 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart media/gameplay.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration media/gameplay.mp4
