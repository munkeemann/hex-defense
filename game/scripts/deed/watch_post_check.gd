extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var f: Foe = c.foe("sneak", 100.0); Traits.look(c.g); t.deed.step(0.3)
	c.ok(f.sneaks and not f.hidden and f.woes.has("shown"), "whoever hides in its reach is seen"); c.ok(t.deed.ready() and t.target == f, "he points at him"); t.deed.fires(f); c.ok(not t.deed.ready(), "once"); c.ok(not f.woes.has("mark"), "and does no more")
	c.learn(t, ["b"]); t.deed.step(0.3); var a: Tower = null; c.ok(f.woes.has("mark") and c.near_(f.woes.mark[0], 1.1), "Signal Horn: 10% more from everybody")
	for v: Vector2i in t.deed.beside(): if a == null and c.g.w.why_here("archer", v) == "": c.g.put_tower("archer", v, true, 0); a = c.g.towers[v]
	c.learn(t, ["b", "b"]); Deed.lend(c.g); c.ok(a != null and c.near_(a.wait(), Data.TOWERS.archer.cd * 0.9), "Alarm Bell: the archer beside it is a tenth faster"); c.learn(t, ["b", "a"]); Deed.lend(c.g); c.ok(c.near_(a.wait(), Data.TOWERS.archer.cd), "without it he is not")
	var i: int = 0; while t.cells.has(c.road[i]): i += 1
	var o: Foe = c.one("sneak", i, 0.5, 100.0); t.deed.beat = 0.0; t.deed.step(0.3); c.ok(not o.woes.has("shown"), "whoever hides elsewhere stays hidden"); c.learn(t, ["b", "b", "b"]); t.deed.beat = 0.0; t.deed.step(0.3); c.ok(o.woes.has("shown"), "until the owl finds him")
