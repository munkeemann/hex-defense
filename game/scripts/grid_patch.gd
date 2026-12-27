class_name GridPatch
extends MultiMeshInstance3D
## The land has no lines on it. Only while something is to be placed the hexagons round the hand show, as thin pale lines that fade out with the distance; where it cannot stand there are none, and where the ground is free but not for this they are fainter.
## One mesh, one call. The hexagons are laid when the hand comes to another one; between that only the point round which they fade glides along (shaders/grid_patch.gdshader).
const FAR := 4                   ## so many hexagons round the one under the hand: further than one sees them, so none ever pops up
const WHILE := 500               ## so many microseconds of a frame the asking may take where it can stand
const FAINT := 0.22
var marks: Marks
var g: Node
var paint := ShaderMaterial.new()
var near: Array[Vector2i] = []   ## the hexagons that show, nearest first
var laid := []                   ## for what they were laid
var focus := Vector2.INF
var strength := 0.0
var room := {}                   ## hexagon -> how good it is (rate)
var fits := {}                   ## first hexagon of the tower -> can it stand there
var asked := []                  ## for what all that was found out,
var before := {}                 ## and what was true just before: it shows until the new answer is there
var open := 0                    ## so many of the nearest have their answer

func setup(m: Marks) -> void:
	marks = m; g = m.get_parent(); paint.shader = load("res://shaders/grid_patch.gdshader"); paint.render_priority = 1; material_override = paint; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; visible = false
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = tile(); mm.instance_count = 1 + 3 * FAR * (FAR + 1); multimesh = mm
static func tile() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var w := Color.WHITE
	for i in 6: for q in [[0.50, 0.68], [0.68, 0.84], [0.84, 1.0]]: Marks.band(st, Marks.corner(i), Marks.corner(i + 1), q[0], q[1], w, w, Vector3.ZERO, 5)
	return st.commit()
func _process(dt: float) -> void:
	var tool: String = g.tool if g and g.get("tool") != null else ""; var up: bool = tool != "" and not marks.on.is_empty() and marks.hover.visible
	if not up and strength <= 0.0: return
	dt /= maxf(Engine.time_scale, 0.01)
	if up:
		var on: Array = marks.on; var c := Vector2.ZERO; for v: Vector2i in on: c += Hex.centre(v)
		c /= on.size(); var hand: Vector2 = g.at_mouse; if hand.distance_squared_to(c) > 2.6: hand = c          # (the hand on a building, or nobody's)
		if strength <= 0.0 or not focus.is_finite(): focus = hand; before = {}
		focus = focus.lerp(hand, 1.0 - exp(-dt * 16.0)); look(tool, on, c)
	var to := 1.0 if up and open >= mini(near.size(), 37) else strength if up else 0.0
	strength = move_toward(strength, to, dt * (7.0 if to > strength else 9.0)); visible = strength > 0.0
	paint.set_shader_parameter("focus", focus); paint.set_shader_parameter("strength", strength); paint.set_shader_parameter("night", marks.dusk())
	if strength <= 0.0: asked = []; laid = []; room = {}; fits = {}; says_ = {}; before = {}
## What lies round the hand now, and how good it is.
func look(tool: String, on: Array, c: Vector2) -> void:
	var w: World = marks.board.w; var now := [tool, g.side, w.age, w.occ.size(), g.day]
	if now != asked:
		if asked and asked[0] == tool: before = room if before.is_empty() else before.merged(room, true)
		else: before = {}
		asked = now; room = {}; fits = {}; says_ = {}; open = 0; laid = []
	var v := Hex.at(c.x, c.y); var here := [v, on, marks.board.drawn, marks.board.lift.is_empty()]
	if here != laid.slice(0, 4):
		if laid.is_empty() or laid[0] != v or near.is_empty(): near.clear(); for q: Array in Hex.near(v.x & 1, FAR): near.append(v + q[1])
		laid = here; open = 0
	elif open >= near.size() and marks.board.lift.is_empty(): return
	late = Time.get_ticks_usec() + WHILE
	while open < near.size():
		var u := near[open]
		if not room.has(u):
			var good := rate(tool, u); if good < 0.0: break          # the time of this frame is over
			room[u] = good
		open += 1
	if open >= near.size() or laid.size() < 5: lay(on); if laid.size() < 5: laid.append(true)          # (at once with what is known, and when all of it is)
var late := 0
func lay(on: Array) -> void:
	var b := marks.board; var mm := multimesh
	for i in near.size():
		var u := near[i]; var good: float = room.get(u, before.get(u, 0.0)) if not u in on else 0.0          # those under the tower glow already
		if good > 0.0: mm.set_instance_transform(i, Transform3D(Basis(), marks.top(u) + Vector3(0, 0.06, 0)))
		mm.set_instance_custom_data(i, marks.tag(u, good, float(b.w.skin(u) in [5, 7])) if good > 0.0 else Color(0, 0, 0, 0))
	var c := b.over(near[0]); custom_aabb = AABB(c - Vector3(9, 9, 9), Vector3(18, 18, 18))
## 1: what is in the hand can stand so that it covers this hexagon, turned as it is now; FAINT: free ground, but too steep or too uneven for it; 0: nobody builds here; -1: not yet, there is no time left in this frame.
func rate(tool: String, v: Vector2i) -> float:
	var w: World = marks.board.w; if not w.h.has(v): return 0.0
	if Time.get_ticks_usec() > late: return -1.0
	if tool in ["raise", "lower"]: return float(g.why_not_dig(tool, v) == "")
	var says := ground(tool, v); if not Data.TOWERS.has(tool): return float(says == "")
	if says == "":
		var a := Hex.axial(v)
		for s: Vector2i in Hex.SHAPES[Data.shape(tool)].cells:
			if stands(tool, Hex.unaxial(a - Hex.spin(s, g.side))): return 1.0
			if Time.get_ticks_usec() > late: return -1.0
	return FAINT if says in ["", World.STEEP] else 0.0
func ground(id: String, v: Vector2i) -> String:
	if not says_.has(v): says_[v] = marks.board.w.why_here(id, v)
	return says_[v]
var says_ := {}
## As Game.why_not (World.misfits: free ground, all on one level), without what it costs and who may build it.
func stands(id: String, v: Vector2i) -> bool:
	if fits.has(v): return fits[v]
	var w: World = marks.board.w; var on := Hex.stand(Data.shape(id), v, g.side); var yes := true
	for u in on: if ground(id, u) != "" or w.h[u] != w.h[on[0]]: yes = false; break
	if yes:
		var d: Dictionary = Data.TOWERS[id]; if d.has("base"): yes = not on.any(func(u): return w.stones.has(u))
		if yes and d.kind == "pour": yes = not Tower.cells_for(w, id, on, g.side, 1).is_empty()
		if yes and d.kind == "summon": yes = Drill.fits(g, id, on, g.side)
	fits[v] = yes; return yes
