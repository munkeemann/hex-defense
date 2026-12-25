#!/bin/bash
# what the lands bring, no window.   tools/goods.sh stat [--seeds=40] [--goods=no: as before]     the table of goods, land by land and for whole runs (two minutes)
#   tools/goods.sh        the rules of wheat and springs: never on a road, the same after loading, a kept run without them stays as it was, what a farm earns (half a minute)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; W=goodstest.gd; [ "$1" = stat ] && { W=goodstat.gd; shift; }
O=$(timeout ${SECS:-600} "$G" --headless --path . --script res://$W -- --x "$@" 2>&1); echo "$O" | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
[ $W = goodstat.gd ] || echo "$O" | grep -q "failures: 0" || exit 1
! echo "$O" | grep -q "SCRIPT ERROR"
