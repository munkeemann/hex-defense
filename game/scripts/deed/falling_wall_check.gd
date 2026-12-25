extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var d: Deed = t.deed; d.dusk(); c.ok(not d.ready(), "nobody there: it stands")
	var f: Foe = c.foe("goblin", 1.0); f.path = c.road; f.frozen = 0.0; var next: Vector2i = f.path[f.i + 1]; if t.cells.has(next): c.ok(not d.ready(), "one goblin: it waits")
	for i in 65: t.cool = 0.0; t.wind = -1.0; d.step(0.05)
	c.ok(d.ready(), "but not for ever"); var l := [f]; for i in 3: var o: Foe = c.foe("orc", 2000.0); o.frozen = 0.0; o.path = c.road; l.append(o)
	c.ok(d.ready(), "a crowd: it falls"); l[2].frozen = 9.0; var fly: Foe = c.foe("harpy", 900.0); d.fires(l[1]); c.ok(c.near_(c.lost(l[1]), t.dmg()) and c.near_(c.lost(l[2]), 1.25 * t.dmg(), 0.1) and c.lost(fly) == 0.0 and f.dead, "all under it: %d, %d who stands still, nobody who flies" % [c.lost(l[1]), c.lost(l[2])])
	c.learn(t, ["a", "a", "a"]); d.fires(l[1]); d.step(0.05); c.ok(c.near_(l[1].rate(), 0.65) and l[1].bare_for > 3.0, "Iron Studs break armor, Rubble leaves %d%% of his pace" % roundi(l[1].rate() * 100)); for i in 110: d.step(0.05)
	c.ok(d.on.is_empty() and d.rubble <= 0.0, "for 5 s"); c.learn(t, ["b", "b", "b"]); l[3].hp = 9000.0; l[3].frozen = 0.0; l[3].woes.erase("free"); d.fires(l[3]); c.ok(c.near_(l[3].frozen, 1.5), "Dead Weight: he lies for %.1f s" % l[3].frozen)
