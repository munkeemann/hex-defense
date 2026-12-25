extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; c.g.hp = 100.0; var t: Tower = c.put(); c.fight(); Deed.lend(c.g)
	c.ok(t.deed.full(), "a new urn is full"); var l := []; for i in 3: l.append(c.foe("orc", 100.0))
	t.target = null; c.ok(t.deed.ready(), "three in reach are enough"); t.deed.fires(l[0]); c.ok(l.all(func(f): return c.near_(c.lost(f), t.dmg())) and not t.deed.full(), "it bursts over all of them, %d each, and is empty" % t.dmg()); c.ok(not t.deed.ready(), "and waits")
	Deed.bleeds(c.g, 7.0, l[0]); c.ok(not t.deed.full() and t.deed.says()[0][1] == "7 of 8", "7 lost to an enemy: %s" % t.deed.says()[0][1]); c.g.hp = 90.0; Deed.pay(c.g, t, 5); c.ok(t.deed.full(), "5 paid to a tower: full again")
	c.learn(t, ["a", "a", "a"]); t.deed.memory.grudge = 12.0; t.deed.fires(l[0]); c.ok(c.near_(t.deed.memory.grudge, 6.72) and c.near_(l[0].slow, 4.0), "Old Grudges keep a third, Choking Dust slows for 4 s")
	c.learn(t, ["b", "b", "b"]); c.ok(c.near_(t.deed.num("full"), 5.36) and t.base_range() == 4 + Data.LEVELS[4].range, "Whisperer: full with 6 (%s); Wide Mouths: reach %d, one more than without" % [t.deed.num("full"), t.base_range()]); c.g.hp = 40.0; for f: Foe in l: f.hp = f.full
	t.deed.memory.grudge = 12.0; t.deed.fires(l[0]); for i in 30: t.deed.step(0.05)
	c.ok(c.near_(c.lost(l[1]), 2.0 * t.dmg()), "Last Word: with the castle below half it bursts twice")
