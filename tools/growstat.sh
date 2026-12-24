#!/bin/bash
# measures the growing land, no window: tools/growstat.sh road | room | runs | draw [--seeds=8 --from=1 --places=4 --only="The Serpent;The Stair"]      road: how it winds, bends, narrows; room: places for the twelve shapes of towers; runs: whole runs of twenty pieces and what goes wrong in them; draw: out/growplan.png, all cards from above
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p ../out
timeout ${SECS:-280} "$G" --headless --path . --script res://growstat.gd -- --x "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
[ "$1" = draw ] && python ../tools/growplan.py
exit 0
