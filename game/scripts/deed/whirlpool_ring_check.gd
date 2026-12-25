extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var l: Array = c.reach(t); var r: int = l[-1]; var far: Array = [r, maxi(l[0], r - 1), maxi(l[0], r - 2)].map(func(i): var f: Foe = c.one("orc", i, 0.5, 99.0); f.frozen = 0.0; return f)
	var spread := func() -> float: var p := far.map(func(f): return f.progress()); return p.max() - p.min()
	var was: float = spread.call(); t.deed.fires(far[0]); for i in 20: for f: Foe in far: if f.woes.has("push"): Blows.fly_back(c.g, f, 0.05)
	c.ok(spread.call() < was, "a stretched crowd becomes a knot: %.1f hexagons, then %.1f" % [was, spread.call()]); c.ok(far.all(func(f): return f.woes.get("throws", 0) == 1 and f.hp < f.full), "it counts as one throw for each"); c.ok(far.any(func(f): return f.frozen > 0.0), "and they reel")
	c.ok(t.deed.aims() == null, "it waits until somebody can be dragged again"); var h: Foe = c.one("harpy", r, 0.5, 9.0); h.frozen = 0.0; c.ok(t.deed.aims() == null, "no flyers")
	c.learn(t, ["a", "a"]); var o: Foe = c.one("orc", r, 0.5, 99.0); o.frozen = 0.0; t.deed.fires(o); c.ok(c.near_(o.woes.get("wet", 0.0), 6.0), "Wet Through: soaked for 6 s")
	var u := Vector2i.ZERO; var eye := false; for v: Vector2i in t.foot: for i in 6: u = Hex.next(v, i); if not u in t.foot and range(6).filter(func(j): return Hex.next(u, j) in t.foot).size() == 6: eye = true
	c.ok(eye, "there is a free hexagon in its eye")
