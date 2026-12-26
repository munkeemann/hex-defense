#!/bin/bash
# what the scripts of a night cost, part by part, without a picture: tools/stepcost.sh step 11 [--split=1] [--foes=130] [--towers=24] [--pan=1] [--deck]
# what the hand of the day costs, step by step, and whether it is shown the same: tools/stepcost.sh hand 9 [--n=60] [--towers=16] [--say]
# whether a night still goes as it did:                              tools/stepcost.sh trace 11 [--dice=2] [--jitter=1] [--into=C:/.../a.txt]          (game/scripts/stepcost.gd). RUN=5: another valley. GAME=<folder>: another copy of the game, to compare
cd "$(dirname "$0")/.."; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; D="${GAME:-game}"
C=$(cd "$D"; timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
timeout ${SECS:-110} "$G" --headless --path "$D" --audio-driver Dummy --resolution 1280x800 $([ "$1" = trace ] && echo "--fixed-fps 60") -- "--shot=run${RUN:-7}_$1$2" "--size=1280x800" "${@:3}" 2>&1 | grep -E -A1 "STEP|TRACE|^   [a-z(A-Z)]+ +[0-9]|of the step|behind land|script |one blow|how many|SCRIPT ERROR|Parse Error" | grep -vE "^--|cleanup|leaked|^ERROR|backtrace"
