#!/bin/bash
# Three Roads, no window: tools/roads3.sh draw | runs [--seeds=8 --from=1 --grow=4]      draw: home and growing from above, out/roads3.png; runs: does the land always fit, is there always a road, is all joined by day 8 for whoever aims at it
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p ../out
timeout ${SECS:-280} "$G" --headless --path . --script res://roads3test.gd -- --x "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"; R=${PIPESTATUS[0]}
[ "$1" = draw ] && python ../tools/roads3draw.py
exit $R
