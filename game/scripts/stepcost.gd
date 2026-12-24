extends "res://scripts/runshow.gd"
## What the scripts of a night cost, part by part, and whether a night still goes as it did. No picture, no window: tools/stepcost.sh
##   --shot=run7_step11            seed 7 on day 11: 130 of all kinds who do not fall, 24 towers of all kinds at work        --foes=130  --towers=24  --n=600 frames
##   --shot=run7_trace11           the night of day 11 as it is played, frame by frame (start it with --fixed-fps 60): who fell, where and when, what each tower did, castle and gold. --jitter=1: frames of uneven length, --fast=3: and as the button for speed makes them, --hard=9: so many times their health, so that some get through, --into=file: every line of it
const KINDS := ["goblin", "goblin", "orc", "goblin", "wolf_rider", "orc", "troll", "orc", "goblin", "lich"]
func _ready() -> void: Engine.max_fps = 0
func arm(n: int, many: int) -> void:
	await day(n, false); g.hud.root.visible = true; g.quiet = true; g.rank = 4
	var have := {}; for t: Tower in g.towers.values(): have[t.id] = true
	var ids := Data.TOWER_IDS.filter(func(id): return not have.has(id)); ids.reverse()
	for id: String in ids: build_one(id)
	for k in 48: if g.towers.size() < many: build_one(Data.TOWER_IDS[(k * 5) % Data.TOWER_IDS.size()])
	for t: Tower in g.towers.values(): g.workers = 99; if t.lvl < 3 and t.cell.x % 2: g.upgrade(t)
	g.quiet = false; g.begin_day(); await frames(3)
func build_one(id: String) -> void:
	for i in 12:
		g.workers = 99; for r in Data.RES: g.res[r] = 99999
		bot.look("plain", [id]); var x: Variant = bot.best("plain", [id]); if x == null or not bot.do(x) or not x is Tower: return
func horn() -> void: g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.hud.big.visible = false; g.hud.big_sub.visible = false
func measure_step(n: int) -> void:
	var many := int(arg("foes", "130")); var N := int(arg("n", "600")); await arm(n, int(arg("towers", "24"))); horn(); g.queue.clear(); seed(5)
	var who: Array = KINDS if arg("new", "") == "" else ["goblin", "harpy", "sneak", "orc", "ironclad", "shade", "wyvern", "shaman", "necromancer", "juggernaut"]          # --new=1: flyers, sneaks, armor and healers among them
	for i in many: g.spawn([0.0, who[i % who.size()], i % g.w.land.spawn.size(), 1.0, "", "", i % 2]); var f: Foe = g.foes[-1]; f.hp = 1e7; f.full = f.hp * (1.0 + 0.2 * (i % 3)); var k := roundi(f.path.size() * (0.25 + 0.7 * (i * 37 % 100) / 100.0)); f.i = mini(k, f.path.size() - 2); f.cell = f.path[f.i]; f.place(g)
	g.hp = 1e9; for i in 40: g.step(0.05)
	g.want = g.home_view(); g.want_zoom = Daylight.PLAY; g.aim_camera(1.0); g.aim_camera(1.0); await frames(5); g.set_process(false); var dt := 1.0 / 60; var sum := {}; var worst := {}; var each := {}
	var took := func(k: String, since: int) -> void: var u := Time.get_ticks_usec() - since; sum[k] = sum.get(k, 0) + u; worst[k] = maxi(worst.get(k, 0), u); each.get_or_add(k, []).append(u)
	for i in N:
		await get_tree().process_frame; g.hp = 1e9
		for f: Foe in g.foes: if f.i >= f.path.size() - 3: f.i = int(f.path.size() * 0.3); f.s = 0.0; f.cell = f.path[f.i]; f.at_gate = false          # round and round
		if arg("pan", "") == "1": g.want.x += 0.1 * (1.0 if i / 60 % 2 else -1.0)
		var t := Time.get_ticks_usec(); g.fly(dt); took.call("fly", t); var all := t
		t = Time.get_ticks_usec(); g.step(dt); took.call("step", t)
		t = Time.get_ticks_usec(); g.march(dt); took.call("march", t)
		t = Time.get_ticks_usec(); g.draw_bars(); took.call("bars", t)
		t = Time.get_ticks_usec(); g.watch(); took.call("watch", t)
		t = Time.get_ticks_usec(); g.point(); g.glide(dt); took.call("point", t)
		t = Time.get_ticks_usec(); g.hud.tick(dt); took.call("hud", t); took.call("ALL", all)
		t = Time.get_ticks_usec(); g.fx._process(0.0); took.call("(fx)", t)
	print("STEP day %d, %d foes, %d towers of %d kinds, %d shots in the air, us a frame: average / middle / 95 of 100 / worst" % [n, g.foes.size(), g.towers.size(), g.towers.values().map(func(t): return t.id).reduce(func(a, b): a[b] = true; return a, {}).size(), g.shots.size()])
	for k in each: var l: Array = each[k]; l.sort(); print("   %-8s %6d %6d %6d %6d" % [k, sum[k] / N, l[N / 2], l[N * 95 / 100], worst[k]])
	if arg("split", "") == "1": await split(dt)
	g.set_process(true)
## Inside the step: the same calls once more, one kind after the other.
func split(dt: float) -> void:
	var a := 0; var b := 0; var c := 0; var d := 0; var N := 300; var kinds := {}
	for i in N:
		g.entered.clear(); var t := Time.get_ticks_usec(); for f: Foe in g.foes.duplicate(): f.step(dt, g)
		var u := Time.get_ticks_usec(); a += u - t; t = u
		for x: Tower in g.towers.values(): var v := Time.get_ticks_usec(); x.step(dt, g); kinds[x.id] = kinds.get(x.id, 0) + Time.get_ticks_usec() - v
		u = Time.get_ticks_usec(); b += u - t; t = u; g.guard(dt); u = Time.get_ticks_usec(); c += u - t; t = u; g.fly_shots(dt); u = Time.get_ticks_usec(); d += u - t
	print("   of the step: walking %d, towers %d, castle %d, shots %d   by tower: %s" % [a / N, b / N, c / N, d / N, kinds.keys().map(func(k): return "%s %d" % [k, kinds[k] / N])])
	print("   how many of each: ", g.towers.values().map(func(x): return x.id).reduce(func(o, id): o[id] = o.get(id, 0) + 1; return o, {}))
	for x: Tower in g.towers.values():          # one blow of each kind, five times: what the frame of a blow costs
		if kinds.get(x.id, -1) == -2: continue
		var blow := 0; var look_ := 0; var play_ := 0
		for i in 5:
			var t := Time.get_ticks_usec(); x.choose(g); look_ += Time.get_ticks_usec() - t; if not x.choose(g): x.cells[g.foes[i].cell] = 0
			t = Time.get_ticks_usec(); g.tower_fires(x); blow += Time.get_ticks_usec() - t; t = Time.get_ticks_usec(); x.play("fire"); play_ += Time.get_ticks_usec() - t; for k in 40: g.fly_shots(0.05)
			await get_tree().process_frame
		kinds[x.id] = -2; print("   one blow %-10s %5d   choosing %d   its motion %d" % [x.id, blow / 5, look_ / 5, play_ / 5])
	var parts_ := {"rate": func(f): f.rate(), "along": func(f): g.w.along(f.path, f.i, f.s), "place": func(f): f.place(g, dt), "nothing": func(_f): pass, "moving": func(f): f.position = f.at, "turning": func(f): f.model.rotation.y = f.face}
	for k in parts_:
		var t := Time.get_ticks_usec(); for i in 50: for f: Foe in g.foes: parts_[k].call(f)
		print("   %-8s %d" % [k, (Time.get_ticks_usec() - t) / 50])
	var wrong := 0; var hid := 0; var stale := 0; for i in 30: g.watch()          # is it still right who stands behind land? Asked the slow way, from the sky down
	for f: Foe in g.foes: if f.seen: var h: bool = g.behind_land(f.at + Vector3(0, 0.15, 0), f.cell); hid += int(h); wrong += int(h != g.behind_land(f.at + Vector3(0, 0.15, 0), f.cell, g.crest())); stale += int(h != f.behind)
	print("   behind land: %d, told wrongly %d, not up to date %d" % [hid, wrong, stale])
	var all: Node = load("res://scripts/cost.gd").new(); all.g = g; add_child(all); all.scripts(); all.queue_free()
## A night to its end, written down.
func trace(n: int) -> void:
	await arm(n, int(arg("towers", "14"))); var r := int(arg("dice", "1")); seed(r); horn(); var log_ := PackedStringArray(); var was := {}; var k := 0; var way := 0; var hard := float(arg("hard", "1"))
	if arg("jitter", "") == "1": g.set_process(false)
	var rng := RandomNumberGenerator.new(); rng.seed = r
	while g.state == g.NIGHT and k < 60 * 200:
		if arg("jitter", "") == "1": g._process(rng.randf_range(0.008, 0.045) * float(arg("fast", "1")))
		else: await get_tree().process_frame
		if hard != 1.0: for f: Foe in g.foes: if not was.has(f): f.hp *= hard; f.full *= hard
		k += 1; var now := {}
		for f: Foe in g.foes: now[f] = [f.kind, f.cell, snappedf(f.hp, 0.001)]; way = hash([way, f.position, f.hp, f.slow > 0.0, f.frozen > 0.0, f.now])
		for f in was: if not now.has(f): log_.append("%d %s %s" % [k, was[f], "through" if is_instance_valid(f) and f.at_gate else "slain"])
		was = now
		if k % 60 == 0: log_.append("%d hash %d shots %d gold %d castle %.3f" % [k, way, g.shots.size(), g.res.gold, g.hp])
		if k % 900 == 0: g.power.star = 0.0; if g.foes: g.cast("star", g.foes[0].cell); var f: Foe = g.foes[-1] ; if f.i + 2 < f.path.size(): g.power.barrier = 0.0; g.cast("barrier", f.path[f.i + 1])
	for t: Tower in g.towers.values(): log_.append("%s %s level %d: %.4f" % [t.id, t.cell, t.lvl, t.dealt])
	print("TRACE seed %d day %d dice %d%s: %d frames, slain %d of %d, through %d, castle %.2f, gold %d, damage %.3f, sum %d" % [g.run.seed_, n, r, " uneven" if arg("jitter", "") == "1" else "", k, g.slain, g.total, g.through, g.hp, g.res.gold, g.towers.values().reduce(func(a, t): return a + t.dealt, 0.0), hash("\n".join(log_))])
	if arg("into", ""): FileAccess.open(arg("into", ""), FileAccess.WRITE).store_string("\n".join(log_))
