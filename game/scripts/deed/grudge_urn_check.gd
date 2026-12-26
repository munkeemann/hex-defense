extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; c.g.hp = 100.0; var t: Tower = c.put(); c.fight(); Deed.lend(c.g)
	c.ok(t.deed.full(), "a new urn is full"); var l := []; for i in 3: l.append(c.foe("orc", 100.0))
	t.target = null; c.ok(t.deed.ready(), "three in reach are enough"); t.deed.fires(l[0]); c.ok(l.all(func(f): return c.near_(c.lost(f), t.dmg())) and not t.deed.full(), "it bursts over all of them, %d each, and is empty" % t.dmg()); c.ok(not t.deed.ready(), "and waits")
	Deed.bleeds(c.g, 7.0, l[0]); c.ok(not t.deed.full() and t.deed.says()[0][1] == "7 of 12", "7 lost to an enemy: %s" % t.deed.says()[0][1]); c.g.hp = 90.0; Deed.pay(c.g, t, 2); for i in 2: c.g.strike(c.foe("goblin", 0.1), 99999.0, null, true)
	c.ok(t.deed.says()[0][1] == "11 of 12", "2 paid to a tower, two goblins fallen in its reach: %s" % t.deed.says()[0][1]); c.g.strike(c.foe("skeleton", 0.1), 99999.0, null, true); c.ok(not t.deed.full(), "a skeleton leaves no ash"); c.g.strike(c.foe("troll", 0.1), 99999.0, null, true); c.ok(t.deed.full(), "a troll counts twice: full again")
	c.learn(t, ["a", "a", "a"]); t.deed.memory.grudge = 12.0; t.deed.fires(l[0]); c.ok(c.near_(t.deed.memory.grudge, 4.08) and c.near_(l[0].slow, 4.0), "Old Grudges keep a third, Choking Dust slows for 4 s")
	c.learn(t, ["b", "b", "b"]); c.ok(c.near_(t.deed.num("full"), 8.04) and t.base_range() == 4 + Data.LEVELS[4].range, "Whisperer: full with 8 (%s); Wide Mouths: reach %d, one more than without" % [t.deed.num("full"), t.base_range()]); c.g.hp = 40.0; for f: Foe in l: f.hp = f.full
	t.deed.memory.grudge = 12.0; t.deed.fires(l[0]); for i in 30: t.deed.step(0.05)
	c.ok(c.near_(c.lost(l[1]), 2.0 * t.dmg()), "Last Word: with the castle below half it bursts twice")
