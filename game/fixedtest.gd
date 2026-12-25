extends "res://splittest.gd"
## Roads and water are part of the land: no order of a day moves or changes them, only new land brings new ones. tools/fixed.sh, by the rules alone.
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; process_mode = Node.PROCESS_MODE_ALWAYS; g.marks.process_mode = Node.PROCESS_MODE_DISABLED          # one land after another, nobody has to draw them
	var from := int(arg("seed", "1")); var n := int(arg("runs", "3"))
	dice.seed = from; if arg("part", "") == "dig": worth_it(from, n); get_tree().quit(0); return
	if arg("part", "") == "steps": steps_(from, n); get_tree().quit(mini(bad, 1)); return
	if arg("part", "") == "old": old_(from, n); print("FIXED failures: ", bad); get_tree().quit(mini(bad, 1)); return
	first(); for sd in range(from, from + n): for l: String in ["", Roads3.LEVEL]: valley(sd, l)
	bent(from); print("FIXED failures: ", bad); get_tree().quit(mini(bad, 1))
var dice := RandomNumberGenerator.new()
var said := {}
var given := {}
## Everything that must stay: every way of everybody, the height and the kind of every hexagon of road and water.
func lies() -> Dictionary:
	var o := {"ways": [], "cells": {}}
	for i in g.w.land.spawn.size(): for k: Array in Run.KINDS: o.ways.append(g.way(i, k[0], k[1], k[2]).duplicate())
	for v: Vector2i in g.w.h: if g.w.fixed.has(v) or g.w.stones.has(v) or g.w.wet(v) or g.w.brook.has(v): o.cells[v] = [g.w.h[v], g.w.feat.get(v, ""), g.w.brook.has(v), g.w.wet(v)]
	return o
## A whole day of orders as they come, right and wrong ones, half of them at the edge of a road or of water; after every one of them all of it still lies there.
func orders(many: int) -> void:
	var was := lies(); var all: Array = g.w.h.keys(); var near := all.filter(func(v): return was.cells.has(v) or g.w.near(v, func(u): return was.cells.has(u))); var ids := Commanders.towers() + Data.WORKS.keys(); var wrong := []
	for i in many:
		for k in Data.RES: g.res[k] = 9999
		g.workers = 9; g.rank = 5; var v: Vector2i = (near if i % 2 else all)[dice.randi() % (near if i % 2 else all).size()]; var id: String = ["raise", "lower"][dice.randi() % 2] if dice.randf() < 0.6 else ids[dice.randi() % ids.size()]
		if i % 9 == 8 and g.towers: id = "upgrade"; g.upgrade(g.towers.values()[dice.randi() % g.towers.size()], "ab"[dice.randi() % 2])
		elif i % 31 == 30 and g.towers: id = "remove"; g.remove(g.towers.keys()[dice.randi() % g.towers.size()])
		else:
			var no: String = g.why_not(id, v, dice.randi() % 6 if Data.TOWERS.has(id) else 0); var may: bool = g.use(id, v, 0) if no == "" else false; given[id] = given.get(id, 0) + int(may)
			if id in ["raise", "lower"] and was.cells.has(v):
				said[no] = said.get(no, 0) + 1; if may or no == "": wrong.append([id, v, "was dug"])
		if i % 5 == 4 or i == many - 1:
			if g.has_method("catch_up"): g.catch_up()
			var now := lies(); if now != was: wrong.append([id, v, "since five orders moved", "a way" if now.ways != was.ways else "", was.cells.keys().filter(func(u): return now.cells.get(u) != was.cells[u]).slice(0, 4).map(func(u): return [u, was.cells[u], now.cells.get(u), g.w.fixed.get(u, ""), g.towers.values().filter(func(t): return u in t.foot).map(func(t): return t.id)]), now.cells.keys().filter(func(u): return not was.cells.has(u)).slice(0, 4)]); break
	ok(wrong.is_empty(), "day %d, %d orders: %d ways and %d hexagons of road and water lie where they lay %s" % [g.day + 1, many, was.ways.size(), was.cells.size(), wrong.slice(0, 3)])
func first() -> void:
	g.towers.clear(); g.works.clear(); g.run = null; g.w = World.new(); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD
	ok(g.w.fixed.size() > 20 and g.way(0).size() > 5, "the first valley: %d hexagons of road" % g.w.fixed.size()); orders(150); g.day = 3; orders(150)
	for v: Vector2i in g.w.fixed: if g.w.taken(v) == "": ok(false, "%s is road and may be built on" % v); return
	var bed: Array = g.way(0).filter(func(v): return not g.w.brook.has(v) and not g.w.wades(v) and g.w.kept.get(v, "") == ""); ok(bed.all(func(v): return g.why_not_dig("raise", v) == World.ROAD and g.why_not_dig("lower", v) == World.ROAD), "on the road: '%s'" % World.ROAD)
	var pond: Array = g.w.h.keys().filter(func(v): return g.w.h[v] < 0); ok(pond.size() > 3 and pond.all(func(v): return g.why_not_dig("raise", v) == World.WATER), "in %d hexagons of water: '%s'" % [pond.size(), World.WATER])
	var low: Array = g.w.h.keys().filter(func(v): return g.w.h[v] == 0 and g.w.taken(v) == "" and g.w.near(v, func(u): return g.w.h.get(u, 0) < 0)); ok(low.all(func(v): return g.why_not_dig("lower", v) != ""), "no bank of %d is dug down to the water" % low.size())
func valley(sd: int, level: String) -> void:
	Run.level = level; g.towers.clear(); g.works.clear(); g.foes.clear(); g.run = Run.new(); g.w = g.run.open(g, {"seed": sd, "level": level}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.hud.dealt = 0
	for i in 4:
		orders(90); var before := lies(); var gate_: Array = g.w.land.spawn.duplicate()
		var off: Array = Array(g.run.grow.offers()); var c: String = off[dice.randi() % off.size()]; var l: Array = g.run.grow.places(c); if l.is_empty(): continue
		var a: Array = l[dice.randi() % l.size()]; g.day += 2; g.take_land(c, a[0], a[1], a[2]); g.state = g.BUILD
		var kept_ := 0; for j in gate_.size(): var x: Vector2i = gate_[j]; if x in g.w.land.spawn: kept_ += 1; if g.way(g.w.land.spawn.find(x)) != before.ways[j * Run.KINDS.size()]: ok(false, "%s: the road from %s was moved by it" % [c, x])
		var lost: Array = before.cells.keys().filter(func(v): return g.w.h.get(v, -99) != before.cells[v][0]); var on := {}; for v in g.w.fixed: on[v] = true
		for v in g.w.stones: on[v] = true
		var gone_: Array = before.ways.filter(func(p): return p.slice(3, -1).any(func(v): return not on.has(v))) if level == "" else []; ok(lost.is_empty() and gone_.is_empty(), "%s came: %d gates now, %d of them old; the old roads lie where they lay%s" % [c, g.w.land.spawn.size(), kept_, "" if lost.is_empty() and gone_.is_empty() else ": %s %s" % [lost, gone_.size()]])
	orders(90)
	var trail: Array = g.w.fixed.keys().filter(func(v): return g.w.fixed[v] != World.ROAD and not g.w.wet(v) and g.w.h[v] >= 0); print("     %d hexagons, %d of paved road, %d of goblin and lich trails on dry land" % [g.w.h.size(), g.w.fixed.values().count(World.ROAD), trail.size()])
	# kept and taken up again: the same roads, though towers and hills are where they are now
	var was := lies(); var r := Run.new(); var g_w: World = g.w; var x: World = r.open(g, {"seed": sd, "level": level, "grow": g.run.grow.save(), "roads": bytes_to_var(var_to_bytes(g_w.laid)), "now": g.save()}); var again := []; for i in x.land.spawn.size(): for k: Array in Run.KINDS: again.append(Run.walk(x, r.courses[i], k[0], k[1], k[2]))
	ok(again == was.ways, "taken up again: all %d ways are the same" % again.size())
	var old: World = Run.new().open(g, {"seed": sd, "level": level, "grow": g.run.grow.save()}); ok(old != null and old.fixed.size() > 0, "and without a word about roads it opens as well")
## Three Roads led together by one who aims at one gate: how many old roads lie there, how long, and what of them runs on ground nobody walks. --part=old --runs=20
func old_(from: int, n: int) -> void:
	for sd in range(from, from + n):
		Run.level = Roads3.LEVEL; g.towers.clear(); g.works.clear(); g.foes.clear(); g.run = Run.new(); g.w = g.run.open(g, {"seed": sd, "level": Roads3.LEVEL}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.hud.dealt = 0
		for i in 5:
			var q: Array = g.run.grow.aim(sd % 3 == 0); if q.is_empty(): break
			g.day += 2; g.take_land(q[0], q[1], q[2], q[3]); g.state = g.BUILD
		var on := {}; for i in g.w.land.spawn.size(): for r in 2: for v in g.way(i, 1, false, r): on[v] = true
		var o := []
		for l: Array in g.still_roads(g.w):
			var runs := [0]; for v in l: if on.has(v): runs.append(0)
			else: runs[-1] += 1
			o.append([l.size(), runs.filter(func(x): return x > 0)])
		ok(o.size() == g.run.grow.idle.size() and o.all(func(q): return q[1].min() >= Roads3.STUMP), "seed %d: %d gates, %d roads led over, old roads [length, stretches nobody walks]: %s" % [sd, g.w.land.spawn.size(), g.run.grow.idle.size(), o])
		var least := 999; var built := 0; var most := 0
		for l: Array in g.still_roads(g.w):
			for v: Vector2i in l:          # a house on every one of its hexagons in turn
				if on.has(v) or g.w.occ.has(v): continue
				g.w.occ[v] = v; built += 1; var left: Array = g.still_roads(g.w); g.w.occ.erase(v); most = maxi(most, left.size())
				for p: Array in left: least = mini(least, p.filter(func(u): return not on.has(u)).size())
		ok(built > 20 and least >= Roads3.STUMP, "  a house on each of %d hexagons: at most %d pieces are left, none shorter than %d" % [built, most, least])
## A run from before this rule in which the player had bent the road: it stays bent, although the land comes back as it was at first, and his towers keep their places.
func bent(sd: int) -> void:
	Run.level = ""; var done_ := 0
	for s in range(sd, sd + 6):
		begin(s); var plain: Array = g.way(0).duplicate(); var mid: Vector2i = plain[plain.size() / 2]; var now: Dictionary = g.save(); if g.w.kept.has(mid) or g.w.feat.has(mid): continue
		var high := {}; high[mid] = g.w.h[mid] + 6; now.h = now.h.duplicate(); now.h.merge(high, true)
		var r := Run.new(); var w := r.open(g, {"seed": s, "grow": g.run.grow.save(), "now": now}); var p := Run.walk(w, r.courses[0]); if p == plain: continue
		done_ += 1; ok(p.size() > 5 and whole(p) and not mid in p and w.h[mid] == g.w.h[mid], "seed %d: an old run whose road the player had bent (%d steps, now %d): it stays as it lay" % [s, plain.size() - 1, p.size() - 1])
		w.put_back(now.h); r.settle(w); ok(Run.walk(w, r.courses[0]) == p, "seed %d: with his hills back, too" % s)
		var x := Run.new(); var again := x.open(g, {"seed": s, "grow": g.run.grow.save(), "roads": w.laid, "now": now}); ok(Run.walk(again, x.courses[0]) == p, "seed %d: and the next time it is taken up" % s)
	ok(done_ > 1, "%d bent roads tried" % done_); print("     refused: ", said, "\n     given: ", given)
## Is digging still worth a worker? --part=dig: over fresh valleys, how many more places a tower has if one hexagon may be dug, and how much more road a small one sees from its own hill.
func worth_it(from: int, n: int) -> void:
	var b: Node = load("res://scripts/bot.gd").new(); b.g = g; var flat_ := {}; var dug := {}; var top_ := {}; var top_dug := {}; var sees := {}
	for sd in range(from, from + n):
		begin(sd); grow_(2, dice)
		for id: String in ["archer", "pikes", "ballista", "knight", "trebuchet", "volcano"]:
			if not Data.TOWERS.has(id): continue
			b._land = 0; b.rng.seed = sd; b.look("good", [id]); var l: Array = b._best[id]; var all: Array = b._all[id]; var none: Array = all.filter(func(p): return p.dig == b.NONE); flat_[id] = flat_.get(id, 0) + none.size(); dug[id] = dug.get(id, 0) + all.size() - none.size()
			var most := func(q: Array) -> int: return q.reduce(func(a, p): return maxi(a, p.hits.size()), 0)
			top_[id] = top_.get(id, 0) + most.call(none); top_dug[id] = top_dug.get(id, 0) + most.call(all)
			if Data.size(id) > 1 or Data.TOWERS[id].range < 2: continue
			none.sort_custom(func(p, q): return p.hits.size() > q.hits.size())
			for p in none.slice(0, 40):
				var h0: int = g.w.h[p.cell]
				for up in 4: g.w.h[p.cell] = h0 + up; var on: Array[Vector2i] = [p.cell]; var o: Dictionary = g.w.reach(on, Tower.reach_of(id)); sees[up] = sees.get(up, 0.0) + o.keys().filter(func(u): return b._ever.has(u)).size() / 40.0 / n
				g.w.h[p.cell] = h0
	for id in flat_: print("     %-10s %d hexagons: %5d places as the land lies, %5d more if one is dug; the best sees %.1f of the road, with one dug %.1f" % [id, Data.size(id), flat_[id] / n, dug[id] / n, top_[id] / float(n), top_dug[id] / float(n)])
	print("     an archer's forty best places see so much of the road on their ground, one, two, three levels higher: ", sees.values().map(func(x): return snappedf(x, 0.1))); print("FIXED failures: 0")
## Towers that want a step beside the road, or much level ground: how many places are ready, and how many with one or two orders to raise? --part=steps --runs=20
func steps_(from: int, n: int) -> void:
	var all := {}; var none := []
	for l: String in ["", Roads3.LEVEL]: for sd in range(from, from + n):
		dice.seed = sd; Run.level = l; g.towers.clear(); g.works.clear(); g.run = Run.new(); g.w = g.run.open(g, {"seed": sd, "level": l}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.hud.dealt = 0; g.rank = 5; g.workers = 9
		for k in Data.RES: g.res[k] = 9999
		for day_: int in [1, 3, 6]:
			if day_ > 1:
				var off: Array = Array(g.run.grow.offers()); var at := []; var c := ""
				while off and at.is_empty(): c = off.pop_at(dice.randi() % off.size()); at = g.run.grow.places(c)
				if at: var a: Array = at[dice.randi() % at.size()]; g.day += 2; g.take_land(c, a[0], a[1], a[2]); g.state = g.BUILD
			for id: String in ["boiling_oil", "falling_wall", "stone_terrace"]:
				var x := ready_for(id); var key := [l, id, day_]; if not all.has(key): all[key] = []
				all[key].append(x); if x[3] == 0 or x[2] < 3: none.append("%s seed %d (%s) day %d %s: %s" % ["Three Roads" if l else "Growing", sd, g.run.grow.home, day_, id, x])
	for key in all:
		var o := []; for i in 4: var q: Array = all[key].map(func(x): return x[i]); q.sort(); o.append("%d / %d / %d, %d lands with none" % [q[0], q[q.size() / 2], q[-1], q.count(0)])
		print("     %-12s %-14s day %d: ready %s | near the gate %s | with two raised %s | near the gate %s" % (["Three Roads" if key[0] else "Growing", key[1], key[2]] + o))
	print("     fewest / middle / most. Few or none: ", none.size()); for s in none: print("     ", s)
	print("FIXED failures: 0")
## [ready, ready near the castle's gate, with up to two orders to raise, those near the gate]: hexagons it can be put on, counted once whichever way it is turned.
func ready_for(id: String) -> Array:
	var w: World = g.w; var road := {}; for v in w.fixed: if w.fixed[v] == World.ROAD: road[v] = true
	var beside := road.duplicate(); var ring: Array = road.keys()
	for k in 3:
		var more := []; for v in ring: for d in 6: var u := Hex.next(v, d); if w.h.has(u) and not beside.has(u): beside[u] = true; more.append(u)
		ring = more
	var o := [0, 0, 0, 0]
	for v: Vector2i in beside:
		if road.has(v) or w.taken(v) != "": continue
		var now := false; var dug := false
		for r in 6:
			if now: break
			var on := Hex.stand(Data.shape(id), v, r); if on.any(func(u): return not w.h.has(u) or w.taken(u) != ""): continue
			var top: int = on.map(func(u): return w.h[u]).max()
			for up in ([0, 1, 2] if on.size() == 1 else [0, 1] if on.all(func(u): return w.h[u] == top) else [0]):
				if now or dug and up > 0: break
				var was := {}; var orders := 0; var may := true
				for u in on: was[u] = w.h[u]; orders += top + up - w.h[u]
				if orders > 2 or orders > 0 and dug: continue
				may = top + up <= g.TOP and on.all(func(u): return w.h[u] == top + up or g.why_not_dig("raise", u) == "")
				if not may: continue
				for u in on:
					if id == "falling_wall" and w.h[u] != top + up: w.set_level(u, top + up)
					w.h[u] = top + up          # (oil and terrace look at heights alone: that is quick)
				if may and w.misfits(id, on).is_empty() and (Data.TOWERS[id].range == 0 or Tower.cells_for(w, id, on, r, Data.TOWERS[id].range).keys().any(func(u): return road.has(u))):
					if orders == 0: now = true
					else: dug = true
				for u in on:
					if id == "falling_wall" and w.h[u] != was[u]: w.set_level(u, was[u])
					w.h[u] = was[u]
		var near := int(Hex.dist(v, w.land.gate) <= 15); o[0] += int(now); o[1] += int(now) * near; o[2] += int(now or dug); o[3] += int(now or dug) * near
	return o
