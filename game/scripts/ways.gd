class_name Ways
extends Node3D
## How they come tonight, told by the land itself and not by paint on it: dust runs along the stone road towards the castle, bare clawed feet leave their prints where somebody climbs beside it, cold wisps where somebody floats, threads of current run along the river, and flyers have their wind in the air. By day, while one builds, instead of the arrows (Marks, Flight, Swim), which stand there again with the setting "Path arrows".
## One mesh, a narrow ribbon along every way, drawn with one call and once more for what a hill hides. It is laid when the ways change, a little in every frame, and then never touched: everything that moves is reckoned in ways.gdshader.
const PACE := 1.7320508          ## from one hexagon to the next
const WHILE := 800               ## so many microseconds of a frame the laying may take (all of it: 15 to 20 ms; the arrows took 1700 in every frame),
const FIRST := 2500              ## and so many while nothing lies there yet
enum { DUST, FEET, WISPS, WAKE, WIND }
static var arrows := false       ## the setting
var g: Node3D
var sheet := MeshInstance3D.new()
var paint := ShaderMaterial.new()
var under := ShaderMaterial.new()
var whose := []                  ## the ways that lie there, each has its bit
var open := 0                    ## the bits of those that show while nobody is pointed at
var pointed: Array = [null, 0]
var strips := {}                 ## the ribbon over one hexagon, kept: it depends on its two neighbours and their heights alone (as Marks.legs)

func setup(game: Node3D) -> void:
	g = game; name = "Ways"; paint.shader = load("res://shaders/ways.gdshader"); paint.render_priority = 2; var u := Shader.new(); u.code = paint.shader.code.replace("depth_draw_never;", "depth_draw_never, depth_test_inverted;")
	under.shader = u; under.render_priority = 2; under.set_shader_parameter("through", 0.20); paint.next_pass = under; sheet.material_override = paint; sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; sheet.visible = false; add_child(sheet)
func _process(_dt: float) -> void:
	var m: Marks = g.marks; var by_day: bool = not arrows and g.state == g.BUILD and m.visible and not m.routes.is_empty()
	if by_day and not at_home(): drop(); by_day = false
	if by_day: look_round(); if step < todo.size(): lay()
	var there: bool = by_day and lies != null and lies == g.w; if sheet.visible != there: sheet.visible = there          # (another land: not before its own ways lie there)
	if not there: return
	if not is_same(pointed[0], m.only) or pointed[1] != m.only.size(): point(m.only)
	tell("eye", clampf(m.far() * 0.873, 0.9, 1.7) * 1.10); tell("night", snappedf(m.dusk(), 0.02))
var told := {}
func tell(k: String, v: Variant) -> void: if told.get(k) != v: told[k] = v; paint.set_shader_parameter(k, v); under.set_shader_parameter(k, v)
## While somebody is pointed at only his ways show, and stronger.
func point(l: Array) -> void:
	pointed = [l, l.size()]; var bits := 0; for i in whose.size(): if whose[i] in l: bits |= bit(i)
	tell("only", bits if l else open); tell("strong", 1.0 if bits else 0.0)
static func bit(i: int) -> int: return 1 << (i % 23)          # (as many as a number of the card holds exactly)

# ------------------------------------------------------------------ is it still true?
var seen := []                   ## what was there when somebody looked last,
var known := []                  ## and for what the ways were laid
var cells := []                  ## the hexagons they run over
var lies: World                  ## the land they lie on
## Do the routes belong to the land that stands there? When another one takes its place the old routes are still there until somebody asks for the new ones (Game.show_routes), and it has none of their hexagons.
func at_home() -> bool: var m: Marks = g.marks; return m.laid.size() > 0 and is_same(m.laid[0], g.w) and is_same(g.board.w, g.w)
## What was under way is worth nothing any more: with the next routes it begins anew.
func drop() -> void: todo = []; step = 0; seen = []; known = []
## Most of what changes while one builds changes no way: a look at the things themselves tells.
func look_round() -> void:
	var m: Marks = g.marks; if seen and is_same(seen[0], m.laid) and seen[1] == g.w.age and is_same(seen[2], g.flight.lines) and is_same(seen[3], g.swim.lines): return
	seen = [m.laid, g.w.age, g.flight.lines, g.swim.lines]; var now := [m.routes, g.flight.lines, g.swim.lines, g.w.occ.size()]
	if known and known[0] == now and is_same(known[1], g.w) and is_same(known[2], g.board.ways) and known[3] == heights(): return
	begin(); known = [now, g.w, g.board.ways, heights()]
func heights() -> int: var w: World = g.w; return hash(cells.map(func(v): return w.h.get(v, 0) << 21 | g.board.brow(v)))          # (and what lies round them: the ribbon goes over their brows)

# ------------------------------------------------------------------ laying it
var todo := []                   ## what is still to be laid: a route, one ribbon, a hexagon of wind
var step := 0
var ways := []
var shown := 0
var at := PackedVector3Array()
var side := PackedVector3Array()
var uv := PackedVector2Array()
var own := PackedColorArray()
var free := PackedVector2Array()          ## x: 0 = right over a tower, 1 = nothing there
var pieces := {}                 ## a stretch that several share is laid once and belongs to all of them
var grounds := {}                ## hexagon -> what is seen there, one bit each
func begin() -> void:
	var m: Marks = g.marks; if m.slips.is_empty(): m.share()
	at.clear(); side.clear(); uv.clear(); own.clear(); free.clear(); pieces = {}; grounds = {}; todo = []; step = 0; ways = []; shown = 0; var on := {}
	for j in m.routes.size(): todo.append(sort_out.bind(m.routes[j], one_more(m.routes[j][0], m.routes[j].size() < 4), m.slips[j])); for v: Vector2i in m.routes[j][0]: on[v] = true
	for q: Array in g.swim.lines: var mine := one_more(q[0]); for i in int(q[1]): on[q[0][i]] = true; todo.append(wake.bind(q[0], i, mine, (1 if i == 0 else 0) | (2 if i == q[1] - 1 else 0)))
	for p: Array[Vector2i] in g.flight.lines: var mine := one_more(p); for i in p.size() - 1: todo.append(wind.bind(p, i, mine))
	todo.append(done); cells = on.keys()
func one_more(p: Array[Vector2i], shows := true) -> int: var b := bit(ways.size()); ways.append(p); shown |= b if shows else 0; return b
func lay() -> void:
	var until := Time.get_ticks_usec() + (WHILE if lies == g.w else FIRST)
	while step < todo.size(): var f: Callable = todo[step]; step += 1; f.call(); if Time.get_ticks_usec() >= until: return
## All of it at once (pictures, tests).
func finish() -> void:
	if not at_home(): drop(); return
	look_round(); while step < todo.size(): var f: Callable = todo[step]; step += 1; f.call()
## Which stretches of a route are still to be laid, [how far along, whose, where it ends, what is seen there, path, step]. They are laid when all routes are sorted: only then one knows who shares them.
func sort_out(r: Array, mine: int, slip: PackedFloat32Array) -> void:
	var p: Array[Vector2i] = r[0]; var wild: int = WISPS if r[1].is_equal_approx(Color(Color("5cffb0"), r[1].a)) else FEET; var was := []; var next := []
	for i in p.size() - 1:
		var a := p[i]; var b := p[i + 1]; var what: int = DUST if g.board.on_road(a) or g.w.land.under.has(a) else wild; var key: int = ((((a.x + 512) << 10 | (a.y + 512)) << 10 | (b.x + 512)) << 10 | (b.y + 512)) << 3 | what
		grounds[a] = grounds.get(a, 0) | 1 << what; var shared: bool = pieces.has(key)
		if was and (shared or was[3] != what): was[2] |= 2          # from here on it is one road with another, or other ground
		if shared: pieces[key][1] |= mine; was = []; continue
		was = [slip[i] + i * PACE, mine, 0 if was and was[3] == what else 1, what, p, i]; pieces[key] = was; next.append(stretch.bind(was))
	if was: was[2] |= 2
	todo.pop_back(); todo.append_array(next); todo.append(done)
func stretch(q: Array) -> void:
	var both: int = grounds[q[4][q[5]]]; var lane := 0 if both & 6 != 6 or q[3] == DUST else 1 if q[3] == FEET else 2; ribbon(strip(q[4], q[5]), Color(q[0], q[1], q[3] + 10 * lane, q[2]))          # (feet and wisps on the same ground: side by side)
func wake(p: Array[Vector2i], i: int, mine: int, ends: int) -> void: ribbon(strip(p, i, 0.12), Color(i * PACE, mine, WAKE, ends))
func done() -> void:
	var mesh := ArrayMesh.new(); whose = ways; open = shown; lies = g.w; pointed = [null, 0]
	if at: var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = at; a[Mesh.ARRAY_NORMAL] = side; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = free; a[Mesh.ARRAY_CUSTOM0] = own.to_byte_array().to_float32_array(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	sheet.mesh = mesh; sheet.extra_cull_margin = 2.0; pieces = {}; grounds = {}
## One speck of each kind, for the title (Warm): the card meets the ribbon there and not on the first morning.
func rehearse() -> MeshInstance3D:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedVector2Array(); var f := PackedVector2Array(); var c := PackedColorArray()
	for k in WIND + 1: for q in 4: v.append(Vector3(0, 0, 0.002 * (q / 2))); n.append(Vector3.RIGHT); t.append(Vector2(0.5 + q / 2, 0.002 * (q % 2))); f.append(Vector2.ONE); c.append(Color(0.0, 1.0, k, 0.0))
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = t; a[Mesh.ARRAY_TEX_UV2] = f; a[Mesh.ARRAY_CUSTOM0] = c.to_byte_array().to_float32_array()
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	var s := MeshInstance3D.new(); s.mesh = m; s.material_override = paint; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return s
## One piece of ribbon behind the other in a single strip; between two of them it folds to nothing.
func ribbon(s: Array, of: Color, clear := PackedVector2Array()) -> void:
	at.append_array(s[0]); side.append_array(s[1]); uv.append_array(s[2]); var c := PackedColorArray(); c.resize(s[0].size()); c.fill(of); own.append_array(c); if clear.is_empty(): clear.resize(s[0].size()); clear.fill(Vector2.ONE)
	free.append_array(clear)
## The ribbon over one hexagon of a way on the ground, at every step where the arrows know their place (Marks.leg). high: so much higher than they.
func strip(p: Array[Vector2i], i: int, high := 0.0) -> Array:
	var m: Marks = g.marks; var here := m.leg(p, i); var next := m.leg(p, i + 1) if i + 1 < p.size() else here; var y := Tread.rows(g.board, p, i) if high == 0.0 else Tread.NONE; var key := [here[0], here[here.size() / 2], here[-1], next[0], high, y]; if strips.has(key): return strips[key]
	if strips.size() > 3000: strips.clear()
	var a := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedVector2Array(); var l := here.size()
	for k in l + 1:
		var x: Transform3D = here[k] if k < l else next[0]; var o := x.origin + Vector3(0, high, 0); var z := x.basis.x; z.y = 0.0; z = z.normalized()
		if y: z.y = (y[2 * Tread.ROW + k] - y[k]) / (2.0 * Tread.OUT); z = z.normalized()          # near a brow the ribbon leans to the side as the ground does
		for q in [-1.0, 1.0]: a.append(o); n.append(z); t.append(Vector2(k * PACE / l, q))
	strips[key] = _closed(a, n, t); return strips[key]
static func _closed(a: PackedVector3Array, n: PackedVector3Array, t: PackedVector2Array) -> Array:
	a.insert(0, a[0]); n.insert(0, n[0]); t.insert(0, t[0]); a.append(a[-1]); n.append(n[-1]); t.append(t[-1]); return [a, n, t]
## A flyer's way: one straight line at the height he flies, a piece for every hexagon he passes.
func wind(p: Array[Vector2i], i: int, mine: int) -> void:
	var d := (Hex.centre(p[-1]) - Hex.centre(p[0])).normalized(); var x := Vector3(-d.y, 0, d.x); var v := PackedVector3Array(); var n := PackedVector3Array(); var t := PackedVector2Array(); var c := PackedVector2Array()
	for k in 4: var u := k / 3.0; var o := Flight.at(g, p, i, 0.5 + u, 0.0) + Vector3(0, 0.75, 0); var clear := Vector2(roomy(o), 0); for q in [-1.0, 1.0]: v.append(o); n.append(x); t.append(Vector2(u * PACE, q)); c.append(clear)
	c.insert(0, c[0]); c.append(c[-1]); ribbon(_closed(v, n, t), Color(i * PACE, mine, WIND, (1 if i == 0 else 0) | (2 if i == p.size() - 2 else 0)), c)
## The wind covers no tower: 0 over one, 1 where none stands near.
func roomy(o: Vector3) -> float:
	var v := Hex.at(o.x, o.z); var occ: Dictionary = g.w.occ; if occ.has(v): return 0.0
	var near := 0; for d in 6: near += int(occ.has(Hex.next(v, d)))
	return 1.0 if near == 0 else 0.45 if near < 3 else 0.2
