class_name Scenery
extends Node3D
## The landmarks of the valley: falling water, the tarn, the natural bridge, the stone kings, the frozen fall, lanterns, the mountains and the misty country beyond the edge.
## It reads its places from the lists in valley.gd (art/FIRST.md); a list that is missing or empty simply draws nothing. One line adds it, after the board: var s := Scenery.new(); add_child(s); s.setup(board, light)
## The mountains near the valley: x, z (from the spot the picture's camera looks at), radius, height of the peak, model, turn, end of the snow. The first 14 stand where the painting has them (seen from Valley.STAND: small rounded ones before the big ones), the others close the circle.
const PEAKS := [[-46.9, -49, 31.5, 21.7, "a", 150, 0.62], [-39.6, -34, 21.0, 15.8, "c", 165, 0.68], [-36.1, -61, 26.6, 18.8, "b", 160, 0.64], [-49.6, -75, 18.7, 15.8, "d", 140, 0.62], [-33.5, -46, 26.0, 13.4, "b", 128, 0.64], [-27.5, -58, 25.0, 13.2, "a", 40, 0.62], [-23.9, -71, 21.0, 12.6, "c", 150, 0.70],
	[48.5, -49, 31.5, 21.7, "a", 210, 0.62], [43.1, -34, 21.0, 16.0, "c", 195, 0.68], [37.3, -61, 26.7, 18.1, "b", 200, 0.64], [53.7, -75, 18.7, 15.7, "d", 220, 0.62], [35.5, -46, 26.0, 13.4, "b", 236, 0.64], [28.5, -58, 25.0, 13.0, "a", 118, 0.62], [22.6, -71, 21.0, 12.0, "c", 210, 0.70],
	[-62.0, -14.0, 25.0, 17.4, "c", 130, 0.52], [-62.0, 7.0, 27.0, 19.6, "b", 60, 0.54], [-53.5, 26.0, 23.0, 15.6, "a", 250, 0.54], [62.0, -15.0, 25.0, 17.6, "c", 40, 0.52], [62.5, 7.0, 27.0, 19.6, "b", 300, 0.54], [56.0, 27.0, 23.0, 15.4, "a", 60, 0.54]]
## Far ones, only shapes in the mist: degrees round the valley (0 = the notch: there the sky stays clean, as painted), distance, radius, height, model
const FAR := [[68, 100, 26, 18, "d"], [92, 104, 28, 21, "d"], [116, 98, 25, 16, "d"], [136, 92, 24, 13, "d"], [156, 90, 24, 11, "d"], [178, 94, 26, 13, "d"], [200, 90, 24, 11, "d"], [221, 92, 25, 13, "d"], [243, 98, 25, 17, "d"], [267, 104, 28, 21, "d"], [291, 100, 26, 18, "d"]]
const DEEP := Color("1d7a5a"); const PALE := Color("7fce86")           ## the tarn: green
const DEEP2 := Color("1f7fb4"); const PALE2 := Color("86d8ea")         ## the basin and the stream: turquoise
var b: Board
var light: Node3D
var ground := Rect2()                    ## the valley itself, x and z
var stand := Vector2.ZERO                ## what the picture's camera looks at
var peaks := []                          ## [mesh, x, z, radius, height, how far gone] of what can stand in the player's way
var still := Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--shot="))      ## taking pictures: nothing eases
var kings: Array[Node3D] = []
var _mats := {}
var _cam: Camera3D
var _lamps := 0

## A list of the land, whether it is there yet or not: from the run's land if the world has one (land.gd), else from the first valley.
func given(what: String, none: Variant) -> Variant:
	var l: Variant = b.w.get("land"); var c: Variant = l.get(what.to_lower()) if l else null
	if c != null: return c
	return (load("res://scripts/valley.gd") as Script).get_script_constant_map().get(what, none)

## The land has grown (Board.grow): everything is laid again.
func renew() -> void:
	for c in get_children(): c.queue_free()
	peaks.clear(); kings.clear(); _mats.clear(); setup(b, light)
func setup(board: Board, lamps: Node3D = null) -> void:
	b = board; light = lamps; name = "Scenery"; var lo := Vector2(INF, INF); var hi := -lo
	for v: Vector2i in b.bh: var c := Hex.centre(v); lo = lo.min(c); hi = hi.max(c)
	ground = Rect2(lo - Vector2(1.0, 0.9), hi - lo + Vector2(2.0, 1.8)); var s: Vector4 = given("STAND", Vector4(28.5, 2.5, 20.0, 46.0)); stand = Vector2(s.x, s.z)
	clear_ridges(); country(); mountains(); sea()
	if light and light.get("sky") is ShaderMaterial: light.sky.set_shader_parameter("peaks_on", 0.0)          # real mountains stand there now
	for k: Array in given("KINGS", []): king(k[0], k[1], k[2] if k.size() > 2 else 1.0)
	var tarn: Array = lake(); if tarn: pond(tarn, b.y_of(tarn[0]), true, [], Vector2.ZERO, 1.02)
	var falls: Array = given("FALLS", []); for f in falls.size(): if falls[f] is Dictionary: fall(falls[f], falls)
	bridge(given("BRIDGE", [])); glacier(given("ICE", [])); lanterns()

## How misty a hexagon beyond the edge is, d rings out: on a ridge it stands clear in the snow before the mountains, low land goes into the mist. Board.outline() should ask this;
static func air(level: int, d: int) -> float: return lerpf(minf(1.0, (0.26 + d * 0.125) * 1.35), 0.015, smoothstep(5.0, 8.0, level))
## as long as it does not, this puts it right afterwards. (The ground reads it through the land map.)
func clear_ridges() -> void:
	if not b.outer.keys().any(func(v): return b.outer[v] >= 9 and b.mist[v] > 0.3): return
	for v: Vector2i in b.outer: b.mist[v] = air(b.outer[v], roundi((b.mist[v] - 0.26) / 0.125))
	b.land.changed()
## The lake that feeds the first fall. The pools below it belong to the falls and are drawn there.
func lake() -> Array:
	var l: Land = b.w.land; if l.tarn.is_empty(): return []
	var top: int = l.tarn.map(func(v): return l.tarn_level[v]).max(); return l.tarn.filter(func(v): return l.tarn_level[v] == top)

# ------------------------------------------------------------------ helpers
func mat(shader: String, set_ := {}, order := 0, key := "") -> ShaderMaterial:
	var k := shader + key
	if not _mats.has(k):
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % shader); m.render_priority = order; m.set_shader_parameter("surface", load("res://assets/water/surface.png")); m.set_shader_parameter("spot", Vector3(stand.x, 9.0, ground.position.y - 45.0)); m.set_shader_parameter("land", Vector4(ground.position.x, ground.position.y, ground.size.x, ground.size.y))
		for s in set_: m.set_shader_parameter(s, set_[s])
		_mats[k] = m
	return _mats[k]
func show_mesh(m: Mesh, material: Material, at := Vector3.ZERO, yaw := 0.0, size := Vector3.ONE, shadow := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = material; mi.transform = Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(size), at)
	if not shadow: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi); return mi
## Many of one thing: list of [transform, custom data].
func many(m: Mesh, material: Material, list: Array, shadow := false) -> MultiMeshInstance3D:
	var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = m; mm.instance_count = list.size(); mi.multimesh = mm; mi.material_override = material
	for i in list.size(): mm.set_instance_transform(i, list[i][0]); mm.set_instance_custom_data(i, list[i][1])
	if not shadow: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi); return mi
static func flat(v: Vector2i) -> Vector2: return Hex.centre(v)
static func rolled(a: int, salt := 0) -> float: return absi(hash(Vector2i(a, salt))) % 1000 / 1000.0

# ------------------------------------------------------------------ mountains and the country round the valley
func mountains() -> void:
	for p in PEAKS:
		var base := 2.0; var mi := show_mesh(Models.mesh("landmarks", "mount_" + p[4]), mat("mount"), Vector3(stand.x + p[0], base, stand.y + p[1]), deg_to_rad(p[5]), Vector3(p[2], p[3] - base, p[2])); mi.lod_bias = 2.0
		mi.set_instance_shader_parameter("line", p[6]); peaks.append([mi, stand.x + p[0], stand.y + p[1], p[2], p[3], 0.0])
	var c := ground.get_center()
	for p in FAR:
		var a := deg_to_rad(p[0]); var mi := show_mesh(Models.mesh("landmarks", "mount_" + p[4]), mat("mount"), Vector3(c.x + sin(a) * p[1], -3.0, c.y - cos(a) * p[1]), a * 3.0, Vector3(p[2], p[3] + 3.0, p[2]))
		mi.set_instance_shader_parameter("line", 0.5); mi.set_instance_shader_parameter("dim", 0.58 + 0.10 * rolled(p[0]))
## How high the land stands along the nearest edge, softened over a few hexagons. open = valleys count this much wider.
func _rim(p: Vector2, open := 0.0) -> float:
	if open > 0.5: var on := Vector2(0, open) if p.x < ground.position.x or p.x > ground.end.x else Vector2(open, 0); return minf(_rim(p), minf(_rim(p - on), _rim(p + on)))
	var n := Vector2(clampf(p.x, ground.position.x + 1.0, ground.end.x - 1.0), clampf(p.y, ground.position.y + 0.9, ground.end.y - 0.9)); var s := 0.0; var k := 0.0
	for j in 13:
		var o := (j - 6) * 1.5; var q := n + (Vector2(0, o) if absf(p.x - n.x) > absf(p.y - n.y) else Vector2(o, 0)); var v := Hex.at(q.x, q.y)
		if b.bh.has(v): var w := exp(-o * o / 26.0); s += maxi(b.bh[v], -1) * w; k += w
	return s / maxf(k, 0.001)
## One wide skin of land outside the valley: behind a ridge it goes on as a snow field up to the mountains, elsewhere it sinks into the mist. The hexagons at the edge stand in it.
func country() -> void:
	var noise := FastNoiseLite.new(); noise.seed = 9; noise.frequency = 0.045; var xs := _steps(ground.position.x, ground.end.x); var zs := _steps(ground.position.y, ground.end.y); var y := {}; var r := {}; var tops := {}
	for j in zs.size():
		for i in xs.size():
			var p := Vector2(xs[i], zs[j]); var q := (p - ground.get_center()).abs() - ground.size * 0.5; var d := Vector2(maxf(q.x, 0), maxf(q.y, 0)).length(); var e := _rim(p, minf(d * 0.55, 15.0)); var high := smoothstep(3.5, 8.0, e)
			var roll := noise.get_noise_2d(p.x, p.y); var ridge := e * Hex.LEVEL - 0.75 + roll * 3.2 * smoothstep(3.0, 16.0, d) - 4.6 * smoothstep(4.0, 17.0, d) - 5.0 * smoothstep(26.0, 60.0, d); var low := e * Hex.LEVEL - 0.9 - d * 0.30 + roll * 2.6 * smoothstep(2.0, 12.0, d)
			var foot := 0.0          # snow runs up to each mountain, so they stand as one range
			for m in PEAKS: foot = maxf(foot, m[3] * 0.36 * exp(-1.6 * Vector2(p.x - stand.x - m[0], p.y - stand.y - m[1]).length_squared() / (m[2] * m[2])))
			ridge = lerpf(ridge, maxf(ridge, foot) + 0.9 * exp(-absf(ridge - foot) * 0.5), smoothstep(4.0, 14.0, d))
			y[Vector2i(i, j)] = maxf(lerpf(low, ridge, high), -5.0) if d > 0.0 else e * Hex.LEVEL - 3.0; r[Vector2i(i, j)] = high * smoothstep(1.4, 4.6, y[Vector2i(i, j)]); tops[Vector2i(i, j)] = high
			if d > 0.0 and d < 17.0 and p.y > ground.position.y + 6.0:          # never above a hexagon that stands beside the valley: the skin came up between the pillars
				for n in 25: var v := Hex.at(p.x + (n % 5 - 2) * 1.6, p.y + (n / 5 - 2) * 1.6); if b.known(v): y[Vector2i(i, j)] = minf(y[Vector2i(i, j)], b.level(v) * Hex.LEVEL - 0.6)
			if p.y < ground.position.y and absf(p.x - b.w.land.notch.x) < 16.5 and b.w.land.vista: y[Vector2i(i, j)] = -6.0; tops[Vector2i(i, j)] = 0.0          # there the hexagons themselves run on
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in zs.size():
		for i in xs.size():
			var k := Vector2i(i, j); var i0 := maxi(i - 1, 0); var i1 := mini(i + 1, xs.size() - 1); var j0 := maxi(j - 1, 0); var j1 := mini(j + 1, zs.size() - 1)
			st.set_normal(Vector3((y[Vector2i(i0, j)] - y[Vector2i(i1, j)]) / (xs[i1] - xs[i0]), 1.0, (y[Vector2i(i, j0)] - y[Vector2i(i, j1)]) / (zs[j1] - zs[j0])).normalized())
			st.set_color(Color(0.15 + 0.75 * r[k], 0.5 + noise.get_noise_2d(xs[i] * 2.0, zs[j] * 2.0) * 0.8, tops[k])); st.add_vertex(Vector3(xs[i], y[k], zs[j]))
	var w := xs.size(); var inside := ground.grow(2.5)          # not under the hexagons at the edge: it showed through the seams of their pillars
	for j in zs.size() - 1:
		for i in w - 1:
			if inside.has_point(Vector2(xs[i], zs[j])) and inside.has_point(Vector2(xs[i + 1], zs[j + 1])): continue
			if b.w.land.vista and zs[j] < ground.position.y + 2.9 and minf(absf(xs[i] - b.w.land.notch.x), absf(xs[i + 1] - b.w.land.notch.x)) < 16.5: continue          # no skin where the hexagons run on: it would stand there as steep plates
			var a := j * w + i
			for n in [a, a + 1, a + w, a + 1, a + w + 1, a + w]: st.add_index(n)
	show_mesh(st.commit(), mat("mount", {"field": 1.0}, 0, "field")).set_instance_shader_parameter("line", 0.42)
## Grid lines: close together at the edge of the valley, wide apart far out.
static func _steps(from: float, to: float) -> PackedFloat32Array:
	var l := PackedFloat32Array(); var out: Array[float] = [2.0, 4.0, 6.0, 8.5, 11.0, 14.0, 17.5, 21.5, 26.0, 31.0, 37.0, 44.0, 53.0, 64.0, 80.0]
	for i in out.size(): l.append(from - out[out.size() - 1 - i])
	var n := roundi((to - from) / 3.0)
	for i in n + 1: l.append(lerpf(from, to, float(i) / n))
	for x in out: l.append(to + x)
	return l
## The sea of mist: one deep floor and three thin sheets above it.
func sea() -> void:
	var c := ground.get_center(); var m := PlaneMesh.new(); m.size = Vector2(420, 420)
	for i in 3: show_mesh(m, mat("mist", {"sheet": float(i), "vista": Vector4(b.w.land.notch.x, 9.0, -(b.w.land.vista + 4) * Hex.S3, 0) if b.w.land.vista else Vector4.ZERO}, 3 + i, str(i)), Vector3(c.x, [-0.75, 0.9, 2.6][i], c.y))
func _process(dt: float) -> void:
	if not _cam or not _cam.current: _cam = get_viewport().get_camera_3d()
	if not _cam: return
	if _cam.far < 260.0: _cam.far = 260.0                 # the far mountains
	# a mountain that really stands between the eye and what it looks at makes way; it never stays half gone
	var eye := _cam.global_position; var f := -_cam.global_basis.z; var ahead := Vector2(f.x, f.z); var way: float = eye.y * ahead.length() / maxf(-f.y, 0.05); ahead = ahead.normalized(); var on: bool = ground.grow(6.0).has_point(Vector2(eye.x, eye.z) + ahead * way)
	for p in peaks:
		var to: Vector2 = Vector2(p[1], p[2]) - Vector2(eye.x, eye.z); var along := to.dot(ahead); var side := maxf(absf(to.dot(Vector2(-ahead.y, ahead.x))) - 7.0, 0.0); var want := 0.0
		if on and along < way and along > -p[3] and side < p[3] and p[4] * pow(1.0 - side / p[3], 1.4) > eye.y * (1.0 - clampf(along / way, 0.0, 1.0)) - 2.0: want = 1.0
		if p[5] != want: p[5] = want if still else move_toward(p[5], want, dt * 3.0); p[0].set_instance_shader_parameter("gone", p[5]); p[0].visible = p[5] < 0.99

# ------------------------------------------------------------------ the kings
func king(v: Vector2i, d: int, size := 1.0) -> void:
	var c := flat(v); var mi := show_mesh(Models.mesh("landmarks", "king_" + "ab"[kings.size() % 2]), mat("monument", {"haze": 0.05}, 8), Vector3(c.x, maxf(b.level(v), 0) * Hex.LEVEL, c.y), Hex.dir_yaw(d), Vector3.ONE * size, true); mi.lod_bias = 4.0; kings.append(mi)

# ------------------------------------------------------------------ still water with a grassy bank
## How far from the middle of a hexagon, measured to its sides: 0.866 = on the edge.
static func hexfar(d: Vector2) -> float: return maxf(absf(d.y), absf(d.x) * 0.866 + absf(d.y) * 0.5)
## A pond over some hexagons. y = the ground there; its water stands a little above, held by a low bank. Returns the material, so that falls can ring in it.
func pond(cells: Array, y: float, green: bool, feet := [], run := Vector2.ZERO, wide := 0.92) -> ShaderMaterial:
	var spots := []; for v: Vector2i in cells: spots.append(flat(v))
	var box := Rect2(spots[0], Vector2.ZERO); for s: Vector2 in spots: box = box.expand(s)
	box = box.grow(1.9); var step := 0.24; var nx := ceili(box.size.x / step) + 1; var nz := ceili(box.size.y / step) + 1; var sd := PackedFloat32Array(); sd.resize(nx * nz); var near := PackedFloat32Array(); near.resize(nx * nz); near.fill(9.0); var at := PackedVector2Array(); at.resize(nx * nz)          # near = how far from the closest hexagon that lies lower, at = where the point is drawn: never out over the edge
	var brink := []; var out := []                    # where the ground falls away the shore keeps back, but not where the water leaves
	for f in given("FALLS", []): if f is Dictionary and f.top in cells: out.append([flat(f.top), flat(f.foot)])
	var tongue := []                                 # the water runs on over level ground to the lip of its fall
	for o in out:
		for k in range(1, ceili((o[1] - o[0]).length() / 0.4)):
			var p: Vector2 = o[0] + (o[1] - o[0]).normalized() * k * 0.4
			if b.y_of(Hex.at(p.x, p.y)) >= y - 0.3: tongue.append(p)
			else: break
	var seen := {}
	for v: Vector2i in cells:
		for e in 25:
			var u := v + Vector2i(e % 5 - 2, e / 5 - 2); var c := flat(u); if u in seen: continue
			seen[u] = true
			if b.y_of(u) < y - 0.3: brink.append([c, out.any(func(o): return Geometry2D.get_closest_point_to_segment(c, o[0], o[1]).distance_to(c) < 0.95)])
	for j in nz:
		for i in nx:
			var p := box.position + Vector2(i, j) * step; var s := 0.0
			for q: Vector2 in spots: s += exp(-4.0 * ((p - q).length() - wide))
			for q: Vector2 in tongue: s += exp(-4.0 * ((p - q).length() - 0.42))
			sd[j * nx + i] = -log(maxf(s, 1e-9)) / 4.0 + 0.10 * sin(p.x * 2.3 + p.y * 1.1) + 0.07 * sin(p.y * 3.1 - p.x * 1.7)
			for e: Array in brink:
				var far := hexfar(p - e[0]); near[j * nx + i] = minf(near[j * nx + i], far)
				if not e[1]: sd[j * nx + i] = maxf(sd[j * nx + i], 0.36 - (far - 0.87) * 1.3)
			for turn in 2:
				for e: Array in brink:
					var d: Vector2 = p - e[0]; var far := hexfar(d)
					if far < 0.862:
						var n := Vector2(0, signf(d.y)) if absf(d.y) >= absf(d.x) * 0.866 + absf(d.y) * 0.5 else Vector2(0.866 * signf(d.x), 0.5 * signf(d.y)); p += n * (0.863 - far)
			at[j * nx + i] = p
	var water := SurfaceTool.new(); water.begin(Mesh.PRIMITIVE_TRIANGLES); var bank := SurfaceTool.new(); bank.begin(Mesh.PRIMITIVE_TRIANGLES)
	var skin := World.look(b.level(cells[0])); var grass := Color(Board.TURF[0 if green else mini(skin, 2)]).srgb_to_linear(); var soil := Color("7a5a3a").srgb_to_linear(); var stone := Color("aaa59c").srgb_to_linear()
	var tall := 0.24 if green else 0.11; var hill := func(s: float) -> float: return tall * exp(-pow((s - 0.20) / 0.26, 2.0)) - (0.30 * smoothstep(0.05, -0.35, s) if s < 0.05 else 0.0) - 0.05 * smoothstep(0.45, 0.62, s)
	for j in nz:
		for i in nx:
			var k := j * nx + i; var p := at[k]; var s := sd[k]; var gx: float = (sd[j * nx + mini(i + 1, nx - 1)] - sd[j * nx + maxi(i - 1, 0)]) / (2.0 * step); var gz: float = (sd[mini(j + 1, nz - 1) * nx + i] - sd[maxi(j - 1, 0) * nx + i]) / (2.0 * step)
			water.set_normal(Vector3.UP); water.set_uv2(Vector2(s, 0)); water.set_uv(p); water.add_vertex(Vector3(p.x, y + 0.10, p.y))
			var rise: float = (hill.call(s + 0.05) - hill.call(s - 0.05)) / 0.1; bank.set_normal(Vector3(-gx * rise, 1.0, -gz * rise).normalized()); bank.set_color(soil if s < 0.0 else (grass if green or skin < 3 else stone).lerp(soil, smoothstep(0.08, 0.0, s))); bank.add_vertex(Vector3(p.x, y + (hill.call(s) + 0.02) * (smoothstep(0.87, 1.02, near[k]) if s > 0.0 else 1.0), p.y))
	for j in nz - 1:
		for i in nx - 1:
			var a := j * nx + i; var q := [a, a + 1, a + nx, a + 1, a + nx + 1, a + nx]
			for t in 2:
				var tri := q.slice(t * 3, t * 3 + 3); var lo := minf(sd[tri[0]], minf(sd[tri[1]], sd[tri[2]])); var hi := maxf(sd[tri[0]], maxf(sd[tri[1]], sd[tri[2]]))
				var on := maxf(near[tri[0]], maxf(near[tri[1]], near[tri[2]])) > 0.885
				if lo < 0.10 and on: for n in tri: water.add_index(n)
				if hi > -0.35 and lo < 0.60 and on: for n in tri: bank.add_index(n)
	var m := mat("pool", {"deep": DEEP if green else DEEP2, "shallow": PALE if green else PALE2, "run": run}, 0, str(cells[0])); var f4 := []
	for i in 4: f4.append(Vector4(feet[i].x, feet[i].y, feet[i].z, 1.0) if i < feet.size() else Vector4.ZERO)
	m.set_shader_parameter("foot", f4); show_mesh(water.commit(), m); show_mesh(bank.commit(), b.tile_mat, Vector3.ZERO, 0.0, Vector3.ONE, false)
	if not green:                                                                   # stones round the basin, in loose groups
		var list := []; var n := 0
		for j in range(1, nz - 1):
			for i in range(1, nx - 1):
				var s := sd[j * nx + i]; if s < 0.02 or s > 0.30: continue
				n += 1; if rolled(n, 6) > 0.17: continue
				var p := box.position + Vector2(i, j) * step; list.append([Transform3D(Basis(Vector3.UP, rolled(n, 7) * TAU) * Basis.from_scale(Vector3.ONE * (0.55 + 0.75 * rolled(n, 8))), Vector3(p.x, y + 0.05, p.y)), Color(0, 0, 0, 0)])
		if list: many(Models.mesh("landmarks", "stones"), b.tile_mat, list, true)
	if green:                                                                       # a wreath of grass, some of it hanging over, and a few reeds
		var tufts := {"fringe_a": [], "fringe_b": [], "fringe_c": []}; var n := 0
		for j in range(1, nz - 1):
			for i in range(1, nx - 1):
				var s := sd[j * nx + i]
				if s < 0.16 or s > 0.52 or near[j * nx + i] < 0.95: continue
				n += 1; if rolled(n, 3) > 0.42: continue
				var away := Vector2(sd[j * nx + i + 1] - sd[j * nx + i - 1], sd[(j + 1) * nx + i] - sd[(j - 1) * nx + i]).normalized(); var p := box.position + Vector2(i, j) * step; var z := 0.55 + 0.35 * rolled(n, 4); var o := p - away * 0.8 * z
				tufts["fringe_" + "abc"[n % 3]].append([Transform3D(Basis(Vector3.UP, Hex.yaw(away)) * Basis.from_scale(Vector3.ONE * z), Vector3(o.x, y + 0.14, o.y)), Color(0, 0, 0, 0)])
		for k: String in tufts: if tufts[k]: many(Models.mesh("terrain", k), b.plant_mat, tufts[k])
	return m

# ------------------------------------------------------------------ falling water
func fall(f: Dictionary, all: Array) -> void:
	var a := flat(f.top); var c := flat(f.foot); var dir := (c - a).normalized(); var side := Vector2(-dir.y, dir.x); var half: float = f.get("wide", 1.0) * 0.62
	var from: int = roundi(b.y_of(f.top) / Hex.LEVEL); var to: int = b.level(f.foot); var lip := 0.866; var end := 0.0; var t := 0.3
	while t < (c - a).length():                      # the lip, and how far the steps of the wall reach out below it
		var p := a + dir * t; var v := Hex.at(p.x, p.y); var l := roundi(b.y_of(v) / Hex.LEVEL)
		if l >= from: lip = t
		elif l > maxi(to, -1): end = t
		t += 0.05
	end = maxf(end + 0.25, lip + 0.62); var y0 := from * Hex.LEVEL + 0.11; var y1 := to * Hex.LEVEL + 0.10 if to >= 0 else Hex.WATER; var drop := y0 - y1; if drop < 0.2: return
	# its path: along the flat, over a round lip, then down faster and faster
	var way: Array[Vector2] = [Vector2(lip - 0.95, y0), Vector2(lip - 0.5, y0), Vector2(lip - 0.14, y0 - 0.01)]
	for i in range(1, 19): var s := i / 18.0; way.append(Vector2(lip - 0.14 + (end - lip + 0.14) * sqrt(s), y0 - 0.01 - (drop - 0.01) * pow(s, 1.25)))
	for layer in 2:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var gone := 0.0; var n := 10; st.set_smooth_group(0)
		for i in way.size():
			if i > 0: gone += way[i].distance_to(way[i - 1])
			var tan := (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]).normalized(); var s := (i - 2) / 18.0; var w := half * (0.88 + 0.20 * clampf(s, 0, 1)) * (1.0 if layer == 0 else 0.93)
			for k in n + 1:
				var u := k / float(n) * 2.0 - 1.0; var bulge := (0.20 * (1.0 - u * u) + 0.06 * sin(u * 7.0)) * clampf(s * 5.0, 0, 1) + layer * 0.13 * clampf(s * 6.0, 0, 1); var o := a + dir * (way[i].x + bulge) + side * u * w; var nn := Vector3(dir.x, 0, dir.y) * -tan.y + Vector3.UP * tan.x + Vector3(side.x, 0, side.y) * u * 0.55
				st.set_normal(nn.normalized()); st.set_uv(Vector2(u, gone)); st.set_uv2(Vector2(s if s < 0 else maxf(s, 0.0001), w)); st.add_vertex(Vector3(o.x, way[i].y + layer * 0.02, o.y))
		for i in way.size() - 1:
			for k in n: var q := i * (n + 1) + k; for x in [q, q + n + 1, q + 1, q + 1, q + n + 1, q + n + 2]: st.add_index(x)
		show_mesh(st.commit(), mat("fall", {"veil": float(layer)}, 1 + layer, str(layer))).layers = 2          # no lamp paints the white water (Daylight.lamp)
	var foot := a + dir * (end + 0.12); var at := Vector3(foot.x, y1, foot.y)
	# the basin, unless it falls into the river: the foot, on to the next fall's lip or down to the river
	if to >= 0 and not f.get("dry", false):
		var cells: Array = f.get("pool", []); var run := Vector2.ZERO
		if cells.is_empty(): cells = _stream(f.foot, all); if cells.size() > 1: run = (flat(cells[-1]) - flat(cells[0])).normalized() * 0.5
		pond(cells, to * Hex.LEVEL, false, [Vector3(foot.x, foot.y, half * 1.9)], run, 0.80 if cells.size() < 4 else 0.72)
	else: show_mesh(_plate(), mat("rings", {}, 1), at + Vector3(0, 0.05, 0), 0.0, Vector3(half * 2.0, 1, half * 1.7))
	var puffs := []; var spray := []; var n := maxi(5, roundi(half * 9.0))
	for i in n:
		var u := (i + 0.5) / n * 2.0 - 1.0; var p := at + Vector3(side.x, 0, side.y) * u * half * 1.02 + Vector3(dir.x, 0, dir.y) * (0.05 + 0.22 * rolled(i, 1)); var s := (0.16 + 0.15 * rolled(i, 2)) * minf(1.0, 0.45 + drop * 0.12)
		puffs.append([Transform3D(Basis(Vector3.UP, rolled(i, 5) * TAU) * Basis.from_scale(Vector3.ONE * s), p), Color(rolled(i, 7), 0, 0, 0)])
	var big := minf(1.0, drop / 6.0)
	for i in 4 + roundi(8.0 * big): var u := rolled(i, 11) * 2.0 - 1.0; spray.append([Transform3D(Basis(), at + Vector3(side.x, 0, side.y) * u * half * 1.2 + Vector3(dir.x, 0, dir.y) * (0.25 + 0.5 * rolled(i, 12)) + Vector3(0, 0.12, 0)), Color(rolled(i, 13), (0.7 + 0.6 * rolled(i, 14)) * (0.55 + big), (0.5 + rolled(i, 15)) * (0.4 + big * 1.1), 0.20 + 0.16 * big)])
	many(Models.mesh("landmarks", "puff"), mat("puff"), puffs); var quad := QuadMesh.new(); quad.size = Vector2(2, 2); var mist := many(quad, mat("spray", {}, 6), spray); mist.custom_aabb = AABB(at - Vector3(4, 2, 4), Vector3(8, 8, 8))
## From the foot of a fall the water runs on over level ground: to the lip of the next fall, or to the river.
func _stream(from: Vector2i, all: Array) -> Array:
	var ends := {}; for g in all: if g is Dictionary and b.level(g.top) == b.level(from): ends[g.top] = true
	var prev := {from: from}; var open: Array[Vector2i] = [from]; var l := b.level(from)
	while open:
		var v: Vector2i = open.pop_front()
		if ends.has(v) or b.level(v) < 0:
			var out := []; while v != from: out.push_front(v); v = prev[v]
			out.push_front(from); return out
		if Hex.dist(v, from) > 7: continue
		for d in 6: var u := Hex.next(v, d); if b.bh.has(u) and not prev.has(u) and (b.level(u) == l or (b.level(u) < 0 and l == 0)): prev[u] = v; open.append(u)
	return [from]
static func _plate() -> PlaneMesh: var m := PlaneMesh.new(); m.size = Vector2(2, 2); return m

# ------------------------------------------------------------------ the natural bridge
func bridge(cells: Array) -> void:
	if cells.is_empty(): return
	var parts := {}; var add := func(kind: String, folder: String, v: Vector2i, yaw: float, y: float) -> void: var c := flat(v); parts.get_or_add([folder, kind], []).append([Transform3D(Basis(Vector3.UP, yaw), Vector3(c.x, y, c.y)), Color(0, 0, 0, -1.0 if folder == "landmarks" else 0.0)])
	for v: Vector2i in cells:
		var y: float = b.w.h[v] * Hex.LEVEL; var t := b.turn(v, 21); var ways := []; var ends := []
		for d in 6: if Hex.next(v, d) in cells: ways.append(d)
		for d in 6:                                            # it grows out of the land where it is not a bridge any more: opposite its own next piece
			var u := Hex.next(v, d)
			if not u in cells and b.w.h.has(u) and absi(b.w.h[u] - b.w.h[v]) <= 1 and (ways.is_empty() or ways.all(func(w: int): return absi(posmod(d - w + 3, 6) - 3) >= 2)) and ways.size() < 2: ends.append(d)
		add.call("bridge_" + "abc"[t % 3] if ends.is_empty() else "bridge_b", "landmarks", v, t % 6 * PI / 3.0, y - 0.005)
		for d: int in ends: add.call("bridge_end_" + "ab"[(t + d) % 2], "landmarks", v, Hex.dir_yaw(d), y - 0.02)
		if ends.size() > 1 and ways.size() == 1: ends = [ends[0]]
		for d: int in ways + ends:
			if b.w.h[Hex.next(v, d)] == b.w.h[v] + 1: add.call("bridge_step", "landmarks", v, Hex.dir_yaw(d), y)
	for k: Array in parts: many(Models.mesh(k[0], k[1]), b.tile_mat, parts[k], true)

# ------------------------------------------------------------------ the frozen fall
## Hangs from the lip of the glacier where the wall under it is highest; two shorter ones beside it.
func glacier(ice: Array) -> void:
	var lips := []
	for v: Vector2i in ice:
		for d in 6:
			var u := Hex.next(v, d); var drop := b.level(v) - b.level(u)
			if not u in ice and b.known(u) and drop >= 2: lips.append([drop + (0.5 if d in [2, 3, 4] else 0.0) + 0.01 * d, v, d, drop])          # those that look toward the player first
	lips.sort_custom(func(x, y): return x[0] > y[0]); var list := []
	for l in lips:
		if list.size() >= 1: break
		if list.any(func(o): return Hex.dist(o[2], l[1]) < 2 and not (o[2] == l[1] and o[3] != l[2])): continue
		var c := flat(l[1]); var long: float = l[3] * Hex.LEVEL * [0.98, 0.62, 0.50, 0.42][list.size()]
		list.append([Transform3D(Basis(Vector3.UP, Hex.dir_yaw(l[2])) * Basis.from_scale(Vector3(1, maxf(long, 0.8), 1)), Vector3(c.x, b.level(l[1]) * Hex.LEVEL - 0.20, c.y)), Color(0, 0, 0, -3), l[1], l[2]])
	if list: many(Models.mesh("landmarks", "icefall"), b.tile_mat, list)

# ------------------------------------------------------------------ lanterns on the last part of the road
func lanterns() -> void:
	var p: Array = b.w.path(given("SPAWN", [])[0], given("GATE", Vector2i.ZERO)); var n := 0; var i := p.size() - 1
	while i > 0 and n < 4 and p.size() - i < 14:
		var v: Vector2i = p[i]; var into := Hex.dir_to(v, p[i - 1]); var outof := Hex.dir_to(v, p[i + 1]) if i < p.size() - 1 else posmod(into + 3, 6)
		if b.level(v) >= 0 and b.level(p[i - 1]) == b.level(v):
			var best := -1
			for d in 6: if d != into and d != outof and posmod(d - into, 6) in [1, 2, 4, 5] and b.level(Hex.next(v, d)) == b.level(v) and (best < 0 or (d + n) % 2 == 0): best = d
			if best >= 0:
				var c := b.spot(v) + Vector3(Hex.DIRS[best].x, 0, Hex.DIRS[best].y) * 0.70; c.y = b.ground_at(Vector2(c.x, c.z)); var l := Models.make("landmarks", "lantern"); add_child(l); l.position = c; l.rotation.y = Hex.dir_yaw(posmod(best + 3, 6)); l.scale = Vector3.ONE * 1.12; n += 1
				if light and light.has_method("lamp") and _lamps < 4: _lamps += 1; light.lamp(c + Vector3(-Hex.DIRS[best].x * 0.35, 1.05, -Hex.DIRS[best].y * 0.35), Color("ffb45a"), 0.9, 3.4)
				i -= 1
		i -= 1
