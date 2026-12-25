extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); Deed.lend(c.g); var v: Vector2i = Drill.before(c.g, t.id, t.foot, t.cells); var k: int = c.road.find(v); c.ok(k >= 0, "they run out to the road, step %d of it" % k)
	var o: Foe = c.one("orc", maxi(1, k - 2), 0.5, 100.0); for i in 120: if i < 60 or c.lost(o) <= 0.0: c.g.step(0.05)          # where the roads meet may be a few steps further
	var l: Array = t.deed.pack(); c.ok(l.size() == 2 and l.all(func(m): return m.x < k + 0.4), "two hounds are on the road"); c.ok(t.law.march == 1.35 and c.lost(o) > 0.0, "quick ones, and they bite: %d" % c.lost(o))
	for f: Foe in c.g.foes.duplicate(): f.dead = true; c.g.foes.erase(f); f.queue_free()
	var m: Drill.Man = l[0]; m.leave(); m.x = m.stop; m.cell = m.path[int(m.x)]; var far := maxi(1, int(m.x) - 4); var s: Foe = c.one("sneak", far, 0.5, 100.0); s.path = m.path; s.i = far; s.cell = m.path[far]; s.frozen = 99.0; var was: float = m.stop; t.deed.beat = 0.0; t.deed.step(0.05)
	c.ok(m.stop < was or int(was) <= Drill.SHY, "the scent leads him further up the road: from %.1f to %.1f" % [was, m.stop]); s.i = int(m.x); s.cell = m.cell; t.deed.beat = 0.0; t.deed.step(0.05); c.ok(s.woes.has("shown") and t.deed.told.size() == 1, "he barks, all see the hidden one")
	c.ok(not s.slow > 0.0, "nobody is slowed"); c.learn(t, ["a", "a", "a"]); t.deed.beat = 0.0; t.deed.step(0.05); c.ok(s.slow > 0.0 and c.near_(s.chill, 0.75), "Pack Howl slows by a quarter"); c.learn(t, ["b", "b", "b"]); c.ok(t.deed.num("scent") == 5.0 and t.base_range() == 4, "Keen Noses: scent 5, reach 4")
	c.g.strike(s, 1.0, t); c.ok(s.woes.has("mark") and c.near_(s.woes.mark[0], 1.15), "Marked Prey marks him"); s.woes.erase("mark")
	var man := Drill.Man.new(); man.t = c.raise("archer", c.ground("archer", 0.3)); man.foe = s; c.g.men.append(man); c.ok(c.near_(t.deed.worth(s, 10.0), 13.0), "whom a soldier holds they bite 30% harder"); c.g.men.erase(man); man.free()
