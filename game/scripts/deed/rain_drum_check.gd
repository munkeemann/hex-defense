extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var h: Dictionary = c.g.w.h.duplicate(); var way_: Array = c.g.way(0).duplicate(); var t: Tower = c.put(); c.fight(); t.cool = 999.0; var o: Foe = c.foe("orc", 50.0); o.frozen = 0.0; t.deed.fires(o)
	c.ok(c.near_(o.woes.get("wet", 0.0), 4.0), "soaked for 4 s"); c.ok(c.g.w.h == h and c.g.way(0) == way_, "neither land nor water nor road has changed")
	var plain: float = c.hit(o); var spire := Tower.new(); c.ok(plain > 0.0, "other towers hit him as before without the skill"); spire.free(); o.frozen = 0.0; Tide.throw_back(c.g, o, 1.0); c.ok(c.near_(o.woes.push, 1.5), "thrown 1.5 instead of 1"); o.woes.erase("push"); o.woes.erase("again"); o.woes.erase("throws"); Tide.throw_back(c.g, o, 9.0); c.ok(c.near_(o.woes.push, 11.0), "never more than 2 farther")
	c.learn(t, ["b", "b", "a"]); var i: Foe = c.foe("ironclad", 50.0); i.woes.erase("rained"); t.deed.fires(i); c.ok(c.near_(i.woes.wet, 8.0) and i.bare_for > 5.0 and i.slow > 0.0, "Long Soak 8 s, Salt Rain takes his armor, Cold Rain slows him"); i.bare_for = 0.0; t.deed.fires(i); c.ok(i.bare_for <= 0.0, "his armor only the first time")
	c.learn(t, ["a", "a", "b"]); var q: Foe = c.foe("orc", 50.0); q.frozen = 0.0; for k in 3: q.frozen = 0.0; q.woes.erase("free"); t.deed.rolls = k; t.deed.fires(q); if k < 2: c.ok(q.frozen <= 0.0, "roll %d: no thunder" % (k + 1))
	c.ok(q.frozen > 0.5, "Thunder Beat: with the third all stagger")
