#!/bin/bash
# How hard the start is: matches that were really played on the Deck (tools/starts), replayed under today's numbers, and three plans side by side: all gold into towers, half of it, most of it into works.
#   tools/start.sh                     the first valley           tools/start.sh --run      the first six nights of growing valleys
#   (tools/starts/plans: six made-up starts of somebody who puts everything into Pike Walls and Mangonels; they give more orders than they can pay for, on purpose)
#   tools/start.sh check               does the first valley still hold what it promises? (half a minute)
#   MATCHES=<folder> tools/start.sh    other matches to replay    RUNS=6 DAYS=6    SLOW=4: so many times as long for each match, for a computer that is busy
cd "$(dirname "$0")/.."; O=$(mktemp -d); trap 'rm -rf "$O"' EXIT; R=${RUNS:-6}; S=${SLOW:-1}; C=""; [ "$1" = check ] && { C=1; shift; }
L=$(ls "${MATCHES:-tools/starts}"/*.jsonl 2> /dev/null | while read f; do grep -q "the first valley" "$f" && cygpath -am "$f"; done | tail -n 8 | paste -sd,)
SECS=5 bash tools/bot.sh --runs=0 --days=1 > "$O/read" 2>&1; grep -E "SCRIPT ERROR|BROKEN|Error at" "$O/read" && exit 1; rm -f "$O/read"; export READ=1          # the scripts are read once, not by each of the twenty side by side
if [ "$1" != "--run" ] && [ -n "$L" ]; then
	SECS=$((75*S)) bash tools/bot.sh "--replay=$L" --then=fair > "$O/0played" 2>&1 &
	SECS=$((75*S)) bash tools/bot.sh "--replay=$L" --then=fair --but=farm > "$O/0played+farm" 2>&1 &
	[ -n "$C" ] && for i in 1 2 3 4; do SECS=$((100*S)) bash tools/bot.sh "--replay=$L" --then=fair --dice=$i > "$O/0dice$i" 2>&1 & SECS=$((100*S)) bash tools/bot.sh "--replay=$L" --then=fair --but=farm --dice=$i > "$O/0farm$i" 2>&1 & done          # what the bot does afterwards hangs on dice: five throws, not one
	SECS=$((75*S)) bash tools/bot.sh "--replay=$(ls tools/starts/plans/*.jsonl | while read f; do cygpath -am "$f"; done | paste -sd,)" > "$O/0plans" 2>&1 &
fi
for sk in fair good; do for s in 0 0.45 0.8; do
	SECS=$((110*S)) bash tools/bot.sh $1 --days=${DAYS:-6} --long --skill=$sk --share=$s --runs=$R > "$O/1$sk$s" 2>&1 &
	[ $(jobs -r | wc -l) -ge 6 ] && wait -n
done; done; wait
[ -z "$C" ] && { for f in "$O"/*; do echo "== $(basename $f | cut -c2-)"; cat "$f"; done; exit; }
python -X utf8 - "$(cygpath -am "$O")" $R <<'P'
import re,sys
from pathlib import Path
o=Path(sys.argv[1]); runs=int(sys.argv[2]); bad=0
def ok(c,t):
    global bad; bad+=not c; print(('  ok   ' if c else '  FAIL ')+t)
def games(f):          # [won, [castle after each night]]
    out=[]
    for l in (o/f).read_text('utf-8','replace').splitlines():
        if re.match(r'RE(PLAY|SULT) ',l): out.append([l.split(':')[-1].split(',')[0].strip()=='WON',[]])
        m=re.search(r'castle \d+->(\d+)',l)
        if m and out: out[-1][1].append(int(m[1]))
    return out
won=lambda g:sum(x[0] for x in g); mean=lambda g:sum(x[1][-1] if x[0] else 0 for x in g)/max(len(g),1)
wrong=[f.name[1:]+': '+l.strip()[:120] for f in sorted(o.iterdir()) for l in f.read_text('utf-8','replace').splitlines() if f.name!='0plans' and re.search(r'SCRIPT ERROR|cannot read|COULD NOT: (?!(farm(, )?)+$)',l)]
ok(not wrong,'every order of the matches could be given, no script error %s'%(wrong or ''))
z=games('0plans'); ok(len(z)==6 and all(x[0] for x in z),'all gold into Pike Walls (and Mangonels) at ordinary places, both roads watched: %d of %d won, castle %s'%(won(z),len(z),[x[1][-1] for x in z]))
p=games('0played'); q=games('0played+farm')
ok(len(p)==4 and len(q)==4,'four real starts replayed')
if bad: print('START failures: %d'%bad); sys.exit(1)
D=[p]+[games('0dice%d'%i) for i in (1,2,3,4)]; after=lambda g:(g[1]+[0,0,0])[1]; low=[after(g[0]) for g in D if g]; high=[after(x) for g in D for x in g[1:]]
ok(all(len(g)==4 for g in D) and all(g[0][1][0]<=65 for g in D) and sum(low)/len(low)<=sum(high)/len(high)-8,'one archer and three works on the first day are greedy: after the second night the castle is at %d, with two towers at %d (five throws of the dice: %s)'%(sum(low)/len(low),sum(high)/len(high),low))
ok(all(x[0] for g in D for x in g[1:]),'and whoever builds two towers wins, whatever the dice say: %d of %d'%(sum(x[0] for g in D for x in g[1:]),len(high)))
ok(all(x[0] and len(x[1])==3 and x[1][1]>=60 for x in p[1:]),'two towers a day hold the second night well and can win: %s'%[x[1] for x in p[1:]])
Q=[q]+[games('0farm%d'%i) for i in (1,2,3,4)]; w,n=[sum(mean(g[1:]) for g in G)/len(G) for G in (Q,D)]
ok(all(len(g)==4 for g in Q) and w>n-10 and all(x[0] for g in Q for x in g[1:]),'one farm on the first day costs nothing by night 3: the castle ends at %d instead of %d, and every match is won (five throws: %s and %s)'%(w,n,[round(mean(g[1:])) for g in Q],[round(mean(g[1:])) for g in D]))          # over twenty throws a farm is worth +1.7, give or take 2.9: three nights are too few to see it pay in walls, so its pay is looked at in gold
F=re.search(r'"farm": \{.*?"gives": \{"gold": (\d+)\}, "cost": \{"gold": (\d+), "wood": (\d+)\}',Path('game/scripts/data.gd').read_text('utf-8')); ok(F and 2*int(F[1])>=int(F[2])+int(F[3]),'and it has paid for itself after two dawns')
for sk in ('fair','good'):
    a,b,c=[games('1'+sk+s) for s in ('0','0.45','0.8')]
    ok(len(a)==len(b)==len(c)==runs,'%s: all %d matches of every plan came to an end'%(sk,runs))
    ok(a and won(a)==len(a),'%s, all gold into towers: %d of %d won, castle %d'%(sk,won(a),len(a),mean(a)))
    ok(b and won(b)>=len(b)*.6,'%s, half and half: %d of %d won, castle %d'%(sk,won(b),len(b),mean(b)))
    print('       (not judged) %s, most into works: %d of %d won, castle %d, after the second night %s'%(sk,won(c),len(c),mean(c),[x[1][1] for x in c if len(x[1])>1]))
print('START failures: %d'%bad); sys.exit(bad>0)
P
