#!/bin/bash
# plays a growing valley with a gamepad alone (real events, no window), then with mouse and keys again: tools/padcheck.sh [WxH] [--monkey=7: any button in any order]      about a minute and a half. 1280x800 is the Deck
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
O=$(timeout ${SECS:-170} "$G" --headless --path . --resolution "${1:-1280x800}" -- --padcheck --small --keep=padcheck${KEEP:-}_$(basename "$(dirname "$PWD")") "${@:2}" 2>&1); echo "$O" | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced" | awk '/^ERROR/{e=$0; getline n; hush=(n ~ /dummy|rid_owner|object.cpp/); if (!hush) {print e; print n}; next} hush && /^ +(at:|GDScript|\[)/{next} {hush=0; print}'          # what the drawing of a machine without a screen stumbles over is not the game
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -qE "failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
