extends Node
## Takes the pictures on the small cards (Choose.face), before white and before black, which gives the clean outline: each kind of land once, as it really comes out of the generator, alone in clear morning light. tools/choose.sh faces, then art/ui_land.py --faces frames them.
const SIZE := Vector2i(640, 460)
const LOOK := {"Glacier Bowl": 26.0, "Hanging Valley": 20.0, "Stone Kings": 14.0}          ## a few look better a little from the side
func _ready() -> void: run.call_deferred()
## A run in which that kind fits, with the prettiest of a few pieces: the one with the most to see.
func piece_of(kind: String) -> Array:
	if not Grow.CARDS.has(kind): return bent(kind)
	var best := []; var top := -1.0
	for n in range(1, 26):
		var g := Grow.new(n); var tries := 0
		while g.places(kind, true).is_empty() and tries < 5: var c: String = "The Stair" if Grow.CARDS[kind].needs > 0 and g.places("The Stair", true).size() else g.offers()[0]; var q: Array = g.places(c)[0]; g.add(c, q[0], q[1], q[2]); tries += 1
		var all := g.places(kind); if all.is_empty(): continue
		var p := g.add(kind, all[0][0], all[0][1], all[0][2]); var a := wrapf(g.gates[p.gates[0]].a, -PI, PI); var l := p.land; var score := l.forest.size() * 0.3 + l.crystal.size() * 0.6 + minf(l.rocks.size(), 8) * 0.2 - absf(a) * 4.0 + p.cells.size() * 0.01 + (6.0 if tries == 0 else 0.0)
		if score > top: top = score; best = [p, p.gates.map(func(i): return Array(g.gates[i].tail[0]).map(func(v): return Grow.cell_of(v)))]
		if n > 7 and best: break
	return best
## The same for what only Three Roads lays.
func bent(kind: String) -> Array:
	var best := []; var top := -1.0
	for n in range(1, 16):
		var g := Roads3.new(n); for i in 3: if g.places(kind, true).is_empty(): var q := g.aim(kind == "Three Kings' Meet"); g.add(q[0], q[1], q[2], q[3])
		var all := g.places(kind); if all.is_empty(): continue
		var at: Array = all[0]; for q: Array in all: if absf(q[1]) == 100: at = q
		var p := g.add(kind, at[0], at[1], at[2]); var l := p.land; var score := l.forest.size() * 0.3 + l.crystal.size() * 0.6 + 3.0 * int(g.gates[p.gates[0]].x > 0) + n * 0.01 - p.cells.size() * 0.004
		if score > top: top = score; best = [p, p.gates.map(func(i): return Array(g.gates[i].tail[0]).map(func(v): return Grow.cell_of(v)))]
	return best
func run() -> void:
	var g := get_parent(); var only: String = g.arg.get("faces", "1"); Engine.max_fps = 60; var view := SubViewport.new(); view.size = SIZE; view.own_world_3d = true;  view.msaa_3d = Viewport.MSAA_4X; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(view)
	var cam := Camera3D.new(); cam.fov = 24.0; cam.near = 2.0; cam.far = 300.0; view.add_child(cam); var sun := DirectionalLight3D.new(); sun.light_color = Color("ffe2b0"); sun.light_energy = 1.75; sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 200; sun.rotation_degrees = Vector3(-38, 128, 0); view.add_child(sun)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.WHITE; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("a9bce8"); env.ambient_light_energy = 0.75; env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_white = 2.6; cam.environment = env
	for kind: String in Grow.CARDS.keys() + Roads3.MORE.keys():
		if only != "1" and not Choose.slug(kind) in only.split(","): continue
		var t := Time.get_ticks_msec(); var p := piece_of(kind)
		if p.is_empty(): print("NO PLACE for ", kind); continue
		var b := LandBlock.new(); b.still = true; view.add_child(b); b.plan(p[0], p[1])
		while not b.work(): OS.delay_usec(200)
		b.carry(b.middle, 1.0); var yaw := deg_to_rad(LOOK.get(kind, 8.0)); var a := deg_to_rad(33.0); var at := b.middle + Vector3(0, 1.2, 0); cam.position = at + Basis(Vector3.UP, yaw) * Vector3(0, sin(a), cos(a)) * b.wide * 4.9; cam.look_at(at)
		for i in 3: await get_tree().process_frame
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS; RenderingServer.render_loop_enabled = true
		for i in 4: await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; var shot := view.get_texture().get_image(); env.background_color = Color.BLACK; view.render_target_update_mode = SubViewport.UPDATE_ALWAYS; RenderingServer.render_loop_enabled = true
		for i in 3: await RenderingServer.frame_post_draw
		RenderingServer.render_loop_enabled = false; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; view.get_texture().get_image().save_png("%s/face_%s.png" % [g.arg.get("out", "."), Choose.slug(kind)]); shot.save_png("%s/faceW_%s.png" % [g.arg.get("out", "."), Choose.slug(kind)]); env.background_color = Color.WHITE; print("FACE ", kind, " ", Time.get_ticks_msec() - t, " ms"); b.queue_free()
	get_tree().quit()
