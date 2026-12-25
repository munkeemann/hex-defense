extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var d: Deed = t.deed; var f: Foe = c.foe("orc", 900.0); f.path = c.road; f.frozen = 0.0
	c.ok(d.ready(), "somebody on the road in reach: it tips"); d.fires(f); c.ok(d.lies.size() == 2 and d.lies.has(f.cell) and d.lies.keys().all(func(v): return v in c.road and t.cells.has(v)), "spikes on 2 hexagons of road, from his feet on: %s" % [d.lies.keys()])
	for i in 21: d.step(0.05)
	c.ok(c.near_(c.lost(f), 2.0 * t.dmg()), "two steps in a second: %.1f" % c.lost(f)); f.frozen = 9.0; for i in 20: d.step(0.05)
	c.ok(c.near_(c.lost(f), 2.0 * t.dmg()), "who stands stunned takes no step"); var bird: Foe = c.foe("harpy", 900.0); bird.frozen = 0.0; bird.cell = d.lies.keys()[0]; for i in 20: d.step(0.05)
	c.ok(c.lost(bird) == 0.0, "nor who flies"); for i in 120: d.step(0.05)
	c.ok(d.lies.is_empty(), "after 7 s they are trodden down")
	c.learn(t, ["a", "a", "a"]); var big: Foe = c.foe("troll", 900.0); big.path = c.road; big.frozen = 0.0; d.fires(big); c.ok(d.lies.size() == 3, "Full Load: 3 hexagons"); for i in 11: d.step(0.05)
	c.ok(c.near_(big.frozen, 1.0) and c.near_(big.chill, 0.8), "Giant Caltrop stuns a troll for %.1f s, tar leaves %d%% of his pace" % [big.frozen, roundi(big.chill * 100)]); d.dusk(); c.ok(d.lies.is_empty(), "a new night begins on a clean road")
