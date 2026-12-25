#!/bin/bash
# one bot in the long run, headless: tools/bot50.sh good 1 [--runs=1 more args]; out/<skill><seed>.txt
cd "$(dirname "$0")/../game"; mkdir -p ../out; S=$1; N=$2; shift 2; O=../out/$S$N${TAG}.txt
timeout ${SECS:-1500} "$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe" --headless --path . -- --bot --run --fifty --skill=$S --seed=$N --long "$@" > $O 2>&1
grep -a -m3 "SCRIPT ERROR" -A5 $O; grep -aE "^RUN|^SUM|^ +[0-9]+ |still" $O | cut -c1-${W:-330}
