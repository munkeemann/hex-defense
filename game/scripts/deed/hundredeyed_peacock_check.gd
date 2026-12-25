extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var on := []; for i in 9: var f: Foe = c.one("orc", mid, 0.1 + 0.05 * i, 999.0); f.frozen = 0.0; on.append(f)
	var bird: Foe = c.one("harpy", mid, 0.1, 999.0); var thief: Foe = c.one("sneak", mid, 0.1, 999.0); thief.frozen = 0.0; bird.frozen = 0.0; Traits.look(g); t.deed.fires(null); var w: Array = g.foes.filter(func(f): return f.woes.has("watched")); c.ok(w.size() == 8 and bird in w and thief in w, "eight at once, the flyer and the stealthed among them")
	c.ok(bird.pulled and thief.woes.has("shown") and bird.rate() <= 0.61, "she sinks, he is seen, both go slowly"); var n := 0
	for i in 400:
		if i % 20 == 0: t.deed.fires(null)
		Blows.step(g, 0.05); for f: Foe in g.foes: f.slow = maxf(0.0, f.slow - 0.05)
		n += int(bird.woes.has("watched"))
	c.ok(n > 120 and n < 260, "in 20 s she is watched for %d s, no more than half" % (n / 20)); c.learn(t, ["a", "a", "a"]); c.ok(t.many() == 12 and c.near_(t.deed.num("parting"), 2.5), "More Eyes 12, Parting Look")
