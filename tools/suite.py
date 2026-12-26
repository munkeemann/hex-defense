"""THE BALANCE SUITE: Baby, Mama and Papa (game/scripts/bot_mind.gd) with every commander against every host and boss, no window, and one readable page.
python tools/suite.py plan [layer,...]                 what each layer plays: runs, hours at three at once, how evenly the pairs come up
python tools/suite.py run <layer,...> [--at-once=3]    plays what is missing; stop it at any time (Ctrl C, or a file out/suite/STOP), the same words go on
python tools/suite.py report [--version=abc1234]       writes out/suite/report.md from all results of that version (without it: the newest)
python tools/suite.py list                             the versions that have results
SHORT: twelve (whole runs of twelve nights), state (the first six nights of a long run, put aside), boss (nights 7 to 9 from there, each of the nine mini bosses), host (nights 7 to 20 from there, each of the four hosts)
LONG: fifty (whole runs of fifty nights; puts the run aside before night 48), great (nights 48 to 50 from there, each of the three great foes)
A number in the file out/suite/AT_ONCE counts instead of --at-once, also while it plays. --seeds=N changes how many valleys a layer takes, --without=tollkeeper leaves a commander out, --bots=baby,mama plays only those; --bots=master is Goldilocks, who plays only when she is named, with Papa's deals. A result is one file, out/suite/<version>/<layer>/<name>.json; a finished run is never played again.
VERSION = the last commit that touched game/. It refuses to play while files under game/ are not committed, or nobody could say later what was measured.
It starts nothing and stops its own runs while League of Legends.exe is open, and plays one at a time while the owner plays."""
import collections, glob, itertools, json, math, os, random, re, subprocess, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(HERE, "out", "suite"); GODOT = os.path.expanduser("~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe")
A = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--")); W = [a for a in sys.argv[1:] if not a.startswith("--")]
WHO = ["marshal", "thane", "tollkeeper", "admiral", "druid"]; BOTS = ["baby", "mama", "papa"]; HOSTS = ["iron", "wings", "graves", "hidden"]
BOSS = ["troll_king", "iron_king", "wyvern_queen", "barrow_king", "shadow_king", "twin_ogres", "siege_turtle", "drowned_king", "rat_king"]; GREAT = ["hollow_king", "ash_wyrm", "night_mother"]
SEEDS = {"twelve": 12, "state": 6, "boss": 6, "host": 6, "fifty": 8, "great": 8}
SECS = {"twelve": (4, 15, 80), "state": (4, 10, 40), "boss": (4, 10, 30), "host": (10, 40, 120), "fifty": (30, 200, 600), "great": (20, 60, 120)}          # a run of each player, measured (plan writes the true ones once there are results)
def git(*a): return subprocess.run(["git", "-C", HERE] + list(a), capture_output=True, text=True).stdout.strip()
def version(): return git("log", "-1", "--format=%h", "--", "game")
def allies_for(who, i): l = [w for w in WHO if w != who]; k = i % 4; return l[k:] + l[:k]

# ------------------------------------------------------------------ the plan
def fair_to(pairs, count):
    return sum((count[p] + 1) ** 2 - count[p] ** 2 for p in pairs)
def pairs_of(d):
    """What meets whom in one long run."""
    b, w, h, k, a = d["bot"], d["who"], d["hosts"], d["bosses"], d["allies"]; o = [(w, x) for x in h[:3]] * 2 + [(w, x) for x in k] + [(b, x) for x in h[:3]] + [(b, x) for x in k] + [(w, "ally", x) for x in a[:2]] + [(h[i], k[i + 1]) for i in range(3)]
    return o + [("night", i, x) for i, x in enumerate(k[:4])] + [("chapter", i, x) for i, x in enumerate(h[:3])] + [("last", h[3])]
def fifty(n):
    """n valleys for every commander and player; hosts, bosses, great foe and allies dealt so that every pair comes up about equally often: of 300 deals the one that adds most to what is rare."""
    r = random.Random(50); count = collections.Counter(); o = []
    for s in range(1, n + 1):
        for w in WHO:
            for b in BOTS:
                best = None
                for _ in range(300):
                    h = r.sample(HOSTS, 4); k = r.sample(BOSS, 4)
                    if "rat_king" in k and "twin_ogres" in k: continue          # the game never deals both
                    a = r.sample([x for x in WHO if x != w], 4); d = {"bot": b, "who": w, "seed": 100 + s, "hosts": h, "bosses": k + [r.choice(GREAT)], "allies": a}; c = fair_to(pairs_of(d), count)
                    if best is None or c < best[0]: best = (c, d)
                d = best[1]; count.update(pairs_of(d)); d["name"] = "%s_%s_%d" % (b, w, 100 + s); d["args"] = ["--fifty", "--keepdays=47", "--keepto=" + os.path.join(OUT, "states", "%V_" + d["name"]).replace("\\", "/")]; o.append(d)
    return o, count
def jobs(layer):
    n = int(A.get("seeds", SEEDS[layer])); o = []; state = lambda b, w, s, day: os.path.join(OUT, "states", "%%V_%s_%s_%d_%d.state" % (b, w, s, day)).replace("\\", "/")
    if layer == "twelve":
        for s in range(1, n + 1):
            for iw, w in enumerate(WHO):
                for b in BOTS: o.append({"bot": b, "who": w, "seed": s, "allies": allies_for(w, s + iw), "name": "%s_%s_%d" % (b, w, s), "args": []})
    if layer == "state":
        for s in range(1, n + 1):
            for w in WHO:
                for b in BOTS: nm = "%s_%s_%d" % (b, w, s); o.append({"bot": b, "who": w, "seed": s, "name": nm, "args": ["--fifty", "--days=7", "--keepdays=6", "--keepto=" + os.path.join(OUT, "states", "%V_" + nm).replace("\\", "/")]})
    if layer == "boss":
        for s in range(1, n + 1):
            for w in WHO:
                for b in BOTS:
                    for k in BOSS: o.append({"bot": b, "who": w, "seed": s, "bosses": [k], "allies": allies_for(w, s), "name": "%s_%s_%d_%s" % (b, w, s, k), "args": ["--fifty", "--days=9"], "from": state(b, w, s, 6)})
    if layer == "host":
        for s in range(1, n + 1):
            for iw, w in enumerate(WHO):
                for ib, b in enumerate(BOTS):
                    for ih, h in enumerate(HOSTS):
                        i = s * 7 + iw * 2 + ib * 3 + ih * 4; k = [BOSS[i % 9], BOSS[(i + 1 + (s + iw) % 7) % 9]]
                        if set(k) == {"rat_king", "twin_ogres"}: k[1] = "iron_king"
                        o.append({"bot": b, "who": w, "seed": s, "hosts": [h], "bosses": k, "allies": allies_for(w, s + ih + ib), "name": "%s_%s_%d_%s" % (b, w, s, h), "args": ["--fifty", "--days=20"], "from": state(b, w, s, 6)})
    if layer == "fifty": o = fifty(n)[0]
    if layer == "great":
        for d in fifty(n)[0]:
            for k in GREAT: o.append({"bot": d["bot"], "who": d["who"], "seed": d["seed"], "hosts": d["hosts"], "bosses": d["bosses"][:4] + [k], "allies": d["allies"], "name": d["name"] + "_" + k, "args": ["--fifty"], "from": state(d["bot"], d["who"], d["seed"], 47)})
    if "master" in A.get("bots", ""):          # Goldilocks plays exactly Papa's deals: so the two can be laid side by side
        o += [json.loads(json.dumps(d).replace("papa_", "master_").replace('"bot": "papa"', '"bot": "master"')) for d in o if d["bot"] == "papa"]
        o.sort(key=lambda d: d["seed"])          # valley by valley, so that one can look in between
    return [d for d in o if d["who"] not in A.get("without", "").split(",") and d["bot"] in A.get("bots", "baby,mama,papa").split(",")]
def plan(layers):
    v = version(); all_ = 0.0
    for l in layers:
        J = jobs(l); done = {d["bot"]: [] for d in J}
        for f in glob.glob(os.path.join(OUT, "*", l, "*.json")): d = json.load(open(f, encoding="utf-8")); done.setdefault(d["bot"], []).append(d["ms"] / 1000)
        secs = lambda b: (sum(done[b]) / len(done[b]) if len(done.get(b, [])) > 2 else SECS[l][BOTS.index(b) if b in BOTS else 2]) + 6
        need = sum(secs(d["bot"]) for d in J if not os.path.exists(path(v, l, d["name"]))); n = sum(not os.path.exists(path(v, l, d["name"])) for d in J); all_ += need
        print("%-7s %4d runs, %4d still to play, about %.1f hours at three at once (a run: Baby %d s, Mama %d s, Papa %d s)" % (l, len(J), n, need / 3 / 3600, *[secs(b) for b in BOTS]))
        if l == "fifty":
            c = fifty(int(A.get("seeds", SEEDS[l])))[1]
            for nm, X, Y in [("commander and host", WHO, HOSTS), ("commander and boss", WHO, BOSS + GREAT), ("player and host", BOTS, HOSTS), ("player and boss", BOTS, BOSS + GREAT), ("host and boss", HOSTS, BOSS)]:
                x = [c[(a, b)] // (2 if nm == "commander and host" else 1) for a in X for b in Y]; print("        %-20s %2d pairs, each %d to %d times" % (nm, len(x), min(x), max(x)))
            x = [c[(w, "ally", a)] for w in WHO for a in WHO if a != w]; print("        %-20s %2d pairs, each %d to %d times (among the first two)" % ("commander and ally", len(x), min(x), max(x)))
    print("together about %.1f hours" % (all_ / 3 / 3600))

# ------------------------------------------------------------------ playing
def path(v, layer, name): return os.path.join(OUT, v, layer, name + ".json")
def running(): return subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process -Filter \"name like 'Godot%' or name='League of Legends.exe'\" | % { $_.Name + '|' + $_.CommandLine }"], capture_output=True, text=True).stdout.splitlines()
def may(at_once):
    l = running()
    if any(x.startswith("League of Legends.exe") for x in l): return 0
    if any("hex-defense" in x.replace("\\", "/") and "/game" in x.replace("\\", "/") and " -- " not in x for x in l): return 1
    f = os.path.join(OUT, "AT_ONCE"); return int(open(f).read()) if os.path.exists(f) else at_once
def play(layers):
    v = version(); at_once = int(A.get("at-once", 3)); stop = os.path.join(OUT, "STOP"); os.makedirs(os.path.join(OUT, "states"), exist_ok=True); os.makedirs(os.path.join(OUT, "logs"), exist_ok=True); on = []; looked = 0.0; most = at_once; t0 = time.time(); n = 0
    if os.path.exists(stop): os.remove(stop)
    dirty = lambda: git("status", "--porcelain", "--", "game")
    if dirty(): sys.exit("files under game/ are not committed: commit first, so that every number has its version\n" + dirty())
    for layer in layers:
        todo = [d for d in jobs(layer) if not os.path.exists(path(v, layer, d["name"]))]; print("%s: %d runs to play on %s" % (layer, len(todo), v), flush=True); os.makedirs(os.path.join(OUT, v, layer), exist_ok=True); fails = 0
        while todo or on:
            if time.time() - looked > 20: looked = time.time(); most = may(at_once)
            if os.path.exists(stop) or most == 0:
                for x in on: subprocess.run(["taskkill", "/T", "/F", "/PID", str(x[2].pid)], capture_output=True); x[3].close(); todo.insert(0, x[0])
                on = []
                if os.path.exists(stop): print("stopped; the same words go on"); return
                time.sleep(30); continue
            while todo and len(on) < most:
                d = todo.pop(0); src = d.get("from", "").replace("%V", v)
                if src and not os.path.exists(src): save(v, layer, d, {"skipped": "fell before"}); continue          # his castle fell before that day
                if version() != v or dirty(): print("game/ has changed: stopped"); todo = []; break
                a = ["--bot", "--run", "--suite", "--skill=" + d["bot"], "--seed=%d" % d["seed"], "--commander=" + d["who"]] + [x.replace("%V", v) for x in d["args"]] + ["--%s=%s" % (k, ",".join(d[k])) for k in ("hosts", "bosses", "allies") if d.get(k)] + (["--from=" + src] if src else [])
                log = os.path.join(OUT, "logs", "%s_%s.txt" % (layer, d["name"])); f = open(log, "w", encoding="utf-8", errors="replace"); on.append((d, log, subprocess.Popen([sys.executable, os.path.join(HERE, "tools", "quiet.py"), "3000", GODOT, "--headless", "--path", os.path.join(HERE, "game"), "--"] + a, stdout=f, stderr=subprocess.STDOUT), f, a))
            time.sleep(0.4)
            for x in on[:]:
                if x[2].poll() is None: continue
                on.remove(x); x[3].close(); t = open(x[1], encoding="utf-8", errors="replace").read(); m = re.search(r"^SUITE (\{.*\})$", t, re.M)
                if m and "SCRIPT ERROR" not in t: save(v, layer, x[0], json.loads(m[1]), x[4]); os.remove(x[1]); n += 1
                else: fails += 1; print("!! %s %s gave no clean result: %s" % (layer, x[0]["name"], x[1]), flush=True)
                if n and n % 50 == 0: print("%s  %d played, %d left in %s, %.0f min" % (time.strftime("%H:%M"), n, len(todo), layer, (time.time() - t0) / 60), flush=True)
                if fails > 20: sys.exit("more than twenty runs without a result: something is broken")
def save(v, layer, d, r, args=()):
    r = dict(r, version=v, layer=layer, name=d["name"], bot=d["bot"], who=d["who"], seed=d["seed"], asked={k: d[k] for k in ("hosts", "bosses", "allies") if k in d}, args=" ".join(args)); p = path(v, layer, d["name"])
    json.dump(r, open(p + ".tmp", "w", encoding="utf-8"), separators=(",", ":")); os.replace(p + ".tmp", p)
if __name__ == "__main__":
    what = W[0] if W else "plan"; layers = W[1].split(",") if len(W) > 1 else ["twelve", "state", "boss", "host", "fifty", "great"]; layers = sum([{"short": ["twelve", "state", "boss", "host"], "long": ["fifty", "great"]}.get(l, [l]) for l in layers], [])
    if what == "plan": plan(layers)
    elif what == "run": play(layers)
    elif what == "list":
        for d in sorted(glob.glob(os.path.join(OUT, "*", "*", ""))): n = len(os.listdir(d)); print("%s: %d" % (os.path.relpath(d, OUT), n)) if n and "states" not in d and "logs" not in d else None
    elif what == "report": import suite_report; suite_report.write(A.get("version") or version(), OUT, HERE)
    else: print(__doc__)
