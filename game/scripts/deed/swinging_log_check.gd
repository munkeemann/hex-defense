extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var l := []; for i in 3: var o: Foe = c.foe("orc", 900.0); o.frozen = 0.0; l.append(o)
	var fly: Foe = c.foe("harpy", 900.0); t.target = l[0]; c.g.tower_fires(t); c.ok(l.all(func(f): return c.near_(c.lost(f), t.dmg())) and c.lost(fly) == 0.0, "everyone before it gets %d, nobody who flies" % t.dmg()); c.ok(l.all(func(f): return c.near_(f.frozen, 0.6) or f.frozen > 1.0), "and lies for a moment: %.1f s" % l[0].frozen)
	var man := Drill.Man.new(); man.hp = 50.0; man.foe = l[1]; l[1].duel = man; c.ok(c.near_(c.hit(l[1]), 12.5) and c.near_(c.hit(l[0]), 10.0), "whom a soldier holds: a quarter more"); l[1].duel = null; man.free()
	c.learn(t, ["a", "a", "a"]); var f: Foe = c.foe("ironclad", 2000.0); t.target = f; c.g.tower_fires(t); c.ok(f.bare_for > 2.9, "Oak Spikes break armor"); var was: float = f.hp; for i in 17: t.deed.step(0.05)
	c.ok(c.near_(was - f.hp, 0.35 * t.dmg(), 0.1), "Second Swing: %d again on the way back" % (was - f.hp)); var n := t.cells.size(); c.learn(t, ["b"]); c.ok(t.cells.size() > n, "Long Ropes: %d hexagons instead of %d" % [t.cells.size(), n])
	c.learn(t, ["b", "b", "b"]); f = c.foe("orc", 2000.0); t.target = f; c.g.tower_fires(t); c.ok(f.woes.get("push", 0.0) > 0.0, "Ram's Head throws them back")
