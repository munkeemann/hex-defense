extends Node
## The horde side by side, from the game's camera: tools/shot.sh horde_day,horde_night [WxH]     out/hex_horde_day.png ... "close" in the name = nearer, "attack" or "death" = that moment, "walk" = all of them on their own road, horde_film_harpy = one of them through walk, blow and death ("near" = closer), horde_turn_harpy = him from all sides
var g: Node3D
var out := "/tmp"
const ROWS := [["troll", "juggernaut", "wyvern", "lich"], ["orc", "ironclad", "shaman", "necromancer", "shade"], ["goblin", "sneak", "skeleton", "harpy", "wolf_rider"]]
func _ready() -> void: go.call_deferred()
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func go() -> void:
	g = get_parent(); Engine.max_fps = 30; var list := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = Array(a.substr(7).split(","))
		if a.begins_with("--out="): out = a.substr(6)
		if a.begins_with("--size="): var win := get_window(); win.mode = Window.MODE_WINDOWED; win.size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1)))
	RenderingServer.render_loop_enabled = false; await frames(3); g.hud.begin(); g.begin_day(false); g.hud.visible = false; g.marks.visible = false; g.light.turning = false; await frames(10); g.set_process(false)
	var w: World = g.w; var heart := Hex.at(w.land.look.x, w.land.look.y)
	# a table over the valley: grass, and a strip of road for the middle row, so that nothing stands before anybody
	var table := Node3D.new(); add_child(table); var top := 0.5
	for l: Array in [[Vector2(60, 40), 0.0, 0.0, "7fb347"], [Vector2(60, 2.0), 0.02, 0.0, "cdb48b"]]:
		var m := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = l[0]; m.mesh = q; var c := StandardMaterial3D.new(); c.albedo_color = Color(l[3]); c.roughness = 0.9; m.material_override = c; var o := Hex.centre(heart); m.position = Vector3(o.x, top + l[1], o.y + l[2]); table.add_child(m)
	for s: String in list:
		if s.contains("film") or s.contains("turn"): await film(s, heart, top, table); continue
		var c := Hex.centre(heart); table.visible = not s.contains("walk"); for x in g.get_children(): if x is Node3D and not x is Camera3D and x != g.light: x.visible = not table.visible
		var made: Array[Foe] = []; var close := s.contains("close"); var clip := "attack" if s.contains("attack") else "death" if s.contains("death") else "walk"
		if s.contains("walk"):
			var road: Array[Vector2i] = g.way(0); var kinds: Array = ROWS[2] + ROWS[1] + ROWS[0]; var from := int(road.size() * 0.55)
			for k in kinds.size(): made.append(stand(kinds[k], road)); made[-1].i = clampi(from - k + 6, 1, road.size() - 2); made[-1].cell = road[made[-1].i]; made[-1].place(g)
			c = Hex.centre(road[from - 2])
		else:
			for r in ROWS.size(): for k in ROWS[r].size():
				var f := stand(ROWS[r][k], [heart, heart + Vector2i(0, 1)] as Array[Vector2i]); var p := c + Vector2((k - (ROWS[r].size() - 1) / 2.0) * [2.9, 1.9, 1.8][r], [-2.6, 0.0, 2.0][r]); f.position = Vector3(p.x, top + 0.02, p.y); f.model.rotation.y = PI - 0.35; made.append(f)
		for f in made:
			if f.d.has("fly"): f.model.position.y = f.d.fly * (0.0 if clip == "death" else 1.0 if s.contains("walk") else 0.6)
			f.still(clip, {"attack": 0.42, "death": 0.88}.get(clip, randf() * 0.4))
		g.light.pass_day(1.0 if s.contains("night") else 0.25); g.set_night(1.0 if s.contains("night") else 0.0); g.want = Vector3(c.x, top if table.visible else 0.5, c.y); g.want_zoom = 13.0 if close else Daylight.PLAY if s.contains("play") else 22.0 if s.contains("walk") else 17.0; g.want_yaw = 0.0; g.aim_camera(1.0); g.aim_camera(1.0); await frames(5)
		RenderingServer.render_loop_enabled = true; for i in 3: await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/hex_%s.png" % [out, s]); print("posed ", s)
		for f in made: f.queue_free()
	get_tree().quit()
func stand(kind: String, road: Array[Vector2i]) -> Foe: var f := Foe.new(); g.add_child(f); f.setup(kind, road); f.lane = 0.0; return f
## One of them, each moment of his three clips in a row (walk, attack, death), or from all sides: this is how one sees feet in the ground, parts through parts and a blow that comes too late.
func film(s: String, heart: Vector2i, top: float, table: Node3D) -> void:
	var kind := s.get_slice("_", 2) if not s.contains("wolf_rider") else "wolf_rider"; var o := Hex.centre(heart); var turn := s.contains("turn"); var size: float = Data.FOES[kind].size * (1.7 if Data.FOES[kind].has("fly") else 1.25 if not turn else 1.0); var made: Array[Foe] = []; table.visible = true
	for x in g.get_children(): if x is Node3D and not x is Camera3D and x != g.light: x.visible = false
	var clips := ["walk", "attack", "death"]; var times := {"attack": [0.0, 0.2, 0.3, 0.4, 0.55, 0.7], "death": [0.1, 0.25, 0.4, 0.55, 0.7, 0.9]}
	var one_ := Models.make("units", kind); var round_ := Models.anim(one_).get_animation("walk").length; one_.free()
	for r in (2 if turn else 3): for k in (4 if turn else 6):
		var f := stand(kind, [heart, heart + Vector2i(0, 1)] as Array[Vector2i]); made.append(f); f.position = Vector3(o.x + (k - (1.5 if turn else 2.5)) * size * 1.5, top + 0.02, o.y + (r - (0.5 if turn else 1.0)) * size * 1.7); f.model.rotation.y = PI - 0.35 if not turn else PI + (k + r * 4) * TAU / 8.0
		var clip: String = "walk" if turn else clips[r]; f.still(clip, round_ * k / 6.0 if r == 0 and not turn else 0.1 if turn else times[clip][k])
	g.light.pass_day(1.0 if s.contains("night") else 0.25); g.set_night(1.0 if s.contains("night") else 0.0); g.want = Vector3(o.x, top, o.y); g.want_zoom = size * (8.0 if turn else 11.0); g.want_yaw = 0.0; g.aim_camera(1.0); g.aim_camera(1.0)
	g.cam.position = Vector3(o.x, top + size * 0.3, o.y) + Vector3(0, sin(deg_to_rad(52.0)), cos(deg_to_rad(52.0))) * size * (7.5 if turn else 6.6 if s.contains("near") else 11.0); g.cam.look_at(Vector3(o.x, top + size * 0.3, o.y)); g.cam.fov = 38.0 if turn else 40.0; await frames(5)
	RenderingServer.render_loop_enabled = true; for i in 3: await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/hex_%s.png" % [out, s]); print("posed ", s)
	for f in made: f.queue_free()
