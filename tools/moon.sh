#!/bin/bash
# the moon follows the nights: its phases in their order, full when the great boss comes, the same again in a kept run; no window: tools/moon.sh [--sums]     (--sums: the numbers alone, two seconds)
cd "$(dirname "$0")/.."; ME=$(basename "$PWD"); cd game; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-150} "$G" --headless --path . --audio-driver Dummy --script res://moontest.gd -- --x --ally=none --keep=moon_$ME "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|^     |SCRIPT ERROR|Parse Error|MOON"
echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "MOON failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
