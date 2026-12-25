class_name LandGhost
extends Node3D
## The shape of a piece of land on the spot where it would lie: hexagons in clear colours at their true heights, the new road as running red arrows, the new enemy gate.
##     ghost.show_piece(piece, roads, from, eye, near)      ghost.leave()          near = heights of the land that is there already, so the shape joins it
## It puts itself together: hexagon after hexagon flies in out of the mist and snaps into its place, from the open mouth outward, then trees, road and gate (shaders/ghost_land.gdshader).
## What stands before the road or the gate is drawn thin, and both shine through it: nobody has to guess where the enemy comes from.
const GROUND := {-1: "8fc4e8", 0: "a9cf62", 1: "7fb052", 2: "c9bb5c", 3: "b08a62", 4: "a4abb8", 5: "eef4fb", 6: "bcc46a", 7: "a8dcf4"}
var body := MeshInstance3D.new()
var way := MeshInstance3D.new()
var hint := MeshInstance3D.new()        ## the road once more, thin: this one shines through rocks
var gates: Array[Node3D] = []
var stops: Array[Vector3] = []          ## where the new gates stand, for the signs
var mats: Array[ShaderMaterial] = []
var tw: Tween
var still := false
var how := 1.0                         ## how far it is with putting itself together, 0..1
var going := false                     ## it is fading away
var beat := 0; var known := {}         ## for the sound of stones; the cards that were seen here already
signal knock(how: float)               ## some hexagons have snapped in;  1.0 = the gate stands
var task := -1; var made := []; var want: Array = []; var next_: Array = []          ## a shape is worked out on a thread; it appears a frame or two later
static var _cache := {}                ## the last few shapes, so that going back to a card costs nothing

func _ready() -> void:
	for a in [[body, "ghost_land", 12, 0.0], [hint, "ghost_road", 13, 1.0], [way, "ghost_road", 15, 0.0]]:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % a[1]); m.render_priority = a[2]; if a[1] == "ghost_road": m.set_shader_parameter("through", a[3])
		a[0].material_override = m; a[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; a[0].extra_cull_margin = 40.0; add_child(a[0]); mats.append(m)
	visible = false
func set_all(k: String, x: float) -> void: for m in mats: m.set_shader_parameter(k, x)
func leave() -> void:
	next_ = []; want = []
	if not visible: return
	if tw: tw.kill()
	going = true; tw = create_tween(); tw.tween_method(func(x: float): set_all("there", x), 1.0, 0.0, 0.01 if still else 0.16); tw.tween_callback(hide)
static func key_of(p) -> Array: return [p.card, p.cells.size(), p.cells[0], p.cells[p.cells.size() - 1], hash(p.land.h), hash(p.closed)]
## from = the middle of the open mouth it grows out of; eye = where the camera stands (what is near is drawn first, so nothing shines through)
func show_piece(p, roads: Array, from: Vector2, eye: Vector3, near := {}) -> void:
	stops.clear(); for v: Vector2i in p.land.spawn: var c := Hex.centre(v); stops.append(Vector3(c.x, p.land.h[v] * Hex.LEVEL, c.y))
	var job := [key_of(p), p, roads, from, eye, near]; want = job
	if _cache.has(job[0]): _put(job)
	elif still: _cache[job[0]] = shape(p, roads, from, eye, near); _put(job)
	else:          # until it is worked out the old shape stays as it is; the signs of the new gates wait already
		if tw and not going: tw.kill()
		how = 0.0
		if task >= 0: next_ = job
		else: _begin(job)
func _begin(job: Array) -> void: next_ = []; made = [job, null]; var m := made; task = WorkerThreadPool.add_task(func(): m[1] = shape(job[1], job[2], job[3], job[4], job[5]))
func _process(_dt: float) -> void:
	if task < 0 or not WorkerThreadPool.is_task_completed(task): return
	WorkerThreadPool.wait_for_task_completion(task); task = -1
	if _cache.size() > 24: _cache.clear()
	_cache[made[0][0]] = made[1]
	if want and want[0] == made[0][0]: _put(want)
	elif next_: _begin(next_)
func _exit_tree() -> void: if task >= 0: WorkerThreadPool.wait_for_task_completion(task); task = -1
static func shape(p, roads: Array, from: Vector2, eye: Vector3, near: Dictionary) -> Array: return [_body(p, roads, from, eye, near), _way(p.land, roads, from, near, p.led)]
func _put(job: Array) -> void:
	var p = job[1]; next_ = []; if visible and not going and body.mesh == _cache[job[0]][0] and (how > 0.0 or still): return          # it stands there already, or is about to: looking round takes nothing apart
	going = false; body.mesh = _cache[job[0]][0]; way.mesh = _cache[job[0]][1]; hint.mesh = way.mesh
	for g in gates: g.queue_free()
	gates.clear(); mats.resize(3)
	for i in p.land.spawn.size(): var g := Models.make("terrain", "portal"); add_child(g); g.position = stops[i]; g.rotation.y = Hex.dir_yaw(p.land.spawn_dir[i]); g.scale = Vector3.ONE * 1.5; dress(g); gates.append(g)
	visible = true; set_all("there", 1.0); mats[0].set_shader_parameter("mouth", job[3])
	if tw: tw.kill()
	if still: gather(1.0); return
	var again := known.has(p.card); known[p.card] = true; beat = 0; var at := 0.5 if again else 0.0; gather(at); tw = create_tween(); tw.tween_method(gather, at, 1.0, AGAIN if again else FIRST)
const FIRST := 1.7; const AGAIN := 0.5          ## seconds: a card for the first time, all of it; the same one turned, or seen before, only the second half: who compares wants to see road and gate at once
func gather(x: float) -> void:
	how = x; set_all("shown", x); var b := int(x * 16.0)
	if b != beat: beat = b; if x >= 1.0 or b in range(4, 14): knock.emit(x)
func dress(n: Node3D) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for k in m.mesh.get_surface_count():
			var o := m.mesh.surface_get_material(k) as BaseMaterial3D; var s := ShaderMaterial.new(); s.shader = load("res://shaders/ghost_gate.gdshader"); s.render_priority = 16
			if o: s.set_shader_parameter("tint", o.albedo_color); s.set_shader_parameter("dots", o.vertex_color_use_as_albedo); if o.albedo_texture: s.set_shader_parameter("skin", o.albedo_texture)
			if o and o.emission_enabled: s.set_shader_parameter("glow", o.emission); s.set_shader_parameter("lit", o.emission_energy_multiplier)
			m.set_surface_override_material(k, s); mats.append(s)
		var x := ShaderMaterial.new(); x.shader = load("res://shaders/ghost_seen.gdshader"); x.render_priority = 14; mats.append(x); var q := MeshInstance3D.new(); q.mesh = m.mesh; q.material_override = x; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.add_child(q)
## What of this land stands between the eye and a place on it: the hexagons in the way. at = the place, h = heights.
static func before(h: Dictionary, eye: Vector3, at: Vector3, top: float) -> Array:
	var o := []; var d := eye - at; var most := clampf((top - at.y) / maxf(d.y, 0.1), 0.0, 1.0); var n := ceili(Vector2(d.x, d.z).length() * most / 0.4)
	for i in range(1, n + 1):
		var p := at + d * (most * i / n); var v := Hex.at(p.x, p.z)
		if h.get(v, -9) * Hex.LEVEL > p.y + 0.05 and not v in o: o.append(v)
	return o
## Which hexagons hide the new gates or the new road, and how much is hidden: {"cells", "gates", "road"} (road 0..1).
static func hiding(p, roads: Array, eye: Vector3) -> Dictionary:
	var h: Dictionary = p.land.h; var top := 0.0; var o := {"cells": {}, "gates": 0, "road": 0.0}; var n := 0; var bad := 0
	for v in h: top = maxf(top, h[v] * Hex.LEVEL)
	for v: Vector2i in p.land.spawn: var c := Hex.centre(v); var l := before(h, eye, Vector3(c.x, h[v] * Hex.LEVEL + 1.5, c.y), top); o.gates += int(l.size() > 0); for u in l + before(h, eye, Vector3(c.x, h[v] * Hex.LEVEL + 0.4, c.y), top): o.cells[u] = true
	for r: Array in roads: for v: Vector2i in r: if h.has(v): var c := Hex.centre(v); var l := before(h, eye, Vector3(c.x, maxf(h[v] * Hex.LEVEL, Hex.WATER) + 0.25, c.y), top); n += 1; bad += int(l.size() > 0); for u in l: o.cells[u] = true
	o.road = float(bad) / maxi(n, 1); return o
static func _body(p, roads: Array, from: Vector2, eye: Vector3, near: Dictionary) -> ArrayMesh:
	var l: Land = p.land; var kind := {}; for v in l.forest: kind[v] = Color("4f8a46")
	for v in l.moor: kind[v] = Color(GROUND[6])
	for v in l.lawn: kind[v] = Color(GROUND[0])
	for v in l.ice: kind[v] = Color(GROUND[7])
	for v in p.extra.get("field", []): kind[v] = Color("e2b03c")
	for v in l.rocks: kind[v] = Color("9a9298")
	for v in l.crystal: kind[v] = Color("7cc8ff")
	for v in l.tarn + Array(p.extra.get("brook", [])): kind[v] = Color(GROUND[-1])
	var far := 1.0; var ground := 9; for v: Vector2i in l.h: far = maxf(far, Hex.centre(v).distance_to(from)); ground = mini(ground, maxi(l.h[v], -1))
	var thin: Dictionary = hiding(p, roads, eye).cells; var list := l.h.keys(); var e := Vector2(eye.x, eye.z)          # what is thin is drawn last, from the back to the front: the land behind it is there already
	list.sort_custom(func(a, b): var x := thin.has(a); return Hex.centre(a).distance_squared_to(e) < Hex.centre(b).distance_squared_to(e) != x if x == thin.has(b) else not x)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_custom_format(0, SurfaceTool.CUSTOM_RGBA_FLOAT)
	for v: Vector2i in list:
		var lv: int = l.h[v]; var y := maxf(lv * Hex.LEVEL, Hex.WATER) + 0.06; var c := Hex.centre(v); var look := World.look(lv); var beside := range(6).any(func(d): return near.has(Hex.next(v, d))); var tint: Color = kind.get(v, Color(GROUND[maxi(look, -1)])); tint = tint.srgb_to_linear() * (1.0 + (absi(hash(v)) % 100 / 100.0 - 0.5) * 0.08); tint.a = 0.42 if thin.has(v) else 1.0; var t := c.distance_to(from) / far; var ring := PackedVector3Array(); var whim := absi(hash(Vector3i(v.x, v.y, 91))) % 98 / 99.0; var home := Color(c.x, c.y, whim, y)
		for i in 6: ring.append(Vector3(c.x + cos(i * PI / 3), y, c.y + sin(i * PI / 3)))
		for d in 6:          # the sides that show: toward lower land, down to the land that is there already, and round the outside, where they thin out
			var u := Hex.next(v, d); var out: bool = not l.h.has(u) and (not near.has(u) or near[u] * Hex.LEVEL + 0.11 >= y); var low: float = maxf(ground * Hex.LEVEL - 1.8, y - 1.8 if beside else -99.0) if out else maxf(l.h.get(u, near.get(u, 0)) * Hex.LEVEL, Hex.WATER) + 0.06
			var air := low > y - 0.05; if air: low = y - 1.0; out = false          # a side between two neighbours: only seen while the hexagon is in the air
			home.b = whim + float(air); st.set_custom(0, home)
			var o: Vector2 = Hex.DIRS[d]; var m := posmod(roundi((atan2(o.y, o.x) - PI / 6) / (PI / 3)), 6); var a := ring[m]; var b := ring[(m + 1) % 6]; var side := tint.lerp(Color("8a6a4c").srgb_to_linear(), 0.6); side.a = tint.a
			var q := [a, b, Vector3(a.x, low, a.z), Vector3(b.x, low, b.z)]
			for k: int in [0, 2, 1, 1, 2, 3]: st.set_color(side); st.set_normal(Vector3(o.x, 0, o.y)); st.set_uv(Vector2(0, 0.0002 if k < 2 else y - low)); st.set_uv2(Vector2(t, 1.0 + (y - low if k < 2 else 0.0) if out else 0.0)); st.add_vertex(q[k])
		home.b = whim; st.set_custom(0, home)
		for i in 6:
			for q: Array in [[Vector3(c.x, y, c.y), 0.0], [ring[i], 1.0], [ring[(i + 1) % 6], 1.0]]: st.set_color(tint); st.set_normal(Vector3.UP); st.set_uv(Vector2(q[1], 0)); st.set_uv2(Vector2(t, 0)); st.add_vertex(q[0])
		var n := 3 if v in l.forest else 2 if v in l.crystal else 0          # a few trees and crystals, as simple cones
		for i in n:
			var h := absi(hash(Vector3i(v.x, v.y, i))); var r := 0.42 if v in l.forest else 0.20; var high := (1.5 if v in l.forest else 1.3) * (0.8 + h % 40 / 100.0); var f := Vector3(c.x + cos(i * 2.1 + h % 7) * 0.45, y, c.y + sin(i * 2.1 + h % 7) * 0.45); st.set_custom(0, Color(f.x, f.z, whim + 2.0, y)); var leaf := Color("3f7a3e").srgb_to_linear() if v in l.forest else Color("a8e0ff").srgb_to_linear()
			for k in 6: var a := f + Vector3(cos(k * PI / 3), 0, sin(k * PI / 3)) * r; var b := f + Vector3(cos((k + 1) * PI / 3), 0, sin((k + 1) * PI / 3)) * r; var nn := Vector3(cos((k + 0.5) * PI / 3), 0.5, sin((k + 0.5) * PI / 3)); for q in [f + Vector3(0, high, 0), a, b]: st.set_color(leaf); st.set_normal(nn); st.set_uv(Vector2.ZERO); st.set_uv2(Vector2(t, 0)); st.add_vertex(q)
	for k: Array in l.kings:          # a king is a pillar with shoulders
		var c := Hex.centre(k[0]); var y: float = l.h.get(k[0], 0) * Hex.LEVEL; var s: float = k[2] if k.size() > 2 else 1.0; var t := c.distance_to(from) / far; var grey := Color("c6c2be").srgb_to_linear(); st.set_custom(0, Color(c.x, c.y, 2.9, y))
		for box: Array in [[1.5, 0.0, 6.0], [2.0, 5.2, 7.0], [0.8, 7.0, 9.0]]:
			for d in 4: var a: Vector3 = Vector3(cos(d * PI / 2 + PI / 4), 0, sin(d * PI / 2 + PI / 4)) * box[0] * s; var b: Vector3 = Vector3(cos(d * PI / 2 + PI * 0.75), 0, sin(d * PI / 2 + PI * 0.75)) * box[0] * s; var o := Vector3(c.x, y, c.y); var lo: Vector3 = o + Vector3(0, box[1] * s, 0); var hi: Vector3 = o + Vector3(0, box[2] * s, 0); for q: Array in [[hi + a, a + b], [lo + a, a + b], [hi + b, a + b], [hi + b, a + b], [lo + a, a + b], [lo + b, a + b], [hi, Vector3.UP], [hi + a, Vector3.UP], [hi + b, Vector3.UP]]: st.set_color(grey); st.set_normal(q[1].normalized()); st.set_uv(Vector2.ZERO); st.set_uv2(Vector2(t, 0)); st.add_vertex(q[0])
	return st.commit()
## A ribbon along each new road, rounded at its corners, just above the ground.
static func _way(l: Land, roads: Array, from: Vector2, near: Dictionary, led := []) -> ArrayMesh:
	var far := 1.0; for v: Vector2i in l.h: far = maxf(far, Hex.centre(v).distance_to(from))
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var some := false
	for r: Array in roads + led:          # led: a road that is led into the new one (Three Roads), golden and still, for nobody will come along it
		if r.size() < 2: continue
		st.set_color(Color.BLACK if r in led else Color.WHITE)
		var pts := PackedVector3Array(); some = true
		for i in r.size():
			var c: Vector2 = Hex.centre(r[i]); if i > 0 and i < r.size() - 1: c = c * 0.4 + (Hex.centre(r[i - 1]) + Hex.centre(r[i + 1])) * 0.3          # the zigzag of the hexagons is smoothed out
			pts.append(Vector3(c.x, maxf(l.h.get(r[i], near.get(r[i], 0)) * Hex.LEVEL, Hex.WATER) + 0.22, c.y))
		var fine := PackedVector3Array(); for i in pts.size() - 1: var a := pts[maxi(i - 1, 0)]; var b := pts[i]; var c := pts[i + 1]; var d := pts[mini(i + 2, pts.size() - 1)]; for k in 5: var q := b.cubic_interpolate(c, a, d, k / 5.0); q.y = maxf(b.y, c.y) if absf(b.y - c.y) > 0.1 and k > 0 else b.y if k < 3 else c.y; fine.append(q)
		fine.append(pts[-1]); var gone := 0.0; var last: Array = []
		for i in fine.size():
			var t := (fine[mini(i + 1, fine.size() - 1)] - fine[maxi(i - 1, 0)]); t.y = 0; t = t.normalized(); var n := Vector3(-t.z, 0, t.x) * 0.52; if i: gone += Vector2(fine[i].x - fine[i - 1].x, fine[i].z - fine[i - 1].z).length()
			var now := [fine[i] - n, fine[i] + n, gone, Vector2(fine[i].x, fine[i].z).distance_to(from) / far]
			if last: for q: Array in [[last, 0], [last, 1], [now, 0], [last, 1], [now, 1], [now, 0]]: st.set_normal(Vector3.UP); st.set_uv(Vector2(q[0][2], q[1])); st.set_uv2(Vector2(q[0][3], 0)); st.add_vertex(q[0][q[1]])
			last = now
	return st.commit() if some else ArrayMesh.new()
