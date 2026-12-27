class_name LandMap
extends SubViewport
## A small picture of the whole land from above, drawn by the graphics card only when land changed:
## how far to the shore, how deep, where the current goes, stones and the wakes behind them. Water, waves and shores all read it.
var first := Vector2i.ZERO               ## the cell in the corner of the picture; it follows the land when that grows
var area := Rect2()                      ## what the picture shows (x, z)
var dots := 14.0                         ## picture dots per unit: fewer only when the land is so large that the picture would not fit
const NOT_STONES := ["top", "side", "core", "water", "road", "bed", "deep", "slope", "shore", "beach", "fringe", "bank", "lip", "wall", "turf", "rock_", "crag", "snow", "floor", "scree", "foot", "sand", "moss", "dune", "cliff", "moor", "ice", "rust", "mass", "slab", "slabearth", "snag", "tip", "blossom", "hedge", "log", "thorn"]   ## pieces that ARE the land
var b: Board
var mats: Array[ShaderMaterial] = []     ## everything that reads the map
var stones: Array = []                   ## [centre, half length, half width, turn, wake]
var sand := 0.0                          ## width of the beach pieces, if the board lays any
var banks := {}                         ## wet cell -> middles of the land cells round it, kept until the land moves
var near := {}                           ## cell -> the stones standing in it
var current := {}                        ## water cell -> Vector2 (x, z), about 1 long in the middle of the river
var push := {}                           ## water cell -> pressure; kept, so a small change settles quickly
var _wet := []
var _img: Image
var _tex: ImageTexture
var _sheet := ColorRect.new()
var _spots := StoneSpots.new()
func _notification(what: int) -> void:          # a map that was only thought through on a thread has never taken these two in
	if what == NOTIFICATION_PREDELETE: for n in [_sheet, _spots]: if is_instance_valid(n) and not n.get_parent(): n.free()
signal redrawn
var _dirty := false; var _stones_too := false
var last: Array[Vector2] = []            ## where it changed, for whoever hears "redrawn"; empty = everywhere
var _some := {}                          ## hexagons that changed since the last picture -> whether what stands on them did
var _deep := {}                          ## wet cell -> 1 shallow, 2 deep, as the current knows it
var _still := 0                          ## rounds the current still needs to find its way round changed land
static var _cuts := {}                   ## mesh + height -> where it breaks the surface

class StoneSpots extends Node2D:
	var m: LandMap
	func _draw() -> void:
		for s in m.stones:
			if s[5]: continue          # reeds stand in clear water: only the waves keep off them
			var r: float = maxf(s[1], s[2]); var f: Vector2 = m.flow(s[0]); var d := f.normalized() if f.length() > 0.05 else Vector2(0, 1); var n := Vector2(-d.y, d.x)
			var pts := PackedVector2Array(); var uv := PackedVector2Array(); var back := r + 0.9; var ahead := r + (1.4 if s[4] > 0.0 else 0.9)
			for c in [Vector2(-back, -back), Vector2(ahead, -back), Vector2(ahead, back), Vector2(-back, back)]:
				var w: Vector2 = s[0] + d * c.x + n * c.y; pts.append((w - m.area.position) * m.dots + Vector2(0, m.size.y * 0.5)); uv.append(c + 10.0 * (Vector2(s[1], s[2]) * 100.0).round())
			draw_colored_polygon(pts, Color(1.0 if s[4] > 0.0 and f.length() > 0.3 else 0.0, 0, 0, fposmod(s[3] - d.angle(), PI) / PI), uv)

func setup(board: Board) -> void:
	b = board; disable_3d = true; use_hdr_2d = true; transparent_bg = true; gui_disable_input = true; render_target_update_mode = SubViewport.UPDATE_DISABLED
	var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/land_map.gdshader"); sm.set_shader_parameter("water", Hex.WATER); _sheet.material = sm; add_child(_sheet)
	var st := ShaderMaterial.new(); st.shader = load("res://shaders/land_stone.gdshader"); _spots.m = self; _spots.material = st; add_child(_spots)
## Fits the picture to all cells there are, mist included.
func _fit() -> void:
	var lo := Vector2i(9999, 9999); var hi := -lo
	for v: Vector2i in b.bh.keys() + b.outer.keys(): lo = lo.min(v); hi = hi.max(v)
	var box := Rect2(Vector2(lo.x * 1.5 - 2.0, lo.y * Hex.S3 - 1.0), Vector2((hi.x - lo.x) * 1.5 + 4.0, (hi.y - lo.y + 0.5) * Hex.S3 + 2.0))
	if box == area: return
	area = box; first = lo - Vector2i.ONE; dots = minf(14.0, 4096.0 / maxf(box.size.x, box.size.y * 2.0)); size = Vector2i(box.size * dots) * Vector2i(1, 2); _sheet.size = size
	_img = Image.create(hi.x - lo.x + 3, hi.y - lo.y + 3, false, Image.FORMAT_RGBAF); _tex = ImageTexture.create_from_image(_img)
	var sm: ShaderMaterial = _sheet.material; sm.set_shader_parameter("cells", _tex); sm.set_shader_parameter("area", Vector4(area.position.x, area.position.y, area.size.x, area.size.y)); sm.set_shader_parameter("first", Vector2(first))
	for m in mats: _tell(m)
func _tell(m: ShaderMaterial) -> void: m.set_shader_parameter("land_area", Vector4(area.position.x, area.position.y, area.size.x, area.size.y))
## A material that knows the map.
func material(shader: String, order := 0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.render_priority = order; m.shader = load("res://shaders/%s.gdshader" % shader); know(m)
	if shader == "tile": m.set_shader_parameter("gravel", load("res://assets/water/gravel.png"))
	if shader in ["tile", "far", "far_air"]: for s in ["sandstone", "granite", "cliff", "boulder", "boulder_form"]: m.set_shader_parameter(s, load("res://assets/water/%s.png" % s))
	if shader == "tile": m.set_shader_parameter("snowy", load("res://assets/water/snow.png"))
	return m
## Any other material can read the map too (the glitter of sun and moon does).
func know(m: ShaderMaterial) -> void:
	mats.append(m); m.set_shader_parameter("land_map", get_texture()); _tell(m); m.set_shader_parameter("surface", load("res://assets/water/surface.png")); m.set_shader_parameter("sand", sand)

## Call after the whole land changed; however often, it is drawn once per frame at most.
func changed(plants := false) -> void:
	_stones_too = _stones_too or plants
	if not _dirty: _dirty = true; _draw_now.call_deferred()
## Call when only these hexagons changed: dry land far from any water costs nothing.
func touch(cells: Array, plants := false) -> void:
	if _some.is_empty() and cells: _touch_now.call_deferred()
	for v in cells: _some[v] = plants or _some.get(v, false)
func _touch_now() -> void:
	var some := _some; _some = {}
	if _dirty or not _img: return
	var seen := false
	for v: Vector2i in some:
		if not known(v): continue
		_dot(v); seen = seen or by_water(v)
		var d := clampi(-b.level(v), 0, 2)
		if d != _deep.get(v, 0): _deep[v] = d; _still = 36
	if not seen: return
	_tex.update(_img)
	var plants := some.keys().filter(func(v): return some[v] and known(v))
	if plants: _find_stones(plants)
	banks.clear(); last.clear(); for v in plants: last.append(Hex.centre(v))
	_show(plants and b.lift.is_empty())
func _show(tell := true) -> void:
	_spots.queue_redraw(); render_target_update_mode = SubViewport.UPDATE_ONCE
	if tell: redrawn.emit()
func known(v: Vector2i) -> bool: return b.bh.has(v) or b.outer.has(v)
func by_water(v: Vector2i) -> bool:
	for i in range(-2, 3): for j in range(-2, 3): var u := v + Vector2i(i, j); if current.has(u) or known(u) and b.bed(u) < Hex.WATER + 0.05: return true
	return false
func _dot(v: Vector2i) -> void: var f: Vector2 = current.get(v, Vector2.ZERO); _img.set_pixelv(v - first, Color(b.bed(v), b.mist.get(v, 0.0), f.x, f.y))
func _draw_now() -> void:
	banks.clear(); _dirty = false; _fit(); _flow(); _img.fill(Color(0, -1, 0, 0))
	for src: Dictionary in [b.bh, b.outer]: for v: Vector2i in src: _dot(v)
	_tex.update(_img); last.clear()
	if _stones_too: _stones_too = false; _find_stones()
	_show()
## After a ford was raised or a channel dug the river needs a moment to turn: a few rounds a frame, then the picture is drawn once more.
func _process(_dt: float) -> void:
	if _still <= 0 or _dirty or not b.lift.is_empty(): return
	if _still == 36: _wade()
	for k in 3: _round()
	_still -= 3
	if _still > 0: return
	var before := current.keys(); _stream()
	for v in before + current.keys(): if known(v): _dot(v)
	_tex.update(_img); last.clear(); _show()

# ---- the current: water pressed in at the top of the map and let out at the bottom finds its own way round the land
var _lo := 0; var _hi := 0
var _beside := {}; var _springs := {}
func _flow() -> void:
	var fresh := push.is_empty()
	if _wade(): for k in 90 if fresh else 36: _round()
	_stream(); _still = 0
## Looks up which hexagons are wet and which of them touch. False if nothing changed.
func _wade() -> bool:
	var wet := []; _deep = {}
	for src: Dictionary in [b.bh, b.outer]:
		for v: Vector2i in src: var l := b.level(v); if l < 0: wet.append(v); _deep[v] = mini(-l, 2)
	if wet == _wet and _still == 0: return false
	_wet = wet; _lo = 999; _hi = -999; _beside = {}; _springs = {}
	for v: Vector2i in wet: _lo = mini(_lo, v.y); _hi = maxi(_hi, v.y)
	for f: Dictionary in b.w.land.falls: for d in range(-1, 6): _springs[f.foot if d < 0 else Hex.next(f.foot, d)] = true          # a fall brings water of its own
	for v: Vector2i in wet:
		var l := []
		for d in 6: var u := Hex.next(v, d); if _deep.has(u): l.append([u, d, (1.0 if _deep[v] > 1 else 0.45) * (1.0 if _deep[u] > 1 else 0.45)])
		_beside[v] = l
		if not push.has(v): push[v] = 1.0 - float(v.y - _lo) / maxf(1.0, _hi - _lo)
	return true
func _round() -> void:
	for v: Vector2i in _wet:
		if v.y == _lo or _springs.has(v): push[v] = 1.0; continue
		if v.y == _hi: push[v] = 0.0; continue
		var s := 0.0; var n := 0.0
		for e in _beside[v]: s += push[e[0]] * e[2]; n += e[2]
		if n > 0.0: push[v] = lerpf(push[v], s / n, 1.65)
func _stream() -> void:
	current = {}; var big := 0.0; var count := 0
	for v: Vector2i in _wet:
		var f := Vector2.ZERO
		for e in _beside[v]: f += Hex.DIRS[e[1]] * (push[v] - push[e[0]]) * e[2]
		current[v] = f
		if f.length() > 1e-5: big += f.length(); count += 1
	big = maxf(big / maxi(count, 1), 1e-6)
	for v: Vector2i in current: var f: Vector2 = current[v] / big; current[v] = f / maxf(1.0, f.length() / 1.3)
## The current at a place (x, z).
func flow(p: Vector2) -> Vector2:
	var v := Hex.at(p.x, p.y); var s := Vector2.ZERO; var n := 0.0
	for u: Vector2i in [v, Hex.next(v, 0), Hex.next(v, 1), Hex.next(v, 2), Hex.next(v, 3), Hex.next(v, 4), Hex.next(v, 5)]:
		if current.has(u): var w := exp(-p.distance_squared_to(Hex.centre(u)) * 1.5); s += current[u] * w; n += w
	return s / n if n > 0.0 else Vector2.ZERO
## Distance from a place in the water to the nearest land or stone (minus = inside it); 1.7 at most.
func room(p: Vector2) -> float:
	var v := Hex.at(p.x, p.y); var out := 1.7
	if not banks.has(v):
		var list: Array[Vector2] = []
		for i in range(-2, 3):
			for j in range(-2, 3):
				var u := v + Vector2i(i, j)
				if not (b.bh.has(u) or b.outer.has(u)) or b.bed(u) >= Hex.WATER - 0.05: list.append(Hex.centre(u))
		banks[v] = list
	var k := Vector2(-0.8660254, 0.5)
	for c: Vector2 in banks[v]:
		var q := (p - c).abs(); q -= 2.0 * minf(k.dot(q), 0.0) * k; q -= Vector2(clampf(q.x, -0.5, 0.5), 0.8660254); out = minf(out, q.length() * signf(q.y) - sand)
	for d in range(-1, 6):
		for s in near.get(v if d < 0 else Hex.next(v, d), []): out = minf(out, p.distance_to(s[0]) - maxf(s[1], s[2]))
	return out

# ---- stones, reeds, stairs: whatever model breaks the surface, wherever it is placed
func _find_stones(cells: Array = []) -> void:
	var ids := {}; for v: Vector2i in cells: ids[Board.key_of(v)] = true
	if cells: stones = stones.filter(func(s): return not ids.has(s[6]))
	else: stones = []
	var chunks := {}; for v: Vector2i in cells: chunks[b.chunk_of(v)] = true
	var shore := false
	for key: Array in b.layers:
		for n: String in b.layers[key]:
			if n.begins_with("shore"): shore = true
			var mi: MultiMeshInstance3D = b.layers[key][n]; var mm := mi.multimesh
			if (cells and not chunks.has(key[0])) or not mi.visible or not mm.mesh or NOT_STONES.any(func(k): return n.begins_with(k)): continue
			var owners: PackedInt32Array = b.who[mm]
			if cells:
				for id: int in ids:
					var i := owners.find(id)
					while i >= 0: _stone(mm, n, i, id); i = owners.find(id, i + 1)
			else: for i in owners.size(): if owners[i] >= 0: _stone(mm, n, i, owners[i])
	var wide := 0.22 if shore else 0.0
	if wide != sand: sand = wide; for m in mats: m.set_shader_parameter("sand", sand)
	near = {}; for s in stones: (near.get_or_add(Hex.at(s[0].x, s[0].y), []) as Array).append(s)
func _stone(mm: MultiMesh, n: String, i: int, id: int) -> void:
	var t := mm.get_instance_transform(i)
	if t.origin.y > Hex.WATER - 0.05 or t.origin.y < -2.0: return
	for c in cut(mm.mesh, snappedf((Hex.WATER - t.origin.y) / t.basis.get_scale().y, 0.02)):
		var a: Vector3 = t * Vector3(c[0].x, 0, c[0].y); var d: Vector3 = t.basis * Vector3(cos(c[3]), 0, sin(c[3])); var s := d.length()
		var reed := n.begins_with("reed"); s *= 0.35 if reed else 1.0; stones.append([Vector2(a.x, a.z), c[1] * s, c[2] * s, atan2(d.z, d.x), 0.0 if reed or maxf(c[1], c[2]) * s < 0.07 else 1.0, reed, id])
## Slices a model at a height: every separate piece there as [centre, half length, half width, turn].
static func cut(mesh: Mesh, y: float) -> Array:
	var key := "%d@%.2f" % [mesh.get_instance_id(), y]
	if _cuts.has(key): return _cuts[key]
	var groups: Array = []                 # outlines: the cuts through neighbouring faces share their ends
	for s in mesh.get_surface_count():
		var arr := mesh.surface_get_arrays(s); var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] else PackedInt32Array(range(vs.size()))
		for i in range(0, ix.size(), 3):
			var seg := []
			for e in [[0, 1], [1, 2], [2, 0]]:
				var p := vs[ix[i + e[0]]]; var q := vs[ix[i + e[1]]]
				if (p.y > y) != (q.y > y): var h := p.lerp(q, (y - p.y) / (q.y - p.y)); seg.append(Vector2(h.x, h.z))
			if seg.size() == 2: _join(groups, seg, 0.0001)
	var big := groups.filter(func(g): return _wide(g) > 0.06); var small := []      # stalks standing close together count as one clump
	for g in groups: if _wide(g) <= 0.06: _join(small, g, 0.022)
	groups = big + small
	var out := []
	for g: Array in groups:
		var c := Vector2.ZERO
		for p in g: c += p / g.size()
		var xx := 0.0; var yy := 0.0; var xy := 0.0
		for p in g: var d: Vector2 = p - c; xx += d.x * d.x; yy += d.y * d.y; xy += d.x * d.y
		var a := 0.5 * atan2(2.0 * xy, xx - yy); var u := Vector2(cos(a), sin(a)); var l := 0.0; var w := 0.0
		for p in g: l = maxf(l, absf((p - c).dot(u))); w = maxf(w, absf((p - c).dot(Vector2(-u.y, u.x))))
		if maxf(l, w) < 0.95: out.append([c, maxf(l, 0.03), maxf(w, 0.03), a])
	_cuts[key] = out; return out
static func _wide(g: Array) -> float: return g.reduce(func(m, p): return maxf(m, p.distance_to(g[0])), 0.0)
static func _join(groups: Array, pts: Array, near2: float) -> void:
	var all := pts.duplicate(); var mine := groups.filter(func(g): return g.any(func(o): return pts.any(func(p): return p.distance_squared_to(o) < near2)))
	for g in mine: all.append_array(g); groups.erase(g)
	groups.append(all)
