extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var g: Node = c.g; var t: Tower = c.put(); var a: Tower = null; var s := -1; var plain := 0
	for id: String in ["spear_thrower"]: for v: Vector2i in t.deed.beside(): if a == null and g.w.why_here(id, v) == "": s = 0; g.put_tower(id, v, true, 0); a = g.towers[v]; plain = a.cells.size()
	c.ok(a != null, "a Spear Thrower stands beside it"); if a == null: return
	Deed.lend(g); c.ok(a.arc() == 90 and a.cells.size() > plain and c.near_(a.dmg(), a.d.dmg * 1.15), "his fan: 30 to %d degrees, %d hexagons instead of %d, +15%% damage" % [a.arc(), a.cells.size(), plain]); c.ok(a.lent[0].text == "60\u00b0 wider fan, +15% damage", "his panel says: %s" % a.lent[0].text)
	c.learn(t, ["a", "a", "a"]); Deed.lend(g); c.ok(a.arc() == 150 and c.near_(a.dmg(), a.d.dmg * 1.15 * 1.15 * 1.1) and c.near_(a.wait(), a.d.cd * 0.9), "Soft Rests, Spare Quivers, Turning Forks: %s" % a.lent[0].text)
	c.learn(t, ["b", "b", "b"]); Deed.lend(g); c.ok(a.base_range() == a.d.range + 1, "Foot Planks: he reaches one farther"); c.fight(); t.deed.dusk(); var f: Foe = c.one("sneak", 1, 0.5, 100.0); f.cell = t.deed.beside()[0]; var far: Foe = c.one("sneak", 0, 0.5, 100.0); t.deed.step(0.3); c.ok(f.woes.has("shown") and c.near_(f.woes.mark[0], 1.15), "Stakes and Lamps: who comes close is seen and takes 15% more"); c.ok(t.foot.any(func(v): return Hex.dist(v, far.cell) <= 3) or not far.woes.has("shown"), "who is far away is not")
	c.g.state = c.g.BUILD; g.remove(t.cell); c.ok(a.arc() == 30 and a.lent.is_empty(), "taken down, his fan is as it was")
	load("res://scripts/deed/hands_check.gd").run_for(c)
	var H: GDScript = load("res://scripts/deed/hands_check.gd"); var x: Dictionary = H.gain(c, ["spear_thrower", "spear_thrower", "spear_thrower"], 1); H.gain(c, ["mangonel", "mangonel"], 1); H.gain(c, ["archer", "archer", "archer"], 1)
	c.ok(x.more > 0.1, "Spear Throwers at the wall do more")
