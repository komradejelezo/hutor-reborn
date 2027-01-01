#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
mkdir -p v4/build/v51 v51/media v51/reports
export HOME="$(mktemp -d "$PWD/v4/build/v51/film.XXXXXX")"
echo "$HOME"
godot --path HutorReborn --audio-driver Dummy --fixed-fps 12 --write-movie "$HOME/demo.avi" --script "$PWD/v51/tools/show.gd" -- "$PWD/v51/media" > "$HOME/capture.log" 2>&1
grep -E '^(SHOT|ATTACKS|BATTLE)' "$HOME/capture.log" > v51/reports/show.txt
if grep -E 'ERROR:|leaked|still in use' "$HOME/capture.log"; then exit 1; fi
ffmpeg -loglevel error -y -i "$HOME/demo.avi" -an -threads 2 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -movflags +faststart v51/media/equipment.mp4
ffmpeg -loglevel error -xerror -i v51/media/equipment.mp4 -f null -
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration v51/media/equipment.mp4 |tee -a v51/reports/show.txt
