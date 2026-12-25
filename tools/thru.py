"""Who gets as far as the castle, from the runs of the bots (tools/table.py runs writes them to out/table_*.txt).
python tools/thru.py out/table_tollkeeperfair*.txt [--from=5]          for each commander: how many of each big kind came and how many got through, the two kings by themselves; and how many runs were won"""
import collections, glob, json, re, sys
FILES = [f for a in sys.argv[1:] if not a.startswith("--") for f in glob.glob(a)]; FROM = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--from=")), 5)
BIG = ["troll", "juggernaut", "lich", "champion", "wyvern", "river_troll"]; REST = ["goblin", "orc", "wolf_rider", "ironclad", "harpy", "sneak", "shade"]
who = collections.defaultdict(lambda: {"came": collections.Counter(), "thru": collections.Counter(), "won": 0, "runs": 0, "castle": 0, "dealt": collections.Counter()})
for f in FILES:
    k = re.search(r"table_([a-z]+?)(fair|good)\d+\.txt$", f.replace("\\", "/")); k = k[1] if k else f; w = who[k]
    for l in open(f, encoding="utf-8", errors="replace"):
        m = re.match(r"RUN .*?: (WON|FELL).*?damage (.*?), skills", l)
        if m:
            w["runs"] += 1; w["won"] += m[1] == "WON"
            for t, p in re.findall(r"(\w+) (\d+)%", m[2]): w["dealt"][t] += int(p)
        if "THRU " not in l: continue
        d = json.loads(l.split("THRU ", 1)[1])
        for part in ("came", "thru"):
            for x, n in d[part].items():
                if x == "boss": w[part]["king %d" % d["n"]] += n
                elif d["n"] >= FROM: w[part][x] += n
cols = BIG + ["king 6", "king 12"] + REST
print("%-12s %6s" % ("through", "won") + "".join("%13s" % c for c in cols))
for k, w in sorted(who.items()): print("%-12s %3d/%-2d" % (k, w["won"], w["runs"]) + "".join("%13s" % ("%d/%d %d%%" % (w["thru"][c], w["came"][c], 100 * w["thru"][c] / w["came"][c]) if w["came"][c] else "-") for c in cols))
for k, w in sorted(who.items()): print("%s damage: %s" % (k, " ".join("%s %d%%" % (t, p / max(1, w["runs"])) for t, p in w["dealt"].most_common(14))))
