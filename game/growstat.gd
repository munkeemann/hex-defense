extends SceneTree
## Measures the land that grows, card by card, over many seeds, turns and mirrors: tools/growstat.sh road | room | runs | draw   (what the columns mean: art/LAND.md, chapter 7)
##     --seeds=8 --from=1   which runs        --places=4   at how many turns and mirrors each        --only=The Serpent;The Stair        --plain=1   only straight on and not mirrored        --out=file   where "draw" puts what tools/growplan.py makes a picture of
const FARR := 1 << 30
class Net:                                ## a piece as a plain graph: what is walked, what it is worth, where it is narrow
	var g: Grow; var ids: PackedInt32Array; var at := {}; var nb: PackedInt32Array; var lv: PackedInt32Array; var solid: PackedByteArray; var deep: PackedByteArray
	func _init(run: Grow, cells: PackedInt32Array, more: PackedInt32Array) -> void:
		g = run; ids = cells.duplicate()
		for i in more: if not i in ids: ids.append(i)
		for k in ids.size(): at[ids[k]] = k
		var n := ids.size(); nb.resize(n * 6); lv.resize(n); solid.resize(n); deep.resize(n)
		for k in n:
			var i := ids[k]; lv[k] = maxi(g.lev[i], -1); solid[k] = Grow.SOLID[g.kind[i]]; deep[k] = int(g.lev[i] < -1); var o := (i & 1) * 6
			for d in 6: nb[k * 6 + d] = at.get(i + Grow.OFF[o + d], -1)
	## Steps from a to b. climb: the tallest step; dug: one hexagon on the way may be raised or lowered as one likes.
	func steps(a: int, b: int, climb: int, dug: bool) -> int:
		var n := ids.size(); var far := PackedInt32Array(); far.resize(n * 3); far.fill(FARR); far[a] = 0; var q := PackedInt32Array([a]); var k := 0
		while k < q.size():
			var s := q[k]; k += 1; var u := s % n; var l := s / n
			if u == b and l < 2: return far[s]
			for d in 6:
				var v := nb[u * 6 + d]
				if v < 0 or solid[v]: continue
				if not deep[v] and (l == 2 or absi(lv[v] - lv[u]) <= climb): var t := v + (1 if l else 0) * n; if far[t] == FARR: far[t] = far[s] + 1; q.append(t)
				if dug and l == 0 and v != b: var t := v + 2 * n; if far[t] == FARR: far[t] = far[s] + 1; q.append(t)
		return FARR
	## The narrowest place between a and b: the hexagons everybody has to pass, at most six of them (not counted: what lies within three steps of either end). As many ways as there are that share no hexagon (inward 2u, outward 2u+1).
	func gap(a: int, b: int) -> PackedInt32Array:
		var n := ids.size(); var from := ring(a, 3); var goal := PackedByteArray(); goal.resize(n); for u in ring(b, 3): goal[u] = 1
		var start := PackedByteArray(); start.resize(n); for u in from: start[u] = 1
		var prev := PackedInt32Array(); prev.resize(n); prev.fill(-1)          # on a way already: from where (-1: on none)
		for _i in 7:
			var came := PackedInt32Array(); came.resize(n * 2); came.fill(-2); var q := PackedInt32Array(); var end := -1; var k := 0
			for u in from: came[u * 2 + 1] = -1; q.append(u * 2 + 1)
			while k < q.size() and end < 0:
				var s := q[k]; k += 1; var u := s / 2
				if s & 1:
					for d in 6:
						var v := nb[u * 6 + d]
						if v < 0 or solid[v] or deep[v] or start[v] or absi(lv[v] - lv[u]) > 1 or came[v * 2] != -2: continue
						came[v * 2] = s
						if goal[v]: end = v * 2; break
						q.append(v * 2)
					if prev[u] >= 0 and came[u * 2] == -2: came[u * 2] = s; q.append(u * 2)
				else: var v := s + 1 if prev[u] < 0 else prev[u] * 2 + 1; if came[v] == -2: came[v] = s; q.append(v)
			if end < 0:
				var cut := PackedInt32Array(); for u in n: if came[u * 2] != -2 and came[u * 2 + 1] == -2: cut.append(u)
				return cut
			var s := end; var line := PackedInt32Array(); while s >= 0: line.append(s); s = came[s]
			var free := PackedInt32Array()
			for i in range(line.size() - 1, 1, -1):          # the last one lies in the goal and is nobody's
				var x := line[i]; var y := line[i - 1]
				if x & 1 and x / 2 != y / 2: prev[y / 2] = x / 2
				elif x & 1: free.append(x / 2)
			for u in free: prev[u] = -1
		return PackedInt32Array(range(7))
	func ring(a: int, r: int) -> PackedInt32Array:
		var o := PackedInt32Array([a]); var k := 0; var far := {a: 0}
		while k < o.size():
			var u := o[k]; k += 1
			if far[u] == r: continue
			for d in 6: var v := nb[u * 6 + d]; if v >= 0 and not far.has(v): far[v] = far[u] + 1; o.append(v)
		return o
## Real bends: turns of 60 degrees and more that are kept over three hexagons.
static func bends(p: PackedInt32Array) -> int:
	var h := PackedFloat64Array(); var n := 0
	for i in range(0, p.size() - 3): h.append(Vector2(Grow._fx(p[i + 3]) - Grow._fx(p[i]), Grow._fz(p[i + 3]) - Grow._fz(p[i])).angle())
	if h.is_empty(): return 0
	var from := h[0]; var way := 0
	for a in h:
		var t := angle_difference(from, a)
		if absf(t) > deg_to_rad(58): n += 1; way = signi(int(signf(t))); from = a
		elif way and t * way > 0: from = a          # it goes on turning the same way: still one bend
	return n
static func opt(name: String, or_: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % name): return a.split("=", true, 1)[1]
	return or_
## A run with the card laid at a few turns and mirrors: calls what(grow, piece, card, mouth, [turn, mirror]) for each. Cards for high land come behind a Stair, every second run has a piece before it.
static func lay(seed: int, card: String, places: int, what: Callable) -> void:
	var r := RandomNumberGenerator.new(); r.seed = hash([seed, card]); var g := Grow.new(seed); var c: Grow.Card = Grow.CARDS[card]; var before := "The Stair" if c.needs > 0 else "" if seed & 1 else "The Narrows" if card != "The Narrows" else "Long Meadow"
	if before: var q := g.places(before); if q.is_empty(): return
	else: var a: Array = q[r.randi() % q.size()]; g.add(before, a[0], a[1], a[2])
	var all := g.places(card)
	if opt("plain", ""): all = all.filter(func(a): return a[1] == 0)
	for _i in mini(places, all.size()): var a: Array = all.pop_at(r.randi() % all.size()); var k := g.clone(); var p := k.add(card, a[0], a[1], a[2]); what.call(k, p, card, a[0], [a[1], a[2]])
static func measure(g: Grow, p: Grow.Piece, mouth: int) -> Array:          # one line for every new gate: [steps, straight, bends, narrowest, high ground beside it, winding for goblins, winding with one dug hexagon, roads that part]
	var o := []; var n := Net.new(g, p.cells, []); var goal := g.gates[mouth].cell
	for m in p.gates:
		var t := g.gates[m].tail[0]
		if t.is_empty(): o.append([0, 1, 0, 9, 0, 0.0, 0.0, 0]); continue
		var more := t.duplicate()
		for i in more.duplicate(): for d in 6: var v := i + Grow.OFF[(i & 1) * 6 + d]; if g.own[v] >= 0: more.append(v)
		n = Net.new(g, p.cells, more); var a: int = n.at[t[0]]; var b: int = n.at[goal]; var far := maxi(1, Hex.dist(Grow.cell_of(t[0]), Grow.cell_of(goal))); var cut := n.gap(a, b); var high := 0
		if cut.size() < 7: for u in cut: for v in n.ring(u, 3): if n.lv[v] >= n.lv[u] + 3 and not n.solid[v] and not g._skin(n.ids[v]) in [4, 5]: high += 1
		o.append([t.size() - 1, far, bends(t), cut.size(), high, float(n.steps(a, b, 2, false)) / far, float(n.steps(a, b, 1, true)) / far, p.get("splits").size() if p.get("splits") else 0])
	return o
const NAMES := ["archer", "pikes", "mangonel", "ballista", "frost", "knight", "trebuchet", "spire", "cannon", "bastion", "cathedral", "colossus"]
## Places without digging, for each of the twelve shapes, that also strike three hexagons of the road: by the world's own rules (misfits, cells_for). All: how many ways to stand and turn; side by side: how many towers of that kind fit beside each other.
static func room(g: Grow, p: Grow.Piece, w: World) -> Array:
	var road := {}; var o := []; var keep := {}
	for m in p.gates:
		for i in g.gates[m].tail[0]: road[Grow.cell_of(i)] = true
		if p.get("splits"): for s: Dictionary in p.splits: for y: Array in s.ways: var a: Vector2i = s.from; for v: Vector2i in y + [s.to]: for u in w.path(a, v): road[u] = true
		else: pass
		for v in Run.around(Grow.cell_of(g.gates[m].cell), Data.RUN.clear): keep[v] = true
	var free := {}; for i in p.cells: var v := Grow.cell_of(i); if not road.has(v) and not keep.has(v) and not w.blocked(v) and w.h[v] >= 0: free[v] = true
	for k: String in NAMES:
		var shape: String = Data.TOWERS[k].shape; var all := []; var r := Tower.reach_of(k)
		for v: Vector2i in free:
			for t in 6:
				var on := Hex.stand(shape, v, t); var fine := true
				for u in on: if not free.has(u) or w.h[u] != w.h[v]: fine = false; break
				if not fine or not w.misfits(k, on).is_empty(): continue
				var hit := 0
				for u in Tower.cells_for(w, k, on, t, r): if road.has(u): hit += 1; if hit > 2: break
				if hit > 2: all.append(on)
		var used := {}; var n := 0
		for on: Array in all: if not on.any(func(u): return used.has(u)): n += 1; for u in on: used[u] = true
		o.append([all.size(), n])
	return o
## Whole runs of twenty pieces, by players of different taste: nothing may run dry, nothing that is owned may change, everybody has a road. Every number: least / middle / most.
static func play(seed: int) -> Dictionary:
	var g := Grow.new(seed); var r := RandomNumberGenerator.new(); r.seed = seed; var o := {"bad": [], "cells": [], "steps": [], "wind": [], "ms": [], "wait": [], "names": [], "parts": 0, "whole": 0, "apart": [], "gates": 0, "hidf": 0, "hidr": 0, "f": 0, "r": 0, "home": g.home, "three": []}; var snap := []; var roads := {}
	var keep := func() -> void:
		var c := g.last.cells; snap.append([c, hash(c), hash(Array(c).map(func(i): return g.lev[i] * 1000 + g.kind[i])), Array(c).map(func(i): return g.lev[i] * 1000 + g.kind[i])]); o.cells.append(c.size())
		for m in g.last.gates: roads[m] = hash(g.gates[m].tail)
		for m in g.mouths(): if not ["The Narrows", "The Balcony", "Rock Steps", "Raven Gate"].any(func(k): return g.places(k).any(func(a): return a[0] == m)): o.bad.append("%d: mouth %d is shut in after %d pieces" % [seed, m, g.log.size()])
	g.last = g.first; keep.call()
	for k in 20:
		var t := Time.get_ticks_usec(); var off := g.offers(); o.wait.append(Time.get_ticks_usec() - t)
		if off.size() < 3: o.bad.append("%d: only %d cards after %d pieces" % [seed, off.size(), k])
		if off.is_empty(): break
		o.three.append(_sorts(off)); var card := off[r.randi() % off.size()]
		if seed % 3 == 2: for c in off: if Grow.CARDS[c].L > Grow.CARDS[card].L: card = c          # one likes long roads
		var all := g.places(card); var a: Array = all[0] if seed % 3 == 1 else all[r.randi() % all.size()]; var goal := g.gates[a[0]].cell; t = Time.get_ticks_usec(); var p := g.add(card, a[0], a[1], a[2]); o.ms.append(Time.get_ticks_usec() - t); o.names.append(card); keep.call()
		for m in p.gates: for climb in 2: if g.gates[m].tail[climb].is_empty(): o.bad.append("%d: no new road, piece %d, %s %s, gate %d, climb %d, from %s to %s" % [seed, k + 1, card, a, m, climb + 1, Grow.cell_of(g.gates[m].cell), Grow.cell_of(goal)])
		for m in p.gates: var q := g.gates[m].tail[0]; o.wind.append((q.size() - 1.0) / maxi(1, Hex.dist(Grow.cell_of(q[0] if q else goal), Grow.cell_of(goal))))
		if Grow.CARDS[card].part:
			o.parts += 1; o.whole += p.splits.size()
			for s: Dictionary in p.splits:
				var n := Net.new(g, p.cells, []); var ways := []
				for y: Array in s.ways: var line := [s.from] + y + [s.to]; ways.append(y); for i in line.size() - 1: if n.steps(n.at[Grow.id_of(line[i])], n.at[Grow.id_of(line[i + 1])], 1, false) >= FARR: o.bad.append("%d: a way of %s is shut" % [seed, card])
				o.apart.append(Hex.dist(ways[0][1], ways[1][1]))
	for l: Array in snap: if hash(Array(l[0]).map(func(i): return g.lev[i] * 1000 + g.kind[i])) != l[2]: o.bad.append("%d: owned land changed" % seed)
	for m: int in roads: if hash(g.gates[m].tail) != roads[m]: o.bad.append("%d: a road moved" % seed)
	var on := {}
	for m in g.mouths():
		for climb: int in [1, 2]:
			var q := g.road(m, climb); if climb == 1: o.steps.append(q.size() - 1); for v in q: on[Grow.id_of(v)] = true
			if q.is_empty() or q[-1] != Grow.cell_of(g.door): o.bad.append("%d: no road from gate %d, climb %d" % [seed, m, climb]); continue
			for i in q.size(): var a := Grow.id_of(q[i]); if g.own[a] < 0 or g.lev[a] < -1 or Grow.SOLID[g.kind[a]] or (i and (Hex.dist(q[i], q[i - 1]) != 1 or absi(maxi(g.lev[a], -1) - maxi(g.lev[Grow.id_of(q[i - 1])], -1)) > climb)): o.bad.append("%d: a broken road" % seed); break
	o.gates = g.mouths().size(); var high := tan(deg_to_rad(52)) * Grow.S3 / Hex.LEVEL          # what a hexagon k rows further south may be higher before it hides this one from the player
	for i in Grow.NN:
		if g.own[i] < 0 or not g.flo[i] or Grow.SOLID[g.kind[i]]: continue
		var hid := false; for k in range(1, 9): var v := i + k * Grow.NC; if v < Grow.NN and g.sight[v] != Grow.VOID and g.sight[v] - g.lev[i] > k * high: hid = true; break
		o.f += 1; o.hidf += int(hid); if on.has(i): o.r += 1; o.hidr += int(hid)
	if seed % 10 == 0: var h := Grow.from(JSON.parse_string(JSON.stringify(g.save()))); if h == null or h.lev != g.lev or h.kind != g.kind or h.own != g.own: o.bad.append("%d: the same choices gave another land" % seed)
	return o
static func _sorts(off: PackedStringArray) -> int:          # how many kinds of road the three cards have
	var s := {}
	for c in off: s[Grow.CARDS[c].get("does") if Grow.CARDS[c].get("does") else c] = true
	return s.size()
static func three(a: Array, by := 1.0) -> String: a.sort(); return " / ".join([a[0], a[a.size() / 2], a[-1]].map(func(x): return String.num(x * by, 2)))
static func runs(from: int, n: int) -> void:
	var t0 := Time.get_ticks_msec(); var got := []; got.resize(n); WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(func(i): got[i] = play(from + i), n, 4)); var all := {}; var bad := []; var names := {}
	for r: Dictionary in got:
		for k in ["cells", "steps", "wind", "ms", "wait", "apart", "three"]: all.get_or_add(k, []).append_array(r[k])
		for k in ["parts", "whole", "hidf", "hidr", "f", "r"]: all[k] = all.get(k, 0) + r[k]
		all.get_or_add("gates", []).append(r.gates); bad.append_array(r.bad); for c in r.names: names[c] = names.get(c, 0) + 1
	print("%d runs of twenty pieces (seeds %d to %d); numbers: least / middle / most\nFAULTS (ran dry, under three cards, a mouth shut in, no road, a broken or moved road, a shut way, owned land changed, another land from the same choices): %d %s" % [n, from, from + n - 1, bad.size(), bad.slice(0, 8)])
	print("hexagons of a piece %s; open gates at the end %s; steps from a gate to the castle %s; winding %.2f on average, %s" % [three(all.cells), three(all.gates), three(all.steps), mean(all.wind), three(all.wind)])
	print("roads that part: %d pieces, %d with both ways told to the enemies, %s steps between the two in the middle" % [all.parts, all.whole, three(all.apart) if all.apart else "-"])
	print("hidden from the player behind higher land: floor %.1f%%, road %.1f%%; three cards of a morning with three kinds of road: %d%%" % [100.0 * all.hidf / all.f, 100.0 * all.hidr / all.r, roundi(100 * mean(all.three.map(func(x): return int(x == 3))))])
	print("a piece %s ms, three cards %s ms" % [three(all.ms, .001), three(all.wait, .001)]); var l := names.keys(); l.sort_custom(func(a, b): return names[a] > names[b]); print("laid: ", ", ".join(l.map(func(c): return "%s %d" % [c, names[c]])), "; never: ", ", ".join(Grow.CARDS.keys().filter(func(c): return not names.has(c)))); print("%.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0))
static func world(g: Grow) -> World:
	var h := Grow.new(g.seed_, g.home, g.mirror); var w := World.new(h.first.land)
	for c: Array in g.log: Grow.join(w, h.add(c[0], c[1], c[2], c[3]))
	return w
static func mean(a: Array) -> float: return a.reduce(func(s, x): return s + x, 0.0) / maxi(1, a.size())
func _init() -> void:
	var what := "road"; for a in OS.get_cmdline_user_args(): if a in ["road", "room", "runs", "draw"]: what = a
	if what == "runs": runs(int(opt("from", "0")), int(opt("seeds", "40"))); quit(); return
	var t0 := Time.get_ticks_msec(); var seeds := int(opt("seeds", "8")); var from := int(opt("from", "1")); var places := int(opt("places", "4")); var cards: Array = Grow.CARDS.keys() if opt("only", "") == "" else Array(opt("only", "").split(";")); var jobs := []; var lock := Mutex.new(); var got := {}
	for c: String in cards: got[c] = []; for s in seeds: jobs.append([c, from + s])
	var homes: Array = Grow.HOMES.keys() if opt("only", "") == "" or opt("homes", "") else []; for c: String in homes: got[c] = []; for s in seeds: jobs.append([c, from + s])
	var one := func(i: int) -> void:
		var c: String = jobs[i][0]; var s: int = jobs[i][1]; var mine := []
		if c in homes:
			var g := Grow.new(s, c, 1 if s & 1 else -1); g.last = g.first; var keep := func(k: Grow) -> void:
				var t := k.gates[0].tail[0]; var n := Net.new(k, k.first.cells, []); var a: int = n.at[t[0]]; var b: int = n.at[k.door]; var far := Hex.dist(Grow.cell_of(t[0]), Grow.cell_of(k.door)); var cut := n.gap(a, b); var high := 0
				for u in cut: for v in n.ring(u, 3): if n.lv[v] >= n.lv[u] + 3 and not n.solid[v] and not k._skin(n.ids[v]) in [4, 5]: high += 1
				if what == "road": mine.append([[t.size() - 1, far, bends(t), cut.size(), high, float(n.steps(a, b, 2, false)) / far, float(n.steps(a, b, 1, true)) / far, 0]])
				elif what == "room": mine.append(room(k, k.first, World.new(k.first.land)))
				else: mine.append(plan(k, k.first, c, 0, [0, k.mirror]))
			keep.call(g)
		else:
			lay(s, c, places, func(k: Grow, p: Grow.Piece, _c: String, m: int, how: Array) -> void: mine.append(measure(k, p, m) if what == "road" else room(k, p, world(k)) if what == "room" else plan(k, p, c, m, how)))
		lock.lock(); got[c].append_array(mine); lock.unlock()
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(one, jobs.size(), 4))
	if what == "road":
		print("card                      ways  steps  straight  winding least/mean/most  bends  gap (<=3 in)  high beside  goblins  one dug  parts"); var every := []; var each := []; var tight := []
		for c: String in got:
			var l := []; for r: Array in got[c]: l.append_array(r)
			if l.is_empty(): print("%-24s fits nowhere" % c); continue
			var wind := l.map(func(x): return float(x[0]) / x[1]); every.append_array(wind); each.append(mean(wind)); tight.append_array(l.map(func(x): return int(x[3] <= 3)))
			print("%-24s %5d  %5.1f  %5.1f     %4.2f / %4.2f / %4.2f         %4.1f   %4.1f (%3d%%)    %4d%%       %4.2f     %4.2f    %3.1f" % [c, l.size(), mean(l.map(func(x): return x[0])), mean(l.map(func(x): return x[1])), wind.min(), mean(wind), wind.max(), mean(l.map(func(x): return x[2])), mean(l.map(func(x): return x[3])), roundi(100 * mean(l.map(func(x): return int(x[3] <= 3)))), roundi(100 * mean(l.map(func(x): return int(x[4] > 0)))), mean(l.map(func(x): return x[5])), mean(l.map(func(x): return x[6])), mean(l.map(func(x): return x[7]))])
		print("all: winding %.2f over all ways, %.2f over the cards (from %.2f to %.2f); a gap of three or less in %d%%" % [mean(every), mean(each), each.min(), each.max(), roundi(100 * mean(tight))])
	elif what == "room":
		print("ways to stand and turn that strike the road / towers side by side      ", " ".join(NAMES.map(func(k): return "%10s" % k))); var sum := []; for k in 12: sum.append([[], []])
		for c: String in got:
			if got[c].is_empty(): continue
			print("%-24s" % c, " ".join(range(12).map(func(k): return "%6.0f/%4.1f" % [mean(got[c].map(func(r): return r[k][0])), mean(got[c].map(func(r): return r[k][1]))])))
			for k in 12: sum[k][0].append_array(got[c].map(func(r): return r[k][0])); sum[k][1].append_array(got[c].map(func(r): return r[k][1]))
		print("%-24s" % "all", " ".join(range(12).map(func(k): return "%6.0f/%4.1f" % [mean(sum[k][0]), mean(sum[k][1])]))); print("%-24s" % "pieces without any", " ".join(range(12).map(func(k): return "%10d%%" % roundi(100 * mean(sum[k][0].map(func(x): return int(x == 0)))))))
	else:
		var f := FileAccess.open(opt("out", "res://../out/growplan.json"), FileAccess.WRITE); f.store_string(JSON.stringify(got)); f.close()
	print("%.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0)); quit()
## What tools/growplan.py draws: [name, turn, mirror, hexagons [column, row, level, kind, new], roads, gates, old gate, rock faces of the parting ways].
static func plan(g: Grow, p: Grow.Piece, card: String, mouth: int, how: Array) -> Dictionary:
	var cells := []; var roads := []; var box := {}; for i in p.cells: box[i] = true
	for i in p.cells: for d in 6: var v := i + Grow.OFF[(i & 1) * 6 + d]; if g.own[v] >= 0: box[v] = true
	for i: int in box: var v := Grow.cell_of(i); cells.append([v.x, v.y, g.lev[i], g.kind[i], int(g.own[i] == p.index), g.flo[i]])
	for m in p.gates: roads.append(Array(g.gates[m].tail[0]).map(func(i): var v := Grow.cell_of(i); return [v.x, v.y]))
	var parts := []; if p.get("splits"): for s: Dictionary in p.splits: parts.append({"from": [s.from.x, s.from.y], "to": [s.to.x, s.to.y], "ways": s.ways.map(func(y): return y.map(func(v): return [v.x, v.y]))})
	return {"card": card, "turn": how[0], "mirror": how[1], "cells": cells, "roads": roads, "splits": parts, "steps": g.gates[p.gates[0]].tail[0].size() - 1}
