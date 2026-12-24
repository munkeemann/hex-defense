#!/bin/bash
# the landmarks move no road, leave room for towers and make way for buildings; how long laying them takes; no window: tools/wondertest.sh
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
timeout 120 "$G" --headless --path . --script res://wondertest.gd -- --x "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|leaked|Unreferenced|at: (cleanup|clear|_free|~)|still in use"
