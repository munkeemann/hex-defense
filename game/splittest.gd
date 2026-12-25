extends "res://scripts/smoke.gd"
## Roads that part and join again: tools/splittest.sh. By the rules alone (--bot --splittest), or in the real game with real keys and clicks (--run --splittest --part=look). The land helper's own splits are used where a piece has some; elsewhere this test puts one in by hand, wherever a piece already has two really different ways round something.
func arg(n: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % n): return a.get_slice("=", 1)
	return d
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = g.quiet
	match arg("part", "small"):
		"small": small()
		"find": found()
		"play": play()
		"look": await look()
	print("SPLITS ", arg("part", "small"), " failures: ", bad); get_tree().quit(mini(bad, 1))

# ------------------------------------------------------------------ two ways put in by hand
## A piece of land whose road can go round something: the first place on its road where a second way leads past, at least so many steps away from the first and not much longer. {} if there is none.
static func round_something(w: World, road: Array, longest := 26) -> Dictionary:
	var best := {}; var most := 0.0
	for a in range(1, road.size() - 7):
		for b in range(a + 6, mini(road.size() - 1, a + longest), 2):
			var one := w.path(road[a], road[b]); if one.size() < 6 or one.size() > longest + 4: continue
			var m: Vector2i = one[one.size() / 2]; var shut: Array[Vector2i] = []
			for q in Hex.near(m.x & 1, 2): var u: Vector2i = m + q[1]; if w.h.has(u) and not w.blocked(u) and Hex.dist(u, road[a]) > 1 and Hex.dist(u, road[b]) > 1: shut.append(u)
			if not m in shut: continue
			var two: Array[Vector2i] = w.what_if(shut, 0, w._search.bind(road[a], road[b], 2, false)); if two.is_empty() or two.size() > one.size() * 1.9: continue
			var m2: Vector2i = two[two.size() / 2]; var walk := w.path(m, m2).size() - 1; if walk < 6 or walk < Hex.dist(m, m2) * 1.35: continue          # nothing lies between them: only a bend in the open field
			var own := two.filter(func(v): return not v in one).size(); var s := walk + own * 0.5 - absf(two.size() - one.size()) * 0.3
			if s > most: most = s; best = {"from": road[a], "to": road[b], "ways": [[one[one.size() / 3], m, one[one.size() * 2 / 3]], [two[two.size() / 3], m2, two[two.size() * 2 / 3]]]}
	return best
## Gives every piece of a run that has no split of its own one by hand, if its land allows it. How many roads part now?
static func put_in(run_: Run, w: World) -> int:
	var n := 0
	for p in run_.pieces:
		if p.splits.is_empty(): for m in p.gates:
			var q := round_something(w, Array(run_.grow.gates[m].tail[0]).map(Grow.cell_of)); if q: p.splits.assign([q]); break
		n += p.splits.size()
	run_.settle(w); return n
func begin(seed_: int) -> void:
	g.towers.clear(); g.works.clear(); g.foes.clear(); g.run = Run.new(); g.w = g.run.open(g, {"seed": seed_}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD
func grow_(n: int, r: RandomNumberGenerator) -> void:
	g.hud.dealt = 0
	for i in n: var off: Array = Array(g.run.grow.offers()); var c: String = off[r.randi() % off.size()]; var l: Array = g.run.grow.places(c); var a: Array = l[r.randi() % l.size()]; g.day += 2; g.take_land(c, a[0], a[1], a[2])
func found() -> void:
	var all := 0; var land := {}
	for sd in range(int(arg("seed", "1")), int(arg("seed", "1")) + int(arg("runs", "6"))):
		var r := RandomNumberGenerator.new(); r.seed = sd; begin(sd); grow_(5, r); var t := Time.get_ticks_msec(); var n := put_in(g.run, g.w); all += n
		var used := []; for c in g.run.courses: for s in c: used.append_array(s[2])
		for p in g.run.pieces: for q_ in p.splits:
			var q: Dictionary = q_.get("near", q_); if not q in used: ok(false, "seed %d %s: nobody parts at %s -> %s; its road passes %s" % [sd, p.card, q.from, q.to, p.gates.map(func(m): var r_ := Array(g.run.grow.gates[m].tail[0]).map(Grow.cell_of); return [r_.size(), r_.map(func(v): return Hex.dist(v, q.from)).min(), r_.map(func(v): return Hex.dist(v, q.to)).min()])]); continue
			if Run.other_way(g.w, q).is_empty(): ok(false, "seed %d %s: only one way from %s to %s (across them %s)" % [sd, p.card, q.from, q.to, q.cut.map(func(c): return c.size())]); continue
			land[p.card if p.card else g.run.grow.home] = land.get(p.card if p.card else g.run.grow.home, 0) + 1; var a: Array = g.w.path(q.from, q.to); var b: Array = Run.other_way(g.w, q); print("  seed %d %-20s %s -> %s%s: %d and %d steps, across them %d and %d hexagons" % [sd, p.card if p.card else g.run.grow.home, q.from, q.to, " (moved onto their road)" if q_.has("near") else "", a.size() - 1, b.size() - 1, q.cut[0].size() if q.has("cut") else -1, q.cut[1].size() if q.has("cut") else -1])
		print("  seed ", sd, ": ", n, " in ", Time.get_ticks_msec() - t, " ms")
	print(all, " ", land)

# ------------------------------------------------------------------ a little land by hand: a rock in the middle, a short way left of it and a longer one to the right
func ring() -> World:
	var rows := []; var rocks := []; for y in 15: var r := []; r.resize(11); r.fill(0); rows.append(r)
	for y in range(3, 11): for x in range(3, 7): rocks.append(Vector2i(x, y))
	var s := GDScript.new(); var c := {"ROWS": rows, "ROCKS": rocks, "CASTLE": Vector2i(-50, -50), "DOOR": Vector2i(-49, -50), "GATE": Vector2i(4, 14), "MARSHAL": Vector2i(-60, -60), "SPAWN": [Vector2i(4, 0)]}
	s.source_code = "\n".join(c.keys().map(func(k): return "const %s := %s" % [k, var_to_str(c[k])])); s.reload(); return World.new(Land.from(s))
func small() -> void:
	var w := ring(); var q := {"from": Vector2i(4, 1), "to": Vector2i(4, 12), "ways": [[Vector2i(8, 4), Vector2i(8, 7), Vector2i(8, 9)], [Vector2i(1, 5), Vector2i(1, 8)]]}; q.cut = Run.cuts(w, q); var a: Vector2i = w.land.spawn[0]; var course := [[a, w.land.gate, [q]]]
	var left := func(p: Array) -> bool: return p.any(func(v): return v.x < 3 and v.y in [5, 6, 7, 8])
	var right := func(p: Array) -> bool: return p.any(func(v): return v.x > 6 and v.y in [5, 6, 7, 8])
	ok(q.cut[0].keys().all(func(v): return v.x > 6) and q.cut[1].keys().all(func(v): return v.x < 3), "across each way: %s and %s" % q.cut.map(func(c): return c.keys()))
	var quick := Run.walk(w, course).duplicate(); var far := Run.walk(w, course, 1, false, 1).duplicate(); ok(left.call(quick) and not right.call(quick) and right.call(far) and not left.call(far), "the quickest goes left (%d steps), the way round right (%d)" % [quick.size() - 1, far.size() - 1])
	ok(quick[0] == a and far[0] == a and quick[-1] == w.land.gate and far[-1] == w.land.gate and quick.slice(0, 2) == far.slice(0, 2) and whole(quick) and whole(far), "both begin and end together, step by step")
	ok(quick == Run.walk(w, [[a, w.land.gate, []]]) or quick.size() == Run.walk(w, [[a, w.land.gate, []]]).size(), "who takes the quickest walks as far as if it did not part")
	var shut: Array[Vector2i] = [Vector2i(0, 6), Vector2i(1, 6), Vector2i(2, 6)]; w.suppose(shut); ok(right.call(Run.walk(w, course)) and Run.walk(w, course) == Run.walk(w, course, 1, false, 1), "supposed that the left way is shut, all go right"); w.suppose(); ok(Run.walk(w, course) == quick and Run.walk(w, course, 1, false, 1) == far, "only while it is supposed")
	for v in shut: w.build([v] as Array[Vector2i]); var both := Run.walk(w, course) != Run.walk(w, course, 1, false, 1); ok(both == (v != shut[-1]), "a tower at %s: %s" % [v, "still two ways" if both else "one way left"])
	var last: Array[Vector2i] = [Vector2i(7, 6), Vector2i(8, 6), Vector2i(9, 6), Vector2i(10, 6)]; ok(not w.open_if(last) and w.open_if(last.slice(1)), "the last way cannot be shut, but made narrow"); w.clear(shut); ok(Run.walk(w, course) == quick, "taken down, the left way is open again")
	w.build(last); ok(Run.walk(w, course, 1, false, 1) == Run.walk(w, course) and left.call(quick), "the right way shut: all go left"); ok(not w.open_if(shut), "and now that one must stay open"); w.clear(last)
	for v in shut: w.set_level(v, 1)
	ok(left.call(Run.walk(w, course)) or left.call(Run.walk(w, course, 1, false, 1)), "a low bank does not stop anybody"); for v in shut: w.set_level(v, 2)
	ok(not left.call(Run.walk(w, course)) and not left.call(Run.walk(w, course, 1, false, 1)), "a high one does"); w.build(last.slice(1)); ok(left.call(Run.walk(w, course, 2)) or Run.walk(w, course, 2).size() > 2, "but not those who climb"); w.clear(last.slice(1)); w.suppose([shut[1]] as Array[Vector2i], -1); ok(left.call(Run.walk(w, course)) or left.call(Run.walk(w, course, 1, false, 1)), "one hexagon of it lower and the way is open again"); w.suppose()
	for v in shut: w.set_level(v, 0)
	# the quick answer against the slow one, with towers thrown in at random
	var r := RandomNumberGenerator.new(); r.seed = 7; var wrong := []; var n := 0; var closed := 0
	for k in 400:
		w = ring(); var put: Array[Vector2i] = []
		for i in r.randi_range(1, 12): var v := Vector2i([0, 1, 2, 7, 8, 9, 10][r.randi() % 7], r.randi_range(5, 7)); if not w.blocked(v) and v != q.from and v != q.to: w.build([v] as Array[Vector2i]); put.append(v)
		if w.path(a, w.land.gate).is_empty(): continue
		var open := []
		for side in 2:
			var x := ring(); for v in put: x.build([v] as Array[Vector2i])
			for v: Vector2i in x.h.keys(): if (v.x < 3 if side == 0 else v.x > 6) and v.y in range(3, 11) and not x.blocked(v): x.build([v] as Array[Vector2i])
			open.append(not x.path(q.from, q.to).is_empty())
		var one := Run.walk(w, course); var two := Run.walk(w, course, 1, false, 1); n += 1; closed += int(not (open[0] and open[1])); if (one != two) != (open[0] and open[1]) or not whole(one) or not whole(two) or one.any(func(v): return w.blocked(v)) or two.any(func(v): return w.blocked(v)): wrong.append([put, open, one, two])
	ok(wrong.is_empty() and closed > 20 and n - closed > 20, "%d lands with towers thrown in, one way shut in %d: %d wrong %s" % [n, closed, wrong.size(), wrong.slice(0, 1)])
	# only the last matches are kept, and a line goes to the end of its own
	var at := "user://matches_splits_old"; for i in Diary.KEEP + 5: Diary._write(at.path_join("%03d.jsonl" % i), ["a"] as PackedStringArray)
	Diary._write(at.path_join("%03d.jsonl" % (Diary.KEEP + 4)), ["b", "c"] as PackedStringArray); var left_ := Array(DirAccess.get_files_at(at)); left_.sort(); ok(left_.size() == Diary.KEEP and left_[0] == "005.jsonl" and FileAccess.get_file_as_string(at.path_join(left_[-1])) == "a\nb\nc\n", "%d matches are kept, from %s on; the last has its three lines" % [left_.size(), left_[0]])
	for n_ in left_: DirAccess.remove_absolute(ProjectSettings.globalize_path(at.path_join(n_)))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(at))
static func whole(p: Array) -> bool:
	for i in range(1, p.size()): if Hex.dist(p[i], p[i - 1]) != 1: return false
	return p.size() > 1

# ------------------------------------------------------------------ real land, whole nights
const FREE := {"gold": 99999, "wood": 99999, "stone": 99999, "mana": 99999}
## A run with roads that part: the first seeds from --seed on where at least so many do.
func parting(least: int) -> int:
	for sd in range(int(arg("seed", "1")), int(arg("seed", "1")) + 60):
		var r := RandomNumberGenerator.new(); r.seed = sd; begin(sd); grow_(int(arg("land", "3")), r); var n := put_in(g.run, g.w)
		if range(g.w.land.spawn.size()).filter(func(i): return g.run.parts(i) and g.way(i) != g.way(i, 1, false, 1)).size() >= least: g.begin_day(false); print("     seed %d: %d roads part in %d pieces of land, %d gates, %d hexagons" % [sd, n, g.run.pieces.size(), g.w.land.spawn.size(), g.w.h.size()]); return sd
	return -1
func play() -> void:
	var sd := parting(1); ok(sd > 0, "a valley where the road parts"); if sd < 0: return
	var gate: int = range(g.w.land.spawn.size()).filter(func(i): return g.run.parts(i) and g.way(i) != g.way(i, 1, false, 1))[0]; var one: Array = g.way(gate); var two: Array = g.way(gate, 1, false, 1); print("     gate %d: %d steps, the long way round %d; %d hexagons of its own" % [gate + 1, one.size() - 1, two.size() - 1, two.filter(func(v): return not v in one).size()])
	ok(whole(one) and whole(two) and one[0] == two[0] and one[-1] == g.w.land.gate and two[-1] == g.w.land.gate, "both lead from the gate to the castle"); ok(g.roads().size() == g.w.land.spawn.size() + 1 + range(g.w.land.spawn.size()).filter(func(i): return g.way(i) != g.way(i, 1, false, 1)).size(), "both are paved"); ok(g.lanes(g.w) == g.roads(), "and so are they where the land is drawn on a thread")
	# who takes which
	ok(g.sides("goblin", gate) == [0] and g.sides("lich", gate) == [0] and g.sides("troll", gate, "boss") == [0] and g.sides("wolf_rider", gate) == [1] and g.sides("orc", gate) == [0, 1] and g.sides("troll", gate) == [0, 1], "goblins, liches and kings take the quickest, wolf riders ride round, orcs and trolls share themselves out")
	g.day = 7; g.run.past.assign(["horde", "column", "waves", "hunt", "trickle", "boss", "column"]); var odd := {}; var t := Time.get_ticks_usec(); var q: Array = g.run.muster(8); print("     night 8 mustered in %.1f ms: %d enemies" % [(Time.get_ticks_usec() - t) / 1000.0, q.size()])
	for x in q: if x[2] == gate: var k: String = x[1] + (" round" if x[6] else ""); odd[k] = odd.get(k, 0) + 1
	ok(not odd.has("goblin round") and not odd.has("wolf_rider") and absi(odd.get("orc", 0) - odd.get("orc round", 0)) <= 1, "so many of each by gate %d: %s" % [gate + 1, odd])
	await_castle(q)
	# shutting one way, never the last
	g.day = 1; g.res = FREE.duplicate(); g.workers = 9999; var cut: Array = []; for c in g.run.courses[gate]: for s in c[2]: cut.append(s)
	var x: Dictionary = cut.filter(func(s): return Run.other_way(g.w, s).size() > 0)[0]; var side := 0 if g.w.path(x.from, x.to).any(func(v): return x.cut[0].has(v)) else 1; var n := 0; var no := {}
	for v in x.cut[1 - side]:
		var y: String = g.why_not("archer", v); if y == "": n += int(g.use("archer", v))
		else: no[y] = no.get(y, 0) + 1
	for v in x.cut[1 - side]: for i in 4: if Run.other_way(g.w, x).size() > 0 and g.why_not("raise", v) == "": g.use("raise", v)
	ok(Run.other_way(g.w, x).is_empty(), "%d towers across one way shut it %s" % [n, no]); 
	if cut.size() == 1: ok(g.way(gate, 1, false, 1) == g.way(gate), "then all take the other one")
	ok(g.marks.routes.filter(func(r): return r[0][0] == one[0]).size() >= 1, "the arrows show it at once")
	var sealed := 0; var gone := 0; var alone: Array = g.way(gate)
	for v in x.cut[side]:
		var y: String = g.why_not("archer", v); if y == "": g.use("archer", v)
		elif y.begins_with("That would seal"): sealed += 1
	for v in x.cut[side]: for i in 3: if g.why_not("raise", v) == "": g.use("raise", v)
	for i in g.w.land.spawn.size(): gone += int(g.way(i).is_empty() or not whole(g.way(i)))
	ok(gone == 0, "the last way stays open whatever one builds: %d places were refused" % sealed)
	print("PLAYED seed ", sd)
## Everybody of a night walks, nobody shoots: when does each of them come to the castle, and when was he expected?
func await_castle(q: Array) -> void:
	var worst := 0.0; var lens := {}; var p: Dictionary = g.run.plan(8); var first := INF; var last := 0.0; var most := 0.0
	for x in q:
		var d: Dictionary = Data.FOES[x[1]]; var road: Array = g.way(x[2], d.climb, d.get("float", false), x[6]); var h: PackedFloat32Array = g.run.haste[[x[1], x[2], x[6]]]; if h.size() != road.size(): ok(false, "a pace for every step")
		var t: float = x[0]; for i in road.size(): t += 1.732 / (d.speed * h[i])
		first = minf(first, t); last = maxf(last, t); most = maxf(most, x[0]); lens[x[6]] = road.size()
	ok(first > 0.0 and last - first < p.window * 1.35 + 8.0 and last < Data.RUN.longest + 25.0, "they reach the castle within %.0f seconds of each other (planned %.0f), the last after %.0f, whichever way they take" % [last - first, p.window, last]); ok(q[0][0] >= -0.01, "nobody starts before the horn: %.2f" % q[0][0])

# ------------------------------------------------------------------ the real game: arrows, faces, what the hand sees, and the log of the match
## All arrows in slow words, one after the other and also those outside the picture: [place and turn, colour, how wild the ground is]. Marks hands them over as one list of numbers.
func slow_arrows() -> Array:
	var m: Marks = g.marks; var show := range(m.routes.size()); var p: Dictionary = m.plans[show]; var eye := clampf(m.far() * 0.873, 0.9, 1.7) * 1.55; var gap: float = (1.44 if p.hues < 2 else 1.02 * p.hues) * (1.0 if eye < 1.78 else (1.2 if eye < 2.3 else 1.4)); var tight := gap / maxf(1.0, roundf(gap / (0.84 * eye))); var o := []
	for a: Array in p.rows:
		var r: Array = m.routes[a[0]]; var full: float = (r[0].size() - 1.6) * 1.732
		for run_: Array in a[2]:
			var from := maxf(run_[0], 0.9); var first: float = from + fposmod(m.dist + gap * a[1] / p.hues - run_[2] - from, gap) - gap
			for k in 999:
				var at := first + tight * k; if at >= minf(run_[1], full): break
				if at < from: continue
				var t := at / Marks.STEP; var q := m.spot(a[0], int(t)); if absf(fposmod(at - first + 0.01, gap) - 0.01) >= 0.02 and p.crowd[q[2]] > 1: continue
				var here: Transform3D = q[0][(int(t) + 7) % 14]; var next: Transform3D = m.spot(a[0], int(t) + 1)[0][(int(t) + 8) % 14]; var big := eye * (1.0 if q[1] else 1.28)
				o.append([Transform3D(here.basis.scaled_local(Vector3(big, 1, big)), here.origin.lerp(next.origin, t - int(t))), Color(Marks.hue(r[1]), r[1].a * clampf(minf(at - 0.9, full - at) * 1.2, 0, 1)), 0.0 if q[1] else 1.0])
	return o
func arrows_true(where: String) -> void:
	var m: Marks = g.marks; m._process(0.0); var l := slow_arrows(); var n := m.arrows.multimesh.visible_instance_count; var i := 0; var lost := 0
	for a: Array in l:
		var b := m.nums.slice(i * 20, i * 20 + 20) if i < n else PackedFloat32Array(); var t: Transform3D = a[0]
		if b and Transform3D(Vector3(b[0], b[4], b[8]), Vector3(b[1], b[5], b[9]), Vector3(b[2], b[6], b[10]), Vector3(b[3], b[7], b[11])).is_equal_approx(t) and Color(b[12], b[13], b[14], b[15]).is_equal_approx(a[1]) and b[16] == a[2]: i += 1
		elif g.cam.is_position_in_frustum(t.origin): lost += 1
	ok(i == n and lost == 0 and n > 0, "%s: %d of %d arrows are drawn, each where the slow words have it%s" % [where, n, l.size(), "" if lost == 0 else ", but %d are missing in the picture" % lost])
func hues_of(k: String) -> int: return g.hud.faces[k].hues.size() if g.hud.faces.has(k) else 0
func look() -> void:
	await wait(0.4); var n := put_in(g.run, g.w); var luck := RandomNumberGenerator.new(); luck.seed = int(arg("seed", "1"))
	for i in 4:          # a valley that does not part yet grows until it does
		if g.way(0) != g.way(0, 1, false, 1): break
		g.state = g.LAND; grow_(1, luck); await wait(1.0); var bare_ := []; for r_ in g.roads(): bare_.append_array(r_.filter(func(v): return not g.board.on_road(v)))
		ok(bare_.is_empty(), "%s was added: the game itself paved %d roads%s" % [g.run.pieces[-1].card, g.roads().size(), "" if bare_.is_empty() else ", but not at %s" % [bare_]]); n = put_in(g.run, g.w); g.begin_day(false); await wait(0.5)
	if g.way(0) == g.way(0, 1, false, 1): ok(false, "no road from the first gate parts in this valley: take another --seed"); return
	ok(n > 0 and g.state == g.BUILD, "a run whose road parts %d times" % n); g.board.road = g.roads(); g.board.paving(); g.show_routes(); g.hud.foes_panel(); await wait(0.2)
	var one: Array = g.way(0); var two: Array = g.way(0, 1, false, 1); var own: Array = two.filter(func(v): return not v in one); ok(own.size() > 2, "%d steps, the long way round %d" % [one.size() - 1, two.size() - 1]); ok(own.all(func(v): return g.board.on_road(v)), "both ways are paved")
	ok(g.marks.routes.any(func(r): return r[0] == two), "both have arrows: %d roads shown for %s" % [g.marks.routes.size(), g.count()]); var p: Dictionary = g.marks.plans.values()[0]; var drawn := {}; for r in p.rows: for x in r[2]: for i in range(roundi(x[0] / 1.732 + 0.5), roundi(x[1] / 1.732 - 0.5) + 1): var k := [r[1], g.marks.routes[r[0]][0][i]]; drawn[k] = drawn.get(k, 0) + 1
	ok(drawn.values().max() == 1 and own.all(func(v): return range(p.hues).any(func(h): return drawn.has([h, v]))), "each colour once on every hexagon, on both ways"); ok(slow_arrows().size() > one.size() * 0.5, "%d arrows" % slow_arrows().size())
	var was_: Array = [g.want, g.want_zoom]; arrows_true("at home"); g.want_zoom = g.farthest(); g.want = g.w.pos(one[one.size() / 2]); g.aim_camera(1.0); g.aim_camera(1.0); arrows_true("from far away"); g.want = g.w.pos(own[own.size() / 2]); g.want_zoom = 16.0; g.aim_camera(1.0); g.aim_camera(1.0); arrows_true("close to where the road parts"); g.want = was_[0]; g.want_zoom = was_[1]
	var paths: Array = g.hud.paths_of("orc"); ok(paths.size() == 2 and hues_of("orc") >= 1, "the panel knows both ways of the orcs"); g.marks.only = paths; await wait(0.1); ok(g.marks.plans.size() >= 1 and g.marks.arrows.multimesh.visible_instance_count > 0, "and shows them alone"); g.marks.only = []
	await g.hud.say("orc", g.hud.tonight); ok(g.hud.tip_box.find_children("*", "Label", true, false).any(func(l): return l.text.contains("Road forks")), "and says so in words"); g.hud.unsay()
	# the hand over their road: no frame may take long, and the arrows show the other way
	g.res = FREE.duplicate(); g.workers = 40; g.hud.changed(); var q: Dictionary = {}; for c in g.run.courses[0]: for s in c[2]: if Run.other_way(g.w, s): q = s
	var side := 0 if g.w.path(q.from, q.to).any(func(v): return q.cut[0].has(v)) else 1; var over: Array = one + own + q.cut[side].keys(); g.set_process(false); g.marks.set_process(false)
	for id: String in ["archer", "mangonel", "raise"]:
		var times := []; var parts_ := {}; g.hold(id)
		for v: Vector2i in over:
			g.hover = v; var t := Time.get_ticks_usec(); g.why_not(id, v, g.side); parts_["asking whether it fits"] = maxi(parts_.get("asking whether it fits", 0), Time.get_ticks_usec() - t); t = Time.get_ticks_usec(); g.refresh_marks(g.HURRY); times.append(Time.get_ticks_usec() - t); parts_["first frame"] = maxi(parts_.get("first frame", 0), times[-1])
			var n_ := 0; while g.ahead and n_ < 400: n_ += 1; t = Time.get_ticks_usec(); g.look_ahead(t + g.HURRY); times.append(Time.get_ticks_usec() - t); parts_["next ones"] = maxi(parts_.get("next ones", 0), times[-1])
			t = Time.get_ticks_usec(); g.marks._process(0.016); parts_["arrows"] = maxi(parts_.get("arrows", 0), Time.get_ticks_usec() - t)
		var slow := 0          # and on the slowest computer, where every frame is over at once, it comes to an end too
		for v: Vector2i in over.slice(0, 12):
			g.hover = v; g.refresh_marks(1); var n_ := 0
			while g.ahead and n_ < 400: n_ += 1; g.look_ahead(1)
			slow = maxi(slow, n_)
		ok(slow <= 32 * g.routes_on(g.day).size() + 2, "%s: even if no frame has any time the arrows are there after %d frames" % [id, slow])
		times.sort(); g.hold(""); ok(times[times.size() * 9 / 10] < 5000, "%s in hand over their road, %d frames: half under %.1f ms, 9 of 10 under %.1f, the longest %.1f (in us: %s)" % [id, times.size(), times[times.size() / 2] / 1000.0, times[times.size() * 9 / 10] / 1000.0, times[-1] / 1000.0, parts_])
	g.set_process(true); g.marks.set_process(true)
	# real keys: turned, refused, built
	await tap(KEY_1); await tap(KEY_R); await tap(KEY_R); await click(g.w.land.gate); var free_: Array = g.w.h.keys().filter(func(v): return not v in one and not v in two and Hex.dist(v, g.w.land.gate) in range(3, 7) and g.why_not("archer", v) == ""); await click(free_[0]); ok(g.towers.has(free_[0]) or g.towers.size() == 1, "a tower stands"); await tap(KEY_ESCAPE)
	g.set_process(false); g.hold(""); g.pick(g.towers.keys()[0]); g.hover = one[3]; g.refresh_marks(); g.hover = one[4]; var stays: bool = g.ring_alone(); g.w._stale(); var dug: bool = g.ring_alone(); g.refresh_marks(); g.board.lift[one[4]] = 0.1; var moving: bool = g.ring_alone(); g.board.lift.erase(one[4]); var rested: bool = g.ring_alone(); g.day += 1; var later: bool = g.ring_alone(); g.day -= 1; g.pick(g.NOWHERE); g.set_process(true)
	ok(stays and rested and not (dug or moving or later or g.ring_alone()), "with a tower picked only the ring goes along with the hand, until the land, a dig or the day changes what it reaches")
	var put := 0; for v in q.cut[side]: if g.why_not("archer", v) == "": put += int(g.use("archer", v, 0))
	for v in q.cut[side]: for i in 4: if Run.other_way(g.w, q).size() > 0 and g.why_not("raise", v) == "": g.workers += 1; g.use("raise", v)
	ok(Run.other_way(g.w, q).is_empty(), "the quick way is really shut, not only made longer than the other one")
	await wait(0.5); for x in g.marks.routes: if x[0].any(func(v): return q.cut[side].has(v)): print("     an arrow still leads over the shut way: from %s, look %s, is now the way of %s" % [x[0][0], x[1], g.routes_on(g.day).filter(func(k): return g.way.callv(k) == x[0])])
	var left: Array = g.way(0); ok(not left.any(func(v): return q.cut[side].has(v)), "%d towers across the quick way: all go round now" % put); ok(g.marks.routes.filter(func(r): return r[0].any(func(v): return q.cut[side].has(v)) and not range(g.w.land.spawn.size()).any(func(i): return r[0] == g.way(i, 2))).is_empty(), "and no arrow leads through them, but of those who climb"); ok(g.hud.paths_of("orc").filter(func(p): return p[0] == left[0]).size() == (1 if g.way(0) == g.way(0, 1, false, 1) else 2), "the panel has as many ways for the orcs as are left: %d" % g.hud.paths_of("orc").size())
	# the night: both groups
	for t: Vector2i in g.towers.keys(): g.remove(t)
	var h: Dictionary = g.morning.h.duplicate(); for v in h: if g.w.h[v] != h[v]: g.w.set_level(v, h[v])
	g.day = 4; g.run.past.assign(["horde", "column", "waves", "hunt"]); g.begin_day(false); await wait(0.3); g.start_night(); var come := {}; for x in g.queue: var k := "gate %d %s%s" % [x[2] + 1, x[1], " round" if x[6] else ""]; come[k] = come.get(k, 0) + 1
	print("     tonight: ", come); await wait(0.3); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.set_process(false); var on_two := {}; var on_one := {}; var b := 0; one = g.way(0); two = g.way(0, 1, false, 1)
	var mid: Array = two.filter(func(v): return not v in one); ok(mid.size() > 2, "the long way round has hexagons of its own")
	for i in 20 * 90:
		g.step(0.05); for f: Foe in g.foes: if f.from == 0 and f.cell in mid: on_two[f.kind] = true
		for f: Foe in g.foes: if f.from == 0 and not f.cell in two: on_one[f.kind] = true
		b = maxi(b, g.bands().size()) if i % 20 == 0 else b
		if g.state != g.NIGHT: break
	print("     on the long way: %s, on the other: %s, up to %d groups" % [on_two.keys(), on_one.keys(), b]); ok(on_two.has("wolf_rider") == come.has("gate 1 wolf_rider round") and not on_two.has("goblin") and on_two.has("orc") and on_one.has("orc") and not on_one.has("wolf_rider"), "%s, goblins do not, orcs walk both ways" % ("wolf riders ride round" if on_two.has("wolf_rider") else "no wolf riders came tonight")); g.set_process(true)
	if g.state == g.NIGHT: g.queue.clear(); for f in g.foes: f.queue_free()
	g.foes.clear(); await wait(1.0); Run.forget()
	if Diary.me: var t := Time.get_ticks_usec(); Diary.no("a trial"); var a_ := Time.get_ticks_usec(); Diary.me._night(true) if Diary.me.before else Diary.me._day(); var b_ := Time.get_ticks_usec(); ok(a_ - t < 300 and b_ - a_ < 1500, "a line of the log costs %d us, one about a whole night or day %d us" % [a_ - t, b_ - a_]); await wait(0.3)
	if Diary.me: print("LOG ", ProjectSettings.globalize_path(Diary.folder().path_join(Diary.me.file)), "  ", Diary.me.lines.size(), " lines not written yet")
