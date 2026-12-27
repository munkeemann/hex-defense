#!/bin/bash
# plays the game by the rules alone, no window: tools/bot.sh --skill=good --runs=2     (several calls can run side by side)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
[ -n "$READ" ] || C=$(timeout 180 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript" || echo "SCRIPT ERROR: the scripts could not be read in time"; exit 1; }          # READ=1: whoever calls has just read them
timeout ${SECS:-75} "$G" --headless --path . -- --bot "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
