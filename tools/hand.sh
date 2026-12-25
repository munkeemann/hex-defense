#!/bin/bash
# small things of the hand with real events: refusals over the help of a card, G X Home, the help, held sticks in a window, the speed of the night. No window: tools/hand.sh     (a quarter of a minute)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-120} "$G" --headless --resolution 1600x900 --path . --audio-driver Dummy --script res://handtest.gd -- --x --cold "$@" 2>&1); echo "$O" | grep -A2 -E "^ok|^FAIL|^     |SCRIPT ERROR|HAND" | grep -vE "^--|_rid|dummy|leaked|^ERROR|backtrace|^ +\[[0-9]|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -qE "HAND failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
