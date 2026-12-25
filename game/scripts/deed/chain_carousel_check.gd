extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var d: Deed = t.deed; d.dusk(); var a: Foe = c.foe("orc", 9000.0); var b: Foe = c.foe("orc", 9000.0); var fly: Foe = c.foe("harpy", 900.0)
	var by: Array = t.cells.keys().filter(func(v): return t.foot.any(func(u): return Hex.dist(u, v) == 1)); var far: Array = t.cells.keys().filter(func(v): return not v in by); c.ok(by.size() > 6 and far.size() > 4, "%d hexagons beside it, %d farther out" % [by.size(), far.size()])
	a.cell = by[0]; b.cell = far[0]; for i in 4: d.fires(a)
	c.ok(c.near_(c.lost(a), 4.0 * t.dmg()) and c.near_(c.lost(b), 2.0 * t.dmg()) and c.lost(fly) == 0.0, "four balls: %d close up, %d farther out, none in the air" % [c.lost(a), c.lost(b)])
	c.learn(t, ["a", "a", "a"]); d.dusk(); for i in 12: t.cool = t.wait(); d.fires(a)
	c.ok(c.near_(t.cool, t.wait() / 1.25, 0.02) and a.bare_for > 2.9, "Wild Spin: after 12 balls the next comes after %.2f instead of %.2f s" % [t.cool, t.wait()]); for i in 100: d.step(0.05)
	c.ok(d.run == 0, "after a rest it begins slowly again"); c.learn(t, ["b", "b", "b"]); d.fires(a); c.ok(a.woes.has("push"), "Heavy Swing throws them back")
