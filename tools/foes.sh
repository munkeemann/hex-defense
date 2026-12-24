#!/bin/bash
# flying, stealthed, armored, healing and raising enemies, one rule after the other, then who comes when in sixty growing valleys. No window: tools/foes.sh     (half a minute)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; ME=$(basename "$(dirname "$PWD")")
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
R=0
for W in "" "--run --seed=1"; do
	O=$(timeout ${SECS:-90} "$G" --headless --path . --audio-driver Dummy -- --foecheck --cold --keep=foecheck_$ME $W 2>&1); echo "$O" | grep -E -A2 "^ok|^FAIL|^     [a-z]|SCRIPT ERROR|FOES" | grep -vE "^--|_rid|dummy|leaked|^ERROR|backtrace|^ +\[[0-9]|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
	echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; R=1; }
	echo "$O" | grep -q "FOES failures: 0" || { echo "FAIL not finished, or with failures"; R=1; }
done
exit $R
