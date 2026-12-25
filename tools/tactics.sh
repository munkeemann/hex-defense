#!/bin/bash
# which road an enemy takes where it parts: each tactic the one it says, the same seed the same night, saved and loaded, no fork; then the panel, the arrows and the gamepad in the real game; no window: tools/tactics.sh [rules|budget|look|horn|forks] [--seed=1] [--runs=5]          (a minute)
#   horn: what the horn costs on a late night with fifty towers and three forks. budget --runs=60: the champion and those of the water share the budget of a night
#   forks --runs=60: how early the roads of a run part, --three on Three Roads, --pick=parts who takes such a card whenever he can, any: any card
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; R=0
W="rules budget look"; case "$1" in rules|budget|look|horn|forks) W=$1; shift;; esac
for P in $W; do
	HOW="--bot"; [[ $P = look || $P = horn ]] && HOW="--run --seed=1"; [ $P = horn ] && HOW="--run --seed=9"
	O=$(timeout ${SECS:-200} "$G" --headless --path . --audio-driver Dummy --resolution 1280x800 -- $HOW --tacticcheck --ally=none --keep=tactics --part=$P "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|FAIL|^     |SCRIPT ERROR|Parse Error|TACTICS" | grep -vE "^--|_rid|dummy|leaked|^ERROR|^WARNING|backtrace|^ +\[[0-9]|^\s+at: [a-z_]+ \((servers|core|scene|drivers)|^$"
	echo "$O" | grep -qE "SCRIPT ERROR|Parse Error" && { echo "FAIL a script error, see above"; R=1; }
	echo "$O" | grep -q "TACTICS $P failures: 0" || { echo "FAIL not finished, or with failures"; R=1; }
done
exit $R
