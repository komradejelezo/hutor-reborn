#!/usr/bin/env bash
# TEMPLATES points at the unpacked templates directory of Godot 4.6.3.
set -eu
cd "$(dirname "$0")/../.."
: "${TEMPLATES:?Godot 4.6.3 export templates required}"
mkdir -p v4/build/bundle
tmp=$(mktemp -d "$PWD/v4/build/export.XXXXXX")
cp -a HutorReborn/. "$tmp/"
cp v4/tools/export_presets.cfg "$tmp/"
cp "$TEMPLATES/windows_release_x86_64.exe" v4/build/bundle/HUTOR.exe
cp "$TEMPLATES/linux_release.x86_64" v4/build/bundle/HUTOR.x86_64
chmod +x v4/build/bundle/HUTOR.x86_64
godot --headless --path "$tmp" --import
godot --headless --path "$tmp" --export-pack 'HUTOR data' "$PWD/v4/build/bundle/HUTOR.pck"
python3 v4/tools/archive.py
