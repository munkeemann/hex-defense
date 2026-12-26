"""Do Baby, Mama and Papa really play three ways? Reads the runs of twelve nights of this version (tools/suite.sh run twelve plays them; --seeds=2 is enough) and, if they are there, the trials of the bosses.
Every line says what it holds against what, ok or NOT SO; the last line counts. It also looks into their scripts for words of things a player cannot see."""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import suite
v = suite.A.get("version") or suite.version(); R = collections.defaultdict(list); BOSS = collections.defaultdict(list); bad = 0
for f in glob.glob(os.path.join(suite.OUT, v, "twelve", "*.json")): d = json.load(open(f, encoding="utf-8")); R[d["bot"]].append(d)
for f in glob.glob(os.path.join(suite.OUT, v, "boss", "*.json")): d = json.load(open(f, encoding="utf-8")); BOSS[d["bot"]].append(d) if "sheet" in d else None
if min(len(R[b]) for b in suite.BOTS) < 5: sys.exit("too few runs of twelve nights of %s: tools/suite.sh run twelve --seeds=2" % v)
mean = lambda l: sum(l) / max(len(l), 1); rows = lambda b, a=1, c=12: [r for d in R[b] for r in d["sheet"] if a <= r["n"] <= c]; m = lambda b, f, a=1, c=12: mean([f(r) for r in rows(b, a, c)])
def ok(what, x, small, y, note=""):
    global bad; good = x < y if small else x > y; bad += not good; print("%-7s %s: %.2f %s %.2f %s" % ("ok" if good else "NOT SO", what, x, "<" if small else ">", y, note))
three = lambda f, a=1, c=12: [m(b, f, a, c) for b in suite.BOTS]
b, M, p = three(lambda r: sum(r["works"].values()), 5, 5); ok("works on day 5, Mama against Baby", M, False, b); ok("and Papa against Baby", p, False, b)
b, M, p = three(lambda r: r["left"][0] / max(r["gold"], 1), 5, 9); ok("gold that lies about, as a share of what stands, days 5 to 9: Papa against Mama", p, True, M); ok("and Papa against Baby", p, True, b)
b, M, p = three(lambda r: r["kinds"] / max(r["towers"], 1), 8, 12); ok("different kinds for each tower, nights 8 to 12: Mama (one of each) against Papa (few, many the same)", M, False, p); ok("and against Baby", M, False, b)
b, M, p = three(lambda r: r["high"], 3, 12); ok("height under the towers: Mama against Baby", M, False, b); ok("Papa against Mama", p, False, M)
b, M, p = three(lambda r: r["road"], 3, 12); ok("hexagons of road a tower reaches: Mama against Baby", M, False, b); ok("Papa against Baby", p, False, b)
b, M, p = three(lambda r: r["lvl"], 6, 9); ok("level of a tower, nights 6 to 9: Mama (few, made better) against Baby", M, False, b)
sky = lambda b: sum(r["sky"][0] for r in rows(b)) / max(sum(r["sky"][1] for r in rows(b)), 1); ok("flight lines with a tower under them that reaches the air: Papa", sky("papa"), False, 0.85); ok("Mama", sky("mama"), False, 0.6)
b, M, p = [mean([d["told"].get("deals", 0) / max(len(d["sheet"]), 1) for d in R[x]]) for x in suite.BOTS]; ok("deals with the trader a day: Papa against Baby", p, False, b)
b, M, p = [mean([d["told"].get("up_night", 0) / max(len(d["sheet"]), 1) for d in R[x]]) for x in suite.BOTS]; ok("towers made better by night: Mama against Baby", M, False, b)
took = lambda x: sum(d["wagers"].get("taken", 0) for d in R[x]) / max(sum(d["wagers"].get("offered", 0) for d in R[x]), 1); ok("wagers taken of those offered: Papa (only sure ones) against Baby (as it falls)", took("papa"), True, took("baby"))
if len(BOSS["papa"]) > 8:
    fit = lambda x: mean([r["fit"] for d in BOSS[x] for r in d["sheet"] if r["king"] and r["fit"] >= 0]); ok("gold in what the boss is weak to when he comes, in per cent: Mama against Baby", fit("mama"), False, fit("baby")); ok("Papa against Baby", fit("papa"), False, fit("baby"))
else: print("(the answers to the boss: after tools/suite.sh run state,boss)")
for f in ["bot_mind", "bot_baby", "bot_mama", "bot_papa"]:
    t = re.sub(r"##?[^\n]*", "", open(os.path.join(suite.HERE, "game", "scripts", f + ".gd"), encoding="utf-8").read()); l = re.findall(r"run\.(?:hosts(?!, mini\(g\.day \+ 3)|bosses|seed\w*)|g\.queue|Long\.(?:draw|deal)\w*|\.plan\(g\.day \+ [2-9]", t); bad += len(l); print("%-7s %s.gd asks nothing a player cannot see%s" % ("ok" if not l else "NOT SO", f, ": " + ", ".join(l) if l else ""))
print("not so: %d (%s, %s runs)" % (bad, v, "/".join(str(len(R[x])) for x in suite.BOTS))); sys.exit(bad > 0)
