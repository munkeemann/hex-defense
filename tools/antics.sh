#!/bin/bash
# what the crowd does (antics.gd): how it answers blows, falls, comes out of the gate and passes its time.
# tools/antics.sh check                         rules of it, no window: after every blow, entrance and moment each of them is back in his place, nobody is left lying, floating or standing still (half a minute)
# tools/antics.sh cost [--parts --still]         what each part of it takes among 130 of them; with the two words: what it took before
# tools/antics.sh antics_blow,antics_dead@mangonel [WxH] [--parts --still]       software pictures (game/scripts/anticshow.gd): every kind side by side, one moment below the other -> out/hex_antics_*.png. --parts --still: as it was before
cd "$(dirname "$0")/.."; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(cd game; timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
if [ "$1" = cost ]; then
	(cd game; timeout ${SECS:-150} "$G" --headless --path . --fixed-fps 60 --audio-driver Dummy -- --anticscheck --cost --cold --keep=antics_$(basename "$(dirname "$PWD")") "${@:2}" 2>&1) | grep -E -A2 "^COST|SCRIPT ERROR" | grep -vE "^--|leaked|^ERROR|cleanup"; exit
fi
if [ "$1" = check ]; then
	O=$(cd game; timeout ${SECS:-150} "$G" --headless --path . --fixed-fps 60 --audio-driver Dummy -- --anticscheck --cold --keep=antics_$(basename "$(dirname "$PWD")") "${@:2}" 2>&1); echo "$O" | grep -E -A2 "^ok|^FAIL|^     [a-z]|SCRIPT ERROR|ANTICS|SHADER" | grep -vE "^--|_rid\b|dummy|leaked|^ERROR|backtrace"
	echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
	echo "$O" | grep -q "ANTICS failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }; exit 0
fi
W="$(cygpath -m "$PWD" | sed 's#^\([A-Za-z]\):#/mnt/\L\1#')"; R="${2:-1240x700}"; export MSYS_NO_PATHCONV=1; python tools/pack.py out/hits.pck
timeout ${SECS:-560} wsl.exe -d Ubuntu -e bash "$W/tools/antics_linux.sh" "$W" "$R" "$1" ${LP:-3} "${@:3}" 2>&1 | awk -f tools/errs.awk | grep -vE "^\s*$|WARNING: |SILENCE_ROOT|setup2|Godot Engine|Vulkan 1|screen size is bogus|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|leaked|Unreferenced|steady_locale" | head -${LINES_MAX:-60}
