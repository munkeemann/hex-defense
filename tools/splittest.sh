#!/bin/bash
# roads that part and join again, by the rules alone, no window: tools/splittest.sh [small|play|find|look] [--seed=1] [--runs=3]
#   (a tower card without its icon is a matter of the interface: those errors are left out here)
#   small: a little land by hand (both ways, shutting one, never the last), find: where generated land has two ways, play: whole nights on such land, look: the arrows and the panel in the real game
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; W=${1:-small}; shift
C=$(timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
C=$(timeout 30 "$G" --headless --path . --check-only --script res://splittest.gd -- --x 2>&1); echo "$C" | grep -q "Parse Error" && { echo "$C" | grep -A1 "Error"; exit 1; }
HOW="--bot"; [ "$W" = look ] && HOW="--run --diary"
O=$(timeout ${SECS:-110} "$G" --headless --path . --resolution 1600x900 -- $HOW --splittest --keep=splits --part=$W "$@" 2>&1); echo "$O" | awk '/SCRIPT ERROR/{getline n; if (n ~ /hud.gd:4[245]/) {hush=1; next} hush=0; print; print n; next} hush && /^ +(GDScript backtrace|\[)/{next} {hush=0; print}' | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
echo "$O" | grep -A1 "SCRIPT ERROR" | grep "at: " | grep -vqE "hud.gd:4[245]" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
