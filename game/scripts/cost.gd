extends "res://scripts/runshow.gd"
## What the pictures of a grown valley cost, scene by scene: tools/cost.sh 7 [--deck]          (run 7 on day 7: --shot=run7_cost7)
##   --parts        and every part of the picture switched off once, to see what it takes          --only=day,night   some scenes only (brown, grey, snow: close over such ground)          --passes   the engine's own list of its passes
##   --pick=msaa,glow   only these parts          --scripts   which scripts take their time          --n=3   so many frames for each number, for the software pictures
##   --chip=9       so many times slower the graphics chip of a Deck is taken to be, for the last column
const SCENES := ["day", "far", "near", "brown", "grey", "snow", "eve", "night", "thick", "choice"]
var vp: RID
var chip := 9.0
var _begun := 0
var warm := false
var _script := 0.0          ## ms from the start of a frame until it is drawn: all scripts, tweens and animations
func _ready() -> void: process_priority = 1 << 30
func _process(_dt: float) -> void: _script = (Time.get_ticks_usec() - _begun) / 1000.0          # without a screen nothing is drawn: then this is all there is
func cost(n: int) -> void:
	get_tree().process_frame.connect(func(): _begun = Time.get_ticks_usec()); RenderingServer.frame_pre_draw.connect(func(): _script = (Time.get_ticks_usec() - _begun) / 1000.0)
	vp = get_viewport().get_viewport_rid(); chip = float(arg("chip", "9")); var only := arg("only", ",".join(SCENES)).split(",")
	RenderingServer.viewport_set_measure_render_time(vp, true); print("COST at ", get_window().size, ", ", RenderingServer.get_video_adapter_name(), ", ", "Deck quality" if Deck.light() else "PC quality", ", steps down ", Deck.step)
	print("COST %-8s %7s %7s %7s %7s %7s %6s %6s %8s %8s %5s %6s  %s" % ["scene", "card", "draw", "setup", "script", "frame", "draws", "shad.", "tris", "shad.", "foes", "video", "a Deck's chip, guessed"])
	await day(n, false); g.hud.root.visible = true
	for s in SCENES:
		if not s in only: continue
		await scene(s)
		if not warm: warm = true; await sleep(float(arg("warm", "12")))          # the card still makes its materials ready: whatever came first looked ten times too dear
		await one(s)
		if "--parts" in OS.get_cmdline_user_args(): await parts(s)
		if "--scripts" in OS.get_cmdline_user_args(): scripts()
	RenderingServer.render_loop_enabled = false
func scene(s: String) -> void:
	RenderingServer.render_loop_enabled = false; g.light.turning = false; g.light.morning = false; g.want_yaw = 0.0
	match s:
		"day": g.light.pass_day(0.0); g.set_night(0.0); g.want = g.home_view(); g.want_zoom = Daylight.PLAY
		"far": g.light.pass_day(0.3); g.want_zoom = g.farthest(); g.want = g.w.pos(g.w.path(g.w.land.spawn[0], g.w.land.gate)[g.way(0).size() / 2])
		"brown", "grey", "snow": g.light.pass_day(0.0); g.set_night(0.0); over(s); g.want_zoom = 18.0
		"near": g.want_zoom = 16.0; g.want = g.towers.values()[0].position
		"eve": g.light.pass_day(1.0); g.want = g.home_view(); g.want_zoom = g.w.land.stand.w
		"night", "thick":          # a hundred of them who do not fall, all towers at work; night = the play view on the road's end, thick = close to where most of them are
			if g.state != g.NIGHT:
				g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; var kinds := ["goblin", "goblin", "orc", "goblin", "wolf_rider", "orc", "troll"]; g.queue.clear(); g.hud.big.visible = false; g.hud.big_sub.visible = false
				for i in 100: g.spawn([0.0, kinds[i % 7], i % g.w.land.spawn.size(), 1.0, "", "", 0]); var f: Foe = g.foes[-1]; f.hp = 1e7; f.full = f.hp; var k := roundi(f.path.size() * (0.35 + 0.6 * (i * 37 % 100) / 100.0)); f.i = mini(k, f.path.size() - 2); f.cell = f.path[f.i]; f.place(g)
				g.hp = 1e9; for i in 40: g.step(0.05)
			g.want = g.home_view(); g.want_zoom = Daylight.PLAY
			if s == "thick": g.want = g.foes[g.foes.size() / 2].position; g.want_zoom = 24.0
		"choice":
			g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.hp = 100.0; g.state = g.BUILD; g.set_night(0.0); g.light.pass_day(0.0)
			while not g.run.grows(g.day): g.day += 1
			g.state = g.LAND; g.choose_land(); await until(func(): return g.growth.choice != null); var c: Choose = g.growth.choice; await until(func(): return not c.busy and c.fresh == [null, null, null])
	g.aim_camera(1.0); g.aim_camera(1.0); await frames(3); RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await sleep(1.0)
## Walls or tops in a simpler shape, to see what the triangles cost (their colours are off then).
func reform(last: String, mesh: Mesh, back: bool) -> void:
	for key in g.board.layers: for k: String in g.board.layers[key]:
		if not k.ends_with(last) or last != "_h" and not k.begins_with("cliff"): continue
		var mm: MultiMesh = g.board.layers[key][k].multimesh; if not mm.has_meta("was"): mm.set_meta("was", mm.mesh)
		mm.mesh = mm.get_meta("was") if back else mesh
## What the land is made of: how many of each piece there are, and how many triangles that makes.
func pieces() -> void:
	var l := {}
	for key in g.board.layers: for k: String in g.board.layers[key]:
		var mm: MultiMesh = g.board.layers[key][k].multimesh; var o: Array = l.get_or_add(k, [0, 0, 0]); o[0] += mm.visible_instance_count if mm.visible_instance_count >= 0 else mm.instance_count; o[2] += 1
		if not o[1]: for s in mm.mesh.get_surface_count(): var a: Array = mm.mesh.surface_get_arrays(s); o[1] += (a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] else a[Mesh.ARRAY_VERTEX].size()) / 3
	var keys := l.keys(); keys.sort_custom(func(a, b): return l[a][0] * l[a][1] > l[b][0] * l[b][1])
	for k in keys.slice(0, 24): print("  PIECE %-14s %5d x %4d triangles = %5d k, in %d batches" % [k, l[k][0], l[k][1], l[k][0] * l[k][1] / 1000, l[k][2]])
## Which scripts take their time every frame: all nodes that have a _process, each asked 30 times.
func scripts() -> void:
	var l := {}; var busy: Array = get_tree().root.find_children("*", "", true, false).filter(func(n): return n != self and n.get_script() and n.is_processing() and n.has_method("_process"))
	for n: Node in busy:
		var t := Time.get_ticks_usec(); for i in 30: n._process(0.0001)
		var k: String = (n.get_script() as Script).resource_path.get_file() + " " + n.name.rstrip("0123456789@"); var o: Array = l.get_or_add(k, [0, 0.0]); o[0] += 1; o[1] += (Time.get_ticks_usec() - t) / 30000.0
	var keys := l.keys(); keys.sort_custom(func(a, b): return l[a][1] > l[b][1]); for k in keys.slice(0, 12): print("     script %-34s %3d x, together %.3f ms" % [k, l[k][0], l[k][1]])
	var parts_ := {"fly": func(): g.fly(0.0001), "aim_camera": func(): g.aim_camera(0.001), "step": func(): g.step(0.0001), "march": func(): g.march(0.0001), "bars": func(): g.draw_bars(), "watch": func(): g.watch(), "point": func(): g.point(), "hud.tick": func(): g.hud.tick(0.0001), "glide": func(): g.glide(0.0001), "land": func(): g.scenery.see(), "lamps": func(): g.light.lamps(0.0), "discs": func(): g.light.stand_discs()}
	for k in parts_:
		var t := Time.get_ticks_usec(); for i in 30: parts_[k].call()
		print("       of it %-12s %.3f ms" % [k, (Time.get_ticks_usec() - t) / 30000.0])
## [card, drawing thread, setup, script, whole frame] in ms, in the middle
func measure(n := 150) -> Array:
	n = int(arg("n", str(n)))          # few in software
	var l := [[], [], [], [], []]; await frames(mini(12, n)); var t := Time.get_ticks_usec()
	for k in n:
		await frames(1); var now := Time.get_ticks_usec(); l[4].append((now - t) / 1000.0); t = now
		l[0].append(RenderingServer.viewport_get_measured_render_time_gpu(vp)); l[1].append(RenderingServer.viewport_get_measured_render_time_cpu(vp)); l[2].append(RenderingServer.get_frame_setup_time_cpu()); l[3].append(_script)
	return l.map(func(x): x.sort(); return x[x.size() / 2])
func info(shadow: bool, what: int) -> int: return RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW if shadow else RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, what)
func one(s: String) -> void:
	var m := await measure(); print("COST %-8s %7.2f %7.2f %7.2f %7.2f %7.2f %6d %6d %7dk %7dk %5d %4d M  %.0f ms, %.0f pictures a second" % [s, m[0], m[1], m[2], m[3], m[4], info(false, 2), info(true, 2), info(false, 1) / 1000, info(true, 1) / 1000, g.foes.size(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576, m[0] * chip, 1000.0 / (m[0] * chip)])
## --pairs: each part off and on again every few frames, many times, while the game stands still. Only the two halves of a pair are compared: the clock of the card and other programs change slower than that.
func pairs(s: String, l: Dictionary, pick: PackedStringArray) -> void:
	g.set_process(false)
	for p in l:
		if pick and not p.replace(" ", "") in pick: continue
		for i in 3: l[p].call(false); await frames(20); l[p].call(true); await frames(20)          # everything it needs is ready
		var d := []; var with := []
		for i in int(arg("times", "24")): l[p].call(false); var off: float = await gpu(9); var no := [info(false, 2), info(true, 2), info(false, 1) / 1000, info(true, 1) / 1000]; l[p].call(true); var on: float = await gpu(9); d.append(on - off); with.append(on); if i == int(arg("times", "24")) - 1: print("  PAIR %-7s %-16s costs %+5.2f ms (half of the pairs between %+5.2f and %+5.2f) of %5.2f   draws %d + %d, without %d + %d   thousand triangles %d + %d, without %d + %d" % ([s, p] + stats(d) + [stats(with)[0], info(false, 2), info(true, 2), no[0], no[1], info(false, 1) / 1000, info(true, 1) / 1000, no[2], no[3]]))
	g.set_process(true)
func gpu(n: int) -> float:
	var a := []; await frames(int(arg("settle", "5")))
	for i in n: await frames(1); a.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
	a.sort(); return a[n / 2]
func stats(a: Array) -> Array: a = a.duplicate(); a.sort(); return [a[a.size() / 2], a[a.size() / 4], a[a.size() * 3 / 4]]
func parts(s: String) -> void:
	var v := get_viewport(); var sun: DirectionalLight3D = g.sun; var env: Environment = g.env; var was := [v.msaa_3d, v.screen_space_aa, v.mesh_lod_threshold, v.scaling_3d_scale]; var rs := RenderingServer; var shown := []
	var all := func(names: Array, on: bool) -> void: for key in g.board.layers: for k in g.board.layers[key]: if k.get_slice("_", 0) in names: g.board.layers[key][k].transparency = 0.0 if on else 1.0; g.board.layers[key][k].set_layer_mask_value(1, on)
	var l := {"nothing": func(_on): pass, "game": func(on): g.set_process(on), "limbs": func(on): for x: Foe in g.foes: if x.ap: x.ap.active = on, "flags": func(on): for x in g.towers.values(): for q in x.aps: q.active = on, "interface": func(on): g.hud.root.visible = on, "all shadows": func(on): sun.shadow_enabled = on, "map 2048": func(on): rs.directional_shadow_atlas_set_size(4096 if on else 2048, true), "hard shadow": func(on): rs.directional_soft_shadow_filter_set_quality(rs.SHADOW_QUALITY_SOFT_MEDIUM if on else rs.SHADOW_QUALITY_HARD), "soft low": func(on): rs.directional_soft_shadow_filter_set_quality(rs.SHADOW_QUALITY_SOFT_MEDIUM if on else rs.SHADOW_QUALITY_SOFT_LOW), "one split": func(on): sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if on else DirectionalLight3D.SHADOW_ORTHOGONAL,
		"msaa": func(on): v.msaa_3d = was[0] if on else Viewport.MSAA_DISABLED, "smaa": func(on): v.screen_space_aa = was[1] if on else Viewport.SCREEN_SPACE_AA_DISABLED, "fxaa": func(on): v.screen_space_aa = was[1] if on else Viewport.SCREEN_SPACE_AA_FXAA, "msaa,smaa": func(on): v.msaa_3d = was[0] if on else Viewport.MSAA_DISABLED; v.screen_space_aa = was[1] if on else Viewport.SCREEN_SPACE_AA_DISABLED, "ssao": func(on): env.ssao_enabled = on, "glow": func(on): env.glow_enabled = on, "haze": func(on): g.light.haze.visible = on, "adjust": func(on): env.adjustment_enabled = on,
		"scale 0.77": func(on): v.scaling_3d_scale = 1.0 if on else 0.77, "scale 0.5": func(on): v.scaling_3d_scale = 1.0 if on else 0.5, "lod 5": func(on): v.mesh_lod_threshold = was[2] if on else 5.0,
		"lamps": func(on): for x in g.glow_lights: x.light_cull_mask = 0xFFFFF if on else 0; x.omni_range = x.omni_range, "clouds": func(on): for x in g.light.clouds: x.visible = on, "glint": func(on): g.light.glint.visible = on, "shine": func(on): g.light.get_node("Shine").layers = int(on), "water": func(on): g.board.water_mi.visible = on, "waves": func(on): g.board.waves.visible = on, "plants": func(on): all.call(Board.PLANTS, on), "ground": func(on): g.board.visible = on, "scenery": func(on): g.scenery.visible = on,
		"mist": func(on): if "sheets" in g.scenery: for x in g.scenery.sheets: x.visible = on, "mountains": func(on): if "hills" in g.scenery: for x in g.scenery.hills.values(): x[0].visible = on, "far land": func(on): if "fars" in g.scenery: for x in g.scenery.fars.values(): x.transparency = 0.0 if on else 1.0; x.set_layer_mask_value(1, on), "wonders": func(on): if g.growth: g.growth.wonders.visible = on, "towers": func(on): for x in g.towers.values(): x.visible = on, "foes": func(on): for x in g.foes: x.visible = on, "hud": func(on): g.hud.visible = on, "marks": func(on): g.marks.visible = on, "fx": func(on): g.fx.visible = on}
	var pick := arg("pick", "").split(",", false); var twins := {}; var worn := []          # --old=<folder>: the same picture with the shaders that lie there
	if arg("old", ""):
		for n in ["haze", "plant", "tile", "far", "far_air"]: var sh := Shader.new(); sh.code = FileAccess.get_file_as_string("%s/%s.gdshader" % [arg("old", ""), n]); twins["res://shaders/%s.gdshader" % n] = sh
		var some: Array = [g.light.haze.material_override, g.board.plant_mat, g.board.tile_mat] + g.scenery.mats; for m in some: if m is ShaderMaterial and m.shader and twins.has(m.shader.resource_path) and not worn.any(func(q): return q[0] == m): worn.append([m, m.shader, twins[m.shader.resource_path]])
		print("  old shaders on ", worn.size(), " materials")
	var wild_ := func(which: Callable, on: bool) -> void: if "wild" in g.scenery: for p in g.scenery.wild.near: for c in g.scenery.wild.near[p].get_children(): if which.call(str(c.name)): c.set_layer_mask_value(1, on); c.transparency = 0.0 if on else 1.0
	l["woods"] = func(on): wild_.call(func(k): return k.begins_with("wood"), on); if "wild" in g.scenery: for p in g.scenery.wild.far: g.scenery.wild.far[p].visible = on
	l["far woods"] = func(on): if "wild" in g.scenery: for p in g.scenery.wild.far: g.scenery.wild.far[p].visible = on
	l["woods shade"] = func(on): if "wild" in g.scenery: for p in g.scenery.wild.near: for c in g.scenery.wild.near[p].get_children(): c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on and g.scenery.wild.near[p].get_meta("shade", false) and c.has_meta("tree") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	l["ruins and falls"] = func(on): wild_.call(func(k): return not k.begins_with("wood"), on); if "torrents" in g.scenery: for k in g.scenery.torrents: if k.x > 2000: for x in g.scenery.torrents[k][1]: x.visible = on
	l["wild"] = func(on): if g.growth and "wild" in g.scenery: g.scenery.wild.visible = on
	l["old shaders"] = func(on): for q in worn: q[0].shader = q[1] if on else q[2]
	for q in arg("trials", "").split(",", false):          # --trials=a,b: the ground with out/trial/a.gdshader (one file, tools/oneshader.py), each as a part of its own
		var sh := Shader.new(); sh.code = FileAccess.get_file_as_string("../out/trial/%s.gdshader" % q); var was_: Shader = g.board.tile_mat.shader; l["trial " + q] = func(on): g.board.tile_mat.shader = was_ if on else sh
	var old_ := [[0.42, 4], [0.64, 4], [0.79, 8], [0.90, 8], [1.0, 8]]; var forms := {"walls 5 rows": ["_3", Brow.side_mesh(3, 5)], "walls 3 rows": ["_3", Brow.side_mesh(3, 3)], "first wall 6": ["_1", Brow.side_mesh(1, 6)], "tops 336": ["_h", Brow.top_mesh(true, Color.WHITE, old_)], "tops 216": ["_h", Brow.top_mesh(true, Color.WHITE, Brow.RINGS)]}
	for q: String in forms: l[q] = func(on): reform(forms[q][0], forms[q][1], on)
	if "--pieces" in OS.get_cmdline_user_args(): pieces()
	var near_: float = g.want_zoom; l["old eye"] = func(on): g.want_zoom = near_ if on or near_ != Daylight.PLAY else 32.0; g.zoom = g.want_zoom; g.aim_camera(1.0)
	l["full land"] = func(on): for k in ["woods", "ruins and falls", "old shaders"]: l[k].call(on)
	if "--pairs" in OS.get_cmdline_user_args(): await pairs(s, l, pick); return
	var base := await measure(60)
	for p in l:
		if pick and not p.replace(" ", "") in pick: continue
		l[p].call(false); await sleep(float(arg("rest", "0"))); var m := await measure(60); l[p].call(true); await sleep(float(arg("rest", "0"))); var again := await measure(60); base = range(5).map(func(i): return (base[i] + again[i]) * 0.5)          # before and after: other programs come and go
		print("  PART %-7s without %-12s card %5.2f (%+5.2f)  draw %5.2f (%+5.2f)  script %5.2f (%+5.2f)  draws %d + %d" % [s, p, m[0], m[0] - base[0], m[1], m[1] - base[1], m[3], m[3] - base[3], info(false, 2), info(true, 2)]); base = again
