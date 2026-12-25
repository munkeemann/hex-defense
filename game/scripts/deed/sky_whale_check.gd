extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var l: Array = c.reach(t); var r: int = l[l.size() / 2]; var a: Foe = c.one("orc", l[0], 0.5, 99.0); var b := range(4).map(func(i): return c.one("orc", r, 0.2 + 0.15 * i, 99.0)); for f: Foe in b + [a]: f.frozen = 0.0
	var far := absi(r - int(l[0])) > 3; if far: c.ok(t.deed.aims() in b, "it aims where they stand thickest")
	t.deed.fires(b[0]); c.ok(b.all(func(f): return f.hp < f.full and f.frozen > 0.0 and f.woes.has("push")), "all four are hurt, stunned and pushed back"); if far: c.ok(a.hp == a.full, "who is far away is not")
	var h: Foe = c.one("harpy", r, 0.5, 9.0); h.frozen = 0.0; h.at = b[1].at; t.deed.fires(b[1]); c.ok(h.hp == h.full, "no flyers"); c.learn(t, ["a", "a"]); h.at = b[1].at; t.deed.fires(b[1]); c.ok(h.hp < h.full, "with Cloud Diver, them too")
	c.learn(t, ["a", "a", "a"]); var hp: float = b[2].hp; t.deed.fires(b[2]); var one: float = hp - b[2].hp; hp = b[2].hp; for i in 12: t.deed.step(0.05)
	c.ok(c.near_(hp - b[2].hp, one * 0.5), "the calf drops half a second later: half as hard")
