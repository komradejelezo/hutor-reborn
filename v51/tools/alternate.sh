#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
mkdir -p v4/build/v51
export HOME="$(mktemp -d "$PWD/v4/build/v51/alt.XXXXXX")"
sed '/^func run():/,$d' v41/tools/path.gd > "$HOME/route.gd"
cat v51/tools/alternate.gd >> "$HOME/route.gd"
timeout 540 godot --headless --fixed-fps 60 --path HutorReborn --script "$HOME/route.gd"
