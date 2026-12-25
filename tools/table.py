"""The balance on one page, played by the bots in parts side by side; no window (while the owner plays: python tools/quiet.py 900 python tools/table.py ...).
python tools/table.py worth [--seeds=1-4] [--nights=4,9] [--level=1] [--towers=archer,pikes] [--picks=aab: these choices at every step]     damage for every 100 paid, each tower alone on its best places; frost by what it does for others
python tools/table.py runs  [--seeds=1-20] [--skill=good,fair] [--hard=1.0] [--commander=thane] [--three: Three Roads] [--fifty: the long run] [--ally=thane|none: always him, or nobody] [--like=owner] [--study=no|soon]             whole runs: how many are won, when the castle is raised, what money is left, who does the damage
worth also says what damage would bring each tower to its place: --base=2000 for tier 1, --step=1.2 for each tier above it; --write puts that into data.gd (half the way with --write=0.5). Then look again: a tower that kills everything in reach cannot show more.
--at-once=2: so many copies of the game side by side. Every part writes what it says to out/table_<part>.txt."""
import collections, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GODOT = os.path.expanduser("~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe")
A = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[2:]); what = sys.argv[1] if len(sys.argv) > 1 else "worth"
def seeds(t): return [s for p in t.split(",") for s in (range(int(p.split("-")[0]), int(p.split("-")[1]) + 1) if "-" in p else [int(p)])]
def play(jobs, at_once):
    """jobs: [(name, [args])]; gives back the lines each has said."""
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); wait = list(jobs); on = []; said = {}
    while wait or on:
        while wait and len(on) < at_once:
            n, a = wait.pop(0); f = open(os.path.join(HERE, "out", "table_%s.txt" % n), "w+", encoding="utf-8", errors="replace"); on.append((n, f, subprocess.Popen([GODOT, "--headless", "--path", os.path.join(HERE, "game"), "--", "--bot"] + a, stdout=f, stderr=subprocess.STDOUT)))
        time.sleep(0.3)
        for x in on[:]:
            if x[2].poll() is None: continue
            x[1].seek(0); said[x[0]] = x[1].read().splitlines(); x[1].close(); on.remove(x)
            if any("SCRIPT ERROR" in l for l in said[x[0]]): print("!! a script error in out/table_%s.txt" % x[0])
    return said
def towers():
    t = open(os.path.join(HERE, "game/scripts/data.gd"), encoding="utf-8").read(); o = collections.OrderedDict()
    for m in re.finditer(r'^\t"(\w+)": \{"tier": (\d).*?"cost": \{(.*?)\}.*?"shape": "(\w+)"', t, re.M): o[m[1]] = (int(m[2]), sum(int(x) for x in re.findall(r": (\d+)", m[3])), m[4])
    for i, d in own().items(): o[i] = (d["row"]["tier"], sum(d["row"]["cost"].values()), i if len(d["cells"]) > 1 else "dot")
    return o
def own(): d = os.path.join(HERE, "game/scripts/deed"); return {f[:-5]: json.load(open(os.path.join(d, f), encoding="utf-8")) for f in sorted(os.listdir(d)) if f.endswith(".json")}          # towers with a file of their own
def cold(): return set(re.findall(r'^\t"(\w+)": \{"tier".*"kind": "frost"', open(os.path.join(HERE, "game/scripts/data.gd"), encoding="utf-8").read(), re.M))          # they slow: judged by what they do for others
def worth():
    T = towers(); S = seeds(A.get("seeds", "1-4")); n = int(A.get("at-once", 2)); jobs = []
    for i, part in enumerate(S): jobs.append(("worth%d" % part, ["--table", "--seed=%d" % part, "--runs=1", "--nights=" + A.get("nights", "4,9"), "--level=" + A.get("level", "1"), "--picks=" + A.get("picks", "")] + (["--towers=" + A["towers"]] if "towers" in A else [])))
    got = collections.defaultdict(lambda: collections.defaultdict(list)); more = collections.defaultdict(list)
    for l in sum(play(jobs, n).values(), []):
        m = re.match(r"WORTH (\w+) night (\d+) seed \d+: (\d+) paid, (-?\d+) damage of \d+, (-?\d+) for every 100 \| (\d+) on (\d+) hexagons, ([\d.]+) of road", l)
        if m: got[m[1]][int(m[2])].append((int(m[3]), int(m[4]))); more[m[1]].append((int(m[7]) / max(int(m[6]), 1), float(m[8])))
    nights = sorted({n for g in got.values() for n in g}); val = lambda l: 100.0 * sum(d for p, d in l) / max(sum(p for p, d in l), 1); mean = {}; print("damage for every 100 paid, level %s, %d valleys" % (A.get("level", "1"), len(S)))
    for t in T:
        if t in got: mean[t] = sum(val(got[t][n]) for n in nights) / len(nights)
    print("%-10s %4s %5s %-9s %s %7s %7s %6s" % ("tower", "tier", "price", "ground", " ".join("night%2d" % n for n in nights), "mean", "a hex", "road"))
    for t in mean: tier, price, shape = T[t]; size = more[t][0][0]; print("%-10s %4d %5d %-9s %s %7d %7d %6.1f" % (t, tier, price, shape, " ".join("%7d" % val(got[t][n]) for n in nights), mean[t], mean[t] * price / 100 / size, sum(x[1] for x in more[t]) / len(more[t])))
    base = float(A.get("base", 2000)); step = float(A.get("step", 1.2)); half = float(A.get("write", 0)); p = os.path.join(HERE, "game/scripts/data.gd"); text = open(p, encoding="utf-8", newline="").read(); say = []
    for t in mean:
        if t in cold() or t in own(): continue
        r = re.search(r'(\t"%s": \{"tier".*?"dmg": )([\d.]+)' % t, text); now = float(r[2]); aim = base * step ** (T[t][0] - 1); new = now * (aim / max(mean[t], 1)) ** (half or 1); new = round(new, 1) if new < 20 else float(round(new)); say.append("%s %g -> %g" % (t, now, new))
        if half: text = text[:r.start(2)] + ("%.1f" % new) + text[r.end(2):]
    print("damage for %d in tier 1 and %.2f times as much for each tier above: %s%s" % (base, step, ", ".join(say), "  (written)" if half else ""))
    if half: open(p, "w", encoding="utf-8", newline="").write(text)
    last = 0
    for k in range(1, 5):
        l = [mean[t] for t in mean if T[t][0] == k and t not in cold()]
        if l: m = sum(l) / len(l); print("tier %d: mean %d%s, the best %.2f times the worst (frost apart)" % (k, m, ", %+d%% on the tier below" % (100 * m / last - 100) if last else "", max(l) / max(min(l), 1))); last = m
def runs():
    S = seeds(A.get("seeds", "1-20")); n = int(A.get("at-once", 2)); size = max(1, min(4, len(S) // n)); jobs = []; more = ["--%s=%s" % (k, A[k]) for k in ("hard", "land", "cards", "commander", "ally", "like", "study") if k in A] + (["--block"] if "block" in A else []) + ["--long"] + (["--three"] if "three" in A else []) + (["--fifty"] if "fifty" in A else []) + (["--days=" + A["days"]] if "days" in A else []); who = ("three" if "three" in A else "fifty" if "fifty" in A else "") + A.get("commander", "") + A.get("like", "") + A.get("study", "") + (("with" + A["ally"]) if "ally" in A else "")
    for sk in A.get("skill", "good,fair").split(","):
        for i in range(0, len(S), size): p = S[i:i + size]; jobs.append((who + "%s%d" % (sk, p[0]), ["--run", "--skill=" + sk, "--seed=%d" % p[0], "--runs=%d" % len(p)] + more))
    said = play(jobs, n)
    for sk in A.get("skill", "good,fair").split(","):
        R = []; share = collections.Counter(); ranks = collections.defaultdict(list); left = []; nights = []; built = []; fell = collections.Counter(); gold = collections.defaultdict(list); ms = []; deals = []; idle = []; learnt = []
        for name, lines in said.items():
            if not re.fullmatch(re.escape(who + sk) + r"\d+", name): continue
            for l in lines:
                m = re.match(r"RUN \S+ seed (\d+): (WON|FELL after) (\d+) nights, castle (\d+), longest night (\d+) s, ranks on day ([\d/]*), gold left (\d+) a day, (\d+) towers (\d+) works, damage (.*?), .*\((\d+) ms", l)
                if m:
                    R.append(m[2] == "WON"); nights.append(int(m[3])); left.append(int(m[7])); built.append((int(m[8]), int(m[9]))); ms.append(int(m[11]))
                    q = re.search(r"skills (.*?), sites .*?deals (\d+)/(\d+)/(\d+), idle ([\d/]+)", l); deals.append([int(x) for x in q.groups()[1:4]]); idle.append([int(x) for x in q[5].split("/")]); learnt.append(0 if q[1] == "none" else len(q[1].split()))
                    if m[2] != "WON": fell[int(m[3]) + 1] += 1
                    for i, d in enumerate(x for x in m[6].split("/") if x): ranks[i + 2].append(int(d))
                    for t, p in re.findall(r"(\w+) (\d+)%", m[10]): share[t] += int(p)
                m = re.match(r"\s+(\d+) \S+.*rank (\d), had (\d+)/(\d+)/(\d+)/(\d+), left (\d+)/(\d+)/(\d+)/(\d+)", l)
                if m: gold[int(m[1])].append([int(x) for x in m.groups()[6:10]])
        if not R: print(sk, "said nothing"); continue
        k = len(R); print("\n%s: %d of %d won (%d%%), fell in night %s; %.0f s a run" % (sk.upper(), sum(R), k, 100 * sum(R) / k, " ".join("%d:%d" % x for x in sorted(fell.items())), sum(ms) / k / 1000)); print("  castle raised on day: " + ", ".join("%s %.1f (%d-%d, %d of %d runs)" % (["", "", "Guard", "Crown", "Legends"][r], sum(d) / len(d), min(d), max(d), len(d), k) for r, d in sorted(ranks.items())))
        print("  at the end %.1f towers, %.1f work buildings; left at the horn, night by night (gold/wood/stone/mana): %s" % (sum(b[0] for b in built) / k, sum(b[1] for b in built) / k, "  ".join("%d:%s" % (n, "/".join("%d" % (sum(x[i] for x in g) / len(g)) for i in range(4))) for n, g in sorted(gold.items())))); print("  deals with the trader in a run: wood %.1f, stone %.1f, mana %.1f; skills learnt %.1f; workers idle at the horn: %s" % (*[sum(d[i] for d in deals) / k for i in range(3)], sum(learnt) / k, " ".join("%d:%.1f" % (n + 1, sum(d[n] for d in idle if len(d) > n) / max(1, sum(len(d) > n for d in idle))) for n in range(max(map(len, idle)))))); print("  damage: " + " ".join("%s %d%%" % (t, p / k) for t, p in share.most_common()))
if __name__ == "__main__": t = time.time(); {"worth": worth, "runs": runs}[what](); print("(%d s)" % (time.time() - t))
