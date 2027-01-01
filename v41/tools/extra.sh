#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export HOME="$PWD/v4/build/additional"
mkdir -p "$HOME"
cd HutorReborn
for name in chapter_flow_70 chapter_branches_70 npc_day old_man_549 innkeeper_wife_work_547 herbalist_5410 brother_5411 elder_work_548 child_play;do
    code=0
    timeout 300 godot --headless --fixed-fps 60 --script "res://tests/verify_$name.gd" >"$HOME/$name.log" 2>&1 || code=$?
    echo "$name $code $(grep 'RESULT:' "$HOME/$name.log"|tail -1)"
done
