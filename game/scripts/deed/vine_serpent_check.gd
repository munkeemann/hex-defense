extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var small: Foe = c.one("orc", mid, 0.9, 9.0); var big: Foe = c.one("ironclad", mid, 0.2, 60.0); for f: Foe in [small, big]: f.frozen = 0.0
	t.deed.fires(null); c.ok(big.frozen > 2.9 and small.frozen <= 0.0, "the biggest stands still for %.1f s" % big.frozen); c.ok(big.bare_for > 6.0, "his armor is broken for all, 4 s longer than the hold"); var hp := big.hp; for i in 62: t.deed.step(0.05)
	c.ok(c.near_(hp - big.hp, 6.0 * (t.dmg() + t.bite() * big.full), 0.05 * t.dmg()), "six squeezes, each with %.1f%% of his health: %d of %d" % [100 * t.bite(), hp - big.hp, big.full]); c.ok(t.deed.held.is_empty(), "then it lets go"); var never := 0; for i in 1200: Blows.step(g, 0.05); big.frozen -= 0.05; never += int(big.frozen > 0.0); if t.deed.aims() == big: t.deed.fires(null)
	c.ok(never < 600, "even one alone with it is held for %d%% of a minute" % (never / 12)); c.learn(t, ["a", "a", "b"]); c.ok(t.many() == 2 and c.near_(t.deed.num("holds"), 4.0), "Long Coil 4 s, Twin Tail two")
