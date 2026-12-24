class_name Waves
extends Node3D
## Crests on the river: loose groups of two or three with calm water between them. Each one swells, travels with the current, curls and sinks; the shader moves it,
## this only decides where and when, and keeps them clear of land, stones and stairs.
const SHAPES := [["wave_crest", 0.95], ["wave_long", 1.25], ["wave_roll", 0.75], ["wave_low", 0.95]]   ## model, half its length
const SIZES := [0.60, 0.78, 0.98]
const FORD := 1.5                       ## no waves this close to stepping stones
const SLOTS := 24                        ## most of one shape at once
var land: LandMap
var b: Board
var mat: ShaderMaterial
var sets: Array[MultiMesh] = []
var drawn: Array[MultiMeshInstance3D] = []
var free: Array = []                     ## shape -> unused slots
var groups: Array = []                   ## {at, until, waves: [[shape, slot, place, birth, life, reach, way, half length, travel]]}
var clock := 100.0
var rng := RandomNumberGenerator.new()
var spots: Array[Vector2i] = []
var fords: Array[Vector2] = []

func setup(board: Board) -> void:
	b = board; land = b.land; rng.seed = 11; mat = land.material("wave", -1)
	for s in SHAPES:
		var mi := MultiMeshInstance3D.new(); var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = Models.mesh("water", s[0]); m.instance_count = SLOTS
		for i in SLOTS: m.set_instance_transform(i, Transform3D()); m.set_instance_custom_data(i, Color(0, 1, 0, 0))
		mi.multimesh = m; mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); drawn.append(mi); sets.append(m); free.append(range(SLOTS))
	land.redrawn.connect(_land_moved)
func _land_moved() -> void:
	spots.clear(); fords.clear(); var a := land.area
	for m in drawn: m.custom_aabb = AABB(Vector3(a.position.x, -2, a.position.y), Vector3(a.size.x, 4, a.size.y))
	for v: Vector2i in b.ways: if b.level(v) < 0: fords.append(Hex.centre(v))
	for v: Vector2i in land.current:
		if b.bh.has(v) or b.mist.get(v, 1.0) < 0.6: for k in 3 if b.level(v) <= -2 else 1: spots.append(v)
	if clock < 101.0:                    # the board is still being laid out: start afresh
		for g in groups: for w in g.waves: _hide(w)
		groups.clear()
	for g in groups:
		for w in g.waves:
			var age: float = (clock - w[3]) / w[4]
			if age > 0.95 or land.last and not land.last.any(func(c): return w[2].distance_squared_to(c) < 16.0) or _clear(w[2], w[6], w[7], w[8], 0.0): continue
			w[3] = clock - w[4] * (1.0 if age < 0.2 else 0.95)          # land or stones came up under it: gone at once (the shader never draws it over land)
			sets[w[0]].set_instance_custom_data(w[1], Color(w[3], w[4], 0, w[5]))
	if groups.is_empty():                # the river is already awake when you first see it
		for i in roundi(spots.size() / 9.0): groups.append({"at": Vector2(-99, -99), "until": 0.0, "waves": []})
		for g in groups: _begin(g, rng.randf_range(0.0, 3.4))
func _process(dt: float) -> void:
	clock += dt; mat.set_shader_parameter("clock", clock); var tries := 0
	for g in groups:
		if clock < g.until: continue
		for w in g.waves: _hide(w)
		g.waves = []; g.at = Vector2(-99, -99); tries += 1
		if tries <= 1: _begin(g, 0.0)
func _hide(w: Array) -> void: free[w[0]].append(w[1]); sets[w[0]].set_instance_custom_data(w[1], Color(0, 1, 0, 0))
## Is there open water all along a crest, from where it rises to where it sinks?
func _clear(at: Vector2, d: Vector2, half: float, go: float, spare := 0.13) -> bool:
	for t in [-0.45, 0.0, 0.55]:
		for x in [-0.95, -0.5, 0.0, 0.5, 0.95]: if land.room(at + d * go * t + Vector2(-d.y, d.x) * half * x) < spare * (0.45 if absf(x) > 0.9 else 1.0): return false       # the tips are thin and low
	return true
## Finds a stretch of open water and lets a group rise there.
func _begin(g: Dictionary, early: float) -> void:
	for k in 60 if early > 0.0 else 8:
		if spots.is_empty(): return
		var c := Hex.centre(spots[rng.randi() % spots.size()]) + Vector2(rng.randf_range(-0.7, 0.7), rng.randf_range(-0.7, 0.7)); var f := land.flow(c)
		if f.length() < 0.15 or land.room(c) < 0.45 or fords.any(func(p): return p.distance_to(c) < FORD) or groups.any(func(o): return o.at.distance_to(c) < 1.75): continue
		var a := f.angle() + rng.randf_range(-0.30, 0.30); var side := 1.0 if rng.randf() < 0.5 else -1.0; var at := c; var birth := clock - early
		for i in 2 + rng.randi() % 2:
			var big := (2 if rng.randf() < 0.55 else 1) if i == 0 else rng.randi() % 2
			for size in range(big, -1, -1):
				if _wave(g, at, a + rng.randf_range(-0.12, 0.12), size, birth): break
				if i > 0 and (_wave(g, 2.0 * c - at - Vector2(cos(a), sin(a)) * 0.9 * i, a, size, birth) or _wave(g, c - Vector2(cos(a), sin(a)) * 0.52 * i, a, size, birth)): break       # no room on this side: try the other, then straight behind
			birth += rng.randf_range(0.25, 0.8); var d := Vector2(cos(a), sin(a)); at = c - d * rng.randf_range(0.42, 0.62) * (i + 1) + Vector2(-d.y, d.x) * side * rng.randf_range(0.35, 0.70) * (1 if i == 0 else -0.6)
		if g.waves.is_empty(): continue
		g.at = c; g.until = 0.0
		for w in g.waves: g.until = maxf(g.until, w[3] + w[4] + rng.randf_range(0.1, 1.2))
		return
	g.until = clock + rng.randf_range(0.1, 0.35)
func _wave(g: Dictionary, at: Vector2, a: float, size: int, birth: float) -> bool:
	var k := rng.randi() % SHAPES.size(); var s: float = SIZES[size] * rng.randf_range(0.92, 1.08); var d := Vector2(cos(a), sin(a)); var life := rng.randf_range(3.4, 4.8); var go := life * 0.26; var half: float = SHAPES[k][1] * s
	if free[k].is_empty(): return false
	if not _clear(at + d * 0.12 * s, d, half, go): return false
	var i: int = free[k].pop_back(); var m := sets[k]; var y: float = s * rng.randf_range(1.05, 1.25)
	m.set_instance_transform(i, Transform3D(Basis(Vector3.UP, Hex.yaw(d)) * Basis.from_scale(Vector3(s * (1.0 if rng.randf() < 0.5 else 1.001), y, s)), Vector3(at.x, Hex.WATER, at.y))); m.set_instance_custom_data(i, Color(birth, life, 0, go / s))
	g.waves.append([k, i, at, birth, life, go / s, d, half, go]); return true
