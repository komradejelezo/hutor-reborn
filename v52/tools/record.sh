#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
mkdir -p v4/build/v52 v52/media v52/reports
export HOME="$(mktemp -d "${HUTOR_BUILD:-$PWD/v4/build/v52}/film.XXXXXX")"
echo "$HOME"
godot --path HutorReborn --audio-driver Dummy --fixed-fps 12 --write-movie "$HOME/demo.avi" --script "$PWD/v52/tools/show.gd" -- "$PWD/v52/media" > "$HOME/capture.log" 2>&1
grep -E '^(SHOT|FIGHT|BATTLE|FOCUS)' "$HOME/capture.log" > v52/reports/show.txt
if grep -E 'ERROR:|leaked|still in use' "$HOME/capture.log"; then exit 1; fi
ffmpeg -loglevel error -y -i "$HOME/demo.avi" -an -threads 2 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -movflags +faststart v52/media/progression.mp4
ffmpeg -loglevel error -xerror -i v52/media/progression.mp4 -f null -
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration v52/media/progression.mp4 |tee -a v52/reports/show.txt
