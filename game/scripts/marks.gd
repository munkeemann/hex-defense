class_name Marks
extends Node3D
## Everything painted over the ground: reach, where you can build, the hover ring, and the enemy's route.
## The colours of the enemy's roads, by the colour the game gives a route: the road, over the cliffs, over the water. Chosen to stand out on grass, stone and river alike.
const HUES := {"ff5a3c": [Color("ff4a2e"), "red"], "b9f04e": [Color("ffd21f"), "yellow"], "5cffb0": [Color("c86bff"), "violet"]}
var board: Board
var fills := MultiMeshInstance3D.new()
var edge := MeshInstance3D.new()
var hover := MeshInstance3D.new()
var arrows := MultiMeshInstance3D.new()
var routes: Array = []:           ## [path, colour, side offset]
	set(v): routes = v; lines = []; plans = {}; slips = []; laid = [board.w, board.w.age, board.ways] if board else []
var laid := []                    ## the land and its paving when these routes were set
## Shows these routes. If the same ones lie there already, on the same land, all that is known of them stays.
func show_routes(l: Array) -> void: if l != routes or laid.is_empty() or not is_same(laid[0], board.w) or laid[1] != board.w.age or not is_same(laid[2], board.ways): routes = l
var lines := []                   ## for each route its way over the ground, looked up once every STEP and kept: filled as the arrows come by, so a new road costs nothing at once
var slips := []                   ## for each route and each of its hexagons how far its count is ahead: where two roads share the ground they also share the count, so their arrows take turns
var plans := {}                   ## [routes that show] -> what is drawn of them (plan)
const LEG := 14                   ## steps on one hexagon
const STEP := 1.732 / LEG
var legs := {}
var dist := 0.0
var only: Array = []              ## paths: while an enemy is looked at, only its own roads show
var tint: Variant = null          ## then all of them in this one colour, not in those of the routes,
var slim := 1.0                   ## and so large: a road somebody only may take is thinner
var mat := ShaderMaterial.new()
var line_mat := ShaderMaterial.new()          ## the same for a line round many hexagons
var glow := ShaderMaterial.new()
var hover_at := Vector2i(-999, -999)
var hover_c := Color.BLACK
var sides := []                   ## the two corners of each of the six sides, in the order of the directions
var born := 1.0                   ## seconds since the hand moved to this hexagon
var fresh := Vector2i(-999, -999)   ## just built on: no red ring while the hand still rests there
var gain := MeshInstance3D.new()  ## the hexagons an upgrade would add, with a golden line
var veil := MultiMeshInstance3D.new()
var dressed: Node                 ## the preview that already wears its see-through copy of its own colours
var gowns: Array[ShaderMaterial] = []
var patch := GridPatch.new()     ## the hexagons round the hand, while it holds something
var on := []                      ## the hexagons that are ringed now: what a hint about them must not cover
var seen := 0                     ## the last frame with a ring

const SEEN := preload("res://shaders/preview.gdshader")          ## held for good: when the last preview was gone the engine forgot them, and every building taken in hand cost 30 ms
const DEEP := preload("res://shaders/preview_depth.gdshader")
static func hue(c: Color) -> Color: return HUES.get(c.to_html(false), [Color(c, 1.0)])[0]
static func name_of(c: Color) -> String:
	for h in HUES.values(): if h[0] == c: return h[1]
	return "bright"
func setup(b: Board) -> void:
	board = b; mat.shader = load("res://shaders/mark.gdshader"); glow.shader = mat.shader; glow.set_shader_parameter("pulse", 1.0); var ar := ShaderMaterial.new(); ar.shader = mat.shader; ar.set_shader_parameter("arrow", 1.0); ar.render_priority = 2; glow.render_priority = 3
	var under := Shader.new(); under.code = mat.shader.code.replace("depth_draw_never;", "depth_draw_never, depth_test_inverted;").replace("ALPHA = a;", "ALPHA = a * 0.36;")          # roads and the edge of a reach shine faintly through the land that hides them
	var rim := ShaderMaterial.new(); rim.shader = mat.shader; mat.set_shader_parameter("lies", 1); glow.set_shader_parameter("lies", 3); rim.set_shader_parameter("lies", 2)          # each kind of mark learns in its own way how the land lies there
	for m in [ar, rim]: var u := ShaderMaterial.new(); u.shader = under; u.set_shader_parameter("arrow", 1.0 if m == ar else 0.0); u.set_shader_parameter("lies", 0 if m == ar else 2); u.render_priority = 2; m.next_pass = u
	edge.set_meta("mat", rim); line_mat.shader = mat.shader; line_mat.set_shader_parameter("lies", 2)
	var quad := PlaneMesh.new(); quad.size = Vector2(0.62, 0.56)
	for m in [[fills, inlay(), mat], [veil, inlay(), mat], [arrows, quad, ar]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m[1]; m[0].multimesh = mm; m[0].material_override = m[2]; m[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m[0])
	for m in [edge, gain, hover]: m.material_override = m.get_meta("mat", line_mat); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
	hover.material_override = glow; hover.visible = false; setup_aim(); add_child(patch); patch.setup(self)
## A little of each kind, for the title (Warm): the card meets rings, lines and the grid there and not when the first tower is taken in the hand.
func rehearse() -> Array:
	var out := []; var one := {Vector2i.ZERO: Color(1, 1, 1, 0.004)}; var ring_ := MeshInstance3D.new(); ring_.mesh = ring(Color(1, 1, 1, 0.004)); ring_.material_override = glow; out.append(ring_)
	for m in [edge.material_override, line_mat]: var l := MeshInstance3D.new(); l.mesh = outline(one, Color(1, 1, 1, 0.004)); l.material_override = m; out.append(l)
	for q: Array in [[inlay(), mat, true], [strike_mesh(), strikes.material_override, false], [GridPatch.tile(), patch.paint, false]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = q[2]; mm.use_custom_data = true; mm.mesh = q[0]; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D()); mm.set_instance_custom_data(0, Color(1, 0, 0, 0)); if q[2]: mm.set_instance_color(0, Color(1, 1, 1, 0.004))
		var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = q[1]; out.append(n)
	for n: GeometryInstance3D in out: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out
static func corner(i: float) -> Vector3: return Vector3(cos(i * PI / 3), 0, sin(i * PI / 3))
const PARTS := 3                  ## a side of a hexagon is painted in so many pieces, so that it can go round a brow
static func band(st: SurfaceTool, a: Vector3, b: Vector3, r0: float, r1: float, c0: Color, c1: Color, o := Vector3.ZERO, parts := PARTS) -> void:
	## one side of a hexagon between two sizes of it, from one colour (inside) to the other
	var rows := 2 if r1 - r0 > 0.2 else 1
	for i in parts:
		var p := a.lerp(b, i / float(parts)); var q := a.lerp(b, (i + 1) / float(parts))
		for k in rows:
			var s0 := lerpf(r0, r1, k / float(rows)); var s1 := lerpf(r0, r1, (k + 1) / float(rows)); var d0 := c0.lerp(c1, k / float(rows)); var d1 := c0.lerp(c1, (k + 1) / float(rows))
			for x in [[p * s0, d0], [p * s1, d1], [q * s1, d1], [p * s0, d0], [q * s1, d1], [q * s0, d0]]: st.set_color(x[1]); st.add_vertex(o + x[0])
static func inlay() -> ArrayMesh:
	## a hexagon of light that is thin in the middle, so the ground's detail stays clean, and stronger toward its rim
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var w := Color.WHITE
	for i in 6: var a := corner(i); var b := corner(i + 1); band(st, a, b, 0.0, 0.5, Color(w, 0.30), Color(w, 0.36)); band(st, a, b, 0.5, 0.94, Color(w, 0.36), w)
	return st.commit()
static func ring(col: Color, broad := false) -> ArrayMesh:
	## the hexagon under the hand: a bright line with dark edges, thick brackets at its six corners, a soft light inside. broad = on brown and grey rock, where a thin line is lost
	var fill_ := 0.45 if broad else 0.0; var at := 0.83 if broad else 0.90
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.03, 0.04, 0.10, 0.62 * col.a); var lit := col.lerp(Color(1, 1, 0.94, col.a), 0.45)
	for i in 6:
		var a := corner(i); var b := corner(i + 1); if broad: band(st, a, b, 0.0, 0.58, Color(col, fill_ * 0.8), Color(col, fill_))
		band(st, a, b, 0.58, 0.88, Color(col, fill_), Color(col, maxf(fill_, 0.34 * col.a))); band(st, a, b, at - 0.025, 0.985, ink, ink); band(st, a, b, at, 0.955, lit, lit)
		for k in [[0.0, 0.24], [0.76, 1.0]]:
			var p := a.lerp(b, k[0]); var q := a.lerp(b, k[1]); band(st, p, q, 0.795, 0.985, ink, ink, Vector3.ZERO, 1); band(st, p.lerp(q, 0.0 if k[0] == 0.0 else 0.10), p.lerp(q, 0.90 if k[0] == 0.0 else 1.0), 0.822, 0.960, col, lit, Vector3.ZERO, 1)
	return st.commit()
## The same while there is nothing in the hand: one thin line with a soft dark seam, no brackets. firm: on stone and snow, where the seam has to hold it.
static func thin(col: Color, firm := false) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.03, 0.04, 0.10, (0.62 if firm else 0.34) * col.a); var no := Color(ink, 0.0); var lit := col.lerp(Color(1, 1, 0.94, col.a), 0.45)
	for i in 6:
		var a := corner(i); var b := corner(i + 1); band(st, a, b, 0.58, 0.88, Color(col, 0.0), Color(col, 0.26 * col.a)); band(st, a, b, 0.80, 0.90, no, ink); band(st, a, b, 0.90, 0.952, ink, ink); band(st, a, b, 0.952, 0.995, ink, no); band(st, a, b, 0.904, 0.946, lit, lit)
	return st.commit()
## Is this the building that has just been ordered, whichever of its hexagons that is?
func is_fresh(v: Vector2i) -> bool: return fresh.x > -900 and (v == fresh or board.w.occ.has(v) and board.w.occ[v] == board.w.occ.get(fresh))
func top(v: Vector2i) -> Vector3: return board.over(v) + Vector3(0, 0.15 if board.w.paved(v) else 0.0, 0)          ## where a mark lies: on the ground, or on the paving of a big tower
## The number by which the paint on this hexagon knows how the land falls away round it (Brow.code); on the paving of a big tower it lies flat.
func lie(v: Vector2i) -> int: return 0 if board.w.paved(v) else board.brow(v)
func tag(v: Vector2i, x := 0.0, z := 0.0) -> Color: return Color(x, Brow.MARK + lie(v), z, 0)
func paint(cells: Dictionary, line: Color, bare := false) -> void:
	## cells: cell -> colour. A bright line runs round the whole area, dark outside and with a soft light inside.
	## On the river blue light would drown in blue water, so there the reach is pale light with a broader, warm line. By night every line is stronger.
	## bare: the line alone, the ground inside keeps its colours (nothing is being built).
	fill(fills.multimesh, {} if bare else cells); edge.mesh = outline(cells, line) if cells and line.a > 0 else null
func also(cells: Dictionary) -> void:
	## what an upgrade would add to the reach: pale green light inside a green line (gold is what a tower owes to its height). {} takes it away.
	fill(veil.multimesh, cells); gain.mesh = outline(cells, Color(0.66, 1.0, 0.72, 1.0)) if cells else null
## How far the camera is, 1 = close enough to count the stones.
func far() -> float: return (get_parent().zoom if get_parent().get("zoom") != null else 27.5) / 24.0
func dusk() -> float: return get_parent().get("night") if get_parent() and get_parent().get("night") != null else 0.0
func wet(v: Vector2i, c: Color) -> bool: return board.w.h.get(v, 0) < 0 and c.b > c.r
func fill(mm: MultiMesh, cells: Dictionary) -> void:
	mm.instance_count = cells.size(); var i := 0; var dim := lerpf(1.0, 0.75, dusk()) * clampf(far(), 1.0, 1.5)
	for v in cells:
		var c: Color = cells[v]; mm.set_instance_transform(i, Transform3D(Basis(), top(v) + Vector3(0, 0.07, 0))); mm.set_instance_color(i, Color(1.0, 0.99, 0.93, 0.27 * smoothstep(0.0, 0.26, c.a) * dim) if wet(v, c) else Color(c.lerp(Color.WHITE, 0.42 if c.a < 0.95 else 0.04), minf(1.0, c.a * 0.9 * clampf(far(), 1.0, 1.5)))); mm.set_instance_custom_data(i, tag(v)); i += 1
func outline(cells: Dictionary, line: Color) -> ArrayMesh:
	if sides.is_empty(): for d in 6: var m := atan2(Hex.DIRS[d].y, Hex.DIRS[d].x); sides.append([Vector3(cos(m - PI / 6), 0, sin(m - PI / 6)), Vector3(cos(m + PI / 6), 0, sin(m + PI / 6))])
	var pts := PackedVector3Array(); var cols := PackedColorArray(); var mids := PackedVector2Array(); var lies := PackedVector2Array(); var gives := PackedVector3Array(); var hue_: Color = cells.values()[0].lerp(line, 0.5); var bright := lerpf(1.0, 1.4, dusk()); var a1 := minf(1.0, line.a * bright); var soft := minf(1.0, 0.50 * line.a * bright)
	var w := 0.962 - 0.072 * clampf(far(), 1.0, 2.0); var d0 := w - 0.025          # seen from afar the lines are broader, or they would be thinner than a dot of the screen
	# [inner size, outer size, inner colour, outer colour, height]: first over land, then over water
	var dry := [[0.62, 0.90, Color(hue_, 0), Color(hue_, soft), 0.0], [d0, 0.992, Color(0.02, 0.04, 0.13, 0.62 * line.a), Color(0.02, 0.04, 0.13, 0.62 * line.a), 0.004], [w, 0.962, Color(line, a1), Color(line, a1).lerp(Color(1, 1, 1, a1), 0.4), 0.008]]
	var gold := Color(1.0, 0.95, 0.76, a1); var ink := Color(0.02, 0.04, 0.13, minf(1.0, 0.85 * line.a)); var deep := [[0.62, 0.90, Color(1.0, 0.90, 0.60, 0), Color(1.0, 0.90, 0.60, soft), 0.0], [d0 - 0.025, 0.992, ink, ink, 0.004], [w - 0.025, 0.962, gold, gold.lerp(Color(1, 1, 1, a1), 0.4), 0.008]]
	for v: Vector2i in cells:
		var o := Vector3.INF; var bands: Array = deep if wet(v, cells[v]) else dry; var code := 0; var c := Hex.centre(v)
		for d in 6:
			if cells.has(Hex.next(v, d)): continue
			if o == Vector3.INF: o = top(v) + Vector3(0, 0.09, 0); code = lie(v)
			var a: Vector3 = sides[d][0]; var b: Vector3 = sides[d][1]; var parts := 4 if code else 1; var to_a := gives_way(code, d, -1) if code else Vector3.ZERO; var to_b := gives_way(code, d, 1) if code else Vector3.ZERO
			for q: Array in bands:
				var u := o + Vector3(0, q[4], 0); var small := Vector2(code, q[0]); var large := Vector2(code, q[1])
				for k in parts:
					var a_ := a; var b_ := b; var n := to_a; var m := to_b
					if parts > 1: a_ = a.lerp(b, k / 4.0); b_ = a.lerp(b, (k + 1) / 4.0); n = to_a.lerp(to_b, k / 4.0).normalized(); m = to_a.lerp(to_b, (k + 1) / 4.0).normalized()
					pts.append_array([u + a_ * q[0], u + a_ * q[1], u + b_ * q[1], u + a_ * q[0], u + b_ * q[1], u + b_ * q[0]]); cols.append_array([q[2], q[3], q[3], q[2], q[3], q[2]])
					mids.append_array([c, c, c, c, c, c]); lies.append_array([small, large, large, small, large, small]); gives.append_array([n, n, m, n, m, m])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = pts; arr[Mesh.ARRAY_COLOR] = cols; arr[Mesh.ARRAY_NORMAL] = gives; arr[Mesh.ARRAY_TEX_UV] = mids; arr[Mesh.ARRAY_TEX_UV2] = lies; var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return mesh
## Which way a line along edge d gives where the land falls away: at each of its two ends (by: -1 or 1) along the next edge if the ground goes on there, so that it meets the line of its neighbour, else towards the middle.
func gives_way(code: int, d: int, by: int) -> Vector3:
	if not falling.has(code): var bits := 0; for k in 6: bits |= int(Brow.dip(code, Hex.DIRS[k] * 0.86, Vector2.ZERO) < -0.05) << k; falling[code] = bits
	var e := posmod(d + by, 6); var down: bool = falling[code] >> d & 1; var near: Vector3 = sides[d][0 if by < 0 else 1]; if down == bool(falling[code] >> e & 1): return -near
	var ends: Array = sides[e if down else d]; var far_: Vector3 = ends[0] if ends[1].distance_squared_to(near) < 0.01 else ends[1]; return (far_ - near).normalized()
static var falling := {}          ## number of a hexagon -> the edges at which it falls away, one bit each
# ------------------------------------------------------------------ the aim of a tower
## What the reach alone does not tell: strong blue on every hexagon of their road it hits, small golden steps on every hexagon it reaches only because it stands high (as many as the hexagons it owes to that), stripes where it is blind, a ray along the row of a ballista, a golden rim round their road where only the height makes it hit, and an arrow of light at its front.
var steps := MultiMeshInstance3D.new()
var stripes := MultiMeshInstance3D.new()
var rays := MultiMeshInstance3D.new()
var rims := MultiMeshInstance3D.new()
var strikes := MultiMeshInstance3D.new()
var beam := MeshInstance3D.new()
var beam_at := Vector3.ZERO
var beam_way := Vector3.ZERO
var climbs := {}                 ## cell beside their road -> how many hexagons of the reach it owes to the height
var climbs_yaw := 99.0
func setup_aim() -> void:
	for k in [[steps, step_mesh(), 4], [stripes, stripe_mesh(), 1], [rays, ray_mesh(), 1], [rims, rim_mesh(), 1], [strikes, strike_mesh(), 0]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = k[1]; k[0].multimesh = mm; var u := ShaderMaterial.new(); u.shader = mat.shader; u.render_priority = k[2]; u.set_shader_parameter("lies", 1); u.set_shader_parameter("hold", 0.0 if k[0] in [rays, steps] else 1.0); k[0].material_override = u; k[0].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(k[0])
	var b := ShaderMaterial.new(); b.shader = mat.shader; b.render_priority = 4; beam.mesh = beam_mesh(); beam.material_override = b; beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; beam.visible = false; add_child(beam)
static func flat(st: SurfaceTool, p: Array, c: Array) -> void: for i in range(1, p.size() - 1): for k in [0, i, i + 1]: st.set_color(c[k]); st.add_vertex(Vector3(p[k].x, 0, p[k].y))
## One step up: a golden angle with a dark edge, its tip away from the player.
static func step_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.16, 0.07, 0.01, 0.88)
	for q in [[0.06, ink, ink], [0.0, Color(1.0, 0.93, 0.62), Color(1.0, 0.74, 0.18)]]:
		var e: float = q[0]; for s in [-1.0, 1.0]: flat(st, [Vector2(0, -0.15 - e * 1.2), Vector2(s * (0.27 + e), 0.06 - e * 0.35), Vector2(s * (0.27 + e), 0.17 + e * 0.95), Vector2(0, -0.035 + e)], [q[1], q[2], q[2], q[1]])
	return st.commit()
## A hexagon crossed out with slanting stripes: here it cannot hit.
static func stripe_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var hexa := PackedVector2Array(); for i in 6: hexa.append(Vector2.from_angle(i * PI / 3) * 0.90)
	var way := Vector2(1, -1.35).normalized(); var by := way.orthogonal()
	for i in range(-3, 4):
		for q in [[0.105, Color(0.02, 0.03, 0.10, 0.50)], [0.040, Color(0.80, 0.86, 1.0, 0.50)]]:
			for k in range(-4, 4):          # in pieces, so that they can go round a brow
				var o := by * i * 0.31 + way * (k + 0.5) * 0.28; var l := way * 0.14; var bar := PackedVector2Array([o - l - by * q[0], o + l - by * q[0], o + l + by * q[0], o - l + by * q[0]])
				for p in Geometry2D.intersect_polygons(hexa, bar): flat(st, Array(p), range(p.size()).map(func(_k): return q[1]))
	for i in 6: var a := corner(i); var b := corner(i + 1); band(st, a, b, 0.90, 0.955, Color(0.02, 0.03, 0.10, 0.45), Color(0.02, 0.03, 0.10, 0.45))
	return st.commit()
static func strike_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var c := Color(0.04, 0.36, 1.0)
	for i in 6: var a := corner(i); var b := corner(i + 1); band(st, a, b, 0.0, 0.5, Color(c, 0.44), Color(c, 0.50)); band(st, a, b, 0.5, 0.95, Color(c, 0.50), Color(c, 0.86))
	return st.commit()
static func rim_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.16, 0.07, 0.01, 0.8)
	for i in 6: var a := corner(i); var b := corner(i + 1); band(st, a, b, 0.70, 0.93, ink, ink); band(st, a, b, 0.75, 0.88, Color(1.0, 0.76, 0.22), Color(1.0, 0.88, 0.46))
	return st.commit()
## A stretch of the ballista's line, one hexagon long.
static func ray_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in [[0.12, Color(0.02, 0.05, 0.16, 0.45)], [0.055, Color(0.88, 0.97, 1.0, 0.95)]]: var c: Color = q[1]; for i in 8: var y0 := -0.866 + i * 0.2165; flat(st, [Vector2(-q[0], y0), Vector2(q[0], y0), Vector2(q[0], y0 + 0.2165), Vector2(-q[0], y0 + 0.2165)], [c, c, c, c])
	return st.commit()
## The arrow at its front: it grows out of the ground before the tower and points where it looks (-Z).
static func beam_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.02, 0.05, 0.20, 0.80); var no := Color(ink, 0.0); var a := Color(0.62, 0.90, 1.0, 0.0); var b := Color(0.80, 0.96, 1.0, 1.0); var top_ := Color(1, 1, 1, 1)
	flat(st, [Vector2(-0.25, 0.45), Vector2(-0.25, -0.62), Vector2(0.25, -0.62), Vector2(0.25, 0.45)], [no, ink, ink, no]); flat(st, [Vector2(0, -1.52), Vector2(0.66, -0.52), Vector2(-0.66, -0.52)], [ink, ink, ink])
	flat(st, [Vector2(-0.16, 0.45), Vector2(-0.16, -0.64), Vector2(0.16, -0.64), Vector2(0.16, 0.45)], [a, b, b, a]); flat(st, [Vector2(0, -1.36), Vector2(0.49, -0.61), Vector2(-0.49, -0.61)], [top_, b, b]); return st.commit()
## on = its ground, sees = cell -> what it owes to its height, blind = where it is blind, way = its front, arc as in Data.TOWERS, road = where they walk. No arguments: away with it.
func aim(on_: Array[Vector2i] = [], sees := {}, blind := {}, way := Vector2.ZERO, arc := 360, road_ := {}) -> void:
	climbs = {}; var edged := []; var hit := sees.keys().filter(func(v): return road_.has(v)); for v in sees: if sees[v] > 0: if road_.has(v): edged.append(v)
	else: climbs[v] = sees[v]
	strikes.multimesh.instance_count = hit.size(); for k in hit.size(): strikes.multimesh.set_instance_transform(k, Transform3D(Basis(), top(hit[k]) + Vector3(0, 0.08, 0))); strikes.multimesh.set_instance_custom_data(k, tag(hit[k]))
	rims.multimesh.instance_count = edged.size(); for k in edged.size(): rims.multimesh.set_instance_transform(k, Transform3D(Basis(), top(edged[k]) + Vector3(0, 0.10, 0))); rims.multimesh.set_instance_custom_data(k, tag(edged[k]))
	climbs_yaw = 99.0; stand_steps(); var i := 0; stripes.multimesh.instance_count = blind.size()
	for v in blind: stripes.multimesh.set_instance_transform(i, Transform3D(Basis(), top(v) + Vector3(0, 0.08, 0))); stripes.multimesh.set_instance_custom_data(i, tag(v)); i += 1
	var row_: Array = sees.keys() if arc == 0 else []; rays.multimesh.instance_count = row_.size(); i = 0
	for v in row_: rays.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, Hex.yaw(way)), top(v) + Vector3(0, 0.12, 0))); rays.multimesh.set_instance_custom_data(i, tag(v)); i += 1
	beam.visible = on_.size() > 0 and arc < 360; if not beam.visible: return
	var m := Hex.middle(on_); var out := 0.0; for v in on_: for k in 6: out = maxf(out, (Hex.centre(v) + Vector2.from_angle(k * PI / 3) * 0.95 - m).dot(way))
	var p := m + way * (out + 0.50); var y := top(on_[0]).y; for far_ in [0.2, 0.9, 1.5]: var u := Hex.at(m.x + way.x * (out + far_), m.y + way.y * (out + far_)); if board.w.h.has(u) and board.w.h[u] - board.w.h[on_[0]] < 3: y = maxf(y, top(u).y)          # it lies on whatever is higher there: its own ground or the next
	beam_way = Vector3(way.x, 0, way.y); beam_at = Vector3(p.x, y + 0.16, p.y); beam.position = beam_at; beam.rotation.y = Hex.yaw(way)
## The golden steps point away from the player, however the view is turned.
func stand_steps() -> void:
	var eye: Camera3D = get_parent().get("cam") if get_parent() else null; var turn := eye.global_rotation.y if eye and eye.is_inside_tree() else 0.0
	if absf(angle_difference(turn, climbs_yaw)) < 0.03 and climbs_yaw < 90.0: return
	climbs_yaw = turn; var n := 0; for v in climbs: n += climbs[v]
	if steps.multimesh.instance_count != n: steps.multimesh.instance_count = n
	n = 0; var b := Basis(Vector3.UP, turn)
	for v in climbs: for k in climbs[v]: steps.multimesh.set_instance_custom_data(n, Color(0, 0, 0, 0)); steps.multimesh.set_instance_transform(n, Transform3D(b, top(v) + Vector3(0, 0.125, 0) + b * Vector3(0, 0, ((climbs[v] - 1) / 2.0 - k) * 0.27))); n += 1
func point(v: Vector2i, c: Color) -> void:
	dress(get_parent().get("ghost"), not bad(c), false); on = [v]; clasp(v, Color(1.0, 0.84, 0.40, 1) if bad(c) and v == fresh else c)
static func bad(c: Color) -> bool: return c.r > 0.9 and c.g < 0.5          # the game rings a refused hexagon in red
func clasp(v: Vector2i, c: Color) -> void:
	if hover_at != v or Engine.get_process_frames() - seen > 3: born = 0.0
	var rock: bool = not bad(c) and board.w.skin(v) >= 3; var bare: bool = minf(c.r, minf(c.g, c.b)) > 0.99; if bare: c.a = 0.86 if rock else 0.85          # white: the empty hand
	elif rock: c = Color(0.55, 0.93, 1.0, c.a)
	hover.visible = true; hover_at = v; hover.position = top(v) + Vector3(0, 0.11, 0); hover.set_instance_shader_parameter(&"ground", float(lie(v)))
	if c != hover_c or not hover.mesh: hover_c = c; hover.mesh = thin(c, rock) if bare else ring(c, rock)
## The same ring on several hexagons at once, {cell: colour}: the ground of a big tower. {} takes every ring away.
var more: Array[MeshInstance3D] = []
func points(cells: Dictionary) -> void:
	for m in more: m.visible = false
	on = cells.keys()
	if cells.is_empty(): hover.visible = false; return
	var i := 0; var was := hover_at; var up := Engine.get_process_frames() - seen <= 3; var age := born; dress(get_parent().get("ghost"), not cells.values().any(bad), cells.size() > 1)
	for v: Vector2i in cells:
		clasp(v, Color(1.0, 0.84, 0.40, 1) if bad(cells[v]) and cells.has(fresh) else cells[v]); if up and cells.has(was): born = age          # still the same ground: the clasp does not close again
		if i == cells.size() - 1: break          # the last one is the ring itself, the others are copies of it
		if more.size() <= i: var n := hover.duplicate() as MeshInstance3D; add_child(n); more.append(n)
		more[i].mesh = hover.mesh; more[i].position = hover.position; more[i].set_instance_shader_parameter(&"ground", float(lie(v))); more[i].visible = true; i += 1
func dress(n: Node3D, ok: bool, wide: bool) -> void:
	## the preview of a building keeps its own colours, so one sees which it is and where its front lies: a third of blue-white and a bright edge, or pale grey-red where it may not stand
	if not n or not n.visible: return
	if n != dressed:
		dressed = n; gowns = []; var known := {}
		for i: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for k in i.mesh.get_surface_count():
				var was := i.mesh.surface_get_material(k)
				if not known.has(was):
					var m := ShaderMaterial.new(); m.shader = SEEN; m.render_priority = 5; gowns.append(m); var s := was as StandardMaterial3D; var lit := was as ShaderMaterial
					var deep := ShaderMaterial.new(); deep.shader = DEEP; deep.render_priority = 4; deep.next_pass = m; known[was] = deep          # first how near each part is, then its colour: no insides through the walls
					if lit and lit.get_shader_parameter("glow") != null: m.set_shader_parameter("own", Color(lit.get_shader_parameter("glow"), 1.0))          # windows
					if s and not s.vertex_color_use_as_albedo: m.set_shader_parameter("own", Color(s.albedo_color, 1.0))
				i.set_surface_override_material(k, known[was])
	for m in gowns: m.set_shader_parameter("ok", 1.0 if ok else 0.0); m.set_shader_parameter("faint", 0.98 if wide and not ok else 1.0)          # a big one that does not fit gives way to its red hexagons
## A tower that would reach no road from here: its preview turns pale gold.
func pale(on: bool) -> void: for m in gowns: m.set_shader_parameter("idle", float(on))
func _process(dt: float) -> void:
	born += dt / maxf(Engine.time_scale, 0.01); var k0 := 1.0 + 0.07 * exp(-born * 16.0); hover.scale = Vector3(k0, 1, k0)      # it closes on the hexagon like a clasp
	for m in more: m.scale = hover.scale
	if climbs: stand_steps()
	if beam.visible: var t := fmod(Time.get_ticks_msec() / 1000.0, 1.1) / 1.1; beam.position = beam_at + beam_way * 0.20 * smoothstep(0.0, 0.55, t) * (1.0 - smoothstep(0.7, 1.0, t))          # it nudges forward, again and again
	if hover.visible: seen = Engine.get_process_frames()
	if not Ways.arrows: arrows.visible = false; return          # (the land shows it: Ways)
	arrows.visible = true; var show := range(routes.size()).filter(func(j): return only.is_empty() and routes[j].size() < 4 or routes[j][0] in only)
	var one: bool = tint != null and not only.is_empty() and not show.is_empty(); if one: show.append(-1)          # -1: all in one colour
	if show and not plans.has(show): plans[show] = plan(show)
	var many: int = plans[show].hues if show else 1
	# few and large: one a hexagon where a road runs alone; where roads share the ground their colours take turns. Seen from far away they are larger still and stand further apart
	var eye := clampf(far() * 0.873, 0.9, 1.7) * 1.55; var gap := (1.44 if many < 2 else 1.02 * many) * (1.0 if eye < 1.78 else (1.2 if eye < 2.3 else 1.4)); dist = fmod(dist + dt / maxf(Engine.time_scale, 0.01) * 0.9, gap)
	if show.is_empty():
		if arrows.multimesh.visible_instance_count: arrows.multimesh.visible_instance_count = 0
		return
	var crowd: Dictionary = plans[show].crowd; var lies: Dictionary = plans[show].lies; var o := 0; var b := nums; var room := b.size(); look_through(get_viewport().get_camera_3d()); var tight := gap / maxf(1.0, roundf(gap / (0.84 * eye)))          # where a road runs alone its arrows close up
	for a: Array in plans[show].rows:
		var j: int = a[0]; var r: Array = routes[j]; var full: float = (r[0].size() - 1.6) * 1.732; var c := Color(tint if one else hue(r[1]), 1.0); var p: Array[Vector2i] = r[0]; var end := p.size() - 1
		for run: Array in a[2]:
			var from := maxf(run[0], 0.9); var till := minf(run[1], full); var first := from + fposmod(dist + gap * a[1] / many - run[2] - from, gap) - gap; var k := -1
			while true:
				k += 1; var at := first + tight * k
				if at >= till: break
				if at < from: continue
				var t := at / STEP; var w := int(t); var v := p[mini((w + LEG / 2) / LEG, end)]; var there: Variant = inside.get(v); if there == null: there = sees(v, lies[v])
				if not there or crowd[v] > 1 and absf(fposmod(at - first + 0.01, gap) - 0.01) >= 0.02: continue          # outside the picture; or one of those between the others, where that room is for the other colours
				var q := spot(j, w); var here: Transform3D = q[0][(w + LEG / 2) % LEG]; var ahead: Transform3D = spot(j, w + 1)[0][(w + 1 + LEG / 2) % LEG]
				var big := eye * (1.0 if q[1] else 1.28) * (slim if one else 1.0); var x := here.basis.x * big; var y := here.basis.y; var z := here.basis.z * big; var m := here.origin.lerp(ahead.origin, t - w)          # over grass and water they are larger, with a darker edge
				if o >= room: room += 64 * ARROW; b.resize(room)
				b[o] = x.x; b[o + 1] = y.x; b[o + 2] = z.x; b[o + 3] = m.x; b[o + 4] = x.y; b[o + 5] = y.y; b[o + 6] = z.y; b[o + 7] = m.y; b[o + 8] = x.z; b[o + 9] = y.z; b[o + 10] = z.z; b[o + 11] = m.z
				b[o + 12] = c.r; b[o + 13] = c.g; b[o + 14] = c.b; b[o + 15] = r[1].a * clampf(minf(at - 0.9, full - at) * 1.2, 0, 1); b[o + 16] = 0.0 if q[1] else 1.0; o += ARROW
	var mm := arrows.multimesh; if mm.instance_count != room / ARROW: mm.instance_count = room / ARROW
	if o: mm.buffer = b
	if mm.visible_instance_count != o / ARROW: mm.visible_instance_count = o / ARROW
	if arrows.custom_aabb != plans[show].box: arrows.custom_aabb = plans[show].box
## The numbers of all arrows, handed over in one piece as those of the bars are (Game.draw_bars): three rows of its place and turn, its colour, how wild the ground is. There is room for more of them than are drawn.
const ARROW := 20
var nums := PackedFloat32Array()
## Which hexagons lie in the picture: asked once for each, and again only when the camera has moved.
const MARGIN := 5.0
var inside := {}
var eye_was := []
var into := Transform3D()
var wide := Vector2.ZERO
func look_through(eye: Camera3D) -> void:
	var now := [eye.global_transform, eye.fov, get_viewport().get_visible_rect().size] if eye else []; if now == eye_was: return
	eye_was = now; inside.clear(); if eye: into = eye.global_transform.affine_inverse(); var up := tan(deg_to_rad(eye.fov) * 0.5); wide = Vector2(up * maxf(get_viewport().get_visible_rect().size.aspect(), 1.0), up)
func sees(v: Vector2i, lies: Vector3) -> bool:
	var q := into * lies; var yes: bool = eye_was.is_empty() or absf(q.x) < MARGIN - q.z * wide.x and absf(q.y) < MARGIN - q.z * wide.y; inside[v] = yes; return yes
## What is drawn of these routes: a road that several enemies of one colour walk is drawn once, so where it parts both ways have arrows and where it joins again there is one row. crowd: how many colours share a hexagon; rows: [route, which colour, its stretches [from, to, count ahead]]; lies: where each of their hexagons is; box: the room all of it takes.
func plan(show: Array) -> Dictionary:
	if slips.is_empty(): share()
	var hues := []; var crowd := {}; var rows := []; var drawn := {}; var lies := {}; var box := AABB(board.w.pos(routes[show[0]][0][0]), Vector3.ZERO)
	for j: int in show:
		if j < 0: continue
		var c := hue(routes[j][1]) if show[-1] >= 0 else Color.WHITE; if not c in hues: hues.append(c); drawn[c] = {}
		var p: Array = routes[j][0]; var slip: PackedFloat32Array = slips[j]; var seen_: Dictionary = drawn[c]; var mine := []; var gone := true
		for i in p.size():
			if not lies.has(p[i]): lies[p[i]] = board.w.pos(p[i]); box = box.expand(lies[p[i]])
			if seen_.has(p[i]): gone = true; continue
			seen_[p[i]] = true; crowd[p[i]] = crowd.get(p[i], 0) + 1
			if gone or absf(mine[-1][2] - slip[i]) > 0.01: mine.append([(i - 0.5) * 1.732, (i + 0.5) * 1.732, slip[i]])
			else: mine[-1][1] = (i + 0.5) * 1.732
			gone = false
		if mine: rows.append([j, hues.find(c), mine])
	return {"hues": hues.size(), "crowd": crowd, "rows": rows, "lies": lies, "box": box.grow(1.5)}
func share() -> void:
	var count := {}          # hexagon -> how far along its road the first route that runs through it is there
	for r in routes:
		var p: Array = r[0]; var slip := PackedFloat32Array(); slip.resize(p.size()); var last := 0.0
		for i in p.size(): if count.has(p[i]): last = count[p[i]] - i * 1.732; break          # alone it keeps the count of the stretch it left, or of the one it will join
		for i in p.size():
			if count.has(p[i]): last = count[p[i]] - i * 1.732
			slip[i] = last
		for i in p.size(): if not count.has(p[i]): count[p[i]] = slip[i] + i * 1.732
		slips.append(slip)
func spot(j: int, n: int) -> Array:
	## step n of route j lies on one of its hexagons: [the LEG places and turns on it, whether it is paved, the cell]
	while lines.size() <= j: lines.append({})
	var known: Dictionary = lines[j]; var p: Array[Vector2i] = routes[j][0]; var i := clampi((n + LEG / 2) / LEG, 0, p.size() - 1)
	if not known.has(i): known[i] = [leg(p, i), board.on_road(p[i]), p[i]]
	return known[i]
func leg(p: Array[Vector2i], i: int) -> Array:
	## the way over one hexagon of a road. Kept for good: it only depends on the hexagon, its two neighbours on the road, their heights and what lies round them
	var last := p.size() - 1; var key := [p[i - 1] if i > 0 else null, p[i], p[i + 1] if i < last else null, high(p, maxi(i - 1, 0)), high(p, i), high(p, mini(i + 1, last)), board.brow(p[maxi(i - 1, 0)]), board.brow(p[i]), board.brow(p[mini(i + 1, last)])]
	if legs.has(key): return legs[key]
	if legs.size() > 3000: legs.clear()
	var out: Array[Transform3D] = []
	var y := Tread.rows(board, p, i).slice(Tread.ROW, 2 * Tread.ROW); var at := []; for m in LEG + 1: at.append(board.w.along(p, i, m / float(LEG)))
	if y.is_empty(): for q in at: y.append(q[0].y)          # (else over the brows and banks of the land)
	for m in LEG: var q: Array = at[m]; out.append(Transform3D(Basis(Vector3.UP, Hex.yaw(q[1])) * Basis(Vector3.RIGHT, clampf(atan2(y[m + 1] - y[m], STEP), -1.1, 1.1)), Vector3(q[0].x, y[m] + 0.11, q[0].z)))
	legs[key] = out; return out
func walked(p: Array[Vector2i]) -> void: for i in p.size(): leg(p, i)          ## the game may have a road looked up before it shows it
func high(p: Array[Vector2i], i: int) -> int: return board.w.level_on(p, i)          # where a road can run under a bridge the land knows how high it is there
