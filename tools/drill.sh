#!/bin/bash
# the Drill Ring and its soldiers, rule by rule, without a window: tools/drill.sh     (half a minute; game/scripts/drillcheck.gd)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
O=$(timeout ${SECS:-90} "$G" --headless --path . --audio-driver Dummy -- --drillcheck --cold 2>&1); echo "$O" | grep -E -A3 "^ok|^ +ok|FAIL|^     |SCRIPT ERROR|DRILL" | grep -vE "^--|_rid|dummy|leaked|^ERROR|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "DRILL failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
