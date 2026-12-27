class_name Blight
extends Node3D
## Evil comes from somewhere: round every gate that sends somebody tonight the land goes dead, black thorns grow out of it and mist lies on it. It creeps a few hexagons outwards as the night falls and withdraws at dawn. Only to be looked at: it stands on nobody's ground (no thorn on a road, beside a tower or in the water) and is gone by day.
## Three calls for the whole land, however many gates: one sheet, one batch of thorns, one of mist.
const WIDE := 4              ## hexagons
const FULL := 9.5            ## and how far that is in units, with what the ragged edge takes away
var g: Node3D
var sheet := MeshInstance3D.new()
var thorns := MultiMeshInstance3D.new()
var mist := MultiMeshInstance3D.new()
var paints: Array[ShaderMaterial] = []
var there := false
var shown := -1.0
func _init(game: Node3D) -> void:
	g = game; name = "Blight"; visible = false; var k := 0
	for n: GeometryInstance3D in [sheet, thorns, mist]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % ["blight", "thorn", "murk"][k]); m.render_priority = [0, 0, 3][k]; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; paints.append(m); add_child(n); k += 1
## Asked every frame: nothing happens while the hour stands still.
func _process(_dt: float) -> void:
	var n: float = smoothstep(0.25, 1.0, g.night) if g.state != g.TITLE else 0.0; if n == shown: return
	shown = n; if n <= 0.0: visible = false; there = false; sheet.mesh = null; return
	if not there: grow()
	visible = true; for m in paints: m.set_shader_parameter("grown", n * FULL)
func grow() -> void:
	there = true; var w: World = g.w; var b: Board = g.board; var road := {}; for p: Array in g.roads(): for v in p: road[v] = true
	var far := {}          # hexagon -> the nearest gate that is awake
	for i in g.gates.size():
		if not g.gates[i].get_meta("awake", false): continue
		var from: Vector2i = w.land.spawn[i]; var edge := [from]; var seen := {from: true}
		for ring in WIDE + 1:
			var next_ := []
			for v: Vector2i in edge:
				var d := Hex.centre(v).distance_to(Hex.centre(from)); if not far.has(v) or d < Hex.centre(v).distance_to(Hex.centre(far[v])): far[v] = from
				if ring < WIDE: for k in 6: var u := Hex.next(v, k); if not seen.has(u) and w.h.has(u) and w.h[u] >= 0 and absi(w.h[u] - w.h[v]) <= 1: seen[u] = true; next_.append(u)
			edge = next_
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var stand := []; var hang := []; var dice := RandomNumberGenerator.new()
	for v: Vector2i in far:
		var o := Hex.centre(far[v]); var c := Hex.centre(v); var y := b.over(v).y + 0.07; var here := float(road.has(v)); var with_ := []; for k in 6: with_.append(far.has(Hex.next(v, k)) and w.h[Hex.next(v, k)] == w.h[v])
		var code: int = g.marks.lie(v); var tone := func(p: Vector2, in_: float) -> void: st.set_normal(Vector3.UP); st.set_uv(c); st.set_uv2(Vector2(code, 0)); st.set_color(Color(p.distance_to(o) * 0.1, in_, here)); st.add_vertex(Vector3(p.x, y, p.y))
		for k in 6:          # the side k lies between the corners k and k + 1, seen in direction DIRS[k]
			var a := c + Vector2.from_angle(-PI * 2 / 3 + k * PI / 3); var e := c + Vector2.from_angle(-PI / 3 + k * PI / 3); var side := float(with_[k]); var ka := minf(side, float(with_[(k + 5) % 6])); var ke := minf(side, float(with_[(k + 1) % 6]))
			for h: Array in [[a, ka, (a + e) * 0.5, side], [(a + e) * 0.5, side, e, ke]]:
				var rows := [0.0, 0.55, 0.80, 1.0] if code else [0.0, 1.0]          # where the land is not flat it is finer, to go up and down with it
				for j in rows.size() - 1:
					var r0: float = rows[j]; var r1: float = rows[j + 1]; var q := [[c.lerp(h[0], r0), lerpf(1.0, h[1], r0)], [c.lerp(h[0], r1), lerpf(1.0, h[1], r1)], [c.lerp(h[2], r1), lerpf(1.0, h[3], r1)], [c.lerp(h[2], r0), lerpf(1.0, h[3], r0)]]
					for t: int in [0, 1, 2] if j == 0 else [0, 1, 2, 0, 2, 3]: tone.call(q[t][0], q[t][1])
		dice.seed = v.x * 7919 + v.y * 104729; var d := c.distance_to(o)
		if dice.randf() < 0.42 or v == far[v]: hang.append([Vector3(c.x, y + 0.5, c.y), d, dice.randf(), dice.randf_range(3.2, 5.0)])
		if road.has(v) or w.occ.has(v) or w.feat.has(v) or v == far[v] or w.land.spawn.has(v): continue
		for k in 1 + int(dice.randf() < 0.75) + int(d < 4.5): var p := c + Vector2.from_angle(dice.randf() * TAU) * dice.randf_range(0.05, 0.62); stand.append([Vector3(p.x, y - 0.06, p.y), d, dice.randf(), dice.randf_range(0.75, 1.30) * lerpf(1.25, 0.70, clampf(d / 7.0, 0.0, 1.0)), dice.randf() * TAU])
	sheet.mesh = st.commit() if far else null; if not thorns.multimesh: thorns.multimesh = batch(bush()); mist.multimesh = batch(QuadMesh.new())
	var t := thorns.multimesh; t.instance_count = stand.size(); for i in stand.size(): var q: Array = stand[i]; t.set_instance_transform(i, Transform3D(Basis(Vector3.UP, q[4]) * Basis.from_scale(Vector3.ONE * q[3]), q[0])); t.set_instance_custom_data(i, Color(q[1], q[2], 0, 0))
	var m := mist.multimesh; m.instance_count = hang.size(); for i in hang.size(): var q: Array = hang[i]; m.set_instance_transform(i, Transform3D(Basis.IDENTITY, q[0])); m.set_instance_custom_data(i, Color(q[1], q[2], q[3], 0))
static func batch(m: Mesh) -> MultiMesh: var q := MultiMesh.new(); q.transform_format = MultiMesh.TRANSFORM_3D; q.use_custom_data = true; q.mesh = m; return q
## Four vines that curl out of one root, each with a few spikes.
static func bush() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var dice := RandomNumberGenerator.new(); dice.seed = 12
	for i in 4:
		var turn := i * TAU / 4 + dice.randf_range(-0.4, 0.4); var out := Vector3(cos(turn), 0, sin(turn)); var side := Vector3(-out.z, 0, out.x); var tall: float = [1.25, 0.85, 1.05, 0.60][i]; var pts := []; var curl: float = [2.7, 3.4, 2.3, 3.0][i]
		var p := out * 0.05; for k in 8: pts.append(p); var a := 0.25 + k / 7.0 * curl; p += (Vector3.UP * cos(a) + out * sin(a) + side * 0.25 * sin(k * 1.1 + i)) * tall * 0.20
		for k in 7:
			var r0: float = 0.085 * tall * pow(1.0 - k / 7.0, 0.8); var r1: float = 0.085 * tall * pow(1.0 - (k + 1) / 7.0, 0.8); tube(st, pts[k], pts[k + 1], r0, r1, k / 7.0, (k + 1) / 7.0)
			if k in [1, 2, 3, 5]: var n := (side * (1.0 if k % 2 else -1.0) + Vector3.UP * 0.5 - out * 0.3).normalized(); tube(st, pts[k], pts[k] + n * 0.20 * tall, r0 * 0.55, 0.0, k / 7.0, minf(k / 7.0 + 0.35, 1.0))
	return st.commit()
static func tube(st: SurfaceTool, a: Vector3, b: Vector3, r0: float, r1: float, u0: float, u1: float) -> void:
	var z := (b - a).normalized(); var x := z.cross(Vector3(0.31, 0.2, 0.93)).normalized(); var y := z.cross(x)
	for i in 5:
		var n0 := x * cos(i * TAU / 5) + y * sin(i * TAU / 5); var n1 := x * cos((i + 1) * TAU / 5) + y * sin((i + 1) * TAU / 5)
		for q: Array in [[a, n0, r0, u0], [b, n1, r1, u1], [b, n0, r1, u1], [a, n0, r0, u0], [a, n1, r0, u0], [b, n1, r1, u1]]: st.set_normal(q[1]); st.set_uv(Vector2(0, q[3])); st.add_vertex(q[0] + q[1] * q[2])
