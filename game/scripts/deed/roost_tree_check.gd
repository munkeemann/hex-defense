extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.hp = 100.0; var t: Tower = c.put(); c.fight(); var o: Foe = c.foe("orc", 100.0); var fly := func(s: float) -> void: for i in roundi(s * 20): t.deed.step(0.05)
	c.ok(not t.deed.ready(), "an orc alone does not wake them"); var h: Foe = c.foe("wyvern", 100.0); c.ok(t.deed.ready() and t.target == h, "a wyvern does"); t.deed.fires(h); c.ok(c.lost(h) == 0.0, "they need a moment to get there"); fly.call(3.0)
	c.ok(c.near_(c.lost(h), 3.0 * t.dmg()) and c.lost(o) == 0.0, "three ravens, %d each, and none for the orc" % t.dmg()); var two: Foe = c.foe("wyvern", 100.0); h.hp = 10.0; t.deed.fires(h); fly.call(3.0); c.ok(h.dead and c.near_(c.lost(two), 2.0 * t.dmg()), "one bird for whom one is enough, the others take the next")
	t.deed.pick = 1; Deed.nightfall(c.g); c.ok(c.g.hp == 97.0 and t.deed.paid and t.deed.ravens() == 6, "3 castle health at dusk: six ravens"); t.deed.pick = 0; Deed.nightfall(c.g); c.ok(t.deed.ravens() == 3, "nothing paid: three")
	c.learn(t, ["b"]); c.ok(t.deed.ravens() == 5, "Full Branches: five"); c.learn(t, ["a", "a", "a"]); t.deed.fires(two); fly.call(2.0); c.ok(two.pulled, "Wing Clippers: he flies low, all can hit him"); two.dead = true; var had: int = c.g.res.silver; for i in 2: var w: Foe = c.foe("harpy", 0.1); t.deed.fires(w); fly.call(3.0)
	c.ok(c.g.res.silver == had + 1, "Shiny Things: a silver for two harpies")
	c.learn(t, ["b", "b", "b"]); c.ok(t.deed.aims() == o, "Boot Thieves: now the orc has to fear them"); t.deed.fires(o); fly.call(3.0); c.ok(o.dead or c.lost(o) > 0.0, "and he loses %d" % c.lost(o))
