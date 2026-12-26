class_name Woes
extends Node3D
## What one sees of the picks by night (the rules: blows.gd): small flames on whoever burns and on burning ground, a cracked shard over whom every blow hurts more. Two batches for the whole crowd, made once; nothing is built while they fight.
const FIRES := 160            ## tongues of fire at most: three on an enemy, five on a hexagon
const BLUES := 240
const SICKS := 160            ## green puffs: four round whoever is sick
const CRACKS := 40
var g: Node3D
var fires := MultiMeshInstance3D.new()
var blues := MultiMeshInstance3D.new()          ## mage fire on the ground
var sicks := MultiMeshInstance3D.new()          ## a bad smell round whoever a dead animal has made sick
var cracks := MultiMeshInstance3D.new()
var signs := {}               ## what a deed has done to him (Deed.reveal and the rest): an open eye, an arrow down, a chain, a crossed heart
const SIGNS := {"shown": "shown", "low": "low", "bound": "bound", "shut": "shut", "wet": "wet"}
const EACH := 30
var t := 0.0
var seen := 0.0              ## behind the title both are drawn once, too small to see: then the first fire of a night costs nothing
static func of(game: Node3D) -> Woes:
	if game.has_meta("woes"): return game.get_meta("woes")
	var n := Woes.new(); n.g = game; game.set_meta("woes", n); game.add_child(n); return n
func _ready() -> void:
	batch(fires, tongue(), burning(), FIRES); batch(blues, tongue([Color("e6fbff"), Color("9fe4ff"), Color("4fb2ff"), Color("2f78ff"), Color("2a48e0")]), burning(), BLUES)
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.disable_fog = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED
	batch(cracks, shard(), m, CRACKS); var ball := SphereMesh.new(); ball.radius = 0.5; ball.height = 1.0; ball.radial_segments = 8; ball.rings = 4; batch(sicks, ball, g.fx.matte(Fx.STINK), SICKS)
	for k: String in SIGNS: signs[k] = MultiMeshInstance3D.new(); batch(signs[k], sign_mesh(k), m, EACH)
func batch(n: MultiMeshInstance3D, mesh: Mesh, m: Material, many: int) -> void:
	var b := MultiMesh.new(); b.transform_format = MultiMesh.TRANSFORM_3D; b.mesh = mesh; b.instance_count = many; b.visible_instance_count = 0; n.multimesh = b; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(Vector3(-400, -20, -400), Vector3(800, 60, 800)); add_child(n)
## A small blaze, one unit high: a tall tongue that leans at its tip and two little ones at its foot, yellow below, orange, red at the points.
static func tongue(hot := [Color("ffd85a"), Color("ffc03c"), Color("ff9a28"), Color("ff6a1c"), Color("e8380f")]) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q: Array in [[Vector3.ZERO, 1.0, 0.13], [Vector3(-0.17, 0, 0.07), 0.58, -0.12], [Vector3(0.18, 0, -0.04), 0.46, 0.10]]:          # where it stands, how high, which way its tip leans
		var rows := [[0.10, 0.0], [0.20, 0.16], [0.17, 0.40], [0.08, 0.72], [0.0, 1.0]]
		var p := func(i: int, k: int) -> Vector3: var a: Vector2 = Vector2.from_angle(k * TAU / 6) * rows[i][0] * (0.45 + 0.55 * q[1]); var y: float = rows[i][1]; return q[0] + Vector3(a.x + q[2] * sin(y * 4.2) * y, y * q[1], a.y)
		for i in 4: for k in 6: for c: Array in [[i, k], [i + 1, k + 1], [i, k + 1], [i, k], [i + 1, k], [i + 1, k + 1]]: st.set_color(hot[c[0]]); st.add_vertex(p.call(c[0], c[1]))
	return st.commit()
static func burning() -> Material: var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true; m.albedo_color = Color(1.25, 1.25, 1.25); m.disable_fog = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED; return m
## Flat little signs, dark rim and light inside, one unit high like the shard.
static func sign_mesh(k: String) -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var rim := Color("1b1830")
	var flat := func(pts: Array, c: Color, z: float) -> void: for i in range(1, pts.size() - 1): for q in [pts[0], pts[i], pts[i + 1]]: st.set_color(c); st.add_vertex(Vector3(q.x, q.y, z))
	var round_ := func(r: float, at := Vector2.ZERO, flat_ := 1.0) -> Array: return range(12).map(func(i): return at + Vector2.from_angle(i * TAU / 12) * r * Vector2(1.0, flat_))
	match k:
		"shown": flat.call(round_.call(0.52, Vector2.ZERO, 0.62), rim, 0.0); flat.call(round_.call(0.42, Vector2.ZERO, 0.56), Color("fff3c4"), 0.01); flat.call(round_.call(0.19), Color("e08a1e"), 0.02); flat.call(round_.call(0.09), rim, 0.03)
		"low": for q: Array in [[1.0, rim, 0.0], [0.72, Color("8ff0ff"), 0.01]]:
			var s: float = q[0]; flat.call([Vector2(0, -0.50) * s, Vector2(0.44, 0.0) * s, Vector2(-0.44, 0.0) * s], q[1], q[2]); flat.call([Vector2(-0.18, 0.02) * s, Vector2(0.18, 0.02) * s, Vector2(0.18, 0.50) * s, Vector2(-0.18, 0.50) * s], q[1], q[2])
		"bound": for x: float in [-0.24, 0.24]: flat.call(round_.call(0.32, Vector2(x, 0), 0.8), rim, 0.0 if x < 0 else 0.02); flat.call(round_.call(0.24, Vector2(x, 0), 0.8), Color("d3dbe8"), 0.01 if x < 0 else 0.03); flat.call(round_.call(0.11, Vector2(x, 0), 0.8), rim, 0.015 if x < 0 else 0.035)
		"wet": for q: Array in [[1.0, rim, 0.0], [0.76, Color("6fd8f2"), 0.01]]:
			var s: float = q[0]; flat.call(round_.call(0.34 * s, Vector2(0, -0.14)), q[1], q[2]); flat.call([Vector2(0.30 * s, -0.02 - 0.06 * (1.0 - s)), Vector2(0, 0.52 * s), Vector2(-0.30 * s, -0.02 - 0.06 * (1.0 - s))], q[1], q[2])
		"shut":
			flat.call(round_.call(0.50), rim, 0.0); flat.call(round_.call(0.41), Color("7ddc8a"), 0.01); flat.call([Vector2(-0.10, -0.30), Vector2(0.10, -0.30), Vector2(0.10, 0.30), Vector2(-0.10, 0.30)], Color.WHITE, 0.02); flat.call([Vector2(-0.30, -0.10), Vector2(0.30, -0.10), Vector2(0.30, 0.10), Vector2(-0.30, 0.10)], Color.WHITE, 0.02)
			flat.call([Vector2(-0.46, -0.34), Vector2(-0.34, -0.46), Vector2(0.46, 0.34), Vector2(0.34, 0.46)], Color("d2324a"), 0.03)
	return st.commit()
## A pale six-sided shard with a dark crack through it.
static func shard() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var flat := func(pts: Array, c: Color, z: float) -> void: for i in range(1, pts.size() - 1): for q in [pts[0], pts[i], pts[i + 1]]: st.set_color(c); st.add_vertex(Vector3(q.x, q.y, z))
	var six := func(r: float) -> Array: return range(6).map(func(i): return Vector2.from_angle(i * PI / 3 + PI / 6) * r * Vector2(0.86, 1.0))
	flat.call(six.call(0.50), Color("16304a"), 0.0); flat.call(six.call(0.40), Color("bfe9ff"), 0.01); var way := [Vector2(0.10, 0.42), Vector2(-0.09, 0.16), Vector2(0.08, 0.02), Vector2(-0.06, -0.20), Vector2(0.05, -0.42)]
	for i in way.size() - 1: var s: Vector2 = (way[i + 1] - way[i]).orthogonal().normalized() * 0.055; flat.call([way[i] - s, way[i] + s, way[i + 1] + s, way[i + 1] - s], Color("16304a"), 0.02)
	flat.call([Vector2(0.06, 0.05), Vector2(0.09, -0.03), Vector2(0.32, 0.14)], Color("16304a"), 0.02); return st.commit()
## A share of his health is gone (Blows.bite): the piece shines pale violet in his bar before it vanishes, and over the great ones it stands in numbers, all of a second in one.
const BITE := Color("ff9df0")
static func bites(game: Node3D, f: Foe, share: float) -> void:
	f.gone = minf(f.gone + share, 0.35); f.gone_for = 0.45; if f.size < 1.5 or f.hidden: return
	f.lost += share; if game.night_t - f.lost_at < 1.1 or f.lost < 0.005: return
	game.fx.label(f.at + Vector3(0, f.size * 0.5, 0), "-%d%%" % roundi(f.lost * 100.0), BITE, 40); f.lost = 0.0; f.lost_at = game.night_t
func _process(dt: float) -> void:
	t += dt; var many := {}; for k in SIGNS: many[k] = 0
	var n := 0; var c := 0; var b := 0; var s := 0; var far: float = clampf(g.zoom / 22.0, 1.0, 1.9)          # from far away a little larger, or one would not see them
	if g.state in [g.NIGHT, g.OVER]:
		var big := lerpf(1.0, far, 0.5); var t11 := t * 11.0; var t6 := t * 6.0; var tongues := fires.multimesh; var axis := Vector3(0, 0, 1); var small := Basis.from_scale(Vector3.ONE * 0.36 * far)
		for f: Foe in g.foes:
			if f.gone > 0.0: f.gone_for -= dt; if f.gone_for <= 0.0: f.gone = maxf(0.0, f.gone - dt * 0.25)
			var w: Dictionary = f.woes; if w.is_empty() or not f.seen: continue          # whatever is asked of him more than once is asked once: with 120 of them each question counts
			var ill := false; var hot := w.has("burn"); var marked := w.has("mark"); var rest := w.size() - int(hot) - int(marked)
			if hot and rest and w.has("sick"): hot = false; for q: Array in w.burn.values(): var sick: bool = is_instance_valid(q[2]) and q[2].law.has("sick"); ill = ill or sick; hot = hot or not sick
			if ill: for i in 4:          # puffs that rise from him and grow thin
				if s >= SICKS - 1: break
				var k := fmod(t * 0.55 + f.phase + i * 0.25, 1.0); var a := f.phase + i * 1.9 + t * 0.8; sicks.multimesh.set_instance_transform(s, Transform3D(Basis.from_scale(Vector3.ONE * maxf(0.21 * f.size * f.drawn * big * sin(k * PI), 0.002)), f.at + f.aside + Vector3(cos(a) * 0.34, 0.45 + 1.0 * k, sin(a) * 0.34) * f.size * f.drawn)); s += 1
			if hot and n < FIRES:          # three tongues, as put() lays them
				var size := f.size * f.drawn; var at := f.at + f.aside; var a := f.phase; var wide := 0.58 * size * big * 0.9; var high := 0.58 * size * big
				for i in 3:
					tongues.set_instance_transform(n, Transform3D(Basis(axis, 0.16 * sin(t6 + a * 3.0)).scaled(Vector3(wide, high * (1.19 + 0.15 * sin(t11 + a * 5.0)), wide)), at + Vector3(cos(a) * 0.17, 0.16 + 0.24 * i, sin(a) * 0.17) * size)); n += 1; a += 2.1
					if n >= FIRES: break
			if marked and c < CRACKS: cracks.multimesh.set_instance_transform(c, Transform3D(small, f.at + f.aside + Vector3(0, f.size * f.drawn * 1.10 + 0.70, 0))); c += 1
			if not rest: continue          # nothing else is done to him
			var over := int(marked)          # one above the other
			for k: String in SIGNS: if w.has(k) and many[k] < EACH: signs[k].multimesh.set_instance_transform(many[k], Transform3D(small, f.at + f.aside + Vector3(0, f.size * f.drawn * 1.10 + 0.70 + 0.40 * far * over, 0))); many[k] += 1; over += 1
		for v: Vector2i in Blows.pools:
			if not g.w.h.has(v): continue
			var p: Vector3 = g.board.over(v); var cold: bool = Blows.pools[v].values().any(func(q): return is_instance_valid(q[2]) and q[2].law.has("blue"))
			for i in 5:
				var a := v.x * 1.7 + v.y * 2.3 + i * TAU / 5; var r := 0.28 + 0.32 * float(i % 2); var at := p + Vector3(cos(a) * r, 0.02, sin(a) * r)
				if cold and b < BLUES: b = put(b, at, 0.56, a, blues)
				elif not cold and n < FIRES: n = put(n, at, 0.52, a)
	if seen < 0.5: seen += dt; n = put(n, g.look, 0.002, 0.0); b = put(b, g.look, 0.002, 0.0, blues); cracks.multimesh.set_instance_transform(c, Transform3D(Basis.from_scale(Vector3.ONE * 0.002), g.look)); c += 1; sicks.multimesh.set_instance_transform(s, Transform3D(Basis.from_scale(Vector3.ONE * 0.002), g.look)); s += 1
	for k: String in SIGNS: signs[k].multimesh.visible_instance_count = many[k]
	sicks.multimesh.visible_instance_count = s; fires.multimesh.visible_instance_count = n; blues.multimesh.visible_instance_count = b; cracks.multimesh.visible_instance_count = c
func put(n: int, at: Vector3, size: float, luck: float, to := fires) -> int:
	var k := 0.78 + 0.30 * sin(t * 11.0 + luck * 5.0); to.multimesh.set_instance_transform(n, Transform3D(Basis(Vector3(0, 0, 1), 0.16 * sin(t * 6.0 + luck * 3.0)).scaled(Vector3(size * 0.9, size * (0.8 + 0.5 * k), size * 0.9)), at)); return n + 1
