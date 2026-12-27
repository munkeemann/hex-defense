#!/bin/bash
# do all scripts still read? a few seconds, no window: tools/check.sh          (one mistake breaks every script that leans on the broken one: the first lines are enough)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1); echo "$O" | grep -E "Error|at: GDScript" | grep -vE "Could not (resolve|parse)|Cannot infer" | uniq | head -12; echo "$O" | grep -E "BROKEN|broken" | tr '\n' ' '; echo
N=$(python ../tools/shadernames.py | grep BROKEN); [ -z "$N" ] || { echo "$N"; exit 1; }          # what only the graphics card would notice
[[ "$O" == *"scripts broken: 0"* ]]
