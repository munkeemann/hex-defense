extends "res://splittest.gd"
## Those who come by water (scripts/swim.gd): tools/water.sh. By the rules alone.
## --part=count: how often does water lead from their gates to the road before the castle?
var dice := RandomNumberGenerator.new()
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; process_mode = Node.PROCESS_MODE_ALWAYS; g.marks.process_mode = Node.PROCESS_MODE_DISABLED
	if arg("part", "") == "count": count(int(arg("seed", "1")), int(arg("runs", "30")))
	else: who_comes(); strikes(); gulped(); raft(); diver(); ford(); nights(); again(); dry()
	print("WATER failures: ", bad); get_tree().quit(mini(bad, 1))
func open(sd: int, l := "") -> void:
	dice.seed = sd; Run.level = l; g.run = Run.new(); for t: Node in g.towers.values() + g.foes: t.free()
	for x in g.shots: x.node.free()
	g.towers.clear(); g.works.clear(); g.foes.clear(); g.shots.clear(); g.w = g.run.open(g, {"seed": sd, "level": l}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.hud.dealt = 0; g.day = 0
## The land as it lies on this day, one new piece after the other, drawn at random.
func grow_to(day_: int) -> void:
	for n in range(g.day + 1, day_):
		if not g.run.grows(n): continue
		var off: Array = Array(g.run.grow.offers()); var at := []; var c := ""
		while off and at.is_empty(): c = off.pop_at(dice.randi() % off.size()); at = g.run.grow.places(c)
		if at: var a: Array = at[dice.randi() % at.size()]; g.day = n; g.take_land(c, a[0], a[1], a[2]); g.state = g.BUILD
	g.day = day_ - 1; while g.run.past.size() < g.day: g.run.past.append(g.run.plan(g.run.past.size() + 1).mood)
static func kinds(p: Dictionary) -> Array:
	var o := []; for q: Array in p.groups: if Data.FOES[q[1]].climb == Swim.SWIM and not q[1] in o: o.append(q[1])
	return o
## The first night of a run that brings this kind, its land grown so far: true if there is one.
func find_night(kind: String, l := "") -> bool:
	for sd in range(1, 9):
		open(sd, l)
		for n in range(4, 13):
			grow_to(n); if kind in kinds(g.run.plan(n)): return true
	return false
func strays(q: Dictionary) -> String:          # is this way in the water up to its shore, and then on land, step by step?
	if not whole(q.path): return "not step by step"
	for i in q.path.size():
		if i < q.shore and Swim.deep(g.w, q.path[i]) == 0: return "dry at step %d of %d" % [i, q.shore]
		if i > 0 and i < q.shore and Swim.surface(g.w, q.path[i]) > Swim.surface(g.w, q.path[i - 1]): return "upstream at step %d" % i
		if i >= q.shore and g.w.level_on(q.path, i) < -1: return "deep at step %d, ashore since %d" % [i, q.shore]
	return "" if q.path[-1] == g.w.land.gate and q.path.size() - 1 - q.shore >= Swim.LEFT - 1 and q.shore >= Swim.LEAST else "%d on water, %d on land" % [q.shore, q.path.size() - q.shore]

# ------------------------------------------------------------------ who comes on which night
func who_comes() -> void:
	for l: String in ["", Roads3.LEVEL]:
		var early := []; var two := []; var wrong := []; var come := {}; var none := 0; var share := []; var faces := 0
		for sd in range(1, 13):
			open(sd, l); var had := false
			for n in range(1, 13):
				grow_to(n); var p: Dictionary = g.run.plan(n); var k := kinds(p); if k.size() > 1: two.append([sd, n, k])
				if k.is_empty(): continue
				had = true; come[k[0]] = come.get(k[0], 0) + 1; if n < 4 or n in [6, 12]: early.append([sd, n])
				var all := 0.0; var wet := 0.0; var f := {}
				for q: Array in p.groups:
					var h: float = q[2] * Data.FOES[q[1]].hp; all += h; f[q[1]] = true; if q[1] != k[0]: continue
					wet += h * (Swim.CREW * Data.FOES.orc.hp / Data.FOES.orc_raft.hp if q[1] == "orc_raft" else 1.0); var way_ := Swim.find(g.w, g.way(q[4]), Swim.LEFT); if way_.is_empty() or strays(way_) != "": wrong.append([sd, n, q[4], strays(way_) if way_ else "no way"])
				share.append(wet / all); faces = maxi(faces, f.size())
			none += int(not had)
		var s := "three roads" if l else "growing valley"; share.sort()
		ok(early.is_empty(), "%s: never on the first three nights nor on a king's %s" % [s, early]); ok(two.is_empty() and faces <= 6, "%s: one kind a night, %d kinds at most in all %s" % [s, faces, two]); ok(wrong.is_empty(), "%s: every one of them has a way by water to the road, and land under his feet from there %s" % [s, wrong.slice(0, 3)])
		ok(come.size() == 3 and none <= 3, "%s: in 12 runs so many nights of each: %s, none at all in %d; they are %d%% to %d%% of the night" % [s, come, none, 100 * share[0], 100 * share[-1]])

# ------------------------------------------------------------------ who strikes them
func put(kind: String, i: int, hp := 200.0, gate := 0) -> Foe:
	var f := Foe.new(); g.add_child(f); f.setup(kind, Swim.way(g, gate), hp); f.from = gate; f.i = i; f.cell = f.path[i]; f.lane = 0.0; Swim.enters(g, f); f.frozen = 1e9; f.reels = true; f.place(g); g.foes.append(f); return f
func fight() -> void: g.queue = [[INF, "orc", 0]]; g.night_t = 0.0; g.state = g.NIGHT; g.castle_cd = 1e9; g.hp = 99999.0; Deeds.stand(g)
func clear() -> void:
	Drill.clear(g); for f: Foe in g.foes: f.free()
	for x in g.shots: x.node.free()
	for v in g.towers.keys(): g.w.clear(g.towers[v].foot); g.towers[v].free()
	g.foes.clear(); g.shots.clear(); g.towers.clear(); Blows.clear(g); g.walls.clear(); g.fallen.clear(); g.entered.clear()
func strikes() -> void:
	ok(find_night("newtling"), "a night with newtlings"); var gate: int = g.run.plan(g.day + 1).groups.filter(func(q): return q[1] == "newtling")[0][4]
	var ids: Array = Data.TOWERS.keys().filter(func(id): return Data.TOWERS[id].get("dmg", 0.0) > 0.0 and Data.TOWERS[id].kind != "summon" and not id in ["grudge_urn", "old_raven", "great_portcullis", "toll_house", "falling_wall", "locked_mausoleum", "gargoyle_ledge", "quill_fan", "roost_tree"]); var wrong := []; var no := []; var yes := []
	for id: String in ids:
		clear(); fight(); g.res = FREE.duplicate(); var spot: Vector2i = g.w.h.keys()[0]; for v: Vector2i in g.w.h: if g.w.why_here("archer", v) == "" and Hex.near(v.x & 1, 4).all(func(q): return g.w.h.has(v + q[1])): spot = v; break
		var t := Tower.new(); g.add_child(t); t.setup(id, spot, g.w)
		var f := put("newtling", 2, 1.0, gate); var may := Swim.reaches(t, f); if may != Swim.reaches_from(id): wrong.append(id)
		(yes if may else no).append(id); var was := f.hp; g.strike(f, 10.0, t, true); var got := was - f.hp; var want := 0.0 if not may else 15.0 if t.knows.has("water") else 5.0 if t.d.has("splash") else 10.0
		if may: want += t.bite() * f.full          # and its share of his health, which water does not change
		if absf(got - want) > 0.01 and not t.law.has("vs"): wrong.append([id, got, want])
		if Traits.may(t, f) != may: wrong.append([id, "aims"])
		t.free()
	ok(wrong.is_empty() and yes.size() > 8 and no.size() > 4, "what is shot or thrown strikes them in the water, half if it bursts: %s; blows and what lies on the road do not: %s %s" % [yes, no, wrong])
	for id in ["swinging_log", "giant_slingshot", "chain_carousel"]: ok(Traits.answers(id, "water") and Data.TOWERS[id].get("shared", false), "%s is good in the water, and everybody has it" % id)
	clear(); fight(); var f := put("newtling", 3, 1.0, gate); f.frozen = 0.0; var on := []; var secs := 0.0
	while f.wet and secs < 200.0: g.step(0.05); secs += 0.05; if f.wet and Swim.deep(g.w, f.cell) == 0: on.append(f.cell)
	ok(not f.wet and f.i == f.shore and on.is_empty(), "he swims %d hexagons, always in the water, and is ashore after %.0f s" % [f.shore - 3, secs]); ok(f.plain and Traits.may(null, f), "on land he is one like all others")

## The Gulper Serpent spits them out far back: who swims into the water again, who is ashore on the bank and no further.
func gulped() -> void:
	ok(find_night("newtling"), "a night with newtlings"); var gate: int = g.run.plan(g.day + 1).groups.filter(func(q): return q[1] == "newtling")[0][4]; clear(); fight(); var sh := Swim.shore(g, gate); var spot: Vector2i = g.w.h.keys()[0]
	for v: Vector2i in g.w.h: if g.w.why_here("archer", v) == "" and Hex.near(v.x & 1, 4).all(func(q): return g.w.h.has(v + q[1])): spot = v; break
	var t := Tower.new(); g.add_child(t); t.setup("gulper_serpent", spot, g.w); var f := put("newtling", sh - 1, 1.0, gate); t.deed.back(f); ok(f.wet and f.i == 3 and f.cell == f.path[3], "who swims is spat out into the water, step %d of %d" % [f.i, sh])
	f = put("newtling", sh + 4, 1.0, gate); t.deed.back(f); ok(not f.wet and f.i == sh and f.cell == f.path[sh], "who is ashore only to the bank, step %d" % f.i); t.free()

# ------------------------------------------------------------------ the raft and the troll
func raft() -> void:
	for l: String in ["", Roads3.LEVEL]:
		ok(find_night("orc_raft", l), "a night with rafts"); var gate: int = g.run.plan(g.day + 1).groups.filter(func(q): return q[1] == "orc_raft")[0][4]; var sh := Swim.shore(g, gate)
		clear(); fight(); g.total = 1; g.landed = 0; g.slain = 0; var f := put("orc_raft", sh - 1, 1.0, gate); f.frozen = 0.0; var secs := 0.0
		while g.foes.size() == 1 and secs < 9.0: g.step(0.05); secs += 0.05
		var orcs: Array = g.foes.filter(func(x): return x.kind == "orc"); ok(orcs.size() == Swim.CREW and g.foes.size() == Swim.CREW and g.total == Swim.CREW and orcs.all(func(x): return not x.wet and x.i == sh), "it lands: %d orcs on the road, %d in the night" % [orcs.size(), g.total])
		for k in 40: g.step(0.05)
		for x: Foe in g.foes: x.woes.erase("again"); Blows.shove(x, 6.0)
		for k in 30: g.step(0.05)
		ok(g.foes.size() == Swim.CREW and g.foes.all(func(x): return x.i >= sh), "thrown back they come to the bank, no further"); secs = 0.0; while g.foes and secs < 300.0: g.queue = [[INF, "orc", 0]]; g.step(0.05); secs += 0.05
		ok(g.foes.is_empty() and g.through == Swim.CREW, "and all %d walk on to the castle in %.0f s" % [g.through, secs]); g.through = 0
		clear(); fight(); g.total = 1; g.slain = 0; f = put("orc_raft", 2, 1.0, gate); f.hurt(1e9, g); g.step(0.05); ok(g.foes.is_empty() and g.slain == 1 and g.total == 1 and g.fallen.is_empty(), "sunk before it lands: nobody is left, and nobody can raise them")
func diver() -> void:
	ok(find_night("river_troll"), "a night with river trolls"); var gate: int = g.run.plan(g.day + 1).groups.filter(func(q): return q[1] == "river_troll")[0][4]; clear(); fight()
	var f := put("river_troll", 0, 1.0, gate); f.frozen = 0.0; var up := 0; var wrong := []; var secs := 0.0; var was := -1; var stood := []
	for k in 200: g.step(0.05)
	Blows.shove(f, 3.0); for k in 12: g.step(0.05); if f.under != (Swim.deep(g.w, f.cell) == 2): wrong.append("thrown back %d" % f.i)
	while f.wet and secs < 300.0:
		if f.i != was: was = f.i; up += int(not f.under); if f.under != (Swim.deep(g.w, f.cell) == 2) or f.hidden != f.under: wrong.append(f.i)
		if f.under: var hp := f.hp; g.strike(f, 50.0, null); if f.hp != hp: wrong.append("struck %d" % f.i)
		if f.frozen > 0.0:
			if stood.is_empty() or stood[-1][0] != f.i: stood.append([f.i, 0.0, f.under])
			stood[-1][1] += 0.05
		g.step(0.05); secs += 0.05
	ok(stood.size() == Swim.stands(g, gate).size() and stood.size() > 0 and stood.all(func(x): return x[1] >= Swim.STAND - 0.11 and x[1] < Swim.STAND + 0.11 and not x[2]), "he stands up for %.1f s at %d places, where a road is near" % [Swim.STAND, stood.size()])
	ok(wrong.is_empty() and up >= Swim.FORDS, "he dives where it is deep and comes up at %d shallow hexagons of %d; nobody strikes him in the deep %s" % [up, f.shore, wrong.slice(0, 3)]); ok(not f.hidden and not f.under and f.plain, "and climbs out before the castle, %d hexagons away" % int(f.progress()))

## Three towers of a kind beside the place where he stands up: half his health at least, from those that strike often. The log and the ballista strike once while he stands (4.8 s from blow to blow, he stands 3 s): they do NOT reach half, that is only measured and said here, never passed as good.
const SLOW := ["swinging_log", "ballista"]
func ford() -> void:
	for id: String in ["archer", "giant_slingshot", "chain_carousel"] + SLOW:
		clear(); fight(); var gate := -1; for q: Array in g.run.plan(g.day + 1).groups: if q[1] == "river_troll": gate = q[4]
		var way_ := Swim.way(g, gate); var at: Vector2i = way_[Swim.stands(g, gate)[-1]]; var l: Array = g.w.h.keys().filter(func(v): return Hex.dist(v, at) <= 3 and g.w.why_here(id, v) == ""); l.sort_custom(func(a, b): return Hex.dist(a, at) < Hex.dist(b, at)); var n := 0
		for v: Vector2i in l:
			if n == 3: break
			for turned in 6:
				var t := Tower.new(); g.add_child(t); t.setup(id, v, g.w, turned); var good: bool = t.cells.has(at) and g.w.why_not(id, v, turned) == "" if g.w.has_method("why_not") else t.cells.has(at); t.free()
				if good and not g.towers.has(Tower.key_of(id, v)): g.put_tower(id, v, true, turned); n += 1; break
		for t: Tower in g.towers.values(): t.lvl = 3; t.picks = ["a", "a"]; t.aim_cells(g.w)
		var f := put("river_troll", 0, g.run.tough(g.day + 1), gate); f.frozen = 0.0; var secs := 0.0; while not f.dead and f.wet and secs < 300.0: g.step(0.05); secs += 0.05
		var lost := 100.0 * (1.0 - maxf(f.hp, 0.0) / f.full) if not f.dead else 100.0; var say := "%d of level 3 beside his ford (%s, night %d) cost him %d%% of his health before he lands" % [n, id, g.day + 1, lost]
		if id in SLOW: print("     measured only: ", say)
		else: ok(lost >= 50.0 and n == 3, say)

# ------------------------------------------------------------------ whole nights
func nights() -> void:
	for l: String in ["", Roads3.LEVEL]:
		for kind: String in ["newtling", "orc_raft", "river_troll"]:
			if not find_night(kind, l): ok(false, "a night with %s" % kind); continue
			clear(); var n: int = g.day + 1; var way_: Array = []; for q: Array in g.run.plan(n).groups: if q[1] == kind: way_ = g.way(q[4], Swim.SWIM)
			var spots: Array = g.w.h.keys().filter(func(v): return g.w.why_here("archer", v) == "" and way_.any(func(u): return Hex.dist(u, v) <= 2)); for i in mini(12, spots.size()): g.put_tower(["archer", "archer", "archer"][i % 3], spots[i * spots.size() / 12], true, 0)
			g.hp = 99999.0; g.res = FREE.duplicate(); g.start_night(); var wrong := []; var secs := 0.0; var seen_ := 0; var last := 0.0; var hurt_ := 0; var known := {}
			while g.state == g.NIGHT and secs < 420.0:
				g.step(0.05); secs += 0.05
				for f: Foe in g.foes:
					if f.kind != kind: continue
					if not known.has(f): known[f] = true; seen_ += 1
					if f.wet and (Swim.deep(g.w, f.cell) == 0 or f.i >= f.shore) or not f.wet and f.i < f.shore: wrong.append([f.i, f.shore, f.wet])
					if f.wet and f.hp < f.full: hurt_ += 1
			ok(g.state != g.NIGHT and wrong.is_empty() and seen_ > 0 and g.slain + g.through == g.total, "%s, night %d, %d x %s: over after %.0f s, %d of %d slain, %d through; in the water until their shore %s" % ["three roads" if l else "growing valley", n, seen_, kind, secs, g.slain, g.total, g.through, wrong.slice(0, 2)])
## Somebody leaves in the middle of a night and comes back: the same night begins anew, from what was kept at the horn.
func again() -> void:
	ok(find_night("orc_raft"), "a night with rafts"); clear(); g.hp = 100.0; var kept := {"groups": g.run.plan(g.day + 1).groups.duplicate(true)}; var one: Array = g.run.muster(g.day + 1).duplicate(true); g.start_night(); for i in 900: g.step(0.05)
	var sd: int = g.run.seed_; var land: Dictionary = JSON.parse_string(JSON.stringify(g.run.grow.save())); var past: Array = g.run.past.duplicate(); var day: int = g.day
	open(sd); g.run = Run.new(); g.w = g.run.open(g, {"grow": land, "past": past.slice(0, day)}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD
	g.day = day; ok(g.run.plan(day + 1).groups == kept.groups and g.run.muster(day + 1) == one, "whoever comes back finds the same night: %d groups, %d heads" % [kept.groups.size(), one.size()])
## A land whose river has run dry: nobody comes by water, others come instead, and the night has as much in it.
func dry() -> void:
	ok(find_night("newtling"), "a night with newtlings"); var n: int = g.day + 1; var with_: Dictionary = g.run.plan(n)
	for v: Vector2i in g.w.h.keys(): if g.w.h[v] < 0: g.w.h[v] = 0
	g.w.brook.clear(); for v: Vector2i in g.w.land.under.keys(): g.w.land.under[v] = maxi(g.w.land.under[v], 0)
	for v: Vector2i in g.w.feat.keys(): if g.w.feat[v] == "tarn": g.w.feat.erase(v)
	g.w._ways.clear(); g.run._plans.clear(); var p: Dictionary = g.run.plan(n); var sum := func(x: Dictionary) -> float: return x.groups.reduce(func(a, q): return a + q[2] * Data.FOES[q[1]].hp * Data.RUN.dear.get(q[1], 1.0), 0.0) * x.tough
	ok(kinds(p).is_empty() and Swim.rivers(g, g.day).is_empty(), "a land without a river: nobody comes by water"); ok(absf(sum.call(p) / sum.call(with_) - 1.0) < 0.12, "but the night is worth as much: %.0f and %.0f" % [sum.call(p), sum.call(with_)])

func count(from: int, n: int) -> void:
	for l: String in ([""] if arg("only", "") == "grow" else [Roads3.LEVEL] if arg("only", "") == "three" else ["", Roads3.LEVEL]):
		var o := {}
		for sd in range(from, from + n):
			open(sd, l)
			for day_ in range(1, 13):
				if g.run.grows(day_ - 1):
					var off: Array = Array(g.run.grow.offers()); var at := []; var c := ""
					while off and at.is_empty(): c = off.pop_at(dice.randi() % off.size()); at = g.run.grow.places(c)
					if at: var a: Array = at[dice.randi() % at.size()]; g.day = day_ - 1; g.take_land(c, a[0], a[1], a[2]); g.state = g.BUILD
				if not day_ in [1, 3, 4, 6, 9, 12]: continue
				var any := {}; var row: Array = o.get_or_add(day_, [])
				for left: int in [5, 7, 10, 14]:
					var ways := []
					for i in g.w.land.spawn.size():
						var road: Array[Vector2i] = g.way(i); var s := Swim.find(g.w, road, left)
						if s: var wet: Array = s.path.slice(0, s.shore); ways.append([s.shore, s.path.size() - s.shore, wet.filter(func(v): return Swim.deep(g.w, v) == 1).size(), road.size(), wet.filter(func(v): return g.w.land.under.has(v)).size(), range(1, wet.size()).map(func(j): return Swim.surface(g.w, wet[j - 1]) - Swim.surface(g.w, wet[j])).max()])
					any[left] = ways
				row.append([sd, any, g.w.land.spawn.size()])
		for day_: int in o:
			var s := "%-7s day %2d:" % ["three" if l else "growing", day_]
			for left: int in [5, 7, 10, 14]:
				var with: Array = o[day_].filter(func(r): return r[1][left].size() > 0); var all := []; for r in with: all.append_array(r[1][left])
				var mid := func(k: int) -> String: var a: Array = all.map(func(x): return x[k]); a.sort(); return "%d/%d/%d" % [a[0], a[a.size() / 2], a[-1]] if a else "-"
				s += "  left>=%d: %d of %d lands, %d of %d gates (water %s, then road %s, shallow %s, whole road %s), over a waterfall: %d" % [left, with.size(), o[day_].size(), all.size(), o[day_].reduce(func(a, r): return a + r[2], 0), mid.call(0), mid.call(1), mid.call(2), mid.call(3), all.filter(func(x): return x[5] > 1).size()]
			print(s)
