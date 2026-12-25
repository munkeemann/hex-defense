extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); var d: Deed = t.deed; var m: Tower = c.raise("mangonel", c.ground("mangonel")); c.fight(); var bird: Foe = c.foe("harpy", 400.0); var iron: Foe = c.foe("ironclad", 400.0); var sly: Foe = c.foe("sneak", 400.0); var orc: Foe = c.foe("orc", 400.0); var all := [bird, iron, sly, orc]
	var night := func(p: int) -> void:
		for f: Foe in all: f.woes.clear(); f.pulled = false; f.bare_for = 0.0; f.slow = 0.0; f.colds.clear(); f.hp = f.full; f.hidden = f.sneaks
		d.pick = p; d.dusk(); t.aim_cells(c.g.w); d.step(0.05); Traits.look(c.g)
	var free := func() -> Array: return [Traits.may(m, bird), iron.bare_for > 0.0, Traits.may(m, sly)]
	night.call(0); c.ok(free.call() == [true, false, false], "flight forbidden: the mangonel strikes the harpy, armor holds, who hides is hidden %s" % [free.call()]); for i in 40: Blows.step(c.g, 0.05); d.step(0.05)
	c.ok(bird.pulled, "2 s later still"); bird.cell = c.road[0] if not t.cells.has(c.road[0]) else Vector2i(-99, -99); for i in 16: Blows.step(c.g, 0.05); d.step(0.05)
	c.ok(not bird.pulled, "out of its reach she flies high again"); bird.cell = orc.cell; night.call(1); c.ok(free.call() == [false, true, false], "armor forbidden %s" % [free.call()]); night.call(2); c.ok(free.call() == [false, false, true], "hiding forbidden %s" % [free.call()]); c.ok(all.all(func(f): return f.slow <= 0.0 and not f.woes.has("mark")), "and it does no more")
	c.learn(t, ["b", "a", "a"]); c.ok(d.options().size() == 3 and d.pick == 2 and d.named() == ["air", "stealth"], "Second Motion: %s, what was named stays" % d.options()[2]); night.call(2); c.ok(free.call() == [true, false, true], "flight and hiding %s" % [free.call()]); c.ok(c.near_(bird.rate(), 0.75) and orc.slow <= 0.0, "Loud Benches: %.2f of her pace, the orc keeps his" % bird.rate()); c.ok(c.near_(sly.woes.mark[0], 1.25) and not iron.woes.has("mark"), "Black Mark: +25%")
	c.learn(t, ["a", "b", "b"]); night.call(0); var had: int = c.g.res.gold; d.fell(orc, m); c.ok(c.g.res.gold == had, "an orc pays no fine"); d.fell(bird, m); c.ok(c.g.res.gold == had + int(d.num("fine")), "Heavy Fines: %d gold for a harpy" % (c.g.res.gold - had))
	c.ok(d.wise() in [0, 1, 2], "the bots would say: %s" % d.options()[d.wise()])
