class_name Fx
extends Node3D
## Every flash, puff, ring, bolt and floating number. Chunky shapes that shrink away, so they match the models.
var glow_tex: GradientTexture2D
var add_mats := {}
var puff_mats := {}
var quiet := false             ## the fast play-test draws nothing
var sphere := SphereMesh.new()
var quad := QuadMesh.new()
var ring_mesh: ArrayMesh
var shake := 0.0

func _init() -> void:
	glow_tex = GradientTexture2D.new(); glow_tex.fill = GradientTexture2D.FILL_RADIAL; glow_tex.fill_from = Vector2(0.5, 0.5); glow_tex.fill_to = Vector2(1.0, 0.5); glow_tex.width = 64; glow_tex.height = 64
	var g := Gradient.new(); g.offsets = [0.0, 0.25, 1.0]; g.colors = [Color.WHITE, Color(1, 1, 1, 0.45), Color(1, 1, 1, 0)]; glow_tex.gradient = g
	sphere.radial_segments = 8; sphere.rings = 5; sphere.radius = 0.5; sphere.height = 1.0
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 40:
		var a := i * TAU / 40; var b := (i + 1) * TAU / 40
		for q in [[a, 0.82, 0.0], [b, 0.82, 0.0], [b, 1.0, 1.0], [a, 0.82, 0.0], [b, 1.0, 1.0], [a, 1.0, 1.0]]:
			st.set_color(Color(1, 1, 1, q[2])); st.add_vertex(Vector3(cos(q[0]) * q[1], 0, sin(q[0]) * q[1]))
	ring_mesh = st.commit()
func additive(c: Color, board := true) -> StandardMaterial3D:
	var k := [c, board]
	if not add_mats.has(k):
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.albedo_color = c; m.disable_fog = true
		if board: m.albedo_texture = glow_tex; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.billboard_keep_scale = true
		else: m.vertex_color_use_as_albedo = true
		add_mats[k] = m
	return add_mats[k]
func matte(c: Color) -> StandardMaterial3D:
	if not puff_mats.has(c):
		var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = 1.0; m.rim_enabled = true; m.rim = 0.4; puff_mats[c] = m
	return puff_mats[c]
## Bursts are kept and used again: [the burst, seconds left]. In a great crowd the small ones stay away.
var live := []
var pool: Array[CPUParticles3D] = []
var swell := Curve.new()
const MANY := 30
func burst(at: Vector3, mesh: Mesh, m: Material, n: int, speed: float, life: float, size: float, up := 0.6, grav := -4.0, spread := 180.0, box := 0.1) -> void:
	if quiet or live.size() > (MANY if n < 7 else MANY * 2): return
	var p: CPUParticles3D = pool.pop_back()
	if not p:
		if swell.point_count == 0: for q in [Vector2(0, 0.5), Vector2(0.18, 1), Vector2(1, 0)]: swell.add_point(q)
		p = CPUParticles3D.new(); p.emitting = false; p.one_shot = true; p.explosiveness = 0.95; p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; p.scale_amount_curve = swell; p.damping_min = 1.0; p.damping_max = 3.0; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(p)
	p.mesh = mesh; p.material_override = m; p.amount = n; p.lifetime = life; p.direction = Vector3(0, 1, 0) if up > 0 else Vector3(0, 0.2, 1); p.spread = spread; p.initial_velocity_min = speed * 0.45; p.initial_velocity_max = speed; p.gravity = Vector3(0, grav, 0)
	p.emission_sphere_radius = box; p.scale_amount_min = size * 0.5; p.scale_amount_max = size; p.global_position = at; p.visible = true; p.restart(); live.append([p, life + 0.15])
func dust(at: Vector3, n := 10, size := 0.34, c := Color("d8c8a4")) -> void: burst(at, sphere, matte(c), n, 2.2, 0.75, size, 1.0, 0.4, 85.0, 0.45)
func chips(at: Vector3, c: Color, n := 8) -> void: burst(at, sphere, matte(c), n, 4.2, 0.6, 0.13, 1.0, -11.0, 70.0, 0.2)
func sparks(at: Vector3, c: Color, n := 10, speed := 4.0, size := 0.22) -> void: burst(at, quad, additive(c), n, speed, 0.45, size, 1.0, -3.0, 180.0, 0.08)
func one(mesh: Mesh, m: Material, at: Vector3) -> MeshInstance3D:
	var g := MeshInstance3D.new(); g.mesh = mesh; g.material_override = m; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g); g.global_position = at; return g
func flash(at: Vector3, c: Color, size := 1.6, life := 0.22) -> void:
	if quiet: return
	var g := one(quad, additive(c), at); g.scale = Vector3.ONE * size
	var t := create_tween(); t.tween_property(g, "scale", Vector3.ONE * 0.01, life).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); t.tween_callback(g.queue_free)
func ring(at: Vector3, c: Color, radius := 1.5, life := 0.45) -> void:
	if quiet: return
	var m := additive(c, false).duplicate() as StandardMaterial3D; var g := one(ring_mesh, m, at + Vector3(0, 0.08, 0)); g.scale = Vector3.ONE * 0.15
	var t := create_tween().set_parallel(); t.tween_property(g, "scale", Vector3(radius, 1, radius), life).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); t.tween_property(m, "albedo_color", Color(c, 0), life); t.chain().tween_callback(g.queue_free)
func light(at: Vector3, c: Color, power := 4.0, radius := 5.0, life := 0.3) -> void:
	if quiet or get_tree().get_node_count_in_group("fxlight") > 7: return
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = power; l.omni_range = radius; l.add_to_group("fxlight"); add_child(l); l.global_position = at
	var t := create_tween(); t.tween_property(l, "light_energy", 0.0, life); t.tween_callback(l.queue_free)
func boom(at: Vector3, r := 1.4) -> void:
	if quiet: return
	flash(at + Vector3(0, 0.4, 0), Color(1, 0.62, 0.2), r * 3.0, 0.26); ring(at, Color(1, 0.7, 0.35), r * 1.25)
	burst(at + Vector3(0, 0.2, 0), sphere, Models.mat("glow_fire"), 9, 3.6, 0.38, 0.46, 1.0, 1.0, 85.0, 0.25)
	burst(at + Vector3(0, 0.3, 0), sphere, matte(Color("4b4552")), 10, 2.4, 0.95, 0.5, 1.0, 1.4, 80.0, 0.4)
	chips(at, Color("6b5240"), 10); light(at + Vector3(0, 0.8, 0), Color(1, 0.55, 0.2), 6.0, 5.5, 0.35); shake = maxf(shake, 0.10)
func bolt(pts: Array, c := Color(0.45, 0.75, 1.0)) -> void:
	if quiet: return
	var cam := get_viewport().get_camera_3d(); var im := ImmediateMesh.new()
	for pass_ in 2:
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for k in pts.size() - 1:
			var a: Vector3 = pts[k]; var b: Vector3 = pts[k + 1]; var n := maxi(3, int(a.distance_to(b) / 0.4)); var last := a
			for i in range(1, n + 1):
				var q := a.lerp(b, float(i) / n)
				if i < n: q += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.14
				var s := (q - last).cross(cam.global_position - q).normalized() * (0.20 if pass_ == 0 else 0.05)
				var hot := Color(c, 0.75) if pass_ == 0 else Color(1, 1, 1, 1); var off := Color(hot, 0.0)
				for e in [s, -s]:          # bright in the middle, nothing at the edges
					for x in [[last, hot], [last + e, off], [q + e, off], [last, hot], [q + e, off], [q, hot]]: im.surface_set_color(x[1]); im.surface_add_vertex(x[0])
				last = q
		im.surface_end()
	var m := additive(Color.WHITE, false).duplicate() as StandardMaterial3D; var g := one(im, m, Vector3.ZERO)
	var t := create_tween(); t.tween_interval(0.06); t.tween_property(m, "albedo_color", Color(1, 1, 1, 0), 0.2); t.tween_callback(g.queue_free)
	for k in range(1, pts.size()): flash(pts[k], c, 1.1); sparks(pts[k], c, 6, 3.0)
	flash(pts[0], c, 1.5); light(pts[1], c, 4.0, 4.5, 0.25)
## Gold won from the fallen. What falls close together within a moment is one number, and never more than three float at once.
var coins := []          ## [label, sum, where, age, its motion]
func coin(at: Vector3, n: int, great: bool, far: bool) -> void:
	if quiet: return
	coins = coins.filter(func(c): return is_instance_valid(c[0]))
	var near_ := coins.filter(func(c): return c[3] < 0.45 and c[2].distance_to(at) < 3.5)
	if near_.is_empty() and coins.size() >= 3: near_ = [coins.reduce(func(a, b): return a if a[2].distance_to(at) < b[2].distance_to(at) else b)]
	if near_:
		var c: Array = near_[0]; c[1] += n; c[0].text = "+%d" % c[1]; c[4].kill(); c[0].modulate.a = 1.0; c[0].outline_modulate.a = 0.9; c[4] = drift(c[0], c[0].global_position.y, 0.7)
		if great: c[0].font_size = 30
		return
	var l := number(at, "+%d" % n, Color("ffd865"), 30 if great else 18 if far else 22, 11 if great else 8); coins.append([l, n, at, 0.0, drift(l, at.y, 0.9)])
func _process(dt: float) -> void:
	for c in coins: c[3] += dt
	for i in range(live.size() - 1, -1, -1):
		live[i][1] -= dt; if live[i][1] <= 0.0: var p: CPUParticles3D = live[i][0]; p.emitting = false; p.visible = false; pool.append(p); live.remove_at(i)
	for id in jolts.keys():
		var j: Array = jolts[id]; if not is_instance_valid(j[0]): jolts.erase(id); continue
		j[1] += dt; var k: float = minf(j[1] / j[2], 1.0); var l: float = k / 0.25 if k < 0.25 else 1.0 - smoothstep(0.25, 1.0, k); var m: Node3D = j[0]; m.position.y = j[3] * 4.0 * k * (1.0 - k); m.rotation = Vector3(j[4] * l, m.rotation.y, j[5] * l); if k >= 1.0: jolts.erase(id)
func label(at: Vector3, text: String, c := Color("ffd865"), size := 44, icon: Texture2D = null) -> void:
	if quiet: return
	var l := number(at, text, c, size, 14)
	if icon:
		var s := Sprite3D.new(); s.texture = icon; s.pixel_size = 0.0011 * size * 1.35 / icon.get_height(); s.fixed_size = true; s.billboard = BaseMaterial3D.BILLBOARD_ENABLED; s.no_depth_test = true; s.render_priority = 10; s.offset = Vector2(-icon.get_height() * (0.35 + 0.23 * text.length()), 0); l.add_child(s)
	drift(l, at.y, 1.1)
func number(at: Vector3, text: String, c: Color, size: int, rim: int) -> Label3D:
	var l := Label3D.new(); l.text = text; l.modulate = c; l.font_size = size; l.outline_size = rim; l.outline_modulate = Color(0.05, 0.05, 0.1, 0.9); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.fixed_size = true; l.pixel_size = 0.0011; l.font = load("res://assets/fonts/FiraSans-Bold.ttf"); l.render_priority = 10; l.outline_render_priority = 9
	add_child(l); l.global_position = at; return l
func drift(l: Label3D, y: float, up: float) -> Tween:
	var t := create_tween().set_parallel(); t.tween_property(l, "global_position:y", y + up, 1.1).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); t.tween_property(l, "modulate:a", 0.0, 0.4).set_delay(0.75); t.tween_property(l, "outline_modulate:a", 0.0, 0.4).set_delay(0.75); t.chain().tween_callback(l.queue_free); return t

# ------------------------------------------------------------------ the blows of the towers (shaders/blow_*.gdshader)
## One paint for all blows of a kind: what differs from one to the next is told to the node, so nothing is built in the middle of a fight.
var paints := {}
func paint(n: String) -> ShaderMaterial:
	if not paints.has(n): var m := ShaderMaterial.new(); m.shader = load("res://shaders/blow_%s.gdshader" % n); paints[n] = m
	return paints[n]
static func tell(n: GeometryInstance3D, what: Dictionary) -> void: for k: String in what: n.set_instance_shader_parameter(k, what[k])
## What a tower's blows are made of: made once, kept from one blow to the next, gone with the tower. sheet = a thin sheet on exactly the hexagons it strikes, flames = tongues of fire to all of them, stones = what jumps when the ground shakes, thrusts = one line from the wall into each, ray = the Cathedral's.
var kits := {}
func kit(t: Tower, part: String) -> Node3D:
	var id := t.get_instance_id(); var k: Dictionary = kits.get(id, {})
	if k and not is_same(k.cells, t.cells): for n in k.parts.values(): n.queue_free(); k.parts = {}; k.cells = t.cells          # the land has changed, or its reach
	if k.is_empty(): k = {"cells": t.cells, "parts": {}}; kits[id] = k; t.tree_exiting.connect(func(): for n in kits[id].parts.values(): n.queue_free(); kits.erase(id), CONNECT_ONE_SHOT)
	if not k.parts.has(part):
		var n: Node3D
		if part == "ray": n = Ray.new(); n.t = t; n.fx = self; add_child(n)
		elif part in ["sheet", "thrusts"]: n = one(sheet(t) if part == "sheet" else thrusts(t), paint({"sheet": "sheet", "thrusts": "streak"}[part]), t.position)
		else:
			var m := MultiMeshInstance3D.new(); m.multimesh = tongues(t) if part == "flames" else pebbles(t); m.material_override = paint({"flames": "flame", "stones": "stone"}[part]); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.custom_aabb = AABB(Vector3(-24, -6, -24), Vector3(48, 20, 48)); n = m; add_child(m); m.global_position = t.position
		n.visible = false; k.parts[part] = n
	return k.parts[part]
func sheet(t: Tower) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var b: Board = get_parent().board
	for v: Vector2i in t.cells:
		var p := b.over(v) - t.position + Vector3(0, 0.07, 0)
		for i in 6:
			st.set_uv(Vector2.RIGHT); st.add_vertex(p)
			for j in 2: st.set_uv(Vector2.ZERO); st.add_vertex(p + Vector3(cos((i + j) * PI / 3), 0, sin((i + j) * PI / 3)) * 0.965)
	return st.commit()
func tongues(t: Tower) -> MultiMesh:
	var b: Board = get_parent().board; var r := RandomNumberGenerator.new(); r.seed = t.cell.x * 97 + t.cell.y; var from := t.eye(); var l := []
	for v: Vector2i in t.cells:
		for i in 4: var p := b.over(v) + Vector3(r.randf_range(-0.62, 0.62), r.randf_range(0.18, 0.55), r.randf_range(-0.62, 0.62)); l.append([p, r.randf_range(0.0, 0.11), maxf(p.distance_to(from) / FIRE / 0.62, 0.30), r.randf_range(0.62, 1.08), r.randf()])
	return batch(l.slice(0, 160), t.position)
const FIRE := 19.0            ## how fast the fire flies, the same as Game.PACE.blast
func pebbles(t: Tower) -> MultiMesh:
	var b: Board = get_parent().board; var r := RandomNumberGenerator.new(); r.seed = t.cell.x * 89 + t.cell.y; var l := []
	for v: Vector2i in t.cells: for i in 5: var a := r.randf() * TAU; l.append([b.over(v) + Vector3(cos(a), 0.0, sin(a)) * r.randf_range(0.2, 0.85), r.randf_range(0.35, 1.15), r.randf_range(0.34, 0.56), r.randf_range(0.10, 0.27) * (1.5 if i == 0 else 1.0), r.randf()])
	return batch(l.slice(0, 160), t.position)
## l = [where, and the four numbers of INSTANCE_CUSTOM]
func batch(l: Array, middle: Vector3) -> MultiMesh:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = sphere; m.instance_count = l.size()
	for i in l.size(): m.set_instance_transform(i, Transform3D(Basis.IDENTITY, l[i][0] - middle)); m.set_instance_custom_data(i, Color(l[i][1], l[i][2], l[i][3], l[i][4]))
	return m
func thrusts(t: Tower) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var b: Board = get_parent().board; var at := Vector2(t.position.x, t.position.z)
	for v: Vector2i in t.cells:
		var near := t.foot[0]; for u in t.foot: if Hex.centre(u).distance_to(Hex.centre(v)) < Hex.centre(near).distance_to(Hex.centre(v)): near = u
		var from := Hex.centre(near).lerp(Hex.centre(v), 0.36); var to := Hex.centre(near).lerp(Hex.centre(v), 1.16); line(st, [Vector3(from.x - at.x, 0.62, from.y - at.y), Vector3(to.x - at.x, b.over(v).y - t.position.y + 0.50, to.y - at.y)])
	return st.commit()
## Puts one line into a mesh for the paint "streak".
static func line(st: SurfaceTool, pts: Array) -> void:
	var long := 0.0; var gone := 0.0; for i in pts.size() - 1: long += pts[i].distance_to(pts[i + 1])
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; var n := (b - a).normalized(); var f := gone / long; gone += a.distance_to(b); var g := gone / long
		for q in [[a, 0, f], [a, 1, f], [b, 1, g], [a, 0, f], [b, 1, g], [b, 0, g]]: st.set_normal(n); st.set_uv(Vector2(q[1], q[2])); st.add_vertex(q[0])
## The motion of a part of a kit: what it was still doing is forgotten.
func anew(n: Node3D) -> Tween:
	var was: Tween = n.get_meta("moves") if n.has_meta("moves") else null; if was: was.kill()
	var t := n.create_tween().set_parallel(); n.set_meta("moves", t); n.visible = true; return t
## Light runs over the hexagons a tower strikes, from the blow outwards, as fast as the blow itself.
func wave(t: Tower, from: Vector3, c: Color, pace: float, far: float, band := 1.0, tail := 0.0, after := 0.3) -> void:
	if quiet: return
	var n := kit(t, "sheet") as GeometryInstance3D; tell(n, {"from": from, "tint": c, "front": 0.0, "band": band, "tail": tail}); var w := anew(n)
	w.tween_method(func(x: float): n.set_instance_shader_parameter("front", x), 0.0, far + band, (far + band) / pace); w.tween_method(func(x: Color): n.set_instance_shader_parameter("tint", x), c, Color(c, 0), after).set_delay(maxf(far / pace - after * 0.4, 0.0)); w.chain().tween_callback(n.hide)
## The bear's fire: over every hexagon of his fan and no other.
func fire(t: Tower, from: Vector3, far: float) -> void:
	if quiet: return
	var n := kit(t, "flames") as GeometryInstance3D; tell(n, {"from": from, "age": 0.0}); var secs := far / FIRE / 0.62 + 0.12; var w := anew(n); w.tween_method(func(x: float): n.set_instance_shader_parameter("age", x), 0.0, secs, secs); w.chain().tween_callback(n.hide)
	wave(t, from, Color(1.0, 0.42, 0.08, 0.75), FIRE, far, 1.8, 0.75, 0.32); flash(from, Color(1, 0.72, 0.3), 2.6, 0.2); light(from + Vector3(0, 0.6, 0), Color(1, 0.55, 0.2), 7.0, 8.0, 0.55)
	var ahead := t.front() * far * 0.52; var mid := Vector3(from.x + ahead.x, t.position.y + 0.5, from.z + ahead.y)
	burst(mid, quad, additive(Color(1, 0.55, 0.15)), 22, 3.4, 1.1, 0.15, 1.0, 1.6, 70.0, far * 0.34); var s := create_tween(); s.tween_interval(0.22); s.tween_callback(func(): burst(mid + Vector3(0, 0.4, 0), sphere, matte(Color("3d3843")), 12, 1.3, 1.15, 0.62, 1.0, 1.7, 50.0, far * 0.36))
## The ground shakes from the blow outwards and its stones jump.
func quake(t: Tower, from: Vector3, pace: float, far: float) -> void:
	if quiet: return
	var n := kit(t, "stones") as GeometryInstance3D; tell(n, {"from": from, "front": 0.0, "pace": pace}); var secs := far / pace + 0.6; var w := anew(n); w.tween_method(func(x: float): n.set_instance_shader_parameter("front", x), 0.0, secs * pace, secs); w.chain().tween_callback(n.hide)
	wave(t, from, Color(1.0, 0.80, 0.48, 0.70), pace, far, 1.1, 0.12, 0.3); dust(from, 16, 0.55); chips(from + Vector3(0, 0.1, 0), Color("8d8172"), 12); shake = maxf(shake, 0.18)
## Pikes stab: a short bright line into each hexagon before the wall.
func thrust(t: Tower) -> void:
	if quiet: return
	var n := kit(t, "thrusts") as GeometryInstance3D; tell(n, {"tint": Color(0.92, 0.95, 1.0, 0.95), "width": 0.10, "head": 0.0, "tail": 0.75}); var w := anew(n)
	w.tween_method(func(x: float): n.set_instance_shader_parameter("head", x), 0.1, 1.0, 0.07); w.tween_method(func(x: float): n.set_instance_shader_parameter("tint", Color(0.92, 0.95, 1.0, x)), 0.95, 0.0, 0.16).set_delay(0.07); w.chain().tween_callback(n.hide)
## The wake of something fast along a line: its head is there after so many seconds.
func streak(pts: Array, c: Color, width: float, secs: float, after := 0.22) -> void:
	if quiet or pts.size() < 2: return
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); line(st, pts); var n := one(st.commit(), paint("streak"), Vector3.ZERO); tell(n, {"tint": c, "width": width, "head": 0.0, "tail": 0.8}); var w := anew(n)
	w.tween_method(func(x: float): n.set_instance_shader_parameter("head", x), 0.0, 1.0, secs); w.tween_method(func(x: float): n.set_instance_shader_parameter("tint", Color(c, x)), c.a, 0.0, after).set_delay(secs); w.chain().tween_callback(n.queue_free)
## The ray of the Cathedral stays as long as the tower keeps somebody in it (Tower.held).
func ray(t: Tower) -> void: if not quiet: kit(t, "ray").burn()

## What flies: "bolt", "stone", "boulder". Until such a model exists, something simple of the same size.
const SHELLS := {"quarrel": "bolt", "pierce": "bolt"}
const SIZE := {"spear": 1.0, "burr": 1.0, "pierce": 1.45, "quarrel": 0.95, "stone": 1.4, "boulder": 1.35, "pig": 1.25, "cow": 1.25, "goat": 1.25}          ## a little larger than life: one must see from high above what flies there
var made := {}
func shell(kind: String) -> Node3D:
	var n: String = SHELLS.get(kind, kind)
	if not made.has(n): made[n] = ResourceLoader.exists("res://assets/towers/proj_%s.glb" % n)
	var all := Node3D.new(); var m: Node3D
	if made[n]: m = Models.make("towers", "proj_" + n)
	elif n in ["bolt", "spear"]: m = Models.make("towers", "proj_arrow"); m.scale = Vector3.ONE * 1.9
	elif n in Tower.BEASTS:
		m = Node3D.new(); var legs := range(4).map(func(i): return [Vector3(0.12 * (i % 2 * 2 - 1), -0.28, 0.2 * (i / 2 * 2 - 1)), Vector3(0.09, 0.34, 0.09)])
		for q: Array in [[Vector3.ZERO, Vector3(0.42, 0.42, 0.72)], [Vector3(0, 0.06, -0.42), Vector3.ONE * 0.28]] + legs: var k := MeshInstance3D.new(); k.mesh = sphere; k.material_override = matte(Color({"pig": "eda9a0", "cow": "f2ece0", "goat": "b9a78c"}[n])); m.add_child(k); k.position = q[0]; k.scale = q[1]
	elif n == "burr": var k := MeshInstance3D.new(); k.mesh = sphere; k.material_override = matte(Color("7d9a4e")); k.scale = Vector3.ONE * 0.2; m = k
	else: var k := MeshInstance3D.new(); k.mesh = sphere; k.material_override = matte(Color("8f8a86")); k.scale = Vector3(1.0, 0.86, 0.93) * (0.95 if n == "boulder" else 0.46); m = k
	all.add_child(m); all.scale = Vector3.ONE * SIZE[kind]; return all
## A dark round spot on the ground: the shadow of a stone that is still high up. It hangs on that stone, so it goes when the stone goes.
var shades := {}
func shade(of: Node3D, at: Vector3) -> MeshInstance3D:
	if not shades.has(0): var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(0.02, 0.02, 0.05, 0.85); m.albedo_texture = glow_tex; m.disable_fog = true; m.disable_receive_shadows = true; m.render_priority = 1; shades[0] = m
	var n := MeshInstance3D.new(); n.mesh = quad; n.material_override = shades[0]; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.top_level = true; of.add_child(n); n.global_transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2).scaled(Vector3.ONE * 0.01), at + Vector3(0, 0.09, 0)); return n
## A stone comes down: dust low and wide, chips of rock and earth, nothing burns. In water it splashes.
func crash(at: Vector3, r: float, heavy: bool, wet := false) -> void:
	if quiet: return
	if wet: burst(at, sphere, matte(Color("cfe6f2")), 20 if heavy else 12, 4.6 + r, 0.7, 0.24 + 0.05 * r, 1.0, -9.0, 32.0, r * 0.22); ring(at, Color(0.75, 0.9, 1.0, 0.5), r, 0.6); shake = maxf(shake, 0.10 if heavy else 0.04); return
	burst(at + Vector3(0, 0.12, 0), sphere, matte(Color("c3b08e")), 22 if heavy else 13, r * 2.5, 0.85 if heavy else 0.65, 0.62 if heavy else 0.40, 1.0, 0.5, 86.0, r * 0.28); ring(at, Color(1.0, 0.90, 0.68, 0.34), r * 1.05, 0.4)
	burst(at + Vector3(0, 0.15, 0), sphere, matte(Color("8f8a86")), 14 if heavy else 9, 5.6 if heavy else 4.4, 0.8, 0.26 if heavy else 0.17, 1.0, -12.0, 58.0, 0.25); chips(at, Color("6b5240"), 10 if heavy else 6); shake = maxf(shake, 0.16 if heavy else 0.06)
	if heavy: burst(at + Vector3(0, 0.3, 0), sphere, matte(Color("a89778")), 9, 2.6, 1.25, 0.75, 1.0, 1.1, 28.0, 0.5)
## The great boulder lies in its hole for a moment, then it falls to pieces.
func rest(n: Node3D) -> void:
	if quiet: n.queue_free(); return
	var t := n.create_tween(); t.tween_property(n, "position:y", n.position.y - 0.12, 0.08); t.tween_interval(0.55); t.tween_callback(func(): chips(n.position + Vector3(0, 0.3, 0), Color("8f8a86"), 8)); t.tween_property(n, "scale", Vector3.ONE * 0.02, 0.22).set_ease(Tween.EASE_IN); t.tween_callback(n.queue_free)
## A dead animal bursts nothing but the mud it falls into: brown lumps, green ones among them, and a stink that hangs in the air. bad = sick or ripe: greener.
const STINK := Color("9fc24a")
func splat(at: Vector3, r: float, big: bool, bad: bool, wet: bool) -> void:
	if quiet: return
	if wet: crash(at, r * 0.8, false, true); return
	burst(at + Vector3(0, 0.1, 0), sphere, matte(Color("8c6844")), 26 if big else 20, r * 2.6, 0.85, 0.56 if big else 0.46, 1.0, -6.0, 72.0, r * 0.22); burst(at + Vector3(0, 0.15, 0), sphere, matte(STINK.darkened(0.25)), 16 if bad else 9, r * 2.2, 0.85, 0.34, 1.0, -7.0, 60.0, r * 0.2)
	burst(at + Vector3(0, 0.35, 0), sphere, matte(STINK), 14 if bad else 8, 1.1, 1.7, 0.62 if bad else 0.46, 1.0, 0.9, 75.0, r * 0.34); blot(at, r * (0.62 if big else 0.52)); ring(at, Color(0.62, 0.78, 0.30, 0.40), r, 0.45); shake = maxf(shake, 0.09 if big else 0.05)
## What is sick or ripe leaves a trail of stink behind it in the air.
func whiff(at: Vector3) -> void: burst(at, sphere, matte(STINK), 2, 0.3, 0.8, 0.34, 1.0, 0.5, 80.0, 0.12)
## The mud it leaves on the ground: a flat patch with a soft uneven edge that runs out in a blink and dries away.
var _blot: Mesh
func blot(at: Vector3, r: float) -> void:
	if not _blot:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var edge := range(48).map(func(i): var a: float = i * TAU / 48; var q := Vector2.from_angle(a) * (0.80 + 0.11 * sin(a * 5.0) + 0.09 * sin(a * 3.0 + 1.0) + 0.05 * sin(a * 8.0 + 2.0)); return Vector3(q.x, 0, q.y))
		for i in 48: for p: Vector3 in [Vector3(0, 0.05, 0), edge[i], edge[(i + 1) % 48]]: st.set_normal(Vector3.UP); st.add_vertex(p)
		_blot = st.commit()
	var n := one(_blot, matte(Color("86592c")), at + Vector3(0, 0.05, 0)); n.rotation.y = randf() * TAU; n.scale = Vector3(0.05, 1, 0.05)
	var t := create_tween(); t.tween_property(n, "scale", Vector3(r, 1, r), 0.12).set_ease(Tween.EASE_OUT); t.tween_interval(1.9); t.tween_property(n, "scale", Vector3(0.02, 1, 0.02), 0.5).set_ease(Tween.EASE_IN); t.tween_callback(n.queue_free)
## It lands on its back (Game.loose has turned it so), hops once and lies there stiff, then the mud takes it.
func flop(n: Node3D, at: Vector3) -> void:
	n.rotate_y(randf_range(-0.5, 0.5)); n.position = at + Vector3(0, 0.22, 0)
	var t := n.create_tween(); t.tween_property(n, "position:y", at.y + 0.46, 0.10).set_ease(Tween.EASE_OUT); t.tween_property(n, "position:y", at.y + 0.2, 0.10).set_ease(Tween.EASE_IN); t.tween_interval(1.1); t.tween_property(n, "position:y", at.y - 0.7, 0.4).set_ease(Tween.EASE_IN); t.tween_callback(n.queue_free)
## A bolt at the end of its way stands in the ground and quivers; after a while the earth takes it.
var stuck := []
func stick(n: Node3D) -> void:
	stuck = stuck.filter(func(x): return is_instance_valid(x)); if stuck.size() >= 10: stuck.pop_front().queue_free()
	stuck.append(n); var b := n.basis; var y := n.position.y; var t := n.create_tween(); t.tween_method(func(x: float): n.basis = b * Basis(Vector3.RIGHT, sin(x * 52.0) * 0.17 * exp(-x * 5.0)), 0.0, 1.0, 1.0); t.tween_interval(1.4); t.tween_property(n, "position:y", y - 0.9, 0.6).set_ease(Tween.EASE_IN); t.tween_callback(n.queue_free)
## Whoever is struck hard shows it: thrown up and back, then on his feet again. away = where the blow drives him (x, z). jolts: whose -> [his model, seconds gone, of so many, how high, leaning]
var jolts := {}
func jolt(f: Foe, away: Vector2, high: float, lean: float, secs := 0.3) -> void:
	if quiet or not f.model or f.dead: return
	var was: Array = jolts.get(f.get_instance_id(), []); if was and was[1] < was[2] * 0.7 and high < was[3] * 2.0: return          # he is still reeling
	var k := 1.0 / maxf(f.d.size, 0.8); var b := away.normalized().rotated(f.face) * lean * k; jolts[f.get_instance_id()] = [f.model, 0.0, secs, high * k, b.y, -b.x]          # a troll hardly lifts his feet

## Behind the title (Warm): every paint of the blows is drawn once, very small, on meshes made just like the real ones, so the first blow of the night stops nothing.
func rehearse(p: Vector3) -> void:
	FxForge.of(get_parent()).rehearse(p)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); for q in [Vector3.ZERO, Vector3(0.02, 0, 0), Vector3(0, 0, 0.02)]: st.set_uv(Vector2.ZERO); st.add_vertex(q)
	var lines := SurfaceTool.new(); lines.begin(Mesh.PRIMITIVE_TRIANGLES); line(lines, [Vector3.ZERO, Vector3(0.02, 0, 0)]); var strip := lines.commit(); var l: Array[Node3D] = [one(st.commit(), paint("sheet"), p), one(strip, paint("streak"), p), one(strip, paint("ray"), p), shell("stone")]
	tell(l[0], {"from": p, "tint": Color(1, 1, 1, 0.01), "front": 9.0}); tell(l[1], {"width": 0.01, "tint": Color(1, 1, 1, 0.01)}); tell(l[2], {"begin": p, "end": p + Vector3(0.02, 0, 0), "on": 0.01})
	for n in ["flame", "stone"]: var m := MultiMeshInstance3D.new(); m.multimesh = batch([[p, 0.0, 1.0, 0.01, 0.5]], p); m.material_override = paint(n); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); m.global_position = p; tell(m, {"from": p, "age": 0.4, "front": 4.0}); l.append(m)
	add_child(l[3]); l[3].global_position = p; l[3].scale = Vector3.ONE * 0.01; shade(l[3], p)
	var t := create_tween(); t.tween_interval(0.5); t.tween_callback(func(): for n in l: n.queue_free())

## A steady ray from a tower to the one it burns. It thickens and turns to gold with the heat, glides to the next enemy instead of jumping, and fades when nobody is left.
class Ray extends Node3D:
	var t: Tower
	var fx: Fx
	var beam := MeshInstance3D.new()
	var spot := MeshInstance3D.new()
	var lamp := OmniLight3D.new()
	var to := Vector3.ZERO
	var heat := 0.0
	var on := 0.0
	var spark := 0.0
	static var strip: Mesh
	func _ready() -> void:
		if not strip: var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); Fx.line(st, range(9).map(func(i): return Vector3(0, i / 8.0, 0))); strip = st.commit()
		beam.mesh = strip; beam.material_override = fx.paint("ray"); beam.custom_aabb = AABB(Vector3(-400, -20, -400), Vector3(800, 80, 800)); spot.mesh = fx.quad; spot.material_override = fx.additive(Color(1.0, 0.74, 0.30))
		lamp.light_color = Color(1.0, 0.72, 0.34); lamp.omni_range = 3.8; lamp.light_energy = 0.0
		for n: Node3D in [beam, spot, lamp]: add_child(n); if n is MeshInstance3D: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	func burn() -> void: visible = true; set_process(true)
	func _process(dt: float) -> void:
		var g := fx.get_parent(); var live: bool = g.state == g.NIGHT and is_instance_valid(t.held) and not t.held.dead and t.cells.has(t.held.cell)
		if live: var aim := t.held.chest(); to = aim if on <= 0.0 else to.lerp(aim, 1.0 - exp(-dt * (24.0 if to.distance_to(aim) < 0.5 else 11.0)))
		var hot: float = clampf(t.heat / maxf(t.d.get("hotter", 5.0) - 1.0, 0.1), 0.0, 1.0) if live else heat * 0.6
		heat = lerpf(heat, hot, 1.0 - exp(-dt * (4.0 if hot > heat else 8.0))); on = move_toward(on, float(live), dt * (7.0 if live else 4.0)); g.sfx.ray(on * (0.35 + 0.65 * heat))
		if on <= 0.0: visible = false; heat = 0.0; set_process(false); return
		Fx.tell(beam, {"begin": t.eye(), "end": to, "heat": heat, "on": on}); spot.position = to; spot.scale = Vector3.ONE * on * lerpf(0.55, 2.3, heat) * (1.0 + 0.05 * sin(Time.get_ticks_msec() * 0.011)); lamp.position = to + Vector3(0, 0.5, 0); lamp.light_energy = on * lerpf(0.5, 4.2, heat)
		spark -= dt * (0.4 + heat)
		if live and spark <= 0.0: spark = 0.16; fx.sparks(to, Color(1.0, 0.66, 0.22), 3, 2.6 + heat * 2.0, 0.13 + 0.08 * heat); if heat > 0.55 and randf() < 0.4: fx.burst(to, fx.sphere, fx.matte(Color("4b4552")), 2, 1.0, 0.8, 0.26, 1.0, 1.6, 30.0, 0.15)
