extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.hp = 100.0; var t: Tower = c.put(); var a: Tower = null
	for v: Vector2i in t.deed.beside(): if a == null and c.g.w.why_here("archer", v) == "": c.g.put_tower("archer", v, true, 0); a = c.g.towers[v]
	var today: int = c.g.day; c.g.day = 0; c.ok(t.deed.pick == 1 and t.deed.toll() == 0, "a new one is lit, for nothing if nobody hides"); c.g.day = 2; c.ok(t.deed.toll() == 2, "a night with sneaks costs 2"); t.deed.pick = 0
	Deed.nightfall(c.g); c.fight(); var f: Foe = c.foe("sneak", 400.0); f.cell = c.road[c.reach(a if a else t)[0]]; t.deed.step(0.3); Traits.look(c.g); c.ok(f.hidden and c.g.hp == 100.0, "nothing paid: it is dark and nobody is seen")
	t.deed.pick = 1; Deed.nightfall(c.g); t.aim_cells(c.g.w); t.deed.step(0.3); Traits.look(c.g); c.ok(c.g.hp == 98.0 and not f.hidden and f.woes.has("shown"), "2 health paid: it burns, he is seen"); c.ok(a != null and Traits.may(a, f), "and the archer beside it may shoot him")
	c.ok(t.deed.ready() and t.target == f, "he lifts the pole for him"); t.deed.fires(f); c.ok(not t.deed.ready(), "once"); c.ok(not f.woes.has("mark") and f.slow <= 0.0, "and it does no more")
	c.learn(t, ["b", "a", "b"]); c.ok(t.deed.toll() == 0, "Tea Break: for nothing, sneaks or not"); t.deed.step(0.3); c.ok(c.near_(f.rate(), 0.85), "Pale Moths: %.2f of his pace" % f.rate())
	c.learn(t, ["b", "b", "a"]); c.ok(t.deed.toll() == 1, "Cheap Oil: 1 health"); t.deed.step(0.3); c.ok(c.near_(f.woes.mark[0], 1.1), "Long List: 10% more damage"); var was: int = a.base_range(); Deed.lend(c.g); c.ok(a.base_range() == was + 1, "Second Lamp: the archer beside it reaches %d instead of %d" % [a.base_range(), was]); c.g.day = today
