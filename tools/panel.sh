#!/bin/bash
# the panel of every tower at every step on the Deck and on the PC: words in their cards, off the horn; and what a pick costs, gives back and keeps. No window: tools/panel.sh     (a minute and a half; --tips: only the help over the cards, some seconds)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; bad=0
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
for how in "--size=1280x800 --small" "--size=1600x900"; do echo "$how"
	O=$(timeout ${SECS:-110} "$G" --headless --path . --audio-driver Dummy -- --panelcheck --run --seed=4 --cold --keep=panel_$(basename "$(dirname "$PWD")") $how "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|^FAIL|SCRIPT ERROR|PANEL|^     " | grep -vE "^--|leaked|cleanup"
	echo "$O" | grep -q "SCRIPT ERROR" && bad=1; echo "$O" | grep -q "PANEL failures: 0" || bad=1
done; [ $bad = 0 ] || { echo "FAIL not finished, or with failures"; exit 1; }
