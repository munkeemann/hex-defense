#!/bin/bash
# plays the real game with real clicks and keys, no window: tools/smoke.sh
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
timeout ${SECS:-180} "$G" --headless --path . --resolution 1600x900 -- --smoke --keep=smoke_$(basename "$(dirname "$PWD")") 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
