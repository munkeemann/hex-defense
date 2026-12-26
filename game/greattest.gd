extends "res://longtest.gd"
## The three great foes of night fifty (scripts/boss), by the rules alone: tools/great.sh. Does each do what the help says, is all of it told before, does it end, and has a player more than one answer?
const T := 0.05
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; process_mode = Node.PROCESS_MODE_ALWAYS
	var t0 := Time.get_ticks_msec(); rows()
	if "--lines" in OS.get_cmdline_user_args(): for key in ["hollow_king", "ash_wyrm", "night_mother"]: lines(key)
	if "--lines" in OS.get_cmdline_user_args(): get_tree().quit(); return
	for sd in [3, 11]: king(sd); wyrm(sd); mother(sd); print("      %d s" % ((Time.get_ticks_msec() - t0) / 1000))
	for key in ["hollow_king", "ash_wyrm", "night_mother"]: lines(key)
	for key in ["hollow_king", "ash_wyrm", "night_mother"]: both(key); siege(key); twice_(key)
	print("GREAT failures: ", bad); get_tree().quit(mini(bad, 1))
func rows() -> void:
	for key in ["hollow_king", "ash_wyrm", "night_mother"]:
		ok(ResourceLoader.exists("res://assets/units/%s.glb" % key) and Kings.face(key) == "foe_" + key and ResourceLoader.exists("res://assets/art/victory_%s.jpg" % key) and Kings.knows(key, "begin") and Kings.knows(key, "step") and Kings.knows(key, "fell") and Kings.knows(key, "over") and Kings.ALL[key].size >= 4.4, "%s has a model, a face, a painting and rules, and is twice as tall as a champion" % key)
## The valley of this seed on a late day, he alone comes out of gate 0, with so many times his health.
func meet(key: String, sd := 3, day_ := 9) -> Foe:
	Kings.forced = key; if g.foes or g.towers: Kings.clear(g); clear()
	if land_ != [sd, day_]: open(sd, Long.LEVEL); grow_to(day_); land_ = [sd, day_]
	g.day = day_ - 1; g.slain = 0; g.total = 0; g.through = 0; g.w._stale(); fight(); return come(key)
var land_ := []
func come(key: String) -> Foe:
	g.run.muster(g.day + 1); g.hp = 1e6; g.spawn([0.0, Kings.ALL[key].kind, 0, 1.0, Kings.ALL[key].name, "boss", 0]); return g.foes[-1]
func go_on(secs: float) -> void: for i in roundi(secs / T): g.step(T)
func hurt_to(f: Foe, share: float) -> void: f.hp = f.full * share
## Towers of this kind beside the road, one every few steps: [hexagon where they stand] for places the land allows.
func line_up(id: String, path: Array, from: int, to: int, every := 4) -> int:
	var n := 0; var i := from
	while i < to:
		var put_ := false
		for u in 6:
			var v: Vector2i = Hex.next(path[i], u); if put_ or g.w.why_here(id, v) != "": continue
			g.put_tower(id, v, true, 0); put_ = true; n += 1
		i += every if put_ else 1
	return n
## One walk from his gate to the castle, nobody strikes him unless told so: what happens on the way.
func watch_(f: Foe, most := 400.0, hits := Callable()) -> Dictionary:
	var o := {"secs": 0.0, "murk": 0.0, "low": 1.0, "held": 0, "air": 0.0, "ground": 0.0, "last_air": 0.0, "jump": 0.0, "log": [], "blows": 0}; var since := {}; var was := {}; var at := f.at; var hp: float = g.hp
	while o.secs < most and not f.dead and g.hp == hp:
		if hits.is_valid(): hits.call(f, o.secs)
		g.step(T); o.secs += T; if f.dead: break
		o["air" if f.air else "ground"] += T; if f.air: o.last_air = float(f.path.size() - f.i)
		var many := 0
		for t: Tower in g.towers.values():
			var k := t.get_instance_id(); var on: bool = t.murk < 1.0; since[k] = since.get(k, 0.0) + T if on else 0.0; o.murk = maxf(o.murk, since[k]); o.low = minf(o.low, t.murk); many += int(on); if on and not was.get(k, false): o.blows += 1; o.log.append([snappedf(o.secs, 0.05), t.cell])
			was[k] = on
		o.held = maxi(o.held, many); at = f.at
	return o

func king(sd: int) -> void:
	var f := meet("hollow_king", sd); go_on(1.0); ok(f.i == 0 and f.frozen > 1.0, "the king stands before his gate for %.1f s" % Great.ENTER); go_on(2.5); ok(f.frozen <= 0.0, "then he walks")
	var K: GDScript = load("res://scripts/boss/hollow_king.gd"); var worn := [f.court.crown]; var stood := []
	for k in [0.79, 0.59, 0.39, 0.19]:
		hurt_to(f, k); go_on(0.1); worn.append(f.court.crown); stood.append(f.frozen > 1.2); go_on(3.0)
		if f.court.crown != 2: continue
		var l: Array = f.court.sent; var at := f.i; ok(l.size() == 8 + K.COURT.goblins, "with his third crown he calls his court of %d" % l.size()); go_on(6.0); ok(f.i <= at + 1, "and stands and waits"); hurt_to(f, 0.6)
		for x: Array in l.duplicate(): if is_instance_valid(x[0]): x[0].hurt(1e9, g)
		go_on(0.1); ok(absf(f.hp / f.full - 0.4) < 0.01 and f.court.crown == 3, "all of it slain costs him that whole crown: %.0f%% left" % (100.0 * f.hp / f.full))
	ok(worn == [0, 1, 2, 3, 4] and stood.all(func(x): return x), "seed %d: a crown breaks at each fifth of his health and he reels: %s" % [sd, worn])
	hurt_to(f, 0.19); go_on(8.0); ok(f.hp <= f.full * 0.2 + 1.0, "his last crown heals him, but no broken one: %.0f%%" % (100.0 * f.hp / f.full)); f.hurt(1e9, g); ok(f.dead and not f in g.foes, "and he falls")

func wyrm(sd: int) -> void:
	var W: GDScript = load("res://scripts/boss/ash_wyrm.gd"); var f := meet("ash_wyrm", sd); var road: Array[Vector2i] = g.way(0, 1); var n := line_up("archer", road, 6, road.size() - 6); g.castle_cd = 1e9
	for t: Tower in g.towers.values(): t.cool = 1e9
	# nobody touches him: he has to land by himself
	var o := watch_(f); ok(f.court.mode == "walk" and o.ground > 25.0 and o.air < 60.0, "seed %d: untouched he flies %.0f s and then walks %.0f s, a road of %d steps" % [sd, o.air, o.ground, road.size()])
	ok(o.murk <= W.FIRE.secs + 2 * T and o.held <= W.FIRE.many and o.blows > 0 and o.low == 0.0, "his fire: %d times a tower falls silent among %d, never longer than %.1f s, never more than %d at once" % [o.blows, n, o.murk, o.held])
	var twice := []; for i in o.log.size(): for j in range(i + 1, o.log.size()): if o.log[i][1] == o.log[j][1] and o.log[j][0] - o.log[i][0] < W.FIRE.every[2] * 1.5: twice.append(o.log[i])
	ok(twice.is_empty(), "never the same tower twice running %s" % [twice.slice(0, 2)])
	# wounded on the wing he lands at once; at his last third he flies once more and lands before the castle
	f = meet("ash_wyrm", sd); go_on(5.0); var was := f.air; hurt_to(f, 0.6); go_on(3.5); ok(was and not f.air and f.plain and f.court.mode == "walk" and f.path == road or not f.air and f.court.hands.is_empty() and f.path.size() == road.size(), "a third of his health gone: he is on the road, at step %d of %d" % [f.i, f.path.size()])
	var before := f.i; hurt_to(f, 0.3); var up := false; var most := 0.0; var t := 0.0; var near := 99
	while t < 40.0 and not (up and not f.air): g.step(T); t += T; up = up or f.air; most += T if f.air else 0.0
	ok(up and not f.air and most < 25.0 and f.i > before and f.path.size() - f.i >= W.LAST - 1, "at his last third he flies for %.0f s, from step %d to %d of %d" % [most, before, f.i, f.path.size()])
	hurt_to(f, 0.1); near = 0; go_on(10.0); ok(not f.air, "and never again")
	f = meet("ash_wyrm", sd); go_on(4.0); ok(told(f, "archer") > 1.7 and told(f, "mangonel") < 1.01, "on the wing: against the air +75%"); hurt_to(f, 0.6); go_on(4.0); ok(f.armored and told(f, "mangonel") > 1.7 and told(f, "archer") < 1.01, "on the road he is armored: what breaks it +75%")
	hurt_to(f, 0.3); go_on(3.0); var hot := told(f, "archer"); go_on(W.BURN.secs); var spent := told(f, "archer"); ok(is_equal_approx(hot, W.BURN.feels) and is_equal_approx(spent, Kings.MORE if f.court.quenched else 1.0), "burning he feels %.0f%% of a blow, afterwards %.0f%% (%s)" % [hot * 100, spent * 100, "a ford has quenched him" if f.court.quenched else "burnt out"])
	f = meet("ash_wyrm", sd); go_on(4.0); hurt_to(f, 0.6); go_on(4.0); hurt_to(f, 0.3); go_on(1.0); for i in 50: f.take_cold(0.67, 0.2); g.step(T)
	ok(f.court.get("quenched", false) and told(f, "archer") > 1.7, "two seconds of cold quench him: every blow +75%")
	# close to the castle he does not take off any more
	f = meet("ash_wyrm", sd); go_on(4.0); hurt_to(f, 0.6); go_on(3.0); f.i = f.path.size() - 8; f.cell = f.path[f.i]; f.on = -1; hurt_to(f, 0.2); var flew := false; for i in 400: g.step(T); flew = flew or f.air
	ok(not flew, "close to the castle he stays on the ground")
	# whoever aims ahead of him aims right, in the air and on the road
	f = meet("ash_wyrm", sd); go_on(6.0); var at: Vector3 = g.will_be(f, 1.0); go_on(1.0); var off := Vector2(at.x - f.at.x, at.z - f.at.z).length(); ok(off < 0.4 or f.frozen > -1.0, "a second ahead is known: %.2f beside him" % off)

func mother(sd: int) -> void:
	var M: GDScript = load("res://scripts/boss/night_mother.gd"); var f := meet("night_mother", sd); var road: Array[Vector2i] = f.path; var n := line_up("archer", road, 5, road.size() - 6); g.castle_cd = 1e9
	for t: Tower in g.towers.values(): t.cool = 1e9
	var o := watch_(f, 90.0); ok(f.armored and o.blows > 0 and is_equal_approx(o.low, M.WEB.pace) and o.murk <= M.WEB.secs + 2 * T and o.held <= M.WEB.many, "seed %d: her webs: %d in %.0f s among %d towers, half of the pace for %.1f s, never more than %d at once" % [sd, o.blows, o.secs, n, o.murk, o.held])
	hurt_to(f, 0.66); go_on(3.0); var sacs: Array = g.foes.filter(func(x): return x.kind == "brood_sac"); ok(sacs.size() == M.SAC.many, "two thirds: five sacs lie on the road before her"); var at := f.i
	sacs[0].hurt(1e9, g); go_on(0.1); ok(absf(f.hp / f.full - (0.66 - M.SAC.brood / 90.0)) < 0.01, "one broken in time costs her as much as six spiders: %.1f%% left" % (100.0 * f.hp / f.full))
	var many := 0; for i in 260: g.step(T); many = maxi(many, spiders().size())
	ok(many == 4 * M.SAC.brood and f.i <= at + 1, "out of the others run %d, while she waits" % many); hurt_to(f, 0.66 - M.SAC.brood / 90.0); for x: Foe in spiders(): x.hurt(1e9, g)
	go_on(0.2); ok(f.hp / f.full < 0.34 and not f.armored and f.court.stage == 2, "all of them slain costs her this whole act: her shell bursts at %.0f%%" % (100.0 * f.hp / f.full))
	# nobody strikes the brood: she comes back by herself
	f = meet("night_mother", sd); go_on(4.0); var quick := f.speed; hurt_to(f, 0.6); var t := 0.0; var from := f.i
	while t < 60.0 and f.i < from + 2: g.step(T); t += T
	ok(t < M.SAC.secs + 6.0 and f.armored, "if nobody strikes the brood she walks on after %.0f s, her shell still whole" % t)
	hurt_to(f, 0.3); go_on(0.2); ok(not f.armored and f.speed > quick * 1.3, "at her last third the shell bursts: no armor, %.2f instead of %.2f" % [f.speed, quick]); f.hurt(1e9, g); ok(not g.foes.any(func(x): return x.kind == "brood_sac"), "with her every sac that is left withers")
	g.queue.clear(); for x: Foe in g.foes.duplicate(): x.hurt(1e9, g)
	ok(g.foes.is_empty() and g.total + 1 == g.slain, "nobody is left over, the count is right: %d of %d" % [g.slain, g.total + 1])
func spiders() -> Array: return g.foes.filter(func(x): return x.kind == "spiderling")
## How much of a blow of this kind of tower he feels now, without his armor.
func told(f: Foe, id: String) -> float:
	var t := Tower.new(); t.id = id; t.d = Data.TOWERS[id]; for k: String in t.d.get("can", []): t.knows[k] = true
	var hp := f.hp; f.hp = f.full * (0.9 if f.court.stage == 0 else 0.6 if f.court.stage == 1 else 0.3); var n: float = Kings.felt(f, t, 10.0, g); f.hp = hp; t.free(); return n / 10.0
## The same money on the same land in the same night: towers of one kind, or a mixed line. Where does he fall, and how much of him is left?
const MONEY := 5200
func around(v: Vector2i, r: int) -> Array:
	var o := [v]; for k in r: for u: Vector2i in o.duplicate(): for x in 6: var w_ := Hex.next(u, x); if not w_ in o: o.append(w_)
	return o
func places(id: String, road: Array) -> Array:
	var o := []; var on := {}; for v in road: on[v] = true
	for i in range(5, road.size() - 5, 4):
		var best := []; for v: Vector2i in around(road[i], 2):
			if g.w.why_here(id, v) != "" and Hex.stand(Data.shape(id), v, 0).size() == 1: continue
			for k in range(0, 6, 1 if Data.TOWERS[id].arc < 360 else 6):
				var foot := Hex.stand(Data.shape(id), v, k); if foot.any(func(u): return on.has(u) or not g.w.h.has(u)) or g.why_not(id, v, k) != "": continue
				var n := 0; for u in Tower.cells_for(g.w, id, foot, k, Tower.reach_of(id)): n += int(on.has(u))
				if n and (best.is_empty() or n > best[0]): best = [n, v, k]
		if best: o.append([id] + best)
	# from both ends to the middle, so that the line is even along the whole road
	var q := []; for step in [8, 4, 2, 1]: for i in range(0, o.size(), step): if not o[i] in q: q.append(o[i])
	return q
func build(ids: Array, road: Array) -> int:
	var l := {}; for id in ids: l[id] = places(id, road)
	var left := MONEY; var n := 0; var some := true
	while some:
		some = false; for id: String in ids:
			var cost := 0; g.workers = 9999; for k in Data.TOWERS[id].cost.values(): cost += k
			while l[id]:
				var x: Array = l[id].pop_front(); if cost > left: break
				if g.why_not(id, x[2], x[3]) != "": continue
				g.put_tower(id, x[2], true, x[3]); left -= cost; n += 1; some = true; break
	return n
const LINES := {"mixed": ["archer", "trebuchet", "frost", "spire"], "archers": ["archer"], "mangonels": ["mangonel"], "knights": ["knight"], "frost": ["frost"], "ballistas": ["ballista"], "spires": ["spire"], "trebuchets": ["trebuchet"]}
func lines(key: String) -> void:
	var o := {}; var health := 0.0
	for name_: String in LINES:
		meet(key, 3); g.run.plan(g.day + 1).tough = STRONG; var f := meet(key, 3); g.res = {"gold": 99999, "wood": 99999, "stone": 99999, "mana": 99999}; g.rank = 4; g.workers = 9999; var n := build(LINES[name_], g.way(0, 1)); g.castle_cd = 1e9
		f.full = HEALTH[key]; f.hp = f.full; f.haste = PackedFloat32Array(); var r := watch_(f, 400.0); var at := 100.0 * f.i / maxf(f.path.size() - 1, 1); o[name_] = r.secs if f.dead and f.hp <= 0.0 else 999.0
		print("      %s, %s: %d towers, %s" % [key, name_, n, "slain after %.0f s, step %d of %d" % [r.secs, f.i, f.path.size()] if f.dead and f.hp <= 0.0 else "at the castle with %.0f%% of his health after %.0f s, %d got through" % [100.0 * f.hp / f.full, r.secs, g.through]])
	var best := "none"; for k: String in o: if k != "mixed" and (best == "none" or o[k] < o[best]): best = k
	ok(o.mixed < 400.0 and o.mixed < o[best], "%s: the mixed line has him after %.0f s, the best of one kind (%s) %s, %d of 7 not at all" % [key, o.mixed, best, "after %.0f s" % o[best] if o[best] < 999.0 else "does not", o.values().count(999.0)])
const STRONG := 5.84          ## how strong those are whom he sends. A number of this check like HEALTH: else it would change with the ninth night of the long run, on whose land it is played
const HEALTH := {"hollow_king": 6000.0, "ash_wyrm": 5500.0, "night_mother": 9000.0}
## More than one answer among the towers everybody has: each of these alone hurts him somewhere on his way.
func both(key: String) -> void:
	var says := []; var good := 0
	for id: String in ["archer", "ballista", "mangonel", "frost", "pikes", "mage", "knight", "trebuchet"]:
		if not Data.TOWERS.has(id): continue
		var f := meet(key, 3); f.hp *= 40.0; f.full = f.hp; var n := line_up(id, g.way(0, 1), 6, g.way(0, 1).size() - 4, 5); g.hp = 1e6; if n == 0: continue
		var o := watch_(f, 260.0, func(x: Foe, _t): x.woes.erase("push")); var done: float = g.towers.values().reduce(func(a, t): return a + t.dealt, 0.0); good += int(done > 0.0); says.append("%s %d (%d)" % [id, done / maxf(n, 1), n])
	ok(good >= 5, "%s: hurt by %d kinds of shared towers, each: %s" % [key, good, ", ".join(says)])
## He stays before the castle and strikes until one of the two falls.
func siege(key: String) -> void:
	var f := meet(key, 3); if key == "ash_wyrm": hurt_to(f, 0.6); go_on(4.0)
	f.i = f.path.size() - 2; f.cell = f.path[f.i]; f.on = -1; f.s = 0.5; f.frozen = 0.0; g.day = Long.NIGHTS - 1; var hp: float = g.hp; var blows := []; var t := 0.0
	while t < 20.0: 
		g.step(T); t += T
		if g.hp < hp: blows.append(snappedf(t, 0.1)); hp = g.hp
	ok(blows.size() >= 3 and not f.dead and blows[1] - blows[0] >= 2.9 and is_equal_approx(1e6 - g.hp, blows.size() * float(f.d.hit)), "%s before the castle: a blow of %d at %s, he does not leave (%.1f)" % [key, f.d.hit, blows, 1e6 - g.hp]); g.day = 8
## The same night twice is the same night; and a night begun anew finds no tower asleep.
func twice_(key: String) -> void:
	var out := []
	for k in 2:
		var f := meet(key, 5); seed(1000 + k); line_up("archer", g.way(0, 1), 6, g.way(0, 1).size() - 4); var tr := []; f.lane = 0.0; f.stop = 0.3; f.phase = 0.0
		for i in 1600: g.step(T); if i % 20 == 0: tr.append([f.cell, snappedf(f.hp, 0.1), f.court.get("stage", 0), g.foes.size(), g.towers.values().map(func(t): return t.murk)])
		out.append(tr.hash()); if k == 1: for t: Tower in g.towers.values(): t.murk = 0.0
	Kings.clear(g); ok(out[0] == out[1], "%s: the same night twice, step for step" % key); ok(g.towers.values().all(func(t): return t.murk == 1.0), "%s: when the night is over or begins anew no tower sleeps" % key)
