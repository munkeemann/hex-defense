extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var a: Foe = c.one("orc", mid, 0.9, 99.0); a.frozen = 0.0; var b: Foe = c.one("harpy", mid, 0.1, 99.0); var ha := a.hp; for i in 80: t.deed.step(0.05)
	c.ok(a.hp < ha and b.hp == b.full, "one swarm stays on one enemy: %d in 4 s" % (ha - a.hp)); a.cell = Vector2i(-50, -50); ha = a.hp; for i in 20: t.deed.step(0.05)
	c.ok(a.hp < ha, "also where the hives do not reach"); a.dead = true; for i in 40: t.deed.step(0.05)
	c.ok(b.hp < b.full, "then the next one, in the air too"); c.learn(t, ["a", "a", "a"]); var d: Foe = c.one("orc", mid, 0.5, 99.0); for i in 60: t.deed.step(0.05)
	c.ok(t.deed.out.size() == 2 and d.hp < d.full, "Two Swarms, two enemies")
