extends RefCounted
## What a tower with a file of its own looks like at work: tools/shot.sh hits_deed@grave_lantern [WxH]   -> out/hex_deed_<tower>.png: four moments of it by night beside two archers. More: hits_deed@<tower>@4aba (its level and picks), @4aban = from near by, @1gn = it meets giants (a share of health: Blows.bite). Called by hitshow.gd (c), which lends the ground, the road and the camera.
## Whom it meets, and when one looks: seconds after its first blow, or after nightfall if it never strikes ("dusk").
const MEETS := {"air": ["harpy", "harpy", "wyvern", "harpy", "orc", "harpy"], "armor": ["ironclad", "orc", "ironclad", "goblin", "ironclad"], "sight": ["sneak", "goblin", "sneak", "sneak", "shade"], "": ["goblin", "orc", "ironclad", "wolf_rider", "orc", "troll"]}
const WHEN := {"": [0.05, 0.35, 0.8, 1.8], "gargoyle_ledge": [0.18, 0.5, 0.85, 1.4], "sky_whale": [0.1, 1.2, 2.2, 3.2], "gulper_serpent": [0.05, 0.3, 0.7, 1.5], "nine_black_bells": [0.08, 0.35, 0.7, 2.4], "raven_parliament": [0.6, 1.2, 1.8, 3.4], "council_ring": [0.2, 0.9, 1.6, 3.0], "great_turntable": [0.2, 1.2, 2.4, 3.6], "great_portcullis": [0.3, 2.2, 4.2, 6.2], "grave_lantern": [0.05, 0.4, 1.0, 2.0], "ragged_scarecrow": [0.05, 0.3, 0.7, 1.6], "hiring_hall": [0.3, 1.6, 2.6, 3.8], "hound_kennels": [0.3, 1.2, 2.0, 3.2]}
const DUSK := ["offering_bowl", "grudge_urn", "burial_cart", "salvage_yard", "foragers_hut", "great_storehouse", "long_parapet", "raven_parliament", "council_ring", "great_turntable", "great_portcullis"]
const ROAD := ["toll_house", "great_portcullis", "hiring_hall", "hound_kennels", "mast_nets", "foragers_hut"]          ## these ask for the real road; the one over the meadow is only drawn
static func strip(c: Node, words: Array) -> void:
	var g: Node3D = c.g; var id: String = words[0]; if not Data.TOWERS.has(id): print("no tower ", id); return
	c.clear(); await c.frames(2); seed(5); var at: Array = c.ground(id) if id in ROAD else c.meadow(id); var t: Tower = c.raise(id, at); var how: String = words[1] if words.size() > 1 else ""; var giants := "g" in how; how = how.replace("g", "")
	if how: t.lvl = int(how[0]); t.picks = Array(how.substr(1).replace("n", "").split("", false)); t.show_level(); t.aim_cells(g.w)
	var n := 0; for q: Array in Hex.near(at[0].x & 1, 4): var v: Vector2i = at[0] + q[1]; if n < 2 and Hex.dist(v, at[0]) > 1 and not v in c.road and g.w.h.has(v) and g.w.misfits("archer", Hex.stand("dot", v)).is_empty(): g.put_tower("archer", v, true, 0); n += 1
	if id == "great_turntable": for i in [2, 5]: g.put_tower("archer", t.foot[i], true, 0)          # on the disc, or nobody sees it turn anything
	var can: Array = t.d.get("can", []); var kinds: Array = ["harpy", "ironclad", "sneak", "harpy", "ironclad", "orc", "sneak"] if can.size() > 1 else MEETS.get(can[0] if can else "", MEETS[""]); if giants: kinds = ["goblin", "troll", "goblin", "champion", "orc", "juggernaut"]
	var l: Array = c.reach(t); if l.is_empty(): l = range(1, c.road.size() - 1).filter(func(i): return Hex.dist(c.road[i], at[0]) < 5)          # it has no reach of its own
	if t.d.kind == "summon": g.res.silver = 99; var post: int = maxi(c.road.find(Drill.before(g, t.id, t.foot, t.cells)), 7); l = range(post - 6, post - 2)          # they come towards its soldiers, and those are paid
	for i in kinds.size(): var f: Foe = c.one(kinds[i], clampi(l[0] + (i * maxi(l.size() / kinds.size(), 1)) % l.size(), 1, c.road.size() - 2), 0.3 + 0.1 * (i % 5), 9.0); f.lane = [-0.2, 0.25, 0.0, 0.2, -0.1, 0.1, -0.25][i % 7]
	var mid := Vector3.ZERO; for f: Foe in g.foes: mid += f.position / g.foes.size()
	mid = mid.lerp(t.position, 0.5); g.want = Vector3(mid.x, 0, mid.z); g.want_zoom = clampf(9.0 + Data.TOWERS[id].range * 1.1, 10.0, 20.0); if how.ends_with("n"): g.want = t.position; g.want_zoom = 7.0
	if giants: var f := Deed.strongest(c.g.foes.filter(func(x): return t.cells.has(x.cell))); g.want = Vector3(f.position.x, 0, f.position.z).lerp(Vector3(t.position.x, 0, t.position.z), 0.35); g.want_zoom = 13.0
	g.want_yaw = 0.0; g.look = g.want; g.zoom = g.want_zoom; g.yaw = 0.0; g.aim_camera(1.0); g.hp = 100.0; if t.deed and t.deed.options().size() > 1: t.deed.pick = 0 if id in DUSK else 1
	c.fight(); if t.deed: Deed.nightfall(g)
	g.set_process(true); await c.frames(1); var pics: Array[Image] = []; var since := -99.0 if not id in DUSK else 0.0; var was := -1.0; var gone := 0.0
	while pics.size() < 4 and gone < 25.0:
		await c.frames(1); var dt: float = c.get_process_delta_time(); gone += dt
		if since < -5.0: since = 0.0 if was >= 0.0 and t.wind < 0.0 else since; was = t.wind
		else: since += dt
		if since >= (c.when if c.when.size() == 4 else [0.2, 0.55, 2.4, 4.6] if giants else WHEN.get(id, WHEN[""]))[pics.size()]: pics.append(await c.shot())
	if pics.size() < 4: print("only ", pics.size(), " moments of ", id, ": it met nobody"); if pics.is_empty(): return
	var a := pics[0].get_width(); var b := pics[0].get_height(); var all := Image.create(a * 2 + 6, b * 2 + 6, false, pics[0].get_format()); all.fill(Color.WHITE)
	for i in pics.size(): all.blit_rect(pics[i], Rect2i(0, 0, a, b), Vector2i((i % 2) * (a + 6), (i / 2) * (b + 6)))
	all.save_png("%s/hex_deed_%s%s.png" % [c.out, id, "_" + how if how else ""]); printerr("SHOT ", id)
