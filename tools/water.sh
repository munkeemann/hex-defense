#!/bin/bash
# those who come by water (scripts/swim.gd), no window: tools/water.sh          every rule of theirs, one after the other (about a minute)
#   tools/water.sh save [--who=river_troll]     only the last part: a run on the disk, left by day and in the middle of such a night
#   tools/water.sh count --seed=1 --runs=30     how often water leads from an enemy gate to the road before the castle, in both levels, day by day
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; ME=$(basename "$(dirname "$PWD")")
saves() {          # the same night from the real file: left by day, left twice in the middle of a night
	local O; O=$(timeout ${SECS:-170} "$G" --headless --path . --audio-driver Dummy --resolution 1600x900 -- --watersave --cold --ally=none --keep=watersave_$ME "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|SCRIPT ERROR|Parse Error|WATER"
	echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; return 1; }
	echo "$O" | grep -q "WATER failures: 0" || { echo "FAIL not finished, or with failures"; return 1; }; }
[ "$1" = save ] && { shift; saves "$@"; exit; }
PART=""; [ "$1" = count ] && { PART="--part=count"; shift; }
O=$(timeout ${SECS:-170} "$G" --headless --path . --audio-driver Dummy -- --bot --watertest --keep=water_$ME $PART "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|^     |^growing|^three|SCRIPT ERROR|Parse Error|WATER"
echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "WATER failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
[ -n "$PART" ] || saves
