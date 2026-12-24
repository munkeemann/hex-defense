#!/bin/bash
# true pictures and measurements of grown land, nothing on screen: tools/grown.sh p8hero_eve,p8play [WxH] [seed] [card]   -> out/grown/g<seed>_<name>.png      (names: game/scripts/grown_show.gd)
cd "$(dirname "$0")/.."; R="${2:-1600x900}"; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out/grown
C=$(cd game; timeout 40 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
python tools/hidden.py ${SECS:-90} "$G" --path game res://scenes/grown.tscn --audio-driver Dummy --windowed --resolution "$R" -- "--shot=$1" "--seed=${3:-11}" "--card=$4" $MORE "--out=$(cygpath -m "$PWD")/out/grown" "--size=$R" 2>&1 | grep -vE "^\s*$|Godot Engine|Vulkan 1" | head -${LINES_MAX:-60}
