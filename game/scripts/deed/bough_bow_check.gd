extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var a: Foe = c.one("orc", mid, 0.9, 99.0); var b: Foe = c.one("harpy", mid, 0.1, 99.0); a.frozen = 9.0; b.frozen = 9.0; c.ok(t.deed.aims() == b, "a flyer first, though he is behind"); g.shots.clear(); t.deed.fires(b)
	c.ok(g.shots.size() == 2 and g.shots.all(func(x): return x.foe == b), "both arrows for him"); c.learn(t, ["a", "a", "a"]); g.shots.clear(); t.deed.fires(b); c.ok(g.shots.size() == 3, "Third Elf"); g.shots.clear()
