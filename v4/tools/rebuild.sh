#!/usr/bin/env bash
# Use the original project paths. Does not alter a single V1-V3 experiment.
set -eu
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
blender -b -t 2 --python-exit-code 1 -P v4/tools/render.py
python3 v4/tools/bake.py
python3 v4/tools/bake.py hero
cp v4/build/art/*.png HutorReborn/assets/roots/
godot --headless --path HutorReborn --import
