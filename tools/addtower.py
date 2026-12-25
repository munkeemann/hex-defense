"""Puts a designed tower into the game. It can be played at once, before its model exists.
  python tools/addtower.py net.tower.json [more.json ...] [--dry]     --dry: only says whether it fits
  python tools/addtower.py --test                                     tries this script itself (a second, writes nothing)

It writes the tower's row (Data.TOWERS, TOWER_IDS), its name into its commander's list (Commanders.ALL), its ground (Hex.SHAPES) and its name for the model scripts (art/shapes.py, look.py, ui.py),
then looks whether every script still reads. If not, all files are as they were. One line for each thing that does not fit, then nothing is written.
tools/towercheck.sh net.tower.json plays the tower in a copy of the game first.

The file (the Tower Workshop's to_game.py writes it, tools/towers/sample_net.json is one):
  id        small letters, digits and _          name, short   short = on the card, at most 10 letters          text   at most six words
  tier      1 to 4, a commander has ten of a tier      cost          {"gold": 70, "wood": 20}, also stone and mana
  cells     [[q, r], ...], hexagons that touch, as many as Data.SIZES knows: q = columns to the right, r = down the column. They may lie anywhere
  front     0 to 11, where it looks: 0 = north, then steps of 30 degrees clockwise
  arc       how wide it sees, in degrees: 360 = all round, 0 = one straight row          range, near   in hexagons; near = blind closer than that, 0 = never
  dmg, cd   damage, seconds between two blows     kind          one of Tower.KINDS (arrow = the plain shooter), and the number that kind needs
If wanted: commander ("marshal" if nothing is said, or "thane"), can ["air", "armor", "sight"] (it strikes flyers, breaks armor, sees the stealthed; [] or nothing = none of it), anvil (true: a quake that is a smith's blow, sparks instead of leaping stones),
  burn [0.35, 3.0] (they burn: so much of the blow each second, so many seconds; spit, vent and flame must have it), slow_for (seconds the cold holds), steep (true: it fits on crags), lamp ["ffb868", 0.7, 2.6, 0.9] (colour, power, reach, height), from [0] (only these of its cells shoot),
  sees [[q, r], ...] (a range painted by hand: exactly these hexagons, on the same paper as cells, 60 at most, none further than 9 from its ground. arc, near and range then only say what it looks like; height adds nothing),
  wind (seconds to the blow), thrust (true: it stabs), throws {"wolf_rider": 0.9} (melee: he is out of the saddle for so many seconds), shell ("stone", "boulder" or "animal": a pig, a cow or a goat; for an arrow "spear"), door (summon: which of its cells the soldiers come out of, counted from 0), crew (arrow: the share of the damage each further archer adds), look (words for whoever makes the model; the game does not read them)"""
import difflib, json, keyword, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GODOT = os.environ.get("GODOT") or os.path.expanduser("~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe")
DATA, WHO, HEX, TOWER, SHAPES, LOOK, UI = "game/scripts/data.gd", "game/scripts/commanders.gd", "game/scripts/hex.gd", "game/scripts/tower.gd", "art/shapes.py", "art/look.py", "art/ui.py"
GOODS = ("gold", "wood", "stone", "mana"); AROUND = [(0, -1), (1, -1), (1, 0), (0, 1), (-1, 1), (-1, 0)]; MOST = 10          # towers a commander may have of his own in a tier: two pages of the bar
CANS = ("air", "armor", "sight", "water"); SHELLS = {"ball": ("stone", "boulder", "animal"), "arrow": ("arrow", "spear")}; LEADS = {"marshal": "the Marshal", "thane": "the Thane"}
MUST = ("id", "name", "short", "text", "tier", "cost", "cells", "front", "arc", "range", "near", "dmg", "cd", "kind"); MAY = ("slow_for", "steep", "lamp", "from", "wind", "thrust", "throws", "shell", "look", "commander", "can", "burn", "anvil", "sees", "door", "crew"); PAINT = 60; AWAY = 9          # so many painted hexagons at most, so far from its ground
KIND_SAYS = {"arrow": "one shot at one enemy", "volley": "many shots at once", "ball": "thrown over hills", "pierce": "one bolt through a row", "melee": "a blow by hand", "bolt": "leaping lightning", "frost": "slows", "blast": "fire over its fan", "beam": "a ray that grows hot", "quake": "shakes them", "axe": "a thrown axe", "spit": "burning oil over its fan",
    "rocket": "many rockets, a small splash each", "vent": "fire out of the ground at all in reach", "lava": "many glowing bombs over hills", "flame": "a stream of fire through all on its way", "pour": "oil poured down on what lies two levels lower", "summon": "soldiers who walk up the road and hold them"}
## What the number of each kind means, from, to, and whether it is a whole one.
NEEDS = {"many": ("how many it shoots at at once", 2, 8, True), "splash": ("how far round the place where it falls it hurts, in hexagons", .3, 5, False), "chain": ("how many enemies the lightning strikes", 2, 12, True), "hotter": ("how many times as hot the ray gets", 1, 20, False),
    "stagger": ("seconds they cannot walk", .05, 5, False), "sweep": ("the share of the damage for those beside the one it aims at", .01, 1, False), "slow": ("the share of their pace that is left", .05, .95, False), "slow_for": ("seconds the cold holds", .1, 20, False),
    "hp": ("the health of a soldier", 1, 5000, False), "again": ("seconds until the fallen are replaced", 1, 60, False),
    "blaze": ("the share of the blow the ground burns with each second, and for how many seconds", (.01, .1), (2, 20), False),
    "burn": ("the share of the blow they burn with each second, and for how many seconds", (.01, .1), (2, 20), False)}
## Names the game or the interface uses for something else.
TAKEN = {"castle", "scaffold", "worker", "marshal", "banner", "horn", "speed", "hire", "trader", "rank", "boss", "purse", "thane", "base_3", "icon", "all", "towers", "good", "fair", "none", "random"} | set(GOODS)

# ------------------------------------------------------------------ reading and writing the tables
class Table:
    """One table in a script: its value, and where each entry stands (name, first letter, end), so that a new one can be put between them without touching anything else."""
    def __init__(s, text, begin):
        m = list(re.finditer(begin, text, re.M))
        if len(m) != 1: raise SystemExit("addtower.py no longer finds its way in the scripts: %d places for %s" % (len(m), begin))
        s.t = text; s.i = m[0].end(); s.spots = []; s.value = s.read(s.spots); s.end = s.i
    def skip(s):
        while s.i < len(s.t):
            if s.t[s.i].isspace(): s.i += 1
            elif s.t[s.i] == "#": s.i = s.t.find("\n", s.i) if "\n" in s.t[s.i:] else len(s.t)
            else: return
    def read(s, spots=None):
        s.skip(); c = s.t[s.i]
        if c in "{[(" or re.compile(r"dict\(").match(s.t, s.i):
            if c == "d": s.i += 4; c = "("
            s.i += 1; shut = {"{": "}", "[": "]", "(": ")"}[c]; pairs = c == "{" or s.t[s.i - 5:s.i] == "dict("; out = {} if pairs else []
            while True:
                s.skip(); a = s.i
                if s.t[s.i] == shut: s.i += 1; return out
                if s.t[s.i] == ",": s.i += 1; continue
                k = s.read()
                if pairs: s.skip(); s.i += 1; out[k] = s.read()
                else: out.append(k)
                if spots is not None: spots.append((k, a, s.i))
        m = re.compile(r'"((?:[^"\\]|\\.)*)"').match(s.t, s.i)
        if m: s.i = m.end(); return json.loads(m[0]) if "\\" in m[0] else m[1]
        m = re.compile(r"-?(\d+\.\d*|\.\d+|\d+)(?![\w.])").match(s.t, s.i)
        if m: s.i = m.end(); return float(m[0]) if "." in m[0] else int(m[0])
        m = re.compile(r"[A-Za-z_][\w.]*").match(s.t, s.i); word = m[0] if m else ""; s.i = m.end() if m else s.i + 1
        if word in ("Vector2i", "Color"): v = s.read(); return tuple(v) if word == "Vector2i" else v
        return {"true": True, "false": False}.get(word, word)
def led(text, who): return Table(text, r'^\t"%s": \{(?s:(?!^\t").)*?"towers": (?=\[)' % who)          # the names in his list
def pair(v): return isinstance(v, list) and len(v) == 2 and all(number(x) for x in v)
def tables(files):
    f = files; g = {k: Table(f[DATA], r"^(?:const|static var) %s := " % k) for k in ("TOWERS", "TOWER_IDS", "TIERS", "WORKS", "TOOLS", "FOES", "SIZES")}; g["HEX"] = Table(f[HEX], r"^(?:const|static var) SHAPES := "); g["KINDS"] = Table(f[TOWER], r"^const KINDS := "); g["CLOSE"] = Table(f[TOWER], r"^const CLOSE := ")
    for c in LEADS: g[c] = led(f[WHO], c)
    g["CELLS"] = Table(f[SHAPES], r"^CELLS = "); g["FRONT"] = Table(f[SHAPES], r"^FRONT = "); g["SHAPE"] = Table(f[LOOK], r"^SHAPE = "); g["CARDS"] = Table(f[UI], r"\bTOWERS = (?=\[)"); g["YAW"] = Table(f[UI], r"^ +LOOK = "); return g
def put(table, name, entry, gap, before=None):
    """The text with one more entry: before that one, else as the last. What follows an entry on its line (a comment) stays with it."""
    for k, a, b in table.spots:
        if k == before: return table.t[:a] + entry + "," + gap + table.t[a:]
    b = table.spots[-1][2]; return table.t[:b] + "," + gap + entry + table.t[b:]
def real(x): x = float(x); return "%.1f" % x if x == round(x, 1) else ("%.4f" % x).rstrip("0")
def said(x): return json.dumps(x, ensure_ascii=False)

# ------------------------------------------------------------------ does it fit?
def number(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def whole(x): return number(x) and x == int(x)
def spin(c, n):
    for _ in range(n % 6): c = (-c[1], c[0] + c[1])
    return c
def settle(cells, front):
    """As the game wants it: the first hexagon at 0, 0 and the whole turned so that it looks north, or half a step beside it. (A tower is turned by 60 degrees at a time, so nothing is lost.)"""
    front = (front + 1) % 12 - 1; t = 0
    while front > 1: front -= 2; t += 1
    cells = [spin(c, -t) for c in cells]; q, r = cells[0]; return [(a - q, b - r) for a, b in cells], front
def painted(cells, front, sees, first=(0, 0)):
    """A painted range turned and moved as settle() does it with its ground; first = where the first hexagon of the game's shape lies then."""
    t = max((front + 1) % 12 - 1, 0) // 2; q, r = spin(cells[0], -t); return sorted((a - q - first[0], b - r - first[1]) for a, b in (spin((int(x), int(y)), -t) for x, y in sees))
def away(cells, v): return min(far(c, v) for c in cells)
def middle(cells): return sum(1.5 * q for q, _ in cells) / len(cells), sum(3 ** .5 * (r + q / 2) for q, r in cells) / len(cells)
def far(a, b): q, r = a[0] - b[0], a[1] - b[1]; return max(abs(q), abs(r), abs(q + r))
def reaches(cells, front, guns, close, arc, near, range_):
    """How many hexagons it can strike on level ground (World.reach and World.beside)."""
    src = cells if close or not guns else [cells[i] for i in guns]; ex, ey = middle(src); a = math.radians(front * 30); fx, fy = math.sin(a), -math.cos(a); half = math.radians(arc / 2) + .012; out = set()
    if arc == 0 and not close: d = spin((0, -1), front // 2); return len({(src[0][0] + d[0] * i, src[0][1] + d[1] * i) for i in range(1, range_ + 1)} - set(cells))
    for t in src:
        for q in range(-range_, range_ + 1):
            for r in range(max(-range_, -q - range_), min(range_, -q + range_) + 1):
                v = (t[0] + q, t[1] + r)
                if v in cells: continue
                x, y = middle([v]); x -= ex; y -= ey
                if arc < 360 and abs(math.atan2(fx * y - fy * x, fx * x + fy * y)) > half or near > 1 and any(far(g, v) < near for g in src): continue
                out.add(v)
    return len(out)
def same_ground(shapes, cells, front, guns):
    """A shape of the game that is just this one, perhaps with its hexagons in another order, and where its first one lies."""
    flat = lambda l: sorted((q - min(c[0] for c in l), r - min(c[1] for c in l)) for q, r in l)
    for n, s in shapes.items():
        c = [tuple(x) for x in s["cells"]]
        if s["front"] != front or flat(c) != flat(cells): continue
        dq, dr = min(x[0] for x in cells) - min(x[0] for x in c), min(x[1] for x in cells) - min(x[1] for x in c)
        if {(c[i][0] + dq, c[i][1] + dr) for i in s.get("from") or range(len(c))} == {cells[i] for i in guns or range(len(cells))}: return n, (dq, dr)
    return None, (0, 0)
def judge(g, d):
    """Everything that does not fit: a plain line for each. Then what one might like to know."""
    bad = []; note = []; T = g["TOWERS"].value; K = g["KINDS"].value
    if not isinstance(d, dict): return ["The file must hold one tower: { \"id\": ..., \"name\": ... }."], []
    if isinstance(d.get("weapon"), dict) or isinstance(d.get("data"), dict): return ["This is the design page's own document. Run its to_game.py on it first, then give me the .tower.json it writes."], []
    gone = [k for k in MUST if d.get(k) is None and not (k == "near" or k == "short" and isinstance(d.get("name"), str) and len(d["name"].strip()) <= 10)]
    for k in d:
        if k in MUST or k in MAY or k in NEEDS: continue
        like = difflib.get_close_matches(k, gone or MAY, 1, .5); note.append("\"%s\" is not a word I know, I leave it out." % k + (" Did you mean \"%s\"?" % like[0] if like else ""))
    if gone: bad.append("Missing: %s." % ", ".join(gone))
    has = lambda k: d.get(k) is not None
    for k in ("name", "short", "text"):
        if not has(k): continue
        v = d[k]
        if not isinstance(v, str) or not v.strip(): bad.append("%s: there are no words in it." % k)
        elif re.search(r'["\\\x00-\x1f]', v): bad.append("%s: no quotation marks, backslashes or line breaks, please." % k)
        elif k == "short" and len(v.strip()) > 10: bad.append("short: \"%s\" has %d letters, the card has room for 10." % (v.strip(), len(v.strip())))
        elif k == "text" and len(v.split()) > 6: bad.append("text: %d words, 6 at most: \"%s\"" % (len(v.split()), v.strip()))
        elif k == "name" and len(v.strip()) > 18: note.append("The name has %d letters. More than 18 may wrap in the tower's window." % len(v.strip()))
    if has("id"):
        i = d["id"]
        if not isinstance(i, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,23}", i): bad.append("id: %s. Use small letters, digits and _, a letter first, 24 at most." % said(i))
        elif i in T: bad.append("id: the game already has %s, the %s. Choose another id, or change its row in game/scripts/data.gd." % (i, T[i]["name"]))
        elif i in TAKEN or keyword.iskeyword(i) or i.startswith(("tier", "proj_", "only")) or any(i in g[x].value for x in ("WORKS", "TOOLS", "FOES")): bad.append("id: \"%s\" already means something else in the game. Choose another." % i)
        elif isinstance(d.get("name"), str) and any(t["name"].lower() == d["name"].strip().lower() for t in T.values()): bad.append("name: the game already has a %s. Choose another name." % d["name"].strip())
    who = d.get("commander") or "marshal"
    if who not in LEADS: bad.append("commander: %s. \"marshal\" or \"thane\"." % said(who)); who = "marshal"
    if has("can") and (not isinstance(d["can"], list) or any(x not in CANS for x in d["can"]) or len(set(d["can"])) < len(d["can"])): bad.append("can: %s. Any of \"air\", \"armor\", \"sight\", \"water\", each once." % said(d["can"]))
    if has("tier"):
        if not whole(d["tier"]) or not 1 <= d["tier"] <= 4: bad.append("tier: %s. It must be 1, 2, 3 or 4." % said(d["tier"]))
        else:
            l = [t["name"] for n, t in T.items() if t["tier"] == d["tier"] and n in g[who].value]
            if len(l) >= MOST: bad.append("tier: tier %d (%s) of %s is full: %s. Choose another tier." % (d["tier"], g["TIERS"].value[int(d["tier"])], LEADS[who], ", ".join(l)))
    if has("cost"):
        c = d["cost"]
        if not isinstance(c, dict) or not c: bad.append("cost: write it like {\"gold\": 70, \"wood\": 20}.")
        else:
            for k in c:
                if k not in GOODS: bad.append("cost: there is no \"%s\" in the game. Only gold, wood, stone and mana." % k)
                elif not whole(c[k]) or c[k] < 0 or c[k] > 9999: bad.append("cost: %s %s. It must be a whole number from 0 to 9999." % (k, said(c[k])))
            if not c.get("gold") and not any("cost:" in b for b in bad): bad.append("cost: it needs some gold. The price of an upgrade is reckoned from it.")
    label = d["short"] if has("short") else d.get("name"); twin = [t["name"] for t in T.values() if isinstance(label, str) and t.get("short", t["name"]).lower() == label.strip().lower()]
    if twin: note.append("The card of the %s says \"%s\" too. Give it another short name." % (twin[0], label.strip()))
    ground = None
    if has("cells"):
        c = d["cells"]; most = max(g["SIZES"].value)
        if not isinstance(c, list) or not all(isinstance(x, (list, tuple)) and len(x) == 2 and all(whole(y) for y in x) for x in c): bad.append("cells: write them like [[0, 0], [1, 0]], whole numbers only.")
        else:
            c = [(int(q), int(r)) for q, r in c]; twice = sorted({x for x in c if c.count(x) > 1}); held = c[:1]
            for a in held: held += [x for x in c if x not in held and far(a, x) == 1]
            if not 1 <= len(c) <= most: bad.append("cells: %d hexagons. A tower stands on 1 to %d." % (len(c), most))
            elif twice: bad.append("cells: %s is there twice." % ", ".join(said(list(x)) for x in twice))
            elif len(held) < len(c): bad.append("cells: they do not all touch. %s lies apart from the first." % ", ".join(said(list(x)) for x in c if x not in held))
            else: ground = c
    drawn = has("sees")          # a range painted by hand: no fan, no blind spot
    if drawn:
        s = d["sees"]
        if not isinstance(s, (list, tuple)) or not all(isinstance(x, (list, tuple)) and len(x) == 2 and all(whole(y) for y in x) for x in s): bad.append("sees: write them like [[0, -1], [0, -2]], whole numbers only.")
        else:
            s = [(int(q), int(r)) for q, r in s]; twice = sorted({x for x in s if s.count(x) > 1}); own = [x for x in s if ground and x in ground]; lost = [x for x in s if ground and away(ground, x) > AWAY]; names = lambda l: ", ".join(said(list(x)) for x in l[:4])
            if not s: bad.append("sees: no hexagon is painted. It would never hit anybody.")
            elif twice: bad.append("sees: %s is there twice." % names(twice))
            elif len(s) > PAINT: bad.append("sees: %d hexagons, %d at most." % (len(s), PAINT))
            elif own: bad.append("sees: %s is its own ground." % names(own))
            elif lost: bad.append("sees: %s lies more than %d hexagons away." % (names(lost), AWAY))
    front = None
    if has("front"):
        if not whole(d["front"]) or not 0 <= d["front"] <= 11: bad.append("front: %s. 0 to 11: 0 = north, 3 = east, 6 = south, 9 = west." % said(d["front"]))
        else: front = int(d["front"])
    arc = None; close = d.get("kind") in g["CLOSE"].value
    if has("arc"):
        a = d["arc"]
        if not whole(a) or not 0 <= a <= 360: bad.append("arc: %s. 0 (one straight row) to 360 degrees (all round), whole ones." % said(a))
        elif drawn: arc = int(a)
        elif d.get("kind") == "pierce" and a: bad.append("arc: a bolt through a row needs arc 0, not %d." % a)
        elif a == 0 and close: bad.append("arc: a blow by hand needs a fan, 60 degrees or more. Now it is 0.")
        elif a == 0 and front is not None and front % 2: bad.append("front: one straight row (arc 0) runs over the edges of the hexagons, so front must be even: %d or %d." % (front - 1, (front + 1) % 12))
        else: arc = int(a)
    range_ = near = None
    if has("range"):
        if not whole(d["range"]) or not 1 <= d["range"] <= 12: bad.append("range: %s. 1 to 12 hexagons." % said(d["range"]))
        else: range_ = int(d["range"])
    n = d.get("near") or 0
    if not whole(n) or n < 0: bad.append("near: %s. A whole number of hexagons, 0 = never blind." % said(n))
    elif drawn: near = 0
    elif n and close: bad.append("near: a blow by hand is never blind to what is close. Make it 0.")
    elif range_ is not None and n >= range_: bad.append("near: it is blind closer than %d but reaches only %d. near must be smaller than range." % (n, range_))
    else: near = int(n)
    if has("dmg") and (not number(d["dmg"]) or not .01 <= d["dmg"] <= 9999): bad.append("dmg: %s. It must be more than 0." % said(d["dmg"]))
    elif has("dmg") and d["dmg"] != int(d["dmg"]): note.append("Its window shows whole numbers only: %d for a damage of %s." % (d["dmg"], d["dmg"]))
    cd = d.get("cd")
    if has("cd") and (not number(cd) or not .2 <= cd <= 60): bad.append("cd: %s. It must be at least 0.2 seconds." % said(cd)); cd = None
    k = d.get("kind"); wind = d.get("wind")
    if wind is not None and (not number(wind) or not 0 <= wind <= 3): bad.append("wind: %s. Seconds to the blow, 0 to 3." % said(wind)); wind = None
    if has("kind") and (not isinstance(k, str) or k not in K): bad.append("kind: the game does not know %s. It knows: %s." % (said(k), ", ".join("%s (%s)" % (x, KIND_SAYS[x]) if x in KIND_SAYS else x for x in K)))
    elif has("kind"):
        for x in K[k]["needs"] + [y for y in ("slow_for", "burn") if d.get(y) is not None and y not in K[k]["needs"]]:
            say, low, high, int_ = NEEDS.get(x, ("a number", 0, 9999, False)); v = d.get(x)
            if v is None: bad.append("kind: %s needs \"%s\": %s." % (k, x, say))
            elif x in ("burn", "blaze"):
                if not pair(v) or not all(low[i] <= v[i] <= high[i] for i in (0, 1)): bad.append("%s: write it like [0.35, 3.0]: %s, %s to %s and %s to %s." % (x, say, low[0], high[0], low[1], high[1]))
            elif not (whole(v) if int_ else number(v)) or not low <= v <= high: bad.append("%s: %s. %s, %s to %s%s." % (x, said(v), say[0].upper() + say[1:], low, high, ", a whole number" if int_ else ""))
        if cd and cd <= (wind if wind is not None else K[k]["wind"]): bad.append("cd: %s seconds, but the blow itself takes %s. Make cd longer." % (cd, wind if wind is not None else K[k]["wind"]))
        if k == "quake" and cd and number(d.get("stagger")) and d["stagger"] >= cd * .78: bad.append("stagger: %s seconds with a blow every %s: nobody could ever walk on. Make it shorter." % (d["stagger"], cd))
        note += ["%s is for other kinds of weapons, I leave it out." % x for x in NEEDS if x in d and x not in K[k]["needs"] and x != "burn" and not (x == "slow_for" and k == "frost")]
        if d.get("thrust") and k != "melee": note.append("thrust is only for melee, I leave it out.")
        if d.get("throws") and k != "melee": note.append("throws is only for melee, I leave it out.")
        if d.get("anvil") and k != "quake": note.append("anvil is only for quake, I leave it out.")
        if d.get("shell") is not None and k not in SHELLS: note.append("shell is only for ball and arrow, I leave it out.")
    for x in ("steep", "thrust", "anvil"):
        if has(x) and not isinstance(d[x], bool): bad.append("%s: it must be true or false." % x)
    if has("throws") and not (isinstance(d["throws"], dict) and list(d["throws"]) == ["wolf_rider"] and number(d["throws"]["wolf_rider"]) and 0.1 <= d["throws"]["wolf_rider"] <= 3): bad.append("throws: write it like {\"wolf_rider\": 0.9}, 0.1 to 3 seconds. Nobody else rides.")
    if has("crew") and not (isinstance(d["crew"], (int, float)) and not isinstance(d["crew"], bool) and 0 < d["crew"] <= 1): bad.append("crew: what each further archer adds, above 0 and at most 1.")
    if has("door") and not (whole(d["door"]) and ground and 0 <= d["door"] < len(ground)): bad.append("door: which of its cells the soldiers come out of, counted from 0.")
    if has("shell") and k in SHELLS and d["shell"] not in SHELLS[k]: bad.append("shell: %s." % " or ".join("\"%s\"" % x for x in SHELLS[k]))
    if has("lamp"):
        l = d["lamp"]
        if not isinstance(l, list) or len(l) != 4 or not isinstance(l[0], str) or not re.fullmatch(r"#?[0-9a-fA-F]{6}", l[0]) or not all(number(x) and 0 < x <= 12 for x in l[1:]): bad.append("lamp: write it like [\"ffb868\", 0.7, 2.6, 0.9]: colour, power, reach, height.")
    guns = d.get("from") or []
    if not isinstance(guns, list) or ground and not all(whole(x) and 0 <= x < len(ground) for x in guns) or len(set(map(str, guns))) != len(guns): bad.append("from: which of its cells shoot, counted from 0, like [0]."); guns = None
    if ground and not drawn and front is not None and arc is not None and range_ and near is not None and guns is not None and has("kind") and not reaches(ground, front, guns, close, arc, near, range_): bad.append("arc: with %d degrees and range %d it reaches no hexagon at all. Make one of them larger." % (arc, range_))
    return bad, note

# ------------------------------------------------------------------ into the tables
def add(files, d):
    """The files with this tower in them, and what to say about it."""
    g = tables(files); T = g["TOWERS"].value; i = d["id"]; k = d["kind"]; tier = int(d["tier"]); guns = [int(x) for x in d.get("from") or []]; cells, front = settle([(int(q), int(r)) for q, r in d["cells"]], int(d["front"])); near = 0 if d.get("sees") else int(d.get("near") or 0); name = d["name"].strip(); short = (d.get("short") or name).strip()
    who = d.get("commander") or "marshal"; can = [x for x in CANS if x in (d.get("can") or [])]
    old, first = same_ground(g["HEX"].value, cells, front, guns); shape = old or (i if i not in g["HEX"].value and i not in g["CELLS"].value else i + "_ground"); row = ['"tier": %d' % tier] + (['"can": [%s]' % ", ".join('"%s"' % x for x in can)] if can else []) + ['"name": %s' % said(name), '"text": %s' % said(d["text"].strip()), '"cost": {%s}' % ", ".join('"%s": %d' % (x, d["cost"][x]) for x in GOODS if d["cost"].get(x)), '"shape": "%s"' % shape, '"arc": %d' % d["arc"]]
    if near: row.append('"near": %d' % near)
    range_ = int(d["range"]); sees = []
    if d.get("sees"): sees = painted([(int(q), int(r)) for q, r in d["cells"]], int(d["front"]), d["sees"], first); own = [(q - first[0], r - first[1]) for q, r in cells]; range_ = max(away(own, v) for v in sees)          # what its window says: as far as the furthest one
    row += ['"range": %d' % range_] + (['"sees": [%s]' % ", ".join("Vector2i(%d, %d)" % v for v in sees)] if sees else []) + ['"dmg": %s' % real(d["dmg"]), '"cd": %s' % real(d["cd"]), '"kind": "%s"' % k]
    burn = lambda x="burn": '"%s": [%s]' % (x, ", ".join(real(y) for y in d[x]))
    row += [burn(x) if x in ("burn", "blaze") else '"%s": %s' % (x, int(d[x]) if NEEDS.get(x, (0, 0, 0, False))[3] else real(d[x])) for x in g["KINDS"].value[k]["needs"] + (["slow_for"] if k == "frost" and d.get("slow_for") is not None else [])]
    if d.get("burn") and "burn" not in g["KINDS"].value[k]["needs"]: row.append(burn())
    if d.get("anvil") and k == "quake": row.append('"anvil": true')
    if d.get("crew") and k == "arrow": row.append('"crew": %s' % real(d["crew"]))
    row.append('"short": %s' % said(short))
    if d.get("wind") is not None: row.append('"wind": %s' % real(d["wind"]))
    if d.get("thrust") and k == "melee": row.append('"thrust": true')
    if d.get("throws") and k == "melee": row.append('"throws": {"wolf_rider": %s}' % real(d["throws"]["wolf_rider"]))
    if d.get("shell") and k in SHELLS: row.append('"shell": "%s"' % d["shell"])
    if d.get("door") and k == "summon": row.append('"door": %d' % d["door"])
    if d.get("steep"): row.append('"steep": true')
    if d.get("lamp"): row.append('"lamp": ["%s", %s]' % (d["lamp"][0].lstrip("#").lower(), ", ".join(real(x) for x in d["lamp"][1:])))
    new = dict(files); after = next((x for x in g["TOWER_IDS"].value if T[x]["tier"] > tier), None)          # it goes behind the others of its tier
    new[DATA] = put(g["TOWERS"], i, '"%s": {%s}' % (i, ", ".join(row)), "\n\t", after); new[DATA] = put(Table(new[DATA], r"^(?:const|static var) TOWER_IDS := "), i, '"%s"' % i, " ", after)
    new[WHO] = put(g[who], i, '"%s"' % i, " ", next((x for x in g[who].value if T[x]["tier"] > tier), None))
    if not old:
        new[HEX] = put(g["HEX"], shape, '"%s": {"cells": [%s], "front": %d%s}' % (shape, ", ".join("Vector2i(%d, %d)" % c for c in cells), front, ', "from": [%s]' % ", ".join(map(str, guns)) if guns else ""), "\n\t")
        new[SHAPES] = put(g["CELLS"], shape, '"%s": [%s]' % (shape, ",".join("(%d,%d)" % c for c in cells)), "\n    ")
        if front: new[SHAPES] = put(Table(new[SHAPES], r"^FRONT = "), shape, '"%s": %d' % (shape, front), " ")
    if i not in g["SHAPE"].value: new[LOOK] = put(g["SHAPE"], i, '%s="%s"' % (i, shape), " ")
    if i not in g["CARDS"].value: new[UI] = put(g["CARDS"], i, '"%s"' % i, " ", after if after in g["CARDS"].value else None)
    if i not in g["YAW"].value: new[UI] = put(Table(new[UI], r"^ +LOOK = "), i, "%s=20" % i, " ")
    # read back what was written: it must be there, and nothing else may have changed
    h = tables(new); t = h["TOWERS"].value.get(i, {}); wrong = [x for x in ("TOWERS", "HEX", "CELLS", "SHAPE", "YAW", "FRONT") if {a: b for a, b in h[x].value.items() if a not in (i, shape)} != {a: b for a, b in g[x].value.items() if a not in (i, shape)}]
    wrong += [c for c in LEADS if [x for x in h[c].value if x != i] != g[c].value or (i in h[c].value) != (c == who)]
    if wrong or t.get("name") != name or t.get("dmg") != float(real(d["dmg"])) or t.get("sees", []) != sees or h["TOWER_IDS"].value != list(h["TOWERS"].value) or [tuple(c) for c in h["HEX"].value[shape]["cells"]] != ([tuple(c) for c in g["HEX"].value[old]["cells"]] if old else cells) or h["CELLS"].value.get(shape) is None or i not in h["CARDS"].value: raise SystemExit("addtower.py could not write %s cleanly (%s). Nothing was changed." % (i, ", ".join(wrong) or "its row"))
    same = [x["name"] for x in T.values() if x["shape"] == old] if old else []; close = k in g["CLOSE"].value; n = len(sees) or reaches(cells, front, guns, close, int(d["arc"]), near, int(d["range"])); key = [x for x in h["TOWER_IDS"].value if x in h[who].value and h["TOWERS"].value[x]["tier"] == tier].index(i)
    return new, "%s: %s, tier %d (%s), key %s%s, on %d hexagon%s, %s.%s" % (name, LEADS[who], tier, g["TIERS"].value[tier], "12389"[key % 5], " of page %d" % (key // 5 + 1) if key > 4 else "", len(cells), "" if len(cells) == 1 else "s", "hits %d painted ones" % n if sees else "reaches %d of level ground" % n, " It stands on the same ground as the %s." % " and the ".join(same) if same else "")
def load():
    out = {}
    for p in (DATA, WHO, HEX, TOWER, SHAPES, LOOK, UI):
        with open(os.path.join(HERE, p), encoding="utf-8", newline="") as f: out[p] = f.read()
    return out
def write(files, was):
    done = []
    for p in files:
        if files[p] == was[p]: continue
        with open(os.path.join(HERE, p), "w", encoding="utf-8", newline="") as f: f.write(files[p])
        done.append(p)
    return done
def reads():
    """tools/check.sh, without needing a bash: "" when every script reads, else what it says."""
    if not os.path.exists(GODOT): return None
    try: r = subprocess.run([GODOT, "--headless", "--path", ".", "--script", "res://check.gd", "--", "--x"], cwd=os.path.join(HERE, "game"), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except subprocess.TimeoutExpired: return "Godot did not answer within two minutes."
    if "scripts broken: 0" in r.stdout: return ""
    return "\n".join([l.strip() for l in (r.stdout + r.stderr).splitlines() if re.search(r"Parse Error|BROKEN|at: GDScript", l)][:6]) or "Godot said nothing."

# ------------------------------------------------------------------ the test of this script
def room(g, who): return next((t for t in range(1, 5) if sum(x["tier"] == t for n, x in g["TOWERS"].value.items() if n in g[who].value) < MOST), 0)
def sample(g, who="marshal"):
    """The sample for that commander, in the first tier that has room, under a name of its own if the game has long had a Net Thrower. And that tier, 0 = every tier is full."""
    with open(os.path.join(HERE, "tools/towers/sample_net.json"), encoding="utf-8") as f: net = json.load(f)
    free = room(g, who); net["tier"] = free or 1; net["commander"] = who
    if net["id"] in g["TOWERS"].value or any(x["name"] == net["name"] for x in g["TOWERS"].value.values()): net["id"] = "net_for_the_test"; net["name"] = "Net for the Test"
    return net, free
def turned_row(g, files, m, k):
    """What becomes of this painted tower if it is drawn turned by k: its hexagons and its range as the game gets them, None unless they are the same picture, only turned as one."""
    p = dict(m, cells=[[q + 5, r - 3] for q, r in (spin(tuple(c), k) for c in m["cells"])], sees=[[q + 5, r - 3] for q, r in (spin(tuple(c), k) for c in m["sees"])], front=(m["front"] + 2 * k) % 12)
    if judge(g, p)[0]: return None
    h = tables(add(files, p)[0]); t = h["TOWERS"].value["painted"]; s = h["HEX"].value[t["shape"]]; new = lambda l, n: sorted(spin(tuple(c), n) for c in l)
    return (s["cells"], s["front"], t["sees"]) if any(new(s["cells"], n) == new(m["cells"], 0) and new(t["sees"], n) == new(m["sees"], 0) and (s["front"] + 2 * n - m["front"]) % 12 == 0 for n in range(6)) else None
def painted_sample(net):          # the same tower with a range painted by hand: two arms and a lone hexagon far off
    return dict(net, sees=[[0, -1], [0, -2], [1, -2], [-1, 0], [-2, 1], [2, -1], [3, -2], [3, -3], [0, -5]], range=5, near=0)
def test():
    files = load(); bad = 0
    def ok(c, what): nonlocal bad; bad += not c; print(("ok   " if c else "FAIL ") + what)
    g = tables(files); ids = g["TOWER_IDS"].value
    for who in LEADS: g_net, free = sample(g, who); tried(ok, files, g, ids, g_net, free, who)
    net = sample(g)[0]
    broken(ok, g, ids, net); ok(load() == files, "nothing was written"); print("ADDTOWER failures: %d" % bad); return bad
def tried(ok, files, g, ids, net, free, who):
    if not free: print("(every tier of %s is full: nothing can be added for him any more)" % LEADS[who])
    else:
        ok(judge(g, net)[0] == [], "the sample fits: %s" % judge(g, net)[0]); new, said_ = add(files, net); h = tables(new); t = h["TOWERS"].value[net["id"]]; ok(t["slow"] == .5 and t["slow_for"] == 1.2 and t["short"] == "Net" and t["cost"] == {"gold": 70, "wood": 20}, said_)
        ok(all(h["TOWERS"].value[i] == g["TOWERS"].value[i] for i in ids) and [h["TOWERS"].value[i]["tier"] for i in h["TOWER_IDS"].value] == sorted(h["TOWERS"].value[i]["tier"] for i in h["TOWER_IDS"].value), "the others are as they were, one tier after the other"); lines = lambda x: set("\n".join(x.values()).split("\n")); ok(len(lines(files) - lines(new)) <= 8, "%d lines of the game were touched" % len(lines(files) - lines(new)))
        grounds = set()          # the same tower, drawn elsewhere on the page and turned
        for k in range(6): m = dict(net, cells=[[q + 5, r - 3] for q, r in (spin(tuple(c), k) for c in net["cells"])], front=(net["front"] + 2 * k) % 12); u = tables(add(files, m)[0]); s = u["HEX"].value[u["TOWERS"].value[net["id"]]["shape"]]; grounds.add((tuple(map(tuple, s["cells"])), s["front"])); ok(judge(g, m)[0] == [], "drawn elsewhere, turned by %d: it fits" % (60 * k))
        ok(len(grounds) == 1 and next(iter(grounds))[0][0] == (0, 0), "and it is the same ground each time: %s" % grounds)
        m = dict(painted_sample(net), id="painted", name="Painted")          # a painted range goes with it, whichever way it was drawn
        for at in (0, 1, 11): m["front"] = at; l = [turned_row(g, files, m, k) for k in range(6)]; ok(all(l) and len(set(map(str, l))) <= 1 + at % 2, "a painted range (front %d), drawn elsewhere and turned six ways: %s" % (at, l[0]))          # a front between two edges has two ways to look north
        a = dict(m, cells=[[0, 0], [-1, 1], [1, 0]], sees=[[0, -1], [1, -1], [2, -4]], front=0); b = dict(a, cells=[[1, 0], [0, 0], [-1, 1]]); t = [tables(add(files, x)[0])["TOWERS"].value["painted"] for x in (a, b)]; ok(t[0] == t[1] and t[0]["shape"] == "chevron" and t[0]["sees"] == [(0, -1), (1, -1), (2, -4)] and t[0]["range"] == 4, "on a ground the game has, its hexagons in another order: %s" % t[1]["sees"])
        for i in ids:          # every tower of the game would fit again under another name, on its own ground
            x = g["TOWERS"].value[i]
            if i not in g[who].value: continue
            s = g["HEX"].value[x["shape"]]; m = dict(x, id="again", name="Again", text="As before.", tier=free, commander=who, cells=[list(c) for c in s["cells"]], front=s["front"] % 12); m.pop("shape")
            if "from" in s: m["from"] = s["from"]
            f = judge(g, m)[0]; u = tables(add(files, m)[0])["TOWERS"].value["again"] if not f else {}; ok(not f and u.pop("name") and u.pop("text") and u.pop("tier") and u == {a: b for a, b in x.items() if a not in ("name", "text", "tier")}, "%s again: the same row%s" % (i, "".join(" " + y for y in f)))
        for x in ({"kind": "spit", "burn": [.35, 3]}, {"kind": "quake", "stagger": .3, "anvil": True, "burn": [.2, 2]}, {"kind": "flame", "burn": [.2, 2], "can": ["sight", "air"]}, {"kind": "lava", "many": 3, "splash": 1.5}):          # the new kinds
            m = dict(net, slow=None, slow_for=None, **x); f = judge(g, m)[0]; u = tables(add(files, m)[0]) if not f else None; t = u["TOWERS"].value[net["id"]] if u else {}
            ok(u and all(t[a] == (sorted(b) if a == "can" else b) for a, b in x.items()) and net["id"] in u[who].value, "%s for %s%s" % (x["kind"], LEADS[who], "".join(" " + y for y in f)))
        full = files
        for k in range(MOST - sum(x["tier"] == free for n, x in g["TOWERS"].value.items() if n in g[who].value)): full = add(full, dict(net, id="more%d" % k, name="More %d" % k))[0]
        f = judge(tables(full), net)[0]; ok(len(f) == 1 and "full" in f[0], "a fifth in a tier: %s" % f)
        f = judge(g, dict(net, short=g["TOWERS"].value[ids[0]]["short"])); ok(not f[0] and len(f[1]) == 1 and "another short name" in f[1][0], "two cards of one name: %s" % f[1])
def broken(ok, g, ids, net):
    l = [("a hexagon too many", {"cells": [[q, 0] for q in range(max(g["SIZES"].value) + 1)]}), ("a gap", {"cells": [[0, 0], [1, 0], [3, 0]]}), ("a hexagon twice", {"cells": [[0, 0], [1, 0], [1, 0]]}), ("an unknown weapon", {"kind": "laser"}), ("a ball without its splash", {"kind": "ball"}), ("a volley at nine", {"kind": "volley", "many": 9}), ("a tower of the game", {"id": ids[0]}), ("a workplace", {"id": "farm"}), ("capitals", {"id": "Net"}), ("no name", {"name": ""}),
        ("a long card", {"short": "Net Thrower"}), ("a long line", {"text": "It throws nets over everyone who comes by."}), ("tier five", {"tier": 5}), ("no gold", {"cost": {"wood": 20}}), ("iron", {"cost": {"gold": 5, "iron": 2}}), ("front 12", {"front": 12}), ("arc 400", {"arc": 400}), ("a row over a corner", {"arc": 0, "front": 1}), ("a bolt with a fan", {"kind": "pierce"}), ("blind to all", {"near": 2}), ("no damage", {"dmg": 0}), ("next to none", {"dmg": .001}), ("too quick", {"cd": .1}), ("quicker than its blow", {"kind": "melee", "sweep": .5, "cd": .3}), ("half a hexagon", {"range": 2.5}), ("a word for a number", {"dmg": "2"}), ("no reach", {"range": None}), ("slow 1.5", {"slow": 1.5}), ("a lamp without height", {"lamp": ["ffb868", 1, 2]}), ("it sees nothing", {"kind": "melee", "sweep": .5, "range": 1, "arc": 10, "front": 2}), ("a third commander", {"commander": "king"}), ("an answer nobody knows", {"can": ["smoke"]}), ("oil that does not burn", {"kind": "spit"}), ("a burn without its time", {"kind": "vent", "burn": [.4]}), ("a burn of five blows", {"burn": [5, 3]}), ("a dragon without breath", {"kind": "flame"}),
        ("nothing painted", {"sees": []}), ("painted twice", {"sees": [[0, -1], [0, -1]]}), ("its own ground painted", {"sees": [[0, 0]]}), ("painted too far away", {"sees": [[0, -10]]}), ("too much paint", {"sees": [[q, r] for q in range(-4, 5) for r in range(-9, -1)]}), ("half a hexagon painted", {"sees": [[0, .5]]}), ("words for paint", {"sees": "all"})]
    for what, x in l: f = judge(g, dict(net, **x))[0]; ok(len(f) == 1, "%s: %s" % (what, " | ".join(f) or "NOBODY MINDS"))
def main():
    sys.stdout.reconfigure(encoding="utf-8"); names = [a for a in sys.argv[1:] if not a.startswith("--")]; dry = "--dry" in sys.argv
    if "--test" in sys.argv: return 1 if test() else 0
    if "--sample" in sys.argv: net, free = sample(tables(load()), "thane" if "--thane" in sys.argv else "marshal"); net = dict(painted_sample(net), id="painted_net", name="Painted Net") if "--painted" in sys.argv else net; print(json.dumps(net) if free else ""); return 0          # for tools/towercheck.sh
    if not names or [a for a in sys.argv[1:] if a.startswith("--") and a != "--dry"]: print(__doc__); return 1
    was = load(); files = was; bad = 0; said_ = []; ids = []
    for n in names:
        base = os.path.basename(n)
        try:
            with open(n, encoding="utf-8-sig") as f: d = json.load(f)
        except OSError: print("%s: there is no such file." % n); bad += 1; continue
        except json.JSONDecodeError as e: print("%s: it cannot be read, line %d, letter %d: %s." % (base, e.lineno, e.colno, {"Expecting ',' delimiter": "a comma or a bracket is missing", "Expecting property name enclosed in double quotes": "a name in \" \" should stand here (or there is a comma too many before it)", "Expecting value": "a value is missing", "Expecting ':' delimiter": "a colon is missing", "Extra data": "something stands behind the last bracket"}.get(e.msg, e.msg))); bad += 1; continue
        except UnicodeDecodeError: print("%s: it is not saved as UTF-8 text." % base); bad += 1; continue
        faults, notes = judge(tables(files), d)
        for x in faults: print("%s: %s" % (base, x))
        bad += len(faults)
        if not faults: files, s = add(files, d); said_.append("\n".join([s] + ["  note: " + x for x in notes])); ids.append(d["id"])
    if bad: return 1
    print("\n".join(said_))
    if dry: print("It fits. Nothing was written (--dry)."); return 0
    done = write(files, was); r = reads()
    if r: write(was, files); print("Godot cannot read the scripts with it, so everything is as it was:\n" + r); return 1
    print("Written: %s.%s" % (", ".join(done), " Every script reads." if r == "" else " Godot was not found, so run tools/check.sh yourself."))
    todo = [i for i in ids if not os.path.exists(os.path.join(HERE, "game/assets/towers/%s.glb" % i))]
    for i in todo: print("%s can be played now, with a plain stand-in. Still to make: game/assets/towers/%s.glb, then python art/ui.py --only=card_%s,chip_%s, then Godot --import." % (i, i, i, i))
    print("Does it upset the balance? python tools/table.py worth --towers=%s   and   tools/start.sh check" % ",".join(ids))
    return 0
if __name__ == "__main__": sys.exit(main())
