#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
base=${1:?supply original HUTOR.pck from cc48e3f}
export HOME=$PWD/v4/build/profile41
mkdir -p "$HOME"
test_profile() {
    godot --audio-driver Dummy --disable-vsync --fixed-fps 15 --script "$PWD/v41/tools/profile.gd" "$@"
}
test_profile --main-pack "$base" -- --v4 >"$HOME/v4.log" 2>&1
test_profile --path HutorReborn -- --v41 >"$HOME/v41.log" 2>&1
python3 - <<'PY'
import json,pathlib
for v in ['v4','v41']:
    log=(pathlib.Path('v4/build/profile41')/(v+'.log')).read_text()
    data=json.loads(next(line[8:] for line in log.splitlines() if line.startswith('PROFILE ')))
    pathlib.Path('v41/reports/'+v+'.json').write_text(json.dumps(data,indent=2)+'\n')
PY
