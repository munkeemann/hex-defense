extends SceneTree
## Three Roads, no window: tools/roads3.sh draw | runs [--seeds=8 --from=1]          draw: the home, each kind of piece and whole runs from above (out/roads3.png); runs: does the land always fit, and is all joined by day 8 for a player who aims at it?
var arg := {"seeds": "6", "from": "1"}
var bad := 0
func ok(t: bool, what: String) -> void: if not t: bad += 1; print("  NOT SO: ", what)
func _init() -> void:
	var what := "draw"
	for a in OS.get_cmdline_user_args():
		var q := a.trim_prefix("--").split("=")
		if q.size() > 1: arg[q[0]] = q[1]
		elif a in ["draw", "runs"]: what = a
	Grow.gifts = PackedStringArray(Data.GIFTS.keys()); call(what); print("%d things wrong" % bad); quit(1 if bad else 0)
func seeds() -> Array: return range(int(arg.from), int(arg.from) + int(arg.seeds))
func pic(g: Roads3, name_: String) -> Dictionary:
	var cells := []; for i in Grow.NN: if g.own[i] >= 0: var v := Grow.cell_of(i); cells.append([v.x, v.y, g.lev[i], g.kind[i], 1 if g.own[i] == g.names.size() - 1 else 0, 0])
	return {"name": name_, "cells": cells, "roads": g.mouths().map(func(i): return Array(g.road(i)).map(func(v): return [v.x, v.y])), "old": g.idle.map(func(i): return Array(g.road(i)).map(func(v): return [v.x, v.y])), "ways": g.mouths().map(func(i): var x: Grow.Gate = g.gates[i]; return range(0, x.way.size(), Grow.N).map(func(b): return [x.way[b], x.way[b + 1]])), "lines": g._lines.map(func(p): return range(0, p.size(), Grow.N).map(func(b): return [p[b], p[b + 1]]))}
func draw() -> void:
	var o := []
	for s: int in seeds():
		var t := Time.get_ticks_msec(); var g := Roads3.new(s); print("seed %d: home in %d ms, %d hexagons, roads %s" % [s, Time.get_ticks_msec() - t, g.first.cells.size(), g.mouths().map(func(i): return g.steps(i))]); o.append(pic(g, "seed %d" % s))
		for n in int(arg.get("grow", "4")):
			t = Time.get_ticks_msec(); var off := g.offers(); var t2 := Time.get_ticks_msec(); var q := g.aim(arg.has("wait")); if q.is_empty(): print("  nothing fits"); break
			var t3 := Time.get_ticks_msec(); var p := g.add(q[0], q[1], q[2], q[3]); print("  %s of %s: %s hexagons, gates %d, roads %s (offer %d, places %d, laid %d ms)" % [q, off, p.cells.size() if p else -1, g.mouths().size(), g.mouths().map(func(i): return g.steps(i)), t2 - t, t3 - t2, Time.get_ticks_msec() - t3])
			if not p: bad += 1; break
			o.append(pic(g, "%d: %s" % [n + 1, q[0]])); if g.mouths().size() == 1: break
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../out")); var f := FileAccess.open(ProjectSettings.globalize_path("res://../out/roads3.json"), FileAccess.WRITE); f.store_string(JSON.stringify(o))
## For every seed one who aims at a single gate and one who takes anything anywhere: what fits, whether the roads hold in the true rules, whether what is owned stays.
func runs() -> void:
	var joined := []; var steps := []; var offs := {}; var few := 0; var t0 := Time.get_ticks_msec(); var slow := 0; var turns := 0
	for s: int in seeds():
		for how: String in ["aims", "any"]:
			var g := Roads3.new(s); var w := World.new(g.first.land); var rng := RandomNumberGenerator.new(); rng.seed = s; var day := 0; var tag := "seed %d, %s" % [s, how]; if how == "aims": steps.append(g.mouths().map(func(i): return g.steps(i)))
			ok(g.mouths().size() == 3 and g.first.land.spawn.size() == 3, tag + ": three gates from the first day")
			for n in int(arg.get("grow", "8")):
				var off := g.offers(); ok(off.size() == 3, "%s, piece %d: only %s offered" % [tag, n + 1, off]); if off.size() < 3: few += 1
				for k in off: offs[k] = offs.get(k, 0) + 1
				if off.is_empty(): break
				var q := g.aim(s % 3 == 0) if how == "aims" else []          # every third one bends both side roads first, then joins all at once
				if q.is_empty(): var k: String = off[rng.randi() % off.size()]; var l := g.places(k); q = [k] + l[rng.randi() % l.size()]
				var before := g.mouths().size(); var was := w.h.duplicate(); var t := Time.get_ticks_msec(); var three: Array = Array(g.clone().prepare(false)) if n == 2 else []; if three: slow = maxi(slow, Time.get_ticks_msec() - t)
				var p := g.add(q[0], q[1], q[2], q[3]); ok(p != null, "%s: %s does not go down" % [tag, q]); if p == null: break
				g.shown = off; Grow.join(w, p); turns += 1; var c := Grow.card_of(q[0])
				ok(g.mouths().size() == before - (2 if q[0] == "Three Kings' Meet" else 1 if c.role == "join" else 0) and w.land.spawn.size() == g.mouths().size(), "%s: %d gates after %s, the world says %d" % [tag, g.mouths().size(), q[0], w.land.spawn.size()])
				for v: Vector2i in was: if w.h[v] != was[v]: ok(false, "%s: %s changed owned land" % [tag, q[0]]); break
				for i in g.mouths():
					var stops := g.milestones(i); var road := Grow.way(w, stops); ok(road.size() > 9 and road[0] == stops[0] and road[-1] == Grow.cell_of(g.door), "%s after %s: no road from gate %d" % [tag, q, i])
				for l: Array in g.old_roads(): ok(l.size() < 2 or not Grow.way(w, l).is_empty(), "%s: the old road is broken" % tag)
				var live := g.mouths().map(func(i): return Grow.way(w, g.milestones(i))); for l: Array in Roads3.stones(w, g.old_roads(), live): ok(live.any(func(q): return l[0] in q), "%s: the stones of an old road end in the grass" % tag)
				if g.mouths().size() == 1 and day == 0: day = 2 * (n + 1)
			if how == "aims": joined.append(day)
			var again := Grow.from(g.save()); ok(again is Roads3 and again.lev == g.lev and again.mouths() == g.mouths() and again.offers() == g.offers(), tag + ": the kept run is the same land")
	var by8 := joined.filter(func(d): return d > 0 and d <= 8).size(); print("%d runs of one who aims at one gate: joined by day 8 in %d, days %s" % [joined.size(), by8, joined]); ok(by8 >= joined.size() * 0.8, "most of them by day 8")
	print("steps of the three roads at the start, by seed: ", steps); print("%d pieces laid, %d times fewer than three cards, the three cards of day 6 take at most %d ms, all in %d s" % [turns, few, slow, (Time.get_ticks_msec() - t0) / 1000]); print("offered: ", offs)
