class_name Heavens
## What one sees of the great skills (deeds.gd has their rules): the Angel of Dawn over the castle, the Old Wyrm on his road, the shield of light before the gate. Each is made once and kept; no picture needs more than a handful of draws.
static func stage(g: Node3D, d: Deeds) -> void:
	if Skills.number(g, "angel", 0.0) > 0.0 and not is_instance_valid(d.angel): var a := Angel.new(); a.g = g; g.add_child(a); d.angel = a
	elif Skills.number(g, "angel", 0.0) <= 0.0 and is_instance_valid(d.angel): d.angel.queue_free(); d.angel = null
static func wyrm(g: Node3D, cells: Array) -> void: var n := Wyrm.new(); n.g = g; n.cells = cells; g.add_child(n)
## A day begins again while he is still in the air: he and his fire are gone.
static func leave(g: Node3D) -> void: for n in g.get_children(): if n is Wyrm: n.queue_free()
static func strip() -> Mesh:
	if not _strip: var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); Fx.line(st, range(9).map(func(i): return Vector3(0, i / 8.0, 0))); _strip = st.commit()
	return _strip
static var _strip: Mesh
## White that shines by itself.
static func kindle(n: Node3D) -> void:
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var s := mi.mesh.surface_get_material(i); if not s in [Models.mat("unit_vc"), Models.mat("unit_metal")]: continue
			if not _white.has(s): var m := ShaderMaterial.new(); m.shader = load("res://shaders/radiant.gdshader"); m.set_shader_parameter("metal", float(s == Models.mat("unit_metal"))); _white[s] = m
			mi.set_surface_override_material(i, _white[s])
static var _white := {}
static var _aegis: ShaderMaterial
static func aegis() -> ShaderMaterial:
	if not _aegis: _aegis = ShaderMaterial.new(); _aegis.shader = load("res://shaders/aegis.gdshader")
	return _aegis
## The Sanctuary takes a blow: a shield of white light stands before the gate for a moment.
static func shield(g: Node3D, f: Foe) -> void:
	var n: MeshInstance3D = g.fx.one(g.fx.quad, aegis(), f.position + Vector3(0, 1.15, 0)); n.scale = Vector3.ONE * 3.0; n.set_instance_shader_parameter("age", 0.0)
	var t := n.create_tween(); t.tween_method(func(x: float): n.set_instance_shader_parameter("age", x), 0.0, 1.0, 0.8); t.tween_callback(n.queue_free)
	g.fx.ring(f.position, Color(1.0, 0.95, 0.75), 1.6, 0.5); g.fx.light(f.position + Vector3(0, 1.4, 0), Color(1.0, 0.93, 0.75), 4.0, 5.0, 0.5); g.sfx.play("shield", -7, 1.25)

class Angel extends Node3D:
	var g: Node3D
	var body: Node3D
	var ap: AnimationPlayer
	var hand: Node3D
	var round_ := -0.6
	var here := 0.0               ## 0 = high up and gone, 1 = in her circle
	var beams: Array[MeshInstance3D] = []
	var aims: Array = []          ## [whom, where he was]
	var glow := 0.0
	var halo := MeshInstance3D.new()
	const TALL := 1.45
	const WIDE := 3.6
	const HIGH := 6.4
	func _ready() -> void:
		body = Models.make("units", "angel"); add_child(body); ap = Models.anim(body); hand = body.find_child("Star", true, false); if ap: ap.play("idle")
		Heavens.kindle(body); halo.mesh = g.fx.quad; halo.material_override = g.fx.additive(Color(1.0, 0.84, 0.52, 0.30)); halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(halo); halo.position.y = 0.4
		for i in 2: var b := MeshInstance3D.new(); b.mesh = Heavens.strip(); b.material_override = g.fx.paint("ray"); b.top_level = true; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.custom_aabb = AABB(Vector3(-400, -20, -400), Vector3(800, 80, 800)); b.visible = false; add_child(b); beams.append(b)
		visible = false
	func smite(l: Array) -> void:
		glow = 1.0; aims = l.map(func(f: Foe): return [f, f.breast()]); if ap: ap.stop(); ap.play("strike"); ap.queue("idle")
		for q: Array in aims: g.fx.flash(q[1], Color(1.0, 0.92, 0.66), 2.2, 0.3); g.fx.sparks(q[1], Color(1.0, 0.9, 0.6), 9, 3.4, 0.2); g.fx.ring(q[0].position, Color(1.0, 0.9, 0.6), 1.1, 0.4)
		g.fx.light(aims[0][1] + Vector3(0, 0.6, 0), Color(1.0, 0.88, 0.6), 4.0, 5.0, 0.35); g.sfx.play("orb", -12, 1.5)
	func _process(dt: float) -> void:
		var on: bool = g.state in [g.DUSK, g.NIGHT]; here = move_toward(here, float(on), dt / 2.4); visible = here > 0.0; if not visible: aims.clear(); return
		var k := smoothstep(0.0, 1.0, here); round_ += dt * 0.32; var c: Vector3 = g.castle.position
		position = c + Vector3(cos(round_) * WIDE, HIGH + (1.0 - k) * 9.0 + sin(round_ * 3.0) * 0.18, sin(round_) * WIDE)
		var to := Hex.yaw(Vector2(-sin(round_), cos(round_)))
		if glow > 0.3 and aims: var a: Vector3 = aims[0][1] - position; to = Hex.yaw(Vector2(a.x, a.z))          # she turns to whom she strikes
		body.rotation.y = lerp_angle(body.rotation.y, to, 1.0 - exp(-dt * 7.0)); body.scale = Vector3.ONE * lerpf(0.5, TALL, k); halo.scale = Vector3.ONE * (5.2 + 3.0 * glow) * k; glow = maxf(0.0, glow - dt / 0.75)
		for i in 2:
			var b := beams[i]; b.visible = i < aims.size() and glow > 0.0; if not b.visible: continue
			if is_instance_valid(aims[i][0]) and not aims[i][0].dead: aims[i][1] = aims[i][0].breast()
			Fx.tell(b, {"begin": hand.global_position if hand else global_position + Vector3(0, 1.2, 0), "end": aims[i][1], "heat": 0.75 * glow, "on": smoothstep(0.0, 0.55, glow)})

class Wyrm extends Node3D:
	var g: Node3D
	var cells: Array = []
	var body: Node3D
	var ap: AnimationPlayer
	var t := 0.0
	var way: Array[Vector3] = []          ## where his body is at each beat: one before the road, one for each hexagon, one beyond
	var fire: MultiMeshInstance3D
	var sheet: MeshInstance3D
	var lamp := OmniLight3D.new()
	var roared := false
	const ABOVE := 3.7
	const LEAD := 2.6             ## the fire lands so far before him
	const AWAY := 2.6             ## seconds until he is gone
	func _ready() -> void:
		body = Models.make("units", "wyrm"); add_child(body); ap = Models.anim(body); if ap: ap.play("idle", -1, 1.0)
		var b: Board = g.board; var mids: Array = cells.map(func(v): return b.over(v)); var n := cells.size()
		for i in n:          # round the bends in one sweep, and over whatever stands beside the road
			var sum := Vector3.ZERO; var high := -9.0; var c := 0.0; for j in range(maxi(0, i - 3), mini(n, i + 4)): sum += mids[j]; c += 1.0; high = maxf(high, mids[j].y)
			for v: Vector2i in Hex.near(cells[i].x & 1, 1).map(func(q): return cells[i] + q[1]): if g.w.h.has(v): high = maxf(high, g.w.h[v] * Hex.LEVEL - 1.2)
			var p := sum / c; way.append(Vector3(p.x, high + ABOVE, p.z))
		var first := (way[mini(3, n - 1)] - way[0]) * Vector3(1, 0, 1); first = first.normalized() if first.length() > 0.1 else Vector3.FORWARD
		var last := (way[n - 1] - way[maxi(0, n - 4)]) * Vector3(1, 0, 1); last = last.normalized() if last.length() > 0.1 else first
		for i in n: way[i] -= (first if i < 2 else last if i > n - 3 else ((way[i + 1] - way[i - 1]) * Vector3(1, 0, 1)).normalized()) * LEAD
		come = way[0] - first * 26.0 + Vector3(0, 11, 0); gone = way[n - 1] + last * 34.0 + Vector3(0, 20, 0)
		burn(mids, first)
		lamp.light_color = Color(1.0, 0.5, 0.16); lamp.omni_range = 9.0; lamp.light_energy = 0.0; lamp.top_level = true; add_child(lamp); _process(0.0)
	var come: Vector3
	var gone: Vector3
	## Where he is after so many seconds.
	func at(s: float) -> Vector3:
		var there: float = Deeds.WYRM.comes; var pace: float = Deeds.WYRM.pace; var n := way.size(); var over := (n - 1) / pace
		if s < there: var k := s / there; var a := way[0]; var v := (way[1] - way[0]) * pace * there; return a.lerp(come, 1.0) * pow(1.0 - k, 2.0) + (a - v * 0.5) * 2.0 * k * (1.0 - k) + a * k * k
		if s < there + over: var x := (s - there) * pace; var i := mini(int(x), n - 2); return way[i].cubic_interpolate(way[i + 1], way[maxi(0, i - 1)], way[mini(n - 1, i + 2)], x - i)
		var k := (s - there - over) / AWAY; var a := way[n - 1]; var v := (way[n - 1] - way[n - 2]) * pace * AWAY; return a * pow(1.0 - k, 2.0) + (a + v * 0.5) * 2.0 * k * (1.0 - k) + gone * k * k
	## All flames of the whole road in one batch: tongues that fly from his jaws to the ground, and the fire that stays there (blow_wyrm.gdshader).
	func burn(mids: Array, first: Vector3) -> void:
		var r := RandomNumberGenerator.new(); r.seed = 7; var l := []; var b: Board = g.board; var there: float = Deeds.WYRM.comes; var pace: float = Deeds.WYRM.pace
		for i in cells.size():
			var when := there + i / pace; var jaws: Vector3 = at(when) + ((mids[i] - at(when)) * Vector3(1, 0, 1)).normalized() * 2.2 + Vector3(0, 0.1, 0) if i else at(when) + first * 2.2
			var side: Array = [cells[i]]; for d in 6: var v := Hex.next(cells[i], d); if g.w.h.has(v) and absi(g.w.h[v] - g.w.h[cells[i]]) <= 1: side.append(v)
			for j in 13:
				var v: Vector2i = side[0] if j < 7 else side[r.randi() % side.size()]; var p := b.over(v) + Vector3(r.randf_range(-0.7, 0.7), r.randf_range(0.15, 0.5), r.randf_range(-0.7, 0.7))
				l.append([p, when - 0.20 + r.randf_range(-0.1, 0.16), r.randf_range(0.75, 1.15), r.randf_range(0.85, 1.5), r.randf(), jaws - p])
			for j in 7: var a := r.randf() * TAU; var p: Vector3 = mids[i] + Vector3(cos(a), 0, sin(a)) * r.randf_range(0.05, 0.8) + Vector3(0, 0.12, 0); l.append([p, when + r.randf_range(0.05, 0.4), Deeds.WYRM.burns * r.randf_range(0.65, 1.0), r.randf_range(0.34, 0.66), 1.0 + r.randf(), Vector3.ZERO])
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.use_colors = true; m.mesh = g.fx.sphere; m.instance_count = l.size()
		for i in l.size(): var q: Array = l[i]; m.set_instance_transform(i, Transform3D(Basis.IDENTITY, q[0])); m.set_instance_custom_data(i, Color(q[1], q[2], q[3], q[4])); m.set_instance_color(i, Color(q[5].x, q[5].y, q[5].z))
		fire = MultiMeshInstance3D.new(); fire.multimesh = m; fire.material_override = g.fx.paint("wyrm"); fire.top_level = true; fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; fire.custom_aabb = AABB(Vector3(-400, -20, -400), Vector3(800, 80, 800)); add_child(fire)
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in cells.size(): for c in 6:
			var p: Vector3 = mids[i] + Vector3(0, 0.07, 0); st.set_uv(Vector2(1, float(i))); st.add_vertex(p)
			for e in 2: st.set_uv(Vector2(0, float(i))); st.add_vertex(p + Vector3(cos((c + e) * PI / 3), 0, sin((c + e) * PI / 3)) * 0.98)
		sheet = MeshInstance3D.new(); sheet.mesh = st.commit(); sheet.material_override = g.fx.paint("scorch"); sheet.top_level = true; sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(sheet)
	func _process(dt: float) -> void:
		t += dt; var there: float = Deeds.WYRM.comes; var over: float = (cells.size() - 1) / Deeds.WYRM.pace; var p := at(t); var q := at(t + 0.12); var d := q - p; position = p
		if d.length() > 0.001:
			var yaw := Hex.yaw(Vector2(d.x, d.z)); var d2 := at(t + 0.4) - at(t + 0.28); var bend := angle_difference(yaw, Hex.yaw(Vector2(d2.x, d2.z)))
			body.rotation = Vector3(clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.5, 0.5) * 0.8, yaw, lerp_angle(body.rotation.z, clampf(bend * 1.3, -0.6, 0.6), 1.0 - exp(-dt * 6.0)))
		body.visible = t < there + over + AWAY
		if ap and t > there - 0.35 and t < there + over and ap.current_animation != "fire": ap.play("fire", 0.2)
		if ap and t >= there + over + 0.1 and ap.current_animation == "fire": ap.play("idle", 0.3)
		if not roared: roared = true; g.sfx.play("boss", -4, 0.75)
		if t >= there - 0.15 and t - dt < there - 0.15: g.sfx.play("roar", -2, 0.7); g.fx.shake = maxf(g.fx.shake, 0.08)
		var i := clampf((t - there) * Deeds.WYRM.pace, 0.0, cells.size() - 1.0); var hot := smoothstep(there - 0.2, there + 0.1, t) * (1.0 - smoothstep(there + over + 0.2, there + over + 1.6, t)); lamp.position = g.board.over(cells[int(i)]) + Vector3(0, 1.6, 0); lamp.light_energy = 7.0 * hot
		Fx.tell(fire, {"age": t}); Fx.tell(sheet, {"head": (t - there) * Deeds.WYRM.pace, "fade": 1.0 - smoothstep(there + over + Deeds.WYRM.burns * 0.5, there + over + Deeds.WYRM.burns, t)})
		if t > there + over + maxf(AWAY, Deeds.WYRM.burns) + 0.2: queue_free()
