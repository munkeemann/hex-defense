#!/bin/bash
# the guard that keeps the game smooth on a Deck, and the frames in the match log, a few seconds, no window: tools/decktest.sh
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
timeout ${SECS:-60} "$G" --headless --path . --script res://decktest.gd -- --deck "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|RID alloc|PagedAlloc|leaked|Unreferenced"
