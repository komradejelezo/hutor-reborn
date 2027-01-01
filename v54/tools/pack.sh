#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
export HOME="$(mktemp -d "$PWD/v4/build/v54/pack.XXXXXX")"
profile=".local/share/godot/app_userdata/Hutor Reborn"
mkdir -p "$HOME/$profile"
cp -r "$1/$profile/hutor_v51" "$HOME/$profile/"
timeout 150 godot --verbose --headless --fixed-fps 60 --main-pack "${HUTOR_BUILD:-$PWD/v4/build/v54}/HUTOR-V5.4/HUTOR.pck" --script "$PWD/v52/tools/pack.gd" > "$HOME/test.log" 2>&1
grep -E '^(PASS |FAIL |PACK |ERROR:|SCRIPT ERROR:|WARNING:|Leaked instance:|XR: Clearing)' "$HOME/test.log"
if grep -qE 'ERROR:|leaked|Leaked instance:|still in use|^FAIL ' "$HOME/test.log"; then exit 1; fi
grep -q '^PACK 17 checks 0 failed$' "$HOME/test.log"
