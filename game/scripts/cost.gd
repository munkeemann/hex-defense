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
func parts(s: String) -> void:
	var v := get_viewport(); var sun: DirectionalLight3D = g.sun; var env: Environment = g.env; var was := [v.msaa_3d, v.screen_space_aa, v.mesh_lod_threshold, v.scaling_3d_scale]; var rs := RenderingServer; var shown := []
	var all := func(names: Array, on: bool) -> void: for key in g.board.layers: for k in g.board.layers[key]: if k.get_slice("_", 0) in names: g.board.layers[key][k].transparency = 0.0 if on else 1.0; g.board.layers[key][k].set_layer_mask_value(1, on)
	var l := {"nothing": func(_on): pass, "game": func(on): g.set_process(on), "limbs": func(on): for x: Foe in g.foes: if x.ap: x.ap.active = on, "flags": func(on): for x in g.towers.values(): for q in x.aps: q.active = on, "interface": func(on): g.hud.root.visible = on, "all shadows": func(on): sun.shadow_enabled = on, "map 2048": func(on): rs.directional_shadow_atlas_set_size(4096 if on else 2048, true), "hard shadow": func(on): rs.directional_soft_shadow_filter_set_quality(rs.SHADOW_QUALITY_SOFT_MEDIUM if on else rs.SHADOW_QUALITY_HARD), "soft low": func(on): rs.directional_soft_shadow_filter_set_quality(rs.SHADOW_QUALITY_SOFT_MEDIUM if on else rs.SHADOW_QUALITY_SOFT_LOW), "one split": func(on): sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if on else DirectionalLight3D.SHADOW_ORTHOGONAL,
		"msaa": func(on): v.msaa_3d = was[0] if on else Viewport.MSAA_DISABLED, "smaa": func(on): v.screen_space_aa = was[1] if on else Viewport.SCREEN_SPACE_AA_DISABLED, "fxaa": func(on): v.screen_space_aa = was[1] if on else Viewport.SCREEN_SPACE_AA_FXAA, "msaa,smaa": func(on): v.msaa_3d = was[0] if on else Viewport.MSAA_DISABLED; v.screen_space_aa = was[1] if on else Viewport.SCREEN_SPACE_AA_DISABLED, "ssao": func(on): env.ssao_enabled = on, "glow": func(on): env.glow_enabled = on, "haze": func(on): g.light.haze.visible = on, "adjust": func(on): env.adjustment_enabled = on,
		"scale 0.77": func(on): v.scaling_3d_scale = 1.0 if on else 0.77, "scale 0.5": func(on): v.scaling_3d_scale = 1.0 if on else 0.5, "lod 5": func(on): v.mesh_lod_threshold = was[2] if on else 5.0,
		"lamps": func(on): for x in g.glow_lights: x.light_cull_mask = 0xFFFFF if on else 0; x.omni_range = x.omni_range, "clouds": func(on): for x in g.light.clouds: x.visible = on, "glint": func(on): g.light.glint.visible = on, "water": func(on): g.board.water_mi.visible = on, "waves": func(on): g.board.waves.visible = on, "plants": func(on): all.call(Board.PLANTS, on), "ground": func(on): g.board.visible = on, "scenery": func(on): g.scenery.visible = on,
		"mist": func(on): if "sheets" in g.scenery: for x in g.scenery.sheets: x.visible = on, "mountains": func(on): if "hills" in g.scenery: for x in g.scenery.hills.values(): x[0].visible = on, "far land": func(on): if "fars" in g.scenery: for x in g.scenery.fars.values(): x.transparency = 0.0 if on else 1.0; x.set_layer_mask_value(1, on), "wonders": func(on): if g.growth: g.growth.wonders.visible = on, "towers": func(on): for x in g.towers.values(): x.visible = on, "foes": func(on): for x in g.foes: x.visible = on, "hud": func(on): g.hud.visible = on, "marks": func(on): g.marks.visible = on, "fx": func(on): g.fx.visible = on}
	var base := await measure(60)
	var pick := arg("pick", "").split(",", false)
	for p in l:
		if pick and not p.replace(" ", "") in pick: continue
		l[p].call(false); var m := await measure(60); l[p].call(true); var again := await measure(60); base = range(5).map(func(i): return (base[i] + again[i]) * 0.5)          # before and after: other programs come and go
		print("  PART %-7s without %-12s card %5.2f (%+5.2f)  draw %5.2f (%+5.2f)  script %5.2f (%+5.2f)  draws %d + %d" % [s, p, m[0], m[0] - base[0], m[1], m[1] - base[1], m[3], m[3] - base[3], info(false, 2), info(true, 2)]); base = again
