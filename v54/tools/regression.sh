#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
mkdir -p v4/build/v54 v54/reports
export HOME="$(mktemp -d "$PWD/v4/build/v54/checks.XXXXXX")"
out="$PWD/v54/reports"
cd HutorReborn
for suite in "$@"; do
    log="$HOME/$suite.log"
    status=0
    timeout 420 godot --headless --fixed-fps 60 --script "res://tests/verify_${suite}.gd" > "$log" 2>&1 || status=$?
    printf '%s exit=%d ' "$suite" "$status"
    grep 'RESULT:' "$log" || true
    if [[ $status != 0 ]] || grep -q 'ERROR:' "$log" || ! grep -q 'RESULT: .*, 0 failed' "$log"; then
        echo "Check $log"
        head -16 "$log"
        exit 1
    fi
    grep -E '^(PASS:|RESULT:|METRICS:)' "$log" |sed 's/ *$//' > "$out/$suite.txt"
done
