#!/bin/bash
# Run from visual-overhaul-v2 with a graphical session.
set -eu
mkdir -p build media
godot --headless --path demo --import
for mode in etched natural cinema; do
    godot --path demo --audio-driver Dummy --fixed-fps 20 --write-movie "$PWD/build/$mode.avi" --quit-after 576 -- --movie="$mode" --shots="$PWD/media"
done
bash tools/video.sh etched natural cinema
python3 tools/boards.py
python3 tools/triptych.py
