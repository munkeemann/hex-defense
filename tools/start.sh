#!/bin/bash
# How hard the start is: matches that were really played on the Deck (tools/starts), replayed under today's numbers, and three plans side by side: all gold into towers, half of it, most of it into works.
#   tools/start.sh                     the first valley           tools/start.sh --run      the first six nights of growing valleys
#   (tools/starts/plans: six made-up starts of somebody who puts everything into Pike Walls and Mangonels; they give more orders than they can pay for, on purpose)
#   tools/start.sh check               does the first valley still hold what it promises? (half a minute)
#   MATCHES=<folder> tools/start.sh    other matches to replay    RUNS=6 DAYS=6
cd "$(dirname "$0")/.."; O=$(mktemp -d); trap 'rm -rf "$O"' EXIT; R=${RUNS:-6}; C=""; [ "$1" = check ] && { C=1; shift; }
L=$(ls "${MATCHES:-tools/starts}"/*.jsonl 2> /dev/null | while read f; do grep -q "the first valley" "$f" && cygpath -am "$f"; done | tail -n 8 | paste -sd,)
if [ "$1" != "--run" ] && [ -n "$L" ]; then
	SECS=75 bash tools/bot.sh "--replay=$L" --then=fair > "$O/0played" 2>&1 &
	SECS=75 bash tools/bot.sh "--replay=$L" --then=fair --but=farm > "$O/0played+farm" 2>&1 &
	SECS=75 bash tools/bot.sh "--replay=$(ls tools/starts/plans/*.jsonl | while read f; do cygpath -am "$f"; done | paste -sd,)" > "$O/0plans" 2>&1 &
fi
for sk in fair good; do for s in 0 0.45 0.8; do
	SECS=110 bash tools/bot.sh $1 --days=${DAYS:-6} --long --skill=$sk --share=$s --runs=$R > "$O/1$sk$s" 2>&1 &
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
ok(not p[0][0] or p[0][1][-1]<=25,'one archer and three works on the first day are too greedy, it is lost or hangs by a thread: %s'%p[0][1])
ok(all(x[0] and len(x[1])==3 and x[1][1]>=60 for x in p[1:]),'two towers a day hold the second night well and can win: %s'%[x[1] for x in p[1:]])
ok(mean(q[1:])>mean(p[1:])+5,'one farm on the first day pays: the castle ends at %d instead of %d'%(mean(q[1:]),mean(p[1:])))
for sk in ('fair','good'):
    a,b,c=[games('1'+sk+s) for s in ('0','0.45','0.8')]
    ok(len(a)==len(b)==len(c)==runs,'%s: all %d matches of every plan came to an end'%(sk,runs))
    ok(a and won(a)==len(a),'%s, all gold into towers: %d of %d won, castle %d'%(sk,won(a),len(a),mean(a)))
    ok(b and won(b)>=len(b)*.6,'%s, half and half: %d of %d won, castle %d'%(sk,won(b),len(b),mean(b)))
    print('       (not judged) %s, most into works: %d of %d won, castle %d, after the second night %s'%(sk,won(c),len(c),mean(c),[x[1][1] for x in c if len(x[1])>1]))
print('START failures: %d'%bad); sys.exit(bad>0)
P
