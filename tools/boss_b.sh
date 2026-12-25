#!/bin/bash
# the Ogre Twins, the Siege Turtle, the Drowned King and the Shadow King by the rules alone, no window: tools/boss_b.sh [twins|turtle|drowned|shadow|again]   (all five without a word)
#   tools/boss_b.sh answers --who=siege_turtle --night=19 --runs=2          which towers alone fell him, beside the same health without his trick
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; E=0; P=${1:-twins turtle drowned shadow again}; [ $# -gt 0 ] && shift
for p in $P; do
	O=$(timeout ${SECS:-280} "$G" --headless --path . --audio-driver Dummy --script res://boss_b_launchtest.gd -- --bot --longtest --part=$p --keep=bossb "$@" 2>&1); echo "== $p"; echo "$O" | grep -E -A3 "^ok|FAIL|^     |SCRIPT ERROR|Parse Error|BOSSB"
	echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; E=1; }
	echo "$O" | grep -q "BOSSB failures: 0" || { echo "FAIL not finished, or with failures"; E=1; }
done; exit $E
