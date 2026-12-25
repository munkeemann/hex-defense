extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.day = 0; var t: Tower = c.put(); var f: Array = t.foot; var y: int = c.bare[f[0]]
	c.ok(f.map(func(v): return c.g.w.h[v] - y) == [1, 1, 1, 2, 2, 3], "three steps of ground, 1, 2 and 3 higher"); t.deed.settle(); c.ok(c.near_(t.position.y, y * Hex.LEVEL + 0.03), "the model stands where the ground was")
	var a := []; for i in [0, 3, 5]: c.g.put_tower("archer", f[i], true, 0); a.append(c.g.towers[f[i]])
	Deed.lend(c.g); c.ok(a.map(func(x): return t.deed.step_of(x)) == [0, 1, 2] and a[0].cells.size() < a[2].cells.size(), "an archer on each: he sees %d hexagons from the low one, %d from the top" % [a[0].cells.size(), a[2].cells.size()])
	c.ok(a[0].position.y < a[1].position.y and a[1].position.y < a[2].position.y, "each stands higher"); var r: int = a[0].base_range(); var d: float = Data.TOWERS.archer.dmg; c.ok(c.near_(a[0].dmg(), d * 1.25) and c.near_(a[1].dmg(), d * 1.5) and c.near_(a[2].dmg(), d * 1.75), "and strikes harder: %.1f, %.1f, %.1f instead of %.1f" % [a[0].dmg(), a[1].dmg(), a[2].dmg(), d]); c.learn(t, ["b", "a", "a"]); Deed.lend(c.g)
	c.ok(a[0].base_range() == r + 1 and a[1].base_range() == r and a[2].base_range() == r, "Low Walls: only the low step reaches further"); c.ok(c.near_(a[2].dmg(), d * 2.75) and c.near_(a[1].dmg(), d * 1.5), "Range Flags: only the top step strikes harder"); c.ok(c.near_(a[1].wait(), Data.TOWERS.archer.cd * 0.85), "Spare Racks: all are quicker: \"%s\"" % a[2].lent[0].text)
	c.learn(t, ["a", "b", "b"]); Deed.lend(c.g); a[1].spent = {"gold": 100}; a[1].day = c.g.day; var had: int = c.g.res.gold; t.deed.dusk(); c.ok(c.g.res.gold == had + 25 and a[1].spent.gold == 75, "Rope Lift: 25 of 100 come back at dusk, once"); c.ok(t.deed.brings() == {"gold": 70}, "Berry Vines bring 70")
	c.fight(); var u: Array = t.deed.beside().filter(func(v): return v in c.road); var o: Foe = c.one("orc", c.road.find(u[0]) if u else 3); if not u: o.cell = t.deed.beside()[0]
	t.deed.step(0.6); c.ok(o.slow > 0.0 and c.near_(o.chill, 0.7), "Drain Spouts slow whoever walks past its foot")
