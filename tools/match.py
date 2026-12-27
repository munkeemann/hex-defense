"""How was the last match played? Reads the log the game writes (game/scripts/diary.gd) and prints a short report.
python tools/match.py                 the newest match of the player
python tools/match.py <file>          that one;   -2 = the one before the newest, -3 ...;   --list = all that are kept
python tools/match.py --deck          the newest match played on the Steam Deck (also with -2, --list); it came here through serve.py, see tools/build_deck.py
python tools/match.py --in=splits     the newest one of a test that ran with --diary --keep=splits"""
import collections, json, os, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]; test = next((a[5:] for a in sys.argv if a.startswith("--in=")), "")
home = pathlib.Path(os.environ.get("APPDATA", "")) / "Godot/app_userdata/Hex Defense" / ("matches_" + test if test else "matches")
if "--deck" in sys.argv: home = pathlib.Path.home() / "Vibe code/builds/steamdeck-hex-defense/matches"
data = (HERE / "game/scripts/data.gd").read_text(encoding="utf-8")
NAME = dict(re.findall(r'"(\w+)": \{(?:"tier": \d, )?(?:"can": \[[^\]]*\], )?"name": "([^"]+)"', data)); TOWERS = re.findall(r'"(\w+)": \{"tier"', data)
HOARD = {int(n): {k: int(v) for k, v in re.findall(r'"(\w+)": (\d+)', h)} for n, h in re.findall(r'^\t(\d+): \{"say".*?"hoard": \{(.*?)\}', data, re.M)}; NIGHTS = max(HOARD, default=12)          # what the kings leave behind
DECREE = dict(re.findall(r'"(\w+)": \{"name": "([^"]+)"', data[data.index("const DECREES"):])) if "const DECREES" in data else {}
who = (HERE / "game/scripts/commanders.gd").read_text(encoding="utf-8"); SKILL = dict(re.findall(r'\{"id": "(\w+)", "name": "([^"]+)"', who))
ups = (HERE / "game/scripts/upgrades.gd").read_text(encoding="utf-8")
PICKS = {t: re.findall(r'"[ab]": \{"name": "([^"]+)"', body) for t, body in re.findall(r'^\t"(\w+)": \[\n(.*?)\}\}\]', ups, re.M | re.S)}          # a, b of the first step, then of the second, and so on
for f in (HERE / "game/scripts/deed").glob("*.json"):          # the shared and picked towers have a file each
    d = json.loads(f.read_text(encoding="utf-8")); NAME.setdefault(f.stem, d.get("row", {}).get("name", f.stem)); PICKS.setdefault(f.stem, [u[k]["name"] for u in d.get("ups", []) for k in "ab" if k in u])
def picked(id, step, p): l = PICKS.get(id, []); i = step * 2 + "ab".find(p); return l[i] if p in ("a", "b") and i < len(l) else p
SIDES = ["", "one step", "two steps", "half round", "four steps", "five steps"]

def name(k): return NAME.get(k, {"boss": "the king", "purse": "the troll with the purse", "raise": "raise land", "lower": "lower land"}.get(k, k)).replace(" Tower", "")
def many(n, w): return "%d %s" % (n, w if n == 1 else {"enemy": "enemies"}.get(w, w + "s"))
def count(d): return ", ".join("%d %s" % (n, name(k)) for k, n in sorted(d.items(), key=lambda q: -q[1])) or "nobody"
def spell(s): return "%d:%02d min" % (s // 60, s % 60) if s >= 60 else "%d s" % s
def stores(d): return " / ".join("%d %s" % (d.get(k, 0), k) for k in ["gold", "wood", "stone", "mana"])
def read(path):
    out = []
    for l in path.read_text(encoding="utf-8").splitlines():
        try: out.append(json.loads(l))
        except ValueError: pass          # a line cut off when the game was killed
    return out
def pick():
    if args and not re.fullmatch(r"-\d+", args[0]): return pathlib.Path(args[0])
    old = sorted(home.glob("*.jsonl"))
    if not old: sys.exit("No match in %s yet. %s" % (home, "The Deck brings them when serve.py runs here while the game is started or closed there." if "--deck" in sys.argv else "The game writes one as soon as the first day begins."))
    if "--list" in sys.argv:
        for f in old:
            e = read(f); end = [x for x in e if x["what"] == "over"]; print("%s  %s, day %s, %s" % (f.name, e[0].get("level", "?"), e[-1]["day"], ("won" if end[-1]["won"] else "fell") if end else "not finished"))
        sys.exit()
    return old[max(int(args[0]) if args else -1, -len(old))]

def smooth(r, before):
    """How it ran on that machine: a line of Diary.ran, one each night."""
    s = "%s frames a second, the slowest tenth %s, longest wait %s ms" % (r.get("fps", "?"), r.get("fps_slow", "?"), r.get("longest_ms", "?")); d = r.get("by_day") or {}
    if d.get("fps"): s += "; by day %s, the slowest tenth %s, longest wait %s ms" % (d["fps"], d.get("fps_slow", "?"), d.get("longest_ms", "?"))
    if r.get("inner_least", 1) < 1: s += "; drawn at %d%% of the screen's size at the least" % (100 * r["inner_least"])
    if r.get("card_ms"): s += "; graphics %s ms, processor %s ms a frame" % (r["card_ms"], r.get("draw_ms", "?"))
    who = (r.get("chip"), tuple(r.get("size", [])), r.get("light"))
    if who != before and r.get("chip"): s += "\n   (%s%s, %s%s)" % (r["chip"], ", a Steam Deck" if r.get("deck") else "", "x".join(map(str, r.get("size", []))), ", lighter pictures" if r.get("light") else "")
    return s, who

def report(path):
    e = read(path); first = e[0]; ends = [x for x in e if x["what"] == "over"]; nights = [x for x in e if x["what"] == "night"]; horns = [x for x in e if x["what"] == "horn"]
    print("%s   %s%s%s, begun %s %s, version %s" % (path.name, {"thane": "the Thane, ", "tollkeeper": "the Toll Keeper, ", "admiral": "the Tide Admiral, ", "druid": "the Green Druid, "}.get(first.get("commander"), ""), first["level"], " (seed %s, %s)" % (first["seed"], first["home"]) if first.get("seed") else "", first.get("date", ""), first["clock"], first.get("version") or "?"))
    held = sum(x["held"] for x in nights); print("%s: %s held of %s. Days took %s, nights %s.%s" % (("WON" if ends[-1]["won"] else "THE CASTLE FELL") if ends else "Not finished (day %d)" % e[-1]["day"], many(held, "night"), first.get("nights", "?"), spell(sum(x["seconds"] for x in horns)), spell(sum(x["real_seconds"] for x in nights)), " Left and taken up again %d times." % sum(x["what"] == "back" for x in e) if any(x["what"] == "back" for x in e) else ""))
    day = None; built = {}; dealt = collections.Counter(); paid = collections.Counter(); no = collections.Counter(); again = 0; low = {}
    made = []; where = None; ran = []; steps = collections.Counter()          # how many picks each tower has made
    def tell_orders():
        if made: print("   " + "\n   ".join(made)); made.clear()
    for x in e:
        w = x["what"]
        if w in ("day", "back", "start") and x["day"] != day and w == "day":
            day = x["day"]; print("\nDAY %d   castle %d, rank %d, %s, %s" % (day, x["castle"], x["rank"], many(x["workers"], "worker"), stores(x["stores"])))
        elif w == "build":
            k = tuple(x["at"]); steps[k] = 0; built[k] = x["id"]; paid[x["id"]] += sum(x.get("price", {}).values())
            if x["id"] in TOWERS: made.append("built %s at %d,%d, height %d%s: reaches %d hexagons of their road%s" % (name(x["id"]), *k, x["height"], ", turned " + SIDES[x["turn"]] if x["turn"] else "", x["road"], ", after R %d times" % x["turned"] if x["turned"] > 2 else ""))
            elif made and made[-1].startswith("built") and "(work)" in made[-1]: made[-1] = made[-1].replace(" (work)", ", %s (work)" % name(x["id"]))
            else: made.append("built %s (work)" % name(x["id"]))
        elif w == "dig":
            t = "land %s" % ("raised" if x["id"] == "raise" else "lowered"); n = int(made[-1].split()[2]) if made and made[-1].startswith(t) else 0
            if n: made[-1] = "%s %d times" % (t, n + 1)
            else: made.append(t + " 1 time")
        elif w == "better": paid[x["id"]] += sum(x["price"].values()); made.append("%s at %d,%d made better%s: level %d%s" % (name(x["id"]), *x["at"], " by night" if "night" in x else "", x["to"], ", " + picked(x["id"], x["to"] - 2, x["pick"]) if x.get("pick") else "")); steps[tuple(x["at"])] = x["to"] - 1
        elif w == "pick": k = tuple(x["at"]); made.append("%s at %d,%d, free pick: %s" % (name(x["id"]), *k, picked(x["id"], x.get("step", steps[k] + 1) - 1, x["pick"]))); steps[k] += 1
        elif w == "down": made.append("took down %s at %d,%d%s" % (name(x["id"]), *x["at"], " (built the same day)" if x["same_day"] else "")); built.pop(tuple(x["at"]), None)
        elif w == "rank": made.append("raised the castle to rank %d" % x["to"])
        elif w == "trade": made.append("the trader: %s for %d gold%s" % (x["for"], x["gold"], " (offered at the refusal)" if x.get("asked") else ""))
        elif w == "skill": made.append("learnt a skill: %s" % SKILL.get(x["id"], x["id"]))
        elif w == "hire": made.append("hired a hand for %d gold" % x["gold"])
        elif w == "no": no[x["why"]] += 1
        elif w == "again": again += 1; made.append("BEGAN THE DAY AGAIN"); day = None
        elif w == "cards": print("\nNEW LAND of %s" % ", ".join(x["cards"]), end="")
        elif w == "decree": made.append("decree: %s (of %s)" % (DECREE.get(x["id"], x["id"]), ", ".join(DECREE.get(k, k) for k in x["offered"])))
        elif w == "ally": made.append("ally: %s, %s (of %s)" % (x["who"], x["branch"], ", ".join(x["offered"])))
        elif w == "house": made.append("the house of %s %s, level %d" % (x["who"], "raised" if "price" in x else "moved" if x.get("moved") else "placed", x["level"]))
        elif w == "land": print(": took %s%s, now %s" % (x["card"], " (its road parts)" if x.get("splits") else "", many(x["gates"], "gate")))
        elif w == "site": made.append("; ".join(["claimed the old site: " + k for k in x["won"]] + ["lost the old site: " + k for k in x["lost"]]))
        elif w == "left": tell_orders(); print("   left the game (%s)" % x["state"])
        elif w == "horn":
            tell_orders(); hand = {k: n for k, n in x["in_hand"].items() if k in TOWERS}
            print("   took %s%s, R %d times, told no %d times%s" % (spell(x["seconds"]), " (%d s in menus)" % x["in_menus"] if x["in_menus"] > 3 else "", x["turned"], x["refused"], ", in hand: " + ", ".join("%s %d" % (name(k), n) for k, n in hand.items()) if hand else ""))
            print("NIGHT %d  %s%s: %s" % (x["day"], x.get("mood", ""), " + " + x["twist"] if x.get("twist") else "", count(x["who"])) + ("   " + "; ".join("%s: %s" % (k, count(v)) for k, v in sorted(x["ways"].items())) if len(x["ways"]) > 1 else "")); print("   not spent: %s, %s idle%s" % (stores(x["stores"]), many(x["workers"], "worker"), " (the horn showed it)" if x.get("tag") else ""))
        elif w == "night":
            got = "; ".join("%s: %s" % (k, count(v)) for k, v in sorted(x["through"].items()))
            print("   %s, castle %d -> %d, slain %d of %d%s" % ("held" if x["held"] else "LOST", x["castle_before"], x["castle_after"], x["slain"], x["of"], ", got through at " + got if got else ", nobody got through"))
            all_ = sum(t["damage"] for t in x["damage"]) or 1
            for t in x["damage"]: dealt[t["id"]] += t["damage"]; low[(t["id"], tuple(t["at"]))] = low.get((t["id"], tuple(t["at"])), 0) + t["damage"]
            print("   damage: %s" % (", ".join("%s %d,%d %d%%" % (name(t["id"]) + (" " + ["", "", "II", "III", "IV"][t["level"]] if t["level"] > 1 else ""), *t["at"], 100 * t["damage"] / all_) for t in x["damage"][:6]) or "no towers") + (", %d more" % (len(x["damage"]) - 6) if len(x["damage"]) > 6 else ""))
            fast = sum(v for k, v in x["speeds"].items() if k != "1"); print("   %s on the clock%s" % (spell(x["real_seconds"]), ", %d%% of it faster" % (100 * fast / max(sum(x["speeds"].values()), 0.1)) if fast else ""))
            if x.get("thrown"): print("   %s thrown" % many(x["thrown"], "rider"))
            if x.get("hoard"): print("   the hoard: " + ", ".join("%d %s" % (n, k) for k, n in HOARD.get(x["day"] % NIGHTS or NIGHTS, {}).items()))
            if x.get("alarms"): print("   %s" % many(x["alarms"], "gate alarm"))
        elif w == "ran": s, where = smooth(x, where); print("   ran at " + s); ran.append((x.get("fps_slow") or 0, x["day"]))
    tell_orders(); all_ = sum(dealt.values()) or 1; print("\nALL IN ALL")
    if len(ran) > 1: print("   the least smooth night was %d: its slowest tenth ran at %s frames a second" % min(ran)[::-1])
    if dealt: print("   what did the damage: " + ", ".join("%s %d%% (%d for every 100 paid)" % (name(k), 100 * n / all_, 100 * n / max(paid[k], 1)) for k, n in dealt.most_common()))
    idle = [k for k, n in low.items() if n * 50 < all_ / max(len(low), 1)]
    if idle: print("   towers that hardly hit anything: " + ", ".join("%s at %d,%d" % (name(k[0]), *k[1]) for k in idle))
    never = [name(k) for k in TOWERS if k not in {x["id"] for x in e if x["what"] == "build"}]; print("   never built: " + (", ".join(never) or "nothing, all kinds were tried"))
    if no: print("   told no %d times: " % sum(no.values()) + "; ".join('"%s" %d' % q for q in no.most_common(6)))
    if horns: print("   not spent at the last horn: %s" % stores(horns[-1]["stores"]))
    if again: print("   began a day again %d times" % again)

sys.stdout.reconfigure(encoding="utf-8"); report(pick())
