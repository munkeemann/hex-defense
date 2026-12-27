class_name LandBlock
extends Board
## A piece of land by itself, cut out of the valley like a slice of cake: the board's own ground, water, trees and landmarks, with earth hanging below its edge.
## It is laid at its true place (its cells keep their numbers) and then carried anywhere as one node, turned and made smaller. The ground and water shaders ask the world where
## they are, so each gets a copy that asks for the true place instead (homed). Nothing in board.gd, high.gd, scenery.gd or the shaders had to change for that.
## A thread works out all of it (think), the main thread only hands small finished lists to the graphics card.
##     var b := LandBlock.new(); add_child(b); b.plan(piece, roads)      then b.work() once a frame until it says true; b.middle is the point it hangs by
##     b.assemble(way)      from then on, with b.tick(dt) every frame, it puts itself together hexagon by hexagon. Whoever does not ask for that gets it whole.
var rim := {}                            ## the cells round it -> how deep the sides are seen: 0, or the river's bed
var deep := {}                           ## and how far down the earth below hangs, in levels
var middle := Vector3.ZERO               ## the middle of its floor, in its own true coordinates
var wide := 1.0                          ## how far it reaches from there
var tall := 1.0                          ## how high it is on a screen that looks down on it as the choice does
var jobs: Array[Callable] = []           ## what is still to be laid
var mats_: Array[ShaderMaterial] = []    ## all that ask where they are
var marks_: LandMarks
var task := -1
var gates_: Array[Node3D] = []
var still := false                       ## pictures: the wind stands
var wet := {}                            ## high water: lakes, and brooks with their fords -> its level
var ribbon: MeshInstance3D               ## the road once more, wider: seen while the block is small
var lining_: MeshInstance3D              ## the dark earth behind the hanging walls
var facing := 0.0                        ## how it is turned while it only hangs there: so that its treasure looks at the player
var bare := false                        ## landmarks (wonders.gd) bring the slabs of the fords themselves
var lone: Array = []                     ## [milliseconds, which bit]: for the tests
const LAYER := 1 << 17                   ## its own light falls on it (choose.gd)
const ABOVE := 20                        ## its clear parts (water, falls) are drawn after the veil that lies behind it (choose.gd)
const WONDERS := "res://scripts/wonders.gd"        ## the landmarks of the cards, if the game has them already: they come along
static var _homed := {}

static func homed(shader: Shader) -> Shader:
	var k := shader.resource_path
	if not _homed.has(k):
		var c := shader.code; var s := Shader.new()
		while c.contains("#include"):          # the code in the included files asks too
			for f in RegEx.create_from_string("#include \"([^\"]+)\"").search_all(c): var p := f.get_string(1); p = p if p.begins_with("res://") else k.get_base_dir().path_join(p); c = c.replace(f.get_string(0), (load(p) as ShaderInclude).code)
		for w in ["INV_VIEW_MATRIX", "MODEL_MATRIX"]: c = RegEx.create_from_string("(?<![A-Z_])" + w).sub(c, "(to_home * " + w + ")", true)
		c = c.replace("CAMERA_POSITION_WORLD", "(to_home * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz"); var at := c.find(";", c.find("shader_type")) + 1; if c.contains("render_mode"): at = c.find(";", c.find("render_mode")) + 1
		if k.ends_with("tile.gdshader"): c = c.replace("if (up < 0.2) {", "if (up < 0.2 && up > -0.3) {").replace("if (eve > 0.0) { float bank", "if (eve > 0.0 && up > -0.3) { float bank").replace("float beam = low *", "float beam = 0.0 * low *")          # the hanging earth is no wet river bank, and the evening beam of the first valley does not reach here
		s.code = c.insert(at, "\nuniform mat4 to_home = mat4(1.0);\n" + GATHER); s.code = gathering(k.get_file().get_basename(), s.code); _homed[k] = s
	return _homed[k]
# ------------------------------------------------------------------ the land puts itself together
## A wave runs over the block. Where it passes, a hexagon flies in from below, turns into its place and comes up a hair too far; behind it the water runs in, then plants pop up, last come road, stones and gate.
## Everything that is a list for the graphics card does it by itself, each piece asks for its hexagon: the homed shaders know the seconds (gather.w). At 99 all of it is one comparison and the shader is the same, so nothing new is built for it.
const SWEEP := 0.44; const ROLL := 0.07; const FLY := 0.44          ## seconds: the wave from side to side, how uneven it is, one hexagon on its way
const LAID := SWEEP + ROLL + FLY; const WHOLE := 1.36               ## all hexagons lie; all of it stands
const GATHER := """
uniform vec4 gather = vec4(0.0, 0.0, 0.0, 99.0);      // the way of the wave (x, z, as parts of the whole), where it begins, seconds since then
uniform vec3 hub = vec3(0.0);
float g_roll(vec2 p){ return fract(sin(dot(floor(p * 2.0 + 0.5), vec2(12.9898, 78.233))) * 43758.5453); }
vec2 g_cell(vec2 p){ vec3 q = vec3(p.x / 1.5, 0.0, 0.0); q.y = (p.y - p.x * 0.5773503) / 1.7320508; q.z = -q.x - q.y; vec3 r = round(q), d = abs(r - q); if (d.x > d.y && d.x > d.z) r.x = -r.y - r.z; else if (d.y > d.z) r.y = -r.x - r.z; return vec2(1.5 * r.x, 1.7320508 * (r.y + 0.5 * r.x)); }
float g_since(vec2 p){ return gather.w - SWEEP * clamp(dot(p, gather.xy) + gather.z, 0.0, 1.0); }
float g_back(float k, float over){ k -= 1.0; return 1.0 + k * k * ((over + 1.0) * k + over); }
float g_pop(vec2 p, float lag, float dur){ return gather.w > 9.0 ? 1.0 : max(g_back(clamp((g_since(p) - ROLL * g_roll(g_cell(p)) - lag) / dur, 0.0, 1.0), 1.7), 0.0); }
"""
## One hexagon with all its walls, whatever batch they are in, moves as one stiff piece about its own middle.
const TILE := """
	if (gather.w < 9.0) { mat4 g_m = to_home * MODEL_MATRIX; vec2 g_c = g_cell(g_m[3].xz); float g_k = clamp((g_since(g_c) - ROLL * g_roll(g_c)) / FLY, 0.0, 1.0); if (g_k < 1.0) {
		vec2 g_o = g_c - hub.xz; g_o /= max(length(g_o), 4.0); float g_e = pow(1.0 - min(g_k / 0.80, 1.0), 2.4), g_a = 1.25 * g_e, g_x = cos(g_a), g_y = sin(g_a); vec3 g_u = normalize(vec3(g_o.y, 1.1, -g_o.x));
		mat3 g_r = mat3(g_x) + (1.0 - g_x) * outerProduct(g_u, g_u) + g_y * mat3(vec3(0.0, g_u.z, -g_u.y), vec3(-g_u.z, 0.0, g_u.x), vec3(g_u.y, -g_u.x, 0.0)), g_i = inverse(mat3(g_m)); vec3 g_h = vec3(g_c.x, 0.0, g_c.y);
		vec3 g_p = g_r * ((g_m * vec4(VERTEX, 1.0)).xyz - g_h) * smoothstep(0.0, 0.24, g_k) + g_h + vec3(g_o.x * 6.0 * g_e, 10.0 * (g_back(g_k, 1.0) - 1.0), g_o.y * 6.0 * g_e);
		if (INSTANCE_CUSTOM.z > 0.5 && INSTANCE_CUSTOM.w > -0.5 && abs(NORMAL.y) < 0.5) COLOR = vec4(0.50, 0.24, 0.13, 1.0);          // in the air one sees the sides of the columns: warm earth, not the black of a seam
		VERTEX = g_i * (g_p - g_m[3].xyz); NORMAL = normalize(g_i * (g_r * (mat3(g_m) * NORMAL))); } }
"""
static func gathering(k: String, c: String) -> String:
	var pop := {"plant": [0.44, 0.27], "warm": [0.50, 0.30], "monument": [0.52, 0.32], "leaf_fall": [0.70, 0.14], "puff": [0.62, 0.20], "rings": [0.58, 0.20]}
	if k == "tile": c = at_end(c, TILE)
	elif pop.has(k): c = at_end(c, "\n\tVERTEX *= g_pop((to_home * MODEL_MATRIX)[3].xz, %f, %f);\n" % pop[k])
	# water runs in behind the wave, with foam before it
	elif k == "water": c = c.replace("float run_in = 9.0;", "float run_in = 9.0; if (gather.w < 9.0) { run_in = (g_since(p) - 0.42) / SWEEP / length(gather.xy) + (texture(surface, p * 0.13).r - 0.5) * 3.0; if (run_in < 0.0) discard; }")
	elif k == "pool": c = c.replace("float d = -UV2.x,", "float run_in = 9.0; if (gather.w < 9.0) { run_in = (g_since(p) - 0.46) / SWEEP / length(gather.xy) + (texture(surface, p * 0.13).r - 0.5) * 3.0; if (run_in < 0.0) discard; } float d = -UV2.x,").replace("float speed = length(run);", "foam = max(foam, smoothstep(1.7, 0.2, run_in) * 0.9); float speed = length(run);")
	# and pours over the edge and down its falls
	elif k == "brink": c = c.replace("ALPHA = 0.94 *", "ALPHA = 0.94 * (gather.w > 9.0 ? 1.0 : smoothstep(0.0, 0.25, (g_since(wp.xz) - 0.52) / 0.25 - UV.y)) *")
	elif k == "fall": c = c.replace("void fragment(){", "varying vec2 g_at;\nvoid vertex(){ g_at = (to_home * MODEL_MATRIX * vec4(VERTEX, 1.0)).xz; }\nvoid fragment(){").replace("ALPHA = e *", "ALPHA = (gather.w > 9.0 ? 1.0 : smoothstep(0.0, 0.2, (g_since(g_at) - 0.50) / 0.25 - UV2.x)) * e *")
	return RegEx.create_from_string("\\b(SWEEP|ROLL|FLY)\\b").sub(c, "($1)", true).replace("(SWEEP)", "%f" % SWEEP).replace("(ROLL)", "%f" % ROLL).replace("(FLY)", "%f" % FLY)
## Puts more at the end of a shader's vertex().
static func at_end(c: String, more: String) -> String:
	var i := c.find("{", c.find("void vertex()")); var deep_ := 1
	while deep_ > 0: i += 1; deep_ += int(c[i] == "{") - int(c[i] == "}")
	return c.insert(i, more)
var clock := 99.0                        ## seconds since the wave began; 99 = the block stands whole
var wave := Vector4.ZERO                 ## its way and beginning: what the shaders get
var parts: Array = []                    ## what is no list and waits for its ground: [the node, its place, when it comes, how: grow, rise, fade, there]
## way: where the wave runs, as seen in the block's own true coordinates.
func assemble(way: Vector3) -> void:
	clock = WHOLE; hold()          # if it is still at it, it stands at once and begins anew
	var d := Vector2(way.x, way.z).normalized(); var lo := INF; var hi := -INF; for v: Vector2i in bh: var q := Hex.centre(v).dot(d); lo = minf(lo, q); hi = maxf(hi, q)
	d /= maxf(hi - lo, 1.0); wave = Vector4(d.x, d.y, -lo / maxf(hi - lo, 1.0), 0.0); clock = 0.0; parts.clear(); for m in mats_: m.set_shader_parameter("hub", Vector3(middle.x, 0, middle.z))
	var own: Array = things.values() + gates_; for q: Node3D in things.values(): parts.append([q, q.transform, since(q.position) + 0.52, "grow"])
	for q: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		if q == ribbon or own.any(func(o): return o.is_ancestor_of(q) or o == q): continue
		var l: Array = [q.material_override] if q.material_override else range(q.mesh.get_surface_count()).map(func(i): return q.get_active_material(i)) if q is MeshInstance3D else range(q.multimesh.mesh.get_surface_count()).map(func(i): return q.multimesh.mesh.surface_get_material(i))
		if l.all(func(m): return m is ShaderMaterial and m in mats_) and not (q is MeshInstance3D and l[0] == tile_mat): continue          # its shader does it
		if q == lining_: parts.append([q, q.transform, LAID, "there"])
		elif q is MeshInstance3D: parts.append([q, q.transform, LAID - 0.08, "rise"] if l[0] == tile_mat else [q, q.transform, since(q.position) + 0.56, "grow"])
		elif l[0] is ShaderMaterial and l[0].shader.resource_path.ends_with("spray.gdshader"): parts.append([q, q.transform, LAID, "fade"])
		else: parts.append([q, q.transform, LAID - 0.04, "rise"])
	hold()
## When the wave comes by here.
func since(p: Vector3) -> float: return SWEEP * clampf(p.x * wave.x + p.z * wave.y + wave.z, 0.0, 1.0)
func tick(dt: float) -> void: if clock < WHOLE: clock += dt; hold()
func hold() -> void:
	if clock >= WHOLE: clock = 99.0
	var g := Vector4(wave.x, wave.y, wave.z, clock); for m in mats_: m.set_shader_parameter("gather", g)
	for q in parts:
		var k := clampf((clock - q[2]) / 0.28, 0.0, 1.0); if not is_instance_valid(q[0]): continue
		var n: Node3D = q[0]; n.visible = k > 0.0 or q[3] == "there" and clock >= q[2]; if k == 0.0: continue
		match q[3]:
			"grow": n.transform = q[1] if k == 1.0 else q[1] * Transform3D(Basis.from_scale(Vector3.ONE * maxf(back(k), 0.01)), Vector3.ZERO)
			"rise": n.transform = q[1] if k == 1.0 else Transform3D(Basis(), Vector3(0, -1.6 * (1.0 - k) * (1.0 - k), 0)) * q[1]
			"fade": n.transparency = 1.0 - k
	if ribbon: ribbon.material_override.set_shader_parameter("drawn", smoothstep(0.80, 1.16, clock))
	if clock > 9.0: parts.clear()
static func back(k: float) -> float: k -= 1.0; return 1.0 + k * k * (2.7 * k + 1.7)

## Loads and makes them all beforehand, on the thread that works out the cards: the first opening of a session then has nothing to read. The files stay in memory.
static var _kept: Array = []
static var _lock := Mutex.new()
static func warm() -> void:          # the thread of the title and that of the cards may both ask
	_lock.lock()
	if _kept.is_empty(): _warm()
	_lock.unlock()
static func _warm() -> void:
	for s in ["tile", "plant", "water", "brink", "fall", "pool", "rings", "puff", "monument"]: homed(load("res://shaders/%s.gdshader" % s))
	for s in ["land_map", "land_stone", "spray", "veil", "ghost_land", "ghost_road", "ghost_gate", "ghost_seen", "road_band"]: _kept.append(load("res://shaders/%s.gdshader" % s))
	var more := ResourceLoader.exists(WONDERS); if more: for s in ["oak", "leaf_fall", "warm"]: if ResourceLoader.exists("res://shaders/%s.gdshader" % s): homed(load("res://shaders/%s.gdshader" % s))
	for d in ["terrain", "landmarks"] + (["wonders"] if more else []): for f in ResourceLoader.list_directory("res://assets/" + d): if f.trim_suffix(".import").ends_with(".glb"): _kept.append(load("res://assets/%s/%s" % [d, f.trim_suffix(".import")]))
	for s: Shader in _homed.values() + _kept.filter(func(q): return q is Shader): s.get_shader_uniform_list()          # this makes the engine read them now
	plain("6a4a3c", true)
	for f in ResourceLoader.list_directory("res://assets/ui"): if f.begins_with("mini_") or f.begins_with("tag_") or f.begins_with("land_"): _kept.append(load("res://assets/ui/" + f.trim_suffix(".import").trim_suffix(".remap")))
func home_mat(m: ShaderMaterial) -> ShaderMaterial: m.shader = homed(m.shader); m.render_priority += ABOVE; mats_.append(m); return m
## The same for things others have made: their materials are shared with the valley, so the block gets its own.
func home_tree(n: Node) -> void:
	var own := {}; var mine := func(m: Material) -> Material:
		if not m is ShaderMaterial or m in mats_: return m
		if not own.has(m): own[m] = home_mat(m.duplicate())
		return own[m]
	for q: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false):
		q.visibility_range_end = 0.0
		if q.material_override: q.material_override = mine.call(q.material_override)
		elif q is MeshInstance3D and q.mesh: for k in q.mesh.get_surface_count(): var m: Material = q.get_active_material(k); if m is ShaderMaterial: q.set_surface_override_material(k, mine.call(m))
		elif q is MultiMeshInstance3D and q.multimesh and q.multimesh.mesh and q.multimesh.mesh.get_surface_count() == 1 and q.multimesh.mesh.surface_get_material(0) is ShaderMaterial: q.material_override = mine.call(q.multimesh.mesh.surface_get_material(0))          # wheat and golden leaves
## Carries the whole piece: its middle comes to `at`, `size` times as large.
func carry(at: Vector3, size: float, yaw := 0.0) -> void:
	visible = size > 0.004; if not visible: return
	transform = Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * size), Vector3.ZERO); position = at - transform.basis * middle; var back := global_transform.affine_inverse()
	for m in mats_: m.set_shader_parameter("to_home", back)
	var true_ := smoothstep(0.45, 0.9, size); for q in gates_: var k := clampf((clock - 1.08) / (WHOLE - 1.08), 0.0, 1.0); q.visible = k > 0.0; q.scale = Vector3.ONE * lerpf(1.9, 1.0, true_) * maxf(back(k), 0.01)          # small as it is, its gate and its road are drawn larger
	if ribbon: ribbon.visible = true_ < 0.3

func plan(piece_, roads: Array) -> void: jobs = [open_, func(): task = WorkerThreadPool.add_task(think.bind(piece_, roads))]
var made: Array[Node3D] = []             ## finished on the thread, to be hung in
var packs: Array = []                    ## [kind, how many, list for the graphics card]
static var _mesh := {}
static func model(k: String) -> Mesh:
	if not _mesh.has(k): _mesh[k] = form(k)
	return _mesh[k]
func open_() -> void:
	waves.queue_free(); add_child(land); land.setup(self); tile_mat = home_mat(land.material("tile")); plant_mat = home_mat(land.material("plant"))
	if not _mesh.has("#"): _mesh["#"] = null; for m in ["stones", "puff", "king_a", "king_b", "icefall"]: Models.mesh("landmarks", m)          # the thread only looks them up
	marks_ = LandMarks.new()
## On the thread: this node and its board are not looked at by anybody else meanwhile.
func think(piece_, roads: Array) -> void:
	var l: Land = piece_.land; var own := Land.new(); own.castle = Vector2i(-9000, -9000); own.marshal = own.castle; own.gate = own.castle; own.door = own.castle; own.extend(l); own.beyond = {}
	w = World.new(own); var more: GDScript = load(WONDERS) if ResourceLoader.exists(WONDERS) else null; if more: more.claim(w, piece_); bare = true
	bh = w.h.duplicate(); road = roads
	var b := Color(TURF[0]).srgb_to_linear()
	for t in TURF: var c := Color(t).srgb_to_linear(); tints.append(Color(c.r / b.r, c.g / b.g, c.b / b.b))
	noise.seed = 4; noise.frequency = 0.16; outline(); var a := Vector3(INF, INF, INF); var z := -a
	for v: Vector2i in bh: var c := Hex.centre(v); var p := Vector3(c.x, maxi(bh[v], 0) * Hex.LEVEL, c.y); a = a.min(p); z = z.max(p)
	middle = Vector3((a.x + z.x) / 2, a.y, (a.z + z.z) / 2); wide = maxf(z.x - a.x, (z.z - a.z) * 1.25) / 2.0 + 1.0; tall = (z.z - a.z + 2.0) * 0.656 + (z.y - a.y + 3.0) * 0.755
	for v: Vector2i in w.land.tarn: sunk[v] = w.land.tarn_level[v] - 1; wet[v] = w.land.tarn_level[v]
	for v: Vector2i in piece_.extra.get("brook", []): if bh.has(v): wet[v] = bh[v]
	trace(); lay(GROUND, chunks.keys()); lay(PAVING, inner()); lay(NATURE, inner()); brink(); strip(roads + piece_.led)
	var falls := wet or own.falls or own.kings or own.ice; if falls: marks_.start(self); marks_.carve(); made.append(marks_)
	jobs.assign([])
	for k in range(0, packs.size(), 5): jobs.append(func(): for q in packs.slice(k, k + 5): upload(q))
	jobs.append(water); for n in made: jobs.append(func(): add_child(n))
	jobs += [nature, func(): land.changed(true), gates]
	if more: jobs.append(func(): var o: Node3D = more.new(); add_child(o); o.b = self; o.name = "Wonders"; o.take(piece_); home_tree(o))          # no setup(): that would make the models of all cards ready for this one block
	jobs.append(func(): for q: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false): q.layers |= LAYER)
## What the board has listed becomes one list of numbers for each kind of piece: place, colour, and what the shaders want to know.
func flush(_ch: Vector3i, _group: int) -> void:
	for k: String in _lists:
		var l: Array = _lists[k]; var a := PackedFloat32Array(); a.resize(l.size() * 20); var head := k.get_slice("_", 0); var o := 0; var way := 2.6 if head in PAVED else 0.0; var kind: float = 1.0 if head in GRASSY else High.KIND.get(head, 0.0)
		for q: Array in l:
			var tr: Transform3D = q[0]; var x := tr.basis.x; var y := tr.basis.y; var z := tr.basis.z; var p := tr.origin; var c: Color = q[1]
			a[o] = x.x; a[o + 1] = y.x; a[o + 2] = z.x; a[o + 3] = p.x; a[o + 4] = x.y; a[o + 5] = y.y; a[o + 6] = z.y; a[o + 7] = p.y; a[o + 8] = x.z; a[o + 9] = y.z; a[o + 10] = z.z; a[o + 11] = p.z
			a[o + 12] = c.r; a[o + 13] = c.g; a[o + 14] = c.b; a[o + 15] = c.a; a[o + 16] = q[3]; a[o + 17] = way if k == "stairs" or k == "ford_stones" else browed(q[5] if q.size() > 5 else q[2], head); a[o + 18] = q[4]; a[o + 19] = kind; o += 20
		packs.append([k, l.size(), a])
	_lists = {}
func upload(q: Array) -> void:
	var head: String = q[0].get_slice("_", 0); var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = model(q[0]); mm.instance_count = q[1]; mm.buffer = q[2]; mi.multimesh = mm; mi.material_override = plant_mat if head in PLANTS else tile_mat
	if not head in SHADOW: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	elif q[0] == "mass": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(mi); if head == "shore": layers.get_or_add([Vector3i.ZERO, GROUND], {})[q[0]] = mi; who[mm] = PackedInt32Array()          # tells the land map that there is a beach
## Does the next bit of the work; true when all is laid.
func work() -> bool:
	if task >= 0:
		if not WorkerThreadPool.is_task_completed(task): return false
		WorkerThreadPool.wait_for_task_completion(task); task = -1
	if jobs: var a := Time.get_ticks_usec(); jobs.pop_front().call(); lone.append(snappedf((Time.get_ticks_usec() - a) / 1000.0, 0.1))
	return jobs.is_empty() and task < 0
## Takes it away, even while its thread is still at work.
func drop() -> void:
	visible = false; jobs.clear()
	while task >= 0 and not WorkerThreadPool.is_task_completed(task): await get_tree().process_frame
	queue_free()
func _exit_tree() -> void:
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task); task = -1
	if marks_ and not marks_.is_inside_tree() and not marks_ in made: marks_.free()
	for n in made: if is_instance_valid(n) and not n.get_parent(): n.free()
func outline() -> void:
	mist.clear(); outer.clear(); chunks.clear(); rim.clear(); var wet := {}
	for v: Vector2i in bh:
		for d in 6:
			var u := Hex.next(v, d)
			if bh.has(u): continue
			rim[u] = mini(rim.get(u, 0), -4 if bh[v] < 0 else 0); if bh[v] < 0: outer[u] = -4          # the river runs on there, so no shore is drawn along the cut
		(chunks.get_or_add(chunk_of(v), []) as Array).append(v)
	var c := w.land.box.get_center(); var r := w.land.box.size / 2.0
	for v: Vector2i in rim: var q := (Hex.centre(v) - c) / r; deep[v] = 4 + roundi(3.0 * clampf(1.15 - q.length(), 0.0, 1.0)) + turn(v, 77) % 3
func chunk_of(_v: Vector2i) -> Vector3i: return Vector3i.ZERO          # one batch of each kind
func known(v: Vector2i) -> bool: return bh.has(v) or rim.has(v)
func level(v: Vector2i) -> int: return rim[v] if rim.has(v) else super(v)
func soaked(v: Vector2i) -> bool: return bh.has(v) and super(v)
func water() -> void:
	super(); if not water_mi.material_override in mats_: home_mat(water_mi.material_override)
## No grass and no stones of dry land in a brook, and slabs instead of paving where the road wades through it.
func put(kind: String, v: Vector2i, yaw: float, tint := Color.WHITE, y := NAN, push := Vector3.ZERO, with := Vector2i(-99, -99), extra := 0.0, high := 1.0) -> void:
	if not (wet.has(v) and kind.get_slice("_", 0) in ["lip", "foot", "fringe", "green", "straw", "dry", "floor", "moss"]): super(kind, v, yaw, tint, y, push, with, extra, high)
func pave(v: Vector2i, dirs: Array, l: int, plain := false) -> void:
	if not wet.has(v) or plain: super(v, dirs, l, plain); return
	for d in dirs: if bh.get(Hex.next(v, d), -9) == wet[v] + 1: put("stairs", v, Hex.dir_yaw(d), Color.WHITE, wet[v] * Hex.LEVEL)
	if dirs and not bare: put("ford_stones", v, Hex.dir_yaw(dirs[0]), Color.WHITE, wet[v] * Hex.LEVEL + 0.10 - 0.42)
func nature_in(v: Vector2i) -> void: if not wet.has(v): super(v)
## Lakes and brooks that hang together at one level are one sheet of water: [[cells], ...], a lake first if there is one.
func waters() -> Array:
	var left := wet.duplicate(); var o := []
	for v: Vector2i in Array(w.land.tarn) + wet.keys():
		if not left.has(v): continue
		var g: Array[Vector2i] = [v]; var l: int = left[v]; left.erase(v)
		for u in g: for d in 6: var x := Hex.next(u, d); if left.get(x, -99) == l: left.erase(x); g.append(x)
		o.append(g)
	return o
## All hexagons with water on them: the test compares them with the land that comes.
func soaked_cells() -> Dictionary:
	var o := {}; for v: Vector2i in bh: if bh[v] < 0 or wet.has(v): o[v] = true
	return o
## Below its edge hangs dark earth in layers, longer in the middle than at the ends.
func ground_in(v: Vector2i) -> void:
	super(v); var l := level(v)
	for d in 6:
		var u := Hex.next(v, d); if not rim.has(u): continue
		var from: int = mini(l, rim[u]) if l >= 0 else l; var yaw := Hex.dir_yaw(d)
		for k in range(0, deep[u] + 1 + from):
			var dim := lerpf(1.9, 1.15, float(k) / deep[u]); put("wall_" + ("clay" if (from - k) % 2 == 0 else "loam") + "_" + "abc"[turn(v, 80 + d + k) % 3], v, yaw, shade(v, 5, 0.05) * Color(dim, dim, dim), NAN, Vector3(0, (from - k - l) * Hex.LEVEL, 0))
## One plain colour. Made once and kept: each new one would be a shader to build, and the picture stands still for that.
static var _plain := {}
static func plain(c: String, both: bool) -> StandardMaterial3D:
	if not _plain.has(c): var m := StandardMaterial3D.new(); m.albedo_color = Color(c); m.roughness = 1.0; m.metallic_specular = 0.0; m.cull_mode = BaseMaterial3D.CULL_DISABLED if both else BaseMaterial3D.CULL_BACK; _plain[c] = m
	return _plain[c]
## Dark earth a hand behind the hanging walls: between them no light may shine through.
func lining() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v: Vector2i in bh:
		for d in 6:
			var u := Hex.next(v, d); if not rim.has(u): continue
			var c := Hex.centre(v); var o := Vector3(Hex.DIRS[d].x, 0, Hex.DIRS[d].y).normalized(); var side := Vector3(-o.z, 0, o.x) * 0.56; var m := Vector3(c.x, 0, c.y) + o * 0.74; var hi := Vector3(0, level(v) * Hex.LEVEL - 0.12, 0); var lo := Vector3(0, (-deep[u] - 0.75) * Hex.LEVEL, 0)
			for q: Vector3 in [m - side + hi, m + side + hi, m - side + lo, m + side + hi, m + side + lo, m - side + lo]: st.set_normal(o); st.add_vertex(q)
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = plain("6a4a3c", true); made.append(mi); lining_ = mi
## Where the river is cut it spills over the edge and thins out in the air.
func brink() -> void:
	lining()
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 0
	for v: Vector2i in bh:
		var high: bool = wet.has(v); if not high and level(v) >= 0: continue
		var y: float = wet[v] * Hex.LEVEL + 0.10 if high else Hex.WATER; var c := Hex.centre(v)
		for d in 6:
			if not rim.has(Hex.next(v, d)): continue
			var m: float = atan2(Hex.DIRS[d].y, Hex.DIRS[d].x); var o := Vector3(Hex.DIRS[d].x, 0, Hex.DIRS[d].y); var p := Vector3(c.x + cos(m - PI / 6), y, c.y + sin(m - PI / 6)); var q := Vector3(c.x + cos(m + PI / 6), y, c.y + sin(m + PI / 6)); var way := [[-0.02, 0.0], [0.05, -0.05], [0.12, -0.35], [0.17, -1.0], [0.20, -1.9]]
			for i in way.size() - 1:
				var a: Array = way[i]; var b: Array = way[i + 1]; var pts := [p + o * a[0] + Vector3(0, a[1], 0), q + o * a[0] + Vector3(0, a[1], 0), p + o * b[0] + Vector3(0, b[1], 0), q + o * b[0] + Vector3(0, b[1], 0)]
				for k in [0, 1, 2, 1, 3, 2]: st.set_normal(o); st.set_uv(Vector2(0, -(a[1] if k < 2 else b[1]) / 1.9)); st.add_vertex(pts[k])
				n += 1
	if n == 0: return
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/brink.gdshader"); mat.set_shader_parameter("surface", load("res://assets/water/surface.png")); mat.render_priority = -1; mi.material_override = home_mat(mat); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; made.append(mi)
func gates() -> void:
	for i in w.land.spawn.size(): var g := Models.make("terrain", "portal"); add_child(g); g.position = w.pos(w.land.spawn[i]); g.rotation.y = Hex.dir_yaw(w.land.spawn_dir[i]); gates_.append(g); var a := Models.anim(g); if a and a.has_animation("idle") and not still: a.play("idle")

## The road as one pale band: at a third of its size the paving is a thread.
func strip(roads: Array) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var some := false
	for r: Array in roads:
		var l := r.filter(func(v): return bh.has(v)); if l.size() < 2: continue
		some = true; var pts := []; var out := w.land.spawn.has(l[0])          # does it begin at the gate?
		for i in l.size():
			var c: Vector2 = Hex.centre(l[i]); if i > 0 and i < l.size() - 1: c = c * 0.4 + (Hex.centre(l[i - 1]) + Hex.centre(l[i + 1])) * 0.3
			pts.append(Vector3(c.x, maxf(bh[l[i]] * Hex.LEVEL, Hex.WATER) + 0.24, c.y))
		var last := []
		for i in pts.size() - 1:
			for k in 5 if i < pts.size() - 2 else 6:
				var a: Vector3 = pts[maxi(i - 1, 0)]; var b_: Vector3 = pts[i]; var c: Vector3 = pts[i + 1]; var d: Vector3 = pts[mini(i + 2, pts.size() - 1)]; var q := b_.cubic_interpolate(c, a, d, k / 5.0); var q2 := b_.cubic_interpolate(c, a, d, k / 5.0 + 0.04); q.y = maxf(b_.y, c.y) if absf(b_.y - c.y) > 0.1 and k > 0 else b_.y
				var t := (q2 - q); t.y = 0; var n := Vector3(-t.z, 0, t.x).normalized() * 0.62; var now := [q - n, q + n, float(i * 5 + k)]
				if last: for e: Array in [[last, 0], [now, 0], [last, 1], [last, 1], [now, 0], [now, 1]]: st.set_normal(Vector3.UP); st.set_uv(Vector2(absf(float(out) - e[0][2] / (l.size() * 5.0 - 4.0)), 0)); st.add_vertex(e[0][e[1]])
				last = now
	if not some: return
	ribbon = MeshInstance3D.new(); ribbon.mesh = st.commit(); var pale := ShaderMaterial.new(); pale.shader = load("res://shaders/road_band.gdshader"); pale.set_shader_parameter("pale", Color("ecd3a4")); ribbon.material_override = pale; ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; made.append(ribbon)
## How to turn a piece so that one sees what it is worth: its crystal, stone, oak, kings, falls, wood, gate. yaw of the eye, degrees it looks down. Worked out on the thread (Choose.ready).
static func best_side(p, eye_yaw: float, lean: float) -> float:
	var h: Dictionary = p.land.h; var top := 0.0; var gems := []; for v in h: top = maxf(top, h[v] * Hex.LEVEL)
	for l: Array in [[p.land.crystal, 3.0], [p.extra.get("oak", []), 4.0], [p.extra.get("field", []), 0.6], [p.extra.get("ruin", []), 2.0], [p.extra.get("pier", []), 1.0], [p.land.rocks, 0.8], [p.land.falls.map(func(f): return f.foot), 3.0], [p.land.kings.map(func(k): return k[0]), 3.0], [p.land.ice, 0.4], [p.land.forest, 0.3], [p.land.spawn, 2.5], [p.site.get("cells", []), 3.0]]: for v in l[0]: gems.append([v, l[1]])
	var best := 0.0; var most := -INF; var full := h; var high := top          # a gate behind the crown of the oak is not seen either
	if p.extra.get("oak", []):
		full = h.duplicate(); high += 9 * Hex.LEVEL
		for o: Vector2i in p.extra.oak: for i in range(-2, 3): for j in range(-2, 3): var u := o + Vector2i(i, j); if h.has(u) and Hex.dist(u, o) < 3: full[u] = maxi(full[u], h[o] + 9)
	for k: int in [0, 1, -1, 2, -2, 3, -3, 4, -4]:
		var turn := k * PI / 9.0; var yaw := eye_yaw - turn; var far := Vector3(sin(yaw) * cos(lean), sin(lean), cos(yaw) * cos(lean)) * 90.0; var sum := -absf(k) * 0.35
		for q: Array in gems: var c := Hex.centre(q[0]); var at := Vector3(c.x, maxf(h.get(q[0], 0), 0) * Hex.LEVEL + 0.5, c.y); if LandGhost.before(full if q[1] == 2.5 else h, at + far, at, high).is_empty(): sum += q[1]
		if sum > most: most = sum; best = turn
	return best

## The landmarks of one piece: falls, high water, kings, ice. The mountains and the country round the valley stay away.
class LandMarks extends Scenery:
	var own: LandBlock
	func start(board: LandBlock) -> void:
		b = board; own = board; name = "Landmarks"; ground = b.w.land.box; stand = ground.get_center(); set_process(false)
	func carve() -> void:
		for p: Array in own.waters(): pond(p, b.y_of(p[0]), false, [], Vector2.ZERO, 0.98)
		var falls: Array = b.w.land.falls; for f: Dictionary in falls: if b.bh.has(f.top) and b.bh.has(f.foot): fall(f, falls)
		for k: Array in b.w.land.kings: king(k[0], k[1], k[2] if k.size() > 2 else 1.0)
		if kings: kings[0].material_override.set_shader_parameter("haze", -0.02)          # no mist hangs round a block: without this they look like glass
		glacier(b.w.land.ice)
	func mat(shader: String, set_ := {}, order := 0, key := "") -> ShaderMaterial:
		var fresh := not _mats.has(shader + key); var m := super(shader, set_, order, key); if fresh: if shader == "spray": m.render_priority += ABOVE 
		else: own.home_mat(m)
		return m
