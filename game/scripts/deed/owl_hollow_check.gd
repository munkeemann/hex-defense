extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var a: Foe = c.one("orc", mid, 0.9, 99.0); var b: Foe = c.one("sneak", mid, 0.1, 99.0); Traits.look(g); c.ok(t.deed.aims() == b, "the stealthed first"); var ha := a.hp; var hb := b.hp; t.deed.fires(a); t.deed.fires(b); for i in 8: t.deed.step(0.05)
	c.ok(a.hp < ha and c.near_((hb - b.hp) / t.dmg(), 2.5, 0.05), "a dive takes %d from an orc, %d from a stealthed one" % [ha - a.hp, hb - b.hp]); c.learn(t, ["a", "a", "b"]); hb = b.hp; t.deed.fires(b); for i in 8: t.deed.step(0.05)
	c.ok(c.near_((hb - b.hp) / t.dmg(), 4.0, 0.05), "Night Queen: four times")
