#!/bin/bash
# tries to break the rules of the towers with a file of their own (game/scripts/breakcheck.gd), without a window: tools/breakcheck.sh [towers, a,b,c or all] [parts: hands,nights,poor,tough,torn,won,mixed,grown]
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
A=(); [ -n "$1" ] && [ "$1" != all ] && A+=("--towers=$1"); [ -n "$2" ] && A+=("--parts=$2")
O=$(timeout ${SECS:-600} "$G" --headless --path . --audio-driver Dummy -- --breakcheck --cold --drafts "${A[@]}" 2>&1); echo "$O" | grep -E -A3 "^ok|^FAIL|^BREAK|SCRIPT ERROR" | grep -vE "^--|^[^oF].*(_rid|dummy|leaked)|^ERROR|^\s+at: [a-z_]+ \((servers|core|scene|drivers)" | cut -c1-900
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "BREAK failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
