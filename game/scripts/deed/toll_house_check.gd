extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var d: Deed = t.deed; d.dusk(); var l: Array = d.road_before(); var at: int = c.road.find(l[0]); for v in l: at = mini(at, c.road.find(v))
	c.ok(at > 1, "its beam reaches the road"); var f: Foe = c.one("goblin", at - 1, 0.5, 100.0); f.frozen = 0.0; c.ok(not d.ready(), "a goblin walks under it"); f.dead = true; c.g.foes.erase(f)
	f = c.one("troll", at - 1, 0.5, 100.0); f.frozen = 0.0; c.ok(d.ready() and t.target == f, "a troll is seen"); var had: int = c.g.res.silver; var gold: int = c.g.res.gold; var secs := 0.0; var broke := 0.0; var far := 0.0          # how far over its hexagon he gets while it is down
	while secs < 40.0 and not c.road.find(f.cell) > c.road.find(l[-1]) + 1:
		c.g.step(0.05); secs += 0.05; if d.beam and d.beam.cells.has(f.cell): far = maxf(far, f.s)
		if d.beam == null and d.rest > 1.0 and broke == 0.0: broke = secs
	c.ok(c.g.res.silver - had == 5 and c.g.res.gold - gold == 30, "he pays once: %d silver, %d gold" % [c.g.res.silver - had, c.g.res.gold - gold]); c.ok(broke > 3.0 and secs < 40.0, "he breaks the beam after %.1f s and goes on" % broke); c.ok(far > 0.0 and far < 0.3, "he waits in front of it, not under it: %.2f of the way over its hexagon" % far); c.ok(d.rest > 0.0 and not d.ready(), "the next one is not there yet")
	c.clear(); c.g.state = c.g.BUILD; t = c.put(["b", "b", "b"]); c.fight(); d = t.deed; d.dusk(); f = c.one("troll", c.road.find(l[0]), 0.5, 100.0); f.frozen = 0.0; d.fires(f); d.step(0.05); c.ok(f.frozen > 4.4 and c.near_(d.num("pays"), 2.0), "Slow Counting: %.1f s; Deep Bowl: 2 silver" % f.frozen); d.beam.hp = 0.0; Deed.down(c.g, d.beam); c.ok(c.lost(f) >= 599.0, "Splinters: %d damage" % c.lost(f))
	c.learn(t, ["a", "a", "a"]); d.dusk(); for i in 5: c.foe("goblin", 10.0)
	d.step(0.05); d.step(0.05); c.ok(d.brings().gold == 10 and c.near_(d.num("up"), 5.4, 0.1), "Small Print: five goblins pay 10 gold at dawn")
	c.clear(); c.g.state = c.g.BUILD; t = c.put(); c.fight(); d = t.deed; d.dusk(); f = c.one("troll", c.road.find(l[0]), 0.7, 100.0); f.frozen = 0.0; d.fires(f); for i in 12: c.g.step(0.05)
	c.ok(d.asked.is_empty() and (f.cell != l[0] or f.s > 0.7), "who is past the middle when it drops walks on and pays nothing")
