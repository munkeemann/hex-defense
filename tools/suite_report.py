"""Writes out/suite/report.md from the results of one version (tools/suite.py report). It counts and proposes; it changes nothing in the game.
How sure a share is: the span that holds the true share in 95 of 100 cases (Wilson). A difference counts as FOUND only if the spans of the two groups do not touch; otherwise the page says so."""
import collections, glob, json, math, os, re, statistics as st, subprocess, time
WHO = ["marshal", "thane", "tollkeeper", "admiral", "druid"]; COLOR = dict(marshal="White, Marshal", thane="Red, Thane", tollkeeper="Black, Tollkeeper", admiral="Blue, Admiral", druid="Green, Druid"); BOTS = ["baby", "mama", "papa", "master"]; HOSTS = ["iron", "wings", "graves", "hidden"]
BOSS = ["troll_king", "iron_king", "wyvern_queen", "barrow_king", "shadow_king", "twin_ogres", "siege_turtle", "drowned_king", "rat_king"]; GREAT = ["hollow_king", "ash_wyrm", "night_mother"]
def wilson(k, n, z=1.96):
    if n == 0: return 0.0, 1.0
    p = k / n; m = (p + z * z / (2 * n)) / (1 + z * z / n); s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return max(0.0, m - s), min(1.0, m + s)
def share(k, n):
    if n == 0: return "no run"
    a, b = wilson(k, n); return "%d%% (%d of %d; %d to %d)" % (round(100 * k / n), k, n, round(100 * a), round(100 * b))
def cell(k, n): return "-" if n == 0 else "%d%% of %d" % (round(100 * k / n), n)
def mean(l): l = [x for x in l if x is not None]; return sum(l) / len(l) if l else 0.0
def spread(l): return st.stdev(l) / math.sqrt(len(l)) if len(l) > 1 else 0.0
def table(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"
def load(v, out):
    R = collections.defaultdict(list)
    for f in glob.glob(os.path.join(out, v, "*", "*.json")): d = json.load(open(f, encoding="utf-8")); R[d["layer"]].append(d)
    return R
def night(d, n): return next((r for r in d["sheet"] if r["n"] == n), None)
def held(d, n): return d["nights"] >= n
def RULES(here, v): return subprocess.run(["git", "-C", here, "log", "-1", "--format=%h (%s)", v, "--", "game/scripts", ":!game/scripts/bot*"], capture_output=True, text=True).stdout.strip()[:90]
def IDS(here):
    """The towers of each commander, as commanders.gd deals them."""
    s = open(os.path.join(here, "game", "scripts", "commanders.gd"), encoding="utf-8").read(); o = {}
    for w in WHO: m = re.search(r'^\t"%s": \{"name".*?"towers": \[(.*?)\]' % w, s, re.S | re.M); o[w] = re.findall(r'"(\w+)"', m[1]) if m else []
    return o
def HITS(here):
    """What one of each kind takes from the castle (Data.RUN.hit)."""
    s = open(os.path.join(here, "game", "scripts", "data.gd"), encoding="utf-8").read(); m = re.search(r'^\t"hit": \{(.*?)\}', s, re.M); return {k: int(n) for k, n in re.findall(r'"(\w+)": (\d+)', m[1])}
def whole_runs(F, say, faults, here):
    """Commander against host, boss and ally in the whole runs, and which enemies hurt the castle. Baby is left out of the first three: he falls before most of it."""
    X = [d for d in F if d["bot"] != "baby"]; nights = lambda d, i: [r for r in d["sheet"] if 10 * i < r["n"] <= 10 * i + 10]
    say("Commander against host, all players but Baby: chapters outlived of chapters begun, and in brackets what a night of it cost the castle on average.\n"); rows = []
    met = {(w, h): [(d, i) for d in X if d["who"] == w for i, q in enumerate(d["hosts"][:4]) if q == h and i > 0 and held(d, 10 * i)] for w in WHO for h in HOSTS}
    cost = lambda l: mean([r["lost"] for d, i in l for r in nights(d, i)])
    for w in WHO: rows.append([COLOR[w]] + ["%d of %d (-%.1f)" % (sum(held(d, 10 * i + 10) for d, i in met[(w, h)]), len(met[(w, h)]), cost(met[(w, h)])) if met[(w, h)] else "-" for h in HOSTS])
    say(table(["commander"] + HOSTS, rows)); rows = []
    say("Commander against boss, the same way: nights he outlived of nights the boss came (also when he came again), and what they cost.\n")
    for k in BOSS + GREAT:
        row = [k.replace("_", " ")]
        for w in WHO: x = [(d, r) for d in X if d["who"] == w for r in d["sheet"] if r["king"] == k]; row.append("%d of %d (-%d)" % (sum(held(d, r["n"]) for d, r in x), len(x), mean([r["lost"] for _, r in x])) if x else "-")
        rows.append(row)
    say(table(["boss"] + [COLOR[w] for w in WHO], rows)); hit = HITS(here); rows = []
    say("Which enemies take the castle's health (those who came through, times what one of them takes, a boss as 25; share of all of it).\n")
    for a, c in [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50)]:
        row = ["%d to %d" % (a, c)]
        for b in BOTS:
            n = collections.Counter()
            for d in F:
                if d["bot"] == b:
                    for r in d["sheet"]:
                        if a <= r["n"] <= c:
                            for k, m in r["thru"].items(): n[k] += m * hit.get(k, 25 if k == "boss" else 1)
            row.append(", ".join("%s %d%%" % (k.replace("_", " "), 100 * m / sum(n.values())) for k, m in n.most_common(4)) or "nobody")
        rows.append(row)
    say(table(["nights"] + [b.capitalize() for b in BOTS], rows))
    say("What the enemies who came through cost the castle in a night, on average, and in brackets on how many nights anybody came through. A run that is over is missing from later rows.\n"); rows = []
    for a, c in [(1, 5), (6, 10), (11, 15), (16, 20), (21, 30), (31, 40), (41, 50)]:
        row = ["%d to %d" % (a, c)]
        for b in BOTS: x = [r for d in F if d["bot"] == b for r in d["sheet"] if a <= r["n"] <= c]; row.append("-%.1f (%d of %d)" % (mean([r["lost"] for r in x]), sum(r["lost"] > 0 for r in x), len(x)) if x else "-")
        rows.append(row)
    say(table(["nights"] + [b.capitalize() for b in BOTS], rows)); rows = []
    say("Some towers are paid for with castle health. That is no danger the enemy brings, so it stands apart: what a night's payments took on average, and on how many nights of how many.\n")
    for w in WHO: rows.append([COLOR[w]] + ["-%.1f (%d of %d)" % (mean([r.get("paid", 0) for r in x]), sum(r.get("paid", 0) > 0 for r in x), len(x)) if x else "-" for b in BOTS for x in [[r for d in F if d["bot"] == b and d["who"] == w for r in d["sheet"]]]])
    say(table(["commander"] + [b.capitalize() for b in BOTS], rows))
def write(v, out, here):
    R = load(v, out); o = []; say = o.append; faults = []          # faults: (how grave, line, proposal)
    real = lambda l: [d for d in R[l] if "skipped" not in d]
    if not sum(len(x) for x in R.values()): print("no results of", v); return
    n = sum(len(real(l)) for l in R); say("# Balance report\n"); say("Version **%s**, written %s, %d runs, rules of the game as of %s. Baby, Mama and Papa are computer players (game/scripts/bot_mind.gd): how strong they are was set by hand, so a share of won runs says how hard the game is *for them*. Comparisons between commanders, hosts and bosses under the same player are the safer numbers.\n" % (v, time.strftime("%d %B, %H:%M"), n, RULES(here, v)))
    say("A number like `45% (9 of 20; 26 to 66)` means: 9 of 20 runs, and the true share lies between 26 and 66 with 95 per cent certainty.\n"); say("@@FAULTS@@")
    # ---- whole runs
    for l, title, aim in [("twelve", "Twelve nights: who wins", {"baby": 1 / 6, "mama": 0.5, "papa": 5 / 6, "master": 0.95}), ("fifty", "Fifty nights: who wins", {"baby": 0.0, "mama": 0.42, "papa": 0.75, "master": 0.95})]:
        J = real(l)
        if not J: continue
        say("## %s\n" % title); rows = []
        for w in WHO + [None]:
            row = [COLOR[w] if w else "**all**"]
            for b in BOTS: x = [d for d in J if d["bot"] == b and w in (None, d["who"])]; row.append(share(sum(d["won"] for d in x), len(x)))
            rows.append(row)
        if l == "fifty": rows.append(["all but the Marshal"] + [share(sum(d["won"] for d in x), len(x)) for b in BOTS for x in [[d for d in J if d["bot"] == b and d["who"] != "marshal"]]])
        rows.append(["wanted"] + ["%d%%" % round(100 * aim[b]) for b in BOTS]); say(table(["commander"] + [b.capitalize() for b in BOTS], rows))
        for b in BOTS:
            x = [d for d in J if d["bot"] == b]; a, c = wilson(sum(d["won"] for d in x), len(x)); p = sum(d["won"] for d in x) / max(len(x), 1)
            if x and not a <= aim[b] <= c: faults.append((abs(p - aim[b]) * 2.0, "%s wins %s of the runs of %s nights, wanted about %d%%." % (b.capitalize(), share(sum(d["won"] for d in x), len(x)), l, round(100 * aim[b])), "the toughness of the later nights (Run.tough, Long.tough) up or down by some 10 to 15% and measure again" if b != "baby" else "the first four nights: that is where he falls"))
            mid = [sum(d["won"] for d in x if d["who"] == w) / max(sum(d["who"] == w for d in x), 1) for w in WHO]; m = st.median(mid)
            if b != "baby":
                for w, q in zip(WHO, mid):
                    y = [d for d in x if d["who"] == w]; r = [d for d in x if d["who"] != w]; f1 = wilson(sum(d["won"] for d in y), len(y)); f2 = wilson(sum(d["won"] for d in r), len(r))
                    if y and abs(q - m) > 0.15: sure = f1[1] < f2[0] or f1[0] > f2[1]; faults.append((abs(q - m) * (1.6 if sure else 0.7), "%s with %s wins %s of the runs of %s nights; the other four together %s.%s" % (COLOR[w], b.capitalize(), share(sum(d["won"] for d in y), len(y)), l, share(sum(d["won"] for d in r), len(r)), "" if sure else " NOT PROVEN: the spans touch."), ("his first towers cheaper or stronger" if q < m else "his strongest tower (see the towers) dearer or weaker") + ", by one step, then measure again"))
        say("Nights held (middle run, and the lowest and highest quarter):\n"); rows = []
        for w in WHO: rows.append([COLOR[w]] + [("%d (%d to %d)" % (st.median(x), *[sorted(x)[int(len(x) * q)] for q in (0.25, 0.75)]) if x else "-") for b in BOTS for x in [[d["nights"] for d in J if d["bot"] == b and d["who"] == w]]])
        say(table(["commander"] + [b.capitalize() for b in BOTS], rows))
        if l == "fifty":
            say("How many reach the morning after night ...\n"); say(table(["player"] + [str(k) for k in (9, 19, 29, 39, 49, 50)], [[b.capitalize()] + [cell(sum(held(d, k) for d in x), len(x)) for k in (9, 19, 29, 39, 49, 50)] for b in BOTS for x in [[d for d in J if d["bot"] == b]]]))
        say("Where the runs end, and who still stood before the castle:\n"); end = collections.Counter(); who = collections.defaultdict(collections.Counter)
        for d in J:
            if not d["won"] and d["sheet"]: k = (d["bot"], d["sheet"][-1]["n"]); end[k] += 1; who[k].update({x for x in d["still"]})
        for b in BOTS:
            k = sorted([k for k in end if k[0] == b], key=lambda k: -end[k])[:5]
            if k: say("- %s: %s" % (b.capitalize(), "; ".join("night %d (%d times: %s)" % (q[1], end[q], ", ".join(x for x, _ in who[q].most_common(3))) for q in k)))
        say("")
    # ---- bosses
    B = real("boss")
    if B:
        say("## The mini boss of night 9\n"); say("From the same morning (after night 6) every player meets each of the nine. The number: how often the castle still stands after night 9, and in brackets what the night of the boss cost it on average.\n")
        rows = []; loss = lambda d: 100 if not held(d, 8) else (night(d, 9)["lost"] if night(d, 9) else 100)
        for k in BOSS: rows.append([k.replace("_", " ")] + ["%s (-%d)" % (cell(sum(held(d, 9) for d in x), len(x)), mean([loss(d) for d in x])) for b in BOTS for x in [[d for d in B if d["bot"] == b and d["bosses"][0] == k]]])
        say(table(["boss"] + [b.capitalize() for b in BOTS], rows))
        say("Commander against boss (Mama and Papa together, castle still standing after night 9; the lower, the harder):\n"); X = [d for d in B if d["bot"] != "baby"]; heat = {(w, k): [d for d in X if d["who"] == w and d["bosses"][0] == k] for w in WHO for k in BOSS}
        say(table(["commander"] + [k.replace("_", " ") for k in BOSS], [[COLOR[w]] + [cell(sum(held(d, 9) for d in heat[(w, k)]), len(heat[(w, k)])) for k in BOSS] for w in WHO]))
        of = lambda f: [d for d in X if f(d)]; rate = lambda x: sum(held(d, 9) for d in x) / max(len(x), 1); all_ = rate(X)
        for k in BOSS:
            x = of(lambda d: d["bosses"][0] == k); y = of(lambda d: d["bosses"][0] != k); a = wilson(sum(held(d, 9) for d in x), len(x)); c = wilson(sum(held(d, 9) for d in y), len(y))
            if x and (a[1] < c[0] or a[0] > c[1]): faults.append((abs(rate(x) - rate(y)) * 1.8, "The %s is %s than the other mini bosses: the castle stands after him in %s (the others %s)." % (k.replace("_", " "), "harder" if rate(x) < rate(y) else "easier", share(sum(held(d, 9) for d in x), len(x)), share(sum(held(d, 9) for d in y), len(y))), "his health (kings.gd) about %d%% %s" % (min(30, 10 + 50 * abs(rate(x) - rate(y))), "less" if rate(x) < rate(y) else "more")))
        for (w, k), x in heat.items():
            e = rate(of(lambda d: d["who"] == w)) + rate(of(lambda d: d["bosses"][0] == k)) - all_; a = wilson(sum(held(d, 9) for d in x), len(x))
            if x and a[1] < min(e, 1.0) - 0.05: faults.append(((e - rate(x)) * 1.3, "%s against the %s: %s, though his other bosses and that boss's other enemies would let one expect %d%%." % (COLOR[w], k.replace("_", " "), share(sum(held(d, 9) for d in x), len(x)), 100 * min(e, 1)), "give %s one early tower that answers him, or a weaker weakness" % w))
    # ---- hosts
    H = real("host")
    if H:
        say("## The four hosts\n"); say("From the same morning (after night 6) through nights 10 to 19 against each host. Number: castle still stands after night 19 (Baby: after night 14).\n"); goal = lambda d: held(d, 14 if d["bot"] == "baby" else 19)
        say(table(["host"] + [b.capitalize() for b in BOTS], [[h] + [share(sum(goal(d) for d in x), len(x)) for b in BOTS for x in [[d for d in H if d["bot"] == b and d["hosts"][0] == h]]] for h in HOSTS]))
        X = [d for d in H if d["bot"] != "baby"]; heat = {(w, h): [d for d in X if d["who"] == w and d["hosts"][0] == h] for w in WHO for h in HOSTS}; rate = lambda x: sum(goal(d) for d in x) / max(len(x), 1); all_ = rate(X)
        say("Commander against host (Mama and Papa):\n"); say(table(["commander"] + HOSTS, [[COLOR[w]] + [share(sum(goal(d) for d in heat[(w, h)]), len(heat[(w, h)])) for h in HOSTS] for w in WHO]))
        for h in HOSTS:
            x = [d for d in X if d["hosts"][0] == h]; y = [d for d in X if d["hosts"][0] != h]; a = wilson(sum(map(goal, x)), len(x)); c = wilson(sum(map(goal, y)), len(y))
            if x and (a[1] < c[0] or a[0] > c[1]): faults.append((abs(rate(x) - rate(y)) * 1.8, "The host of %s is %s than the others: %s stand after night 19 (the others %s)." % (h, "harder" if rate(x) < rate(y) else "easier", share(sum(map(goal, x)), len(x)), share(sum(map(goal, y)), len(y))), "its share in the nights of its chapter, or the number that come, about %d%% %s" % (min(30, 10 + 50 * abs(rate(x) - rate(y))), "less" if rate(x) < rate(y) else "more")))
        for (w, h), x in heat.items():
            e = rate([d for d in X if d["who"] == w]) + rate([d for d in X if d["hosts"][0] == h]) - all_; a = wilson(sum(map(goal, x)), len(x))
            if x and a[1] < min(e, 1) - 0.05: faults.append(((e - rate(x)) * 1.4, "%s against the host of %s: %s, expected about %d%%." % (COLOR[w], h, share(sum(map(goal, x)), len(x)), 100 * min(e, 1)), "an ally or an early tower of his that answers it"))
        ally = collections.defaultdict(list)
        for d in X:
            for a in d.get("allies", [])[:1]: ally[(d["who"], a[0])].append(d)
        say("Commander and first ally (Mama and Papa, all hosts):\n"); say(table(["commander"] + [COLOR[a] for a in WHO], [[COLOR[w]] + ["-" if a == w else cell(sum(map(goal, ally[(w, a)])), len(ally[(w, a)])) for a in WHO] for w in WHO]))
    G = real("great")
    if G:
        say("## The great foe of night 50\n"); say("From the morning after night 47 of the runs that came so far, each great foe.\n"); X = [d for d in G]
        say(table(["great foe"] + [b.capitalize() for b in BOTS[1:]], [[k.replace("_", " ")] + [share(sum(d["won"] for d in x), len(x)) for b in BOTS[1:] for x in [[d for d in X if d["bot"] == b and d["bosses"][-1] == k]]] for k in GREAT]))
    F = real("fifty")
    if F:
        say("## Bosses and hosts in the whole runs of fifty\n"); say("Of those who reached the boss: how many the castle outlived, and what he had left when he fell or came through.\n"); rows = []
        for k in BOSS + GREAT:
            row = [k.replace("_", " ")]
            for b in BOTS: x = [(d, r) for d in F if d["bot"] == b for r in d["sheet"] if r["king"] == k]; row.append("%s (-%d)" % (cell(sum(held(d, r["n"]) for d, r in x), len(x)), mean([r["lost"] for _, r in x])) if x else "-")
            rows.append(row)
        say(table(["boss"] + [b.capitalize() for b in BOTS], rows)); rows = []
        for h in HOSTS:
            row = [h]
            for b in BOTS: x = [(d, i) for d in F if d["bot"] == b for i, q in enumerate(d["hosts"][:4]) if q == h and held(d, 10 * i + 9)]; row.append(cell(sum(held(d, 10 * i + 19) for d, i in x), len(x)))
            rows.append(row)
        say("Who began a chapter with that host and outlived it:\n"); say(table(["host"] + [b.capitalize() for b in BOTS], rows))
        whole_runs(F, say, faults, here)
    # ---- the towers
    for l, title in [("twelve", "twelve nights"), ("host", "nights 7 to 20"), ("fifty", "fifty nights")]:
        J = [d for d in real(l) if d["bot"] != "baby"]
        if not J: continue
        say("## Towers: %s, all players but Baby\n" % title); use = collections.Counter(); harm = collections.Counter(); gold = collections.Counter(); all_h = 0
        for d in J:
            s = sum(t[2] for t in d["towers"].values()) or 1; g = sum(t[1] for t in d["towers"].values()) or 1; all_h += 1
            for k, t in d["towers"].items(): use[k] += 1; harm[k] += t[2] / s; gold[k] += t[1] / g
        ids = sorted(use, key=lambda k: -harm[k]); say("Share of the harm set against share of the gold; `worth` over 1 does more than its price.\n")
        say(table(["tower", "in so many of the runs", "of the harm", "of the gold", "worth"], [[k.replace("_", " "), "%d%%" % (100 * use[k] / all_h), "%.1f%%" % (100 * harm[k] / all_h), "%.1f%%" % (100 * gold[k] / all_h), "%.1f" % (harm[k] / max(gold[k], 1e-6))] for k in ids[:18]]))
        say("What does the harm for each commander (own towers, allies' towers, ground traps together):\n"); say(table(["commander", "the five that do most"], [[COLOR[w], ", ".join("%s %d%%" % (k.replace("_", " "), 100 * n / max(len(x), 1)) for k, n in c.most_common(5))] for w in WHO for x in [[d for d in J if d["who"] == w]] for c in [sum((collections.Counter({k: t[2] / (sum(q[2] for q in d["towers"].values()) or 1) for k, t in d["towers"].items()}) for d in x), collections.Counter())]]))
        rest = [k.replace("_", " ") for k in ids if use[k] <= max(1, all_h * 0.03)]; say("Built in at most 3 of 100 runs: %s. \n" % (", ".join(rest) or "none")); say("Of their OWN towers these stand at the end of at most one run in twenty:\n"); own = IDS(here)
        for w in WHO: x = [d for d in J if d["who"] == w]; say("- %s: %s" % (COLOR[w], ", ".join(k.replace("_", " ") for k in own[w] if sum(k in d["towers"] for d in x) <= len(x) / 20) or "none"))
        say("")
        for k in ids[:6]:
            if harm[k] / all_h > 0.2: faults.append((1.5 * harm[k] / all_h, "%s does %d%% of all harm in %s (for %d%% of the gold) and stands in %d%% of the runs." % (k.replace("_", " ").capitalize(), 100 * harm[k] / all_h, title, 100 * gold[k] / all_h, 100 * use[k] / all_h), "its harm or reach one step down (tools/table.py shows what a coin buys), or a second tower of that job made better"))
    # ---- the killing ground
    say("## The killing ground\n"); say("Averages over the nights. *Best tower*: its share of the night's harm. *Never strike*: towers with a weapon that did nothing all night. *Best twelve hexagons*: the share of the harm on the best stretch of twelve hexagons of one road. *Out of reach*: the share of the road no tower with a weapon covers, and the share of the time enemies walk there.\n"); rows = []
    for l, spans in [("twelve", [(1, 6), (7, 12)]), ("host", [(10, 19)]), ("fifty", [(1, 10), (11, 20), (21, 35), (36, 50)])]:
        for a, c in spans:
            for b in BOTS:
                x = [r for d in real(l) if d["bot"] == b for r in d["sheet"] if a <= r["n"] <= c and r.get("guns")]
                if len(x) > 5: rows.append([b.capitalize(), "%d to %d (%s)" % (a, c, l), len(x), "%d%%" % mean([r["best"] for r in x]), "%.1f of %.1f" % (mean([r["still"] for r in x]), mean([r["guns"] for r in x])), "%d%%" % mean([r["zone"] for r in x]), "%d%% of the road, %d%% of the time" % (mean([r["bare"] for r in x]), mean([r["free"] for r in x])), "%d" % mean([r["road_all"] for r in x])])
    say(table(["player", "nights", "nights counted", "best tower", "never strike", "best twelve hexagons", "out of reach", "hexagons of road"], rows)); late = [r for d in real("fifty") if d["bot"] == "papa" for r in d["sheet"] if r["n"] >= 21]
    if len(late) > 20 and mean([r["zone"] for r in late]) > 60: faults.append((0.9, "One killing ground is enough to the end: from night 21 on Papa does %d%% of the harm on the best twelve hexagons, and enemies walk %d%% of the time where no tower reaches." % (mean([r["zone"] for r in late]), mean([r["free"] for r in late])), "the pace out of the gate (Long.STORM) or bosses that lame the busiest stretch; a question of design, not of one number"))
    # ---- does one tower do it all? (the owner's own run of 26 December: from night 11 on nearly every night, by the newest one at the gate)
    L = real("fifty")
    if any("deep" in r for d in L for r in d["sheet"]):
        say("## One tower for all of it?\n"); say("Fifty nights, by ten nights. *Best tower*: its share of a night's harm, the average, and in how many nights it was more than half and more than two thirds. *Hands*: how many towers did at least a twentieth. *Half of the harm*: so many hexagons from the enemy gate half of it was done, and nine tenths.\n"); rows = []
        for b in BOTS:
            for a, c in [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50)]:
                x = [r for d in L if d["bot"] == b for r in d["sheet"] if a <= r["n"] <= c and r.get("guns") and len(r.get("deep", [])) == 2]
                if x: rows.append([b.capitalize(), "%d to %d" % (a, c), len(x), "%d%%" % mean([r["best"] for r in x]), "%d of %d" % (sum(r["best"] > 50 for r in x), len(x)), "%d of %d" % (sum(r["best"] > 66 for r in x), len(x)), "%.1f of %.1f" % (mean([r["five"] for r in x]), mean([r["guns"] for r in x])), "%d and %d of %d" % (mean([r["deep"][0] for r in x]), mean([r["deep"][1] for r in x]), mean([r["road_all"] for r in x]))])
        say(table(["player", "nights", "nights counted", "best tower", "over half", "over two thirds", "hands", "half of the harm"], rows))
    # ---- the stores
    say("## Stores and economy by day\n"); say("Gold in hand when the horn sounds / wood / stone / mana, then idle workers, towers and castle rank.\n"); rows = []
    for l, days in [("twelve", (1, 3, 5, 7, 9, 12)), ("fifty", (10, 20, 30, 40, 50))]:
        for b in BOTS:
            for k in days:
                x = [r for d in real(l) if d["bot"] == b for r in [night(d, k)] if r]
                if len(x) > 2: rows.append([b.capitalize(), "%d (%s)" % (k, l), len(x), "%d / %d / %d / %d" % tuple(mean([r["left"][i] for r in x]) for i in range(4)), "%.1f" % mean([r["idle"] for r in x]), "%.1f" % mean([r["towers"] for r in x]), "%.1f" % mean([r["lvl"] for r in x]), "%.1f" % mean([r["rank"] for r in x])])
    say(table(["player", "day", "runs", "stores", "idle", "towers", "their level", "rank"], rows)); rows = []
    for w in WHO: rows.append([COLOR[w]] + ["%d" % mean([r["left"][0] for d in real("twelve") + F if d["bot"] == b and d["who"] == w for r in d["sheet"] if 5 <= r["n"] <= 12]) for b in BOTS])
    say("Gold left over by commander, days 5 to 12:\n"); say(table(["commander"] + [b.capitalize() for b in BOTS], rows))
    # ---- the head of the page
    faults.sort(key=lambda f: -f[0]); top = ["## The clearest imbalances\n"]
    for i, f in enumerate(faults[:5]): top.append("%d. %s  \n   *Proposal:* %s." % (i + 1, f[1], f[2]))
    if len(faults) > 5: top.append("\nFurther ones, smaller:\n"); top += ["- %s *Proposal:* %s." % (f[1], f[2]) for f in faults[5:14]]
    if not faults: top.append("Nothing stands out from chance yet.")
    say("## What was played\n"); say(table(["layer", "runs", "not played, because the castle had fallen before"], [[l, len(real(l)), len(R[l]) - len(real(l))] for l in ["twelve", "state", "boss", "host", "fifty", "great"] if R[l]])); say("Whoever looks at twenty pairs at once finds one that stands out by chance: a single pair is a hint, a whole row or column is a finding. A run that fell before the state was put aside is missing from the trials of bosses and hosts, so those numbers speak of runs that went well until then.\n")
    t = "\n".join(o).replace("@@FAULTS@@", "\n".join(top) + "\n"); open(os.path.join(out, "report.md"), "w", encoding="utf-8").write(t); open(os.path.join(out, "report_%s.md" % v), "w", encoding="utf-8").write(t); print("out/suite/report.md: %d runs of %s, %d findings" % (n, v, len(faults)))
