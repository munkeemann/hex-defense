extends SceneTree
## The rules of wheat and springs (Goods): tools/goods.sh [--seeds=12]
var bad := 0; var n := 0
func ok(yes: bool, what: String) -> void:
	n += 1; if not yes: bad += 1; print("FAILED: ", what)
func _init() -> void:
	var many := 12; for a in OS.get_cmdline_user_args(): if a.begins_with("--seeds="): many = int(a.get_slice("=", 1))
	var asked := {"valley": 0, Roads3.LEVEL: 0, "fifty": 0}; var given := asked.duplicate(); var room := [0, 0]; var goods := [0, 0]; var laid := {}
	for level: String in ["valley", Roads3.LEVEL, "fifty"]:          # fifty: the land of the run of fifty nights, which carries more (Grow.lush)
		for s in range(1, many + 1):
			var how := {"seed": s}; if level == Roads3.LEVEL: how.level = level
			var g := Grow.begin(how); var plain := Grow.begin(how); g.lush = level == "fifty"; plain.lush = g.lush; g.enrich(); g.sites = true; var r := RandomNumberGenerator.new(); r.seed = s; var tag := "%s seed %d" % [level, s]; rules(g, g.first, tag)
			for k in 4:
				var off := g.offers(); ok(off.size() == 3 and off[0] != off[1] and off[1] != off[2] and off[0] != off[2], "%s: three different lands %s" % [tag, off])
				ok(Array(off).any(Goods.strong) and Array(off).any(Goods.rich), "%s: a strong and a rich one of %s" % [tag, off])
				if level == Roads3.LEVEL: ok(Array(off).any(func(c): return Grow.card_of(c).role in ["join", "bend"]) or g.mouths().size() < 2, "%s: one goes on toward one gate: %s" % [tag, off])
				var few := Goods.short(g); if few: asked[level] += 1; given[level] += int(Array(off).any(func(c): return Goods.gives(c, few) >= (7 if few == "wheat" else 2)))
				var c := off[r.randi() % 3]; var q := []; if g is Roads3: q = g.aim(); c = q[0]; q = q.slice(1)
				else: q = g.places(c)[0]
				var d := g.describe(c, q[0], q[1], q[2]); var e := plain.describe(c, q[0], q[1], q[2]); room[0] += e.get("room3", 0) + e.get("room7", 0); room[1] += d.room3 + d.room7
				var p := g.add(c, q[0], q[1], q[2]); var o := plain.add(c, q[0], q[1], q[2]); rules(g, p, "%s, %s" % [tag, c]); laid[c] = true
				ok(p.land.h == o.land.h and g.lev == plain.lev and p.gates.size() == o.gates.size() and p.land.spawn == o.land.spawn and p.land.tarn == o.land.tarn and p.extra.brook == o.extra.brook, tag + ": ground, gates and water are as without goods")
				ok(d.wheat == p.extra.field.size() and d.crystal == p.land.crystal.size(), "%s, %s: the card says what comes (%d of %d wheat)" % [tag, c, d.wheat, p.extra.field.size()])
				goods[0] += o.land.crystal.size(); goods[1] += p.land.crystal.size()
			var again := Grow.from(JSON.parse_string(JSON.stringify(g.save()))); ok(again != null and again.goods and again.lush == g.lush and again.kind == g.kind and again.offers() == g.offers(), tag + ": the kept run is the same land")
			var old := plain.save(); old.erase("goods"); var was := Grow.from(JSON.parse_string(JSON.stringify(old))); ok(was != null and not was.goods and was.kind == plain.kind and was.offers() == plain.offers(), tag + ": a run kept before is as it was")
			ok(g.clone().kind == g.kind and g.clone().goods, tag + ": the copy too")
	for l in asked: ok(given[l] > asked[l] * 0.5 and given[l] < asked[l], "%s: what one is short of is offered often, but not each time: %d of %d" % [l, given[l], asked[l]])
	ok(room[1] > room[0] * 0.88, "room for large towers: %d before, %d now" % room); ok(goods[1] > goods[0], "more springs: %d before, %d now" % goods)
	fields(mini(many, 5)); farm(); print("lands tried: %d, springs %d -> %d, places for large towers %d -> %d, short and offered %s of %s" % [laid.size(), goods[0], goods[1], room[0], room[1], given, asked]); print("%d checks, failures: %d" % [n, bad]); quit(int(bad > 0))
## Whoever takes any land has at the end of fifty nights, with nine pieces, what fifteen used to give him: and the home of a run begun before stays as it was.
func fields(many: int) -> void:
	var n_ := [[0, 0], [0, 0]]
	for s in range(1, many + 1):
		for i in 2:
			var g := Grow.new(s); g.lush = i == 1; g.enrich(); var r := RandomNumberGenerator.new(); r.seed = s; var l := [g.first]
			for k in (15 if i == 0 else 9): var off := g.offers(); if off.size() > 0: var c := off[r.randi() % off.size()]; var q: Array = g.places(c)[0]; l.append(g.add(c, q[0], q[1], q[2]))
			for p: Grow.Piece in l: n_[i][0] += p.extra.field.size(); n_[i][1] += p.land.crystal.size()
	ok(absf(n_[1][0] / float(n_[0][0]) - 1.0) < 0.35 and absf(n_[1][1] / float(n_[0][1]) - 1.0) < 0.35, "nine rich pieces carry what fifteen did: wheat and springs %s and %s" % n_); print("wheat and springs of %d runs: fifteen pieces %s, nine rich ones %s" % ([many] + n_))
## Wheat lies on free ground away from the road, springs stand off it; and what the lists say is what the map says.
func rules(g: Grow, p: Grow.Piece, tag: String) -> void:
	var road := Sites._road(g, p); var x: Array = p.extra.field; var seen := {}; for v in x: seen[v] = true
	ok(seen.size() == x.size() and x.all(func(v): return g.kind[Grow.id_of(v)] == Grow.FIELD and p.land.h.get(v, -9) >= 0), tag + ": every golden hexagon is dry land, counted once"); ok(x.all(func(v): return road.get(v, 9) > 0), tag + ": no wheat on a road")
	ok(p.land.crystal.all(func(v): return p.land.h.has(v) and g.kind[Grow.id_of(v)] == Grow.CRYSTAL and road.get(v, 9) > 0), tag + ": no spring on a road"); ok(not p.site.get("cells", []).any(func(v): return seen.has(v) or v in p.land.crystal), tag + ": no old site in the wheat")
	var want: Array = Goods.want(g, p.card, p.index == 0); if want[0] >= 7: ok(x.size() >= 6, "%s: a field one can see (%d)" % [tag, x.size()])
	if want[1] > 0: ok(p.land.crystal.size() >= mini(want[1], 1), "%s: springs (%d of %d)" % [tag, p.land.crystal.size(), want[1]])
	ok(p.land.crystal.all(func(v): return range(6).any(func(d): return p.land.h.get(Hex.next(v, d), -9) >= 0)), tag + ": one gets at every spring")
## What a farm earns, and where it may stand.
func farm() -> void:
	var g := Grow.new(3); g.enrich(); var w := World.new(g.first.land); for v: Vector2i in Wonders.fields(w, g.first): w.wheat[v] = true
	var game = load("res://scripts/game.gd").new(); game.w = w; var best := Vector2i.ZERO; for v in w.wheat: if w.golden(v) > w.golden(best): best = v
	ok(w.golden(best) >= 5, "a farm finds five golden hexagons beside it"); ok(game.brings("farm", best).gold == 30 + 5 * w.golden(best), "and earns five more for each"); var was := w.golden(best); var beside: Vector2i = range(6).map(func(d): return Hex.next(best, d)).filter(func(u): return w.wheat.has(u))[0]
	w.occ[beside] = true; ok(w.golden(best) == was - 1, "what is built over is gone"); w.occ.erase(beside)
	ok(w.why_here("farm", best) == "", "a farm may stand in the wheat"); w.h[best] = 1; ok(w.why_here("farm", best) == "", "on a hill as well"); w.wheat.erase(best); ok(w.why_here("farm", best) != "", "else only on the valley floor"); game.free()
