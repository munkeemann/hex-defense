extends "res://scripts/game.gd"
## Shows grown land without the game round it, for pictures and measurements: tools/grown.sh <names> [WxH] [seed]
##   p8hero_eve,p8play,p8play3_night   p<pieces> + hero | play | play<n> (over the n-th piece) | whole | home, + _eve | _night (day without either)
##   film8 = the ninth piece rising, a picture every 0.35 s;  dig9 = holes beside high water and on far land, before and after;  time = how long frames take while 14 pieces are added;  gpu14 = what one frame costs the graphics card at 14 pieces
var grow_: Grow
var o := {}
var r := RandomNumberGenerator.new()
var out := "/tmp"
var hour_ := "day"
var eye := []
var grown: Grown
var mid_ := Vector2.INF          # the middle of the floor of the last piece
func arg(k: String, none: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--" + k + "="): return a.get_slice("=", 1)
	return none
func _ready() -> void:
	if arg("ahead", "") != "": Grown.prepare(); OS.delay_msec(int(arg("ahead", "")))
	Steady.begin(); out = arg("out", "/tmp"); var s := int(arg("seed", "11")); r.seed = s; swift = true; RenderingServer.render_loop_enabled = false
	var t := Time.get_ticks_msec(); o = Grown.open(Grow.new(s)); grow_ = o.grow; w = o.world; board = Grown.Ground.new(); add_child(board); board.setup(w); board.road = lanes(w); print("a new run ", Time.get_ticks_msec() - t, " ms"); t = Time.get_ticks_msec()
	marks = Marks.new(); add_child(marks); marks.setup(board); fx = Fx.new(); add_child(fx); sfx = Sfx.new(); sfx.quiet = true; add_child(sfx); hud = null
	grown = Grown.new(); grown.extra = o.extra; scenery = grown; w.land.notch = Grown.notch_of(w.land); stage(); castle.rotation.y = Hex.dir_yaw(Hex.dir_to(w.land.castle, w.land.door)); print("first land shown ", Time.get_ticks_msec() - t, " ms, ", grown.job, " dearest step ", grown.slow)
	grown.taken.connect(gates_move); state = BUILD; light.vista = 0.0; light.turning = false; go.call_deferred()
## The paths the paving follows, by the world that is asked.
func lanes(x: World) -> Array:
	var l := []; for m in grow_.mouths(): l.append(Grow.way(x, grow_.milestones(m)))
	l.append([x.land.gate, x.land.door]); return l
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, n]); print("SHOT ", n, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
func choice() -> Array: var off := grow_.offers(); var card := off[r.randi() % off.size()]; var at := grow_.places(card); var a: Array = at[r.randi() % mini(at.size(), 6)]; return [card, a[0], a[1], a[2]]
func next_piece() -> Grow.Piece:
	var off := grow_.offers(); var card := off[r.randi() % off.size()]; var want := arg("card", ""); if want != "" and grow_.places(want.replace("_", " "), true): card = want.replace("_", " ")
	mid_ = Vector2.ZERO; var at := grow_.places(card); var a: Array = at[r.randi() % mini(at.size(), 6)]; var p := grow_.add(card, a[0], a[1], a[2]);  var k := 0; for v in p.land.h: if p.land.h[v] < 3: mid_ += Hex.centre(v); k += 1
	mid_ /= maxi(k, 1); print("  piece ", grow_.log.size(), ": ", card, " ", a, " ", p.cells.size(), " hexagons"); return p
func gates_now() -> void:
	for i in gates.size(): gates[i].queue_free()
	for l in gate_lamps: glow_lights.erase(l); l.queue_free()
	gates.clear(); gate_lamps.clear(); stage_new()
	for i in gates.size(): wake(i, true)
func awake(_i: int) -> bool: return true
## What the game does when "taken" comes: the gate that is closed now goes, the others move up, new ones come.
func gates_move(p: Grow.Piece) -> void:
	var old := []; var kept: Array = w.land.spawn.map(func(v): return Vector2(w.pos(v).x, w.pos(v).z)); var i := gates.size() - 1
	while i >= 0:
		if not Vector2(gates[i].position.x, gates[i].position.z) in kept: old.append(gates[i]); gates.remove_at(i); glow_lights.erase(gate_lamps[i]); gate_lamps[i].queue_free(); gate_lamps.remove_at(i)
		i -= 1
	var n := gates.size(); stage_new(); grown.gates(old, gates.slice(n))
	for k in gates.size(): wake(k, true)
## Pieces up to n, at once.
func up_to(n: int) -> void:
	while grow_.log.size() < n: var t := Time.get_ticks_usec(); grown.add(next_piece(), lanes); grown.finish_now(); print("    drawn in ", (Time.get_ticks_usec() - t) / 1000, " ms, dearest step ", grown.slow); grown.slow = [0, ""]; await frames(1)
	gates_now()
func hour(h: String) -> void: hour_ = h; light.turning = false; light.day_part = 1.0 if h == "eve" else 0.25; light.day_want = light.day_part; set_night(1.0 if h == "night" else 0.0)
func over(i: int) -> Vector2: return Hex.centre(Grow.cell_of(grow_.gates[i].cell)) + Vector2(0, 9)
func aim_camera(_k: float) -> void:
	if eye.is_empty(): eye = Grown.play_view(w.land.look, 38.0)
	cam.fov = eye[2]; cam.position = eye[0]; cam.look_at(eye[1]); env.ssao_enabled = false
func _process(_dt: float) -> void: aim_camera(1.0)
func pose_eye(s: String) -> void:
	var n := grow_.log.size()
	if s.contains("hero"): eye = Grown.hero_view(w, n)
	elif s.contains("whole"): var b: Rect2 = w.land.box; eye = [Vector3(b.get_center().x, maxf(b.size.x, b.size.y * 1.35) * 1.3, b.get_center().y + 30.0), Vector3(b.get_center().x, 0, b.get_center().y), 45.0]; cam.far = 900
	elif s.contains("far"): var g := over(grow_.last.gates[0]); eye = Grown.play_view(g, Grown.play_far(w))
	elif s.contains("fall"): eye = Grown.play_view(Hex.centre(w.land.falls[-1].foot) if w.land.falls else w.land.look, 22.0)
	elif s.contains("choice"): eye = Grown.choice_view(over(grow_.last.gates[0]) - Vector2(0, 9))
	elif s.contains("home"): eye = Grown.play_view(w.land.look, 38.0)
	else:
		var x := RegEx.create_from_string("play([0-9]+)").search(s); eye = Grown.play_view(over(int(x.get_string(1))) if x else mid_ if mid_ != Vector2.INF else w.land.look, 44.0)
	aim_camera(1.0)
func go() -> void:
	await frames(2); var list := arg("shot", "p0hero").split(","); var sd := arg("seed", "11"); var size := arg("size", ""); if size != "": get_window().mode = Window.MODE_WINDOWED; get_window().size = Vector2i(int(size.get_slice("x", 0)), int(size.get_slice("x", 1))); await frames(3)
	for s in list:
		var n := RegEx.create_from_string("^[a-z]+([0-9]+)").search(s); var pieces := int(n.get_string(1)) if n else 0
		if s.begins_with("film"): await film(pieces, s); continue
		if s.begins_with("dig"): await holes(pieces, s); continue
		if s.begins_with("time"): await times(); continue
		if s.begins_with("gpu"): await gpu(pieces); continue
		if s.begins_with("test"): await test(pieces); continue
		await up_to(pieces); grown.sun_now.x = INF; hour("eve" if s.contains("_eve") else "night" if s.contains("_night") else "day"); pose_eye(s); light.stand_discs(); await frames(3); await snap("g%s_%s" % [sd, s])
	get_tree().quit()
## Holes beside a lake or brook, from near and from afar: before, just after the order, and when all is still.
func holes(n: int, s: String) -> void:
	await up_to(n); hour("day"); var g := board as Grown.Ground; var v := Vector2i(999, 999)
	for q: Vector2i in g.wet:
		for k in 6: var u := Hex.next(q, k); if v.x == 999 and g.bh.has(u) and not g.wet.has(u) and w.h[u] == g.wet[q] and w.h[u] > 0 and not w.occ.has(u) and not g.ways.has(u) and w.feat.get(u, "") == "": v = u
	if v.x == 999: print("no high water here"); return
	var line: Array[Vector2i] = [v]; for k in 6: var u := Hex.next(v, k); if g.bh.has(u) and not g.wet.has(u) and not g.ways.has(u) and w.feat.get(u, "") == "": line.append(u)
	var brook: Array = extra_brook(); if brook: line.append(brook[brook.size() / 2])
	for part in ["a", "b", "c"]:
		if part == "b": for u in line: w.set_level(u, maxi(w.h[u] - 2, 0)); board.shift(u, func(_e): pass)
		if part == "b": await frames(4)
		if part == "c": await get_tree().create_timer(2.0).timeout
		for far in [20.0, 122.0]:
			if part == "b" and far > 50.0: continue
			eye = Grown.play_view(Hex.centre(v), far); aim_camera(1.0); await frames(4); await snap("g%s_%s%s_%s" % [arg("seed", "11"), s, "far" if far > 50.0 else "", part])
	print("  dug ", line)
func extra_brook() -> Array: return (grown.extra.get("brook", []) as Array).filter(func(v): return w.h[v] > 0 and not board.ways.has(v))
func film(n: int, s: String) -> void:
	await up_to(n); hour("eve" if s.contains("_eve") else "night" if s.contains("_night") else "day"); var p := next_piece(); eye = Grown.play_view(mid_ + Vector2(0, 4), 58.0)
	if s.contains("hero"): pose_eye("hero")
	aim_camera(1.0); await frames(3); await snap("g%s_%s_a" % [arg("seed", "11"), s]); grown.add(p, lanes); grown.set_process(false)
	grown.clock = Grown.GATHER; grown._from = grown.job.mouth; grown.tell(Vector4(grown._from.x, grown._from.y, -1.0, grown.num), Vector4(grown.job.mid.x, grown.job.mid.y, grown.job.far, 0.82)); await frames(2); await snap("g%s_%s_b" % [arg("seed", "11"), s])
	WorkerThreadPool.wait_for_task_completion(grown.task); print("  on the thread, ms: ", grown.job.took); grown._hand_over(); while grown.todo: grown._next()
	grown.see(); var k := 0
	gates_move(p)
	for t in [0.44, 0.6, 0.78, 0.95, 1.3, 1.7, 2.1]: grown.show_at(t); await frames(2); await snap("g%s_%s_c%d" % [arg("seed", "11"), s, k]); k += 1
	grown._done(); await frames(2); await snap("g%s_%s_d" % [arg("seed", "11"), s]); grown.set_process(true)
## Real time: every frame while land is added, as the player would feel it.
func times() -> void:
	RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); hour("day"); eye = Grown.play_view(w.land.look, 44.0); await frames(120); var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	for n in 14:
		eye = Grown.play_view(Hex.centre(w.land.spawn[-1]) + Vector2(0, 2), 44.0); await frames(60); var want: Array = choice(); await frames(2); var all := []; var worst := [0, ""]; grown.slow = [0, ""]; var b := Time.get_ticks_usec(); grown.grow(grow_, want[0], want[1], want[2], want[3], lanes); var first := Time.get_ticks_usec() - b; var prev := Time.get_ticks_usec(); var begun := Time.get_ticks_msec(); var stood := 0
		while grown.busy:
			var st := grown.stage_; grown.ran.clear(); await frames(1); var now := Time.get_ticks_usec(); all.append(now - prev); if st == 3 and stood == 0: stood = Time.get_ticks_msec() - begun
			if now - prev > worst[0]: worst = [now - prev, "stage %d, script %.1f, card %.1f" % [st, Performance.get_monitor(Performance.TIME_PROCESS) * 1000, RenderingServer.viewport_get_measured_render_time_gpu(vp)]]
			if now - prev > 9000 and arg("why", "") != "":
				var c := {}; for x in grown.ran: c[x] = c.get(x, 0) + 1
				print("    slow frame ", (now - prev) / 1000.0, " stage ", st, " clock ", grown.clock, " ", c)
			prev = Time.get_ticks_usec()
		all.sort(); print("GROW %2d  order %.1f ms, rises after %d ms; %d frames, middle %.1f ms, 99 of 100 under %.1f, worst %.1f (%s), over 12 ms: %d; dearest step %.1f ms %s" % [n + 1, first / 1000.0, stood, all.size(), all[all.size() / 2] / 1000.0, all[all.size() * 99 / 100] / 1000.0, all[-1] / 1000.0, worst[1], all.filter(func(x): return x > 12000).size(), grown.slow[0] / 1000.0, grown.slow[1]])
	RenderingServer.render_loop_enabled = false
func ok(what: String, yes: bool) -> void: print("ok   " if yes else "FAIL ", what)
static func count_of(b: Board) -> Dictionary:
	var o := {}
	for k in b.layers: for n in b.layers[k]: var c: int = b.layers[k][n].multimesh.visible_instance_count; if c > 0: o[[k, n]] = c
	return o
## Land laid piece by piece must be the same as the same land laid at once from a save, and the calls must do what they promise.
func test(n: int) -> void:
	await up_to(n - 1); var got := [0, 0]; grown.taken.connect(func(_p): got[0] += 1); grown.risen.connect(func(_p): got[1] += 1); var p := next_piece(); var had := w.h.size(); grown.add(p, lanes); ok("busy at once", grown.busy and w.h.size() == had)
	while grown.stage_ != 3: await frames(1)
	ok("world and board know the new land when it begins to rise", got == [1, 0] and w.h.size() == had + p.land.h.size() and board.bh.size() == w.h.size()); await frames(4); grown.skip(); await frames(3); ok("skip() ends it (%s, stage %d, clock %.2f, %d still rising)" % [got, grown.stage_, grown.clock, grown.rising.size()], not grown.busy and got == [1, 1] and grown.rising.is_empty())
	var a := count_of(board); var save_ := grow_.save(); var o2 := Grown.open(save_); var w2: World = o2.world; w2.land.notch = w.land.notch; ok("the same world from the save", w2.h == w.h and w2.occ == w.occ and w2.feat == w.feat and w2.land.tarn_level == w.land.tarn_level and w2.land.beyond == w.land.beyond)
	var b2 := Grown.Ground.new(); add_child(b2); b2.setup(w2); b2.road = board.road; var g2 := Grown.new(); g2.extra = o2.extra; add_child(g2); g2.setup(b2); var c := count_of(b2); var bad := 0
	for k in a: if a[k] != c.get(k, 0) and k[1] != "core": bad += 1; if bad < 6: print("     ", k, " ", a[k], " / ", c.get(k, 0))
	for k in c: if not a.has(k): bad += 1; if bad < 6: print("     ", k, " none / ", c[k])
	ok("laid piece by piece = laid at once (%d batches, %d differ)" % [c.size(), bad], bad == 0); var odd := []; for q in [[g2.hills, grown.hills], [grown.hills, g2.hills], [g2.torrents, grown.torrents], [grown.torrents, g2.torrents]]: odd.append(q[0].keys().filter(func(k): return not q[1].has(k)))
	ok("the same mountains and falls %s" % ("" if odd == [[], [], [], []] else str(odd)), g2.hills.keys().size() == grown.hills.keys().size() and g2.torrents.keys().size() == grown.torrents.keys().size()); ok("the same river map (%d %d water, %d %d stones)" % [b2.land.current.size(), board.land.current.size(), b2.land.stones.size(), board.land.stones.size()], b2.land.current.size() == board.land.current.size() and b2.land.stones.size() == board.land.stones.size())
	var wet: Array = board.land._deep.keys().filter(func(v): return board.bh.has(v)); board.land.touch([wet[0]], true); await frames(2); ok("a touched river is drawn again without trouble", not board.land._dirty); b2.queue_free(); g2.queue_free()
	# the piece worked out on the thread, and skipped at once
	var c2 := choice(); var t := Time.get_ticks_msec(); grown.grow(grow_, c2[0], c2[1], c2[2], c2[3], lanes); await frames(1); grown.skip(); while grown.busy: await frames(1)
	t = Time.get_ticks_msec() - t; ok("skip() pressed at once: the land stands after %d ms" % t, t < 1500 and got == [2, 2] and grow_.log.size() == n + 1); await frames(2)
	# land that was dug and put back looks as before, and so does all water beside it
	var g := board as Grown.Ground; var was := count_of(board); var dug := []
	for q: Vector2i in g.wet: for k in 6: var u := Hex.next(q, k); if dug.size() < 3 and g.aloft(q) and g.bh.has(u) and not g.wet.has(u) and not w.occ.has(u) and not g.ways.has(u) and w.feat.get(u, "") == "" and w.h[u] == g.wet[q] and dug.all(func(o): return Hex.dist(o, u) > 6): dug.append(u)
	var far: Array = g.bh.keys().filter(func(v): return not g.wet.has(v) and w.h[v] > 1 and w.feat.get(v, "") == "" and not g.ways.has(v)); if far: dug.append(far[far.size() / 2])
	var seen_ := 0
	for u: Vector2i in dug:
		var h: int = w.h[u]; w.set_level(u, h - 1); board.shift(u, func(_e): pass); await get_tree().create_timer(0.9).timeout; var i: int = (g.chunks[g.chunk_of(u)] as Array).find(u); var y: float = g.fars[g.chunk_of(u)].multimesh.get_instance_transform(i).basis.y.y
		seen_ += int(absf(y - (h - 1) * Hex.LEVEL - 2.66) < 0.01); w.set_level(u, h); board.shift(u, func(_e): pass); await get_tree().create_timer(0.9).timeout
	await frames(20); var now := count_live(board); var before_ := was; bad = 0
	for k in before_: if now.get(k, 0) != before_[k] and k[1] != "core": bad += 1; if bad < 6: print("     ", k, " ", before_[k], " / ", now.get(k, 0))
	ok("%d hexagons dug (beside lakes and brooks too) and filled again: %d batches differ; far columns followed in %d" % [dug.size(), bad, seen_], bad == 0 and seen_ == dug.size())
static func count_live(b: Board) -> Dictionary:
	var o := {}
	for k in b.layers: for n in b.layers[k]: var c: int = Array(b.who[b.layers[k][n].multimesh]).filter(func(x): return x >= 0).size(); if c > 0: o[[k, n]] = c
	return o
func gpu(n: int) -> void:
	await up_to(n); RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	for s in ["home", "play", "play%d" % (grow_.gates.size() / 2), "far", "hero", "home_eve", "hero_eve", "play_night", "hero_night"]:
		hour("eve" if s.contains("_eve") else "night" if s.contains("_night") else "day"); pose_eye(s); await frames(50); var gt := 0.0; var ct := 0.0; var t0 := Time.get_ticks_usec()
		for k in 120: await frames(1); gt += RenderingServer.viewport_get_measured_render_time_gpu(vp); ct += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		print("GPU %2d pieces %-11s card %.2f ms, draw thread %.2f ms, whole frame %.2f ms, %d draws, %d triangles" % [n, s, gt / 120, ct / 120, (Time.get_ticks_usec() - t0) / 120000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	RenderingServer.render_loop_enabled = false
