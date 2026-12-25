extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); var at: Vector2i = t.cell; var w: World = c.g.w
	# land of our own round it: two forests, three rocks, one meadow; everything is put back at the end
	var h: Dictionary = w.h.duplicate(); var feat: Dictionary = w.feat.duplicate(); var l: Array = t.deed.beside(); c.ok(l.size() == 6, "six hexagons round it")
	for i in 6: w.feat[l[i]] = "forest" if i < 2 else "rocks" if i < 5 else "castle"
	var loose: bool = w.loose; w.loose = true; c.ok(t.deed.land() == {"wood": 2, "stone": 3, "gold": 0}, "it counts %s" % t.deed.land()); c.ok(t.deed.brings() == {"stone": 27}, "and takes what gives most: %s" % t.deed.brings())
	c.learn(t, ["a", "a"]); c.ok(t.deed.brings() == {"stone": 39, "wood": 20}, "Deep Baskets, Second Path: %s" % t.deed.brings()); c.learn(t, ["b", "b"]); c.ok(t.deed.brings() == {"stone": 43, "gold": 12}, "Berry Stall, Wheelbarrow: %s" % t.deed.brings())
	c.learn(t, ["b", "b", "a"]); t.deed.memory.mornings = 0; t.deed.dawn(); var one: Dictionary = t.deed.brings(); t.deed.dawn(); var two: Dictionary = t.deed.brings(); c.ok(two.stone == 2 * one.stone and two.gold == 2 * one.gold, "Drying Loft: %s, then %s" % [one, two])
	for i in 6: w.feat[l[i]] = "castle" if i else "forest"
	var v: Vector2i = l[0]; var o: Tower = null
	w.feat = feat; w.h = h; w.loose = loose; c.learn(t, [])
	for q: Vector2i in Hex.near(at.x & 1, 2).map(func(x): return at + x[1]): if o == null and Hex.dist(q, at) == 2 and w.why_here(c.id, q) == "": c.g.put_tower(c.id, q, true, 0); o = c.g.towers[q]
	if o:
		var both: Array = t.deed.beside().filter(func(q): return q in o.deed.beside()); var a: Dictionary = t.deed.land(); var b: Dictionary = o.deed.land(); var sum := 0; for k in b: sum += b[k]
		c.ok(both.size() > 0 and sum <= 6 - both.size(), "a second hut two steps away gets nothing from the %d they share: %s, %s" % [both.size(), a, b])
	c.learn(t, ["a", "a", "b"]); c.archers_(); Deed.lend(c.g); var x: Array = t.deed.friends(true).filter(func(q): return q.id == "archer"); c.ok(x.is_empty() or c.near_(x[0].wait(), Data.TOWERS.archer.cd * 0.9), "Supper Pot: %d archers beside it are a tenth faster" % x.size())
	load("res://scripts/deed/hands_check.gd").run_for(c)
