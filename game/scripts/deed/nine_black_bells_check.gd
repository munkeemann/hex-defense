extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); var d: Deed = t.deed; c.fight(); c.g.hp = 100.0; d.dusk()
	var secs := func(s: float) -> void: for i in roundi(s * 20): Blows.step(c.g, 0.05); d.step(0.05); for f: Foe in c.g.foes: f.frozen -= 0.05
	var spot := -1; for i: int in c.reach(t): if spot < 0 and t.cells.has(c.road[mini(i + 2, c.road.size() - 1)]) and i + 3 < c.road.size(): spot = i
	var up := func(kind: String, hp: float) -> Foe: var f: Foe = c.one(kind, spot, 0.5, hp); f.frozen = 0.0; return f
	var a: Foe = up.call("harpy", 400.0); c.ok(not d.ready(), "one harpy who has a way to go: they wait"); a.i += 40; c.ok(d.ready(), "before she gets away they ring"); a.i -= 40
	var b: Foe = up.call("harpy", 400.0); var w: Foe = up.call("orc", 400.0); c.ok(not d.ready(), "two and an orc: still not"); var x: Foe = up.call("wyvern", 4000.0); c.ok(d.ready(), "a wyvern: at once")
	d.fires(x); c.ok(c.g.hp == 98.0 and d.rung == 1, "one ringing costs 2 health, however many fall"); c.ok([a, b, x].all(func(f): return f.pulled and f.frozen > 2.9) and w.frozen <= 0.0 and w.slow <= 0.0, "three lie stunned for 3 s, the orc walks on"); c.ok(not d.ready(), "who lies there needs no second ringing")
	var m: Tower = c.raise("mangonel", c.ground("mangonel")); c.ok(Traits.may(m, x), "a mangonel may strike all of them"); secs.call(3.1); c.ok(x.frozen <= 0.0 and x.pulled, "then they fly on, low"); secs.call(4.1); c.ok(not x.pulled, "and are up again after 7 s")
	c.g.hp = Deed.FLOOR + 1; c.ok(not d.ready(), "a weak castle pays for no ringing"); c.g.hp = 100.0; secs.call(6.0)
	for f: Foe in [a, b, x]: f.woes.clear(); f.frozen = 0.0; f.pulled = false
	c.learn(t, ["a", "a", "a"]); c.ok(d.price() == 1, "Alms Box: 1 health"); d.fires(x); c.ok(c.near_(x.frozen, 4.0), "Heavy Clappers: 4 s"); d.step(0.05); c.ok(c.near_(w.rate(), 0.8) and x.slow <= 0.0, "Deep Gong: who walks keeps %.2f of his pace" % w.rate())
	for f: Foe in [a, b, x]: f.woes.clear(); f.frozen = 0.0; f.pulled = false; f.hp = f.full
	d.falls.clear(); c.learn(t, ["b", "b", "b"]); c.ok(c.near_(t.wait(), 12.0 * 0.8 * 0.78, 0.05), "Bell Wheels: every %.1f s" % t.wait()); d.fires(x); c.ok(c.near_(x.woes.mark[0], 1.3), "Silver Rims: +30%"); secs.call(0.5); c.ok(c.near_(c.lost(x), 45.0 * 2.8 * 1.3, 0.2) and c.lost(w) == 0.0, "Hard Fall: %d on each, the rims counted in" % c.lost(x))
	c.g.hp = Deed.FLOOR; for f: Foe in c.g.foes: f.pulled = false; f.woes.clear(); f.frozen = 0.0
	c.ok(not d.ready(), "a weak castle pays for no ringing"); c.g.hp = 100.0; c.ok(d.ready(), "a sound one does")
