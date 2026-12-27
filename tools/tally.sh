#!/bin/bash
# the board of damage (scripts/tally.gd), no window.   tools/tally.sh          the board in the real game with thirty towers, for all five commanders on three screens: order, day and night, mouse, keys, pad, saving, room, cost (two minutes)
#   tools/tally.sh sums       every tower there is, twice, beside the road: does all the health the enemies lose stand on the board? (a minute and a half; --part=0/3 a third of them)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; bad=0
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
ask() { O=$(timeout ${SECS:-500} "$G" --headless --path . --audio-driver Dummy -- --tallycheck --run --seed=4 --cold --keep=tally_$(basename "$(dirname "$PWD")") "$@" 2>&1); echo "$O" | grep -E -A3 "^ok|^FAIL|SCRIPT ERROR|TALLY|^     " | grep -vE "^--|_rid|dummy|leaked|cleanup|^ERROR|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
	echo "$O" | grep -q "SCRIPT ERROR" && bad=1; echo "$O" | grep -q "TALLY failures: 0" || bad=1; }
if [ "$1" = sums ]; then ask "$@"; else for how in ${1:-marshal:1600x900 thane:1920x1080 tollkeeper:1280x800 admiral:1280x800 druid:1280x800}; do ask --commander=${how%:*} --size=${how#*:} $([ ${how#*:} = 1280x800 ] && echo --small) $([ ${how%:*} = tollkeeper ] && echo --fps=8); done; fi          # one of them as slow as on a computer that is busy: what waits for time instead of for the thing itself falls there every time, not now and then
[ $bad = 0 ] || { echo "FAIL not finished, or with failures"; exit 1; }
