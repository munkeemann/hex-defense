#!/bin/bash
# the blows of the towers on the real graphics card, nothing on screen (tools/hits.sh does it in software): tools/hitcard.sh hits_cannon,hits_frost [WxH] -> out/hex_hits_<tower>.png
cd "$(dirname "$0")/.."; R="${2:-600x440}"; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out
C=$(cd game; timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
python tools/hidden.py ${SECS:-150} "$G" --path game --audio-driver Dummy --windowed --resolution "$R" --fixed-fps 60 -- --cold "--shot=$1" "--out=$(cygpath -m "$PWD")/out" 2>&1 | grep -vE "^\s*$|Godot Engine|Vulkan 1|posed|drawn" | head -${LINES_MAX:-40}
