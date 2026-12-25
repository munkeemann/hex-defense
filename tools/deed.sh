#!/bin/bash
# one tower with a file of its own (game/scripts/deed), without a window: its row, a short night without it and with it, every pick, switch, save, effects, its own check: tools/deed.sh watch_post     (about 15 seconds; several: a,b)
# tools/deed.sh watch_post worth [more words for tools/table.py worth]: what it is worth beside the others of its tier, damage for every 100 paid (a minute or two)
cd "$(dirname "$0")/../game"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; ID="$1"; shift
if [ "$1" = worth ]; then shift; cd ..; N=$(python -c "import json;print({1:'archer,pikes,mangonel',2:'ballista,hammer,rockets',3:'trebuchet,cannon,magma',4:'volcano,bastion,colossus'}[json.load(open('game/scripts/deed/${ID%%,*}.json',encoding='utf-8'))['row']['tier']])"); exec python tools/table.py worth --towers="$ID,$N" --seeds=1-2 "$@"; fi
C=$(timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -A1 -E "Error|BROKEN" | grep -vE "Could not (resolve|parse)|Cannot infer" | head -12; exit 1; }
O=$(timeout ${SECS:-90} "$G" --headless --path . --audio-driver Dummy -- --deed=$ID --cold --drafts 2>&1); echo "$O" | grep -E -A3 "^ok|^FAIL|^     |^DEED|SCRIPT ERROR|push_error|cannot be read" | grep -vE "^--|_rid|dummy|leaked|^ERROR|^\s+at: [a-z_]+ \((servers|core|scene|drivers)"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
echo "$O" | grep -q "DEED failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
