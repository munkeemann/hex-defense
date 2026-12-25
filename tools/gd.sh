#!/bin/bash
# do all scripts parse? only the first cause of each: tools/gd.sh
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout 120 "$G" --headless --path . --script res://check.gd -- --x 2>&1); echo "$O" | tr -d '\r' | awk '/SCRIPT ERROR/{e=$0;next} /at: GDScript/{if(e!="" && e !~ /Could not (parse|resolve)|Cannot infer|Failed to compile|Could not find base/) print e " " $NF; e=""}' | sort -u | head -40; echo "broken: $(echo "$O" | grep -c BROKEN)"
