extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var l := []; var first: Foe = c.foe("orc", 900.0); first.frozen = 0.0
	for i in 7: var f: Foe = c.foe("orc", 900.0) if i else first; f.frozen = 0.0; f.position = first.position + Vector3(0.6 * i, 0, 0); f.at = f.position; l.append(f)
	var d: Deed = t.deed; var fly := func() -> void: for i in 60: d.step(0.05)
	t.target = l[0]; d.fires(l[0]); c.ok(d.stones.size() == 1, "one stone"); fly.call(); c.ok(l.filter(func(f): return c.lost(f) > 0.0).size() == 5 and d.stones.is_empty(), "one hit and four jumps"); c.ok(c.near_(c.lost(l[0]), t.dmg()) and c.near_(c.lost(l[1]), 0.85 * t.dmg(), 0.05), "the first %d, the next %d" % [c.lost(l[0]), c.lost(l[1])])
	for f: Foe in l: f.hp = f.full; f.position = first.position + Vector3(4.0 * l.find(f), 0, 0); f.at = f.position
	d.fires(l[0]); fly.call(); c.ok(c.lost(l[0]) > 0.0 and c.lost(l[1]) == 0.0, "4 paces are too far to jump"); l[0].hp = 900.0; l[0].frozen = 9.0; d.fires(l[0]); fly.call(); c.ok(c.lost(l[1]) > 0.0 and c.lost(l[2]) == 0.0, "but not off one who lies on the ground")
	for f: Foe in l: f.hp = f.full; f.frozen = 0.0
	l[0].woes.free = 1.5; d.fires(l[0]); fly.call(); c.ok(c.lost(l[1]) > 0.0, "nor off one the Swinging Log has just thrown down"); l[0].woes.erase("free")
	var said := []
	for dt: float in [0.0167, 0.1]:
		for f: Foe in l: f.hp = f.full; f.position = first.position + Vector3(0.6 * l.find(f), 0, 0); f.at = f.position
		d.fires(l[0]); for i in ceili(3.0 / dt): d.step(dt)
		said.append(l.map(func(f): return roundi(c.lost(f))))
	c.ok(said[0] == said[1], "the same in small and in large steps (3x): %s" % [said[0]])
	c.learn(t, ["a", "b", "b"]); for f: Foe in l: f.hp = f.full; f.frozen = 0.0; f.position = first.position + Vector3(0.6 * l.find(f), 0, 0); f.at = f.position
	d.fires(l[0]); c.ok(d.stones.size() == 2, "Twin Shot: two stones"); fly.call(); c.ok(l.filter(func(f): return c.lost(f) > 0.0).size() >= 6, "Fifth Hop: %d hit" % l.filter(func(f): return c.lost(f) > 0.0).size()); c.learn(t, ["a", "a", "a"]); c.ok(d.num("keeps") > 1.0, "Wild Bounce: each jump %d%%" % roundi(d.num("keeps") * 100))
