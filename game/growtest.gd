extends SceneTree
## Proof that the game can live on the land that grows: tools/growtest.sh [speed | runs | told | offers]      (no word: all of them; -s: more runs; statistics over hundreds of runs: tools/growstat.sh runs)
var bad := 0
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", what)
## Everything a run is made of, as one number.
static func mark(g: Grow) -> int: return hash([g.lev, g.own, g.arm, g.kind, g.rule, g.flo, g.sight, g.out, g.outk, g.log, g.names, g.offers(), g.gates.map(func(q): return [q.x, q.z, q.a, q.open, q.cell, q.was, q.tail, q.turns, q.way])])
static func text(p: Grow.Piece) -> int: return hash([p.cells, p.land.h, p.land.beyond, p.land.spawn, p.land.spawn_dir, p.land.forest, p.land.moor, p.land.tarn_level, p.land.falls, p.land.kings, p.extra, p.closed])
## A run of its own with a true World growing beside it. Returns what went wrong and some numbers.
static func promise(seed: int) -> Dictionary:
	var o := {"bad": [], "pieces": 0, "roads": 0, "same": 0, "work": 0, "nowork": 0, "climb": 0, "three": [], "seven": [], "kings": 0, "high": 0, "falls": 0, "longest": 0, "old": 0, "left": 0, "left_whole": 0}; var r := RandomNumberGenerator.new(); r.seed = seed; var g := Grow.new(seed); var w := World.new(g.first.land); var bad: Array = o.bad
	for k in 21:
		if k:
			var off := g.offers()
			if off.size() != 3: bad.append("%d/%d: %d offers" % [seed, k, off.size()])
			for c in off: if g.places(c).is_empty(): bad.append("%d/%d: %s fits nowhere" % [seed, k, c])
			var card := off[r.randi() % off.size()]; var at := g.places(card); var a: Array = at[r.randi() % at.size()]; var was := mark(g); var before := [g.lev.duplicate(), g.kind.duplicate(), g.own.duplicate(), g.arm.duplicate()]; var seen := g.preview(card, a[0], a[1], a[2])
			if mark(g) != was: bad.append("%d/%d: a preview changed the run" % [seed, k])
			if g.add(card, a[0], a[1] + 1, a[2]) != null or mark(g) != was: bad.append("%d/%d: took a card that does not fit" % [seed, k])
			var p := g.add(card, a[0], a[1], a[2])
			if text(p) != text(seen): bad.append("%d/%d: the preview was another land" % [seed, k])
			for i in Grow.NN: if before[2][i] >= 0 and (g.lev[i] != before[0][i] or g.kind[i] != before[1][i] or g.own[i] != before[2][i] or g.arm[i] != before[3][i]): bad.append("%d/%d: owned land changed" % [seed, k]); break
			var gates := w.land.spawn.size(); var old := Grow.way(w, g.milestones(a[0])); var whole := w.path(old[0], w.land.gate).duplicate(); var fresh := Grow.join(w, p)
			if fresh.size() != p.cells.size(): bad.append("%d/%d: %d new cells, %d in the world" % [seed, k, p.cells.size(), fresh.size()])
			if w.land.spawn.size() != gates - 1 + p.gates.size() or w.land.spawn.size() != g.mouths().size(): bad.append("%d/%d: gates" % [seed, k])
			for m in p.gates: var now := Grow.way(w, g.milestones(m)); var all := w.path(now[0], w.land.gate); o.old += old.size(); o.left += old.filter(func(v): return not v in now).size(); o.left_whole += whole.filter(func(v): return not v in all).size()
		var land := g.last.land; o.pieces += 1; o.kings += land.kings.size(); o.falls += land.falls.size()
		for v in land.beyond: if w.h.has(v): bad.append("%d/%d: mist on owned land" % [seed, k]); break
		var road := []
		for m in g.mouths():
			var s := Grow.cell_of(g.gates[m].cell)
			if not s in w.land.spawn: bad.append("%d/%d: mouth without an enemy gate" % [seed, k])
			for climb: int in [1, 2]:
				var p := Grow.way(w, g.milestones(m), climb); var q := g.road(m, climb); o.roads += 1; o.same += int(p == q); o.longest = maxi(o.longest, p.size())
				if p.is_empty() or q.is_empty() or q[0] != s or q[q.size() - 1] != w.land.gate: bad.append("%d/%d: no road from mouth %d, climb %d" % [seed, k, m, climb])
				for i in range(1, q.size()): if Hex.dist(q[i], q[i - 1]) != 1 or absi(maxi(w.h[q[i]], -1) - maxi(w.h[q[i - 1]], -1)) > climb or w.blocked(q[i]): bad.append("%d/%d: broken road" % [seed, k]); break
				if climb == 1 and m in g.last.gates: road = q.slice(0, g.gates[m].tail[0].size()) + road
			if w.path(s, w.land.gate, 1, true).is_empty(): bad.append("%d/%d: nothing floats home" % [seed, k])
		# towers of three hexagons within two steps of the new road, by the world's own rules, and the way of the workers to each
		var near := {}; var on := {}; for v: Vector2i in road: on[v] = true
		for v: Vector2i in road: for x in range(-2, 3): for y in range(-3, 4): var u := v + Vector2i(x, y); if Hex.dist(u, v) <= 2: near[u] = true
		var fine := func(v): return w.h.has(v) and w.h[v] >= 0 and not on.has(v) and not w.blocked(v) and not w.feat.has(v) and not w.steep(v)
		var used := {}; var n := 0
		for v: Vector2i in near:
			for t: Array in [[1, 2], [2, 3]]:
				var all: Array = [v, Hex.next(v, t[0]), Hex.next(v, t[1])]
				if all.any(func(u): return used.has(u) or not fine.call(u) or w.h[u] != w.h[v]): continue
				n += 1; for u in all: used[u] = true
				if n < 4: var how := 1 if w.path(w.land.gate, v, 1, false, true) else 2 if w.path(w.land.gate, v, 2, false, true) else 9 if w.path(w.land.gate, v, 9, true, true) else 0; o.work += int(how > 0); o.nowork += int(how == 0); o.climb += int(how == 9)
				break
		o.three.append(n)
	var again := Grow.from(JSON.parse_string(JSON.stringify(g.save())))
	if again == null or mark(again) != mark(g): bad.append("%d: the saved run is another land" % seed)
	return o
## This test runs with the World of the first level and with the later one that knows towers of several hexagons.
static func reach(w: World, v: Vector2i, base: int) -> Dictionary:
	var one: Array[Vector2i] = [v]; var many: bool = w.get_method_list().filter(func(m): return m.name == "reach")[0].args[0].type == TYPE_ARRAY; return w.call("reach", one if many else v, base)
static func faces(w: World, v: Vector2i) -> int:
	if w.has_method("faces"): return w.call("faces", v)
	return w.near(v, func(u): return w.h.has(u) and (w.footing(u) or (u in w.land.moor and w.h[u] > w.h[v])))
## What the cards say and what stands on the ground: every card is laid as soon as it fits, and looked at before and after.
static func told(seed: int) -> Dictionary:
	var o := {"bad": [], "cards": 0, "falls": 0, "gates": 0, "short": 99, "rock": 0, "both2": 0, "both3": 0, "cells": 0, "stone": []}; var bad: Array = o.bad; var g := Grow.new(seed); var w := World.new(g.first.land); var r := RandomNumberGenerator.new(); r.seed = seed; var left := Grow.CARDS.keys()
	for k in range(left.size() - 1, 0, -1): var j := r.randi() % (k + 1); var x: String = left[k]; left[k] = left[j]; left[j] = x
	var see := func(p: Grow.Piece, m: int, at: String) -> void:
		var l := p.land; var wall := {}; for v in l.forest + l.crystal + l.rocks + l.ice + l.tarn: wall[v] = true
		for q in l.kings: wall[q[0]] = true
		if p.card == "Hanging Valley" or (p.index == 0 and p.card == "Falls Home"):
			o.falls += 1
			if not l.falls.any(func(f): return l.h[f.top] - maxi(l.h[f.foot], -1) >= 3 and Hex.dist(f.top, f.foot) == 1 and f.top in l.tarn and (l.h[f.foot] < 0 or f.foot in l.tarn or f.foot in p.extra.brook)): bad.append(at + "no water falls")
			for v: Vector2i in l.tarn: if not v in p.extra.fall and l.tarn_level[v] == l.tarn_level[p.extra.fall[0]]: for d in 6: var u := Hex.next(v, d); if l.h.get(u, 99) < l.h[v] and l.h[u] >= 0 and not u in l.tarn and not u in p.extra.brook: bad.append(at + "the lake runs over its shore"); break
		for i in p.gates.size():
			var s := l.spawn[i]; var v := Hex.next(s, l.spawn_dir[i]); o.gates += 1; if m >= 0: o.short = mini(o.short, Hex.dist(s, Grow.cell_of(g.gates[m].cell)))
			if not l.h.has(v) or l.h[v] < -1 or wall.has(v) or absi(maxi(l.h[v], -1) - maxi(l.h[s], -1)) > 1: bad.append(at + "the gate looks at a wall")
			if m >= 0 and p.card in ["The Stair", "Lake beyond the Pass"] and (l.h[s] > g.lev[g.gates[m].cell]) != (p.card == "The Stair"): bad.append(at + "the climb goes the wrong way")
	see.call(g.first, -1, "%d home: " % seed)
	for k in 22:
		for c: String in ["Hanging Valley", "The Stair", "Lake beyond the Pass"]: for q: Array in g.places(c).slice(0, 4): see.call(g.preview(c, q[0], q[1], q[2]), q[0], "%d/%d %s %s: " % [seed, k, c, q])
		var card := ""; for c: String in left: if g.places(c, true): card = c; break
		if card: left.erase(card)
		else: card = g.offers()[r.randi() % g.offers().size()]
		var all := g.places(card); var q: Array = all[r.randi() % all.size()]; var d := g.describe(card, q[0], q[1], q[2]); var p := g.add(card, q[0], q[1], q[2]); Grow.join(w, p); var at := "%d/%d %s %s: " % [seed, k, card, q]; o.cards += 1; see.call(p, q[0], at)
		if Grow.CARDS[card].once and (g.places(card) or g.fits(card, g.mouths()[0], 0, 1)): bad.append(at + "a wonder stands twice")
		if p.extra.pier.size() != (2 if card == "Broken Bridge" else 0) or p.extra.ruin.size() != (3 if card == "Fortress Rock" else 0) or p.extra.oak.size() != int(card == "The Golden Oak") or (card == "Crystal Gorge" and p.land.crystal.size() < 2): bad.append(at + "a landmark is missing: %d piers, %d of the ruin, %d oaks, %d crystals" % [p.extra.pier.size(), p.extra.ruin.size(), p.extra.oak.size(), p.land.crystal.size()])
		if card == "High Side Valley" and w.h[p.land.spawn[1]] <= w.h[p.land.spawn[0]]: bad.append(at + "the second road does not come from above")
		if d.gift != "" or (d.rule == "") != Grow.CARDS[card].gift.is_empty(): bad.append(at + "promises what the game does not know")
		var road := {}; for way: Array in d.roads: for v in way: road[v] = true
		var best := [0, 0, 0]
		for i in p.cells:
			var v := Grow.cell_of(i); o.cells += 1
			if g._skin(i) != w.skin(v) and not w.blocked(v): bad.append(at + "ground %s is %d for the card and %d in the world" % [v, g._skin(i), w.skin(v)]); break
			if w.h[v] >= 0 and not w.blocked(v) and not w.feat.has(v) and not w.steep(v) and not road.has(v) and not v in p.extra.brook: best.append(faces(w, v))
		best.sort(); best.reverse(); o.stone.append(d.stone)
		if d.stone != best[0] + best[1] + best[2]: bad.append(at + "%d faces for a mine on the card, %s in the world" % [d.stone, best.slice(0, 3)])
		if card in ["Fortress Rock", "High Side Valley"]:          # is there a place from which a tower strikes two hexagons of each road?
			var a := {}; var b := {}; for v in Grow.way(w, g.milestones(p.gates[0])): a[v] = true
			for v in Grow.way(w, g.milestones(p.gates[1])): b[v] = true
			o.rock += 1
			for base: int in [2, 3]:
				for v: Vector2i in p.land.h:
					if w.h[v] < 4 or w.blocked(v) or w.steep(v): continue
					var seen := reach(w, v, base); var x := 0; var y := 0
					for u in seen: x += int(a.has(u) and not b.has(u)); y += int(b.has(u) and not a.has(u))
					if x > 1 and y > 1: o["both%d" % base] += 1; break
	return o
## Seeds of every kind, gifts, and a piece worked out on a thread.
func odds() -> void:
	var same := func(s: int) -> bool: var g := Grow.new(s); g.add(g.offers()[0], 0, g.places(g.offers()[0])[0][1], g.places(g.offers()[0])[0][2]); return mark(Grow.from(JSON.parse_string(JSON.stringify(g.save())))) == mark(g)
	ok([0, -1, -77, 4294967295, 4294967303, 1 << 62, -(1 << 40)].all(same) and mark(Grow.new(-1)) == mark(Grow.new(4294967295)) and mark(Grow.new(5)) == mark(Grow.new(5 + (1 << 32))), "any whole number is a seed and survives a save in JSON")
	var g := Grow.new(4); var q: Array = g.places("Rock Steps")[0]; var a := g.describe("Rock Steps", q[0], q[1], q[2]); Grow.gifts = ["boulders", "loot"]; var b := g.describe("Rock Steps", q[0], q[1], q[2]); Grow.gifts = []
	ok(a.gift == "" and b.gift != "" and b.stone >= a.stone, "a card speaks of loose rock only when the game knows it: %d faces, then %d" % [a.stone, b.stone])
	var want := g.clone(); var p := want.add("Rock Steps", q[0], q[1], q[2]); var next := g.add_later("Rock Steps", q[0], q[1], q[2]); var was := mark(g); var three := g.prepare_later(false); next.wait(); three.wait(); var old := Grow.from_later(want.save()).wait()
	ok(mark(next.grow) == mark(want) and text(next.piece) == text(p) and mark(g) == was and three.cards.size() == 3 and next.done() and mark(old.grow) == mark(want), "a piece, the cards and a saved run come from a thread as if made here")
static func stat(a: Array) -> String: a.sort(); return "%5.1f middle, %5.1f most of 20, %5.1f worst" % [a[a.size() / 2] / 1000.0, a[a.size() * 19 / 20] / 1000.0, a[-1] / 1000.0]
func speed(seeds: Array) -> void:
	var t := {}; var note := func(k: String, since: int): t.get_or_add(k, []).append(Time.get_ticks_usec() - since)
	for s: int in seeds:
		var a := Time.get_ticks_usec(); var g := Grow.new(s); note.call("a new run", a); a = Time.get_ticks_usec(); var w := World.new(g.first.land); note.call("World.new", a)
		for k in 20:
			a = Time.get_ticks_usec(); var off := g.offers(); note.call("three offers", a); var c := off[k % 3]; a = Time.get_ticks_usec(); var at := g.places(c); note.call("places of a card", a); var q: Array = at[k * 7 % at.size()]
			a = Time.get_ticks_usec(); g.preview(c, q[0], q[1], q[2]); note.call("PREVIEW", a); a = Time.get_ticks_usec(); g.describe(c, q[0], q[1], q[2]); note.call("describe", a); a = Time.get_ticks_usec(); var p := g.add(c, q[0], q[1], q[2]); note.call("ADD A PIECE", a)
			a = Time.get_ticks_usec(); Grow.join(w, p); note.call("World.extend", a); a = Time.get_ticks_usec(); for v in w.land.spawn: w.path(v, w.land.gate)
			note.call("World.path, all gates", a)
		a = Time.get_ticks_usec(); g.prepare(); note.call("prepare()", a); a = Time.get_ticks_usec(); g.prepare(true); note.call("prepare(true)", a); a = Time.get_ticks_usec(); Grow.from(g.save()); note.call("replay of 20 pieces", a)
	for k in t: print("     %-22s %s ms" % [k, stat(t[k])])
	ok(t["ADD A PIECE"][t["ADD A PIECE"].size() / 2] < 150000, "a piece takes under 150 ms (middle), even when others keep the computer busy")
## The cards for the next night are worked out on a thread while the land here goes on growing: both must come out as if they had been alone.
func beside() -> void:
	var g := Grow.new(21); var o := g.offers(); var q: Array = g.places(o[0])[0]; var show := func(l: Array): return l.map(func(d): return [d.card, d.places, d.at.map(func(e): return [text(e.piece), e.steps_before, e.steps_after, e.room3, e.room7])])
	var alone: Variant = show.call(g.clone().prepare(true)); var want := g.clone(); want.add(o[0], q[0], q[1], q[2]); var copy := g.clone(); var got := []; var task := WorkerThreadPool.add_task(func(): got.append_array(copy.prepare(true)))
	g.add(o[0], q[0], q[1], q[2]); for k in 6: g.clone().prepare()
	WorkerThreadPool.wait_for_task_completion(task); ok(hash(show.call(got)) == hash(alone) and mark(g) == mark(want), "cards worked out on a thread while the land grows: the same as alone, %d places" % got.reduce(func(n, d): return n + d.at.size(), 0))
	if "-v" in OS.get_cmdline_user_args(): var d: Dictionary = got[0].duplicate(); d.erase("at"); d.erase("piece"); print("     ", d)
## The parting road by the world's own search: whoever goes through all the cells of one way takes that way, and the two are far apart. Every card that parts, at several places; and no line on a card is longer than 40 letters.
func parting() -> void:
	var long := []; for c: Grow.Card in Grow.CARDS.values(): for t: String in [c.why, c.danger] + ([c.gift[1]] if c.gift else []): if t.length() > 40: long.append(t)
	ok(long.is_empty(), "no line on a card is longer than 40 letters %s" % [long]); var n := 0; var whole := 0; var bad := []; var near := 99; var cards := Grow.CARDS.values().filter(func(c): return c.part.size() > 0)
	for c: Grow.Card in cards:
		for s in 3:
			var g := Grow.new(60 + s); var all := g.places(c.name)
			for q: Array in [all[0], all[-1]]:
				var k := g.clone(); var p := k.add(c.name, q[0], q[1], q[2]); var w := World.new(Grow.new(60 + s).first.land); Grow.join(w, p); n += 1; whole += int(p.splits.size() == 1)
				for x: Dictionary in p.splits:
					var ways := []; var at := "%s %s: " % [c.name, q]
					for y: Array in x.ways:
						var line: Array = [x.from] + y + [x.to]; var walk := []
						for i in line.size() - 1:
							var leg := w.path(line[i], line[i + 1]); walk.append_array(leg.slice(1))
							if leg.is_empty(): bad.append(at + "a way is shut")
						ways.append(walk); if y.any(func(v): return not v in p.land.h or w.h[v] < -1): bad.append(at + "a way over nothing")
					near = mini(near, Hex.dist(x.ways[0][1], x.ways[1][1])); var gate := Grow.cell_of(k.gates[p.gates[0]].cell); var goal := Grow.cell_of(k.gates[q[0]].cell)
					if ways[0].size() + ways[1].size() < 12 or ways[0].filter(func(v): return v in ways[1]).size() > 3: bad.append(at + "the two ways are one")
					if w.path(gate, x.from).size() > w.path(gate, x.to).size() or w.path(x.to, goal).is_empty(): bad.append(at + "from and to are the wrong way round")
	for f in bad.slice(0, 8): print("     ", f)
	ok(bad.is_empty() and whole == n and near >= 4, "%d cards whose road parts, laid %d times: both ways can be walked, %d told to the enemies, %d steps or more between them: %d faults" % [cards.size(), n, whole, near, bad.size()])
func _init() -> void:
	var t0 := Time.get_ticks_msec(); var args := OS.get_cmdline_user_args(); var all_ := not args.has("speed") and not args.has("runs") and not args.has("told") and not args.has("offers"); var clock := func() -> void: print("     %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0)); t0 = Time.get_ticks_msec()
	if all_ or args.has("speed"): speed([11] if not "-s" in args else range(11, 19)); beside(); odds(); clock.call()
	var runs := 6 if not "-s" in args else 24
	if all_ or args.has("runs"): kept_(runs); clock.call()
	if all_ or args.has("told"): parting(); told_(runs); clock.call()
	if all_ or args.has("offers"): stale(80 if not "-s" in args else 200); clock.call()
	print("tests failed: ", bad); quit(1 if bad else 0)
## The five mornings with new land of one run, played by somebody who never takes a card that brings room to build: which cards lie before him again?
static func refuse(seed: int) -> Dictionary:
	var o := {"offers": 0, "meadow": 0, "asked": 0, "again": 0, "refused": 0, "back": 0, "room": 0, "names": []}; var g := Grow.new(seed); var r := RandomNumberGenerator.new(); r.seed = seed; var last := []
	for k in 5:
		var off := Array(g.offers()); var back: int = off.filter(func(c): return c in last).size(); o.offers += 1; o.meadow += int("Long Meadow" in off); o.room += int(off.any(func(c): return Grow.CARDS[c].role == "room")); o.names.append_array(off)
		if last: o.asked += 1; o.again += int(back > 0); o.refused += last.size(); o.back += back
		var may := off.filter(func(c): return Grow.CARDS[c].role != "room"); var card: String = may[r.randi() % may.size()]; last = off.filter(func(c): return c != card)
		if "shown" in g: g.set("shown", PackedStringArray(off))
		var at := g.places(card); var q: Array = at[r.randi() % at.size()]; g.add(card, q[0], q[1], q[2])
	return o
func stale(runs: int) -> void:
	var kept := []; kept.resize(runs); var task := WorkerThreadPool.add_group_task(func(i): kept[i] = refuse(i + 1), runs, 4); WorkerThreadPool.wait_for_group_task_completion(task)
	var all := {"offers": 0, "meadow": 0, "asked": 0, "again": 0, "refused": 0, "back": 0, "room": 0}; var n := {}
	for r: Dictionary in kept:
		for k in all: all[k] += r[k]
		for c in r.names: n[c] = n.get(c, 0) + 1
	var most := n.keys(); most.sort_custom(func(a, b): return n[a] > n[b])
	print("     %d runs of somebody who never takes room, most often seen: %s" % [runs, ", ".join(most.slice(0, 6).map(func(c): return "%s %d%%" % [c, 100 * n[c] / all.offers]))])
	ok(all.meadow * 100 < all.offers * 35, "Long Meadow lies in %.1f%% of the offers, %.1f%% have a card with room" % [100.0 * all.meadow / all.offers, 100.0 * all.room / all.offers]); ok(all.again * 100 < all.asked * 20, "a card he left lying is among the next three in %.1f%% of the offers" % (100.0 * all.again / all.asked))
func kept_(runs: int) -> void:
	var kept := []; kept.resize(runs); var task := WorkerThreadPool.add_group_task(func(i): kept[i] = promise(900 + i), runs, 4); WorkerThreadPool.wait_for_group_task_completion(task)
	var faults := []; var all := {"pieces": 0, "roads": 0, "same": 0, "work": 0, "nowork": 0, "climb": 0, "kings": 0, "falls": 0, "old": 0, "left": 0, "left_whole": 0}; var three := []; var longest := 0
	for r: Dictionary in kept: faults.append_array(r.bad); three.append_array(r.three); longest = maxi(longest, r.longest); for k in all: all[k] += r[k]
	for f in faults.slice(0, 12): print("     ", f)
	three.sort(); ok(faults.is_empty(), "%d pieces in a true World: three offers that fit, every gate has a road (climb 1, 2, floating), owned land untouched, previews change nothing and come true, the saved run is the same land: %d faults" % [all.pieces, faults.size()])
	print("     %d of %d roads are the very road the world finds from milestone to milestone, longest %d steps; %d stone kings, %d waterfalls" % [all.same, all.roads, longest, all.kings, all.falls])
	print("     when land is added, %d of %d hexagons of the old road are left with Grow.way(), %d if the world looks for the whole way at once" % [all.left, all.old, all.left_whole]); ok(all.left * 200 < all.old, "roads stay where they are")
	ok(three.count(0) == 0, "places for towers of three hexagons beside the new road: least %d, middle %d; pieces with less than two: %d" % [three[0], three[three.size() / 2], three.filter(func(n): return n < 2).size()]); ok(all.nowork == 0, "workers reach %d of %d such places, %d of them only by climbing over cliffs (as game.gd lets them)" % [all.work, all.work + all.nowork, all.climb])
func told_(runs: int) -> void:
	var kept := []; kept.resize(runs); var task := WorkerThreadPool.add_group_task(func(i): kept[i] = told(1700 + i), runs, 4); WorkerThreadPool.wait_for_group_task_completion(task)
	var faults := []; var all := {"cards": 0, "falls": 0, "gates": 0, "rock": 0, "both2": 0, "both3": 0, "cells": 0}; var stone := []; var short := 99
	for r: Dictionary in kept: short = mini(short, r.short); faults.append_array(r.bad); stone.append_array(r.stone); for k in all: all[k] += r[k]
	for f in faults.slice(0, 12): print("     ", f)
	stone.sort(); ok(faults.is_empty(), "%d cards keep their word: water falls three levels or more at all %d falls, all %d gates look at free ground, stairs go up and passes down, wonders stand once, the ground of %d hexagons and the rock for mines (%d to %d faces) are what the world says: %d faults" % [all.cards, all.falls, all.gates, all.cells, stone[0], stone[-1], faults.size()])
	ok(short >= 4, "every new enemy gate stands at the far end of its land, %d steps or more from the old one" % short)
	ok(all.both2 * 10 >= all.rock * 9 and all.both3 == all.rock, "a tower on the rock reaches both roads: %d of %d with range 2, %d with range 3" % [all.both2, all.rock, all.both3])
