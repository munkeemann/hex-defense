#!/bin/bash
# true pictures of the land choice, nothing on screen: tools/choose.sh three,ghost:0,fork:2,mirror:1,mouths:1,around:1 [WxH] [--seed=4 --adds=2 --with="Two Rivers" --tag=_a]   -> out/hex_choose_<name><tag>.png
# the pictures on the small cards: tools/choose.sh faces          -> game/assets/ui/land_<kind>.png
cd "$(dirname "$0")/.."; R="${2:-1600x900}"; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out; O="$(cygpath -m "$PWD")/out"
C=$(cd game; timeout 40 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
if [ "$1" == faces ]; then A=(--faces "--out=$O" "${@:3}"); else A=("--shot=$1" "--out=$O" "--size=$R" "${@:3}"); fi
python tools/hidden.py ${SECS:-70} "$G" --path game res://scenes/choose.tscn --audio-driver Dummy --windowed --resolution "$R" -- "${A[@]}" 2>&1 | grep -vE "^\s*$|Godot Engine|Vulkan 1" | head -${LINES_MAX:-40}
