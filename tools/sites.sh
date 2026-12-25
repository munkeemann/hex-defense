#!/bin/bash
# neutral sites: where they stand in grown valleys (no road and no land changes by them), what each does while it is held, and that it ends with the tower. No window: tools/sites.sh [--runs=14]     (half a minute)
#   tools/sites.sh play     the real game with real clicks: land brings one, it is claimed, undone, kept, loaded, tried again; a borrowed tower stays; both commanders (a minute and a half)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; ME=$(basename "$(dirname "$PWD")"); WHAT="--sitecheck --cold --keep=sitecheck_$ME --run --seed=4"; END="SITES failures: 0"
[ "$1" = play ] && { shift; WHAT="--sitesmoke --keep=sitesmoke_$ME"; END="SITE SMOKE failures: 0"; }
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
O=$(timeout ${SECS:-150} "$G" --headless --path . --resolution 1600x900 --audio-driver Dummy -- $WHAT "$@" 2>&1); echo "$O" | grep -E -A2 "^ok|^FAIL|^     |SCRIPT ERROR|SITE" | grep -vE "^--|_rid|dummy|leaked|^ERROR|backtrace|^ +\[[0-9]|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "$END" || { echo "FAIL not finished, or with failures"; exit 1; }
