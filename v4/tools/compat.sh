#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export HOME="$PWD/v4/build/compat"
mkdir -p "$HOME"
script="$PWD/v4/tools/compat.gd"
godot --headless --fixed-fps 60 --path "$1" --script "$script" -- --save-source
godot --headless --fixed-fps 60 --path HutorReborn --script "$script" -- --read-source
