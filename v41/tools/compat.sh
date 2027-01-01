#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p v4/build
export HOME="$(mktemp -d "$PWD/v4/build/compat.XXXXXX")"
dir="$PWD/v41/tools"
# First argument is the unmodified Godot project directory at cc48e3f or 54f92b1.
godot --headless --fixed-fps 60 --path "$1" --script "$dir/baseline_save.gd"
godot --headless --fixed-fps 60 --path "$1" --script "$dir/compat.gd" -- --save-source
godot --headless --fixed-fps 60 --path HutorReborn --script "$dir/compat.gd" -- --read-source
godot --headless --fixed-fps 60 --path HutorReborn --script "$dir/saves.gd" |tee "$HOME/legacy.log"
grep 'SAVE 31 failed 0' "$HOME/legacy.log"
