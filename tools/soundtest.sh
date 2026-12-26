#!/bin/bash
# what the player can hear, proved without hearing it, no window: tools/soundtest.sh          the two volumes and their file, a file for every sound, the deaths, the notes, the quiet after the horn, the themes and their switching, the seams of the loops (a minute and a half), the voices of the enemies and who of 130 is heard; then what the files themselves promise
#   tools/soundtest.sh fight 11 [--towers=24] [--speed=3]     a real night of day 11 with everything that sounds in it -> out/fight11.json, then how loud each of them is in it beside the music and the others (a minute and a half). OLD=<out/fight11.json of another copy>: and beside that one, for the ear in out/listen
#   tools/soundtest.sh cost 11 [--foes=130] [--deck] [--mute]     what the sounds cost the scripts of a night
#   tools/soundtest.sh trace 11 [--mute]                          a night that sounds goes line for line like a silent one
cd "$(dirname "$0")/.."; ME=$(basename "$PWD"); G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out
C=$(cd game; timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
HUSH="^$|still in use|core/object/object.cpp|core/io/resource.cpp|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|leaked|Unreferenced"
if [ "$1" = fight ]; then
	timeout ${SECS:-170} "$G" --headless --path game --script res://soundcheck.gd -- --run --seed=4 --keep=sound_$ME --fight=$2 "--into=$(cygpath -m "$PWD")/out/fight$2.json" "${@:3}" 2>&1 | grep -E -A1 "FIGHT|SCRIPT ERROR|Parse Error"; python tools/sounds.py --fight out/fight$2.json; python tools/make_sfx.py --night out/fight$2.json $OLD; exit; fi
if [ "$1" = cost ] || [ "$1" = trace ]; then
	timeout ${SECS:-170} "$G" --headless --path game --script res://soundcheck.gd $([ "$1" = trace ] && echo "--fixed-fps 60") -- --run --seed=7 --keep=sound_$ME --$1=$2 "${@:3}" 2>&1 | grep -E -A1 "COST|TRACE|STEP|^   (step|ALL) |SCRIPT ERROR|Parse Error" | grep -v "^--"; exit; fi
O=$(timeout ${SECS:-200} "$G" --headless --path game --script res://soundcheck.gd -- --x "$@" 2>&1); echo "$O" | grep -vE "$HUSH"
echo "$O" | grep -qE "SCRIPT ERROR|No loader|Failed loading" && { echo "FAIL an error, see above"; exit 1; }
echo "$O" | grep -qE "failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
python tools/make_sfx.py --check | grep -E "FAIL|measured"; A=${PIPESTATUS[0]}; python tools/sounds.py --check | grep -E "FAIL|promise"; exit $((A + PIPESTATUS[0]))
