#!/bin/bash
# the land choice with real clicks, keys and pad buttons, no window; each call ends with BAD 0 if all is well, 20 to 60 s each
#   tools/choose_smoke.sh a   one mouth, everything once       b   two mouths, two choices in a row       c   nothing is added by accident, every sign of a mouth can be clicked       d   what is shown is what comes: water, words, the look over 0, 5, 8 and 12 pieces of land
#   any other seed: tools/choose_smoke.sh d --seed=26 --adds=8
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; T=${1:-a}; shift
C=$(timeout 40 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
one() { timeout ${SECS:-110} "$G" --headless --path . res://scenes/choose.tscn --resolution 1600x900 -- --smoke=$T "$@" 2>&1 | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|leaked|Unreferenced|at: cleanup"; }
if [ $# -gt 0 ]; then one "$@"; exit; fi
case $T in
a) one --seed=4;;
b) one --seed=7 --adds=2 "--with=Two Rivers";;
c) one --seed=52 --adds=5;;
d) one --seed=11 | grep -E "FAIL|BAD|look"; one --seed=52 --adds=5 | grep -E "FAIL|BAD|look|water"; one --seed=26 --adds=8 | grep -E "FAIL|BAD|look|water|rule"; one --seed=19 --adds=12 | grep -E "FAIL|BAD|look|water";;
esac
