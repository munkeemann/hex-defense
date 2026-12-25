#!/bin/bash
# three others for gold, the floor under three decrees, the wager at dusk, no window: tools/choice.sh [1280x800]      (about a minute)
cd "$(dirname "$0")/.."; ME=$(basename "$PWD"); cd game; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
O=$(timeout ${SECS:-280} "$G" --headless --path . --resolution ${1:-1600x900} -- --choicetest --ally=none --keep=choicetest_$ME --records=user://records_choice_$ME.cfg 2>&1); echo "$O" | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
