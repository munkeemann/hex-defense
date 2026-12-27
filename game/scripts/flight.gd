class_name Flight
extends Node3D
## The way of those who fly (Data.FOES, fly): one straight line from their gate to the castle, over ridges, water and holes in the land. By day a thin row of pale dots shows it, only when flyers come that night (Game.skies).
## A path is a list of hexagons as every other, so towers, progress and leaks need not know. Hexagons without land may be among them: no tower reaches those.
const FLY := 99               ## "climb" of a flyer: with it Game.way and Run.way ask here
const HUE := Color("ecd6ff")
var g: Node3D
var dots := MultiMeshInstance3D.new()
var lines := []               ## the paths that show today
var drift := 0.0
static func way(w: World, gate: int) -> Array[Vector2i]:
	var from: Vector2i = w.land.spawn[gate]; var key := ["fly", from]; if w._ways.has(key): return w._ways[key]
	var o: Array[Vector2i] = []; var a := Hex.centre(from); var b := Hex.centre(w.land.castle); var n := Hex.dist(from, w.land.castle)
	for i in n + 1:
		var p := a.lerp(b, float(i) / maxi(n, 1)) + Vector2(0.0013, 0.0021); var v := from if i == 0 else Hex.at(p.x, p.y); o.append(v)          # never exactly on an edge, so each is a neighbour of the one before
		if Hex.dist(v, w.land.castle) <= 2 and o.size() > 1: break          # before its walls they strike
	w._ways[key] = o; return o
## How high the land lies under each of these hexagons, drawn out softly: over a ridge they rise before it and sink behind it, and no wing goes through rock.
static func heights(g_: Node3D, p: Array[Vector2i], seen := false) -> PackedFloat64Array:
	var w: World = g_.w; var key := ["seen" if seen else "sky", p[0], p.size()]; if w._ways.has(key): return w._ways[key]
	var own := PackedFloat64Array(); var o := PackedFloat64Array(); var n := p.size()
	for v in p:
		var y := ground(g_, v); for d in 6: y = maxf(y, ground(g_, Hex.next(v, d)) - 0.25)
		var t: Tower = g_.tower_at(v); if t: y = maxf(y, t.position.y + (t.top if seen else t.tall) - 1.1)          # and over a roof, not through it
		own.append(y)
	var top := PackedFloat64Array()
	for i in n:
		var y := own[i]; for j in range(maxi(0, i - 2), mini(n, i + 3)): y = maxf(y, own[j])
		top.append(y)
	for i in n: o.append((top[maxi(i - 1, 0)] + top[i] + top[mini(i + 1, n - 1)]) / 3.0)
	w._ways[key] = o; return o
## The roofs are drawn higher than the rules know them (Tower.drawn): so much higher the flyer is drawn there, too.
static func lift(g_: Node3D, p: Array[Vector2i], i: int, s: float) -> float:
	var key := ["lift", p[0], p.size()]; var w: World = g_.w
	if not w._ways.has(key):
		var a := heights(g_, p); var b := heights(g_, p, true); var o := PackedFloat64Array(); for q in a.size(): o.append(b[q] - a[q])
		w._ways[key] = o if Array(o).max() > 0.01 else PackedFloat64Array()
	var l: PackedFloat64Array = w._ways[key]; if l.is_empty(): return 0.0
	var n := p.size() - 1; var k := clampf(i + s - 0.5, 0.0, n); var j := mini(int(k), n); return lerpf(l[j], l[mini(j + 1, n)], k - j)
## Also where the land ends: the mountains round the valley stand there (Board.outer).
static func ground(g_: Node3D, v: Vector2i) -> float: return maxf((g_.w.h[v] if g_.w.h.has(v) else g_.board.outer.get(v, 0) if g_.board else 0) * Hex.LEVEL, Hex.WATER)
## The same for one who is held low (Deed.pull_down): the ground, or the roof that stands there.
static func low(g_: Node3D, v: Vector2i) -> float: var t: Tower = g_.tower_at(v); return maxf(ground(g_, v), t.position.y + t.tall - 1.1) if t else ground(g_, v)
## Where a flyer is who has come so far (Foe.i, Foe.s), without his own height above the land.
static func at(g_: Node3D, p: Array[Vector2i], i: int, s: float, lane: float) -> Vector3:
	var n := p.size() - 1; var k := clampf(i + s - 0.5, 0.0, n); var a := Hex.centre(p[0]); var b := Hex.centre(p[n]); var c := a.lerp(b, k / maxi(n, 1)); var dir := (b - a).normalized(); var h := heights(g_, p); var j := mini(int(k), n)
	return Vector3(c.x - dir.y * lane, lerpf(h[j], h[mini(j + 1, n)], k - j), c.y + dir.x * lane)
static func yaw(p: Array[Vector2i]) -> float: return Hex.yaw(Hex.centre(p[-1]) - Hex.centre(p[0]))

func setup(game: Node3D) -> void:
	g = game; name = "Flight"; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = dot(); dots.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/mark.gdshader"); m.render_priority = 3; dots.material_override = m; dots.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(dots); set_process(false)
## A small light disc with a dark rim, readable on snow and on grass.
static func dot() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.10, 0.04, 0.22, 0.75)
	for q in [[1.0, ink, 0.0], [0.70, Color.WHITE, 0.01]]: for i in 10: for a in [-1.0, i / 10.0, (i + 1) / 10.0]: st.set_color(q[1]); st.add_vertex(Vector3(0, q[2], 0) if a < 0.0 else Vector3(cos(a * TAU) * q[0], q[2], sin(a * TAU) * q[0]))
	return st.commit()
func show_ways(l: Array) -> void: lines = l; set_process(l.size() > 0); if l.is_empty(): dots.multimesh.instance_count = 0
const GAP := 1.15
func _process(dt: float) -> void:
	dots.visible = Ways.arrows; if not Ways.arrows and g.state == g.BUILD: return
	var show := lines.filter(func(p): return g.marks.only.is_empty() or p in g.marks.only) if g.state == g.BUILD else []; var l := []; drift = fmod(drift + dt / maxf(Engine.time_scale, 0.01) * 0.9, GAP); var big := 0.165 * clampf(g.zoom / 27.0, 0.9, 1.9)
	for p: Array[Vector2i] in show:
		var a := Hex.centre(p[0]); var b := Hex.centre(p[-1]); var far := a.distance_to(b); var x := drift + 0.6
		while x < far: l.append([at(g, p, 0, 0.5 + x / far * (p.size() - 1), 0.0) + Vector3(0, 0.55, 0), clampf(minf(x - 0.6, far - x) * 1.2, 0.0, 1.0)]); x += GAP
	var mm := dots.multimesh; if mm.instance_count != l.size(): mm.instance_count = l.size()
	for i in l.size(): mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(big, 1, big)), l[i][0])); mm.set_instance_color(i, Color(HUE, l[i][1]))
	if g.state != g.BUILD: show_ways([])
## The soft dark spot under him, on the ground.
static var _shade := []
static func shade(size: float) -> MeshInstance3D:
	if _shade.is_empty():
		var t := GradientTexture2D.new(); t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1.0, 0.5); t.width = 64; t.height = 64; t.gradient = Gradient.new(); t.gradient.offsets = PackedFloat32Array([0.0, 0.62, 1.0]); t.gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.85), Color(1, 1, 1, 0)])
		var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(0.01, 0.01, 0.05, 0.86); m.albedo_texture = t; m.disable_fog = true; m.disable_receive_shadows = true; m.render_priority = 1
		var q := PlaneMesh.new(); q.size = Vector2.ONE; _shade = [m, q]
	var n := MeshInstance3D.new(); n.mesh = _shade[1]; n.material_override = _shade[0]; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.scale = Vector3(size * 1.7, 1, size * 1.2); return n
