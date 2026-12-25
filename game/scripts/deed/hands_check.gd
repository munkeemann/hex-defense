extends RefCounted
## What a player does by hand with one of the shared helpers and earners: built from the stores, turned all six ways, taken back the same day, sold a day later. Called by their own checks: load(...).run_for(c).
static func run_for(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); var g: Node = c.g; g.state = g.BUILD; g.day = 3; g.rank = 4; g.hp = 100.0; g.workers = 9; for k in g.res: g.res[k] = 2000
	var a: Tower = null; var stood := 0; var wrong := []
	for turn in 6:
		var v: Vector2i = g.NOWHERE; for q: Array in Hex.near(c.at[0].x & 1, 7): if v == g.NOWHERE and g.why_not(c.id, c.at[0] + q[1], turn) == "": v = c.at[0] + q[1]
		if v == g.NOWHERE: continue
		if a == null:          # a neighbour who stays: what it lends him must come and go with it
			for u: Vector2i in Hex.stand(Data.shape(c.id), v, turn).map(func(x): return range(6).map(func(i): return Hex.next(x, i))).reduce(func(o, x): return o + x, []): if a == null and not u in Hex.stand(Data.shape(c.id), v, turn) and g.w.why_here("archer", u) == "": g.put_tower("archer", u, true, 0); a = g.towers[u]
		if g.why_not(c.id, v, turn) != "": continue
		var had: Dictionary = g.res.duplicate(); var hands: int = g.workers; var n: float = a.dmg() if a else 0.0; var w0: float = a.wait() if a else 0.0
		if not g.use(c.id, v, turn): wrong.append([turn, g.why]); continue
		var t: Tower = g.towers.get(v); stood += 1; if t == null or t.side != turn or g.workers != hands - 1 or g.res.gold >= had.gold: wrong.append([turn, "not built as ordered"]); continue
		t.deed.says(); g.remove(v)
		if g.towers.has(v) or g.res != had or g.workers != hands or t.foot.any(func(u): return g.w.occ.has(u)): wrong.append([turn, "not taken back whole"])
		if a and (not c.near_(a.dmg(), n) or not c.near_(a.wait(), w0) or a.lent.any(func(r): return r.from == c.id)): wrong.append([turn, "its neighbour keeps what it lent"])
		g.use(c.id, v, turn); var paid: int = had.gold - g.res.gold; g.day += 1; var before: int = g.res.gold; g.remove(v); if g.res.gold - before != int(paid * 0.6): wrong.append([turn, "sold for %d of %d" % [g.res.gold - before, paid]])
	c.ok(stood >= 3 and wrong.is_empty(), "built, taken back and sold by hand, turned %d ways%s" % [stood, "" if wrong.is_empty() else ": %s" % [wrong]]); g.day = 0
## What a helper adds to the towers round it: the same battery before the same column of very tough orcs for 50 s, without it and with it. ids = the battery, in this order at the nearest places; near = so close to its ground. Says the gain and to how much gold of such towers it comes.
static func gain(c: Node, ids: Array, near: int, picks := [], level := 1) -> Dictionary:
	var g: Node = c.g; var out := []; var paid := 0.0; var places := []; var asked := 0
	for with in [true, false]:
		c.clear(); g.w.put_back(c.bare); g.state = g.BUILD; g.day = 0; var t: Tower = c.put(picks); var on := t.foot.duplicate()
		if with:
			for id: String in ids:
				var best := []; var most := -1.0
				for q: Array in Hex.near(c.at[0].x & 1, near + 6): for turn in 6:          # the place in its neighbourhood from where it sees most of the road
					var v: Vector2i = c.at[0] + q[1]; var ground := Hex.stand(Data.shape(id), v, turn); if not ground.any(func(u): return on.any(func(x): return Hex.dist(u, x) <= near)) or ground.any(func(u): return u in c.road) or not g.w.misfits(id, ground).is_empty(): continue
					var sees := Tower.cells_for(g.w, id, ground, turn, Data.TOWERS[id].range); var n := 0.0; for u in c.road: n += float(sees.has(u))
					if n > most: most = n; best = [id, v, turn]
				asked += 1; if best and most > 0.0: places.append(best); g.put_tower(id, best[1], true, best[2]); for k in Data.TOWERS[id].cost: paid += Data.TOWERS[id].cost[k]
		else:
			for p: Array in places: g.put_tower(p[0], p[1], true, p[2])
			g.w.clear(t.foot); g.towers.erase(t.key()); t.queue_free()
		for x: Tower in g.towers.values(): if x != t or not with: x.lvl = level; x.aim_cells(g.w)
		c.fight(); Deed.nightfall(g); Blows.clear(g); for i in 26: var f: Foe = c.one("orc", 0, 0.5, 999.0); f.frozen = i * 1.1
		for i in 1000: g.step(0.05)
		out.append(g.towers.values().reduce(func(a, x): return a + (x.dealt if x != t or not with else 0.0), 0.0))
	var more: float = out[0] / maxf(out[1], 1.0) - 1.0; var own: float = Data.TOWERS[c.id].cost.values().reduce(func(a, b): return a + b, 0.0); c.g.state = c.g.BUILD
	print("     beside it %s%s: %d damage without it, %d with it, +%d%%. As much as %d gold and goods of such towers, it costs %d" % [", ".join(places.map(func(p): return p[0])), "" if places.size() == asked else " (no room for %d)" % (asked - places.size()), out[1], out[0], roundi(more * 100.0), more * paid, own]); return {"more": more, "as": more * paid, "costs": own}
