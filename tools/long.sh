#!/bin/bash
# the long run of fifty nights, by the rules alone, no window: tools/long.sh plans     (game/longtest.gd: which parts there are)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; P=$1; shift; ME=${P}_$(basename "$(dirname "$PWD")")          # (a save of its own for each part: two of them run side by side)
C=$(timeout 90 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
[ "$P" = bar ] && { P=save; set -- --bar "$@"; }          # the bar after every ally
if [ "$P" = save ]; then A="--audio-driver Dummy --resolution 1600x900 -- --longsave --cold --keep=long$ME"; else A="-- --bot --longtest --part=$P"; fi
O=$(timeout ${SECS:-280} "$G" --headless --path . $A "$@" 2>&1); echo "$O" | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
echo "$O" | grep -q "SCRIPT ERROR" && exit 1; echo "$O" | grep -q "failures: 0"
