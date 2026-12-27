#!/bin/bash
# the round ground closes everywhere, and stays right while one digs, builds and paves; no window: tools/brow.sh      (half a minute)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-90} "$G" --headless --path . --audio-driver Dummy --script res://browtest.gd -- --x 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|^     |SCRIPT ERROR|Parse Error|BROW" | head -40
echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "BROW failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
