#!/bin/bash
# may this build go to the owner? Every check there is, one line for each, no window: tools/all.sh          (the whole words of every check: out/all/<name>.txt)
#   tools/all.sh rules padcheck     only these          BUDGET=0: without the cost of a night at the end, which only warns
# Two run beside each other, as quietly as tools/quiet.py makes them. With OWNER_AWAY=1 (nobody sits at this computer) five. A check that fails is asked once more, alone: on a busy computer some come too late. If it holds then, its line says so.
cd "$(dirname "$0")/.."; D=out/all; mkdir -p $D; rm -f $D/*; T0=$(date +%s); export SECS=400; AT_ONCE=${AT_ONCE:-2}; [ "$OWNER_AWAY" = 1 ] && AT_ONCE=5
# name | how often it must say that nothing failed | seconds (0: it takes its own turn with quiet.py, inside another it would wait for itself) | command
LIST=("check|1|90|bash tools/check.sh"
	"rules|1|600|bash tools/rules.sh"
	"hits|1|0|bash tools/hits.sh check"
	"blows|1|200|bash tools/blows.sh"
	"panel|2|300|bash tools/panel.sh"
	"tally|1|900|bash tools/tally.sh"
	"start|1|420|bash tools/start.sh check"
	"runtest|1|450|bash tools/runtest.sh check"
	"barcheck|3|420|bash tools/barcheck.sh"
	"smoke|1|420|bash tools/smoke.sh"
	"soundtest|1|200|bash tools/soundtest.sh"
	"antics|1|200|bash tools/antics.sh check"
	"padcheck|1|420|bash tools/padcheck.sh"
	"keptcheck|1|300|bash tools/runtest.sh kept"
	"allycheck|1|300|bash tools/runtest.sh ally"
	"decks|1|200|env SECS=170 bash tools/bot.sh --decks")
[ -e tools/updatecheck.sh ] && LIST+=("updatecheck|2|300|bash tools/updatecheck.sh")
[ -e tools/drill.sh ] && LIST+=("drill|1|200|bash tools/drill.sh")
[ -e tools/foes.sh ] && LIST+=("foes|2|200|bash tools/foes.sh")
[ -e tools/water.sh ] && LIST+=("water|2|400|bash tools/water.sh")
[ -e tools/sites.sh ] && LIST+=("sites|1|200|bash tools/sites.sh" "siteplay|1|420|bash tools/sites.sh play")
[ -e tools/roads3.sh ] && LIST+=("roads3|0|240|bash tools/roads3.sh runs --seeds=6 --grow=6" "roads3play|1|600|env SECS=560 bash tools/roads3.sh play")
[ -e tools/towercheck.sh ] && LIST+=("towercheck|0|300|bash tools/towercheck.sh")
[ -e tools/addtower.py ] && LIST+=("addtower|0|60|python tools/addtower.py tools/towers/sample_net.json --dry")
[ -e tools/goods.sh ] && LIST+=("goods|1|300|bash tools/goods.sh")
[ -e tools/fixed.sh ] && LIST+=("fixed|1|200|bash tools/fixed.sh")
[ -e tools/trails.sh ] && LIST+=("trails|1|200|bash tools/trails.sh")
[ -e tools/ford.sh ] && LIST+=("ford|1|200|bash tools/ford.sh")
[ -e tools/tactics.sh ] && LIST+=("tactics|2|300|bash tools/tactics.sh")
[ -e tools/choice.sh ] && LIST+=("choice|1|400|bash tools/choice.sh")
[ -e tools/great.sh ] && LIST+=("great|1|300|bash tools/great.sh")
[ -e tools/hand.sh ] && LIST+=("hand|1|200|bash tools/hand.sh")
[ -e tools/brow.sh ] && LIST+=("brow|1|120|bash tools/brow.sh")
[ -e tools/moon.sh ] && LIST+=("moon|1|200|bash tools/moon.sh")
[ -e tools/long.sh ] && LIST+=("long|1|300|bash tools/long.sh plans" "longrules|1|420|bash tools/long.sh rules" "longsave|1|460|bash tools/long.sh save" "longbar|1|300|bash tools/long.sh bar")
ask() { local n m s c q=(); IFS='|' read -r n m s c <<< "$1"; [ $s != 0 ] && q=(python tools/quiet.py $s); "${q[@]}" $c > $D/$n.txt 2>&1 < /dev/null; echo $? > $D/$n.code; }          # with nothing to read: wsl.exe would eat what this script still has to do
fault() {          # the first line that says what is wrong, nothing if all is well
	local n m s c l f; IFS='|' read -r n m s c <<< "$1"; f=$D/$n.txt; [ -e $D/$n.code ] || { echo "it was never asked"; return; }
	l=$(grep -m1 -E "^ *FAIL|SCRIPT ERROR|Parse Error|BROKEN" $f)
	if [ -z "$l" ] && { [ "$(cat $D/$n.code)" != 0 ] || [ $(grep -cE "failures: 0 *$|^0 failures|scripts broken: 0 *$" $f) -lt $m ]; }; then l=$(grep -m1 -E "stopped after|gave up|not finished|[Ee]rror" $f || echo "did not come to its end: $(grep -v "^ *$" $f | tail -n 1)"); fi
	echo "$l" | sed -E 's/^ *FAIL *//' | cut -c1-220; }
TODO=(); for q in "${LIST[@]}"; do [ $# = 0 ] || [[ " $* " == *" ${q%%|*} "* ]] && TODO+=("$q"); done
[ ${#TODO[@]} = 0 ] && { echo "FAILED: there is no such check"; exit 1; }
if [ "${TODO[0]%%|*}" = check ]; then ask "${TODO[0]}"; l=$(fault "${TODO[0]}"); [ -n "$l" ] && { echo "FAIL check: $l"; echo "FAILED: check"; exit 1; }; fi          # what does not read cannot run
for q in "${TODO[@]}"; do [ "${q%%|*}" = check ] && continue; while [ $(jobs -rp | wc -l) -ge $AT_ONCE ]; do wait -n; done; ask "$q" & done; wait
FAILED=""
for q in "${TODO[@]}"; do n=${q%%|*}; l=$(fault "$q"); [ -z "$l" ] && { echo "OK $n"; continue; }
	cp $D/$n.txt $D/$n.first.txt 2> /dev/null; ask "$q"; l2=$(fault "$q")
	[ -z "$l2" ] && echo "OK $n          (only the second time, alone. The first time: $l)" || { echo "FAIL $n: $l2"; FAILED+=" $n"; }
done
if [ "${BUDGET:-1}" != 0 ] && [ $# = 0 ]; then          # what the scripts of a late night cost, in millionths of a second a frame: only a warning, for a busy computer makes it dearer
	q=(); tasklist 2> /dev/null | grep -q "League of Legends.exe" && q=(python tools/quiet.py 200); "${q[@]}" bash tools/stepcost.sh step 11 > $D/stepcost.txt 2>&1 < /dev/null
	awk '$1 == "step" { hot = $2 > 3000 || $4 > 4500 || $5 > 12000; seen = 1; printf "%s step cost: average %d, 95 of 100 under %d, worst %d us%s\n", hot ? "WARNING" : "OK", $2, $4, $5, hot ? " (should stay under 3000 / 4500 / 12000)" : "" } END { if (!seen) print "WARNING step cost: not measured, see out/all/stepcost.txt" }' $D/stepcost.txt
fi
S=$(($(date +%s) - T0)); echo "${#TODO[@]} checks, $((S / 60)) min $((S % 60)) s"
[ -n "$FAILED" ] && { echo "FAILED:$FAILED"; exit 1; }; echo "ALL GOOD"
