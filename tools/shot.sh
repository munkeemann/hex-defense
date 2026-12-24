#!/bin/bash
# true pictures of the game, nothing on screen: tools/shot.sh title,day2,night3 [WxH]   -> out/hex_<name>.png  (about 10 s to start, 1-3 s each)
# MORE="--lean=70" tools/shot.sh ...: words for the game itself, here how steeply it looks down
# drawn by the real graphics card on a hidden desktop (tools/hidden.py). It refuses while the user is in a game; then use tools/shot_soft.sh (software, slow).
cd "$(dirname "$0")/.."; R="${2:-1600x900}"; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out
C=$(cd game; timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
python tools/hidden.py ${SECS:-70} "$G" --path game --audio-driver Dummy --windowed --resolution "$R" -- "--shot=$1" "--out=$(cygpath -m "$PWD")/out" $([[ "$1" == *gpu* ]] || echo "--size=$R") $MORE 2>&1 | grep -vE "^\s*$|Godot Engine|Vulkan 1|posed|drawing|simulated" | head -${LINES_MAX:-40}
