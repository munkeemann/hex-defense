extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var f: Foe = c.one("orc", mid, 0.5, 99.0); f.frozen = 0.0; for i in 7: g.strike(f, t.dmg(), t)
	c.ok(f.woes.burrs == 5 and c.near_(f.rate(), 0.6), "five burrs at most, 60% of his pace"); var q: Foe = c.one("orc", mid, 0.2, 99.0); c.ok(t.deed.aims() == q, "it goes on with the next who is not full"); for i in 104: Blows.step(g, 0.05)
	c.ok(not f.woes.has("burr") and t.deed.on(f) == 0, "after 5 s they fall off"); c.learn(t, ["a", "a", "a"]); for i in 5: g.strike(f, t.dmg(), t)
	c.ok(c.near_(f.chill, 0.5), "More Hooks: 50%"); f.hp = 0.5; g.strike(f, 99.0, t); if not f.dead: f.hurt(9999.0, g)
	c.ok(t.deed.on(q) == 2, "Burr Burst: his neighbour has two"); c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; t = c.put(); c.fight(); t.cool = 999.0; l = c.reach(t); f = c.one("sneak", l[l.size() / 2], 0.5, 99.0); Traits.look(g)
	c.ok(t.deed.aims() == f, "it finds a goblin sneak in its reach")
