#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p build/raw source sprites demo/art overrides
sha256sum -c REFERENCE.sha256
export PYTHONDONTWRITEBYTECODE=1
for model in hans people fauna village library; do
    echo "Blender   $model"
    blender -b -t 3 --python-exit-code 1 -P "tools/$model.py" >"build/$model.log" 2>&1
done
python3 tools/export.py
python3 tools/land.py
godot --headless --path demo --import >build/reimport.log 2>&1
