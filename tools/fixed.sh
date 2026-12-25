#!/bin/bash
# the paved road and water are fixed (trails give way: tools/trails.sh): random days of orders in the first valley, in growing valleys and on Three Roads move none of them, new land leaves the old roads alone, kept runs find theirs again; no window: tools/fixed.sh [--seed=1] [--runs=3]
#   --part=steps --runs=20: how many places Boiling Oil, Falling Wall and Stone Terrace have ready and after two orders to raise; --part=dig --runs=4: what digging is still worth
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-150} "$G" --headless --path . --audio-driver Dummy -- --bot --fixedtest --keep=fixed "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|^     |SCRIPT ERROR|Parse Error|FIXED"
echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "FIXED failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
