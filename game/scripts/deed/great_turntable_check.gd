extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); var on: Array = []
	for u: Vector2i in t.foot: for k in 6: if on.is_empty() and Hex.stand("row", u, k).all(func(q): return q in t.foot): on = [u, k]
	c.g.put_tower("ballista", on[0], true, on[1]); var b: Tower = c.g.towers[on[0]]; Deed.lend(c.g); var built: Dictionary = b.cells.duplicate(); var stood: Vector3 = b.model.position
	c.ok(b.arc() == 0 and b.lent[0].text == "Turns with the disc, +125% damage" and c.near_(b.dmg(), Data.TOWERS.ballista.dmg * 2.25) and c.near_(b.position.y, c.g.board.y_of(on[0]) + 0.35), "a ballista stands on the disc and keeps its narrow aim")
	c.fight(); t.deed.dusk(); t.deed.step(0.05); c.ok(b.cells.keys() == built.keys(), "it begins the night as it was built"); var ways := {}; for k in 6: for v: Vector2i in t.deed.views[b][0][k]: ways[v] = k
	c.ok(range(6).all(func(k): return t.deed.turned(b, k).all(func(v): return v in t.foot)), "turned, it still stands on the disc"); var sides := range(6).filter(func(k): return not t.deed.views[b][0][k].is_empty()); c.ok(sides.size() > 3, "it can look %d ways, %d hexagons together, %d at a time" % [sides.size(), ways.size(), built.size()])
	# one enemy on the far side, one before it: it turns for the many, and one bolt strikes one row
	var far: int = sides.filter(func(k): return k in [2, 3, 4])[0]; var there: Array = t.deed.views[b][0][far].keys(); var here: Array = b.cells.keys(); var put := func(v: Vector2i) -> Foe: var f: Foe = c.one("orc", 3, 0.5, 100.0); f.cell = v; f.at = c.g.board.over(v); f.position = f.at; f.frozen = 99.0; return f
	var l := [put.call(there[0]), put.call(there[-1])]; var secs := 0.0; while t.deed.at != far and secs < 6.0: t.deed.step(0.05); secs += 0.05
	c.ok(t.deed.at == far and secs < 3.5 and b.side == (on[1] + far) % 6 and b.cells.has(there[0]), "the disc turns to them in %.1f s, the ballista with it" % secs); c.ok(absf(angle_difference(b.model.rotation.y, -(on[1] + far) * PI / 3.0)) < 0.6, "one sees it turned"); if here: l.append(put.call(here[0]))
	b.target = l[0]; b.dealt = 0.0; c.g.rush(b, b.dmg()); for i in 20: c.g.run_on(c.g.shots[-1], 0.05) if c.g.shots else null
	c.ok(c.lost(l[0]) > 0.0 and (l.size() < 3 or c.lost(l[2]) == 0.0), "one bolt strikes the row before it and nobody behind it")
	for x in l: x.dead = true; c.g.foes.erase(x); x.queue_free()
	var seen_ := []; for i in 40: t.deed.step(0.05); seen_.append(t.deed.at)
	c.ok(seen_[-1] == seen_[0], "with nobody there it rests"); c.learn(b, ["a"]); t.deed.step(0.05); c.ok(is_same(b.cells, t.deed.views[b][1]) and b.side == (on[1] + t.deed.at) % 6, "an upgrade in the night does not turn it back")
	t.deed.dawn(); c.ok(b.side == on[1] and b.cells.keys() == built.keys() and b.model.position.distance_to(stood) < 0.001 and absf(angle_difference(b.model.rotation.y, -on[1] * PI / 3.0)) < 0.001, "in the morning it stands as it was built"); c.learn(b, [])
	var d: float = b.dmg(); var w: float = b.wait(); var r: int = b.base_range(); c.g.state = c.g.BUILD; c.learn(t, ["a", "a", "a"]); Deed.lend(c.g); c.ok(c.near_(b.wait(), w * 0.8) and c.near_(b.dmg(), d * 1.3) and b.knows.has("armor"), "Oiled Rollers, Iron Rims, Great Weights: \"%s\"" % b.lent[0].text)
	c.learn(t, ["b", "b", "b"]); Deed.lend(c.g); c.ok(b.base_range() == r + 1 and b.knows.has("sight") and b.law.get("first", 1.0) == 2.0, "Raised Planks, Lookout Rail, Quick Aim: \"%s\"" % b.lent[0].text)
