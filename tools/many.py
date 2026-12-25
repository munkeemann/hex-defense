"""Makes a copy of the game with many more towers in it, invented ones, to try the bar with: python tools/many.py <copy>          (tools/many.sh does it and plays in the copy)
Own towers of the Marshal: 6, 5, 5, 3 in the four tiers. Shared ones: 6, 5, 5, 3. The tables of the game itself are never touched."""
import os, re, shutil, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TO = os.path.abspath(sys.argv[1])
if os.path.basename(os.path.dirname(TO)) != "out" or not os.path.basename(TO).startswith("many"): sys.exit("the copy belongs into out/many...")
# id, name, short, whose rules and pictures it borrows, tier, shared, job, can, cost
ROWS = [("x_quill", "Quill Fan", "Quills", "axes", 1, 0, "damage", ["air"], (70, 20)), ("x_bowl", "Offering Bowl", "Bowl", "kettle", 1, 0, "resources", [], (55, 0, 15)),
    ("x_toll", "Toll House", "Toll House", "hammer", 3, 0, "resources", [], (260, 60, 90)), ("x_ferry", "Black Ferry", "Ferry", "rockets", 3, 0, "control", [], (310, 90, 0, 60)),
    ("x_caltrop", "Caltrop Barrow", "Caltrops", "kettle", 1, 1, "damage", [], (50, 25)), ("x_watch", "Watch Post", "Watch Post", "archer", 1, 1, "support", ["sight"], (45, 20)), ("x_log", "Swinging Log", "Log", "axes", 1, 1, "damage", [], (70, 45)),
    ("x_forage", "Foragers' Hut", "Foragers", "farm", 1, 1, "resources", [], (60, 30)), ("x_barrel", "Barrel Ramp", "Barrels", "pikes", 1, 1, "damage", [], (80, 35, 10)), ("x_ditch", "Mud Ditch", "Mud Ditch", "mangonel", 1, 1, "control", [], (40, 10)),
    ("x_wall", "Long Parapet", "Parapet", "bastion", 2, 1, "support", [], (110, 20, 60)), ("x_sling", "Giant Slingshot", "Slingshot", "ballista", 2, 1, "damage", [], (165, 70)), ("x_salvage", "Salvage Yard", "Salvage", "hammer", 2, 1, "resources", [], (140, 60)),
    ("x_hounds", "Hound Kennels", "Hounds", "drill_ring", 2, 1, "soldiers", ["sight"], (175, 65)), ("x_drum", "War Drum", "War Drum", "frost", 2, 1, "support", [], (150, 40, 0, 20)),
    ("x_store", "Great Storehouse", "Storehouse", "hammer", 3, 1, "resources", [], (280, 120, 40)), ("x_chain", "Chain Carousel", "Carousel", "rockets", 3, 1, "damage", [], (330, 60, 90)), ("x_nets", "Mast Nets", "Mast Nets", "spire", 3, 1, "control", ["air"], (240, 110)),
    ("x_steps", "Stone Terrace", "Terrace", "bastion", 3, 1, "land", [], (200, 0, 160)), ("x_fall", "Falling Wall", "Falling W.", "trebuchet", 3, 1, "damage", ["armor"], (340, 80, 120)),
    ("x_turn", "Great Turntable", "Turntable", "volcano", 4, 1, "support", [], (520, 120, 160, 60)), ("x_ring", "Council Ring", "Council", "cathedral", 4, 1, "support", ["air", "armor", "sight"], (640, 60, 180, 90)), ("x_gate", "Great Portcullis", "Portcullis", "colossus", 4, 1, "control", [], (580, 80, 260))]
# the longest words of the towers to come: they must fit the line below the sheet
TEXT = {"x_ring": "A banner for each people in reach: their towers hit harder.", "x_turn": "Towers on it turn with it to the enemies and strike harder.", "x_salvage": "Enemies that fall in reach become wood and stone by morning.", "x_steps": "Small towers on its steps strike harder, the top one most."}
def put(row, k, v):          # a value in the text of a row
    m = re.search(r'"%s": (\{[^{}]*\}|\[[^\[\]]*\]|"[^"]*"|[^,{}\[\]]+)' % k, row)
    return row[:m.start(1)] + v + row[m.end(1):] if m else row.replace("{", '{"%s": %s, ' % (k, v), 1)
if os.path.isdir(TO): shutil.rmtree(TO)
os.makedirs(os.path.join(TO, "out")); shutil.copytree(os.path.join(HERE, "game"), os.path.join(TO, "game")); shutil.copytree(os.path.join(HERE, "tools"), os.path.join(TO, "tools"))
P = os.path.join(TO, "game", "scripts", "data.gd"); s = open(P, encoding="utf8").read(); W = os.path.join(TO, "game", "scripts", "commanders.gd"); w = open(W, encoding="utf8").read(); UI = os.path.join(TO, "game", "assets", "ui"); new = ""; have = set(re.findall(r'^\t"(\w+)": \{"tier"', s, re.M))
for id_, name, short, like, tier, shared, job, can, cost in ROWS:
    rules = like if like in have else "archer"; row = re.search(r'^\t"%s": (\{.*\}),' % rules, s, re.M).group(1)
    for k, v in (("tier", str(tier)), ("name", '"%s"' % name), ("short", '"%s"' % short), ("job", '"%s"' % job), ("can", str(can).replace("'", '"')), ("cost", "{%s}" % ", ".join('"%s": %d' % x for x in zip(("gold", "wood", "stone", "mana"), cost) if x[1]))): row = put(row, k, v)
    if shared: row = put(row, "shared", "true")
    if id_ in TEXT: row = put(row, "text", '"%s"' % TEXT[id_])
    new += '\t"%s": %s,\n' % (id_, row)
    for part in ("card_", "top_", "chip_"):          # its picture is the other one's, under its own name
        a = os.path.join(UI, part + like + ".png")
        if os.path.exists(a) and os.path.exists(a + ".import"): shutil.copy(a, os.path.join(UI, part + id_ + ".png")); t = open(a + ".import", encoding="utf8").read(); open(os.path.join(UI, part + id_ + ".png.import"), "w", encoding="utf8").write(re.sub(r'^uid=.*\n', "", t, flags=re.M))
s = s.replace("const TOWERS := {\n", "const TOWERS := {\n" + new, 1); s = re.sub(r'(const TOWER_IDS := \[[^\]]*)\]', lambda m: m.group(1) + "".join(', "%s"' % r[0] for r in ROWS) + "]", s, count=1); open(P, "w", encoding="utf8", newline="\n").write(s)
w = re.sub(r'(\t"marshal": \{(?s:.*?)"towers": \[[^\]]*)\]', lambda m: m.group(1) + "".join(', "%s"' % r[0] for r in ROWS if not r[5]) + "]", w, count=1)
if '"shared"' not in w and "SHARED" not in w: w = w.replace("return id in ALL[now].towers)", 'return id in ALL[now].towers or Data.TOWERS[id].get("shared", false))', 1)
open(W, "w", encoding="utf8", newline="\n").write(w); print("%d invented towers in %s" % (len(ROWS), os.path.relpath(TO, HERE)))
