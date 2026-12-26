extends "res://scripts/hitshow.gd"
## The crowd in one piece and what it does (horde.gd, antics.gd): is it the same creature as before, and after every blow, entrance and moment, is everybody back where the rules have him? tools/antics.sh check
func go() -> void:
	g = get_parent(); await frames(3); g.hud.begin(); g.begin_day(false); await frames(5); road = g.way(0); g.light.turning = false; Horde.luck.seed = 3; Antics.of(g).dice.seed = 3
	if "--cost" in OS.get_cmdline_user_args(): await costs(); get_tree().quit(); return
	pieces(); reckoned(); borne(); await blows_(); await falls(); await ways(); await gate(); print("ANTICS failures: ", bad); get_tree().quit(mini(bad, 1))
func p_of(f: Foe, what: StringName) -> Vector4: var v: Variant = f.body.get_instance_shader_parameter(what); return v if v != null else Vector4.ZERO
## One part as the sheet has it: frame i of a clip.
func piece(w: Horde.Sewn, c: Array, i: int, k: int) -> Transform3D:
	var at: int = c[0] + i * w.stride + k * 3; var r := []; for q in 3: r.append(Horde.sheet.get_pixel((at + q) % Horde.SHEET, (at + q) / Horde.SHEET))
	return Transform3D(Vector3(r[0].r, r[1].r, r[2].r), Vector3(r[0].g, r[1].g, r[2].g), Vector3(r[0].b, r[1].b, r[2].b), Vector3(r[0].a, r[1].a, r[2].a))
## Sewn together every kind stands as its parts do.
func pieces() -> void:
	var took := []; var told := {}; var off := {}; var none := []; var seams := {}
	for k: String in Data.FOES:
		Models.scene("units", k); var since := Time.get_ticks_usec(); var w := Horde.whole(k); took.append((Time.get_ticks_usec() - since) / 1000); if w == null: none.append(k); continue
		var n := Models.make("units", k); g.add_child(n); var ap := Models.anim(n); var l := []; for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): l.append(m)
		var order := []; walk_through(n, order); var worst := 0.0
		for clip: String in ap.get_animation_list():
			if clip in ["idle", "attack"]: continue
			ap.play(clip); var c: Array = w.clips[clip]; for i in range(0, absi(c[1]), 5):
				ap.seek(minf(i / float(c[2]), ap.get_animation(clip).length), true); for q in order.size(): var a: Transform3D = n.global_transform.affine_inverse() * order[q].global_transform; var b := piece(w, c, i, q); for v in [Vector3.ZERO, Vector3(0, 0.3, 0), Vector3(0.2, 0, 0.2)]: worst = maxf(worst, (a * v).distance_to(b * v)); if worst > 0.03 and not k in told: told[k] = [clip, i, c, order[q].name, a, b]
		off[k] = worst
		for m: String in w.clips:
			var c: Array = w.clips[m]; if c[1] == c[3] or c[1] < 0: continue
			var last := 0.0; for q in order.size(): last = maxf(last, (piece(w, c, c[1] - 1, q) * Vector3(0, 0.2, 0)).distance_to(piece(w, w.clips.walk, c[3] - 1, q) * Vector3(0, 0.2, 0)))
			seams[k + " " + m] = last
		n.queue_free()
	ok(none.is_empty(), "every kind is in one piece %s" % [none]); var most: float = off.values().max(); if told: print("     ", told)
	ok(most < 0.03, "and stands as its parts do: %.4f off at most (%s)" % [most, off.keys()[off.values().find(most)]])
	var s: float = seams.values().max() if seams else 0.0; ok(seams.size() >= 18 and s < 0.004, "%d small moments, each ends in the plain walk (%.4f off)" % [seams.size(), s]); print("     how tall their models are: %s" % [Horde.sewn.keys().map(func(k): return "%s %.2f" % [k, Horde.sewn[k].tall if Horde.sewn[k] else 0.0])]); print("     triangles near and far: ", Horde.sewn.keys().filter(func(k): return Horde.sewn[k] != null).map(func(k): return "%s %s" % [k, Horde.sewn[k].tris])); print("     the sheet of poses: %d of %d rows; sewing took %s ms" % [Horde.row, Horde.ROWS, took])
func walk_through(n: Node, l: Array) -> void:
	for c in n.get_children():
		if c is MeshInstance3D: l.append(c)
		walk_through(c, l)
## The same as carried() in foe_pose.gdshaderinc, without his own way of walking: where a point of him is.
func carried(v: Vector3, tall: float, b: Vector4, r: Vector4, clock: float) -> Vector3:
	var t := (clock - b.w) * r.z; var way_ := int(r.w + 0.5); if b.w <= 0.0 or t < 0.0 or (way_ < 2 or way_ == 3) and t >= 1.0: return v
	var ease_ := func(k: float) -> float: return 1.0 - (1.0 - k) * (1.0 - k)
	if way_ == 3: return v + Vector3(b.x, b.y, b.z) * (1.0 - ease_.call(minf(t, 1.0)))
	var far := Vector2(b.x, b.z).length(); var way := Vector2(b.x, b.z) / far if far > 0.0001 else Vector2(0, 1); var axis := Vector3(way.y, 0.0, -way.x); var mid := Vector3(0, tall * 0.5, 0); var air := 0.6 if way_ == 0 else 0.75 if way_ == 1 else 1.0; var q := minf(t / air, 1.0); var s: float; var lean := 0.0; var lift := 4.0 * q * (1.0 - q)
	if way_ == 0: s = ease_.call(t / 0.2) if t < 0.2 else 1.0 - smoothstep(0.2, 1.0, t); lean = s
	elif way_ == 1: s = 1.0 - ease_.call(q); lean = sin(3.1416 * minf(t * 1.05, 1.0))
	else: s = q; var x := clampf((t - 1.0) / 0.45, 0.0, 1.0); lift += 0.5 * x * (1.0 - x)
	v = (v - mid).rotated(axis, TAU * r.y * q) + mid; v = v.rotated(axis, r.x * lean); var down := clampf((t - air) / 0.35, 0.0, 1.0); var squash := sin(3.1416 * down) * minf(b.y / tall, 1.0) * 0.22; v.y *= 1.0 - squash
	return v + Vector3(b.x * s, b.y * lift, b.z * s)
func home(f: Foe) -> bool: var h := f.whole.tall; return [Vector3.ZERO, Vector3(0, h, 0), Vector3(0.2, h * 0.5, 0.1)].all(func(v): return carried(v, h, p_of(f, &"blow"), p_of(f, &"reel"), Horde.clock).distance_to(v) < 0.0001) and f.model.position.distance_to(f.aside) < 0.0001 and absf(f.model.rotation.x) + absf(f.model.rotation.z) < 0.0001
## Every kind, every strength of blow: how far it throws him, and that he never jumps from one frame to the next.
func reckoned() -> void:
	clear(); fight(); var a := Antics.of(g); var far := {}; var leap := 0.0; var back := true; var who := ""
	for k: String in Data.FOES:
		var f := one(k, road.size() / 2, 0.5, 50.0); f.under = false; f.seen = true; var h := f.whole.tall; far[k] = 0.0
		for high: float in [0.0, 0.1, 0.55]: for share: float in [0.0, 0.2, 0.9]:
			f.reel_end = 0.0; f.body.set_instance_shader_parameter(&"blow", Vector4.ZERO); a.blow(f, Vector2(0.4, 0.3), high, share); var b := p_of(f, &"blow"); var r := p_of(f, &"reel"); var was: Array = [Vector3.ZERO, Vector3(0, h, 0)]; var secs := 1.0 / r.z
			for i in ceili(secs * 60) + 3:
				for q in 2:
					var v: Vector3 = [Vector3.ZERO, Vector3(0, h, 0)][q]; var p := carried(v, h, b, r, b.w + i / 60.0); var go_ := p.distance_to(was[q]); was[q] = p; if go_ > leap: leap = go_; who = k
					if q == 0: far[k] = maxf(far[k], p.length())
			back = back and was[0].length() < 0.0001 and was[1].distance_to(Vector3(0, h, 0)) < 0.0001
		a.blow(f, Vector2(0.4, 0.3), 0.5, 0.9)
	ok(back, "after every blow the paint puts him back into his place, to the dot"); ok(leap < 0.42, "nobody jumps: %.2f from one frame to the next at most (%s)" % [leap, who]); ok(far.goblin > far.orc and far.orc > far.troll and far.troll < 0.35 and far.values().max() < 2.1, "small ones are thrown, great ones jerk: %s" % [far.keys().map(func(k): return "%s %.2f" % [k, far[k]])]); clear()
## Eyes, torch, ring and bar go with the body: is the place they are given (Antics.bears) the one the paint gives it?
func placed(f: Foe, v: Vector3) -> Vector3:
	v = Vector3(v.x, v.y * Antics.squeezed, v.z).rotated(Vector3.UP, f.face + Antics.turned) * f.model.scale.x; var k := floorf(Antics.over / 8.0); var d := k * TAU / 256.0
	return v.rotated(Vector3(sin(d), 0.0, -cos(d)), Antics.over - k * 8.0) + Antics.moved
func borne() -> void:
	clear(); fight(); var a := Antics.of(g); var off := 0.0; var who := ""; var far := 0.0; var off2 := 0.0; var who2 := ""; var far2 := 0.0; var ends := true; var told := {}; var rough := {}
	for k: String in Data.FOES:
		var f := one(k, road.size() / 2, 0.5, 50.0); f.under = false; f.wet = false; f.seen = true; f.face = 0.7; f.model.scale *= 1.2; var h := f.whole.tall; var size := f.model.scale.x; var points := [Vector3(0, 0.83 * h, -0.2 * h), Vector3(0.2 * h, h, 0.2 * h), Vector3.ZERO]
		for i in 12:
			f.reel_end = 0.0; f.push = Vector4.ZERO; f.sway = Vector4.ZERO; f.strays = 0.0
			if i < 8: a.blow(f, Vector2(0.4, 0.3).rotated(i * 0.8), 0.07 * i, 0.1 * i)
			else: a.enters(f)
			if f.sway.z <= 0.0: continue
			for q in 40:
				var now: float = f.push.w + (q + 0.5) / 40.0 / f.sway.z; if not Antics.bears(f, now): ends = false; continue
				for v: Vector3 in points: var it := (carried(v, h, f.push, f.sway, now) * size).rotated(Vector3.UP, f.face); var d := it.distance_to(placed(f, v)) / size; far = maxf(far, it.distance_to((v * size).rotated(Vector3.UP, f.face))); if d > off: off = d; who = "%s %s %d" % [k, "blow" if i < 8 else "gate", q]
			ends = ends and f.strays >= f.push.w + 1.0 / f.sway.z - 0.001 and (f.shown != "walk" or not Antics.bears(f, f.push.w + 1.001 / f.sway.z)); a.moods.clear(); f.shows("walk", 0.0, false)
		f.push = Vector4.ZERO; f.sway = Vector4.ZERO; var n := Models.make("units", k); var order := []; walk_through(n, order); var trunk := -1; for w: String in ["Rider", "Body"]: for q in order.size(): if order[q].name == w: trunk = q
		n.free(); told[k] = f.whole.bends.keys(); if trunk < 0: continue
		for c: String in f.whole.bends:
			f.shows(c, 0.0, false); ends = ends and f.strays == INF; var l: Array = f.whole.clips[c]; var plain: Array = f.whole.clips.walk if Antics.MOODS.get(k, {}).has(c) else l
			for i in absi(l[1]) - 1:
				var both: Array[Transform3D] = []; for q in 2: both.append(piece(f.whole, l, i + q, trunk) * piece(f.whole, plain, (i + q) % (plain[1] if plain[1] > 0 else 1), trunk).affine_inverse())
				f.off = i + 0.5 - Horde.clock * f.fps; Antics.bears(f, Horde.clock)
				for v: Vector3 in points:
					var it: Vector3 = ((both[0] * v + both[1] * v) * 0.5 * size).rotated(Vector3.UP, f.face); var d := it.distance_to(placed(f, v)) / size; far2 = maxf(far2, it.distance_to((v * size).rotated(Vector3.UP, f.face)))
					if d > 0.12: rough[[k, c, i]] = maxf(rough.get([k, c, i], 0.0), snappedf(d, 0.01))
					elif d > off2: off2 = d; who2 = "%s %s %d" % [k, c, i]
			f.shows("walk", 0.0, false)
	ok(rough.size() <= 6 and rough.values().all(func(x): return x < 0.5), "halfway between two frames of the wildest swings a little more, for the paint cuts that corner: %s" % rough)
	ok(off < 0.12, "eyes and torch fly with him: %.3f off at most (%s), on ways of up to %.2f" % [off, who, far]); ok(off2 < 0.12, "and bow, hop and strike with him: %.3f off at most (%s), on ways of up to %.2f" % [off2, who2, far2]); ok(ends, "and only as long as he is away"); print("     clips they go along with: ", told); clear()
func run_for(secs: float) -> void:
	g.set_process(false)
	while secs > 0.0: g.step(1.0 / 60); g.draw_bars(); await frames(1); secs -= 1.0 / 60
## Real blows on real walkers, at once and twice their pace.
func blows_() -> void:
	clear(); await frames(2); fight(); g.hp = INF; for i in Data.FOES.size(): var k: String = Data.FOES.keys()[i]; var f := one(k, 2 + i % maxi(road.size() / 2 - 4, 1), 0.3, 500.0); f.haste = PackedFloat32Array(); f.haste.resize(road.size()); f.haste.fill(2.0 if i % 2 else 1.0); f.on = -1
	g.look = g.foes[0].at; g.zoom = 60.0; g.want = g.look; g.want_zoom = 60.0; g.aim_camera(1.0); await run_for(0.5); var stay := {}; for f: Foe in g.foes: f.seen = true; stay[f] = f.progress()
	var wrong := []; for f: Foe in g.foes: if f.now == "walk" and f.speed > 0.1 and absf(f.fps - f.clip[2] * (f.speed / f.gait) * f.haste[f.i] * f.step_) > 0.02: wrong.append([f.kind, f.fps])
	ok(wrong.is_empty(), "legs go with the pace, also at twice of it %s" % [wrong]); var felt := 0
	for f: Foe in g.foes: f.reel_end = 0.0; g.fx.jolt(f, Vector2(1, 0.4), 0.5, 0.5, 0.4); f.hurt(f.full * 0.3, g)
	g.step(1.0 / 60); for f: Foe in g.foes: felt += int(f.reel_end > Horde.clock)
	ok(felt >= Antics.MOST, "%d of %d answer in one frame" % [felt, g.foes.size()]); ok(g.fx.jolts.keys().all(func(id): return instance_from_id(id).whole == null), "the effects move no model of the crowd any more")
	await run_for(3.0); for f: Foe in g.foes: f.reel_end = minf(f.reel_end, Horde.clock) if f.reel_end - Horde.clock < 0.9 else f.reel_end
	await run_for(1.0); var out_: Array = g.foes.filter(func(f): return Horde.clock >= f.reel_end and not f.wet and not home(f)); ok(out_.is_empty(), "four seconds later all are back in their places %s" % [out_.map(func(f): return [f.kind, f.model.position, f.model.rotation])])
	var stuck_: Array = g.foes.filter(func(f): return f.speed > 0.1 and stay.has(f) and f.progress() > stay[f] - 0.5 * f.speed); ok(stuck_.is_empty(), "and all have walked on %s" % [stuck_.map(func(f): return f.kind)]); clear(); await frames(3)
## Whoever falls is gone soon, however he fell and however many fall at once.
func falls() -> void:
	var left := {}; var most := 0
	for id in ["mangonel", "frost", "archer", "cannon", "quake", "boiling_oil"]:
		var k: String = Data.TOWERS.keys().filter(func(q): return q == id or Data.TOWERS[q].kind == id)[0] if Data.TOWERS.has(id) or Data.TOWERS.values().any(func(d): return d.kind == id) else "archer"; clear(); await frames(2); var at := ground(k); if at.is_empty(): continue
		var t := raise(k, at); fight(); g.set_process(false); var l := []; for i in 60: var f := one(Data.FOES.keys()[i % Data.FOES.size()], 2 + i % (road.size() - 4), 0.5); f.seen = true; f.wet = i >= 20 and f.kind in ["newtling", "orc_raft", "river_troll"]; l.append(f)          # some of them die in the water
		await frames(2); for f: Foe in l: g.by = t; g.fx.jolt(f, Vector2(1, 0), 0.4, 0.5); if not f.dead: f.hurt(1e9, g)
		g.by = null; for i in 60 * 5: await frames(1); most = maxi(most, Antics.of(g).bodies.filter(func(x): return is_instance_valid(x[0]) and Horde.clock - x[1] < x[2]).size())
		left[k] = l.filter(func(f): return is_instance_valid(f)).map(func(f): return f.kind) + Antics.of(g).bodies
	ok(left.values().all(func(n): return n.is_empty()), "five seconds after sixty have fallen nobody is left: %s" % left); ok(most <= Antics.BODIES + 1, "never more than %d bodies lie there and do not burn" % most)
## Every small moment ends by itself, and he walks on in step.
func ways() -> void:
	clear(); await frames(2); fight(); g.set_process(false); var a := Antics.of(g); var l := []; for k: String in Data.FOES: var f := one(k, road.size() / 2, 0.5, 9.0); f.speed = maxf(f.speed, 0.1); f.seen = true; f.beats(1.0); l.append(f)
	a.next_mood = INF; var began := 0; for f: Foe in l: for n in ["enter", "dance", "taunt"]: if f.knows(n): a.mood(f, n, f.frame() if n != "enter" else 0.0); began += int(n == "taunt")
	await frames(60 * 8); var late: Array = l.filter(func(f): return f.shown != "walk" or f.frame() > f.clip[1]); ok(began >= 18 and late.is_empty() and a.moods.is_empty(), "%d moments, all are over: %s" % [began, late.map(func(f): return [f.kind, f.shown, f.frame(), f.clip])])
	for f: Foe in l: f.reel_end = 0.0; a.enters(f)
	for i in 60 * 4: g.draw_bars(); await frames(1)
	g.draw_bars(); var left := 0; for i in g.feet.multimesh.visible_instance_count: left += int(g.foot_nums[i * 16 + 6] != 0.0 or g.foot_nums[i * 16 + 10] != 0.0)
	ok(g.feet.multimesh.visible_instance_count > 5 and left == 0, "and so are the rings, eyes and torches of all %d" % g.feet.multimesh.visible_instance_count); ok(l.all(func(f): return f.shown == "walk" and home(f)), "all have come out of the gate and stand in their places"); for f: Foe in l: f.reel_end = 0.0
	a.next_mood = 0.0
	var most := 0; for i in 60 * 20: await frames(1); most = maxi(most, a.moods.size())
	ok(most > 0 and most <= Antics.MOODS_AT_ONCE, "of themselves %d at most do something at once" % most); clear(); await frames(3)
## At the gate the blow lands where the rules have it: twelve frames after he drew back.
func gate() -> void:
	clear(); fight(); g.set_process(false); g.hp = 1e6; var f := one("orc", road.size() - 1, 0.9, 9.0); var hp: float = g.hp; var at := -1.0; var i := 0; while g.hp == hp and i < 200: at = f.frame() if f.shown == "attack" else -1.0; g.step(1.0 / 60); await frames(1); i += 1
	ok(absf(at - 12.0) < 1.6, "at the castle his blow lands in frame %.1f of it" % at); await frames(90); ok(not is_instance_valid(f), "and he is gone"); clear(); await frames(3)
## What each part of it takes among 130 of them, in microseconds: the calmest of many tries, and the one in the middle. tools/antics.sh cost; with --parts --still behind it: what the same moments took when they were made of parts.
func costs() -> void:
	clear(); fight(); g.set_process(false); var a := Antics.of(g); a.set_process(false); var kinds := ["goblin", "orc", "goblin", "skeleton", "wolf_rider", "ironclad", "goblin", "troll", "shaman", "harpy"]; var l: Array[Foe] = []; var old := "--parts" in OS.get_cmdline_user_args()
	for k: String in kinds: Horde.whole(k); Models.scene("units", k)
	for i in 130: l.append(one(kinds[i % kinds.size()], 2 + i % (road.size() - 4), 0.5)); l[-1].seen = true
	await frames(10); g.look = l[60].at; g.zoom = 60.0
	var say := func(what: String, each: Array) -> void: each.sort(); print("COST %-58s %6d %6d" % [what, each[0], each[each.size() / 2]])
	print("COST %-58s %6s %6s" % ["microseconds, made of parts as before" if old else "microseconds, in one piece", "calm", "middle"])
	var t: int; var n := []
	for i in 200: t = Time.get_ticks_usec(); for_all_clips(l); n.append(Time.get_ticks_usec() - t)
	say.call("their clips, every frame", n); n = []; a.next_mood = INF; a.saw.clear()
	for i in 200: t = Time.get_ticks_usec(); a.tick(1.0 / 60); n.append(Time.get_ticks_usec() - t)
	say.call("the watch over the crowd, every frame", n); n = []
	for i in 60:
		for f in l: f.reel_end = 0.0; f.struck = 0.0
		g.fx.jolts.clear(); for k in 12: g.fx.jolt(l[(i * 7 + k * 11) % 130], Vector2(1, 0.3), 0.3, 0.5, 0.4)
		t = Time.get_ticks_usec(); if old: g.fx._process(1.0 / 60)
		else: a.feel()
		n.append(Time.get_ticks_usec() - t)
	say.call("1 twelve blows in one frame", n); g.fx.jolts.clear(); n = []; await frames(3)
	for i in 60: var f := one(kinds[i % kinds.size()], 5, 0.5); f.seen = true; await frames(1); g.foes.erase(f); t = Time.get_ticks_usec(); f.fall(); n.append(Time.get_ticks_usec() - t)
	say.call("2 one of them falls", n); n = []
	for i in 60: t = Time.get_ticks_usec(); var f := one(kinds[i % kinds.size()], 5, 0.5); n.append(Time.get_ticks_usec() - t); g.foes.erase(f); f.queue_free()
	say.call("3 one of them is made", n); n = []
	for i in 60: a.saw = [[l[i].at, 5.5], [l[i + 60].at, 3.2]]; t = Time.get_ticks_usec(); a.glance(); n.append(Time.get_ticks_usec() - t)
	say.call("3 heads turn, seven times a second at most", n); n = []
	for i in 60: t = Time.get_ticks_usec(); a.enters(l[i]); n.append(Time.get_ticks_usec() - t)
	say.call("4 one of them comes out of the gate", n); n = []; a.moods.clear(); a.lands.clear(); for f in l: f.reel_end = 0.0; f.now = "walk"; if f.whole: f.shows("walk", 0.0, false)
	for i in 60: a.moods.clear(); t = Time.get_ticks_usec(); a.fancy(); n.append(Time.get_ticks_usec() - t)
	say.call("4 a small moment begins, twice a second", n); n = []; a.moods.clear(); for i in 4: a.fancy()
	for i in 60: t = Time.get_ticks_usec(); a.mind(); n.append(Time.get_ticks_usec() - t)
	say.call("4 the watch over four of them, every frame", n); a.moods.clear()
	for many in [0, 12, 40]:
		n = []
		for i in 100:
			for k in l.size(): l[k].strays = 0.0; if k < many: l[k].reel_end = 0.0; a.blow(l[k], Vector2(0.4, 0.3), 0.4, 0.4)
			t = Time.get_ticks_usec(); g.draw_bars(); n.append(Time.get_ticks_usec() - t)
		say.call("bars, rings, eyes and torches; so many are away: %d" % many, n)
func for_all_clips(l: Array[Foe]) -> void: for f in l: if f.ap: f.ap.advance(1.0 / 60)
