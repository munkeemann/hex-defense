extends SceneTree
## High fords are water by every rule, and nobody digs in water; lilies stay on the lake, the fortress wall on its rock, whatever is dug: tools/ford.sh
var bad := 0
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", what)
## A valley with this card in it, laid at the first place where good() likes the piece: [run, world, piece].
func valley(card: String, good: Callable) -> Array:
	for s in range(1, 60):
		for before: Array in [[], ["The Stair"], ["Long Meadow"]]:
			var g := Grow.new(s); var fits := true
			for c: String in before: var l := g.places(c); fits = fits and not l.is_empty(); if l: g.add(c, l[0][0], l[0][1], l[0][2])
			if not fits: continue
			for q: Array in g.places(card):
				var t := g.clone(); var p := t.add(card, q[0], q[1], q[2])
				if p == null or not good.call(p): continue
				var r := Run.new(); var w := r.open(null, {"seed": s, "grow": t.save()}); if w: print("     %s: seed %d, %s" % [card, s, t.log]); return [r, w, r.pieces[-1]]
	return []
## Stands in for a batch: without a window nobody can ask a batch where its things lie.
class Pen:
	var at: Transform3D
	func set_instance_transform(_i: int, t: Transform3D) -> void: at = t
func dig(b: Board, w: World, o: Wonders, v: Vector2i, by: int) -> void:
	w.set_level(v, w.h[v] + by); b.shift(v, func(_end): o.ride(v)); await create_timer(0.7).timeout; await process_frame; o.built(w)
func _initialize() -> void:
	ford.call_deferred()
func ford() -> void:
	var a := valley("Ford of the Islands", func(p): return p.extra.brook.any(func(v): return p.land.h[v] > 0))
	ok(not a.is_empty(), "there is a valley with a high ford"); if a.is_empty(): quit(1); return
	var r: Run = a[0]; var w: World = a[1]; var p: Grow.Piece = a[2]; var on := {}; for s in w.land.spawn: for v in w.path(s, w.land.gate): on[v] = true
	var high: Array = p.extra.brook.filter(func(v): return w.h[v] > 0); var free: Array = high.filter(func(v): return not on.has(v) and w.taken(v) == "")
	ok(high.all(func(v): return w.wades(v)) and free.size() > 3 and free.all(func(v): return w.why_here("archer", v) == World.WET and w.why_here("mine", v) == World.WET), "%d hexagons of high ford, none is ground for a building" % high.size())
	var g: Node3D = load("res://scripts/game.gd").new(); g.w = w; g.run = r; var v: Vector2i = free[0]; for u: Vector2i in free: if range(6).all(func(d): return w.h.get(Hex.next(u, d), -9) >= w.h[u]) and range(6).any(func(d): return w.brook.has(Hex.next(u, d))): v = u; break
	ok(g.still_stands("archer", v, 0, []), "an archer who stood there in a kept run stays"); ok(w.why_here("archer", v) == World.WET, "a new one may not")
	# oil: from right above it
	var wall := v; for d in 6: var u := Hex.next(v, d); if w.h.has(u) and not w.brook.has(u): wall = u
	var h0: int = w.h[v]; var was: int = w.h[wall]; w.set_level(wall, h0 + 3); var one: Array[Vector2i] = [wall]; var look: Vector2 = (Hex.centre(v) - Hex.centre(wall)).normalized()
	ok(not w.below(one, 1, look, 60, 2).has(v), "oil does not run onto it"); w.brook.erase(v); ok(w.below(one, 1, look, 60, 2).has(v), "(onto dry land of that height it would)"); w.brook[v] = true; w.set_level(wall, was)
	# the picture of it
	var b := Grown.Ground.new(); root.add_child(b); b.setup(w); var paths: Array[Array] = []; b.road = paths; var x := {}; for q in r.pieces: Grown.note(x, q)
	var sc := Grown.new(); sc.extra = x; root.add_child(sc); sc.setup(b); r.settle(w); var o := Wonders.new(); root.add_child(o); o.setup(b); o.take_all(r.pieces)
	ok(b.wet.get(v) == h0 and b.soaked(v), "it is drawn as water at height %d" % h0)
	ok(g.why_not_dig("raise", v) == World.WATER and g.why_not_dig("lower", v) == World.WATER, "and it stays one: %s" % World.WATER)
	# (a run from before water was fixed may still have one that was raised, so all of this has to be drawn)
	await dig(b, w, o, v, 1); ok(not w.wades(v) and w.why_here("archer", v) in ["", World.STEEP], "raised it is ground for an archer"); ok(not b.wet.has(v) and not b.sunk.has(v) and not b.soaked(v) and not b.damp.has(v) and b.level(v) == h0 + 1, "and drawn as dry land")
	ok(g.why_not_dig("lower", v) == World.WATER, "such a one stays as it lies, too")
	b.w.land.h = w.land.h; sc._start(null, Callable()); sc._work(sc.job); ok(not sc.job.draft.wet.has(v), "after loading, and when land comes, it is dry still"); sc.job.draft.over_with(); sc.job = {}
	await dig(b, w, o, v, -1); ok(w.wades(v) and b.wet.get(v) == h0 and b.soaked(v) and b.damp.has(v), "lowered again it is the ford it was (%s)" % [[w.h[v], w.land.h[v], w.brook.has(v), b.wet.get(v), b.damp.has(v)]])
	await dig(b, w, o, v, -1); ok(w.wades(v) and b.wet.get(v, -1) == (h0 - 1 if h0 > 0 else -1) and b.soaked(v), "deeper still water")
	g.free(); o.free(); sc.free(); b.free(); await process_frame; await lake()
func lake() -> void:
	var a := valley("Crescent Lake", func(p): return p.land.h.values().count(-2) > 6); ok(not a.is_empty(), "there is a valley with the low Crescent Lake"); if a.is_empty(): done(); return
	var w: World = a[1]; var b := Board.new(); root.add_child(b); var none: Array[Array] = []; b.road = none; b.setup(w); var o := Wonders.new(); root.add_child(o); o.setup(b); o.take_all(a[0].pieces)
	var pads: Array = o.afloat.keys().filter(func(v): return w.taken(v) == "" and w.h[v] == -2 and not o.hidden.has(v)); ok(pads.size() > 0, "%d hexagons with lily pads, %d of them in deep water" % [o.afloat.size(), pads.size()]); if pads.is_empty(): done(); return
	var v: Vector2i = pads[0]; var pen := Pen.new(); o.stands[v][0][0] = pen; o.ride(v); var y := pen.at.origin.y
	await dig(b, w, o, v, 1); ok(is_equal_approx(pen.at.origin.y, y) and pen.at.basis.x.length() > 0.5, "the lake bed raised by one: they stay on the water")
	await dig(b, w, o, v, 1); ok(w.h[v] == 0 and pen.at.basis.x.length() < 0.01, "filled: they are gone")
	await dig(b, w, o, v, -1); ok(is_equal_approx(pen.at.origin.y, y) and pen.at.basis.x.length() > 0.5, "dug again: they are back on the water")
	o.free(); b.free(); await process_frame; await fortress()
func fortress() -> void:
	var a := valley("Fortress Rock", func(_p): return true); ok(not a.is_empty(), "there is a Fortress Rock"); if a.is_empty(): done(); return
	var w: World = a[1]; var b := Board.new(); root.add_child(b); var none: Array[Array] = []; b.road = none; b.setup(w); var o := Wonders.new(); root.add_child(o); o.setup(b); o.take_all(a[0].pieces)
	var l: Array = o.along.keys().filter(func(v): return w.taken(v) == "" and w.feat.get(v, "") == ""); ok(l.size() > 3, "its wall stands on %d hexagons, %d of them can be dug" % [o.along.size(), l.size()]); if l.is_empty(): done(); return
	var v: Vector2i = l[0]; var pen := Pen.new(); o.along[v][0][0] = pen; o.ride(v); var d := pen.at.origin.y - b.y_of(v)
	for by in [-1, 1, 1, -1]: await dig(b, w, o, v, by); ok(absf(pen.at.origin.y - b.y_of(v) - d) < 0.001, "its rock dug by %d: the wall stands on it" % by)
	w.occ[v] = v; o.built(w); ok(absf(pen.at.origin.y - b.y_of(v) - d) < 0.001, "a tower there leaves the wall standing"); w.occ.erase(v); done()
func done() -> void: print("FORD failures: ", bad); quit(mini(bad, 1))
