#!/bin/bash
# Three Roads, no window: tools/roads3.sh draw | runs [--seeds=8 --from=1 --grow=4]      draw: home and growing from above, out/roads3.png; runs: does the land always fit, is there always a road, is all joined by day 8 for whoever aims at it
#   tools/roads3.sh starts --seeds=40 [--home="Three Roads" --level=valley]      what stands in every home, room, sight, the same land after a save, and how unlike they are (Three Roads as home: the land before 25 Dec)
#   tools/roads3.sh play [--seed=5 --size=1280x800 --deck]      the real game with keys and clicks, three times as fast, three minutes: joins all roads, builds on an old one and undoes it, keeps and takes up, wins and goes on without end, the same valley again, gives it up; the growing valley's own run stays
#   tools/roads3.sh dry --seeds=30 [--from=31 --home="Three Roads" --level=valley]      seven pieces, half aimed and half at random: there is always new land to choose, and the kept run is the same
cd "$(dirname "$0")/../game"; ME=$(basename "$(dirname "$PWD")"); G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p ../out
[ "$1" = play ] && { shift; O=$(timeout ${SECS:-280} "$G" --headless --path . -- --roads3check --keep=roads3check_$ME "$@" 2>&1); echo "$O" | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"; echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }; echo "$O" | grep -q "failures: 0"; exit; }
timeout ${SECS:-280} "$G" --headless --path . --script res://roads3test.gd -- --x "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"; R=${PIPESTATUS[0]}
[ "$1" = draw ] && python ../tools/roads3draw.py
exit $R
