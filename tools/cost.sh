#!/bin/bash
# what a frame costs on this graphics card, scene by scene, in a grown valley, nothing on screen: tools/cost.sh 7 [--deck] [--parts] [--only=day,night]     (7 = the day; game/scripts/cost.gd)
# RUN=5: another valley. SIZE=1280x800: another screen. PASSES=1: the engine's own list of what each of its passes takes
cd "$(dirname "$0")/.."; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out; S="${SIZE:-1280x800}"
C=$(cd game; timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
python tools/hidden.py ${SECS:-110} "$G" --path game --audio-driver Dummy --windowed --resolution "$S" ${PASSES:+--gpu-profile} -- "--shot=run${RUN:-7}_cost$1" "--size=$S" "${@:2}" 2>&1 | grep -vE "^\s*$|Godot Engine|Vulkan 1" | head -${LINES_MAX:-400}
