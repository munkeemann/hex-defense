#!/bin/bash
# the bar, its little pictures and the aim of a tower, with a real mouse and real keys, no window: tools/barcheck.sh [bar|aim|night] [seed]      (no word = the three parts beside each other)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
if [ -z "$1" ]; then C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
  for p in bar aim night; do bash ../tools/barcheck.sh $p > ../out/barcheck_$p.txt 2>&1 & done; wait; cat ../out/barcheck_{bar,aim,night}.txt | grep -E "FAIL|ERROR|failures|at:"; exit; fi
HOME_=(); [ "$1" = aim ] && [ -z "$2" ] && HOME_=("--home=Lake Home")          # the land the aim was written on: a step two levels high for the oil lies near its gate, not so in every valley (there one digs)
timeout ${SECS:-150} "$G" --headless --path . --resolution 1600x900 -- --barcheck --run --seed=${2:-4} "${HOME_[@]}" --part=$1 --keep=barcheck_$1_$(basename "$(dirname "$PWD")") 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
