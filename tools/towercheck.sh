#!/bin/bash
# plays a designed tower in a copy of the game, no window: tools/towercheck.sh net.tower.json [more.json ...]     (no file = the sample, tools/towers/sample_net.json, once for each commander; about half a minute for each)
# tools/towercheck.sh painted: the sample with a range painted by hand
# the game itself stays as it is. SMALL=1: on the Steam Deck's screen. KEEP=1: leaves the copy in out/tower_<this copy>, to try more there, for example tools/runtest.sh bots 1 2 only-net_thrower
D=$(cd "$(dirname "$0")/.." && pwd); G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; F=(); [ "$1" = painted ] && { PAINTED=1; shift; }; for f in "$@"; do F+=("$(realpath "$f")"); done
T="$D/out/tower_$(basename "$D")"; case "$T" in */out/tower_*) rm -rf "$T";; *) exit 1;; esac; mkdir -p "$T/art" "$T/out"; cp -r "$D/game" "$D/tools" "$T/"; cp "$D"/art/*.py "$T/art/"
cd "$T"; python tools/addtower.py --test > test.txt || BAD=1; grep -E "^FAIL|failures" test.txt
if [ ${#F[@]} = 0 ]; then for w in marshal thane; do python tools/addtower.py --sample $([ $w = thane ] && echo --thane) $([ "$PAINTED" ] && echo --painted) > $w.json; [ $(wc -c < $w.json) -lt 9 ] || F+=("$T/$w.json"); done
	[ ${#F[@]} = 2 ] && sed -i 's/"id": "\([a-z_]*\)", "name": "\([^"]*\)"/"id": "\1_2", "name": "\2 II"/' thane.json          # two towers in one game need two names
	[ ${#F[@]} = 0 ] && { cd "$D"; rm -rf "$T"; echo "every tier is full, nothing more to play. TOWERCHECK failures: 0"; exit 0; }; fi
python tools/addtower.py "${F[@]}" || { cd "$D"; [ "$KEEP" ] || rm -rf "$T"; echo "TOWERCHECK failures: 1 (it does not fit)"; exit 1; }
# each commander has his own bar, so one game for each
O=""; for w in marshal thane; do
	I=$(python -c "import json,sys; l=[json.load(open(f, encoding='utf-8-sig')) for f in sys.argv[2:]]; print(','.join(d['id'] for d in l if (d.get('commander') or 'marshal') == sys.argv[1]))" $w "${F[@]}" | tr -d '\r'); [ "$I" ] || continue; echo "== $w: $I"
	P=$(timeout ${SECS:-150} "$G" --headless --path game --resolution $([ "$SMALL" ] && echo 1280x800 || echo 1600x900) -- --towercheck=$I --commander=$w --keep=towercheck_$(basename "$D") $([ "$SMALL" ] && echo "--deck --pad") 2>&1); O+="$P"
	echo "$P" | grep -vE "^\s*$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced|resources still in use|resource.cpp|object.cpp"
	echo "$P" | grep -q "TOWERCHECK failures: 0" || BAD=1; done
cd "$D"; [ "$KEEP" ] || rm -rf "$T"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }
[ -z "$BAD" ] || { echo "FAIL not finished, or with failures"; exit 1; }
