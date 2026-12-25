#!/bin/bash
# trails of climbers and floaters give way to what is built and dug: the owner's match of 25 December, random days in the first valley, growing valleys and Three Roads, kept runs, land that is full, landings, and what a look costs; no window: tools/trails.sh [--seed=1] [--runs=2]      (a minute)
#   --part=owner: only his match, --part=speed: only what a look and an order cost with fifty towers and three forks
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-170} "$G" --headless --path . --audio-driver Dummy -- --bot --trailtest --keep=trails "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|^     |SCRIPT ERROR|Parse Error|TRAILS" | grep -vE "^--|set_pixel|backtrace|^ERROR|^ +\[[0-9]"
echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "TRAILS failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
