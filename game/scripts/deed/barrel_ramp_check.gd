extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var l: Array = t.cells.keys(); l.sort_custom(func(a, b): return Hex.centre(a).distance_to(Hex.centre(t.foot[0])) < Hex.centre(b).distance_to(Hex.centre(t.foot[0])))
	var row := []; for i in 2: var f: Foe = c.foe("orc", 900.0); f.frozen = 9.0; f.cell = l[0 if i == 0 else -1]; var p := Hex.centre(f.cell); f.at = Vector3(p.x, 0, p.y); row.append(f)
	var fly: Foe = c.foe("harpy", 900.0); t.target = row[0]; t.deed.fires(row[0]); c.ok(t.deed.rolls.size() == 1 and l.size() >= 3, "a barrel is on its way over %d hexagons" % l.size()); for i in 40: t.deed.step(0.05)
	c.ok(c.near_(c.lost(row[0]), t.dmg()) and c.near_(c.lost(row[1]), 1.6 * t.dmg()) and c.lost(fly) == 0.0 and t.deed.rolls.is_empty(), "it runs down the first (%d) and bursts on the last (%d)" % [c.lost(row[0]), c.lost(row[1])])
	c.learn(t, ["a", "a", "a"]); row[0].dead = true; Blows.pools.clear(); row[1].hp = 900.0; t.deed.fires(row[1]); for i in 60: t.deed.step(0.05)
	c.ok(Blows.pools.has(row[1].cell), "Pitch Filling: the road burns where it bursts"); t.deed.fires(row[1]); t.deed.dawn(); c.ok(t.deed.rolls.is_empty(), "in the morning none is left")
	var said := []; c.learn(t, []); row[0].dead = false
	for dt: float in [0.0167, 0.05, 0.1]:
		for f: Foe in row: f.hp = f.full
		t.deed.fires(row[0]); for i in ceili(3.0 / dt): t.deed.step(dt)
		said.append([roundi(c.lost(row[0])), roundi(c.lost(row[1]))])
	c.ok(said[0] == said[1] and said[1] == said[2] and said[0][0] > 0, "the same in small and in large steps (3x): %s" % [said])
	c.learn(t, ["b"]); c.ok(t.cells.size() > l.size() or t.base_range() == 5, "Long Lip: %d hexagons" % t.cells.size())
