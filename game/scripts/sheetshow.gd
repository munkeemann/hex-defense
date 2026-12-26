extends Node
## All towers side by side as they are seen in play, a page for each commander: tools/shot.sh sheet_marshal_day,sheet_thane_night_rock [1280x800]     out/hex_sheet_marshal_day.png ...
## sheet_<commander>, sheet_shared, sheet_works, sheet_castles, sheet_seats, sheet_houses (one tower of each house); more words: night, rock (else grass), lv2 to lv4 (picks "a"), near (half as far away), air (with the haze and the night's own colours over it), 3 (a number: that page), levels@<tower> = one tower at its four levels, from the front and from behind
var g: Node3D
var out := "/tmp"
const WIDE := 27.0
func _ready() -> void: go.call_deferred()
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func go() -> void:
	g = get_parent(); Engine.max_fps = 30; var list := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = Array(a.substr(7).split(","))
		if a.begins_with("--out="): out = a.substr(6)
		if a.begins_with("--size="): var win := get_window(); win.mode = Window.MODE_WINDOWED; win.size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1)))
	RenderingServer.render_loop_enabled = false; await frames(3); g.hud.begin(); g.begin_day(false); g.hud.visible = false; g.marks.visible = false; g.light.turning = false; await frames(10); g.set_process(false)
	for x in g.get_children(): if x is Node3D and not x is Camera3D and x != g.light and not x is DirectionalLight3D: x.visible = false
	for s: String in list: await page(s)
	get_tree().quit()
func ids(s: String) -> Array:
	var w := s.get_slice("_", 1)
	if w.begins_with("levels@"): return range(1, 5).map(func(l): return [w.substr(7), l, 0]) + range(1, 5).map(func(l): return [w.substr(7), l, 3])
	if w == "works": return Data.WORK_IDS
	if w == "houses": return [["bastion", 3], ["volcano", 3], ["harpoon_skiff", 3], ["owl_hollow", 3], ["nine_black_bells", 3]]          # one of each house
	if w == "castles": return Commanders.ORDER.map(func(c): return ["castle_" + c, 4])
	if w == "seats": return Commanders.ORDER.map(func(c): return ["seat_" + c, 3])
	return Commanders.SHARED if w == "shared" else Commanders.ALL[w].towers
## The ground: hexagons of one colour, each a little different, as the game's.
func ground(rock: bool, mid: Vector2, top: float) -> MultiMeshInstance3D:
	var y := CylinderMesh.new(); y.top_radius = 0.985; y.bottom_radius = 0.985; y.height = 0.2; y.radial_segments = 6; y.rings = 1; var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.roughness = 0.95; y.material = m
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = y; var l := []; var h := Hex.at(mid.x, mid.y)
	for q in range(-26, 27): for r in range(-24, 25): l.append(Vector2i(h.x + q, h.y + r))
	mm.instance_count = l.size()
	for i in l.size(): var c := Hex.centre(l[i]); mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, PI / 6.0), Vector3(c.x, top - 0.1, c.y))); mm.set_instance_color(i, Color("b98f5c" if rock else "76a63f").srgb_to_linear().darkened(0.10 * fposmod(sin(i * 12.9) * 437.5, 1.0)))
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; add_child(o); return o
func page(s: String) -> void:
	var words := s.split("_"); var night := "night" in words; var top := 0.5; var made: Array[Node3D] = []; var lit := []; var close := "near" in words or s.contains("levels@"); var lvl := 1
	for w in words: if w.begins_with("lv") and w.length() == 3: lvl = int(w[2])
	Commanders.now = words[1] if words[1] in Commanders.ORDER else Commanders.now; for w in words: if w.begins_with("by-"): Commanders.now = w.substr(3)
	House.lead()
	var mid := Vector2(g.w.land.look.x, g.w.land.look.y); var row := []; var x := 0.0; var z := 0.0; var deep := 0.0; var all := []
	for id: Variant in ids(s):
		var k: String = id[0] if id is Array else id; var l: int = id[1] if id is Array else lvl; var turn: int = id[2] if id is Array and id.size() > 2 else 0; var n: Node3D; var box := Rect2(-1, -0.9, 2, 1.8)
		if k in Data.WORK_IDS: n = Node3D.new(); var o := Models.make("terrain", k); o.rotation.y = PI; n.add_child(o); g.pose(o, "idle"); lit.append([o, k, 1])
		elif k.begins_with("castle_"): n = Castle.make(k.substr(7)); Castle.dress(n, l); g.pose(n, "idle"); box = Rect2(-4, -4, 8, 8)
		elif k.begins_with("seat_"): n = Alliance.model(k); Castle.dress(n, l); g.pose(n, "idle"); box = Rect2(-2, -2, 4, 4)
		else:
			var t := Tower.new(); g.add_child(t); t.setup(k, Hex.at(g.w.land.look.x, g.w.land.look.y), g.w, turn); g.remove_child(t); t.lvl = l; t.picks = ["a", "a", "a"].slice(0, l - 1); t.show_level(); n = t
			var on := Hex.stand(t.d.shape, Vector2i.ZERO, turn); var c := Hex.middle(on); box = Rect2(Hex.centre(on[0]) - c, Vector2.ZERO); for u in on: box = box.expand(Hex.centre(u) - c)
			box = box.grow(0.95)
		add_child(n); if not k in Data.WORK_IDS: lit.append([n, k, l])
		if x + box.size.x > (14.0 if close else WIDE) or id is Array and s.contains("levels@") and row.size() == 4: all.append([row, x, deep]); row = []; x = 0.0; deep = 0.0
		row.append([n, box, x]); x += box.size.x + 0.55; deep = maxf(deep, box.size.y); made.append(n)
	all.append([row, x, deep]); var high := 0.0; for r in all: high += r[2] + 0.7
	z = mid.y - high / 2.0
	for r in all:
		for q in r[0]: var b: Rect2 = q[1]; q[0].position = Vector3(mid.x - r[1] / 2.0 + q[2] - b.position.x, top, z + r[2] / 2.0 - b.get_center().y)
		z += r[2] + 0.7
	var land := ground("rock" in words, mid, top)
	g.light.pass_day(1.0 if night else 0.25); g.set_night(1.0 if night else 0.0); g.light.stand_discs(); for l_ in g.glow_lights: l_.visible = false
	if not "dark" in words: g.light.torches.also = lit; g.light.torches.tend(); g.light.torches._process(0.0)          # with their torches (dark: without)
	var far := maxf(high * (1.32 if words[1] != "castles" else 1.6), 15.0 if close else 30.0) ; g.cam.fov = 40.0; var aim := Vector3(mid.x, top + 0.4, mid.y + 0.4); g.cam.position = aim + Vector3(0, sin(deg_to_rad(52.0)), cos(deg_to_rad(52.0))) * far; g.cam.look_at(aim); g.light.haze.visible = "air" in words
	Engine.time_scale = 1.0; await frames(12); RenderingServer.render_loop_enabled = true; for i in 3: await RenderingServer.frame_post_draw
	print("DRAWS ", s, " ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)); RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/hex_%s.png" % [out, s.replace("@", "_")]); land.queue_free(); for n in made: n.queue_free()
	await frames(1)
