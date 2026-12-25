extends SceneTree
## Three Roads, no window: tools/roads3.sh draw | runs | starts [--seeds=8 --from=1]          draw: the home, each kind of piece and whole runs from above (out/roads3.png); runs: does the land always fit, and is all joined by day 8 for a player who aims at it?
var arg := {"seeds": "6", "from": "1"}
var bad := 0
func ok(t: bool, what: String) -> void: if not t: bad += 1; print("  NOT SO: ", what)
func _init() -> void:
	var what := "draw"
	for a in OS.get_cmdline_user_args():
		var q := a.trim_prefix("--").split("=")
		if q.size() > 1: arg[q[0]] = q[1]
		elif a in ["draw", "runs", "starts", "dry"]: what = a
	Grow.gifts = PackedStringArray(Data.GIFTS.keys()); call(what); print("%d things wrong" % bad); quit(1 if bad else 0)
func seeds() -> Array: return range(int(arg.from), int(arg.from) + int(arg.seeds))
func pic(g: Grow, name_: String) -> Dictionary:
	var cells := []; for i in Grow.NN: if g.own[i] >= 0: var v := Grow.cell_of(i); cells.append([v.x, v.y, g.lev[i], g.kind[i], 1 if g.own[i] == g.names.size() - 1 else 0, 0])
	return {"name": name_, "cells": cells, "roads": g.mouths().map(func(i): return Array(g.road(i)).map(func(v): return [v.x, v.y])), "old": (g.idle if g is Roads3 else []).map(func(i): return Array(g.road(i)).map(func(v): return [v.x, v.y])), "ways": g.mouths().map(func(i): var x: Grow.Gate = g.gates[i]; return range(0, x.way.size(), Grow.N).map(func(b): return [x.way[b], x.way[b + 1]])), "lines": g._lines.map(func(p): return range(0, p.size(), Grow.N).map(func(b): return [p[b], p[b + 1]]))}
func draw() -> void:
	var o := []; if arg.get("level", "") == "valley": for s: int in seeds(): var h := Grow.new(s, arg.get("home", "")); o.append(pic(h, "seed %d %s" % [s, h.home]))
	for s: int in (seeds() if o.is_empty() else []):
		var t := Time.get_ticks_msec(); var g := Roads3.new(s, arg.get("home", "")); print("seed %d: %s in %d ms, %d hexagons, roads %s" % [s, g.home, Time.get_ticks_msec() - t, g.first.cells.size(), g.mouths().map(func(i): return g.steps(i))]); o.append(pic(g, "seed %d %s" % [s, g.home]))
		for n in int(arg.get("grow", "4")):
			t = Time.get_ticks_msec(); var off := g.offers(); var t2 := Time.get_ticks_msec(); var q := g.aim(arg.has("wait")); if q.is_empty(): print("  nothing fits"); break
			var t3 := Time.get_ticks_msec(); var p := g.add(q[0], q[1], q[2], q[3]); print("  %s of %s: %s hexagons, gates %d, roads %s (offer %d, places %d, laid %d ms)" % [q, off, p.cells.size() if p else -1, g.mouths().size(), g.mouths().map(func(i): return g.steps(i)), t2 - t, t3 - t2, Time.get_ticks_msec() - t3])
			if not p: bad += 1; break
			o.append(pic(g, "%d: %s" % [n + 1, q[0]])); if g.mouths().size() == 1: break
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../out")); var f := FileAccess.open(ProjectSettings.globalize_path("res://../out/roads3.json"), FileAccess.WRITE); f.store_string(JSON.stringify(o))
## For every seed one who aims at a single gate and one who takes anything anywhere: what fits, whether the roads hold in the true rules, whether what is owned stays.
func runs() -> void:
	var joined := []; var plain := []; var steps := []; var offs := {}; var few := 0; var t0 := Time.get_ticks_msec(); var slow := 0; var turns := 0
	for s: int in seeds():
		for how: String in ["aims", "shown", "any"]:
			var g := Roads3.new(s, arg.get("home", "")); var w := World.new(g.first.land); var rng := RandomNumberGenerator.new(); rng.seed = s; var day := 0; var tag := "seed %d, %s" % [s, how]; if how == "aims": steps.append(g.mouths().map(func(i): return g.steps(i)))
			ok(g.mouths().size() == 3 and g.first.land.spawn.size() == 3, tag + ": three gates from the first day")
			for n in int(arg.get("grow", "8")):
				var off := g.offers(); ok(off.size() == 3, "%s, piece %d: only %s offered" % [tag, n + 1, off]); if off.size() < 3: few += 1
				for k in off: offs[k] = offs.get(k, 0) + 1
				if off.is_empty(): break
				var q := g.aim(s % 3 == 0) if how == "aims" else as_shown(g, off) if how == "shown" else []          # every third one bends both side roads first, then joins all at once
				if q.is_empty(): var k: String = off[rng.randi() % off.size()]; var l := g.places(k); q = [k] + l[rng.randi() % l.size()]
				var before := g.mouths().size(); var was := w.h.duplicate(); var t := Time.get_ticks_msec(); var three: Array = Array(g.clone().prepare(false)) if n == 2 else []; if three: slow = maxi(slow, Time.get_ticks_msec() - t)
				var p := g.add(q[0], q[1], q[2], q[3]); ok(p != null, "%s: %s does not go down" % [tag, q]); if p == null: break
				g.shown = off; Grow.join(w, p); turns += 1; var c := Grow.card_of(q[0])
				ok(g.mouths().size() == before - (2 if q[0] == "Three Kings' Meet" else 1 if c.role == "join" else 0) and w.land.spawn.size() == g.mouths().size(), "%s: %d gates after %s, the world says %d" % [tag, g.mouths().size(), q[0], w.land.spawn.size()])
				for v: Vector2i in was: if w.h[v] != was[v]: ok(false, "%s: %s changed owned land" % [tag, q[0]]); break
				for i in g.mouths():
					var stops := g.milestones(i); var road := Grow.way(w, stops); ok(road.size() > 9 and road[0] == stops[0] and road[-1] == Grow.cell_of(g.door), "%s after %s: no road from gate %d" % [tag, q, i])
				for l: Array in g.old_roads(): ok(l.size() < 2 or not Grow.way(w, l).is_empty(), "%s: the old road is broken" % tag)
				if c.role == "join": ok(market(g, w, p), "%s: no market stands where %s joins" % [tag, q])
				var live := g.mouths().map(func(i): return Grow.way(w, g.milestones(i))); for l: Array in Roads3.stones(w, g.old_roads(), live): ok(live.any(func(q): return l[0] in q), "%s: the stones of an old road end in the grass" % tag)
				if g.mouths().size() == 1 and day == 0: day = 2 * (n + 1)
			if how == "aims": joined.append(day)
			if how == "shown": plain.append(day)
			var again := Grow.from(g.save()); ok(again is Roads3 and again.lev == g.lev and again.mouths() == g.mouths() and again.offers() == g.offers(), tag + ": the kept run is the same land")
	var by8 := joined.filter(func(d): return d > 0 and d <= 8).size(); print("%d runs of one who aims at one gate: joined by day 8 in %d, days %s" % [joined.size(), by8, joined]); ok(by8 >= joined.size() * 0.8, "most of them by day 8")
	by8 = plain.filter(func(d): return d > 0 and d <= 8).size(); print("%d runs of one who takes the join, else the bend, and lays it as the game shows it: by day 8 in %d, days %s" % [plain.size(), by8, plain]); ok(by8 >= plain.size() * 0.9, "nobody has to know which way to turn a bend")
	print("steps of the three roads at the start, by seed: ", steps); print("%d pieces laid, %d times fewer than three cards, the three cards of day 6 take at most %d ms, all in %d s" % [turns, few, slow, (Time.get_ticks_msec() - t0) / 1000]); print("offered: ", offs)
## Does the stall find a place? It is what one sees of the gold.
func market(g: Roads3, w: World, p: Grow.Piece) -> bool:
	var b := Board.new(); b.w = w; b.bh = w.h.duplicate(); b.road = g.mouths().map(func(i): return Grow.way(w, g.milestones(i))); b.road.append_array(Roads3.stones(w, g.old_roads(), b.road.duplicate())); b.trace()
	var o := Wonders.new(); o.b = b; var home := Node3D.new(); Market.stand(o, home, p); var n := home.get_child_count(); home.free(); o.free(); b.free(); return n > 0
## The join, else the bend, else the first card, at the place where it lies before anybody turns it.
func as_shown(g: Roads3, off: PackedStringArray) -> Array:
	var l := Array(off).map(func(k): return {"card": k, "role": Grow.card_of(k).role, "at": g.places(k).map(func(q): return {"mouth": q[0], "turn": q[1], "mirror": q[2], "role": Grow.card_of(k).role})}); var i := 0
	for r in ["bend", "join"]: for k in l.size(): if l[k].role == r: i = k
	var d: Dictionary = l[i].at[g.first_places(l)[1][i]]; return [l[i].card, d.mouth, d.turn, d.mirror]

## Never a morning without land to choose: seven pieces, half of them by whoever aims at one gate, half at random.
func dry() -> void:
	var n := 0; var few := 0
	for s: int in seeds():
		var g: Grow = Grow.new(s, arg.get("home", "")) if arg.get("level", "") == "valley" else Roads3.new(s, arg.get("home", "")); var rng := RandomNumberGenerator.new(); rng.seed = s * 31 + 7
		for k in 7:
			var off := g.offers(); n += 1; few += int(off.size() < 3); ok(off.size() > 0, "seed %d, %s, piece %d: nothing fits" % [s, g.home, k + 1]); if off.is_empty(): break
			var q: Array = g.aim(rng.randf() < 0.4) if g is Roads3 and rng.randf() < 0.5 else []
			if q.is_empty(): var c: String = off[rng.randi() % off.size()]; var l := g.places(c); q = [c] + l[rng.randi() % l.size()]
			ok(g.add(q[0], q[1], q[2], q[3]) != null, "seed %d: %s goes down" % [s, q]); g.shown = off
		var b := Grow.from(JSON.parse_string(JSON.stringify(g.save()))); ok(b != null and b.lev == g.lev and b.kind == g.kind and b.own == g.own and b.offers() == g.offers(), "seed %d: the kept run is the same land" % s)
	print("%d offers, %d of them with fewer than three cards" % [n, few])

# ------------------------------------------------------------------ how the homes begin
## Every home (--seeds=40; --level=valley: those of the growing valley): what stands in it, how much room there is, whether the gates are in sight, and how much of it is the same as in the home of another seed.
func starts() -> void:
	var by := {}; var all := []; var slow := 0; var valley: bool = arg.get("level", "") == "valley"
	for s: int in seeds():
		var t := Time.get_ticks_msec(); var g: Grow = Grow.new(s, arg.get("home", "")) if valley else Roads3.new(s, arg.get("home", "")); t = Time.get_ticks_msec() - t; slow = maxi(slow, t); var f := facts(g); all.append(marks_(g)); by.get_or_add(g.home, []).append(f); var tag := "seed %d, %s" % [s, g.home]; print("%-32s %s" % [tag, f])
		ok(f.crystal >= 1 and f.wood >= 14 and f.stone >= 6, tag + ": wood, crystal and stone are there"); ok(f.room7 >= (3 if valley else 8) and f.room3 >= 16, tag + ": room for large towers by the roads"); ok(not f.hidden, tag + ": every gate is in sight"); ok(f.dark <= 0.2, tag + ": the roads are in sight")
		ok(f.quick < 1.45, tag + ": climbers find no short cut")
		var w := World.new(g.first.land)
		for i in g.mouths(): for climb in [1, 2]: ok(Grow.way(w, g.milestones(i), climb).size() > 12, "%s: a road from gate %d, climb %d" % [tag, i, climb])
		var h := Grow.from(JSON.parse_string(JSON.stringify(g.save()))); ok(h != null and h.lev == g.lev and h.kind == g.kind and h.home == g.home, tag + ": the kept land is the same")
	print("\n%-22s %5s %7s %6s %6s %6s %6s %6s %6s" % ["home", "seeds", "steps", "room3", "room7", "wood", "cryst", "stone", "high"])
	for k: String in by:
		var l: Array = by[k]; var mean := func(what: String) -> float: return l.reduce(func(a, f): return a + f[what], 0.0) / l.size()
		print("%-22s %5d %7.1f %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f" % [k, l.size(), mean.call("steps"), mean.call("room3"), mean.call("room7"), mean.call("wood"), mean.call("crystal"), mean.call("stone"), mean.call("high")])
	var same := 0.0; var most := 0.0; var n := 0
	for a in all.size(): for b in range(a + 1, all.size()): var q := alike(all[a], all[b]); same += q; most = maxf(most, q); n += 1
	print("two homes of different seeds are the same on %.0f%% of their hexagons, at most %.0f%%; the slowest home took %d ms" % [100 * same / maxi(n, 1), 100 * most, slow])
func facts(g: Grow) -> Dictionary:
	var o := {"crystal": 0, "wood": 0, "stone": 0, "high": 0, "steps": 0, "room3": 0, "room7": 0, "hidden": [], "dark": 0.0, "quick": 0.0, "gates": g.mouths().map(func(i): var v := Hex.centre(Grow.cell_of(g.gates[i].cell)); return "%.1f %.1f" % [v.x, v.y])}; var near := {}; var good := {}; var faces := []; var walked := 0; var roads := g.mouths().map(func(i): return g.gates[i].tail[0])
	for i in g.first.cells: var k := g.kind[i]; o.crystal += int(k == Grow.CRYSTAL); o.wood += int(k == Grow.FOREST); o.high += int(g.lev[i] > 3); if g.lev[i] >= 0 and not Grow.SOLID[k] and k != Grow.BROOK and not g._skin(i) in [4, 5]: good[i] = true
	for l in roads:
		o.steps += l.size(); for v in l: near[v] = true; good.erase(v); walked += 1; o.dark += float(dark(g, v))
		if l.size() == 0: ok(false, "seed %d: NO ROAD" % g.seed_); continue
		if low(g, l[0]): o.hidden.append(Grow.cell_of(l[0]))
	var w := World.new(g.first.land); for i in g.mouths(): var stops := g.milestones(i); o.quick = maxf(o.quick, float(g.road(i).size()) / Grow.way(w, stops, 2).size())
	o.quick = snappedf(o.quick, 0.01)          # how much shorter the way is for whoever climbs two levels
	for i in good: faces.append(g._faces(i))
	faces.sort(); faces.reverse(); o.stone = faces[0] + faces[1] + faces[2]; o.dark = snappedf(o.dark / walked, 0.01)
	for _k in 2: for v in near.keys(): for d in 6: near[v + Grow.OFF[(v & 1) * 6 + d]] = true
	for size: int in [3, 7]:
		var free := good.duplicate()
		for i in g.first.cells:
			for t: Array in ([[1, 2], [2, 3]] if size == 3 else [[0, 1, 2, 3, 4, 5]]):
				var on := [i] + t.map(func(d): return i + Grow.OFF[(i & 1) * 6 + d])
				if on.all(func(v): return free.has(v) and g.lev[v] == g.lev[i]) and on.any(func(v): return near.has(v)): o["room%d" % size] += 1; for v in on: free.erase(v)
	return o
## Hidden from the player behind higher land at 52 degrees, as in growstat.gd.
## The same for a gate, which lies far up in the first view: there one looks flatter over the land, and what stands beside counts too.
func low(g: Grow, i: int) -> bool: return range(1, 7).any(func(k): return [-1, 0, 1].any(func(d): var v: int = i + k * Grow.NC + d; return g.own[v] >= 0 and g.lev[v] - maxi(g.lev[i], 0) > k + 1))
func dark(g: Grow, i: int) -> bool: return range(1, 9).any(func(k): return g.own[i + k * Grow.NC] >= 0 and g.lev[i + k * Grow.NC] - maxi(g.lev[i], 0) > 1.4 + (k - 0.5) * 1.79)
## What one sees at every place, mirrored homes turned back: water, wood, low land, hills, tables, rock, snow.
func marks_(g: Grow) -> Dictionary:
	var o := {}; for i in g.first.cells: var v := Grow.cell_of(i); var l := g.lev[i]; o[Vector2i(v.x * g.mirror, floori(Hex.centre(v).y / 1.74))] = 9 if g.kind[i] == Grow.FOREST else 8 if l < 0 or g.kind[i] in [Grow.TARN, Grow.FALL] else 0 if l < 2 else 1 if l < 4 else 2 if l < 9 else 3
	return o
func alike(a: Dictionary, b: Dictionary) -> float: return float(a.keys().filter(func(v): return b.has(v) and b[v] == a[v]).size()) / maxi(a.size(), b.size())
