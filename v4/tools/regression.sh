#!/usr/bin/env bash
# Run with an isolated Godot home and pre-imported assets.
set -eu
cd "$(dirname "$0")/../.."
where="$PWD/v4/build/$1"
mkdir -p "$where"
export HOME="$where/home"
mkdir -p "$HOME"
cd HutorReborn
for name in chapter_rules_70 combat_61 hans dialogue door_transitions daily_cycle chapter_flow_70 chapter_branches_70 combat_ui_61 daily_routes npc_work_bindings innkeeper_work_546 npc_obstacles interiors chapter_regressions_63 chapter_access_63; do
    log="$where/$name.log"
    code=0
    script="res://tests/verify_$name.gd"
    if [[ $name == npc_obstacles ]]; then
        # Legacy test expects the village to be the main scene. The actual menu is a Control.
        script="$where/obstacles.gd"
        sed 's@ProjectSettings.get_setting("application/run/main_scene")@"res://scenes/world/krivaya_sosna/krivaya_sosna.tscn"@' tests/verify_npc_obstacles.gd > "$script"
    fi
    timeout 360 godot --headless --fixed-fps 60 --script "$script" >"$log" 2>&1 || code=$?
    echo "$name $code $(grep 'RESULT' "$log" | tail -1)"
done
