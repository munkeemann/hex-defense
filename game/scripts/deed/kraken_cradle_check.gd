extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var l := []; for k in ["orc", "orc", "troll", "orc", "troll"]: var f: Foe = c.foe(k, 9.0); f.frozen = 0.0; l.append(f)
	t.deed.fires(null); var on: Array = l.filter(func(f): return f.frozen > 0.0); c.ok(on.size() == 3 and l[2] in on and l[4] in on, "three at once, the strongest first"); c.ok(c.near_(l[2].frozen, 2.4) and c.near_(l[2].woes.mark[0], 1.25), "a troll for 2.4 s, everybody hits him a quarter harder")
	c.ok(c.near_(l[0].frozen, 3.5), "an orc 3.5 s"); t.deed.fires(null); c.ok(l.filter(func(f): return f.frozen > 0.0).size() == 5, "next time those who are free")
	c.learn(t, ["a", "a", "a"]); c.ok(t.many() == 4 and c.near_(t.deed.num("holds"), 4.5), "Tight Hug 4.5 s, Fourth Arm"); c.learn(t, ["a", "a", "b"]); for f: Foe in l: f.dead = true
	c.g.foes.clear(); t.deed.held.clear(); var o: Foe = c.foe("orc", 99.0); o.frozen = 0.0; t.deed.fires(null); var hp := o.hp; for i in 69: t.deed.step(0.05)
	c.ok(c.near_(hp - o.hp, 3.0 * 1.25 * t.dmg() * (1.0 - o.d.get("armor", 0.0)), 1.0), "an orc in its arm is squeezed once a second: %d in 3.5 s" % (hp - o.hp)); hp = o.hp; for i in 31: t.deed.step(0.05)
	c.ok(o.hp < hp, "Belly Flop: dropped, he and all below him feel it"); var never := 0; o.woes.erase("times"); for i in 1200: Blows.step(c.g, 0.05); o.frozen -= 0.05; never += int(o.frozen > 0.0); if t.deed.aims(): t.deed.fires(null)
	c.ok(never < 700, "even one alone with it is held for %d%% of a minute, not for ever" % (never / 12))
