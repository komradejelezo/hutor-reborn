#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p v4/build/replay v4/media/play
export HOME=$PWD/v4/build/replay
godot --path HutorReborn --audio-driver Dummy --fixed-fps 12 --write-movie "$PWD/v4/build/take.avi" --script "$PWD/v4/tools/take.gd" -- "$PWD/v4/media/play" >v4/build/take.log 2>&1
tail -9 v4/build/take.log
grep -q 'END' v4/build/take.log
ffmpeg -loglevel error -y -i v4/build/take.avi -an -threads 2 -c:v libx264 -preset veryfast -crf 19 -maxrate 4300k -bufsize 8M -pix_fmt yuv420p -movflags +faststart v4/media/play.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration v4/media/play.mp4
