extends "res://scripts/hitshow.gd"
## Neutral sites (Sites): where they stand, that no land and no road changes by them, and that each does what it says as long as it is held, and not a moment longer. tools/sites.sh
func go() -> void:
	g = get_parent(); await frames(3)
	land(range(1, 1 + int(arg("runs", "14")))); land(range(1, 7), Roads3.LEVEL); await rules()
	print("SITES failures: ", bad); get_tree().quit(mini(bad, 1))
static func arg(k: String, other: String) -> String:
	for a: String in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % k): return a.get_slice("=", 1)
	return other
## Whole runs grown twice, with sites and without.
func land(seeds: Array, level := "") -> void:
	var n := 0; var pieces := 0; var kinds := {}; var runs := []; var wrong := []; var rims := []; var none := 0; var fewer := 0
	for sd: int in seeds:
		var r := RandomNumberGenerator.new(); r.seed = sd; var a := Grow.begin({"seed": sd, "level": level}); a.sites = true; var b := Grow.begin({"seed": sd, "level": level}); var x := World.new(a.first.land); var y := World.new(b.first.land); var mine := []
		for k in 5:
			var off := a.offers(); if off != b.offers(): wrong.append("%d/%d other cards" % [sd, k])
			var c: String = off[r.randi() % 3]; var l := a.places(c); var q: Array = l[r.randi() % l.size()]; var seen := a.preview(c, q[0], q[1], q[2]); var a_before := a.clone(); var p := a.add(c, q[0], q[1], q[2]); var o := b.add(c, q[0], q[1], q[2]); pieces += 1
			if a.lev != b.lev or a.kind != b.kind or p.land.h != o.land.h or o.site: wrong.append("%d/%d other land" % [sd, k])
			if seen.site.get("cells") != p.site.get("cells"): wrong.append("%d/%d the card showed another site" % [sd, k])
			Grow.join(x, p); Grow.join(y, o); Sites.mark(x, p); if p.site.is_empty(): continue
			var says := a_before.describe(c, q[0], q[1], q[2]); a_before.sites = false; var bare := a_before.describe(c, q[0], q[1], q[2]); fewer += int(says.room3 < bare.room3 or says.room7 < bare.room7); if says.room3 > bare.room3 + 1: wrong.append("%d/%d more room with a site than without" % [sd, k])
			n += 1; mine.append(p.site.kind); kinds[p.site.kind] = kinds.get(p.site.kind, 0) + 1; var free := Sites.rim(p.site).keys().filter(func(v): return x.h.has(v) and x.why_here("archer", v) == ""); rims.append(free.size())
			if free.size() < 3: wrong.append("%d/%d %s: %d places beside it" % [sd, k, p.site.kind, free.size()])
		for m in a.mouths(): for climb in [1, 2]: if Grow.way(x, a.milestones(m), climb) != Grow.way(y, b.milestones(m), climb): wrong.append("%d: a road (climb %d) goes another way" % [sd, climb])
		if level: var live := a.mouths().map(func(m): return Grow.way(x, a.milestones(m))); if Roads3.stones(x, a.old_roads(), live) != Roads3.stones(y, b.old_roads(), live): wrong.append("%d: the stones of an old road go another way" % sd)
		var again := Grow.from(a.save()); if again.sited != a.sited: wrong.append("%d: other sites after loading" % sd)
		var old := a.save(); old.erase("sites"); if Grow.from(old).sited: wrong.append("%d: an old run has sites" % sd)
		if mine.is_empty(): none += 1
		runs.append(mine.size())
	rims.sort(); for w_ in wrong.slice(0, 8): print("     ", w_)
	ok(wrong.is_empty(), ("Three Roads: " if level else "") + "%d runs with and without sites: the same cards, land and roads; the same sites after loading, none in an old run" % seeds.size())
	ok(fewer * 3 > n, "the card counts the ground a site takes: fewer places on %d of %d" % [fewer, n])
	ok(n * 100 >= pieces * 35 and n * 100 <= pieces * 65 and none * 5 <= seeds.size(), "%d sites on %d pieces, each run %s: %s, %d to %d places beside one" % [n, pieces, runs, kinds, rims[0], rims[-1]])
## Every kind once, in one valley.
func rules() -> void:
	g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); g.quiet = true; g.fx.quiet = true
	var all: Array = Sites.KINDS.keys(); ok(Sites.held.is_empty() and Commanders.lent.is_empty(), "nothing is held at the beginning")
	for who: String in Commanders.ORDER:
		Commanders.now = who; g.commander = who; var got := all.map(func(k): return Sites.opens(k)).filter(func(t): return t != ""); ok(got.size() == 2 and got[0] != got[1] and not got.any(func(t): return t in Commanders.ALL[who].towers), "%s: the two sites open %s, none of them his own" % [who, got])
	Commanders.now = "marshal"; g.commander = "marshal"
	for k: String in all: one_kind(k)
	for k: String in all:
		for on in [[], [k]]: Sites.held.assign(on); var w_ := Sites.line(k); if w_.split(" ").size() > 6: ok(false, "%s: more than six words: %s" % [k, w_])
	Sites.held = []
## It is laid on free ground, a tower is built beside it with a real order and taken down again.
func one_kind(k: String) -> void:
	for p in g.run.pieces: p.site = {}
	Sites.look(g); g.state = g.BUILD; g.workers = 9; g.rank = 4; for x: String in Data.RES: g.res[x] = 5000
	var at := []; for v: Vector2i in g.w.h:
		if Hex.dist(v, g.w.land.castle) < 11 or g.w.h[v] > 3: continue
		var on := Hex.stand(Sites.KINDS[k].shape, v); if on.any(func(u): return g.w.why_here("archer", u) != "" or g.w.h[u] != g.w.h[v] or g.run.stops[0].has(u)) or not g.w.open_if(on): continue
		var by: Array = Sites.rim({"cells": on}).keys().filter(func(u): return g.w.why_here("archer", u) == "" and g.w.open_if([u] as Array[Vector2i])); if by.size() > 3: at = [on, by[0]]; break
	if at.is_empty(): ok(false, "%s: no ground for the test" % k); return
	var p: Grow.Piece = g.run.pieces[0]; p.site = {"kind": k, "cells": at[0]}; Sites.mark(g.w, p); var v: Vector2i = at[1]; var name_: String = Sites.KINDS[k].name
	var shut: bool = at[0].all(func(u): return g.w.blocked(u) and g.why_not("archer", u) != "" and g.why_not("raise", u) != "")
	var free: Variant = effect(k, v); var hint := Sites.hint(g, "archer", v, 0); var done: bool = g.use("archer", v); var held: bool = Sites.held == [k]; var now: Variant = effect(k, v)
	var saved: Dictionary = g.save(); g.restore(saved); g.state = g.BUILD; var kept: bool = Sites.held == [k] and effect(k, v) == now; g.remove(v); var after: Variant = effect(k, v)
	ok(shut and done and held and kept and Sites.held.is_empty() and hint != "" and free == after and free != now, "%s: nobody builds on it, a tower beside it claims it (%s), a kept day still holds it, and it goes with the tower: %s, %s, %s" % [name_, hint.strip_edges(), free, now, after])
	ok(now == {"garden": [25, 10], "armory": 49, "falcons": 140, "watch": false, "anvil": "volcano", "star": "dragon"}[k], "%s: %s" % [name_, Sites.says(k)])
## What a kind changes, measured in the game itself.
func effect(k: String, v: Vector2i) -> Variant:
	match k:
		"garden": var l: Array = Sites.gains(g); return l.map(func(q): return q[1])
		"armory", "falcons":
			var t: Tower = g.tower_at(v); var lone := t == null; if lone: t = Tower.new(); g.add_child(t); t.setup("archer", v, g.w, 0); t.aim_cells(g.w)
			var f := foe("ironclad" if k == "armory" else "harpy", v); g.strike(f, 100.0, t); var n := roundi(1000.0 - f.hp); f.queue_free(); g.foes.clear(); if lone: t.free()
			return n
		"watch":
			var far := v; for q: Array in Hex.near(v.x & 1, 5): var u: Vector2i = v + q[1]; if g.w.h.has(u) and Hex.dist(u, g.w.land.castle) > 6 and g.run.pieces[0].site.cells.any(func(c): return Hex.dist(c, u) == 5): far = u
			var f := foe("sneak", far); Traits.look(g); var h := f.hidden; f.queue_free(); g.foes.clear(); return h
	var l: Array = Commanders.towers().filter(func(id): return not id in Commanders.ALL.marshal.towers); return l[0] if l else ""
func foe(kind: String, v: Vector2i) -> Foe:
	var f := Foe.new(); g.add_child(f); var way: Array[Vector2i] = [v, v]; f.setup(kind, way, 1.0); f.hp = 1000.0; f.full = 1000.0; f.reels = true; f.place(g); g.foes.append(f); return f
