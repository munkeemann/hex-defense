extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.archers_(); var near: Array = Blows.helped(c.g, t, 2); var a: Tower = near[0] if near else null; Deed.lend(c.g); c.fight(); c.ok(a != null and Deed.ears.has(a), "it listens to the archers beside it")
	if a == null: return
	var on: Array = c.reach(t); var f: Foe = c.one("orc", on[0], 0.5, 99.0); var o: Foe = c.one("orc", on[-1], 0.5, 99.0); t.deed.idle = 0.0; c.ok(not t.deed.ready(), "nobody calls: they wait"); c.g.strike(f, 1.0, a); c.ok(t.deed.ready() and t.target == f, "an archer strikes somebody: they aim at the same one, not at who is nearest to the castle"); c.g.shots.clear(); t.deed.fires(f); c.ok(c.g.shots.size() == 2 and t.deed.cry == null, "two arrows for him: %d, %s" % [c.g.shots.size(), t.deed.cry])
	c.g.shots.clear(); c.ok(not t.deed.ready(), "answered"); t.deed.step(2.1); c.ok(t.deed.ready() and t.target == o, "after 2 s alone: whoever is nearest to the castle"); c.learn(t, ["a", "a", "a"]); t.deed.fires(f); c.ok(c.g.shots.size() == 3, "Third Archer: three arrows"); c.g.shots.clear()
	c.learn(t, ["a", "a", "b"]); var h: Foe = c.one("harpy", on[0], 0.5, 99.0); c.g.strike(h, 1.0, t); c.ok(h.pulled, "Weighted Nets: flyers sink low")
