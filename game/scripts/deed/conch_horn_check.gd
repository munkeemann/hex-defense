extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var r: int = c.reach(t)[0]; var o: Foe = c.one("orc", r, 0.5, 50.0); o.frozen = 0.0; var way := func(f: Foe) -> float: return f.i + f.s
	var far := []; for k in 5: far.append(0.0)
	for k in 5: o.i = r; o.s = 0.5; o.cell = o.path[r]; o.woes.erase("again"); t.deed.fires(o); far[k] = o.woes.get("push", 0.0); o.woes.erase("push")
	c.ok(c.near_(far[0], 1.5) and c.near_(far[1], 1.125) and c.near_(far[2], 0.75) and c.near_(far[3], 0.375) and far[4] == 0.0, "thrown four times, less each time, then he stands firm: %s" % [far])
	o.woes.erase("throws"); o.woes.again = 2.0; c.ok(t.deed.aims() == null, "who has just been thrown is left alone"); o.woes.erase("again"); Tide.soak(o, 4.0); t.deed.fires(o); c.ok(c.near_(o.woes.push, 2.25), "soaked he flies half as far again: %.2f" % o.woes.push); o.dead = true; c.g.foes.erase(o)
	var b: Foe = c.one("troll", r, 0.5, 9.0); b.frozen = 0.0; t.deed.fires(b); c.ok(c.near_(b.woes.push, 0.75), "a troll half as far"); b.dead = true; c.g.foes.erase(b)
	var h: Foe = c.one("harpy", r, 0.5, 9.0); h.frozen = 0.0; c.ok(t.deed.aims() == null, "no flyers"); c.learn(t, ["a", "b"]); if t.cells.has(h.cell): c.ok(t.deed.aims() == h, "with Gull Call flyers, too")
	h.dead = true; c.g.foes.erase(h); var n := 0; for i in 5: var f: Foe = c.one("goblin", r, 0.2 + 0.1 * i, 99.0); f.frozen = 0.0
	c.learn(t, []); t.deed.fires(null); for f: Foe in c.g.foes: n += int(f.woes.has("throws"))
	c.ok(n == 3, "three at once: %d" % n)
