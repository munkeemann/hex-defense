extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); var d: Deed = t.deed; c.ok(d.pick == 1, "a new hall is ready to hire"); c.g.res.silver = 12
	d.pick = 0; Deed.nightfall(c.g); c.ok(c.g.res.silver == 12 and not d.musters(), "unpaid they sit"); d.pick = 1; Deed.nightfall(c.g); c.ok(c.g.res.silver == 7 and d.musters(), "5 silver and they come"); c.g.res.silver = 4; Deed.nightfall(c.g); c.ok(c.g.res.silver == 4 and not d.musters(), "with 4 silver nobody comes")
	var r := Drill.roads(c.g); var to := Drill.before(c.g, t.id, t.foot, t.cells); c.ok(r.has(to) and t.cells.keys().all(func(v): return r.get(v, 0) <= r[to]), "they stand where the ways of most gates run together: %d" % r[to])
	c.learn(t, ["b", "b", "a"]); c.ok(t.many() == 4 and c.near_(c.hit(c.foe("troll", 100.0)), 20.0), "Long Table: four of them; Grudge List: trolls are hit twice as hard"); for q: Foe in c.g.foes.duplicate(): q.dead = true; c.g.foes.erase(q)
	c.learn(t, ["a", "a", "b"]); Deed.nightfall(c.g); c.ok(c.g.res.silver == 2 and d.musters(), "Happy Hour: 2 silver"); c.fight(); t.cool = 0.0; t.wind = -1.0; var v := Drill.before(c.g, t.id, t.foot, t.cells); var f: Foe = c.one("orc", maxi(0, c.road.find(v) - 3), 0.5, 9999.0); f.frozen = 0.0
	for i in 60: c.g.step(0.05)
	c.ok(Drill.men_of(c.g, t) == 3, "three stand on the road"); for m in c.g.men.duplicate(): Drill.hurt(c.g, m, 99999.0)
	for i in 40: c.g.step(0.05)
	c.ok(Drill.men_of(c.g, t) == 3 and d.rounds == 0, "Last Round: all three are back at once"); for m in c.g.men.duplicate(): Drill.hurt(c.g, m, 99999.0)
	for i in 40: c.g.step(0.05)
	c.ok(Drill.men_of(c.g, t) == 0, "but only once a night")
