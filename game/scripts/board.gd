class_name Board
extends Node3D
## Draws the valley: hexagon tops, carved sides, shores, the road, grass and woods, and the misty land around it.
## Everything lies in batches per piece of the map (chunk), so what is off screen or changed is handled alone.
const RING := 7                         ## rings of misty land outside the valley
const CHUNK := 12                       ## hexagons along each side of a piece of the map: larger = fewer draw calls, but more to lay again after digging
const EARTH := Color("86614a")          ## the brown rock below the grey one; everything higher is laid by High
const TURF := ["97b950", "6d9943", "98a046"]        ## light valley floor, deep green, olive gold: tints of the one turf
const GREEN := ["a", "b", "c", "d", "a", "c", "f", "b", "g", "e"]
enum {GROUND, PAVING, NATURE}
const PLANTS := ["fringe", "green", "straw", "dry", "reeds", "wood", "floor", "rocks", "snag", "tip", "blossom", "hedge", "fallen", "relic", "log", "thorn"]      ## moved by the wind
const SHADOW := ["mass", "wood", "rocks", "stairs", "snag"]        ## the land itself throws the shadow of plain columns ("mass"), its hundred pieces need not
const GRASSY := ["turf", "lip"]        ## painted with grass, whatever the tint
const PAVED := ["road", "stairs", "ford"]        ## the way of the foes: it keeps a little light at night
const SMALL := {"fringe": 46.0, "green": 44.0, "straw": 44.0, "dry": 42.0, "floor": 40.0, "scree": 52.0, "tip": 56.0, "blossom": 60.0, "hedge": 70.0, "fallen": 70.0, "relic": 80.0, "log": 60.0, "thorn": 60.0, "yard": 50.0}        ## gone beyond this distance
var w: World
var bh := {}                            ## heights as SHOWN (the ground moves a moment after the order)
var lift := {}                          ## cell -> height offset while it is moving
var mist := {}                          ## outside cells -> 0..1
var outer := {}                         ## outside cells -> level
var sunk := {}                          ## cells whose ground lies below what one walks on: under a bridge, under the high lake
var noise := FastNoiseLite.new()
var layers := {}                        ## [chunk, group] -> {name -> MultiMeshInstance3D}
var road: Array = []                    ## paths the paving follows
var things := {}                        ## cell -> plant/rock node that is not part of a big batch
var tile_mat: ShaderMaterial
var plant_mat: ShaderMaterial
var chunks := {}                        ## chunk -> its cells
var was := {}                           ## cell -> its old level while it is moving
var movers := {}                        ## cell -> {[chunk, group] -> [[multimesh, index, transform], ...]}
var tints: Array[Color] = []
var ways := {}                          ## cell -> the edges the road crosses
var over_ways := {}                     ## the same on a bridge
var inland := {}                       ## snow and ice cells -> how far from the brow (High.inland), kept while the ground is laid
var heaps := {}                        ## snow and ice cells -> how far their six corners are lifted (High.corners)
var drawn := 0                          ## which heights the hexagons on screen show
var who := {}                           ## batch (MultiMesh) -> the hexagon (key_of) each of its pieces belongs to, -1 = a gap: so one hexagon can be laid again without its whole chunk
var built := {}                         ## the hexagons that were built on when the plants were laid
var late := {}                          ## hexagons whose plants have to make way for a new road (or may come back)
var tidy: Array = []                    ## [group, cells]: laid one a frame, when the eye no longer needs it at once
var damp := {}                          ## hexagons that lie under the drawn water
var _lists := {}
var _cell := Vector2i.ZERO
var moving: Array[Tween] = []
var water_mi: MultiMeshInstance3D
var land := LandMap.new()               ## shores, depth, current: read by water, waves and ground
var waves := Waves.new()

func setup(world: World) -> void:
	w = world; bh = w.h.duplicate()
	add_child(land); land.setup(self); tile_mat = land.material("tile"); add_child(waves); waves.setup(self)
	plant_mat = land.material("plant")
	var b := Color(TURF[0]).srgb_to_linear()
	for t in TURF: var c := Color(t).srgb_to_linear(); tints.append(Color(c.r / b.r, c.g / b.g, c.b / b.b))
	noise.seed = 4; noise.frequency = 0.16; outline(); rebuild()
## The misty land round whatever cells there are, and which chunk everything belongs to; the mist lies apart from the land.
func outline() -> void:
	mist.clear(); outer.clear(); chunks.clear(); sunk = w.land.under.duplicate(); var from := {}; var ring: Array = bh.keys()
	for v in w.land.tarn: sunk[v] = w.land.tarn_level[v] - 1
	for d in range(1, RING + 1):
		var next := []
		for v: Vector2i in ring:
			for k in 6:
				var u := Hex.next(v, k)
				if not bh.has(u) and not from.has(u): from[u] = from.get(v, v); next.append(u)
		for v: Vector2i in next:
			for k: int in [d, -d]: if bh.has(v + Vector2i(0, k)): from[v] = v + Vector2i(0, k)          # straight on, so a river keeps its bed
			var n: Vector2i = from[v]; var e: int = level(n); var far := 1.6 if e < 5 else e * 0.92; var roll := noise.get_noise_2d(v.x * 1.5, v.y * 1.7) * 7.0          # mountains run on into the mist
			var front := Hex.centre(v).y - Hex.centre(n).y > d * 0.9
			outer[v] = w.land.beyond[v] if w.land.beyond.has(v) else e if e < 0 and v.x == n.x else clampi(roundi(lerpf(maxi(e, 0), far + roll, clampf(d / 3.0, 0, 1))), 0, maxi(mini(d, 2), e - d * 2) if front else maxi(5, e + 3))       # low in front, or it would stand before the valley
			mist[v] = Scenery.air(outer[v], d)
		ring = next
	for v: Vector2i in w.land.beyond:          # through the notch one sees the valley run on to the horizon, in clear air
		if v.y >= 0 or v.y < -w.land.vista or absf(Hex.centre(v).x - w.land.notch.x) > 17.5: continue
		outer[v] = w.land.beyond[v]; mist[v] = lerpf(0.0, 0.42, pow(float(-v.y) / w.land.vista, 1.5)) if outer[v] < 9 else Scenery.air(outer[v], -v.y)
	for v: Vector2i in bh.keys() + outer.keys(): (chunks.get_or_add(chunk_of(v), []) as Array).append(v)
func chunk_of(v: Vector2i) -> Vector3i: var out := not bh.has(v); var n := float(CHUNK * 2 if out else CHUNK); return Vector3i(floori(v.x / n), floori(v.y / n), int(out))          # nobody digs outside
func inner() -> Array: return chunks.keys().filter(func(c): return c.z == 0)
## The land has grown (World.extend): lays only the chunks that look different now, and says which.
func grow() -> Array:
	var before := {}; for v in bh.keys() + outer.keys(): before[v] = [level(v), mist.get(v, 0.0)]
	var old := chunks.keys(); bh.merge(w.h); outline(); var dirty := {}
	for v: Vector2i in bh.keys() + outer.keys():
		if before.get(v) == [level(v), mist.get(v, 0.0)]: continue
		dirty[chunk_of(v)] = true
		for d in 6: var u := Hex.next(v, d); if known(u): dirty[chunk_of(u)] = true
		if before.has(v): dirty[Vector3i(chunk_of(v).x, chunk_of(v).y, 1)] = true          # mist that has become land
	for ch in old:
		if chunks.has(ch): continue
		for g in [GROUND, PAVING, NATURE]: for mi in layers.get([ch, g], {}).values(): mi.queue_free()
		for g in [GROUND, PAVING, NATURE]: layers.erase([ch, g])
	var list := dirty.keys().filter(func(ch): return chunks.has(ch)); trace()
	for g in [GROUND, PAVING, NATURE]: lay(g, list)
	water(); land.changed(true); drawn = bh.hash(); return list

## The ground that is drawn here: below a bridge and under the high lake it lies deeper than what w.h says. Feet, towers and marks go by y_of.
func level(v: Vector2i) -> int: return sunk[v] if sunk.has(v) else bh[v] if bh.has(v) else outer.get(v, 0)
func bed(v: Vector2i) -> float: return level(v) * Hex.LEVEL + lift.get(v, 0.0)
func y_of(v: Vector2i) -> float: return (bh[v] if bh.has(v) else outer.get(v, 0)) * Hex.LEVEL + lift.get(v, 0.0)
## Where things stand in a cell, following land that is still moving.
func spot(v: Vector2i) -> Vector3:
	var c := Hex.centre(v); return Vector3(c.x, y_of(v), c.y)
func over(v: Vector2i) -> Vector3:
	var p := spot(v); p.y = maxf(p.y, Hex.WATER) + (High.heap(self, v) if heaps.has(v) else 0.0); return p
## One of three looks of a piece; each piece of the map uses only some of them (its first, or its first two), which saves a third of all batches and is not seen.
func look3(v: Vector2i, h: int, some := 2) -> String: var c := chunk_of(v); return "abc"[posmod(c.x + c.y * 2 + h % some, 3)]
func turn(v: Vector2i, salt := 0) -> int: return absi(hash(Vector3i(v.x, v.y, salt)))
func known(v: Vector2i) -> bool: return bh.has(v) or outer.has(v)

# ------------------------------------------------------------------ batches
## Puts one piece in cell v, standing on its ground (or at the fixed height y). Pieces on moving ground, or with a cell that moves, are moved every frame.
func put(kind: String, v: Vector2i, yaw: float, tint := Color.WHITE, y := NAN, push := Vector3.ZERO, with := Vector2i(-99, -99), extra := 0.0, high := 1.0) -> void:
	var c := Hex.centre(v); var fixed := not is_nan(y)
	if not _lists.has(kind): _lists[kind] = []
	_lists[kind].append([Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(1, high, 1)), Vector3(c.x, y if fixed else level(v) * Hex.LEVEL, c.y) + push), tint, v if not fixed else with, mist.get(v, 0.0), extra, _cell])
static func key_of(v: Vector2i) -> int: return (v.y + 4096) * 8192 + v.x + 4096
## The batch of one kind of piece in one chunk.
func batch(ch: Vector3i, set_: Dictionary, k: String) -> MultiMesh:
	if set_.has(k): set_[k].visible = true; return set_[k].multimesh
	var head := k.get_slice("_", 0); var mi := MultiMeshInstance3D.new(); mi.multimesh = MultiMesh.new(); mi.multimesh.transform_format = MultiMesh.TRANSFORM_3D; mi.multimesh.use_colors = true; mi.multimesh.use_custom_data = true
	mi.multimesh.mesh = form(k); mi.material_override = plant_mat if head in PLANTS else tile_mat
	if not head in SHADOW or ch.z == 1: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	elif k == "mass": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	if SMALL.has(head): mi.visibility_range_end = SMALL[head]; mi.visibility_range_end_margin = 2.0
	add_child(mi); set_[k] = mi; who[mi.multimesh] = PackedInt32Array(); return mi.multimesh
func flush(ch: Vector3i, group: int) -> void:
	var key := [ch, group]; var set_: Dictionary = layers.get_or_add(key, {})
	for v in movers: movers[v].erase(key)
	for k in set_: if not _lists.has(k): set_[k].visible = false; set_[k].multimesh.visible_instance_count = 0; who[set_[k].multimesh] = PackedInt32Array()
	for k: String in _lists:
		var l: Array = _lists[k]; var mm := batch(ch, set_, k); var owners := PackedInt32Array(); owners.resize(l.size()); who[mm] = owners
		mm.visible_instance_count = -1; mm.instance_count = l.size() + (0 if ch.z else 8 + l.size() / 8); mm.visible_instance_count = l.size()          # a few places to spare for what is dug and built later
		for i in l.size(): piece(key, mm, i, l[i], k)
	_lists = {}; if group != GROUND: land.changed(true)
func piece(key: Array, mm: MultiMesh, i: int, l: Array, k: String) -> void:
	var tr: Transform3D = l[0]; var v: Vector2i = l[2]; var own: Vector2i = l[5] if l.size() > 5 else v; var head := k.get_slice("_", 0)
	if lift.has(v): movers.get_or_add(v, {}).get_or_add(key, []).append([mm, i, tr, own]); tr.origin.y += lift[v]
	who[mm][i] = key_of(own); mm.set_instance_transform(i, tr); mm.set_instance_color(i, l[1]); mm.set_instance_custom_data(i, Color(l[3], 2.6 if head in PAVED else 0.0, l[4], 1.0 if head in GRASSY else High.KIND.get(head, 0.0)))
## Lays only these hexagons again, inside the big batches: what they had leaves gaps, what they get now fills them. A few milliseconds, where a whole chunk takes fifty.
func relay(group: int, cells: Array) -> void:
	var by := {}
	if group == GROUND: inland.clear(); for v in cells: heaps.erase(v)
	for v: Vector2i in cells: if known(v) and (group != PAVING or bh.has(v)): by.get_or_add(chunk_of(v), []).append(v)
	for ch: Vector3i in by:
		var key := [ch, group]; var set_: Dictionary = layers.get_or_add(key, {}); var mid := Hex.centre(by[ch][0]); var gap := Transform3D(Basis.from_scale(Vector3.ZERO), Vector3(mid.x, 0, mid.y))
		for v in movers: if movers[v].has(key): movers[v][key] = movers[v][key].filter(func(m): return not m[3] in by[ch])
		for k in set_:
			var mm: MultiMesh = set_[k].multimesh; var owners: PackedInt32Array = who[mm]
			for v: Vector2i in by[ch]:
				var id := key_of(v); var i := owners.find(id)
				while i >= 0: owners[i] = -1; mm.set_instance_transform(i, gap); i = owners.find(id, i + 1)
			who[mm] = owners
		for v: Vector2i in by[ch]: into(group, v)
		for k: String in _lists:
			var mm := batch(ch, set_, k); var from := 0
			for l in _lists[k]:
				var i: int = who[mm].find(-1, from)
				if i < 0:
					i = who[mm].size(); who[mm].append(-1)
					if i >= mm.instance_count: var old := mm.buffer; mm.visible_instance_count = -1; mm.instance_count = i + 16; if old: old.resize(old.size() / i * (i + 16)); mm.buffer = old
					mm.visible_instance_count = i + 1
				piece(key, mm, i, l, k); from = i + 1
		_lists = {}
func into(group: int, v: Vector2i) -> void:
	_cell = v
	if group == GROUND: ground_in(v)
	elif group == PAVING: paving_in(v)
	else: nature_in(v)
## These hexagons and all that touch them.
func around(cells: Array) -> Array:
	var on := {}
	for v: Vector2i in cells: on[v] = true; for d in 6: on[Hex.next(v, d)] = true
	return on.keys().filter(known)
## And all the snow and ice round them: how high it lies depends on how far the brow is (High.corners), and neighbours must meet.
func drifts(cells: Array) -> Array:
	var on := {}; var ring := cells.filter(func(u): return heaps.has(u)); for v in cells: on[v] = true
	for n in 6:
		var next := []
		for v: Vector2i in ring: for d in 6: var u := Hex.next(v, d); if heaps.has(u) and not on.has(u): on[u] = true; next.append(u)
		ring = next
	return on.keys()

func rebuild() -> void:
	ground(); trace(); lay(PAVING, inner()); nature(chunks.keys())
func ground() -> void:
	lay(GROUND, chunks.keys()); water(); land.changed(); drawn = bh.hash()
func lay(group: int, where: Array) -> void:
	inland.clear()
	if group == GROUND: for ch in where: for v in chunks[ch]: heaps.erase(v)
	for ch in where:
		for v: Vector2i in chunks[ch]: into(group, v)
		flush(ch, group)
## Small differences in light and warmth, so no two neighbours are alike.
func shade(v: Vector2i, salt: int, much := 0.05) -> Color:
	var t := turn(v, salt); var a := (t % 100 / 50.0 - 1.0) * much; var b := (t / 100 % 100 / 50.0 - 1.0) * much; return Color(1 + a + b * 0.8, 1 + a, 1 + a - b * 0.6)

# ------------------------------------------------------------------ hexagons
func ground_in(v: Vector2i) -> void:
	var l := level(v); var out := not bh.has(v); var t := turn(v); var abc := "a" if out else look3(v, 0, 1); var ab := "a" if out else "ab"[t / 6 % 2]
	var f := 0 if v in w.land.lawn else World.look(l); var tint := shade(v, 3) if l < 0 or f > 2 else tints[f] * shade(v, 3, 0.035) * (Color.WHITE if out else Regions.breath(w, v))
	if l < 0:
		put(("deep_" + ab) if l < -1 else ("bed_" + abc), v, t % 6 * PI / 3.0); banks(v, l, out); return
	var c := Hex.centre(v); var tall := l * Hex.LEVEL + 2.7 - (0.095 if f > 3 else 0.06 if f > 2 else 0.03); var high := High.sort(self, v)
	if not (high in [2, 4] and High.inland(self, v, 2) > 1) and not ((high in [1, 3] or high == 0 and f == 3) and High.joined(self, v, l, high) == 63): _lists.get_or_add("core", []).append([Transform3D(Basis.from_scale(Vector3(1, tall, 1)), Vector3(c.x, -2.7, c.y)), High.SEAM[high] if high or f > 2 else Color(7.4, 24.0, 7.8) * tint, v, mist.get(v, 0.0), 1.0])          # the seam in the turf: its own dark green
	if not out: _lists.get_or_add("mass", []).append([Transform3D(Basis.from_scale(Vector3(1, l * Hex.LEVEL + (2.62 if high else 2.66), 1)), Vector3(c.x, -2.7, c.y)), Color.WHITE, v, 0.0, 0.0])
	if high: High.lay(self, v, l, high, out); return
	var sandy := not out and f < 2 and sandbank(v); if sandy: tint = shade(v, 3, 0.03)
	if f == 3: High.slab(self, v, l, 0, EARTH)
	else: put("sand_" + ab if sandy else "turf_" + abc, v, t % 6 * PI / 3.0, tint)
	var tone := shade(v, 5, 0.04); var top := maxi(l, was.get(v, l))
	for d in 6:
		var u := Hex.next(v, d)
		if not known(u): continue
		if not out and level(u) > l: put("foot_%s_%s" % ["rock" if f > 2 else "turf", "ab"[turn(v, 50 + d) % 2]], v, Hex.dir_yaw(d), [Color(1.0, 0.70, 0.48), Color.WHITE, Color(1.2, 1.2, 1.25)][f - 3] if f > 2 else Color(1.9, 0.95, 1.9) if sandy else tint)
		var n := top - mini(level(u), was.get(u, 99))          # how many levels of this side can be seen
		if was.has(v): n = maxi(n, 0) + 1
		elif was.has(u) and n > 0: n += 1
		if n <= 0: continue
		var yaw := Hex.dir_yaw(d); var h := turn(v, 40 + d)
		if f < 3: put("lip_" + ("a" if out else "s" if sandy else look3(v, h)), v, yaw, tint)
		for k in n:
			var a := l - k; var side: String; var q := h / (k + 3); var low := World.look(a)
			if k == 0 and f < 3: side = "bank_" + ("a" if out else look3(v, q))
			else: side = "wall_" + ("cap" if k == 0 and f == 3 else "clay" if a % 2 == 0 else "loam") + ("_a" if out else "_c" if a > 0 and turn(v, 80 + d) % 100 < 42 else "_" + "ab"[(chunk_of(v).x + chunk_of(v).y) & 1])
			put(side, v, yaw, tone, NAN, Vector3(0, -k * Hex.LEVEL, 0))
			if out or not side.begins_with("wall"): continue
			if k == n - 1 and low < 3 and h / 100 % 100 < 60: put("roots_" + "ab"[h % 2], v, yaw, Color.WHITE, NAN, Vector3(0, -k * Hex.LEVEL, 0))
			elif h / 1000 % 100 < 34 and (k > 0 or f > 3) and k < 5: put("moss_" + "cd"[h / 7 % 2], v, yaw, shade(v, 60 + k, 0.08), NAN, Vector3(0, -k * Hex.LEVEL, 0))
## Low land with the river on four sides or more is a bank of sand.
func sandbank(v: Vector2i) -> bool:
	var n := 0
	for d in 6: var u := Hex.next(v, d); n += int(known(u) and level(u) < 0)
	return n >= 4
## The water's edge: sand and pebbles where it meets land, a slope where the bed drops. A beach comes up with its land.
func banks(v: Vector2i, l: int, out: bool) -> void:
	for d in 6:
		var u := Hex.next(v, d)
		if not known(u): continue
		var lu := level(u); var a := Hex.next(v, (d + 5) % 6); var b := Hex.next(v, (d + 1) % 6); var yaw := Hex.dir_yaw(d)
		if lu >= 0: put("shore_%s%s_%s" % ["i" if level(a) >= 0 else "o", "i" if level(b) >= 0 else "o", "a" if out or turn(v, 60 + d) % 2 else "b"], v, yaw, Color.WHITE, 0.0, Vector3.ZERO, u)
		elif lu > l: put("slope_%s%s" % ["i" if level(a) > l else "o", "i" if level(b) > l else "o"], v, yaw)
## One batch over the whole river, also over land that is still under water on its way up. The land map tells the shader the rest; the glitter of sun and moon lies on the same hexagons and reads its mist here.
func water() -> void:
	if not water_mi:
		water_mi = MultiMeshInstance3D.new(); add_child(water_mi); water_mi.material_override = land.material("water", -2); water_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = hexagon(1.0); water_mi.multimesh = mm
	var list := (bh.keys() + outer.keys()).filter(soaked); damp = {}; for v in list: damp[v] = true
	water_mi.multimesh.instance_count = list.size()
	for i in list.size(): var c := Hex.centre(list[i]); water_mi.multimesh.set_instance_transform(i, Transform3D(Basis(), Vector3(c.x, Hex.WATER, c.y))); water_mi.multimesh.set_instance_custom_data(i, Color(mist.get(list[i], 0.0), 0, 0, 0))
func soaked(v: Vector2i) -> bool: return level(v) < 0 or bed(v) < Hex.WATER
## The dark earth inside each column, so nothing shines through the seams and grooves.
static func core_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_color(Color("2b1c14").srgb_to_linear())
	for i in 6:
		var a := i * PI / 3.0; var b := (i + 1) * PI / 3.0; var p := Vector3(cos(a), 0, sin(a)) * 0.93; var q := Vector3(cos(b), 0, sin(b)) * 0.93; var up := Vector3.UP
		st.set_normal((p + q).normalized())
		for v in [p, q + up, q, p, p + up, q + up]: st.add_vertex(v)
		st.set_normal(Vector3.UP)                      # a floor close under the seams, in the ground's own colour: one never looks down into a black gap
		for v in [p + up, p * 1.075 + up, q * 1.075 + up, p + up, q * 1.075 + up, q + up]: st.add_vertex(v)
	return st.commit()
## What the light sees of a column: a plain prism a little inside its carved sides.
static func mass_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_normal(Vector3.UP)
	for i in 6:
		var a := i * PI / 3.0; var b := (i + 1) * PI / 3.0; var p := Vector3(cos(a), 0, sin(a)) * 0.945; var q := Vector3(cos(b), 0, sin(b)) * 0.945; var up := Vector3.UP
		for v in [p, q + up, q, p, p + up, q + up, up, q + up, p + up]: st.add_vertex(v)
	return st.commit()
## The top of rock, whatever its kind: a flat slab without any mark of its own, with a bevelled rim. The ground shader paints cracks and layers by the place in the world, and draws the
## rim up flush where a neighbour of the same kind and height goes on (High.joined). UV: the edges (0 to 5) that must all be joined for a corner to come up, UV2.x = 1 for the lower ones.
static func slab_mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_color(Color.WHITE); var at := [0.0, 0.05, 0.5, 0.95, 1.0]
	for k in 6:
		var a := Vector3(cos(k * PI / 3.0), 0, sin(k * PI / 3.0)); var b := Vector3(cos((k + 1) * PI / 3.0), 0, sin((k + 1) * PI / 3.0)); var out := (a + b).normalized()
		var set_ := func(t: float, r: float, y: float, up: Vector3, low: float) -> void: st.set_normal(up); st.set_uv(Vector2(k, (k + 5) % 6 if t == 0.0 else (k + 1) % 6 if t == 1.0 else k)); st.set_uv2(Vector2(low, 0)); st.add_vertex(a.lerp(b, t) * r + Vector3(0, y, 0))
		for i in 4:
			var t: float = at[i]; var u: float = at[i + 1]; var up := Vector3.UP; var lean := (out * 0.55 + up).normalized(); var side := (out + up * 0.1).normalized()
			set_.call(0.5, 0.0, 0.0, up, 0.0); set_.call(t, 0.955, 0.0, up, 0.0); set_.call(u, 0.955, 0.0, up, 0.0)
			for q in [[t, 0.955, 0.0, 0.0], [t, 0.995, -0.036, 1.0], [u, 0.995, -0.036, 1.0], [t, 0.955, 0.0, 0.0], [u, 0.995, -0.036, 1.0], [u, 0.955, 0.0, 0.0]]: set_.call(q[0], q[1], q[2], lean, q[3])
			for q in [[t, 0.995, -0.036], [t, 0.965, -0.10], [u, 0.965, -0.10], [t, 0.995, -0.036], [u, 0.965, -0.10], [u, 0.995, -0.036]]: set_.call(q[0], q[1], q[2], side, 1.0)
	st.index(); return st.commit()
## The form of one kind of piece.
static func form(k: String) -> Mesh: return core_mesh() if k == "core" else mass_mesh() if k == "mass" else slab_mesh() if k.begins_with("slab") else crag_mesh(1 if k.begins_with("cliffc") or k.begins_with("cliffm") else 3) if k.begins_with("cliff") else Models.mesh("terrain", k)
## One side of a pillar of grey rock, so many levels high: a plain net of points, along an edge, looking to -z. The ground shader gives it its shape by its place in the world (tile.gdshader, crag).
## UV.y = 1 where a course may stand out, UV2.x = 1 for the piece under the rim.
static func crag_mesh(levels: int) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_color(Color.WHITE); var xs := [-0.5, -0.32, 0.03, 0.32, 0.5]; var rows := []; var cap := 1.0 if levels == 1 else 0.0
	for l in levels: rows += [[-l * Hex.LEVEL - (0.05 if cap else 0.0), 0.0], [-(l + (0.16 if cap else 0.09)) * Hex.LEVEL, 1.0], [-(l + 0.90) * Hex.LEVEL, 0.35]]
	rows.append([-levels * Hex.LEVEL, 0.0])
	for r: Array in rows: for x: float in xs: st.set_normal(Vector3(x * 0.9, 0.0, -1.0).normalized()); st.set_uv(Vector2(x, r[1])); st.set_uv2(Vector2(cap, 0)); st.add_vertex(Vector3(x, r[0], -Hex.S3 * 0.5))
	for i in rows.size() - 1: for k in 4: var a := i * 5 + k; for q in [a, a + 5, a + 1, a + 1, a + 5, a + 6]: st.add_index(q)
	return st.commit()
static func hexagon(r: float) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_normal(Vector3.UP)
	for i in 6:
		var a := i * PI / 3.0; var b := (i + 1) * PI / 3.0
		st.add_vertex(Vector3.ZERO); st.add_vertex(Vector3(cos(a) * r, 0, sin(a) * r)); st.add_vertex(Vector3(cos(b) * r, 0, sin(b) * r))
	return st.commit()

# ------------------------------------------------------------------ road
func on_road(v: Vector2i) -> bool: return ways.has(v)
## Which edges the road crosses in each cell. The first one is where the walkers come from.
func trace() -> void:
	ways = {}; over_ways = {}
	for p: Array in road:
		for i in p.size():
			var l: Array = (over_ways if w.land.under.has(p[i]) and w.level_on(p, i) == w.h[p[i]] else ways).get_or_add(p[i], [])
			for u in ([p[i - 1]] if i > 0 else []) + ([p[i + 1]] if i < p.size() - 1 else []):
				var d := Hex.dir_to(p[i], u)
				if d >= 0 and not d in l: l.append(d)
## Call after the road, or what stands on the land, may have changed: only the hexagons that look different now are laid again.
func paving() -> void:
	if lift.is_empty() and drawn != bh.hash(): stop(); ground(); trace(); lay(PAVING, inner()); lay(NATURE, inner()); return          # a day was started again: the land goes back too
	var a := ways; var b := over_ways; trace(); var fresh := {}
	for pair in [[a, ways], [b, over_ways]]:
		for v in pair[0]: if pair[1].get(v) != pair[0][v]: fresh[v] = true
		for v in pair[1]: if not pair[0].has(v): fresh[v] = true
	if fresh: relay(PAVING, fresh.keys()); land.touch(fresh.keys(), true)
	var first := late.is_empty(); for v in around(fresh.keys()): late[v] = true
	if first and fresh: nature.call_deferred()          # grass and pebbles make way for the road
func paving_in(v: Vector2i) -> void:
	if ways.has(v): pave(v, ways[v], level(v))
	if over_ways.has(v): pave(v, over_ways[v], bh[v], true)
func pave(v: Vector2i, dirs: Array, l: int, bare := false) -> void:          ## bare: the pale slabs of the bridge are road enough, and bring their own steps
	if bare: return
	var t := turn(v, 9); var y := l * Hex.LEVEL if l != level(v) else NAN
	for d in dirs:
		var u := Hex.next(v, d)
		if level(u) == l + 1 or bh.get(u, 99) == l + 1: put("stairs", v, Hex.dir_yaw(d), Color.WHITE, y)
	if l < 0:
		if dirs: put("ford_stones", v, Hex.dir_yaw(dirs[0]))
		return
	var gap := posmod(dirs[1] - dirs[0], 6) if dirs.size() == 2 else 0
	if gap == 3: put("road_i_" + "abc"[t % 3], v, Hex.dir_yaw(dirs[t / 3 % 2]), Color.WHITE, y)
	elif gap in [2, 4]: put("road_v_" + "ab"[t % 2], v, Hex.dir_yaw(dirs[0] if gap == 2 else dirs[1]), Color.WHITE, y)
	else:
		for d in dirs: put("road_arm", v, Hex.dir_yaw(d), Color.WHITE, y)
		put("road_hub", v, t % 6 * PI / 3.0, Color.WHITE, y)

# ------------------------------------------------------------------ plants and stones
func nature(where: Array = []) -> void:
	var fresh := {}
	for v in w.occ: if not built.has(v): fresh[v] = true
	for v in built: if not w.occ.has(v): fresh[v] = true
	var snowy := fresh.keys().filter(func(u): return heaps.has(u)); if snowy: relay(GROUND, around(snowy))          # the drifts lie flat under a building
	if where: lay(NATURE, where)
	else:
		for v in around(fresh.keys()): late[v] = true
		if late: relay(NATURE, late.keys()); land.touch(late.keys(), true)
	late = {}; built = w.occ.duplicate()
	for v in w.land.crystal:
		if w.occ.has(v):
			if things.has(v): things[v].queue_free(); things.erase(v)
		else:
			if not things.has(v): things[v] = Wonders.spring(self, v); add_child(things[v]); things[v].rotation.y = things[v].get_meta("yaw")
			things[v].position = spot(v)
func nature_in(v: Vector2i) -> void:
	var f: String = w.feat.get(v, ""); var l := 0 if v in w.land.lawn else World.look(level(v)); var t := turn(v, 7); var yaw := t % 6 * PI / 3.0; var out := not bh.has(v); var way: Array = ways.get(v, [])
	if High.sort(self, v) == 2 and f == "" and not way and not w.occ.has(v) and mist.get(v, 0.0) < 0.4 and not Wonders.coated(w, v): snowy(v); return
	if out:
		if bh.has(v + Vector2i(0, -1)) or bh.has(v + Vector2i(0, -2)): return          # nothing tall between the player and the valley
		if v.y < 0 and w.land.vista and absf(Hex.centre(v).x - w.land.notch.x) < 17.5:          # the way to the kings: open ground, one group of trees
			if v in w.land.grove: put("wood_far", v, yaw)
			elif l >= 1 and l < 5 and t % 100 > 88: put("rocks_a", v, yaw)
			return
		if l >= 0 and l <= 3 and t % 100 < 42: put("wood_far", v, yaw)
		elif l >= 2 and l < 5 and t % 100 > 86: put("rocks_a", v, yaw)          # none on the snow: from afar they are only crumbs
		return
	if l < 0:
		if way: return
		for d in 6: if level(Hex.next(v, d)) >= 0 and (d in [5, 0, 1] or level(Hex.next(v, d)) == 0) and turn(v, 80 + d) % 100 < 26: put("reeds_" + "ab"[turn(v, 81 + d) % 2], v, Hex.dir_yaw(d)); break
		return
	if w.occ.has(v) or f in ["castle", "portal", "crystal", "ice", "tarn", "king"] or f in Wonders.KEPT or Wonders.coated(w, v): return
	var high := High.sort(self, v)
	if high in [1, 3] and f == "" and not way: overgrown(v, high)
	if high in [3, 4]: return          # table tops stay bare
	var beside := yard(v) if f == "" and not way and high == 0 and l < 4 and not w.wheat.has(v) else -1
	verge(v, level(v), way, f)
	if beside >= 0: put("yard_" + "ab"[int(turn(v, 142) % 5 > 2)], v, Hex.dir_yaw(beside), shade(v, 143, 0.05)); return
	if f == "" and not way and high == 0 and l < 4 and not (l < 2 and sandbank(v)): adorn(v)
	if f == "forest" and turn(v, 14) % 100 < Regions.of(w, v)[2]: put("wood_d", v, yaw, shade(v, 11, 0.06), NAN, Vector3.ZERO, Vector2i(-99, -99), 1.0 + Regions.leaves(w, v), 1.15 + turn(v, 13) % 30 / 100.0); put("floor_a", v, yaw)          # a leafy tree among the firs, in the colour of its region
	elif f == "forest": put("wood_" + look3(v, t / 7), v, yaw, shade(v, 11, 0.05) * (0.93 + 0.14 * (noise.get_noise_2d(v.x * 0.8, v.y * 0.9 + 30.0) + 0.5)), NAN, Vector3.ZERO, Vector2i(-99, -99), 0.0, 1.30 + turn(v, 13) % 30 / 100.0); put("floor_" + "ab"[t / 49 % 2], v, yaw)
	elif f == "rocks": put("rocks_" + "ab"[t / 7 % 2], v, yaw)
	elif f != "" or way: return
	elif l < 2 and sandbank(v): put("dune_" + "ab"[t / 100 % 2], v, yaw)
	elif l < 2 and t % 100 < 52: put("green_" + (GREEN[posmod(t / 100 % 3 + chunk_of(v).x * 3 + chunk_of(v).y * 5, 10)] if t % 100 < 24 else "ef"[t / 100 % 2]), v, yaw)
	elif l == 2 and t % 100 < 40: put("straw_" + "abc"[t / 100 % 3], v, yaw)
	elif l == 3 and t % 100 < 40: put("dry_a", v, yaw)
## Whoever lives in a tower, a farm or the castle wears down the ground at its foot, and leaves things there: most hexagons beside a building get a patch of bare earth at its edge, some with stakes and crates on it (art/charm.py: one batch more in a chunk, two at most). The building's side, or -1. Gone when the building goes, or when something is built here.
func yard(v: Vector2i) -> int:
	if turn(v, 140) % 100 >= 72: return -1
	var by := range(6).filter(func(d): var u := Hex.next(v, d); return (w.occ.has(u) or w.feat.get(u, "") == "castle") and level(u) == level(v)); return by[turn(v, 141) % by.size()] if by else -1
## Life at the edges, never in the open: drifts of flowers in the accent of the region, and one of its things (regions.gd) at the foot of a wall. The middle of the hexagon stays free, and everything goes when something is built there.
func adorn(v: Vector2i) -> void:
	var feet := []; var rims := []; var h := turn(v, 101)
	for d in 6:
		var u := Hex.next(v, d)
		if not known(u) or w.occ.has(u) or ways.has(u): continue
		var up := level(u) - level(v)
		if up > 0: feet.append(d)
		elif up < 0 and d != 3: rims.append(d)          # never before the face of a drop that looks at the player
	if feet.is_empty() and rims.is_empty(): return
	var face := Regions.of(w, v); var drift := noise.get_noise_2d(v.x * 0.75 + 11.0, v.y * 0.85 + v.x * 0.42 - 25.0)          # flowers come in long drifts, with bare stretches between
	var lush := noise.get_noise_2d(v.x * 0.9 - 70.0, v.y * 1.0 + v.x * 0.5 + 9.0)          # things stand in groups too: few places, but full ones
	if feet and h % 100 < (64 if lush > 0.10 else 7):
		var d: int = feet[h / 100 % feet.size()]; var kind: String = face[3][(chunk_of(v).x + chunk_of(v).y) & 1 if face[3].size() > 1 and h / 700 % 100 < 80 else 0]
		if kind == "relic": kind = "relic_" + "abc"[posmod(chunk_of(v).x * 2 + chunk_of(v).y, 3)] if h / 1000 % 100 < 30 else "hedge_a"          # ruins stay rare
		else: kind += "_a"
		put(kind, v, Hex.dir_yaw(d), shade(v, 102, 0.06), NAN, Vector3.ZERO, Vector2i(-99, -99), 1.0 + face[0], 0.9 + h / 5000 % 40 / 100.0); feet.erase(d)
	if drift < 0.06 or range(6).any(func(d): return ways.has(Hex.next(v, d))): return          # no flowers beside the road: there the enemies walk, and they must stand out
	var most := 1 + int(drift > 0.16)
	for d in feet + rims:
		if most <= 0: return
		if turn(v, 103 + d) % 100 < 72: most -= 1; put("blossom_a", v, Hex.dir_yaw(d), shade(v, 104, 0.05), NAN, Vector3.ZERO, Vector2i(-99, -99), 1.0 + face[0], 0.9 + turn(v, 105 + d) % 40 / 100.0)
## Grass creeps in over the rim of bare rock, here and there.
func overgrown(v: Vector2i, high: int) -> void:
	if level(v) > 9 or noise.get_noise_2d(v.x + 60.0, v.y * 1.1 + v.x * 0.5) < -0.05: return
	for d in 6:
		var u := Hex.next(v, d)
		if d == 3 or not known(u) or level(u) >= level(v) or turn(v, 120 + d) % 100 > (34 if d in [5, 0, 1] else 16): continue
		put("fringe_" + ("straw_a" if high == 3 else "a"), v, Hex.dir_yaw(d), shade(v, 121, 0.08) * (Color.WHITE if high == 3 else Color(0.92, 0.90, 0.80)), NAN, Vector3.ZERO, Vector2i.ZERO, 0.0, 0.8)
## Now and then a dead tree, a tip of rock or dry grass pokes out of the snow. Most of it lies bare. They stand on the snow as it swells (High.corners).
func poked(v: Vector2i) -> String:
	var t := turn(v, 17) % 1000; var few := noise.get_noise_2d(v.x * 0.9 + 70.0, v.y * 0.9 + v.x * 0.45)
	return "snag_" + "ab"[turn(v, 18) % 2] if t < (75 if few > 0.12 else 12) else "tip_" + "ab"[turn(v, 19) % 2] if t > 925 else ""
func snowy(v: Vector2i) -> void:
	var k := poked(v)
	if k: put(k, v, turn(v, 20) % 360 * PI / 180.0, Color.WHITE, NAN, Vector3(0, High.middle(self, v), 0), Vector2i(-99, -99), 0.0, 0.85 + turn(v, 21) % 40 / 100.0)
## Grass leans over edges where the land drops, on two or three edges at most and never over the road; stones gather under cliffs.
func verge(v: Vector2i, l: int, way: Array, f: String) -> void:
	var drops := []; var h := turn(v, 31)
	for d in 6:
		var u := Hex.next(v, d)
		if d in way or not known(u): continue
		var lu := level(u)
		if lu < l: drops.append(d)
		elif World.look(lu) >= 3 and lu - l >= 2 and turn(v, 90 + d) % 100 < (20 if High.sort(self, u) else 55) and High.sort(self, v) != 2 and f == "" and not d in way: put("scree_" + ("cd" if High.sort(self, u) > 0 and lu - l > 2 else "ab")[turn(v, 91 + d) % 2], v, Hex.dir_yaw(d))
	l = 0 if v in w.land.lawn else World.look(l)
	if l == 3 and f != "marshal" and not drops.is_empty():             # moss grown over the rim, on one edge or two
		var near := drops.filter(func(e): return e in [2, 3, 4]); var from := near if near else drops; var d: int = from[h / 7 % from.size()]
		if h % 100 < 66: put("moss_" + "ab"[h / 100 % 2], v, Hex.dir_yaw(d), shade(v, 8, 0.08))
		if h % 100 < 34 and from.size() > 1: put("moss_" + "ba"[h / 100 % 2], v, Hex.dir_yaw(from[(h / 7 + 1) % from.size()]), shade(v, 9, 0.08))
	if l > 2 or drops.is_empty() or f == "marshal" or h % 100 > 80 or (l < 2 and sandbank(v)): return
	drops.sort_custom(func(a, b): return (a + 1) % 6 < (b + 1) % 6)              # far edges first (5, 0, 1): there the grass hides nothing
	var most := 1 + h / 100 % 2 if l == 2 else 2 + h / 100 % 2; var tint := tints[l] * shade(v, 3, 0.05) if l < 2 else shade(v, 3, 0.06)
	for d in drops:
		if d == 3 or (d in [2, 4] and turn(v, 95 + d) % 100 > 45) or w.occ.has(Hex.next(v, d)) or ways.has(Hex.next(v, d)): continue          # never before the foot of a tower or the road
		if most <= 0: break
		most -= 1; put("fringe_" + ("straw_" + "ab"[turn(v, 96 + d) % 2] if l == 2 else "abc"[turn(v, 96 + d) % 3]), v, Hex.dir_yaw(d), tint, NAN, Vector3.ZERO, Vector2i.ZERO, 0.0, 0.62 if l == 2 and d in [5, 0, 1] else 1.0)

# ------------------------------------------------------------------ moving land
## Shows a height change: the hexagon grinds up or down over half a second, and all that lies on it goes along.
func shift(v: Vector2i, done: Callable) -> void:
	var from := y_of(v); var old: int = bh[v]; bh[v] = w.h[v]; was[v] = maxi(old, was.get(v, -9))
	var gap: float = from - bh[v] * Hex.LEVEL; lift[v] = gap; trace(); var near := around([v]); var all := drifts(near)
	var props := near + all.filter(func(u): return not u in near and poked(u) != "")          # what stands in the snow goes up and down with it
	for g in [GROUND, PAVING, NATURE]: relay(g, all if g == GROUND else props if g == NATURE else near)
	settle(v, near); drawn = bh.hash(); var tw := create_tween(); moving = moving.filter(func(t): return t.is_running()); moving.append(tw)
	tw.tween_method(func(x: float): ride(v, x); done.call(false), gap, 0.0, 0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func():
		lift.erase(v); was.erase(v); movers.erase(v); settle(v, near); done.call(true)
		for g in [GROUND, PAVING, NATURE]: tidy.append([g, all if g == GROUND else props if g == NATURE else near]))          # nothing looks different: the spare pieces below its rim go away one frame after another
func stop() -> void:
	for t: Tween in moving: t.kill()
	moving.clear(); lift.clear(); was.clear(); movers.clear(); tidy.clear()
func ride(v: Vector2i, x: float) -> void:
	lift[v] = x; land.touch([v])
	for l: Array in movers.get(v, {}).values():
		for m in l: var tr: Transform3D = m[2]; tr.origin.y += x; m[0].set_instance_transform(m[1], tr)
	if things.has(v): things[v].position = spot(v)
func settle(v: Vector2i, near: Array) -> void:
	if soaked(v) != damp.has(v): water()
	land.touch(near, true)
	if things.has(v): things[v].position = spot(v)
func _process(_dt: float) -> void:
	if tidy: var job: Array = tidy.pop_front(); relay(job[0], job[1])
