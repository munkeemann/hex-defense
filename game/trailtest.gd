extends "res://splittest.gd"
## Trails give way (World.trail): who climbs or floats leaves the paved road, and there the player builds and digs; then they look for another way at once and nobody is ever walled in. tools/fixed.sh trails, by the rules alone.
var dice := RandomNumberGenerator.new()
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; process_mode = Node.PROCESS_MODE_ALWAYS; g.marks.process_mode = Node.PROCESS_MODE_DISABLED
	var from := int(arg("seed", "1")); var n := int(arg("runs", "3")); dice.seed = from
	match arg("part", ""):
		"speed": speed()
		"owner": owner_()
		_:
			owner_(); first(); for sd in range(from, from + n): for l: String in ["", Roads3.LEVEL]: valley(sd, l)
			ok(gave > 50, "trails gave way %d times" % gave); landing(from, n * 8); speed()
	print("TRAILS failures: ", bad); get_tree().quit(mini(bad, 1))
func open_(sd: int, level := "", who := "marshal") -> void:
	Run.level = level; g.towers.clear(); g.works.clear(); g.foes.clear(); g.run = Run.new(); g.w = g.run.open(g, {"seed": sd, "level": level, "commander": who}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.hud.dealt = 0
func free_hands() -> void:
	g.workers = 9; g.rank = 5; for k in Data.RES: g.res[k] = 9999
## The match of the owner (25 December 2026, the Admiral, day 5): four towers his trails refused. One of them had a foot in the river as well, which a trail hid from him: turned by two it stands on the same hexagon.
func owner_() -> void:
	open_(384521, "", "admiral"); var was_: String = g.commander; g.commander = "admiral"; ok(g.run.grow.home == "The Gorge Valley", "the owner's valley: %s" % g.run.grow.home)
	var order := func(id: String, x: int, y: int, turn := 0) -> void: free_hands(); g.workers = 9; ok(g.use(id, Vector2i(x, y), turn), "his %s at %s stands%s" % [id, Vector2i(x, y), "" if g.why == "" else ": " + g.why])
	for land: Array in [["High Road, Low Road", Vector2i(-4, -7)], ["Stone Kings", Vector2i(-9, -22)]]:
		if land[0] == "High Road, Low Road": order.call("harpoon_skiff", 2, -3, 4); order.call("archer", -2, -3); order.call("mana_well", -10, 3); order.call("mana_well", -11, 5); order.call("farm", -10, 6); order.call("lumber_camp", -10, 5)
		var a: Array = g.run.grow.places(land[0]).filter(func(q): var x := Run.new(); var y: World = x.open(g, {"seed": 384521, "grow": g.run.grow.save()}); return y != null and x.add(land[0], q[0], q[1], q[2]).closed == land[1])
		ok(a.size() > 0, "%s fits where he laid it (%d ways)" % [land[0], a.size()]); if a.is_empty(): return
		g.day += 2; g.take_land(land[0], a[0][0], a[0][1], a[0][2]); g.state = g.BUILD
		if land[0] == "High Road, Low Road": order.call("conch_horn", 1, -6, 4); order.call("raise", -2, -5); order.call("frost", -2, -4, 2)
	g.remove(Vector2i(1, -6)); order.call("conch_horn", -4, -5, 1); order.call("raise", -4, 2); order.call("raise", -4, 2)
	var foot := Hex.stand(Data.shape("harpoon_skiff"), Vector2i(2, 3), 1); var bad_: Dictionary = g.w.misfits("harpoon_skiff", foot); ok(bad_.keys().filter(func(k): return k is Vector2i).all(func(u): return g.w.wet(u) and bad_[u] == World.WET), "his harpoon_skiff at (2, 3) as he turned it: only the river is in its way now: %s" % bad_)
	for q: Array in [["eel_run", -2, -7, 4], ["eel_run", -1, -7, 4], ["harpoon_skiff", 2, 3, 3], ["harpoon_skiff", -2, 1, 1]]:
		free_hands(); var v := Vector2i(q[1], q[2]); var on := Hex.stand(Data.shape(q[0]), v, q[3]); var before := ways(); var crossed := before.filter(func(p): return p.any(func(u): return u in on)).size(); var no: String = g.why_not(q[0], v, q[3])
		ok(no == "" and g.use(q[0], v, q[3]) and g.towers.has(v), "refused then, now %s stands at %s, on %d of %d ways%s" % [q[0], v, crossed, before.size(), "" if no == "" else ": " + no]); holds("  after it")
		if q[0] == "eel_run": g.remove(v); ok(ways() == before, "  and gone again: they walk as before")          # (the second one overlaps the first)
	g.commander = was_
func first() -> void:
	g.towers.clear(); g.works.clear(); g.run = null; g.w = World.new(); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; days_("the first valley", 60)
## Every way of everybody on the ground.
func ways() -> Array:
	var o := []; for i in g.w.land.spawn.size(): for k: Array in Run.KINDS + [[Swim.SWIM, false, 0]]: if g.run or k[0] != Swim.SWIM: o.append(g.way(i, k[0], k[1], k[2]).duplicate())
	return o
## Whole, from gate to castle, over nothing that stands, no step too high; and the same when all of it is reckoned from nothing.
func faults() -> Array:
	var w: World = g.w; var o := []; var j := 0
	for i in w.land.spawn.size(): for k: Array in Run.KINDS + [[Swim.SWIM, false, 0]]:
		if not g.run and k[0] == Swim.SWIM: continue
		var p: Array[Vector2i] = g.way(i, k[0], k[1], k[2]); var climb: int = 1 if k[0] == Swim.SWIM else k[0]; var from := Swim.shore(g, i) if k[0] == Swim.SWIM else 0
		if not whole(p) or p[-1] != w.land.gate or from == 0 and p[0] != w.land.spawn[i]: o.append([i, k, "no whole way"]); continue
		for n in range(1, p.size() - 1): if w.occ.has(p[n]) or w.base.has(p[n]): o.append([i, k, p[n], "through what stands there"])
		for n in range(maxi(from, 1) + 1, p.size()):
			var up := maxi(w.level_on(p, n), -1) - maxi(w.level_on(p, n - 1), -1); if absi(up) > climb: o.append([i, k, p[n], "a step of %d" % up])
			if not k[1] and w.level_on(p, n) < -1: o.append([i, k, p[n], "deep water"])
		if not k[1] and climb == 1: for n in range(from, p.size()): if w.fixed.get(p[n], "") != World.ROAD: o.append([i, k, p[n], "off the paved road"])
	return o
func anew() -> Array:
	g.w._forget(); return ways()
func holds(say: String) -> void: var f := faults(); var now := ways(); var fresh := anew(); ok(f.is_empty() and now == fresh, "%s: %d ways, whole and free, and the same reckoned anew %s" % [say, now.size(), f.slice(0, 3)])
## A whole day of orders, most of them right on the trails; after each one everybody still has a way, the paved ones lie where they lay, and what the hand was shown before is what came.
var gave := 0
func days_(say: String, many: int) -> void:
	var ids := Commanders.towers() + Data.WORKS.keys(); var paved := lies(); var wrong := []; var moved := 0; var built := 0; var dug := 0; var said := {}; var i := -1
	while i < many * 12 and built + dug < many:
		i += 1
		free_hands(); var was := ways(); var on := {}; for p in was: for v in p: if not g.w.fixed.has(v) and g.w.h[v] >= 0: on[v] = true
		var all: Array = on.keys() if on and i % 4 else g.w.h.keys(); var v: Vector2i = all[dice.randi() % all.size()]; var id: String = ["raise", "lower"][dice.randi() % 2] if dice.randf() < 0.45 else ids[dice.randi() % ids.size()]; var turn := dice.randi() % 6 if Data.TOWERS.has(id) else 0
		if i % 11 == 10 and g.towers: g.remove(g.towers.keys()[dice.randi() % g.towers.size()])
		else:
			var no: String = g.why_not(id, v, turn); said[no] = said.get(no, 0) + 1; if no != "": continue
			var up := int(id in ["raise", "lower"]); var seen: Array = was; if g.suppose(id, Hex.stand(Data.shape(id), v, turn)): seen = ways(); g.as_it_is()
			if ways() != was: wrong.append([id, v, "a look has moved something"])
			g.use(id, v, turn); built += int(up == 0); dug += int(up != 0); if ways() != seen: wrong.append([id, v, "came otherwise than it was shown"])
		var now := ways(); moved += int(now != was); var f := faults(); if f: wrong.append([id, v, f.slice(0, 2)])
		if now != anew(): wrong.append([id, v, "reckoned anew it is another way"])
		if lies() != paved: wrong.append([id, v, "the paved road or water has moved"])
		if wrong: break
	gave += moved; ok(wrong.is_empty() and not said.keys().any(func(s): return "trail" in s.to_lower()), "%s, day %d: %d built, %d dug, trails gave way %d times, nobody was walled in %s" % [say, g.day + 1, built, dug, moved, wrong.slice(0, 3)])
## The paved ways, and height and kind of every hexagon of road and water.
func lies() -> Array:
	var o := []; for i in g.w.land.spawn.size(): for b in (2 if g.run else 1): o.append(g.way(i, 1, false, b).duplicate())
	for v: Vector2i in g.w.h: if g.w.fixed.has(v) or g.w.wet(v) or g.w.brook.has(v): o.append([v, g.w.h[v], g.w.feat.get(v, ""), g.w.wet(v)])
	return o
func valley(sd: int, level: String) -> void:
	open_(sd, level); var say := "%s %d" % ["three roads" if level else "valley", sd]
	for i in 4:
		days_(say, 14); var off: Array = Array(g.run.grow.offers()); var c: String = off[dice.randi() % off.size()]; var l: Array = g.run.grow.places(c); if l.is_empty(): continue
		var a: Array = l[dice.randi() % l.size()]; g.day += 2; g.take_land(c, a[0], a[1], a[2]); g.state = g.BUILD; var f := faults(); ok(f.is_empty(), "%s came, everybody has a way %s" % [c, f.slice(0, 3)])
	days_(say, 14)
	# kept and taken up again: with the words of the release about roads (the trails as they were laid), with towers and hills
	free_hands(); for v: Vector2i in g.w.h: if g.towers.is_empty() and not g.w.fixed.has(v) and g.why_not("archer", v) == "": g.use("archer", v)          # one at least, by whatever luck
	var was := ways(); var stood: int = g.towers.size(); var file: Dictionary = bytes_to_var(var_to_bytes({"seed": sd, "level": level, "grow": g.run.grow.save(), "roads": g.w.laid, "now": g.save()})); var old: Dictionary = g.w.laid.duplicate()
	for t in g.towers.values(): t.free()
	for q in g.works.values(): q.node.free()
	g.towers.clear(); g.works.clear(); g.run = Run.new(); g.w = g.run.open(g, file); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.restore(file.now)
	ok(ways() == was and g.w.laid == old and g.towers.size() == stood and stood > 0, "%s, taken up again with %d towers: every way is the same" % [say, g.towers.size()])
	# everything that can be built on is built on: they are left with the paved road, and nobody stands still
	free_hands(); var n := 0; for v: Vector2i in g.w.h: if g.w.why_here("archer", v) == "": var on_: Array[Vector2i] = [v]; g.w.build(on_); n += 1
	var f_ := faults(); var off_ := {}; for p in ways(): for v in p: if not g.w.fixed.has(v) and not g.w.wet(v): off_[v] = true
	ok(f_.is_empty(), "%s with %d hexagons full: everybody still comes, over the paved road and %d hexagons nobody can build on %s" % [say, n, off_.size(), f_.slice(0, 3)])
## Where those of the water go ashore they step on the paved road itself: nobody can build it round. All ground round it is full, and they land where they landed.
func landing(from: int, n: int) -> void:
	var seas := 0; var wrong := []
	for sd in range(from, from + n):
		open_(sd); grow_(2, dice); var was := []
		for i in g.w.land.spawn.size(): was.append(g.way(i, Swim.SWIM).duplicate())
		for v: Vector2i in g.w.h: if g.w.why_here("archer", v) == "": var on: Array[Vector2i] = [v]; g.w.build(on)
		for i in was.size():
			var s := Swim.shore(g, i); if s == 0: continue
			seas += 1; if g.way(i, Swim.SWIM) != was[i] or g.w.fixed.get(was[i][s], "") != World.ROAD: wrong.append([sd, i, was[i][s]])
	ok(seas > 0 and wrong.is_empty(), "%d ways by water in %d valleys, everything round the landing built on: they step ashore on the paved road as before %s" % [seas, n, wrong.slice(0, 3)])
## What a look with a tower or the spade over their trails costs, on a late day: fifty towers, three forks and more.
func speed() -> void:
	var sd := int(arg("seed", "9"))
	for s in range(sd, sd + 40):
		open_(s); grow_(5, dice); put_in(g.run, g.w); if range(g.w.land.spawn.size()).map(func(i): return g.run.forks("orc", i).size()).max() >= 3: sd = s; break
	free_hands(); var on := {}; for p in ways(): for v in p: if not g.w.fixed.has(v): on[v] = true
	for v: Vector2i in on.keys() + g.w.h.keys(): if g.towers.size() < 50 and g.w.why_here("archer", v) == "" and dice.randf() < 0.3: free_hands(); g.put_tower("archer", v, true, 0)
	var looks := []; var orders := []; var plain := []
	for id: String in ["archer", "cannon", "raise", "lower"]:
		var l := {}; for p in ways(): for v in p: if not g.w.fixed.has(v): l[v] = true
		for v: Vector2i in l:
			free_hands(); if g.why_not(id, v, 0) != "": continue
			var all := func() -> void: g.routes_on(g.day).map(func(k): return g.way.callv(k))
			all.call(); var t := Time.get_ticks_usec(); all.call(); plain.append(Time.get_ticks_usec() - t); t = Time.get_ticks_usec(); var yes: bool = g.suppose(id, Hex.stand(Data.shape(id), v, 0)); all.call(); if yes: g.as_it_is(); all.call()
			looks.append(Time.get_ticks_usec() - t - plain[-1] * (2 if yes else 1))
			if looks.size() % 5 == 0 and id == "archer" and g.towers.size() < 70: g.put_tower(id, v, true, 0); t = Time.get_ticks_usec(); all.call(); orders.append(Time.get_ticks_usec() - t)
	for l: Array in [looks, orders, plain]: l.sort()
	var say := func(l: Array) -> String: return "half under %.1f ms, 19 of 20 under %.1f, the longest %.1f" % [l[l.size() / 2] / 1000.0, l[l.size() * 19 / 20] / 1000.0, l[-1] / 1000.0]
	ok(looks[looks.size() * 19 / 20] < 8000 and looks.size() > 5, "seed %d, day %d, %d hexagons, %d towers, %d gates, forks %s, %d looks over a trail, more than elsewhere: %s; to ask for all roads of a night: %s; after an order: %s" % [sd, g.day + 1, g.w.h.size(), g.towers.size(), g.w.land.spawn.size(), range(g.w.land.spawn.size()).map(func(i): return g.run.forks("orc", i).size()), looks.size(), say.call(looks), say.call(plain), say.call(orders)])
