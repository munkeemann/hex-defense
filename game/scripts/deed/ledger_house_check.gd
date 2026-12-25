extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var d: Deed = t.deed; d.dusk(); var weak: Foe = c.foe("orc", 100.0); var f: Foe = c.foe("troll", 100.0); var o: Foe = c.foe("orc", 100.0)
	c.ok(d.ready() and t.target == f, "the strongest is written down"); d.fires(f); c.ok(c.near_(c.hit(f), 11.5) and c.near_(c.hit(weak), 10.0), "all hurt him 15% more, nobody else"); var poor := f.hp; for i in 80: d.step(0.05); Blows.step(c.g, 0.05)
	c.ok(c.near_((poor - f.hp) / f.full, 0.032, 0.005) and t.dealt > 0.0, "the interest: %.1f%% of his health in 4 s" % (100.0 * (poor - f.hp) / f.full)); c.ok(not d.ready(), "one debtor at a time")
	var had: int = c.g.res.silver; for i in 40: d.step(0.05); Blows.step(c.g, 0.05)
	c.ok(f.woes.has("mark"), "he owes as long as he lives"); c.g.strike(f, 999999.0, null, true); d.step(0.05); c.ok(c.g.res.silver == had + 3 and d.book.is_empty(), "his death pays 3 silver")
	c.learn(t, ["a", "a", "a"]); d.fires(o); for i in 200: d.step(0.05); Blows.step(c.g, 0.05)
	c.ok(c.near_(o.woes.mark[0], 1.65, 0.02), "Red Ink and ten seconds of Late Fees: %.2f times" % o.woes.mark[0]); had = c.g.res.silver; c.g.strike(o, 999999.0, null, true); d.step(0.05); c.ok(d.owes(weak) and c.g.res.silver == had + 3, "Heirs Pay: the next one owes"); c.g.strike(weak, 999999.0, null, true); d.step(0.05); c.ok(c.g.res.silver == had + 3, "but an heir brings no silver"); o = c.foe("orc", 100.0); d.write(o, false); f = c.foe("orc", 100.0); c.ok(d.ready() and t.target == f, "and keeps no place in the book"); for q: Foe in [o, f]: q.dead = true; c.g.foes.erase(q)
	c.learn(t, ["b", "b", "b"]); d.dusk(); f = c.foe("ironclad", 100.0); o = c.foe("harpy", 100.0); d.fires(f); c.ok(d.ready() and t.target == o, "Long List: a second one, flyers too"); c.ok(f.bare_for > 0.0 and c.near_(f.rate(), 0.75) and c.near_(t.gnaw()[0], 0.014, 1e-6), "Small Print: slower, without armor; High Interest: 1.4% a second")
	f.dead = true; c.g.foes.erase(f); had = c.g.res.silver; d.step(0.05); c.ok(c.g.res.silver == had, "who reaches the castle has not paid")
	c.clear(); c.g.state = c.g.BUILD; t = c.put(); d = t.deed; var y: Tower = null; for v: Vector2i in d.beside(): if y == null and c.g.w.why_here("archer", v) == "": y = c.raise("archer", [v, 0])
	Deed.lend(c.g); c.fight(); d.dusk(); var i := 1; while not (t.cells.has(c.road[i]) and y.cells.has(c.road[i])): i += 1
	f = c.one("troll", i, 0.2, 100.0); o = c.one("goblin", i, 0.8, 100.0); y.target = o; y.wind = 0.2; d.fires(f); d.step(0.05); c.ok(y.target == f and y.lent.any(func(r): return r.from == "ledger_house"), "a tower beside it aims at the debtor, not at who is first")
