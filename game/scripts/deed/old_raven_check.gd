extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.hp = 100.0; var t: Tower = c.put(); var o: Deed = t.deed; c.ok(o.pick == 1 and o.toll() == 6, "a new one flies unless told to sleep, for 6 health"); o.pick = 0; c.ok(o.toll() == 0, "asleep it costs nothing")
	var night := func(pays: int) -> void: c.g.foes.clear(); c.g.hp = 100.0; o.pick = pays; Deed.nightfall(c.g); c.fight(); c.g.night_t = 0.0; c.g.queue.clear(); t.cool = 999.0
	var far := func(k: String, share: float, hp := 100.0) -> Foe: var f: Foe = c.one(k, int(c.road.size() * share), 0.5, hp); f.frozen = 99.0; return f
	var fly := func() -> void: o.fires(null); for i in 700: o.step(0.05); if not o.flying and o.rain.is_empty(): break
	night.call(0); var a: Foe = far.call("orc", 0.1); c.g.night_t = 99.0; c.ok(not o.ready(), "not paid: it sleeps through the night")
	night.call(1); for j in 12: c.g.queue.append([20.0 + j * 0.5, "orc", 0, 1.0])
	a = far.call("orc", 0.1); c.ok(not o.ready(), "one orc does not wake it, twelve are still to come (at their fullest at %d s)" % o.wakes[0][0]); c.g.night_t = 27.0
	for j in 10: far.call("orc", 0.05 + j * 0.05)
	c.ok(o.ready(), "with the road full it wakes")
	var row: Dictionary = t.d; night.call(1); var big: Foe = far.call("troll", 0.6); fly.call(); c.ok(c.near_(c.lost(big), t.dmg() + 0.08 * big.full, 0.5), "a feather takes 8%% of his health beside its %d: %d of %d" % [t.dmg(), c.lost(big), big.full]); t.d = row.duplicate(); t.d.bite = 0.0          # from here on the feathers alone
	night.call(1); a = far.call("orc", 0.05); var b: Foe = far.call("troll", 0.9); var h: Foe = far.call("harpy", [0.5, 0.35, 0.65, 0.2].filter(func(x): return not t.cells.has(c.road[int(c.road.size() * x)]))[0]); var i_: Foe = far.call("ironclad", 0.3); var in_line: Foe = null; var l: Array = c.reach(t); if l: in_line = c.foe("orc"); in_line.frozen = 99.0
	fly.call(); c.ok([a, b, h].all(func(f): return c.near_(c.lost(f), t.dmg())), "first and last on the road and a harpy lose %d each: %d %d %d" % [t.dmg(), c.lost(a), c.lost(b), c.lost(h)]); c.ok(c.lost(i_) < t.dmg() and c.lost(i_) > 0.0, "armor turns a part of it: %d" % c.lost(i_)); if in_line: c.ok(c.near_(c.lost(in_line), 2.0 * t.dmg()), "in its line twice")
	c.g.night_t = 200.0; c.ok(o.flown == 1 and o.memory.last >= 4 and not o.ready(), "once a night (%d struck)" % o.memory.last); night.call(1); a = far.call("orc", 0.2); c.g.night_t = 3.0; c.ok(o.ready(), "the next night again")
	c.learn(t, ["b", "b", "b"]); night.call(1); a = far.call("orc", 0.2); b = far.call("ironclad", 0.6, 900.0); fly.call(); c.ok(c.near_(c.lost(a), 1.5 * t.dmg()) and c.near_(a.rate(), 1.0) == false, "Loose Quills: half again on the way home"); a.frozen = 0.0; c.ok(c.near_(a.rate(), 0.6), "Long Shadow: pace %.2f" % a.rate()); c.ok(o.pecked and c.lost(b) > 12.0 * t.dmg() and b.bare_for > 0.0, "Iron Beak: %d for the strongest, armor off" % c.lost(b))
	c.learn(t, ["a", "a", "a"]); c.g.state = c.g.BUILD; c.ok(o.toll() == 0 or o.toll() == 3, "Oiled Joints: 3 health"); night.call(1); c.ok(c.g.hp == 97.0, "paid once"); a = far.call("orc", 0.2); fly.call(); c.g.night_t = 200.0; c.ok(o.ready(), "Early Bird: and off it goes again"); fly.call(); c.ok(not o.ready() and c.near_(c.lost(a), 1.65 * t.dmg()), "weaker, and no third time")
	night.call(1); far.call("orc", 0.2); o.fires(null); o.step(0.5); o.step(0.05); o.dawn(); c.ok(not o.flying and o.rain.is_empty(), "the sun comes up: it is back in its nest")
