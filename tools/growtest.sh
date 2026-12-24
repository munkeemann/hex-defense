#!/bin/bash
# proves that game/scripts/grow.gd keeps its promises and is quick enough; no window: tools/growtest.sh [speed | runs | told | offers] [-s]      (parts of about a minute that may run at the same time; -s: more runs, -v: talks more)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
timeout 900 "$G" --headless --path . --script res://growtest.gd -- --x "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
exit "${PIPESTATUS[0]}"
