extends "res://scripts/deedcheck.gd"
## Tries to break the rules of all towers with a file of their own, with a player's own orders and nothing else (use, upgrade, flip, remove, start_night, save, restore): tools/breakcheck.sh [towers] [parts]. Without a window and without effects.
## hands = built turned all six ways, kept, undone, sold; nights = two of the same through a night of every kind of enemy, twice the same and at 3x; poor = castle at 10 and less, no silver; tough = a king and others nobody can kill: does anybody hold them for ever; torn = the day comes back out of the middle of a night; mixed = eight of them at random, three days.
const MIX := [["goblin", 8, 0.0], ["orc", 6, 2.0], ["wolf_rider", 3, 6.0], ["harpy", 6, 4.0], ["sneak", 5, 7.0], ["ironclad", 3, 9.0], ["shaman", 1, 11.0], ["necromancer", 1, 12.0], ["troll", 2, 13.0], ["wyvern", 1, 14.0], ["juggernaut", 1, 15.0]]
var dice := RandomNumberGenerator.new()
var wrong := []
var stood_ := 0
func go() -> void:
	g = get_parent(); await frames(3); Commanders.drafts = true; Commanders._lists.clear(); g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); loud(false); g.sfx.quiet = true; bare = g.w.h.duplicate(); road = g.way(0)          # (sounds throw dice too, by the clock)
	g.run = Run.new(); g.res.wood = 0; g.res.silver = 0; g.res.gold = 5000; ok(not g.deals_for({"wood": 5}).is_empty() and g.deals_for({"wood": 5, "silver": 5}).is_empty(), "the trader offers nothing when silver is missing too: he sells none"); g.run = null
	var ids: Array = Rows.all().keys(); var parts := ["hands", "nights", "poor", "tough", "torn", "won", "mixed", "grown"]
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--towers="): ids = Array(a.get_slice("=", 1).split(","))
		if a.begins_with("--parts="): parts = Array(a.get_slice("=", 1).split(","))
	for x: String in ids:
		id = x; for p: String in parts:
			if p in ["mixed", "grown"]: continue
			wrong = []; dice.seed = hash(x + p); call(p); ok(wrong.is_empty(), "%s, %s%s" % [x, p, "" if wrong.is_empty() else ": " + "; ".join(wrong.slice(0, 5).map(func(q): return str(q)))])
		await frames(1)
	if "mixed" in parts: for n in 12: wrong = []; mixed(n); ok(wrong.is_empty(), "mixed %d, %d towers%s" % [n, stood_, "" if wrong.is_empty() else ": " + "; ".join(wrong.slice(0, 5).map(func(q): return str(q)))]); await frames(1)
	g.marks.set_process(false)          # (it would draw their ways over land that is changed under it)
	if "grown" in parts: for n in 6: wrong = []; stood_ = 0; grown(n); ok(wrong.is_empty(), "grown %d, %d towers%s" % [n, stood_, "" if wrong.is_empty() else ": " + "; ".join(wrong.slice(0, 5).map(func(q): return str(q)))]); await frames(1)
	print("BREAK failures: ", bad); get_tree().quit(mini(bad, 1))
## An empty land, everything paid for.
func anew(day := 0) -> void:
	clear(); g.walls.clear(); Deed.night_over(g); g.queue.clear(); g.skills = []; g.w.put_back(bare); g.board.bh = bare.duplicate(); g.state = g.BUILD; g.day = day; g.hp = 100.0; g.rank = 4; g.workers = 50; g.uphold()
	for k in g.res: g.res[k] = 5000
func snap() -> Dictionary: return {"res": g.res.duplicate(), "workers": g.workers, "h": g.w.h.duplicate(), "occ": g.w.occ.duplicate(), "base": g.w.base.duplicate(), "n": g.towers.size()}
func same_(a: Dictionary, b: Dictionary) -> String: return ", ".join(a.keys().filter(func(k): return a[k] != b[k]).map(func(k): return "%s %s -> %s" % [k, a[k], b[k]] if k in ["res", "workers", "n"] else k))
## Where a player may build it turned like this: the place from which it sees most of a road, not too near the ends.
func spot(what: String, side: int, far := 7) -> Vector2i:
	var mid: Vector2i = road[road.size() / 2]; var l := []; var d: Dictionary = Data.TOWERS[what]; var on_road := {}; for i in range(6, road.size() - 5): on_road[road[i]] = true
	for q: Array in Hex.near(mid.x & 1, far):
		var v: Vector2i = mid + q[1]; if not g.w.h.has(v): continue
		var on := Hex.stand(d.shape, v, side); if not on.all(func(u): return g.w.h.has(u)) or not g.w.misfits(what, on).is_empty(): continue
		var n := 0.0; if d.has("arch"): for u in Hex.at_steps(d.arch, v, side): n += 5.0 * float(on_road.has(u))
		var see := Tower.cells_for(g.w, what, on, side, d.range) if d.range else {}; for u in see: n += float(on_road.has(u))
		l.append([n - 0.01 * q[0], v])
	l.sort_custom(func(a, b): return a[0] > b[0]); for q: Array in l.slice(0, 40): if g.why_not(what, q[1], side) == "": return q[1]
	return g.NOWHERE
func build(what: String, side := -1) -> Tower:
	for k in 6: var s := (maxi(side, 0) + k) % 6; var v := spot(what, s); if v != g.NOWHERE and g.use(what, v, s): return g.towers.get(Tower.key_of(what, v))
	return null
## The first valley ends at level 3: the last step is given, not bought.
func climb(x: Tower, n := 3) -> void:
	for i in n:
		var p := "ab"[dice.randi() % 2]; if x.lvl < g.best_level(): g.upgrade(x, p); continue
		x.lvl += 1; x.picks.append(p); x.aim_cells(g.w)
	x.show_level(); Blows.blessings(g); Deed.lend(g)          # (without a picture the game leaves the parts of a better one out, and a stone would leave from somewhere else than after a save)
func hands() -> void:
	anew(1); var stood := 0
	for s in 6:
		anew(1); var v := spot(id, s); if v == g.NOWHERE: continue
		var was := snap(); if not g.use(id, v, s): wrong.append([s, g.why]); continue
		stood += 1; var x: Tower = g.towers.get(Tower.key_of(id, v)); if x == null or x.side != s or x.foot != Hex.stand(Data.shape(id), v, s): wrong.append([s, "stands wrong"]); continue
		climb(x, s % 4); if x.lvl != 1 + s % 4: wrong.append([s, "no upgrade", x.lvl])
		if x.deed: for i in s: g.flip(x)
		var cells := x.cells.duplicate(); var kept: Dictionary = bytes_to_var(var_to_bytes(g.save())); g.restore(kept); var again: Dictionary = g.save()
		for k: String in kept: if kept[k] != again[k] and not (k == "towers" and str(kept[k]) == str(again[k])): wrong.append([s, "after a save", k, kept[k] if k != "h" else "", again[k] if k != "h" else ""])
		x = g.towers.get(Tower.key_of(id, v)); if x == null: wrong.append([s, "gone after a save"]); continue
		if x.cells != cells: wrong.append([s, "reaches something else after a save", cells.size(), x.cells.size()])
		for i in g.w.land.spawn.size(): if g.way(i).is_empty() or g.way(i).any(func(u): return u in x.foot): wrong.append([s, "their road"])
		var on: Vector2i = x.foot[-1] if not x.d.has("base") else x.key(); g.remove(on); var now := snap(); if now != was: wrong.append([s, "undone", same_(was, now)])
		g.use(id, v, s); x = g.towers.get(Tower.key_of(id, v)); if x == null: wrong.append([s, "no second time"]); continue
		climb(x, 2); g.day += 1; var paid: Dictionary = was.res.duplicate(); for k: String in paid: paid[k] = was.res[k] - g.res[k] - int((was.res[k] - g.res[k]) * 0.6)
		g.remove(x.key() if x.d.has("base") else x.foot[0]); for k: String in paid: if was.res[k] - g.res[k] != paid[k]: wrong.append([s, "sold", k, was.res[k] - g.res[k], paid[k]])
		if g.w.h != was.h or g.w.occ != was.occ or g.w.base != was.base: wrong.append([s, "the ground after it was sold"])
	if stood < 4: wrong.append(["stands only %d ways" % stood])
## Two of them and what a battery needs, all by hand. pays: their switches on.
func pair(pays := true, lvl := -1) -> Array:
	var l := []; for i in 2: var x := build(id, dice.randi() % 6); if x: l.append(x)
	if Data.TOWERS[id].has("base") and l: for u: Vector2i in l[0].foot: g.use(["archer", "cannon", "ballista", "watch_post"][dice.randi() % 4], u, dice.randi() % 6)
	for w_: String in ["archer", "mangonel"]: build(w_)
	for x: Tower in l: climb(x, lvl if lvl >= 0 else dice.randi() % 4); if x.deed and x.deed.options().size() > 1: x.deed.pick = (1 + dice.randi() % (x.deed.options().size() - 1)) if pays else 0
	Deed.lend(g); return l
func wave(mix: Array, hp := 1.0) -> void:
	g.night_t = 0.0; g.queue.clear(); for q: Array in mix: for i in int(q[1]): g.queue.append([q[2] + i * 0.6, q[0], 0, hp])
	g.queue.sort_custom(func(a, b): return a[0] < b[0]); g.total = g.queue.size()
## Runs the night to its end. each: asked after every step. Gives {secs, low: the least castle health}.
func through(dt := 0.05, most := 240.0, each := Callable()) -> Dictionary:
	var secs := 0.0; var low: float = g.hp; var day: int = g.day
	while g.state == g.NIGHT and secs < most:
		g.step(dt); secs += dt; low = minf(low, g.hp) if g.day == day else low; for k in g.res: if g.res[k] < 0: wrong.append([k, "below nothing"]); g.res[k] = 0
		if each.is_valid(): each.call()
	if g.state == g.NIGHT: wrong.append(["the night never ends", g.foes.map(func(f): return [f.kind, f.i, f.path.size(), f.frozen]).slice(0, 4), g.away.size()]); g.state = g.BUILD
	return {"secs": secs, "low": low}
func report(l: Array) -> Array: return [snappedf(g.hp, 0.01), g.res.duplicate(), g.stats.duplicate(true), g.towers.values().map(func(x): return snappedf(x.dealt, 0.1))]
func horn(mix: Array, hp := 1.0) -> void: seed(11); g.start_night(); wave(mix, hp)
func nights() -> void:
	for round_ in 3:
		anew(); var l := pair(true, [0, 3, 3][round_]); if l.is_empty(): wrong.append("no place"); return
		var kept: Dictionary = g.save(); horn(MIX); var a := through(); var one_ := report(l); if g.men.size() and g.state != g.NIGHT: wrong.append("soldiers left")
		if g.walls or g.away: wrong.append("walls or passengers left")
		g.restore(kept); if str(g.save()) != str(kept): wrong.append("another day after the night")
		horn(MIX); through(); var two := report(l); if str(one_) != str(two): wrong.append(["not the same night twice", one_, two])
		g.restore(kept); horn(MIX); var b := through(0.1); var three := report(l); var x: float = one_[3].reduce(func(q, y): return q + y, 0.0); var y: float = three[3].reduce(func(q, z): return q + z, 0.0)
		if absf(x - y) > 0.25 * maxf(x, 400.0): wrong.append(["at 3x they deal", roundi(y), "instead of", roundi(x), one_[3], three[3]])
		if absf(a.secs - b.secs) > 40.0: wrong.append(["at 3x the night lasts", b.secs, a.secs])
		g.restore(kept)
## No enemy can hurt the castle here, so whatever it loses its own towers took.
func poor() -> void:
	for start: float in [100.0, 13.0, 11.0, 10.0, 6.0, 1.0]:
		anew(); var l := pair(); if l.is_empty(): return
		if start < 50.0: g.res.silver = [0, 1, 4][dice.randi() % 3]
		g.hp = start; horn(MIX); var after: float = g.hp; if start <= Deed.FLOOR and after != start or after < minf(start, Deed.FLOOR): wrong.append(["dusk", start, after])
		var tame := func() -> void: for f: Foe in g.foes: if f.d.hit > 0: f.d = f.d.duplicate(); f.d.hit = 0
		var r := through(0.05, 240.0, tame); if r.low < minf(start, Deed.FLOOR): wrong.append(["the castle had", start, "and fell to", r.low])
## A king and three others with endless health: whatever two towers of this kind do, they arrive.
func tough() -> void:
	if Data.TOWERS[id].kind == "summon": return          # soldiers hold him as those of the Drill Ring do: as long as they live, and here he cannot die
	for round_ in 2:
		anew(); var l := pair(true, 3); if l.is_empty(): return
		horn([["orc", 1, 0.0], ["goblin", 1, 0.5], ["wolf_rider", 1, 1.0], ["harpy", 1, 1.5], ["wyvern", 1, 2.0], ["troll", 1, 2.5]]); for t_ in 80: g.step(0.05)
		var held := {}; var stood := {}; for f: Foe in g.foes: f.hp = 1e9; f.full = 1e9
		var king: Foe = null; for f: Foe in g.foes: if f.kind == "troll": king = f; king.tag = "boss"
		var watch := func() -> void:
			for f: Foe in g.foes: if f.hp < 1e8: f.hp = 1e9
			for f: Foe in g.foes: var k := f.kind + ("!" if f == king else ""); var q: Array = held.get_or_add(k, [f.i, 0.0, 0.0]); if f.i != q[0]: q[0] = f.i; q[1] = 0.0
			for f: Foe in g.foes: var q: Array = held[f.kind + ("!" if f == king else "")]; q[1] += 0.05; q[2] = maxf(q[2], q[1])
		g.hp = 1e6; var r := through(0.05, 600.0, watch); for k: String in held: if held[k][2] > 32.0: wrong.append([k, "stood on one hexagon for", roundi(held[k][2])])
		if r.secs > 200.0: wrong.append(["the last of them arrives after", roundi(r.secs)])
func torn() -> void:
	for round_ in 4:
		anew(); var l := pair(true, 1 + round_ % 2); if l.is_empty(): return
		var kept: Dictionary = g.save(); var men_: int = 0; horn(MIX); var secs: float = [0.3, 9.0, 17.0, 25.0][round_]; var t_ := 0.0
		while t_ < secs and g.state == g.NIGHT:
			g.step(0.05); t_ += 0.05
			if absf(t_ - secs * 0.6) < 0.026: for x: Tower in l: climb(x, 1)
		if round_ == 3 and g.state == g.NIGHT: g.finish(false)
		g.restore(kept); men_ = g.men.size(); if g.foes or g.walls or g.away or g.shots or men_ or g.queue: wrong.append(["left over", g.foes.size(), g.walls.size(), g.away.size(), g.shots.size(), men_])
		if str(g.save()) != str(kept): var now: Dictionary = g.save(); wrong.append(["another day", kept.keys().filter(func(k): return str(kept[k]) != str(now[k]))])
		horn(MIX); through(); g.restore(kept)
## The run is won, the title comes, and tomorrow it goes on: the towers bring what they would have brought at once. And in the middle of a night nobody who hides is seen by one that is dark.
func won() -> void:
	anew(); var l := pair(true, 3); if l.is_empty(): return
	for x: Tower in g.towers.values(): x.day = -1
	g.day = g.nights() - 1; horn(MIX); through(); if g.state != g.OVER: wrong.append(["not over", g.state]); return
	var now := func() -> Array: return g.gains().map(func(q): return [q[0], q[1]])
	var a: Array = now.call(); var kept: Dictionary = bytes_to_var(var_to_bytes(g.save().merged({"owed": Deed.to_bring(g)}))); g.restore(kept); Deed.bring_later(g, kept.owed); var b: Array = now.call(); if str(a) != str(b): wrong.append(["brings", a, "after a reload", b])
	g.state = g.BUILD; if not id in ["grave_lantern", "raven_parliament"]: return
	for dark: bool in [true, false]:
		anew(); l = pair(true, 0); var x: Tower = l[0]; x.deed.pick = int(not dark) if id == "grave_lantern" else [0, 2][int(not dark)]; for y: Tower in g.towers.values(): if y != x and y.id == id: y.deed.pick = x.deed.pick
		horn([["sneak", 6, 0.0]]); var seen_ := 0; var home: Vector2i = g.w.land.castle
		for i in 1200:
			g.step(0.05); if i % 7 == 0: x.aim_cells(g.w)
			for f: Foe in g.foes: if f.sneaks and not f.hidden and x.cells.has(f.cell) and Hex.dist(f.cell, home) > Traits.LAST: seen_ += 1
		if dark == (seen_ > 0): wrong.append(["dark" if dark else "lit", "and sees one that hides", seen_, "times"])
		g.state = g.BUILD
## Seven days of a run on land that grows, with towers of all kinds at its roads; every day the title comes between, and the land is laid again from its save as Run.open does it.
func grown(n: int) -> void:
	dice.seed = 500 + n; anew(); var b: Node = load("res://scripts/bot.gd").new(); b.g = g; b.rng = dice; b.open_run(n + 1); g.commander = "tollkeeper" if n % 2 else "marshal"; g.run.commander = g.commander; g.uphold(); g.stats.met = []; var all: Array = Rows.all().keys(); var seen_ := {}
	for day in 7:
		if g.state == g.LAND: var c: Array = b.land_for("good"); g.take_land(c[0], c[1], c[2], c[3])
		g.rank = 4; g.workers = 50; g.hp = 100.0; for k in g.res: g.res[k] = 5000
		for i in 5:
			var x: Tower = null; var what: String = all[dice.randi() % all.size()]
			for tries in 60:
				var p: Array = g.way(dice.randi() % g.w.land.spawn.size()); var near_: Array = Hex.near(0, 4); var u: Vector2i = p[dice.randi() % p.size()]; var v: Vector2i = u + Hex.near(u.x & 1, 4)[dice.randi() % near_.size()][1]; var s: int = dice.randi() % 6
				if g.w.h.has(v) and g.why_not(what, v, s) == "" and g.use(what, v, s): x = g.towers.get(Tower.key_of(what, v)); break
			if x: seen_[what] = true; climb(x, dice.randi() % 4); if x.deed and x.deed.options().size() > 1: g.flip(x)
		if day > 2 and g.towers.size() > 8: g.remove(g.towers.keys()[dice.randi() % g.towers.size()])
		Blows.blessings(g); Deed.lend(g); var file: Dictionary = bytes_to_var(var_to_bytes({"grow": g.run.grow.save(), "past": g.run.past, "worth": g.run.worth, "decrees": g.run.decrees, "decided": g.run.decided, "commander": g.commander, "now": g.save()})); var reach_ := {}; for v: Vector2i in g.towers: reach_[v] = g.towers[v].cells.duplicate()
		var again := func() -> void: clear(); var r := Run.new(); var w := r.open(g, file); g.run = r; g.w = w; g.board.w = w; g.board.bh = w.h.duplicate(); g.restore(file.now); g.run.weather(); Blows.blessings(g); Deed.lend(g)
		again.call(); var now: Dictionary = g.save(); if g.returned: wrong.append([day, "not built again", g.returned])
		for k: String in file.now: if str(now[k]) != str(file.now[k]): wrong.append([day, "after a reload", k, "" if k == "h" else file.now[k], "" if k == "h" else now[k]])
		for v: Vector2i in reach_: if g.towers.has(v) and g.towers[v].cells != reach_[v]: wrong.append([day, g.towers[v].id, "reaches something else after a reload", reach_[v].size(), g.towers[v].cells.size()])
		g.hp = 1e5; seed(5); g.start_night(); var a := through(0.05, 400.0); var one_ := report([]); if g.state != g.BUILD and g.state != g.LAND: wrong.append([day, "state", g.state]); break
		if day % 3 == 2: again.call(); g.hp = 1e5; seed(5); g.start_night(); through(0.05, 400.0); var two := report([]); if str(one_) != str(two): wrong.append([day, "not the same night twice", g.towers.values().map(func(x): return x.id), one_[3], two[3]])
	stood_ = seen_.size(); b.free(); clear(); g.run = null; g.commander = "marshal"; Tower.fog = 0; g.w = World.new(); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.uphold(); g.fresh(); g.state = g.BUILD
func mixed(n: int) -> void:
	dice.seed = 77 + n; anew(); g.commander = ["tollkeeper", "tollkeeper", "marshal"][n % 3]; if g.commander == "tollkeeper" and n % 2: g.skills = Commanders.skills("tollkeeper").map(func(s): return s.id); g.uphold()
	var all: Array = Rows.all().keys()
	for day in 3:
		for i in 6: var x := build(all[dice.randi() % all.size()], dice.randi() % 6); if x: climb(x, dice.randi() % 4); if x.deed and x.deed.options().size() > 1: g.flip(x)
		if g.towers.size() > 5: for i in 2: var k: Vector2i = g.towers.keys()[dice.randi() % g.towers.size()]; g.remove(k)
		if g.res.values().any(func(q): return q < 0): wrong.append([day, "debts", g.res])
		var kept: Dictionary = bytes_to_var(var_to_bytes(g.save())); g.restore(kept); var now: Dictionary = g.save(); if str(now) != str(kept): wrong.append([day, "another day after a save", kept.keys().filter(func(k): return str(kept[k]) != str(now[k])), g.returned])
		g.hp = [100.0, 40.0, 12.0][dice.randi() % 3]; kept = g.save(); horn(MIX, 1.0 + day * 0.5); through(); var one_ := report([]); stood_ = g.towers.size(); var names: Array = g.towers.values().map(func(x): return x.id); g.restore(kept); horn(MIX, 1.0 + day * 0.5); through(0.05); var two := report([])
		if str(one_) != str(two): wrong.append([day, "not the same night twice", names, one_[0], two[0], one_[3], two[3], one_[1], two[1]])
		if g.state != g.BUILD: anew(day + 1); g.w.put_back(bare)
	g.commander = "marshal"; g.skills = []; g.uphold()
