extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var a: Foe = c.one("orc", mid, 0.4, 9.0); var b: Foe = c.one("goblin", mid, 0.7, 9.0); var bird: Foe = c.one("harpy", mid, 0.5, 9.0); var ha := a.hp; var hb := b.hp; var hc := bird.hp; t.target = a; g.tower_fires(t)
	c.ok(a.hp < ha and b.hp < hb and bird.hp == hc, "it scratches everybody beside it, nobody in the air"); c.learn(t, ["b"]); g.tower_fires(t); c.ok(a.slow > 0.0 and c.near_(a.rate() if a.frozen <= 0.0 else a.chill, 0.85), "Hooked Thorns: 15% slower"); c.learn(t, ["b", "b", "b"]); c.ok(t.base_range() == 2, "Long Runners: two hexagons")
