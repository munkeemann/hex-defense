extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.deed.dusk(); var l := []; for i in 5: l.append(c.foe("harpy", 400.0 + i))
	var low := func() -> int: return l.filter(func(f): return f.pulled).size()
	var m: Tower = c.raise("mangonel", c.ground("mangonel")); c.ok(not Traits.may(m, l[4]), "a mangonel strikes no harpy"); c.ok(t.deed.ready() and t.target == l[4], "it calls the strongest first"); t.deed.fires(l[4]); c.ok(low.call() == 3 and l[4].pulled, "three dive"); c.ok(Traits.may(m, l[4]), "and now the mangonel may"); c.ok(not t.deed.ready(), "it holds no more than three")
	var secs := func(s: float) -> void: for i in roundi(s * 20): Blows.step(c.g, 0.05); t.deed.step(0.05)
	secs.call(4.8); c.ok(low.call() == 3, "nearly 5 s later still"); secs.call(0.4); c.ok(low.call() == 0 and t.deed.ready(), "then they are up again, and it calls anew")
	var walks: Foe = c.foe("orc", 900.0); t.deed.fires(null); t.deed.step(0.3); c.ok(not walks.woes.has("low") and c.near_(walks.rate(), 0.75), "who walks by creeps: %.2f of his pace" % walks.rate()); secs.call(6.0); c.ok(l[0].slow <= 0.0 or c.near_(l[0].rate(), 1.0), "who flies high does not")
	c.learn(t, ["b", "b", "b"]); t.deed.fires(null); c.ok(c.near_(c.lost(l[4]), 30.0 * 2.8 * 1.25), "Hidden Nails: %d on each, the grudge counted in" % c.lost(l[4])); c.ok(c.near_(l[4].woes.low, 7.0) and c.near_(l[4].woes.mark[0], 1.25), "Loud Rags 7 s, Grudge List +25%"); secs.call(8.0)
	c.learn(t, ["a", "a", "a"]); t.deed.fires(null); t.deed.step(0.3); c.ok(low.call() == 5, "Small Cousin: all five"); c.ok(c.near_(l[4].rate(), 0.51), "Itchy Straw: %.2f of their pace" % l[4].rate())
