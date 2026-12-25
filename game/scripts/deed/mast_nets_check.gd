extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var sky: Array[Vector2i] = Flight.way(c.g.w, 0); var at := []
	for i in range(sky.size() * 2 / 3, 3, -1):          # across their flight line, where a player may build it
		for k in 6: if at.is_empty() and Hex.stand(c.id, sky[i], k).slice(1).all(func(u): return not u in sky) and c.g.w.misfits(c.id, Hex.stand(c.id, sky[i], k)).is_empty(): at = [sky[i], k, i]
	c.ok(not at.is_empty(), "there is ground under their flight line: %s" % [at]); if at.is_empty(): return
	var fly := func(kind := "harpy", more := []) -> Foe:
		c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.put_tower(c.id, at[0], true, at[1]); c.t = c.g.towers[at[0]]; c.learn(c.t, more); Deed.lend(c.g); c.fight(); c.t.deed.dusk(); var f := Foe.new(); c.g.add_child(f); f.setup(kind, sky, 100.0); f.i = at[2] - 3; f.s = 0.5; f.cell = sky[f.i]; f.place(c.g); c.g.foes.append(f); return f
	var secs := func(f: Foe) -> float:
		var n := 0.0; while f.i < at[2] + 2 and n < 60.0: c.g.step(0.05); n += 0.05
		return n
	var a: Foe = fly.call(); c.ok(c.t.deed.lines() > 0, "its panel knows their flight line crosses it: %s" % [c.t.deed.says()]); var free: float = 4.0 * 1.732 / a.speed; var took: float = secs.call(a); c.ok(took > free + 4.0 and took < free + 5.5, "a harpy hangs in it: %.1f s for a way of %.1f" % [took, free]); c.ok(c.t.deed.had.size() == 1 and a.air and not a.pulled, "she stays up there, once is enough")
	a = fly.call(); while a.frozen <= 0.0 and a.i < at[2] + 2: c.g.step(0.05)
	c.ok(a.cell == at[0] and a.woes.has("mark") and a.woes.has("bound"), "she hangs over its own ground and is an easy target"); var was: float = c.lost(a); for i in 40: c.g.step(0.05)
	c.ok(c.lost(a) == was, "it does not hurt"); a = fly.call("harpy", ["b", "b"]); secs.call(a); c.ok(c.lost(a) > 60.0, "Barbed Hooks do: %d" % c.lost(a)); a = fly.call("harpy", ["a", "a"]); secs.call(a); c.ok(a.slow > 0.0 and c.near_(a.chill, 0.65), "Lead Weights: she flies on slowly (%.1f s left at %.2f of her pace, caught %d, still in %d)" % [a.slow, a.chill, c.t.deed.had.size(), c.t.deed.hung.size()])
	var o: Foe = c.one("orc", c.reach(c.t)[0] if c.reach(c.t) else 3); c.t.deed.step(0.05); c.ok(not c.t.deed.had.has(o.get_instance_id()), "who walks passes below"); a = fly.call("harpy", ["b", "b", "b"]); c.ok(c.t.law.get("lend", {}).has("touch"), "Crow's Nest lends its eyes")
	var got := []; for dt: float in [1.0 / 60, 0.05, 0.1]:          # 3x speed on a slow computer makes long steps
		a = fly.call("harpy", ["b", "b"]); for i in roundi(12.0 / dt): c.g.step(dt)
		got.append(c.lost(a))
	c.ok(got[0] > 60.0 and got.all(func(n): return absf(n - got[0]) < got[0] * 0.05), "the hooks do the same at every speed: %s" % [got.map(func(n): return roundi(n))])
