extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.archers_(); var l: Array = t.deed.friends(); c.ok(l.size() == 2, "two archers hear it"); c.fight(); t.deed.dusk(); c.ok(not t.deed.ready(), "nobody there, no beat")
	var x: Tower = l[0]; var f: Foe = null; for i in c.road.size(): if f == null and l.all(func(a): return a.cells.has(c.road[i])): f = c.one("orc", i, 0.5, 9999.0)
	if f == null: for i in c.road.size(): if f == null and x.cells.has(c.road[i]): f = c.one("orc", i, 0.5, 9999.0)
	f.frozen = 99.0; t.deed.look = 0.0; c.ok(t.deed.ready(), "an enemy before one of them: it beats"); var both: int = l.filter(func(a): return a.choose(c.g) != null).size(); var cools: Array = l.map(func(a): return a.cool); t.deed.fires(null)
	c.ok(t.deed.joined == both and l.map(func(a): return a.cool) == cools and l.all(func(a): return a.blows == 0 and a.aid == 1.0), "%d strike at once, their own blows go on as before" % both); c.idle(1.5); c.ok(c.near_(c.lost(f), both * x.d.dmg / x.d.cd * 2.0, 0.5), "each gives as much as in 2 s: %.0f" % c.lost(f))
	var u: Tower = null; for v: Vector2i in t.deed.beside(): if u == null and c.g.w.why_here("quill_fan", v) == "": c.g.put_tower("quill_fan", v, true, 0); u = c.g.towers[v]
	if u: u.d = u.d.duplicate(); u.d.dmg = 10.0; u.d.cd = 5.0; u.d.range = 3; u.d.arc = 360; u.aim_cells(c.g.w); c.foe("orc", 9999.0).frozen = 99.0; u.cool = 5.0; t.deed.span = -1; t.deed.fires(null); c.ok(c.near_(u.cool, 3.0) or u.nearest(c.g) == null, "a tower with a deed for a weapon strikes 2 s sooner: %.1f s left" % u.cool)
	c.learn(t, ["b", "b", "b"]); c.ok(c.near_(t.wait(), 8.0 * Data.LEVELS[4].cd * 0.85), "Small Drums: every %.1f s" % t.wait()); f.frozen = 0.0; f.woes.clear(); var near: Foe = c.foe("orc", 9999.0); near.frozen = 0.0; t.deed.beats = 0; t.deed.fires(null); c.ok(near.slow > 2.9 and near.frozen <= 0.0, "Iron Beaters slow for 3 s"); for i in 3: t.deed.fires(null)
	c.ok(c.near_(near.frozen, 2.0), "Bronze Gong: the fourth beat stuns for %.1f s" % near.frozen); c.learn(t, ["a", "a", "a"]); c.ok(t.base_range() == 2 + Data.LEVELS[4].range + 1 and c.near_(t.deed.num("secs"), 2.4), "War Horn: one farther, Painted Skin: 2.4 s of fire"); t.deed.beats = 2; t.deed.fires(null); c.ok(t.deed.again > 0.0, "Third Beater: the third beat comes twice"); t.deed.step(0.5); c.ok(t.deed.again <= 0.0 and t.deed.joined > 0, "half a second later")
	var n := []; for dt in [1.0 / 60.0, 0.1]:          # three times as fast on a slow machine the steps are six times as long
		c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; t = c.put(); c.archers_(); c.fight(); t.deed.dusk(); var l2: Array = t.deed.friends(); for x2: Tower in l2: for i in c.road.size(): if x2.cells.has(c.road[i]): c.one("orc", i, 0.5, 9999.0).frozen = 999.0; break
		for i in roundi(40.0 / dt): c.g.step(dt); for q: Foe in c.g.foes: q.frozen = 999.0
		n.append(t.deed.beats)
	c.ok(n[0] >= 4 and absi(n[0] - n[1]) <= 1, "in 40 s it beats %d times in small steps, %d times in large ones" % n)
	load("res://scripts/deed/hands_check.gd").run_for(c)
	var H: GDScript = load("res://scripts/deed/hands_check.gd"); var few: Dictionary = H.gain(c, ["archer", "archer"], 2); var many_: Dictionary = H.gain(c, ["archer", "archer", "archer", "archer", "archer", "archer"], 2); H.gain(c, ["ballista", "ballista", "archer", "archer"], 2)
	c.ok(few.more > 0.12 and many_.as > 2.0 * few.as, "the more towers round it, the more it is worth")
