extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var road: Array = c.g.way(0); var at := []
	for v: Vector2i in c.g.w.h: for k in 6:          # where its arch spans their road and a player may build it
		if not at.is_empty(): continue
		var on := Hex.stand(c.id, v, k); var hole := Hex.at_steps([Vector2i(1, 0), Vector2i(2, 0)], v, k); var i := road.find(hole[0]) if hole[0] in road else road.find(hole[1])
		if i > 9 and i < road.size() - 6 and not on.any(func(u): return u in road or not c.g.w.h.has(u)) and c.g.w.misfits(c.id, on).is_empty(): at = [v, k, i]
	c.ok(not at.is_empty(), "there is a place where its arch spans the road: %s" % [at]); if at.is_empty(): return
	var build := func(more := []) -> Tower: c.clear(); c.g.walls.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.day = 0; c.g.put_tower(c.id, at[0], true, at[1]); c.t = c.g.towers[at[0]]; c.learn(c.t, more); Deed.lend(c.g); c.road.assign(c.g.way(0)); c.fight(); c.t.deed.dusk(); return c.t
	var t: Tower = build.call(); c.ok(c.g.way(0) == road and t.deed.road().size() > 0 and t.foot.size() == 6, "they still walk below it"); var k: int = at[2]; var two: Foe = c.one("goblin", k - 1, 0.5, 5.0); c.g.queue = [[INF, "orc", 0], [INF, "orc", 0], [INF, "orc", 0], [INF, "orc", 0]]; for i in 200: if two.i <= k: c.g.step(0.05)
	c.ok(t.deed.fell_ == 0 and two.i > k, "for one goblin it does not fall, he walks through"); var l := []; for i in 7: l.append(c.one("orc", k - 1 - i / 2, 0.3 + 0.3 * (i % 2), 20.0))
	for i in 60: c.g.step(0.05)
	c.ok(t.deed.x != null and t.dealt > 0.0, "for seven orcs it does, and strikes the first: %d" % t.dealt); for i in 100: c.g.step(0.05)
	c.ok(l.all(func(f): return f.i <= k + 1), "none of them gets through"); c.ok(l.any(func(f): return f.woes.has("mark") and c.near_(f.woes.mark[0], 2.0)), "who waits takes twice as much"); var bird: Foe = c.one("harpy", 3, 0.5, 100.0); c.ok(Deed.stops(c.g, bird) == null, "who flies is not stopped"); var n := 0.0; while t.deed.x and n < 40.0: c.g.step(0.05); n += 0.05
	c.ok(n + 6.0 >= 13.0 and n + 5.0 < 26.0, "it stood %.0f s" % (n + 6.0)); for i in 100: c.g.step(0.05)
	c.ok(l.any(func(f): return f.i > k + 1) and t.deed.x == null and t.deed.says()[0][1] == "used tonight", "then they go on, and it falls no second time")
	t = build.call(["a", "a", "a"]); var o: Foe = c.one("ironclad", k, 0.4, 900.0); t.deed.step(0.05); c.ok(t.deed.x != null and c.near_(c.lost(o), t.dmg() * Data.ARMOR, 1.0), "a giant is worth the gate too"); var had: float = c.lost(o); t.deed.pour = 0.0; t.deed.step(0.05); c.ok(c.lost(o) > had, "Murder Holes hurt who waits"); Deed.down(c.g, t.deed.x); t.deed.step(0.05); c.ok(t.deed.x == null, "Second Winch: whoever has waited gets through"); t.deed.step(t.deed.REST); c.ok(t.deed.x != null, "then it falls again")
	t = build.call(["b", "b", "b"]); o = c.one("ironclad", k, 0.4, 900.0); t.deed.step(0.05); t.deed.step(0.05); c.ok(o.bare_for > 4.0, "Hot Sand takes the armor off"); c.ok(t.deed.lends().has("reach") and c.near_(t.deed.x.full, Data.TOWERS.great_portcullis.own.iron * 1.5 * (1.0 + (Data.LEVELS[4].dmg - 1.0) * 0.5), 2.0), "Thick Bars: %d health; the drums beat" % t.deed.x.full); Deed.down(c.g, t.deed.x); c.ok(t.deed.lends().is_empty(), "and fall silent")
	t = build.call(); for i in 6: c.one("orc", k, 0.4, 50.0)
	t.deed.step(0.05); var stood: bool = t.deed.x != null and c.g.walls.size() == 1; Deed.night_over(c.g); c.ok(stood and c.g.walls.is_empty() and t.deed.x == null, "in the morning the gate is open again")
