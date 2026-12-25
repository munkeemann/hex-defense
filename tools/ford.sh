#!/bin/bash
# high fords are water by every rule and in the picture, raised they are land; lilies and the fortress wall when their ground is dug. No window: tools/ford.sh     (a quarter of a minute)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-120} "$G" --headless --path . --audio-driver Dummy --script res://fordtest.gd -- --x "$@" 2>&1); echo "$O" | grep -A2 -E "^ok|^FAIL|^     |SCRIPT ERROR|FORD" | grep -vE "^--|_rid|dummy|leaked|^ERROR|backtrace|^ +\[[0-9]|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -qE "FORD failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
