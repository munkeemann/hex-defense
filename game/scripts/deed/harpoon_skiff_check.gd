extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var l: Array = c.reach(t); var r: int = l[-1]; var o: Foe = c.one("orc", r, 0.5, 50.0); o.frozen = 0.0; var hp := o.hp
	c.ok(t.deed.aims() == o, "it aims at whoever is before the bow"); t.deed.fires(o); var to: float = o.woes.get("push", 0.0); c.ok(o.hp < hp and to >= 1.0 and to <= 3.0, "speared and reeled back by %.1f hexagons, never forward" % to); var i0 := o.i; for i in 30: if o.woes.has("push"): Blows.fly_back(c.g, o, 0.05)
	c.ok(o.i < i0 and Hex.dist(o.cell, t.foot[0]) <= 5 and o.i >= 0, "he stands where the road runs nearest to the bow"); o.dead = true; c.g.foes.erase(o)
	var b: Foe = c.one("troll", r, 0.5, 9.0); b.frozen = 0.0; t.deed.fires(b); c.ok(not b.woes.has("push") and b.hp < b.full, "a troll is speared but not reeled"); c.learn(t, ["a", "a", "b"]); t.deed.fires(b); c.ok(b.woes.get("push", 0.0) > 0.0, "Whale Winch: now he is"); b.dead = true; c.g.foes.erase(b)
	var k: Foe = c.one("troll", r, 0.5, 9.0); k.tag = "boss"; k.frozen = 0.0; t.deed.fires(k); c.ok(not k.woes.has("push"), "never a king")
