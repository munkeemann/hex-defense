extends Node
## Takes true pictures of the game on the invisible Linux screen: --shot=title,build,night... Files go to /tmp/hex_<name>.png
var g: Node3D
var out := "/tmp"          ## --out=folder
func _ready() -> void: run.call_deferred()
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func snap(n: String) -> void:
	if "--where" in OS.get_cmdline_user_args(): where(n)
	if "--alone" in OS.get_cmdline_user_args(): await alone(n)
	var t0 := Time.get_ticks_msec(); RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/hex_%s.png" % [out, n]); print("DRAWS ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " TRIS ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)); print("SHOT ", n, " at ", Time.get_ticks_msec(), " ", Time.get_ticks_msec() - t0, " ms")
## --alone: the interface once on black and once on white, nothing of the world behind it, for tools/cover.py that measures how much of the picture the panels hide
func alone(n: String) -> void:
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; var was: int = g.cam.cull_mask; g.cam.cull_mask = 0; g.cam.environment = e
	for k: String in ["black", "white"]: e.background_color = Color.BLACK if k == "black" else Color.WHITE; RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, n, k])
	g.cam.cull_mask = was; g.cam.environment = null
	for l: Label in g.hud.root.find_children("*", "Label", true, false): if l.is_visible_in_tree() and l.text.strip_edges() != "" and l.modulate.a > 0.01: print("TYPE %.1f %s" % [l.get_theme_font_size("font_size") * l.get_global_transform().get_scale().y * get_viewport().get_final_transform().get_scale().y, l.text.replace("\n", " / ")])
## --where: also writes down where every enemy and every building stands in the picture, [kind, x, y of its foot, height, width] in dots, for tools that measure how well one sees them
func where(n: String) -> void:
	var l := []; var put := func(kind: String, at: Vector3, tall: float, wide: float) -> void: if not g.cam.is_position_behind(at): var a: Vector2 = g.cam.unproject_position(at); var b: Vector2 = g.cam.unproject_position(at + Vector3(0, tall, 0)); var c: Vector2 = g.cam.unproject_position(at + g.cam.global_basis.x * wide); l.append([kind, a.x, a.y, a.y - b.y, c.x - a.x])
	for f: Foe in g.foes: if f.visible and not f.dead: put.call(f.kind, f.global_position, f.size * f.scale.y, f.size * 0.6)
	for t: Tower in g.towers.values(): put.call("tower", t.global_position, t.tall, t.body * 1.6)
	FileAccess.open("%s/where_%s.json" % [out, n], FileAccess.WRITE).store_string(JSON.stringify(l))
func sleep(s: float) -> void: await get_tree().create_timer(s).timeout
var lifted := []          ## the towers of stock() that are level 2
func show_list(l: String) -> Array:
	var o := []
	for s: String in l.split("/"): var q := s.split(","); var v := Vector2i(int(q[1]), int(q[2])); var at := room_near(q[0], v, []) if q.size() < 6 else [v, int(q[5])]; o.append([q[0], at[0].x, at[0].y, int(q[3]), at[1], q[4]])
	return o
## The land names one hexagon for a big tower and no turn: the nearest ground for all of it that no other building of the list wants. [cell, turn]
func room_near(id: String, v: Vector2i, wanted: Array) -> Array:
	var near: Array = g.w.h.keys().filter(func(u): return Hex.dist(u, v) <= 3); near.sort_custom(func(a, b): return Hex.dist(a, v) < Hex.dist(b, v))
	for u in near: for c in 6:
		if g.why_not(id, u, c) == "" and not Hex.stand(Data.shape(id), u, c).any(func(x): return x != v and x in wanted): return [u, c]
	return [v, 0]
func stock(day: int) -> void:
	## a handsome, sensible valley
	g.day = day; g.res = {"gold": 9000, "wood": 4000, "stone": 4000, "mana": 3000}; g.workers = 60; g.rank = 4; g.quiet = true
	var shown: Array = Valley.SHOW.slice(0, 1 if Array(OS.get_cmdline_user_args()).any(func(a): return a.contains("bare")) else 99 if day == 2 else (11 if day == 1 else 0)); lifted = []          # "bare" anywhere in the call: one tower only, so that the enemy comes through
	for a in OS.get_cmdline_user_args(): if a.begins_with("--show="): shown = show_list(a.substr(7)); lifted = []          # --show=axes,21,16,4,aba,2/kettle,...: these towers instead (name, hexagon, level, picks or -, turn or none)
	for p in shown:
		var v := Vector2i(p[1], p[2]); var c: int = p[4] if p.size() > 4 else 0
		if p.size() < 5 and Data.size(p[0]) > 1: var at := room_near(p[0], v, shown.map(func(q): return Vector2i(q[1], q[2]))); v = at[0]; c = at[1]
		var y: String = g.why_not(p[0], v, c)
		if y != "": print("skip ", p, " ", y); continue
		g.use(p[0], v, c)
		if p[3] > 1: lifted.append(v)
		if p.size() > 5 and g.towers.has(v): var t: Tower = g.towers[v]; t.picks = Array(String(p[5]).split("", false)) if p[5] != "-" else []; t.lvl = p[3]; t.aim_cells(g.w); t.show_level(); lifted.erase(v)
	g.quiet = false; g.day = day; g.res = {"gold": 240, "wood": 85, "stone": 60, "mana": 30}; g.workers = 3
	for t in g.towers.values():
		if t.cell in lifted: t.lvl = 2; t.show_level(); t.aim_cells(g.w)
func run() -> void:
	if DisplayServer.get_name() != "headless": get_window().mode = Window.MODE_WINDOWED          # not maximised: the size that was asked for
	RenderingServer.render_loop_enabled = false; Engine.max_fps = 30; g = get_parent(); g.mouse = Vector2(-9000, 500); await frames(3); var list: PackedStringArray
	for a in OS.get_cmdline_user_args(): if a.begins_with("--shot="): list = a.substr(7).split(",")
	for a in OS.get_cmdline_user_args(): if a.begins_with("--out="): out = a.substr(6)
	for a in OS.get_cmdline_user_args():         # --size=1600x900: the game opens maximised, a picture has the size that was asked for (the cost test keeps the full window, so its numbers stay comparable)
		if a.begins_with("--size="): var win := get_window(); win.mode = Window.MODE_WINDOWED; win.size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1))); await frames(3)
	if "perf" in list:          # --shot=perf : how long the game's own work takes each frame, day and night 3
		g.hud.begin(); stock(2); g.begin_day(false); await frames(20)
		for part in ["day", "night"]:
			if part == "night": g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.state = g.NIGHT; g.queue = g.queue.map(func(q): return [q[0] * 0.3, q[1], q[2]])
			for k in 150: await frames(1)
			var worst := 0; var sum := 0; g.set_process(false)
			for k in 90: var t := Time.get_ticks_usec(); g._process(1.0 / 60); g.marks._process(1.0 / 60); t = Time.get_ticks_usec() - t; sum += t; worst = maxi(worst, t); await frames(1)
			g.set_process(true); print("PERF ", part, ": average ", sum / 90, " us, worst ", worst, " us, foes ", g.foes.size(), " nodes ", get_tree().get_node_count())
			var a := Time.get_ticks_usec(); Engine.max_fps = 0; await frames(60); print("     whole frame without drawing: ", (Time.get_ticks_usec() - a) / 60, " us")
			Engine.max_fps = 30
		get_tree().quit(); return
	if "hover" in list:         # --shot=hover : what one frame costs when the hand moves to another hexagon, for every tool, over the whole land on day 3 and over the roads alone (there every corner)
		g.hud.begin(); stock(2); g.begin_day(false); g.set_process(false); g.res = {"gold": 9000, "wood": 4000, "stone": 4000, "mana": 3000}; await frames(5); print("HOVER over ", g.w.h.size(), " hexagons, ", g.towers.size(), " towers standing; one frame each, in microseconds")
		var on := {}; for k in g.routes_on(2): for v in g.way(k[0], k[1], k[2]): on[v] = true
		var sum := func(l): return l.reduce(func(a, b): return a + b, 0) / maxi(l.size(), 1)
		for id in ["", "archer", "ballista", "knight", "trebuchet", "bastion", "colossus", "farm", "raise", "lower"]:
			if id != "": g.hold(id)
			for part in [["land", g.w.h.keys(), [-1]], ["roads", on.keys(), range(6) if Data.size(id) > 1 else [-1]]]:
				var first := []; var most := []; var wait := []; var arrows := []; g.w._stale()
				for v: Vector2i in part[1]: for c in part[2]:
					g.side = maxi(c, 0); g.hover = v; g.at_mouse = Hex.centre(v); var t := Time.get_ticks_usec(); g.refresh_marks(); t = Time.get_ticks_usec() - t; first.append(t); var worst := t; var n := 0
					t = Time.get_ticks_usec(); g.marks._process(0.0); arrows.append(Time.get_ticks_usec() - t); most.append(worst); wait.append(n); if first.size() % 60 == 0: await frames(1)
				most.sort(); wait.sort(); arrows.sort(); print("  %-8s %-6s %4d looks: first frame %4d on average; dearest frame %4d on average, 19 of 20 under %4d, worst %4d, over 2 ms: %d; frames until the roads are drawn: %.1f, at most %d; the arrows on them (marks.gd, each frame) %4d on average, worst %4d" % [id if id != "" else "no tool", part[0], first.size(), sum.call(first), sum.call(most), most[most.size() * 95 / 100], most[-1], most.filter(func(x): return x > 2000).size(), sum.call(wait.map(func(x): return x * 100)) / 100.0, wait[-1], sum.call(arrows), arrows[-1]])
			if id != "": g.hold(id)
		var big: Array = load("res://scripts/smoke.gd").ground_for(g.w, "big"); var spot := Vector2i(big[0], big[1]); var up := []; var down := []          # and a click that builds or takes down
		for k in 6: var t := Time.get_ticks_usec(); g.use("knight", spot, big[2]); up.append(Time.get_ticks_usec() - t); await frames(3); t = Time.get_ticks_usec(); g.remove(spot); down.append(Time.get_ticks_usec() - t); await frames(3)
		print("  a click that builds: ", up, ", that takes down: ", down); get_tree().quit(); return
	if "hitch" in list:         # --shot=hitch : plays the start of day and night in real time and lists every frame a player would feel as a freeze
		RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await frames(30); g.hud.begin(); stock(2); g.begin_day(false)
		var begin := Time.get_ticks_msec(); var prev := Time.get_ticks_usec(); var slow := []; var n := 0; var dry: Vector2i = g.w.h.keys().filter(func(v): return Hex.dist(v, Valley.TRY.tower) < 7 and g.why_not("raise", v) == "")[-3]; var far := g.board.around([dry]).filter(func(v): return not g.board.on_road(v) and g.why_not("archer", v) == "") as Array; g.workers = 30
		var acts := {1500: func(): g.hold("archer"), 2200: func(): g.pick(Vector2i(Valley.SHOW[0][1], Valley.SHOW[0][2])), 3000: func(): g.hold(""),
			7500: func(): print("raise the ground ", dry, g.use("raise", dry)), 11000: func(): print("lower it ", g.use("lower", dry)), 14500: func(): print("build ", far, g.use("archer", far[0])), 17500: func(): g.remove(far[0]),
			22000: func(): g.start_night()}
		while Time.get_ticks_msec() - begin < 60000:
			var now := Time.get_ticks_msec() - begin; var what := ""
			for k in acts.keys(): if now >= k: var t1 := Time.get_ticks_usec(); acts[k].call(); acts.erase(k); what = " (order %d, itself %.1f ms)" % [k, (Time.get_ticks_usec() - t1) / 1000.0]; print("  ", what)
			var was := [g.foes.size(), g.slain, ceili(g.hp), g.shots.size(), g.board.lift.size(), g.board.tidy.size()]; var built: Array = range(6, 11).map(func(k): return RenderingServer.get_rendering_info(k)); var kids: Array = g.fx.get_children(); await frames(1); var t := Time.get_ticks_usec(); n += 1
			if t - prev > 16000: slow.append("      pipelines %s, new effects %s" % [range(6, 11).map(func(k): return RenderingServer.get_rendering_info(k) - built[k - 6]), g.fx.get_children().filter(func(x): return not x in kids).map(func(x): return x.get_class() + (" " + x.text if x is Label3D else ""))])
			if t - prev > 16000: slow.append("%.1fs %d ms%s  foes %d>%d slain %d>%d castle %d>%d shots %d>%d moving %d>%d tidy %d, script %.1f ms, draw %.1f ms" % [now / 1000.0, (t - prev) / 1000, what, was[0], g.foes.size(), was[1], g.slain, was[2], ceili(g.hp), was[3], g.shots.size(), was[4], g.board.lift.size(), was[5], Performance.get_monitor(Performance.TIME_PROCESS) * 1000, RenderingServer.get_frame_setup_time_cpu() + RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid())])
			prev = t
		print("HITCH ", n, " frames, average ", "%.1f" % (60000.0 / n), " ms, over 16 ms: ", slow.size()); for x in slow: print("   ", x)
		get_tree().quit(); return
	if "gpuparts" in list:      # --shot=gpuparts : what each part of the picture costs in the play view (switched off one after another)
		RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); g.hud.begin(); stock(2); g.begin_day(false); g.light.pass_day(1.0); var vp2 := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp2, true); await frames(400)
		g.want = Vector3(Valley.LOOK.x, 0.5, Valley.LOOK.y); g.want_zoom = Daylight.PLAY; g.aim_camera(1.0); await frames(200)
		var show_only := func(names: Array, on: bool) -> void:
			for key in g.board.layers: for k in g.board.layers[key]: if k.get_slice("_", 0) in names or names == ["*"]: g.board.layers[key][k].transparency = 0.0 if on else 1.0; g.board.layers[key][k].set_layer_mask_value(1, on)
		var parts := {"nothing": func(_on): pass, "all": func(_on): pass, "ssao": func(on): g.env.ssao_enabled = on, "glow": func(on): g.env.glow_enabled = on, "blend": func(on): g.sun.directional_shadow_blend_splits = on, "ssao low": func(on): RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM if on else RenderingServer.ENV_SSAO_QUALITY_LOW, true, 0.5, 2, 50, 300), "soft": func(on): RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM if on else RenderingServer.SHADOW_QUALITY_SOFT_LOW), "haze": func(on): g.light.haze.visible = on, "glint": func(on): g.light.glint.visible = on, "shadows": func(on): g.sun.shadow_enabled = on, "msaa": func(on): get_viewport().msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED, "smaa": func(on): get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if on else Viewport.SCREEN_SPACE_AA_DISABLED, "lod 1": func(on): get_viewport().mesh_lod_threshold = 2.5 if on else 1.0, "lod 4": func(on): get_viewport().mesh_lod_threshold = 2.5 if on else 4.0, "small shadow map": func(on): RenderingServer.directional_shadow_atlas_set_size(4096 if on else 2048, true), "3k shadow map": func(on): RenderingServer.directional_shadow_atlas_set_size(4096 if on else 3072, true), "far shadow": func(on): g.sun.directional_shadow_max_distance = 96.0 if on else 80.0, "water": func(on): g.board.water_mi.visible = on, "waves": func(on): g.board.waves.visible = on, "scenery": func(on): g.scenery.visible = on, "lamps": func(on): for l in g.glow_lights: l.light_cull_mask = 0xFFFFF if on else 0; l.omni_range = l.omni_range,
			"plants": func(on): show_only.call(Board.PLANTS, on), "cliffs": func(on): show_only.call(["cliffturf", "cliffrock", "cliffmoor", "cliffsnow"], on), "snow": func(on): show_only.call(["snowflat", "snowcap", "snowlip", "snowfoot"], on), "turf": func(on): show_only.call(["turf", "lip", "bank", "wall", "foot"], on), "crag": func(on): show_only.call(["crag", "moor", "moorlip"], on), "core": func(on): show_only.call(["core"], on), "hud": func(on): g.hud.visible = on, "outer": func(on): for key in g.board.layers: if key[0].z == 1: for k in g.board.layers[key]: g.board.layers[key][k].visible = on}
		for p in parts:
			if list.size() > 1 and not p.replace(" ", "") in list: continue          # gpuparts,nothing,lod2 = only these
			parts[p].call(false); await frames(30); var gt := 0.0
			for k in 120: await frames(1); gt += RenderingServer.viewport_get_measured_render_time_gpu(vp2)
			print("PART without %-8s card %.2f ms, %d draws, %d triangles" % [p, gt / 120, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); parts[p].call(true)
		get_tree().quit(); return
	if "gpu" in list:           # --shot=gpu : what the graphics card needs for one frame, from near to far, by day and by night
		RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); g.hud.begin(); stock(2); g.begin_day(false); var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
		for z in [["day near", 14.0, false], ["day normal", Daylight.PLAY, false], ["day far", Daylight.STAND.w, false], ["night normal", Daylight.PLAY, true]]:
			if z[2]: g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.state = g.NIGHT; for k in 420: g.step(1.0 / 30)
			g.want = Vector3(Valley.LOOK.x, 0.5, Valley.LOOK.y); g.want_zoom = z[1]; g.aim_camera(1.0); await frames(40)
			var gt := 0.0; var ct := 0.0; var t0 := Time.get_ticks_usec()
			for k in 150: await frames(1); gt += RenderingServer.viewport_get_measured_render_time_gpu(vp); ct += RenderingServer.viewport_get_measured_render_time_cpu(vp)
			print("GPU %-13s card %.2f ms, draw thread %.2f ms, whole frame %.2f ms, %d draws, %d triangles" % [z[0], gt / 150, ct / 150, (Time.get_ticks_usec() - t0) / 150000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		get_tree().quit(); return
	if "turns" in list:         # --shot=turns : how many of the places for a tower stay in the free part of the picture at each of the six turns, and where the castle gate stands
		g.hud.begin(); g.begin_day(false); g.light.turning = false; g.light.pass_day(0.0); g.set_night(0.0); var spots: Array = g.w.h.keys().filter(func(v): return g.why_not("archer", v) == "" and g.w.skin(v) in [0, 1, 2, 3, 6])
		for z: float in [Daylight.PLAY, 28.0, Daylight.STAND.w]:
			g.want = Vector3(Valley.LOOK.x, 0, Valley.LOOK.y); g.want_zoom = z; g.want_yaw = 0.0
			for k in 7:
				g.aim_camera(1.0); g.aim_camera(1.0); await frames(1); var size := get_viewport().get_visible_rect().size; var free := Rect2(size.x * 0.0, size.y * 0.02, size.x, size.y * 0.96); var cards := Rect2(size.x * 0.12, size.y * 0.82, size.x * 0.74, size.y); var on := 0; var under := 0
				for v in spots: var p: Vector2 = g.cam.unproject_position(g.board.spot(v)); if not g.cam.is_position_behind(g.board.spot(v)) and free.has_point(p): on += 1; under += int(cards.has_point(p))
				print("TURN %d at %d: %d of %d places in the picture (%d %%), %d under the cards; gate at %s; looks at %s, tilt %.0f" % [k * 60, int(z), on, spots.size(), 100 * on / spots.size(), under, str((g.cam.unproject_position(g.w.pos(g.w.land.gate)) / size * 100).round()), str(g.want.round()), -rad_to_deg(g.cam.rotation.x)]); g.turn_view(PI / 3)
		get_tree().quit(); return
	for s in list:
		Engine.time_scale = 1.0          # a fight before this one may have left the world in slow motion
		var night := s.begins_with("night")
		if s.begins_with("size"): var wh := s.substr(4).split("x"); get_window().borderless = true; get_window().size = Vector2i(int(wh[0]), int(wh[1])); await frames(4); continue          # size2560x1080 = another screen from here on
		if g.state == g.DUSK: g.state = g.BUILD; g.hud.day_begins(false)
		if s == "film":          # the interface in motion, one picture every tenth of a second (needs --fixed-fps 30)
			g.hud.begin(); g.hud.still = false; g.hud.deal(); g.hud.slide(g.hud.stores, Vector2(0, -170))
			for k in 36:
				if k == 8: g.hold("archer")
				if k == 14: g.hold("spire")
				if k == 20: g.hold(""); g.start_night()
				await frames(1); await snap("film%02d" % k)
			get_tree().quit(); return
		if s.contains("edges"): get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][int(s.right(1))]          # day2cleanedges0 .. 2: the same picture with other edge smoothing
		if s.begins_with("trims"):          # trimsaaa trimsbbbnear
			if g.state == g.TITLE: g.hud.begin(); g.hud.big.visible = false; g.hud.big_sub.visible = false; g.begin_day(false); await frames(5)
			var six := ["archer", "pikes", "mangonel", "ballista", "frost", "knight"]; var lk := Vector2(Valley.LOOK.x, Valley.LOOK.y); g.light.turning = false; g.light.pass_day(0.3); g.set_night(1.0 if s.contains("night") else 0.0); g.res = {"gold": 9000, "wood": 9000, "stone": 9000, "mana": 9000}; g.rank = 4
			if g.towers.is_empty():
				var near: Array = g.w.h.keys(); near.sort_custom(func(a, b): return Hex.centre(a).distance_to(lk) < Hex.centre(b).distance_to(lk))
				for id in ["knight", "frost", "ballista", "mangonel", "pikes", "archer"]:
					for u in near: if g.why_not(id, u, 0) == "" and not g.towers.keys().any(func(q): return Hex.dist(q, u) < 5) and Hex.stand(Data.shape(id), u, 0).all(func(x): return x.y > 0): g.put_tower(id, u, true, 0); break
			for t in g.towers.values():
				for l in t.trimmed.values(): for q in l: q.free()
				t.trimmed = {}; t.lvl = 4; t.picks = Array(s.substr(5, 3).split("")); t.show_level()
			g.hud.visible = false; g.marks.visible = false; g.set_process(false); g.want = Vector3(lk.x, 0, lk.y); g.want_yaw = 0.0; g.want_zoom = Daylight.PLAY; g.aim_camera(1.0); g.aim_camera(1.0); await frames(20); await snap(s)
			if s.contains("near"): for t in g.towers.values(): g.want = Vector3(t.position.x, 0, t.position.z - 1.0); g.want_zoom = 11.0; g.aim_camera(1.0); g.aim_camera(1.0); await frames(4); await snap(s + "_" + t.id)
			continue
		if s == "poses":          # --poses=x,y,z,x,y,z,fov/...: where the eye of the title could stand (stand.gd)
			g.hud.visible = "--ui" in OS.get_cmdline_user_args(); var i := 0; if not g.podium: g.podium = load("res://scripts/stand.gd").new(); g.add_child(g.podium); g.podium.setup(g, "title")
			for a in OS.get_cmdline_user_args(): if a.begins_with("--poses="):
				for q in a.substr(8).split("/"): var n := Array(q.split(",")).map(func(x): return float(x)); g.podium.EYES.title = [Vector3(n[0], n[1], n[2]), Vector3(n[3], n[4], n[5]), n[6]]; g.aim_camera(1.0); await frames(10); await snap("pose%d" % i); i += 1
			continue
		if s.begins_with("title") and not s.begins_with("titlenews") or s.begins_with("people") or s in ["levels", "settings"]:          # the screens round the game (front.gd); --kept=1: with a run that waits
			if "--pad" in OS.get_cmdline_user_args(): Gamepad.on = true; g.pad.set_process(true); g.hud.new_signs()
			if s == "settings": g.hud.front.show_page(""); g.hud.front.settings()
			else: g.hud.front.show_page("" if s.begins_with("title") else "people" if s.begins_with("people") else s); if s.length() > 6 and g.hud.front.at == "people": g.hud.front.lit = g.hud.front.faces[s.substr(6)]          # peoplethane: he is chosen
			g.podium.clock = 0.0; g.aim_camera(1.0); await frames(20); g.aim_camera(1.0); await frames(3); await snap(s); continue
		if s.begins_with("titlenews"): Updater.me = Updater.new(); Updater.me.state = {"1": "getting", "2": "failed", "3": "ready"}.get(s.right(1), "new"); Updater.me.percent = 42; Updater.me.why = "room"; g.hud.tell_news(); await frames(30); await snap(s); Updater.me.free(); continue          # titlenews, titlenews1 .. 3: a newer version is there
		var w: String = {"pause": "pause", "help": "help", "victory": "victory", "defeat": "defeat", "cry": "cry", "crynight": "cry", "cryshout": "cry"}.get(s, "")          # the windows, over the second day (or the last night)
		if g.state == g.TITLE: g.hud.begin(); g.hud.big.visible = false; g.hud.big_sub.visible = false
		g.yaw = g.want_yaw; g.look = g.want; g.zoom = g.want_zoom
		if s.begins_with("day1"): g.set_process(true)
		elif g.towers.is_empty() and s != "noon": stock(2 if s.contains("3") else 1); g.begin_day(false)
		var hour := RegEx.create_from_string("sun([0-9]+)").search(s); var hero := s.begins_with("hero")          # sun00 sun50 sun100 = how much of the day is spent; noon = sun00; hero = the picture's camera in the evening light, stand = the same camera at the hour that was asked for
		g.light.turning = false; g.light.morning = false; g.light.pass_day(float(hour.get_string(1)) / 100.0 if hour else (1.0 if hero or s.contains("eve") or s.contains("turn") else 0.0))
		g.set_night(1.0 if night else (0.5 if s.contains("dusk") else 0.0))
		var usual := func(): g.want = Vector3(Valley.LOOK.x, 0, Valley.LOOK.y); g.want_zoom = Daylight.STAND.w if hero or s.contains("stand") else Daylight.PLAY; g.want_yaw = 0.0          # every picture starts from the usual view
		usual.call(); g.pick(g.NOWHERE); g.hud.unsay(); g.marks.only = []; if g.hud.cards.has("cannon"): g.hud.cards.cannon.over = false
		for a in OS.get_cmdline_user_args(): if a.begins_with("--eye="): var q := a.substr(6).split(","); var c := Hex.centre(Vector2i(int(q[0]), int(q[1]))); g.want = Vector3(c.x, 0, c.y); g.want_zoom = float(q[2])          # --eye=20,24,9: near to that hexagon instead
		if w != "":
			g.set_night(1.0 if w == "defeat" else 0.0); g.light.pass_day(0.0); g.yaw = 0.0; g.look = g.want; g.zoom = g.want_zoom; g.aim_camera(1.0); await frames(3); g.stats = {"slain": 153, "gold": 1284} if w == "victory" else {"slain": 61, "gold": 540}; g.hp = 86.0 if w == "victory" else (100.0 if w in ["pause", "help"] else 0.0); for t in g.towers.values(): t.dealt = 9120 if t.id == "cannon" else 1200
			if "--pad" in OS.get_cmdline_user_args(): Gamepad.on = true; g.pad.set_process(true); g.hud.new_signs()
			if w == "pause": g.hud.menu(); Engine.time_scale = 1.0
			elif w == "help": g.hud.help(); Engine.time_scale = 1.0
			elif w == "cry":
				g.hp = 100.0; g.hud.big.visible = true; g.hud.big_sub.visible = true; g.state = g.BUILD if s == "cry" else g.NIGHT; g.set_process(s == "cry"); if s != "cry": g.set_night(1.0); g.queue = Data.WAVES[g.day].map(func(q): return range(q[2]).map(func(i): return [q[0] + i * q[3], q[1], q[4]])).reduce(func(x, y): return x + y, []); g.total = g.queue.size(); g.slain = 0; g.hud.turn_banner(true); g.hud.foes_panel()          # a night with its enemies still to come
				if s == "cryshout": g.hud.shout("Troll!", Data.FOES.troll.color)
				elif s == "cry": g.hud.announce("Day 2", "Wolf riders, one troll")
				else: g.state = g.DUSK; g.hud.night_begins(); g.state = g.NIGHT
			else: g.state = g.OVER; g.hud.over(w == "victory")
			await sleep(0.5); if s.begins_with("cry"): g.hud.tick(0.02)
			await snap(s); g.hud.close(); g.set_process(true); g.set_night(0.0); g.state = g.BUILD; g.hud.turn_banner(false); g.hud.big.visible = false; g.hud.big_sub.visible = false; g.hp = 100.0; g.queue = []; if s != "cry" and s.begins_with("cry"): g.hud.day_begins(false)
			if w != "": continue
		var grab := func(id: String, v: Vector2i, c := 0): g.side = c; g.hold(id); g.hover = v; g.set_process(false); g.refresh_marks(); g.hud.tick(0.1); if "--pad" in OS.get_cmdline_user_args(): Gamepad.on = true; g.pad.set_process(false); g.aim_camera(1.0); g.pad.pos = g.cam.unproject_position(g.pad.rest_of(v)); g.hud.new_signs(); g.pad.arrow.queue_redraw()          # --pad: as the player with a gamepad sees it
		var free := func(id: String) -> Vector2i: return room_near(id, Valley.TRY.ghost, [])[0]          # good ground near the castle, whatever stands there already
		if s.contains("place"): grab.call("archer", free.call("archer")); g.hud.say("archer"); g.hud.tick(0.1)
		var held := RegEx.create_from_string("hold(archer|pikes|mangonel|ballista|frost|knight|trebuchet|spire|cannon|bastion|cathedral|colossus|farm|mine|raise|lower)([0-9]+)_([0-9]+)(?:c([0-5]))?").search(s)      # day2holdknight12_7c3 = a knight in the hand on hexagon 12, 7, turned three times
		if s.contains("poor") and held: g.res.gold = 10          # with hold: the ground is fine, the purse is not
		var over := RegEx.create_from_string("over([0-9]+)_([0-9]+)").search(s)          # day2over16_12 = nothing in the hand, the mouse on that hexagon
		if over: g.hover = Vector2i(int(over.get_string(1)), int(over.get_string(2))); g.set_process(false); g.refresh_marks(); g.hud.tick(0.1); g.hud.tick(0.5)
		if held: grab.call(held.get_string(1), Vector2i(int(held.get_string(2)), int(held.get_string(3))), int(held.get_string(4)))
		for k in {"bigfits": "big", "bigbad": "uneven"}: if s.contains(k): var at: Array = load("res://scripts/smoke.gd").ground_for(g.w, {"bigfits": "big", "bigbad": "uneven"}[k]); g.res.gold = 400; g.hud.changed(); grab.call("knight", Vector2i(at[0], at[1]), at[2]); print(k, " ", at, " ", g.why)          # a big tower in the hand where it fits, and where one of its four hexagons lies a level off
		if s.contains("raise") and not held: grab.call("raise", Valley.TRY.ford if s.contains("water") else g.way(0)[g.way(0).size() / 2] if s.contains("road") else free.call("raise"))          # raisewater, raiseroad: what is refused
		if s.contains("lower") and not held: grab.call("lower", free.call("lower"))
		if s.contains("pick"): g.pick(g.towers.values().filter(func(t): return t.big() == s.contains("big"))[0].cell)          # pick = a small tower's panel, pickbig = a big one's
		if s.contains("built"): grab.call("archer", free.call("archer")); g.use("archer", g.hover); g.refresh_marks(); g.hud.tick(0.1)          # the moment after a click: good news, not a red ring
		if s.contains("cannot"):          # an empty place where it may not stand
			var far := func(v): return Hex.dist(v, Valley.TRY.ghost)
			grab.call("spire", g.w.h.keys().filter(func(v): return not g.w.occ.has(v) and g.w.feat.get(v, "") == "" and g.why_not("spire", v) != "").reduce(func(a, v): return v if far.call(v) < far.call(a) else a))
		if s.contains("refuse"): g.res.gold = 20; g.hud.changed(); g.hud.take("spire")          # a card that cannot be paid
		if s.contains("gain") or s.contains("sure") or s.contains("beside"):          # a tower that can be made better: the pointer on Upgrade; asked whether it should really go; the help of an enemy beside its panel
			g.res.gold = 400; g.pick(g.towers.values().filter(func(t): return t.lvl == 1)[0].cell); if s.contains("gain"): g.hud.pick_b.a.mouse_entered.emit()
			if s.contains("sure"): g.towers[g.picked].day = -1; g.hud.inspect(); g.hud.take_down()
			if s.contains("beside"): var k: String = g.hud.faces.keys()[-1]; g.hud.say(k, g.hud.faces[k].arrows.get_parent())
		if s.contains("tip"):          # hover help: tipfoe tipcard tipcastle tipbanner tiphorn tipmarshal tipgold
			var k: String = s.get_slice("tip", 1); var h: Hud = g.hud; if k == "foe": k = h.faces.keys()[-1]; g.marks.only = h.paths_of(k)
			if k == "card": k = "cannon"; h.cards.cannon.over = true
			h.say(k, h.faces[k].arrows.get_parent() if h.faces.has(k) else {"castle": h.hp_medal, "banner": h.banner, "horn": h.horn, "marshal": h.portrait, "gold": h.nums.gold.get_parent()}.get(k))
		if s.contains("busy"):          # every worker has a job
			var was: int = g.workers; g.workers = 0; g.hud.changed(); g.aim_camera(1.0); await frames(4); await snap(s); g.workers = was; g.hud.changed(); continue
		if s.contains("poor") and not held:          # almost nothing left: what cannot be paid, and a tower that could be made better
			var was: Dictionary = g.res.duplicate(); g.res = {"gold": 72, "wood": 5, "stone": 30, "mana": 5}; for t: Tower in g.towers.values(): if t.lvl == 1: g.pick(t.cell); break
			g.hud.changed(); g.hud.say("spire"); g.aim_camera(1.0); await frames(4); await snap(s); g.res = was; g.hud.changed(); continue
		for k: String in Valley.VIEWS:          # any named view of the land: day2close, night2fight, day2clean_ford
			if s.contains(k) and Valley.VIEWS[k][2] != Valley.NORMAL: var a: Array = Valley.VIEWS[k]; g.want = Vector3(a[0], 0.4, a[1]); g.want_zoom = a[2]
		if s.contains("whole"): var b: Rect2 = g.w.land.box; g.want = Vector3(b.get_center().x, 0, b.get_center().y); g.want_zoom = maxf(b.size.x, b.size.y * 1.5) * 1.15; g.cam.far = 300          # the whole land at once
		var rx := RegEx.create_from_string("at([0-9.]+)_([0-9.]+)_([0-9.]+)(?:_y(-?[0-9]+))?").search(s)      # any view: day2at8.2_5.4_14_y30 = look at x 8.2, z 5.4, distance 14, turned 30 degrees
		if rx: g.want = Vector3(float(rx.get_string(1)), 0.5, float(rx.get_string(2))); g.want_zoom = float(rx.get_string(3)); g.want_yaw = deg_to_rad(float(rx.get_string(4)))
		var turn := RegEx.create_from_string("(turn|back)([0-9]+)").search(s)        # turn25 turn50 turn75 = moments of nightfall as the player sees them, back60 = of the morning; with "low" the camera stays down
		if turn and turn.get_string(1) == "turn" and not s.contains("clean"): g.state = g.DUSK; g.hud.night_begins(); g.hud.big.visible = false; g.hud.big_sub.visible = false          # the evening as the player sees it
		if turn: g.yaw = g.want_yaw; g.light.turn(turn.get_string(1) == "back"); g.set_night(float(turn.get_string(2)) / 100.0); if s.contains("low"): g.light.tilt = 0.0
		var dig := RegEx.create_from_string("(rise|sink)([0-9]+)_([0-9]+)(?:p([0-9]+))?").search(s)      # day2cleanrise12_5p50 = the real order to raise that hexagon, caught halfway; without p when it is done
		if dig:
			var v := Vector2i(int(dig.get_string(2)), int(dig.get_string(3))); var up := dig.get_string(1) == "rise"; g.aim_camera(1.0); g.workers = 9; print("dig ", v, " ", g.why_not("raise" if up else "lower", v), " ", g.use("raise" if up else "lower", v))
			while not g.board.lift.has(v): await frames(1)
			if dig.get_string(4) != "":
				while g.board.lift.has(v) and absf(g.board.lift[v]) > Hex.LEVEL * (1.0 - float(dig.get_string(4)) / 100.0): await frames(1)
				Engine.time_scale = 0.001
			else: await sleep(2.0)
		var steps := RegEx.create_from_string("step(-?[0-9])").search(s)          # day2step1 = after pressing E once, step-2 = Q twice
		if steps: for k in absi(int(steps.get_string(1))): g.turn_view(PI / 3 * signi(int(steps.get_string(1))))
		g.hud.visible = not s.contains("clean"); g.marks.visible = g.hud.visible        # clean = the land alone, for painting over
		g.aim_camera(1.0)
		if night:
			g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.state = g.NIGHT; g.hud.big.visible = false; g.hud.big_sub.visible = false
			var secs := 24.0 if s.contains("mid") else (14.0 if not s.contains("late") else 26.0) if not s.contains("lich") else 45.0; var by := RegEx.create_from_string("sec([0-9]+)").search(s); if by: secs = float(by.get_string(1))
			g.quiet = true; var t := 0.0
			if s.contains("crowd"):          # until enough of them stand where the camera looks: "night3crowd_ford", "night3crowd_bridge"
				while t < 110.0 and g.state == g.NIGHT and g.foes.filter(func(f): return Vector2(f.position.x - g.want.x, f.position.z - g.want.z).length() < 5.0).size() < 6: g.step(1.0 / 30); t += 1.0 / 30
				secs = 0.0; print("crowd after ", snappedf(t, 0.1), " s, foes ", g.foes.size(), " at ", g.foes.map(func(f): return f.cell))
			while t < secs: g.step(1.0 / 30); t += 1.0 / 30
			g.quiet = false; print("simulated ", Time.get_ticks_msec())
			for k in 6: await frames(1)
			if s.contains("half"): g.hp = 28.0; g.hud.tick(0.1)          # the castle in danger
		if g.commander == "thane": await load("res://scripts/thaneshow.gd").pose(g, s)
		if g.tool != "" and not g.is_processing(): g.hud.tick(0.02)          # the hint takes its place in the view as it is now
		print("posed ", s, " ", Time.get_ticks_msec()); await frames(5); print("drawing ", Time.get_ticks_msec()); await snap(s); g.hold(""); g.set_process(true)
		if dig: Engine.time_scale = 1.0; await sleep(1.5)
	get_tree().quit()
