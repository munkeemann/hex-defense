extends "res://scripts/runshow.gd"
## What the scripts of a night cost, part by part, and whether a night still goes as it did. No picture, no window: tools/stepcost.sh
##   --shot=run7_step11            seed 7 on day 11: 130 of all kinds who do not fall, 24 towers of all kinds at work        --foes=130  --towers=24  --n=600 frames
##   --shot=run7_trace11           the night of day 11 as it is played, frame by frame (start it with --fixed-fps 60): who fell, where and when, what each tower did, castle and gold. --jitter=1: frames of uneven length, --fast=3: and as the button for speed makes them, --hard=9: so many times their health, so that some get through, --into=file: every line of it, --peek=1: and what the dice show after every frame (it throws one itself), to find who throws one too many, --until=2700: only so many frames, --sounds=1: with sounds (each throws the dice for its pitch, and which of them are left out hangs on the real clock: then the same night never runs quite the same twice)
##   --shot=run7_hand7             day 7, the hand moves along their roads: what each new hexagon costs with some towers in it, with empty hands and with a tower picked; the arrows, the hint while the view moves, the horn. "seen" is a sum over all one sees and reads there: the same number before and after a change = nothing looks different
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
		g.workers = 99; for r in Data.RES + ["silver"]: g.res[r] = 99999
		bot.look("plain", [id]); var x: Variant = bot.best("plain", [id]); if x == null or not bot.do(x) or not x is Tower: return
func horn() -> void: g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.hud.big.visible = false; g.hud.big_sub.visible = false
func measure_step(n: int) -> void:
	var many := int(arg("foes", "130")); var N := int(arg("n", "600")); await arm(n, int(arg("towers", "24"))); horn(); g.queue.clear(); seed(5)
	var who: Array = KINDS if arg("new", "") == "" else ["goblin", "harpy", "sneak", "orc", "ironclad", "shade", "wyvern", "shaman", "necromancer", "juggernaut"]          # --new=1: flyers, sneaks, armor and healers among them
	for i in many: g.spawn([0.0, who[i % who.size()], i % g.w.land.spawn.size(), 1.0, "", "", i % 2]); var f: Foe = g.foes[-1]; f.hp = 1e7; f.full = f.hp * (1.0 + 0.2 * (i % 3)); var k := roundi(f.path.size() * (0.25 + 0.7 * (i * 37 % 100) / 100.0)); f.i = mini(k, f.path.size() - 2); f.cell = f.path[f.i]; f.place(g)
	g.hp = 1e9; for i in 40: g.step(0.05)
	g.want = g.home_view(); g.want_zoom = Daylight.PLAY; g.aim_camera(1.0); g.aim_camera(1.0); await frames(5); g.set_process(false); var dt := 1.0 / 60; var sum := {}; var worst := {}; var each := {}
	var took := func(k: String, since: int) -> void: var u := Time.get_ticks_usec() - since; sum[k] = sum.get(k, 0) + u; worst[k] = maxi(worst.get(k, 0), u); each.get_or_add(k, []).append(u)
	var crowd: Node = g.get_meta("antics") if g.has_meta("antics") else null; if crowd: crowd.set_process(false)
	await get_tree().process_frame; var before := Time.get_ticks_usec()
	for i in N:
		await get_tree().process_frame; var now := Time.get_ticks_usec(); sum["(whole)"] = sum.get("(whole)", 0) + now - before; worst["(whole)"] = maxi(worst.get("(whole)", 0), now - before); each.get_or_add("(whole)", []).append(now - before); before = now; g.hp = 1e9          # (whole) = from one frame to the next: with what the engine does for all these nodes, their clips and their places, but without the picture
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
		if crowd: t = Time.get_ticks_usec(); crowd.tick(dt); took.call("(antics)", t)
	print("STEP day %d, %d foes, %d towers of %d kinds, %d shots in the air, us a frame: average / middle / 95 of 100 / worst / 10 of 100 (the calmest: least disturbed by what else this computer does)" % [n, g.foes.size(), g.towers.size(), g.towers.values().map(func(t): return t.id).reduce(func(a, b): a[b] = true; return a, {}).size(), g.shots.size()])
	for k in each: var l: Array = each[k]; l.sort(); print("   %-8s %6d %6d %6d %6d %6d" % [k, sum[k] / N, l[N / 2], l[N * 95 / 100], worst[k], l[N / 10]])
	if arg("split", "") == "1": await split(dt)
	g.set_process(true); if crowd: crowd.set_process(true)
## Inside the step: the same calls once more, one kind after the other.
func split(dt: float) -> void:
	var a := 0; var b := 0; var c := 0; var d := 0; var N := 300; var kinds := {}; var flown := {}
	for i in N:
		g.entered.clear(); var t := Time.get_ticks_usec(); for f: Foe in g.foes.duplicate(): f.step(dt, g)
		var u := Time.get_ticks_usec(); a += u - t; t = u
		for x: Tower in g.towers.values(): var v := Time.get_ticks_usec(); x.step(dt, g); kinds[x.id] = kinds.get(x.id, 0) + Time.get_ticks_usec() - v
		u = Time.get_ticks_usec(); b += u - t; t = u; g.guard(dt); u = Time.get_ticks_usec(); c += u - t; t = u; var left: Array = g.shots.duplicate(); var still: Array = []
		for x in left: var kind: String = x.kind; var v := Time.get_ticks_usec(); g.shots.clear(); g.shots.append(x); g.fly_shots(dt); var us := Time.get_ticks_usec() - v; still.append_array(g.shots); var e: Array = flown.get_or_add(kind, [0, 0, 0, 0]); e[0] += 1; e[1] += us; if g.shots.is_empty(): e[2] += 1; e[3] += us
		g.shots.clear(); g.shots.append_array(still); u = Time.get_ticks_usec(); d += u - t
	print("   of the step: walking %d, towers %d, castle %d, shots %d   by tower: %s" % [a / N, b / N, c / N, d / N, kinds.keys().map(func(k): return "%s %d" % [k, kinds[k] / N])])
	print("   of the step, shots by kind: %s" % [flown.keys().map(func(k): var e: Array = flown[k]; return "%s %.1f in the air, %d us a frame, %d land at %d us" % [k, float(e[0]) / N, e[1] / N, e[2], e[3] / maxi(e[2], 1)])])
	var rest := {"traits": func(): Traits.step(g, dt), "blows": func(): Blows.step(g, dt), "skills": func(): g.deeds.step(g, dt), "deeds": func(): Deed.night(g, dt), "soldiers": func(): Drill.step(g, dt)}; var says := []
	for k in rest:
		var t := Time.get_ticks_usec(); for i in 100: rest[k].call()
		says.append("%s %d" % [k, (Time.get_ticks_usec() - t) / 100])
	var deeds_ := {}; for i in 300: for x: Tower in Deed.all(g): var t := Time.get_ticks_usec(); x.deed.step(dt); deeds_[x.id] = deeds_.get(x.id, 0) + Time.get_ticks_usec() - t          # one step of all, then the next, as in a night: some of them look only four times a second
	for k in deeds_: deeds_[k] /= 300
	print("   of the step, for all: %s, the deeds: %s" % [", ".join(says), deeds_]); print("   how many of each: ", g.towers.values().map(func(x): return x.id).reduce(func(o, id): o[id] = o.get(id, 0) + 1; return o, {}))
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
	await arm(n, int(arg("towers", "14"))); var r := int(arg("dice", "1")); g.sfx.quiet = arg("sounds", "") != "1"; seed(r); horn(); var log_ := PackedStringArray(); var was := {}; var k := 0; var way := 0; var hard := float(arg("hard", "1"))
	if arg("jitter", "") == "1": g.set_process(false)
	var rng := RandomNumberGenerator.new(); rng.seed = r
	while g.state == g.NIGHT and k < int(arg("until", "12000")):
		if arg("jitter", "") == "1": g._process(rng.randf_range(0.008, 0.045) * float(arg("fast", "1")))
		else: await get_tree().process_frame
		if hard != 1.0: for f: Foe in g.foes: if not was.has(f): f.hp *= hard; f.full *= hard
		k += 1; var now := {}
		for f: Foe in g.foes: now[f] = [f.kind, f.cell, snappedf(f.hp, 0.001)]; way = hash([way, f.position, f.hp, f.slow > 0.0, f.frozen > 0.0, f.now])
		for f in was: if not now.has(f): log_.append("%d %s %s" % [k, was[f], "through" if is_instance_valid(f) and f.at_gate else "slain"])
		was = now; if arg("peek", "") == "1": log_.append("%d dice %d: %d foes, %d shots, shaking %.3f, %d bursts, eye %s" % [k, randi() % 1000, g.foes.size(), g.shots.size(), g.fx.shake, g.fx.live.size(), g.cam.position])
		if k % 30 == 0 and arg("near", "") == "1": nearest()
		if k % 60 == 0: log_.append("%d hash %d shots %d gold %d castle %.3f" % [k, way, g.shots.size(), g.res.gold, g.hp])
	if crowds: say_near(n)
	for t: Tower in g.towers.values(): log_.append("%s %s level %d: %.4f" % [t.id, t.cell, t.lvl, t.dealt])
	print("TRACE seed %d day %d dice %d%s: %d frames, slain %d of %d, through %d, castle %.2f, gold %d, damage %.3f, sum %d" % [g.run.seed_, n, r, " uneven" if arg("jitter", "") == "1" else "", k, g.slain, g.total, g.through, g.hp, g.res.gold, g.towers.values().reduce(func(a, t): return a + t.dealt, 0.0), hash("\n".join(log_))])
	if arg("into", ""): FileAccess.open(arg("into", ""), FileAccess.WRITE).store_string("\n".join(log_))
## --near=1: how close together the crowd is drawn, every half second of the night: how many stand nearer to somebody than half a body is wide, on the ground and in the picture (seen 52 degrees from above), walkers, swimmers and flyers each by themselves. How wide a body is: 0.6 of the height he is drawn with (demo.gd, where).
var crowds := {}
func nearest() -> void:
	for who in 3:
		var l: Array = g.foes.filter(func(f: Foe): return not f.dead and not f.hidden and g.cam.is_position_in_frustum(f.at + f.aside) and f.whole != null and (2 if f.air else 1 if f.wet else 0) == who); if l.size() < 8: continue
		var c: Dictionary = crowds.get_or_add(["walkers", "swimmers", "flyers"][who], {"all": 0, "ground": 0, "seen": 0, "plain": 0, "leader": 0, "led": 0, "aside": 0.0, "most": 0, "sum": 0.0}); c.most = maxi(c.most, l.size())
		var at := l.map(func(f: Foe): return f.at + f.aside); var wide := l.map(func(f: Foe): return f.size * f.drawn * 0.6)
		for i in l.size():
			var on := false; var seen := false; var plain := false; var least := 9.0
			for j in l.size():
				if i == j: continue
				var d: Vector3 = at[j] - at[i]; var w: float = (wide[i] + wide[j]) * 0.25; var ground := Vector2(d.x, d.z).length(); on = on or ground < w; least = minf(least, ground / w)
				var away := Vector2(d.x, d.z * 0.788 - d.y * 0.616).length(); seen = seen or away < w; plain = plain or away < (l[i].size + l[j].size) * 0.15
			c.all += 1; c.ground += int(on); c.seen += int(seen); c.plain += int(plain); c.sum += minf(least, 3.0); c.aside = maxf(c.aside, Vector2(l[i].aside.x, l[i].aside.z).length())
			if l[i].get("leads"): c.led += 1; c.leader += int(seen)
func say_near(n: int) -> void:
	for k in crowds: var c: Dictionary = crowds[k]; print("TRACE near, night %d, %s: %d looked at, at most %d at once. Nearer than half a body: %.1f of 100 on the ground, %.1f in the picture (%.1f, if a body is as wide as the rules have him). The next one is %.2f such halves away. Drawn at most %.2f beside where the rules have him%s" % [n, k, c.all, c.most, 100.0 * c.ground / c.all, 100.0 * c.seen / c.all, 100.0 * c.plain / c.all, c.sum / c.all, c.aside, ". The captain: %d of %d times" % [c.leader, c.led] if c.led else ""])
## What a day costs whoever looks for a place. Each number: us on average / in the middle / 95 of 100 / worst.
## How they come tonight, for one frame: the signs of the land, or with --arrows=1 the arrows, dots and arrowheads.
func signs() -> void:
	Ways.arrows = arg("arrows", "") != ""; for x: Node in [g.marks, g.flight, g.swim, g.ways]: x._process(0.01)
func hand(n: int) -> void:
	await arm(n, int(arg("towers", "16"))); g.set_process(false); g.rank = 4; g.workers = 99; for r in Data.RES: g.res[r] = 99999
	g.want = g.home_view(); g.want_zoom = Daylight.PLAY; g.aim_camera(1.0); g.aim_camera(1.0); await frames(3); var on := {}; for p: Array in g.roads(): for v: Vector2i in p: on[v] = true
	var spots := []; for v: Vector2i in g.w.h: if range(6).any(func(d): return on.has(Hex.next(v, d))): spots.append(v)
	spots.sort(); var few := range(int(arg("n", "60"))).map(func(i): return spots[i * 37 % spots.size()]); var out := {}; var order := []; var seen := 0
	var took := func(k: String, us: int) -> void:
		if not out.has(k): order.append(k); out[k] = []
		out[k].append(us)
	print("STEP hand day %d, %d hexagons, %d of road, %d towers: us on average / in the middle / 95 of 100 / worst" % [n, g.w.h.size(), on.size(), g.towers.size()])
	var volcano := g.NOWHERE as Vector2i; for t: Tower in g.towers.values(): if t.id == "volcano": volcano = t.cell
	for id: String in ["archer", "drill_ring", "trebuchet", "volcano", "raise", "", "picked"]:
		g.w._stale(); if id in ["", "picked"]: g.hold(""); g.pick(volcano if id == "picked" else g.NOWHERE)
		else: g.hold(id)
		var name_ := "empty" if id == "" else id.replace("_", "")
		for i in few.size():
			g.side = i % 6; var v: Vector2i = few[i]; g.at_mouse = Hex.centre(v); g.hover = v; var t := Time.get_ticks_usec(); if id != "picked" or not g.has_method("ring_alone") or not g.ring_alone(): g.refresh_marks()
			var a := Time.get_ticks_usec() - t; var worst := a
			t = Time.get_ticks_usec(); signs(); var b := Time.get_ticks_usec() - t; g.hud.rest = 1.0; g.hud.nudge_t = 0.0; t = Time.get_ticks_usec(); g.hud.tick(0.0); var c := Time.get_ticks_usec() - t; took.call(name_, worst); took.call(name_ + "Arrows", b); took.call(name_ + "Hud", c)
			seen = hash([seen, g.why, g.red.keys(), g.hits, g.lifted, g.hud.hint.text, g.hud.spot, g.hud.spot_side, g.marks.routes.map(func(r): return [r[0], r[1]]), g.marks.strikes.multimesh.instance_count, g.marks.stripes.multimesh.instance_count, g.marks.rims.multimesh.instance_count, g.marks.steps.multimesh.instance_count, g.marks.fills.multimesh.instance_count, g.marks.beam_at if g.marks.beam.visible else null]); if "--say" in OS.get_cmdline_user_args(): print("SEEN ", name_, " ", i, " ", v, " ", seen)
			if i % 10 == 0: await frames(1)
	if arg("arrows", "") == "": for k: String in ["laidFirst", "laidAgain", "laidThird"]: var w: Ways = g.ways; w.begin(); var t := Time.get_ticks_usec(); w.finish(); took.call(k, Time.get_ticks_usec() - t); if k == "laidFirst": print("   the signs: %d ways, %d corners" % [w.whose.size(), w.at.size()])
	g.hold("trebuchet"); g.side = 0; g.hover = few[0]; g.refresh_marks(); g.hud.tick(0.0)          # the view moves, the tower stays over its hexagon
	for i in 120: g.want.x += 0.1 if i / 30 % 2 else -0.1; g.aim_camera(1.0); var t := Time.get_ticks_usec(); g.hud.tick(0.0); took.call("moving", Time.get_ticks_usec() - t); t = Time.get_ticks_usec(); signs(); took.call("arrows", Time.get_ticks_usec() - t); if i % 10 == 0: await frames(1)
	for i in 120: var t := Time.get_ticks_usec(); signs(); took.call("still", Time.get_ticks_usec() - t); if i % 10 == 0: await frames(1)          # nobody moves anything: the arrows alone
	g.hold(""); g.pick(g.NOWHERE); var q := []; for i in 5: var t := Time.get_ticks_usec(); q = g.run.muster(n); took.call("horn", Time.get_ticks_usec() - t)
	for k: String in order: var l: Array = out[k]; l.sort(); print("   %-18s %6d %6d %6d %6d" % [k, l.reduce(func(x, y): return x + y, 0) / l.size(), l[l.size() / 2], l[l.size() * 95 / 100], l[-1]])
	print("STEP seen %d, the night %d" % [seen, hash(q)])
