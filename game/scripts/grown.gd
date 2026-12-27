class_name Grown
extends Scenery
## The land of a run that grows: draws it, lets new pieces rise out of the mist, and never holds the game up. It takes Scenery's place in such a run:
##     var o := Grown.open(saved or Grow.new(seed)); w = o.world; board = Grown.Ground.new(); add_child(board); board.setup(w); scenery = Grown.new(); add_child(scenery); scenery.extra = o.extra; scenery.setup(board, light)
##     scenery.add(piece, roads)          piece: what Grow.add() gave; roads(world) -> the paths the paving follows, asked on the thread with the new world. No orders while scenery.busy; "taken" when world and board know the new land, "risen" when it stands.
## How: a thread works out everything (Draft, a board nobody sees), the main thread only hands finished lists to the graphics card, a few milliseconds a frame. The rising itself is done by the shaders (rise.gdshaderinc) from one clock.
signal taken(piece)
signal risen(piece)
signal refused                          ## grow(): this card does not fit there
const PACE := 25.0                      ## the wave runs so many units a second (also in rise.gdshaderinc)
const LENGTH := 2.6                     ## seconds from the first column to the last tree
const HEAD := 0.34                      ## the wave begins this many seconds from the mouth: something moves at once
const GATHER := 0.40                    ## seconds the mist gathers before
const BUDGET := 2200                    ## microseconds a frame for handing over
const ALONE := ["_swap", "_picture", "_marks", "_country_now", "_hill"]          ## dear steps get a frame of their own
const CARVED := 0.70                    ## hexagons that lie deeper in the mist than this are plain columns always (also in rise.gdshaderinc)
const LASTING := 2.7                    ## stairs and stepping stones: drawn at every distance (tile.gdshader); the road itself is painted on the plain columns
const STONES := -0.58                   ## stepping stones in high water stand so much below the ground beside it
const RINGS := 8                        ## of misty land, as Grow gives them
const THICK := 0.72                     ## from here on the snow behind the ridges becomes see-through (also in snowfield.gdshaderinc)
const STEEP := 1.9                      ## and how much it may rise from one point to the next
const STEP := 4.0                       ## mesh of the country behind the ridges
const SITE := 38.0                      ## one mountain at most in a square of this size
const LOOKS := ["turf_a", Board.EARTH, High.GRANITE, "snowflat_a", High.SAND, "ice_a", "bed_a"]          ## a model whose mean it is, or the colour itself
const SIDES := ["wall_loam_a", "rust_a", "cliff3_a", "cliff3_a", "cliff3_b", "icewall_a", "bed_a"]
var extra := {}                         ## what Land has no list for: {"brook": [cells], ...} of all pieces (Grow.Piece.extra)
var busy := false
var num := 0                            ## pieces added since setup()
var holders := {}                       ## chunk -> the node that holds its carved hexagons
var fars := {}                          ## chunk -> its plain columns
var woods := {}                         ## chunk -> its far trees
var airs := {}                          ## chunk -> its columns deep in the mist
var torrents := {}                      ## place -> [its falls, the nodes that draw them]
var hills := {}                         ## site -> [mesh, x, z, radius, height, how far gone]
var stage_ := 0                         ## 0 nothing, 1 mist gathers and the thread works, 2 handing over, 3 it rises
var clock := 0.0
var hurry := false                      ## skip() was called
var ask := {}                           ## what grow() is waiting for
var job := {}
var task := -1
var todo: Array = []
var mats: Array[ShaderMaterial] = []    ## all that rise
var tones: Array[Color] = []
var flanks := PackedVector3Array()
var far_mat: ShaderMaterial; var air_mat: ShaderMaterial; var field_mat: ShaderMaterial; var field_air: ShaderMaterial
var field := MeshInstance3D.new()
var crags := MultiMeshInstance3D.new()   ## single columns in the snow behind the ridges
var crag_mat: ShaderMaterial
var billows := MultiMeshInstance3D.new()
var under: MeshInstance3D
var sheets: Array[MeshInstance3D] = []
var wild := Fill.new()                  ## woods, old walls and falling water on the land nobody needs
var ran := []                           ## steps of the last frames, for the tests
var slow := [0, ""]                     ## the dearest single step of handing over so far, for the tests
static var _mesh := {}
static func stone(k: String) -> Mesh:
	if not _mesh.has("#" + k): _mesh["#" + k] = Models.mesh("landmarks", k)
	return _mesh["#" + k]
const SHAPES := ["king_a", "king_b", "mount_a", "mount_b", "mount_c", "mount_d", "puff", "icefall"]
static var _early := []
## Reads the models of the land from the disk on other threads. Call it as early as you like (title, choice of the commander): setup() then has 3 s less to do.
static func prepare() -> void:
	if _early: return
	for k in ResourceLoader.list_directory("res://assets/terrain"): if k.ends_with(".glb"): _early.append("res://assets/terrain/" + k)
	for k in SHAPES: _early.append("res://assets/landmarks/%s.glb" % k)
	for k in ResourceLoader.list_directory("res://assets/wonders"): if k.ends_with(".glb"): _early.append("res://assets/wonders/" + k)
	if DisplayServer.get_name() == "headless": return          # the drawer without a picture keeps its meshes in a list that two threads break: a check crashed there now and then
	for p in _early: if ResourceLoader.exists(p): ResourceLoader.load_threaded_request(p, "", true)
static func model(k: String) -> Mesh:
	if not _mesh.has(k): _mesh[k] = Board.form(k)
	return _mesh[k]

# ==================================================================== the board of a growing land
## A Board that keeps every chunk under a node of its own and takes the misty land from the generator.
## High water is the river once more, so many levels higher: its ground lies one level deeper than what one walks on (sunk), with the river's own bed, shores, reeds and surface. Where the land beside it is lower, a grassy bank holds it. So digging beside a lake needs no rule of its own.
class Ground extends Board:
	var hold := {}                      # chunk -> node of what is only seen from near
	var lanes_ := {}                    # chunk -> node of the road: it is seen from everywhere
	var wet := {}                       # high brooks and lakes -> level of their water
	var torrents: Array = []            # all falls as they are drawn: {top, foot, wide}
	var brink := {}                     # wet cell -> the edges (one bit each) where it falls down
	var fars := {}                      # chunk -> its plain columns (Grown.fars)
	var wild := {}                      # crags nobody needs: trees may stand there (fill.gd)
	var home := {}                      # cell outside -> the nearest one inside, whose kind of land it takes after
	var old := {}                       # cell -> [[model, turn, size, moved by], ...]: old walls and stones there
	var spills: Array = []              # water that falls there, as in land.falls
	var dry: Array = []                 # hexagons that were dug since: what fell there falls no more
	const POCKET := 0.15
	var tones: Array[Color] = []
	func _init() -> void: land.queue_free(); land = HighMap.new(); waves.queue_free(); waves = Crests.new()
	func outline() -> void:
		mist = {}; outer = {}; chunks = {}; sunk = w.land.under.duplicate(); var front: Array = bh.keys(); var out: Dictionary = w.land.beyond
		for v in w.land.tarn: sunk[v] = w.land.tarn_level[v] - 1
		for v in wet: sunk[v] = wet[v] - 1
		for d in range(1, Grown.RINGS + 3):
			var next := []
			for v: Vector2i in front:
				for k in 6: var u := Hex.next(v, k); if out.has(u) and not outer.has(u) and not bh.has(u): outer[u] = out[u]; mist[u] = float(d); next.append(u)
			front = next
		var ring_ := mist.duplicate(); var tall := outer.duplicate()          # a shelf in a ridge stands as clear as the ridge behind it
		for i in 3:
			var was_ := tall.duplicate(); for v: Vector2i in outer: for k in 6: tall[v] = maxi(tall[v], was_.get(Hex.next(v, k), -9))
		for v: Vector2i in outer:
			var d := int(mist[v]); mist[v] = Grown.hazy(maxi(outer[v], tall[v] - 1) if outer[v] > 2 else outer[v], d)
			var o: int = outer[v]; if o > 3: outer[v] = maxi(o - roundi(maxf(d - lerpf(1.0, 3.0, smoothstep(5.0, 9.0, o)), 0.0) * 1.2), 3)          # ridges sink where they end, they do not stop as a wall
		var shelf := {}          # behind the first rows snow lies in broad shelves two levels high. Single steps all over it look like scratches from above
		for v: Vector2i in outer:
			if ring_[v] < 3.0 or outer[v] < 6: continue
			var sum: float = 2.0 * outer[v]; var n := 2.0; for k in 6: var o: int = outer.get(Hex.next(v, k), 0); if o >= 6: sum += o; n += 1.0
			shelf[v] = maxi(roundi(sum / n / 2.0) * 2, 6)
		outer.merge(shelf, true)
		var open: Array[Vector2i] = []; var seen := {}          # mist comes in from outside, over low land. A hollow that it cannot reach lies clear, else white holes stay in the finished valley
		for v: Vector2i in outer: if out[v] < 4: for k in 6: var u := Hex.next(v, k); if not outer.has(u) and not bh.has(u): open.append(v); seen[v] = true; break
		for v in open: for k in 6: var u := Hex.next(v, k); if outer.has(u) and out[u] < 4 and not seen.has(u): seen[u] = true; open.append(u)
		for v: Vector2i in outer: if out[v] < 4 and not seen.has(v): mist[v] = minf(mist[v], POCKET)
		for v: Vector2i in bh.keys() + outer.keys(): (chunks.get_or_add(chunk_of(v), []) as Array).append(v)
	func rebuild() -> void: pass          # Grown lays it
	func holder(ch: Vector3i, road_ := false) -> Node3D:
		var all := lanes_ if road_ else hold
		if not all.has(ch): all[ch] = Node3D.new(); add_child(all[ch])
		return all[ch]
	func batch(ch: Vector3i, set_: Dictionary, k: String) -> MultiMesh:
		if set_.has(k): set_[k].visible = true; return set_[k].multimesh
		var head := k.get_slice("_", 0); var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Fill.model(k); mi.multimesh = mm; mi.material_override = plant_mat if head in PLANTS or head in Fill.OLD else tile_mat
		if not head in SHADOW and not head in Fill.OLD or ch.z == 1: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif k == "mass": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		if head in PAVED: mi.lod_bias = 4.0          # its simpler forms have holes, and grown land is seen from further away
		if SMALL.has(head): mi.visibility_range_end = SMALL[head]; mi.visibility_range_end_margin = 2.0
		holder(ch, head in PAVED).add_child(mi); set_[k] = mi; who[mm] = PackedInt32Array(); return mm
	func piece(key: Array, mm: MultiMesh, i: int, l: Array, k: String) -> void:
		super(key, mm, i, l, k)
		if k == "stairs" or k == "ford_stones": var c := mm.get_instance_custom_data(i); c.g = Grown.LASTING; mm.set_instance_custom_data(i, c)
	func paving() -> void:
		var old := ways; super()
		var fresh := {}; for pair in [[old, ways], [ways, old]]: for v in pair[0]: if pair[1].get(v) != pair[0][v]: fresh[v] = true
		recolumn(fresh.keys())
	func into(group: int, v: Vector2i) -> void: if bh.has(v) or mist.get(v, 0.0) < Grown.CARVED: super(group, v)
	func aloft(v: Vector2i) -> bool: return wet.has(v) and wet[v] > 0          # at level 0 it is the river itself
	func deep(v: Vector2i) -> bool:
		for k in 6: if wet.get(Hex.next(v, k), -9) != wet[v]: return false
		return true
	func ground_in(v: Vector2i) -> void:
		if not aloft(v): super(v); return
		var l := level(v); var t := turn(v); var c := Hex.centre(v); var y: float = wet[v] * Hex.LEVEL; var high := -float(wet[v]); var tone := shade(v, 5, 0.04)
		put("bed_" + look3(v, 0, 1), v, t % 6 * PI / 3.0, Color.WHITE, NAN, Vector3.ZERO, Vector2i(-99, -99), high)
		_lists.get_or_add("mass", []).append([Transform3D(Basis.from_scale(Vector3(1, l * Hex.LEVEL + 2.66, 1)), Vector3(c.x, -2.7, c.y)), Color.WHITE, v, 0.0, 0.0])
		for d in 6:
			var u := Hex.next(v, d)
			if not known(u) or wet.get(u, -9) == wet[v]: continue
			var lu := level(u); var yaw := Hex.dir_yaw(d); var dry := func(e: int) -> bool: return wet.get(Hex.next(v, e % 6), -9) != wet[v]
			for k in maxi(l - mini(lu, was.get(u, 99)) + int(was.has(u)), 0): if k % 3 == 0: put("cliffrock_3", v, yaw, Color.WHITE, NAN, Vector3(0, -k * Hex.LEVEL, 0), Vector2i(-99, -99), side_code(v, d, l - lu) + 1 + k / 3)
			if brink.get(v, 0) >> d & 1: put("bank_a", v, yaw, tone, y - 0.33); continue          # here it falls: only a sill under the water
			put("shore_%s%s_%s" % ["i" if dry.call(d + 5) else "o", "i" if dry.call(d + 1) else "o", "ab"[turn(v, 60 + d) % 2]], v, yaw, Color.WHITE, y, Vector3.ZERO, u if lu >= wet[v] else Vector2i(-99, -99), high)
			if lu < wet[v] or was.has(u): put("lip_" + look3(v, t), v, yaw, tints[World.look(wet[v])] if World.look(wet[v]) < 3 else tints[0], y); put("bank_" + look3(v, t), v, yaw, tone, y)
	func pave(v: Vector2i, dirs: Array, l: int, bare := false) -> void:
		if not aloft(v) or bare: super(v, dirs, l, bare); return
		for d in dirs: if (wet[Hex.next(v, d)] if wet.has(Hex.next(v, d)) else level(Hex.next(v, d))) == wet[v] + 1: put("stairs", v, Hex.dir_yaw(d), Color.WHITE, wet[v] * Hex.LEVEL - 0.05)
		if dirs: put("ford_stones", v, Hex.dir_yaw(dirs[0]), Color.WHITE, wet[v] * Hex.LEVEL + Grown.STONES)
	func nature_in(v: Vector2i) -> void:
		if not bh.has(v): return          # the land outside is the business of fill.gd
		if not aloft(v):
			if High.sort(self, v) in [1, 2, 3] and not w.occ.has(v) and not w.feat.has(v) and not ways.has(v) and not Wonders.coated(w, v): Fill.rock(self, v)
			super(v); return
		if ways.has(v) or w.occ.has(v): return
		for d in 6:
			var u := Hex.next(v, d)
			if not wet.has(u) and level(u) >= wet[v] and (d in [5, 0, 1] or level(u) == wet[v]) and turn(v, 80 + d) % 100 < 26: put("reeds_" + "ab"[turn(v, 81 + d) % 2], v, Hex.dir_yaw(d), Color.WHITE, (wet[v] - 1) * Hex.LEVEL); break
	func soaked(v: Vector2i) -> bool: return wet.has(v) or super(v)
	func pond(v: Vector2i) -> int: return maxi(wet[v], 0) if wet.has(v) else super(v)
	func surface(v: Vector2i) -> float: return Hex.WATER + maxf(wet.get(v, 0), 0.0) * Hex.LEVEL          # how high the water stands there
	func flag(_v: Vector2i, m: float) -> float: return minf(m, 0.98)
	## All water, river and lakes, as one list for the card.
	func waters(num := 0, fresh := {}) -> PackedFloat32Array:
		var a := PackedFloat32Array(); damp = {}
		for src: Dictionary in [bh, outer]: for v: Vector2i in src: if soaked(v): damp[v] = true; var c := Hex.centre(v); a.append_array([1.0, 0.0, 0.0, c.x, 0.0, 1.0, 0.0, surface(v), 0.0, 0.0, 1.0, c.y, mist.get(v, 0.0), float(num) if fresh.has(v) else 0.0, 0.0, 0.0])
		return a
	func water() -> void:
		if not water_mi: super()
		var a := waters(); Grown.fill(water_mi.multimesh, a, a.size() / 16, a.size() / 16)
	## One hexagon as it is seen from afar: a plain column. 20 numbers for the card.
	func column(v: Vector2i) -> PackedFloat32Array:
		var a := PackedFloat32Array(); a.resize(20); var h := level(v); var c := Hex.centre(v); var s := High.sort(self, v); var f := 0 if v in w.land.lawn else World.look(h); var up := aloft(v); var what: int = 6 if h < 0 or up else [0, 2, 3, 4, 5, 0][s] if s else 1 if f == 3 else 0; var tint := tones[what] * shade(v, 3, 0.04); var top: float = h * Hex.LEVEL + lift.get(v, 0.0)
		if what == 0 and s == 0: tint *= tints[f]
		if up: for d in 6: var u := Hex.next(v, d); if known(u) and level(u) < h: top = wet[v] * Hex.LEVEL + Hex.WATER - 0.16; break          # the bank that holds the water
		a[0] = 1.0; a[3] = c.x; a[5] = top + 2.66; a[7] = -2.7; a[10] = 1.0; a[11] = c.y; a[12] = tint.r; a[13] = tint.g; a[14] = tint.b; a[15] = 1.0; a[16] = flag(v, mist.get(v, 0.0)); a[17] = what; a[18] = float(brow(v) & (Brow.BUILT - 1)); if ways.has(v): a[19] = 2.0; for d: int in ways[v]: a[19] += float(4 << d)
		return a
	## The player has changed these hexagons: their plain columns too.
	func recolumn(cells: Array) -> void:
		for v: Vector2i in cells:
			var ch := chunk_of(v)
			if not fars.has(ch): continue
			var i: int = (chunks[ch] as Array).find(v) if ch.z == 0 else -1; var a := column(v); var mm: MultiMesh = fars[ch].multimesh
			if i >= 0 and i < mm.instance_count: mm.set_instance_transform(i, Transform3D(Basis(Vector3(a[0], 0, 0), Vector3(0, a[5], 0), Vector3(0, 0, a[10])), Vector3(a[3], a[7], a[11]))); mm.set_instance_color(i, Color(a[12], a[13], a[14])); mm.set_instance_custom_data(i, Color(a[16], a[17], a[18], a[19]))
	## A dug lake or brook bed is water still, at its new height, and dry land once it is raised above the height it was made with; all water beside a hole keeps its height behind a bank.
	func shift(v: Vector2i, done: Callable) -> void:
		dry.append(v); if wet.has(v) or w.brook.has(v): wet[v] = w.h[v]; sunk[v] = w.h[v] - 1; if w.h[v] < 0 or w.h[v] > w.land.h[v]: wet.erase(v); sunk.erase(v)
		super(v, done); if wet.has(v): water()
		recolumn(around([v]))
	func ride(v: Vector2i, x: float) -> void: super(v, x); recolumn([v])
## How misty a hexagon nobody owns is, d rings out: ridges stand clear and sink into the light where they end, open low land fades at once.
static func hazy(l: int, d: int) -> float: return 0.98 * lerpf(smoothstep(0.0, 5.5, d), smoothstep(3.6, 8.4, d), smoothstep(4.0, 8.0, l))

## The land map with the high water in it: for shores, depth, current, stones and wakes it is all one water.
class HighMap extends LandMap:
	var aloft := {}                     # high water -> its level
	var drains := {}                    # where high water leaves
	func _dot(v: Vector2i) -> void:
		var g := b as Ground
		if not g.aloft(v): super(v); return
		var f: Vector2 = current.get(v, Vector2.ZERO); _img.set_pixelv(v - first, Color(-1.4 if g.deep(v) else -0.7, b.mist.get(v, 0.0), f.x, f.y))
	func _wade() -> bool:
		var g := b as Ground; var wet := []; _deep = {}; aloft = {}
		for src: Dictionary in [b.bh, b.outer]:
			for v: Vector2i in src:
				var l := b.level(v)
				if g.aloft(v): wet.append(v); _deep[v] = 2 if g.deep(v) else 1; aloft[v] = g.wet[v]
				elif l < 0: wet.append(v); _deep[v] = mini(-l, 2)
		if wet == _wet and _still == 0: return false
		_wet = wet; _lo = 999; _hi = -999; _beside = {}; _springs = {}; drains = {}
		for v: Vector2i in wet: if not aloft.has(v): _lo = mini(_lo, v.y); _hi = maxi(_hi, v.y)
		for f: Dictionary in g.torrents:
			for d in range(-1, 6): _springs[f.foot if d < 0 else Hex.next(f.foot, d)] = true          # a fall brings water of its own
			if aloft.has(f.top): drains[f.top] = 0
		for v: Vector2i in wet:
			var l := []
			for d in 6: var u := Hex.next(v, d); if _deep.has(u) and aloft.get(u, -1) == aloft.get(v, -1): l.append([u, d, (1.0 if _deep[v] > 1 else 0.45) * (1.0 if _deep[u] > 1 else 0.45)])
			_beside[v] = l
			if not push.has(v): push[v] = 1.0 - float(v.y - _lo) / maxf(1.0, _hi - _lo) if not aloft.has(v) else 0.5
		var seen := {}          # high water without a fall that feeds it comes from its furthest corner
		for v: Vector2i in drains.keys():
			if seen.has(v): continue
			var open := [v]; seen[v] = true; var fed := false
			for u: Vector2i in open: fed = fed or _springs.has(u) and not drains.has(u); for e in _beside[u]: if not seen.has(e[0]): seen[e[0]] = true; open.append(e[0])
			if not fed and open.size() > 1: _springs[open[-1]] = true
		return true
	func _round() -> void:
		for v: Vector2i in _wet:
			var up := aloft.has(v)
			if drains.has(v) or not up and v.y == _hi: push[v] = 0.0; continue
			if _springs.has(v) or not up and v.y == _lo: push[v] = 1.0; continue
			var s := 0.0; var n := 0.0
			for e in _beside[v]: s += push[e[0]] * e[2]; n += e[2]
			if n > 0.0: push[v] = lerpf(push[v], s / n, 1.65)
	func _stone(mm: MultiMesh, n: String, i: int, id: int) -> void:
		var t := mm.get_instance_transform(i); var low: float = maxf((b as Ground).wet.get(Vector2i(id % 8192 - 4096, id / 8192 - 4096), 0), 0.0) * Hex.LEVEL
		if low == 0.0: super(mm, n, i, id); return
		var a := PackedFloat32Array(); a.resize(12); for k in 3: a[k * 4] = t.basis.x[k]; a[k * 4 + 1] = t.basis.y[k]; a[k * 4 + 2] = t.basis.z[k]; a[k * 4 + 3] = t.origin[k]
		Grown.stone_in(stones, a, 0, n, id, LandMap._cuts, low)
## Crests stay on the river.
class Crests extends Waves:
	func _land_moved() -> void:
		var m := land as HighMap; var up := {}; for v in m.aloft: if m.current.has(v): up[v] = m.current[v]; m.current.erase(v)
		super(); m.current.merge(up)

## A board that is never seen: it works out on a thread what the pieces of the true one will be.
class Draft extends Ground:
	var num := 0
	var fresh := {}                     # hexagons that are new or look different: they rise
	var packs := []                     # [chunk, group, {kind: [list for the card, owners, room]}]
	var plain := {}                     # chunk -> [list for the card, how many, list of far trees, how many, list of what melts into the mist, how many]
	func over_with() -> void: land.queue_free(); waves.queue_free(); queue_free()
	func flag(v: Vector2i, m: float) -> float: return (float(-num) if m <= 0.0 else num + minf(m, 0.98)) if fresh.has(v) else minf(m, 0.98)
	func flush(ch: Vector3i, group: int) -> void:
		var set_ := {}
		for k: String in _lists:
			var l: Array = _lists[k]; var n := l.size(); var room := n + (0 if ch.z else 8 + n / 8); var a := PackedFloat32Array(); a.resize(room * 20); var owners := PackedInt32Array(); owners.resize(n); var head := k.get_slice("_", 0); var o := 0
			var paved_ := (2.6 if head == "road" else Grown.LASTING) if head in PAVED else 0.0; var kind: float = 1.0 if head in GRASSY else High.KIND.get(head, 0.0)
			for i in n:
				var q: Array = l[i]; var tr: Transform3D = q[0]; var x := tr.basis.x; var y := tr.basis.y; var z := tr.basis.z; var p := tr.origin; var c: Color = q[1]; var own: Vector2i = q[5] if q.size() > 5 else q[2]
				a[o] = x.x; a[o + 1] = y.x; a[o + 2] = z.x; a[o + 3] = p.x; a[o + 4] = x.y; a[o + 5] = y.y; a[o + 6] = z.y; a[o + 7] = p.y; a[o + 8] = x.z; a[o + 9] = y.z; a[o + 10] = z.z; a[o + 11] = p.z
				a[o + 12] = c.r; a[o + 13] = c.g; a[o + 14] = c.b; a[o + 15] = c.a; a[o + 16] = flag(own, q[3]); a[o + 17] = paved_ if k == "stairs" or k == "ford_stones" else browed(own, head); a[o + 18] = q[4]; a[o + 19] = kind; owners[i] = Board.key_of(own); o += 20
			set_[k] = [a, owners, room]
		packs.append([ch, group, set_]); _lists = {}
	## The same chunk seen from afar: one column for each hexagon, a few plain trees.
	func columns(ch: Vector3i) -> void:
		var l: Array = chunks[ch]; var a := PackedFloat32Array(); var t := PackedFloat32Array(); var x := PackedFloat32Array()
		for v: Vector2i in l:
			var h := level(v); var r := turn(v, 7)
			if bh.has(v) or mist.get(v, 0.0) < Grown.CARVED: a.append_array(column(v))
			else: x.append_array(column(v))
			if bh.has(v) and (w.feat.get(v, "") == "forest" or wild.has(v) and not w.occ.has(v) and not old.has(v) and Fill.woody(self, v) > Fill.edge_of(Fill.kind_of(w, v), h >= 10) and Fill.tall(self, v) > 1.5):
				var c := Hex.centre(v); var k := Basis(Vector3.UP, r % 6 * PI / 3.0); t.append_array([k.x.x, k.y.x, k.z.x, c.x, k.x.y, k.y.y, k.z.y, h * Hex.LEVEL, k.x.z, k.y.z, k.z.z, c.y, 1.0, 1.0, 1.0, 1.0, flag(v, mist.get(v, 0.0)), -1.0 if bh.has(v) or mist.get(v, 0.0) < Grown.CARVED else -2.0, 0.0, 0.0])
		plain[ch] = [a, a.size() / 20, t, t.size() / 20, x, x.size() / 20]

# ==================================================================== a run from its beginning
## Everything a run needs to be shown: {grow, world, extra}. from: a new Grow, or what Grow.save() gave (then all pieces are laid again).
static func open(from: Variant) -> Dictionary:
	var g: Grow = from if from is Grow else Grow.begin(from); Fill.salt = g.seed_; var w := World.new(g.first.land); var x := {}; note(x, g.first)
	if not from is Grow:
		for c: Array in from.log:
			var p := g.add(c[0], int(c[1]), int(c[2]), int(c[3])); if p == null: return {}
			Grow.join(w, p); note(x, p)
	return {"grow": g, "world": w, "extra": x}
static func note(x: Dictionary, p: Grow.Piece) -> void:
	(x.get_or_add("pieces", []) as Array).append(p.closed)          # how many there are, also after a save: the first level is one of them
	for k in p.extra: (x.get_or_add(k, []) as Array).append_array(p.extra[k])

func setup(board: Board, lamps: Node3D = null) -> void:
	prepare(); b = board; light = lamps; name = "Scenery"; var l: Land = b.w.land; stand = Vector2(l.stand.x, l.stand.z); ground = Rect2(l.box.position - Vector2(1.0, 0.9), l.box.size + Vector2(2.0, 1.8))
	for k: Variant in LOOKS: tones.append(k.srgb_to_linear() if k is Color else _mean(model(k), true))
	for k: String in SIDES: var c := _mean(model(k), false); flanks.append(Vector3(c.r, c.g, c.b))
	far_mat = b.land.material("far"); air_mat = b.land.material("far_air"); for m in [far_mat, air_mat]: m.set_shader_parameter("sides", flanks); m.set_shader_parameter("gravel", load("res://assets/water/gravel.png"))
	(b as Ground).tones = tones; (b as Ground).fars = fars; field_mat = b.land.material("snowfield"); field_air = b.land.material("snowfield_air", -3)
	crag_mat = b.land.material("far"); crag_mat.set_shader_parameter("sides", flanks); crag_mat.set_shader_parameter("gravel", load("res://assets/water/gravel.png")); crag_mat.set_shader_parameter("alone", 1.0)
	mats = [b.tile_mat, b.plant_mat, far_mat, air_mat, field_mat, field_air, crag_mat]
	var cm := MultiMesh.new(); cm.transform_format = MultiMesh.TRANSFORM_3D; cm.use_colors = true; cm.use_custom_data = true; cm.mesh = _prism(); crags.multimesh = cm; crags.material_override = crag_mat; add_child(crags)
	for i in 3:
		var m := b.land.material("mistsea", 3 + i); m.set_shader_parameter("sheet", float(i)); mats.append(m); var plane := PlaneMesh.new(); plane.size = Vector2(520, 520); sheets.append(show_mesh(plane, m, Vector3(stand.x, [-0.75, 0.9, 2.6][i], stand.y)))
	var deep := PlaneMesh.new(); deep.size = Vector2(700, 700); under = show_mesh(deep, b.land.material("under", -1), Vector3(stand.x, -3.0, stand.y)); mats.append(under.material_override)
	var bm := b.land.material("billow", 7); mats.append(bm); var q := QuadMesh.new(); q.size = Vector2(2, 2); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; billows.multimesh = mm; billows.material_override = bm; billows.visible = false; billows.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(billows)
	field.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(field)
	if light and light.get("sky") is ShaderMaterial: light.sky.set_shader_parameter("peaks_on", 0.0)
	for k in [-0.7, -1.4, STONES]: for r in ["reeds_a", "reeds_b", "ford_stones"]: LandMap.cut(model(r), snappedf(Hex.WATER - k, 0.02))
	cuts = LandMap._cuts.duplicate(); mat("monument", KINGLY, 8, "warm"); mat("torrent", {"veil": 0.0}, 1, "0"); mat("torrent", {"veil": 1.0}, 2, "1"); mat("rings", {}, 1); mat("puff"); mat("spray", {}, 6); Models.make("terrain", "crystals").free()
	for k in ResourceLoader.list_directory("res://assets/terrain"): if k.ends_with(".glb"): model(k.get_basename())          # nothing may be read from the disk while land rises
	for k in SHAPES: stone(k)
	slopes()
	wild.g = b as Ground; add_child(wild); b.plant_mat.set_shader_parameter("wood_reach", Deck.look("woods"))
	_bursts = [_burst(), _burst()]
	_start(null, Callable()); _work(job); b.water_mi = null; b.water(); mats.append(b.water_mi.material_override)
	for m in mats: m.set_shader_parameter("grown", 1.0)
	_hand_over(); while todo: _next()
	job.draft.over_with(); job = {}; stage_ = 0; tell(Vector4(0, 0, 99, 0), Vector4.ZERO); lanterns(); see()
## A new piece of land: from here on everything goes by itself.
func add(piece: Grow.Piece, roads := Callable()) -> void:
	if busy: finish_now()
	num += 1; busy = true; hurry = false; stage_ = 1; clock = 0.0; _start(piece, roads); note(extra, piece); job.brook = (extra.get("brook", []) as Array).duplicate()
	var c := Vector2.ZERO; for v: Vector2i in piece.land.h: c += Hex.centre(v) / piece.land.h.size()
	var far := 0.0; for v: Vector2i in piece.land.h: far = maxf(far, Hex.centre(v).distance_to(c))
	job.mouth = Hex.centre(piece.closed); job.mid = c; job.far = far + 3.0; swell(piece); task = WorkerThreadPool.add_task(_work.bind(job), true, "new land")
## The same, but the piece itself is worked out on the thread too (Grow.add takes a tenth of a second). "refused" if it does not fit there.
func grow(run: Grow, card: String, mouth: int, turn: int, mirror := 1, roads := Callable()) -> void:
	if busy: finish_now()
	busy = true; stage_ = 4; clock = 0.0; hurry = false; ask = {"piece": null, "roads": roads}; task = WorkerThreadPool.add_task(_ask.bind(ask, run, card, mouth, turn, mirror), true, "new piece")
static func _ask(a: Dictionary, run: Grow, card: String, mouth: int, turn: int, mirror: int) -> void: a.piece = run.add(card, mouth, turn, mirror)
func _asked() -> void:
	WorkerThreadPool.wait_for_task_completion(task); busy = false; stage_ = 0; var wish := hurry
	if ask.piece: add(ask.piece, ask.roads); hurry = wish
	else: refused.emit()
## Before the game ends: no thread may be left behind.
func rest() -> void: if stage_ in [1, 4] and task >= 0: WorkerThreadPool.wait_for_task_completion(task); stage_ = 0
## The player does not want to watch. It may be called at any time while the land is busy: what is still to be done is done as fast as it goes, and then the land stands.
func skip() -> void:
	if busy: hurry = true
	if stage_ == 3: clock = LENGTH
## The old gate sinks in a burst of embers, new gates come up when the wave is there. Call it when "taken" comes; the old nodes are freed here.
func gates(old: Array, fresh: Array) -> void:
	for n: Node3D in old:
		var y := n.position.y; sunken.append(n); rising.append(func(t: float) -> void: n.position.y = y - 3.4 * smoothstep(0.02, 0.40, t); n.visible = t < 0.42); embers(n.position + Vector3(0, 0.5, 0))
	for n: Node3D in fresh: come(n, Vector2(n.position.x, n.position.z), 3.4)
## Two bursts, made once in setup(): a new material costs a frame of 16 ms.
var _bursts: Array[CPUParticles3D] = []
func embers(at: Vector3) -> void: var p: CPUParticles3D = _bursts.pop_front(); _bursts.append(p); p.position = at; p.restart()
func _burst() -> CPUParticles3D:
	var p := CPUParticles3D.new(); var q := QuadMesh.new(); q.size = Vector2(0.11, 0.11); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.albedo_color = Color(2.6, 0.75, 0.16); q.material = m; p.mesh = q; p.amount = 46; p.lifetime = 1.1; p.one_shot = true; p.explosiveness = 0.92; p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; p.emission_sphere_radius = 0.5
	p.direction = Vector3.UP; p.spread = 62.0; p.initial_velocity_min = 1.6; p.initial_velocity_max = 4.6; p.gravity = Vector3(0, -4.5, 0); p.scale_amount_min = 0.4; var c := Curve.new(); c.add_point(Vector2(0, 1)); c.add_point(Vector2(1, 0)); p.scale_amount_curve = c; p.emitting = false; add_child(p); return p
## The same at once, whatever it costs (before saving or leaving).
func finish_now() -> void:
	if stage_ == 4: _asked()
	if not busy: return
	if stage_ == 1: WorkerThreadPool.wait_for_task_completion(task); _hand_over()
	while todo: _next()
	_done()
func _start(piece: Grow.Piece, roads: Callable) -> void:
	var d := Draft.new(); d.num = num; d.tones = tones; d.tints = b.tints; d.noise = b.noise; d.heaps = b.heaps.duplicate(); d.road = b.road.duplicate()
	job = {"draft": d, "piece": piece, "roads": roads, "land": b.w.land, "h": b.w.h.duplicate(), "coat": b.w.get_meta("coat", {}).duplicate(), "lands": b.w.get_meta("lands", {}).duplicate(), "occ": b.w.occ.duplicate(), "feat": b.w.feat.duplicate(), "bh": b.bh.duplicate(), "outer": b.outer.duplicate(), "sunk": b.sunk.duplicate(), "mist": b.mist.duplicate(), "brink": (b as Ground).brink.duplicate(), "torrents": {}, "push": b.land.push.duplicate(), "old_stones": b.land.stones.duplicate(true), "laid": b.w.laid.duplicate(), "brook": (extra.get("brook", []) as Array).duplicate(), "hills": hills.keys(), "crags_": crags_, "wild": (b as Ground).wild.duplicate(), "old": (b as Ground).old.duplicate(), "all": piece == null, "took": {}, "pieces": maxi((extra.get("pieces", []) as Array).size() - int(piece == null), 0)}
	for g in torrents: job.torrents[g] = torrents[g][0]

# ==================================================================== on the thread: reads only what _start() copied
func _work(j: Dictionary) -> void:
	var t := [Time.get_ticks_usec()]; var d: Draft = j.draft; var note_ := func(k: String) -> void: var n := Time.get_ticks_usec(); j.took[k] = (n - t[0]) / 1000; t[0] = n
	var l := _copy(j.land); var w := World.new(l); w.h.merge(j.h, true); w.occ = j.occ; w.feat = j.feat; w.laid = j.laid; w.set_meta("coat", j.coat); w.set_meta("lands", j.lands); d.w = w; d.bh = j.bh; j.fresh = []
	if j.piece: Grow.join(w, j.piece); Wonders.claim(w, j.piece); for v in j.piece.land.h: d.bh[v] = w.h[v]
	else: w._index()
	if j.roads.is_valid(): d.road = j.roads.call(w)
	for v in l.tarn: d.wet[v] = l.tarn_level[v]
	for v in j.brook: if d.bh.has(v) and d.bh[v] >= 0 and d.bh[v] <= l.h[v]: d.wet[v] = d.bh[v]
	j.world = w; note_.call("world"); d.outline(); d.trace(); Fill.plan(d); _brinks(d); var dirty := {}
	if j.all: for ch in d.chunks: dirty[ch] = true
	else:
		for v: Vector2i in d.bh.keys() + d.outer.keys():
			var had: bool = j.h.has(v) or j.outer.has(v); var own: bool = j.h.has(v); var was: int = j.sunk[v] if j.sunk.has(v) else j.h[v] if own else j.outer.get(v, -99)
			if had and own == d.bh.has(v) and was == d.level(v): continue
			d.fresh[v] = true; dirty[d.chunk_of(v)] = true;
			for k in 6:          # two hexagons round about can look different
				var u := Hex.next(v, k); for q: Vector2i in [u, Hex.next(u, k), Hex.next(u, (k + 1) % 6)]: if d.known(q): dirty[d.chunk_of(q)] = true
		for v: Vector2i in j.piece.land.h: if j.outer.has(v): dirty[Vector3i(floori(v.x / (Board.CHUNK * 2.0)), floori(v.y / (Board.CHUNK * 2.0)), 1)] = true          # mist that has become land
		for v: Vector2i in d.outer: if (d.mist[v] < CARVED) != (j.mist.get(v, 1.0) < CARVED) or absf(d.mist[v] - j.mist.get(v, d.mist[v])) > 0.30: dirty[d.chunk_of(v)] = true
		for pair in [[d.brink, j.brink], [j.brink, d.brink]]: for v in pair[0]: if pair[1].get(v) != pair[0][v] and d.known(v): dirty[d.chunk_of(v)] = true
		for pair in [[d.wild, j.wild], [j.wild, d.wild]]: for v in pair[0]: if not pair[1].has(v) and d.known(v): dirty[d.chunk_of(v)] = true          # a road comes near: its trees go
		for pair in [[d.old, j.old], [j.old, d.old]]: for v in pair[0]: if d.bh.has(v) and pair[1].get(v) != pair[0][v]: dirty[d.chunk_of(v)] = true
		j.leaving = _leaving(j, d)
	var list := dirty.keys().filter(func(ch): return d.chunks.has(ch)); j.gone = dirty.keys().filter(func(ch): return not d.chunks.has(ch)); note_.call("outline")
	for g in [Board.GROUND, Board.PAVING, Board.NATURE]: d.lay(g, list)
	for ch in list: d.columns(ch)
	note_.call("hexagons"); j.patches = Fill.patches(d); note_.call("wild"); note_.call("hexagons"); _water_list(j, d); _map(j, d); note_.call("river"); _falls(j, d); _country(j, d); note_.call("country")
static func _copy(l: Land) -> Land:
	var o := Land.new()
	for p in l.get_property_list(): if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE: var v: Variant = l.get(p.name); o.set(p.name, v.duplicate() if v is Array or v is Dictionary else v)
	return o
func _water_list(j: Dictionary, d: Draft) -> void:
	j.water = d.waters(d.num, d.fresh)
## The old misty hexagons that the new land takes the place of: they stand until the wave is there, then they sink.
func _leaving(j: Dictionary, d: Draft) -> PackedFloat32Array:
	var a := PackedFloat32Array()
	for v: Vector2i in j.outer:
		if not d.fresh.has(v): continue
		var h: int = j.sunk.get(v, j.outer[v]); var c := Hex.centre(v); var f := World.look(h); var what := 6 if h < 0 else 3 if f == 5 else 2 if f == 4 else 1 if f == 3 else 0; var tint := tones[what] * d.shade(v, 3, 0.04) * (d.tints[f] if what == 0 else Color.WHITE)
		a.append_array([1.0, 0.0, 0.0, c.x, 0.0, h * Hex.LEVEL + 2.68, 0.0, -2.7, 0.0, 0.0, 1.0, c.y, tint.r, tint.g, tint.b, 1.0, minf(j.mist.get(v, 0.0), 0.98), what, -9.0, 1.0])
	return a
## What LandMap needs: the current and the small picture of all heights.
func _map(j: Dictionary, d: Draft) -> void:
	var m := d.land; m.b = d; m.push = j.push; m._flow(); var lo := Vector2i(9999, 9999); var hi := -lo
	for src: Dictionary in [d.bh, d.outer]: for v: Vector2i in src: lo = lo.min(v); hi = hi.max(v)
	m.first = lo - Vector2i.ONE; m._img = Image.create(hi.x - lo.x + 3, hi.y - lo.y + 3, false, Image.FORMAT_RGBAF); m._img.fill(Color(0, -1, 0, 0)); j.box = Rect2(Vector2(lo.x * 1.5 - 2.0, lo.y * Hex.S3 - 1.0), Vector2((hi.x - lo.x) * 1.5 + 4.0, (hi.y - lo.y + 0.5) * Hex.S3 + 2.0))
	j.dots = minf(14.0, minf(SHEET.x / j.box.size.x, SHEET.y / j.box.size.y)); var whole := Vector2(SHEET) / float(j.dots); j.area = Rect2(j.box.position - (whole - j.box.size) * 0.5, whole)          # the picture keeps its size, the land moves in it: a new size would cost a frame
	for src: Dictionary in [d.bh, d.outer]: for v: Vector2i in src: m._dot(v)

	# most of the picture is dry land or thick mist, all alike: only the squares by the water and at the edge of the mist are worked out
	var box: Rect2 = j.area; var by := {}; var hazy_ := {}; var clear := {}
	for v: Vector2i in d.damp: _mark(by, Hex.centre(v) - box.position, 4.4)
	for v: Vector2i in d.outer: _mark(hazy_, Hex.centre(v) - box.position, 4.4)
	for v: Vector2i in d.bh: _mark(clear, Hex.centre(v) - box.position, 0.0)
	clear.merge(hazy_); j.parts = [PackedVector2Array(), PackedInt32Array()]; Parts.squares(j.parts, by.keys(), 0, whole); Parts.squares(j.parts, clear.keys(), 1, whole); j.stones = j.old_stones.filter(func(q): return _still_there(d, q[6]))
	for p: Array in d.packs: for k: String in p[2]: if k.begins_with("reeds") or k == "ford_stones": var a: PackedFloat32Array = p[2][k][0]; for i in p[2][k][1].size(): _stone(j.stones, a, i * 20, k, p[2][k][1][i], d.wet)
	for q in j.stones: if not q[5]: Spots.square(m, q)          # the current is a new one
	j.near = {}; for q in j.stones: (j.near.get_or_add(Hex.at(q[0].x, q[0].y), []) as Array).append(q)
const SHEET := Vector2i(1408, 1856)     ## dots of the river map (half of it: shores above, mist below)
const SQUARE := 4.0
static func _mark(x: Dictionary, p: Vector2, r: float) -> void:
	for i in range(floori((p.x - r) / SQUARE), floori((p.x + r) / SQUARE) + 1): for k in range(floori((p.y - r) / SQUARE), floori((p.y + r) / SQUARE) + 1): x[Vector2i(i, k)] = true
static func _still_there(d: Draft, id: int) -> bool: var v := Vector2i(id % 8192 - 4096, id / 8192 - 4096); return d.known(v) and not d.plain.has(d.chunk_of(v))
## LandMap._stone() with the place read from the list instead of from the card. low: how much higher than the river this water stands.
func _stone(to: Array, a: PackedFloat32Array, o: int, k: String, id: int, wet: Dictionary) -> void: stone_in(to, a, o, k, id, cuts, maxf(wet.get(Vector2i(id % 8192 - 4096, id / 8192 - 4096), 0), 0.0) * Hex.LEVEL)
static func stone_in(to: Array, a: PackedFloat32Array, o: int, k: String, id: int, cuts_: Dictionary, low: float) -> void:
	var y := a[o + 7] - low
	if y > Hex.WATER - 0.05 or y < -2.0: return
	var bx := Vector3(a[o], a[o + 4], a[o + 8]); var bz := Vector3(a[o + 2], a[o + 6], a[o + 10]); var reed := k.begins_with("reed")
	for c in cuts_.get("%d@%.2f" % [model(k).get_instance_id(), snappedf((Hex.WATER - y) / Vector3(a[o + 1], a[o + 5], a[o + 9]).length(), 0.02)], []):
		var at: Vector3 = Vector3(a[o + 3], y, a[o + 11]) + bx * c[0].x + bz * c[0].y; var d: Vector3 = bx * cos(c[3]) + bz * sin(c[3]); var s := d.length() * (0.35 if reed else 1.0); to.append([Vector2(at.x, at.z), c[1] * s, c[2] * s, atan2(d.z, d.x), 0.0 if reed or maxf(c[1], c[2]) * s < 0.07 else 1.0, reed, id])
var cuts := {}                          ## copy of LandMap._cuts for the thread
## Draws the river map only where there is something to see.
class Parts extends Node2D:
	var m: LandMap; var list := []; var plain := ColorRect.new(); var seen := {}; var area := Rect2()
	func setup(map: LandMap) -> void:
		m = map; m._sheet.visible = false; material = m._sheet.material; var sm := ShaderMaterial.new(); var sh := Shader.new(); sh.code = "shader_type canvas_item; render_mode unshaded, blend_disabled; void fragment(){ COLOR = UV.y > 0.5 ? vec4(0.0, 0.0, 1.0, 1.0) : vec4(-2.0, 0.0, 0.0, 0.0); }"; sm.shader = sh; plain.material = sm; m.add_child(plain); m.move_child(plain, 0); m.add_child(self); m.move_child(self, 1); m.redrawn.connect(dug)
	func take(l: Array, wet: Dictionary) -> void: list = l; seen = wet.duplicate(); area = m.area; plain.size = m.size; queue_redraw()
	static func squares(to: Array, l: Array, low: int, whole: Vector2) -> void:
		var uv: PackedVector2Array = to[0]; var ix: PackedInt32Array = to[1]
		for k: Vector2i in l:
			var a := (Vector2(k) * Grown.SQUARE / whole).max(Vector2.ZERO); var c := ((Vector2(k) + Vector2.ONE) * Grown.SQUARE / whole).min(Vector2.ONE); var o := uv.size()
			if a.x >= c.x or a.y >= c.y: continue
			for q in [a, Vector2(c.x, a.y), c, Vector2(a.x, c.y)]: uv.append(Vector2(q.x, (q.y + low) * 0.5))
			ix.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
		to[0] = uv; to[1] = ix
	## The player has let water in where there was none. If somebody else has measured the land anew, the whole picture is drawn the old way.
	func dug() -> void:
		if list.is_empty(): return
		if m.area != area: list = []; m._sheet.visible = true; m._sheet.size = m.size; plain.visible = false; queue_redraw(); return
		var more := {}
		for v in m._deep: if m._deep[v] > 0 and not seen.has(v): seen[v] = true; Grown._mark(more, Hex.centre(v) - area.position, 4.4)
		if more: squares(list, more.keys(), 0, area.size)
		queue_redraw()
	func _draw() -> void:
		if list.is_empty() or list[1].is_empty(): return
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(m.size)); var cs := PackedColorArray(); cs.resize(list[0].size()); cs.fill(Color.WHITE); RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), list[1], list[0], cs, list[0])
var parts: Parts
## LandMap's stones and their wakes, all in one call; each one keeps its square (s[7]), so a new hut by the river does not mean hundreds of sums.
class Spots extends LandMap.StoneSpots:
	var was_ := 0
	static func square(map: LandMap, s: Array) -> void:
		s.resize(8); var r: float = maxf(s[1], s[2]); var f: Vector2 = map.flow(s[0]); var d := f.normalized() if f.length() > 0.05 else Vector2(0, 1); var n := Vector2(-d.y, d.x); var pts := PackedVector2Array(); var uv := PackedVector2Array(); var back := r + 0.9; var ahead := r + (1.4 if s[4] > 0.0 else 0.9); var c := Color(1.0 if s[4] > 0.0 and f.length() > 0.3 else 0.0, 0, 0, fposmod(s[3] - d.angle(), PI) / PI)
		for k in [Vector2(-back, -back), Vector2(ahead, -back), Vector2(ahead, back), Vector2(-back, back)]: pts.append(s[0] + d * k.x + n * k.y); uv.append(k + 10.0 * (Vector2(s[1], s[2]) * 100.0).round())
		s[7] = [pts, uv, PackedColorArray([c, c, c, c])]
	func _draw() -> void:
		var now := m.current.hash(); var pts := PackedVector2Array(); var uv := PackedVector2Array(); var cs := PackedColorArray(); var ix := PackedInt32Array(); position = -m.area.position * m.dots + Vector2(0, m.size.y * 0.5); scale = Vector2.ONE * m.dots
		for s: Array in m.stones:
			if s[5]: continue
			if s.size() < 8 or (was_ and was_ != now): square(m, s)
			var o := pts.size(); pts.append_array(s[7][0]); uv.append_array(s[7][1]); cs.append_array(s[7][2]); ix.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
		was_ = now
		if ix: RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), ix, pts, cs, uv)

# ------------------------------------------------------------------ falling water
## Where the water really falls. A fall that would come down on the road, or beside it on the same step, moves along its brook to a clear edge; if there is none the water stands in two steps there, with a bank between.
static func _brinks(d: Draft) -> void:
	d.torrents = []; d.brink = {}
	for f: Dictionary in d.w.land.falls + d.spills:
		var g := {"top": f.top, "foot": f.foot, "wide": f.get("wide", 1.0)}; if f.has("wild"): g.wild = true; g.thin = f.thin
		if d.wet.has(f.top) and _crossed(d, f.top, f.foot, g.wide): g = _aside(d, f)
		if g.is_empty() or d.torrents.any(func(o): return o.top == g.top and o.foot == g.foot): continue
		d.torrents.append(g)
		if not d.wet.has(g.top): continue
		var a := Hex.centre(g.top); var c := Hex.centre(g.foot); var dir := (c - a).normalized(); var side := Vector2(-dir.y, dir.x); var half: float = g.wide * HALF
		var lo := 9.0; var hi := -9.0
		for i in range(-4, 5): for k in range(-4, 5):
			var v: Vector2i = g.top + Vector2i(i, k)
			if d.wet.get(v, -9) != d.wet[g.top]: continue
			for e in 6:          # where water lies on both sides the fall is rather one edge wider than that a spit of sand stands beside it
				var m: Vector2 = Hex.centre(v) + Hex.DIRS[e] * 0.866 - a; var u := Hex.next(v, e)
				if d.known(u) and d.level(u) < d.level(v) and Hex.DIRS[e].dot(dir) > 0.3 and absf(m.dot(side)) < half + (0.80 if d.wet.has(u) or d.level(u) < 0 else 0.22) and m.dot(dir) > 0.0 and m.dot(dir) < (c - a).length() + 0.6: d.brink[v] = d.brink.get(v, 0) | 1 << e; var x := m.dot(side); var w_ := 0.5 * absf(Hex.DIRS[e].dot(dir)); lo = minf(lo, x - w_); hi = maxf(hi, x + w_)
		if hi > lo: g.lo = lo; g.hi = hi
const HALF := 0.62                      ## half the width of a fall that is 1 wide
static func _crossed(d: Draft, top: Vector2i, foot: Vector2i, wide: float) -> bool:
	var a := Hex.centre(top); var c := Hex.centre(foot); var on := c + (c - a).normalized() * 0.5
	for i in range(-3, 4): for k in range(-4, 5):
		var v := top + Vector2i(i, k)
		if d.ways.has(v): var p := Hex.centre(v); if p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, on)) < wide * HALF + (0.70 if d.wet.has(v) or d.level(v) < 0 else 0.35): return true
	return false
static func _aside(d: Draft, f: Dictionary) -> Dictionary:
	var open: Array[Vector2i] = [f.top]; var seen := {f.top: 0}; var low: int = maxi(d.wet.get(f.foot, d.level(f.foot)), -1)
	for v in open:
		for k in 6:
			var u := Hex.next(v, k)
			if d.known(u) and maxi(d.wet.get(u, d.level(u)), -1) == low and (d.wet.has(u) or d.level(u) < 0) and not _crossed(d, v, u, 1.0): return {"top": v, "foot": u, "wide": 1.0}
			if d.wet.get(u, -9) == d.wet[f.top] and not seen.has(u) and seen[v] < 7: seen[u] = seen[v] + 1; open.append(u)
	return {}
## The falls of one place together: two sheets of water, rings, puffs, spray. Only what has changed is made again.
func _falls(j: Dictionary, d: Draft) -> void:
	var by := {}; j.falls = {}
	for f: Dictionary in d.torrents: var c := flat(f.top); (by.get_or_add(Vector2i(floori(c.x / 20.0) + (4096 if f.has("wild") else 0), floori(c.y / 20.0)), []) as Array).append(f)
	for g in j.torrents: if not by.has(g): j.falls[g] = {}
	for g in by: if j.torrents.get(g) != by[g]: j.falls[g] = _torrent(j, d, by[g])
func _torrent(_j: Dictionary, d: Draft, list: Array) -> Dictionary:
	var sheets_ := [SurfaceTool.new(), SurfaceTool.new()]; var from := 0; var rings := []; var puffs := []; var spray := []; var first := Vector2.INF
	for s: SurfaceTool in sheets_: s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_smooth_group(0)
	var top_of := func(v: Vector2i) -> float: return d.surface(v) if d.soaked(v) else d.y_of(v) + 0.03
	for f: Dictionary in list:
		var a := flat(f.top); var c := flat(f.foot); var dir := (c - a).normalized(); var side := Vector2(-dir.y, dir.x); var half: float = f.wide * HALF; if f.has("lo"): a += side * (f.lo + f.hi) * 0.5; half = (f.hi - f.lo) * 0.5 + 0.03
		c = a + dir * flat(f.top).distance_to(c); var y0: float = top_of.call(f.top); var y1: float = top_of.call(f.foot); var drop := y0 - y1
		if drop < 0.2: continue
		var big_ := clampf((drop - 0.6) / 3.0, 0.0, 1.0)
		var lip := 0.0; var near := 9.0; var end := 0.0          # the edge runs in a zigzag: the sheet lies flat from its nearest lip to its furthest
		for u in [-0.95, -0.5, 0.0, 0.5, 0.95]:
			var here := 0.4; var t := 0.4
			while t < (c - a).length() + 0.3:
				var p: Vector2 = a + dir * t + side * u * half; var y: float = top_of.call(Hex.at(p.x, p.y))
				if y >= y0 - 0.05: here = t
				elif y > y1 + 0.05: end = maxf(end, t)
				t += 0.05
			lip = maxf(lip, here); near = minf(near, here)
		y0 += 0.012; lip += 0.04; end = maxf(end + 0.25, lip + 0.50 + 0.06 * drop) if not f.get("thin", false) else maxf(end + 0.1, lip + 0.24); var way: Array[Vector2] = [Vector2(near - 0.42, y0), Vector2(near - 0.16, y0), Vector2(lip - 0.08, y0)]
		for i in range(1, 19): var s := i / 18.0; way.append(Vector2(lip - 0.08 + (end - lip + 0.08) * sqrt(s), y0 - drop * pow(s, 1.25)))
		var n := 10
		for layer in 2:
			var st: SurfaceTool = sheets_[layer]; var gone := 0.0
			for i in way.size():
				if i > 0: gone += way[i].distance_to(way[i - 1])
				var tan := (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]).normalized(); var s := (i - 2) / 18.0; var wide := half * (0.94 + 0.14 * clampf(s, 0, 1)) * (1.0 if layer == 0 else 0.93)
				for k in n + 1:
					var u := k / float(n) * 2.0 - 1.0; var bulge := (0.20 * (1.0 - u * u) + 0.06 * sin(u * 7.0)) * clampf(s * 5.0, 0, 1) + layer * 0.13 * clampf(s * 6.0, 0, 1); var o := a + dir * (way[i].x + bulge) + side * u * wide
					st.set_normal((Vector3(dir.x, 0, dir.y) * -tan.y + Vector3.UP * tan.x + Vector3(side.x, 0, side.y) * u * 0.55).normalized()); st.set_uv(Vector2(u, gone)); st.set_color(Color(big_, 0, 0)); st.set_uv2(Vector2(s if s < 0 else maxf(s, 0.0001), wide)); st.add_vertex(Vector3(o.x, way[i].y + layer * 0.02, o.y))
			for i in way.size() - 1: for k in n: var q := from + i * (n + 1) + k; for x in [q, q + n + 1, q + 1, q + 1, q + n + 1, q + n + 2]: st.add_index(x)
		from += way.size() * (n + 1); var foot := a + dir * (end + 0.12); var at := Vector3(foot.x, y1, foot.y); var big := minf(1.0, drop / 6.0); if first == Vector2.INF: first = foot
		rings.append([Transform3D(Basis.from_scale(Vector3(half * 1.6, 1, half * (0.8 + 0.7 * big))), at + Vector3(0, 0.05, 0)), Color(0, 0, 0, 0)]); n = maxi(4, roundi(half * (5.0 + 4.0 * big)))
		for i in n: var u := (i + 0.5) / n * 2.0 - 1.0; var s := (0.12 + 0.12 * rolled(i, 2)) * minf(1.0, 0.40 + drop * 0.14); puffs.append([Transform3D(Basis(Vector3.UP, rolled(i, 5) * TAU) * Basis.from_scale(Vector3.ONE * s), at + Vector3(side.x, 0, side.y) * u * half * 1.02 + Vector3(dir.x, 0, dir.y) * (0.05 + 0.18 * rolled(i, 1))), Color(rolled(i, 7), 0, 0, 0)])
		for i in 4 + roundi(8.0 * big): var u := rolled(i, 11) * 2.0 - 1.0; spray.append([Transform3D(Basis(), at + Vector3(side.x, 0, side.y) * u * half * 1.2 + Vector3(dir.x, 0, dir.y) * (0.25 + 0.5 * rolled(i, 12)) + Vector3(0, 0.12, 0)), Color(rolled(i, 13), (0.7 + 0.6 * rolled(i, 14)) * (0.55 + big), (0.5 + rolled(i, 15)) * (0.4 + big * 1.1), 0.20 + 0.16 * big)])
	return {"sheets": sheets_.map(func(s): return s.commit()), "rings": rings, "puffs": puffs, "spray": spray, "at": first, "list": list, "fresh": list.any(func(f): return d.fresh.has(f.top) or d.fresh.has(f.foot))} if puffs else {"list": list}

# ------------------------------------------------------------------ the country behind the ridges, and the mountains in it
## Behind a ridge the land goes on as a snow field up to the mountains, elsewhere it sinks into the mist. The mesh lies on fixed places in the world, so what is far from the new piece does not move.
func _country(j: Dictionary, d: Draft) -> void:
	j.sun = _sun_place(d, j.pieces); var eye: Vector2 = j.sun[2]; var beam := Vector2.from_angle(j.sun[0])
	var area: Rect2 = j.box; var x0 := floori((area.position.x - 76.0) / STEP); var z0 := floori((area.position.y - 76.0) / STEP); var nx := ceili((area.end.x + 76.0) / STEP) - x0; var nz := ceili((area.end.y + 76.0) / STEP) - z0; var n := nx * nz; var far := PackedFloat32Array(); far.resize(n); far.fill(99.0); var e := PackedFloat32Array(); e.resize(n); e.fill(0.0); var k := PackedFloat32Array(); k.resize(n); k.fill(0.0); var deep := PackedByteArray(); deep.resize(n); deep.fill(0); var low := PackedFloat32Array(); low.resize(n); low.fill(99.0); var floor_ := PackedByteArray(); floor_.resize(n); floor_.fill(0)
	for v: Vector2i in d.outer:
		var c := Hex.centre(v); var i := roundi(c.x / STEP) - x0 + (roundi(c.y / STEP) - z0) * nx; var m: float = d.mist[v]; var h := float(maxi(d.outer[v], -1)); low[i] = minf(low[i], h)
		if m > 0.30: e[i] += h; k[i] += 1.0
		far[i] = 0.0
	for v: Vector2i in d.bh: var c := Hex.centre(v); var i := roundi(c.x / STEP) - x0 + (roundi(c.y / STEP) - z0) * nx; far[i] = 0.0; deep[i] = 1; low[i] = minf(low[i], d.bh[v]); if d.bh[v] < 4: floor_[i] = 1
	var front := PackedInt32Array(); for i in n: if k[i] > 0.0: e[i] /= k[i]
	for i in n: if far[i] == 0.0: front.append(i); if k[i] == 0.0: e[i] = maxf(low[i], 0.0)
	var ring := 0
	while front and ring < 19:
		ring += 1; var next := PackedInt32Array(); var sum := {}
		for i in front:
			var x := i % nx; var z := i / nx
			for q in [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [1, -1], [-1, 1]]:
				if x + q[0] < 0 or x + q[0] >= nx or z + q[1] < 0 or z + q[1] >= nz: continue
				var u: int = i + q[0] + q[1] * nx
				if far[u] < 99.0: continue
				var s: Vector3 = sum.get(u, Vector3(0, 0, 99)); sum[u] = Vector3(s.x + e[i], s.y + 1.0, minf(s.z, far[i] + STEP * (1.0 if q[0] == 0 or q[1] == 0 else 1.414)))
		for u: int in sum: var s: Vector3 = sum[u]; e[u] = s.x / s.y; far[u] = s.z; next.append(u)
		front = next
	# the mountains: where there is room behind a ridge, never where they would stand before a valley floor
	var hills_ := {}; var g0 := Vector2i(floori((area.position.x - 70.0) / SITE), floori((area.position.y - 70.0) / SITE)); var g1 := Vector2i(ceili((area.end.x + 70.0) / SITE), ceili((area.end.y + 70.0) / SITE))
	for gx in range(g0.x, g1.x):
		for gz in range(g0.y, g1.y):
			var r := absi(hash(Vector3i(gx, gz, 77))); var p := Vector2(gx + 0.2 + 0.6 * (r % 97 / 97.0), gz + 0.2 + 0.6 * (r / 97 % 89 / 89.0)) * SITE; var i := roundi(p.x / STEP) - x0 + (roundi(p.y / STEP) - z0) * nx
			if i < 0 or i >= n or roundi(p.x / STEP) - x0 >= nx or roundi(p.x / STEP) - x0 < 0: continue
			var gap := far[i]
			if gap < 12.0 or gap > 58.0 or e[i] < 4.5: continue
			var wide := minf(25.0 + 15.0 * (r / 9000 % 83 / 83.0), 5.0 + gap * 0.95); var tall := wide * (0.58 + 0.16 * (r / 80000 % 71 / 71.0)) + 2.0; var clear := true
			for q in range(1, ceili((wide * 0.7 + tall * 1.25) / STEP)):          # what lies north of it must stay in sight
				for s in [-0.6, 0.0, 0.6]: var a := i - q * nx + roundi(s * wide / STEP); if a >= 0 and floor_[a]: clear = false
			if not clear or absf((p - eye).angle_to(beam)) < deg_to_rad(5.0) + atan(wide * 0.75 / p.distance_to(eye)): continue          # none before the setting sun
			var to := Vector2.ZERO; for q in 16: var o := Vector2.from_angle(q * TAU / 16) ; for s in range(1, 20): var a := i + roundi(o.x * s) + roundi(o.y * s) * nx; if a >= 0 and a < n and deep[a]: to += o / s; break
			var face := 1.0 if to.x < 0.0 else -1.0; to = to.normalized(); hills_[Vector3i(gx, gz, 0)] = [p, wide, tall, "abcd"[r / 700 % 4], 180.0 + (12.0 + r / 31 % 29) * face, 0.56 + 0.14 * (r / 53 % 61 / 61.0), p + to * (gap + 14.0), gap]          # each model has a snowy side: that one looks to the player
			for q in 1 + r / 17 % 2:          # lower shoulders grow out of its sides: one mighty mountain, not a tent
				var way := Vector2.from_angle(to.angle() + (1.15 + 0.5 * (r / 41 % 37 / 37.0)) * (1.0 if (q + r / 7) % 2 else -1.0)); var k_ := 0.50 + 0.16 * (r / 97 % 43 / 43.0) - 0.08 * q; var at := p + way * wide * (0.62 + 0.10 * q); var i2 := roundi(at.x / STEP) - x0 + (roundi(at.y / STEP) - z0) * nx
				if i2 < 0 or i2 >= n or far[i2] < wide * k_ * 0.85 or absf((at - eye).angle_to(beam)) < deg_to_rad(4.0) + atan(wide * k_ * 0.75 / at.distance_to(eye)): continue
				hills_[Vector3i(gx, gz, q + 1)] = [at, wide * k_, tall * (k_ + 0.08), "bcda"[(r / 700 + q) % 4], 180.0 + (30.0 + r / 13 % 40) * face, 0.60 + 0.10 * (r / 59 % 61 / 61.0), at + to * (gap + 14.0), gap]
	_fit_hills(hills_, d); j.hills_ = hills_
	var ys := PackedFloat32Array(); ys.resize(n); var cs := PackedColorArray(); cs.resize(n); var vs := PackedVector3Array(); vs.resize(n)
	for i in n:
		var p := Vector2(x0 + i % nx, z0 + i / nx) * STEP; var f := far[i]; var high := smoothstep(4.0, 8.5, e[i]) * (smoothstep(deg_to_rad(8.0), deg_to_rad(15.0), absf((p - eye).angle_to(beam))) if f > 0.0 and p.distance_to(eye) > 60.0 else 1.0); var roll := b.noise.get_noise_2d(p.x * 0.30, p.y * 0.30); var foot := 0.0
		if f > 6.0 and f < 80.0: for gx in range(-1, 2): for gz in range(-1, 2): var q: Variant = hills_.get(Vector3i(floori(p.x / SITE) + gx, floori(p.y / SITE) + gz, 0)); if q: foot = maxf(foot, q[2] * 0.44 * exp(-p.distance_squared_to(q[0]) / (q[1] * q[1] * 0.8)))
		var ridge := e[i] * Hex.LEVEL - 0.9 + roll * 4.0 * smoothstep(3.0, 16.0, f) - 8.0 * smoothstep(26.0, 60.0, f); ridge = maxf(ridge, lerpf(ridge, foot, smoothstep(4.0, 14.0, f))); var y := lerpf(maxf(e[i] * Hex.LEVEL - 0.9 - f * 0.30, -5.0), ridge, high)
		if f <= STEP * 1.5: for q in [0, -1, 1, -nx, nx, -nx - 1, -nx + 1, nx - 1, nx + 1]: if i + q >= 0 and i + q < n and low[i + q] < 90.0: y = minf(y, low[i + q] * Hex.LEVEL - 0.7)
		if deep[i]: y = -5.0
		var haz := 1.0 if f > 80.0 else maxf(1.0 - high, maxf(smoothstep(20.0, 62.0, f), 0.97 * smoothstep(11.0, 2.0, f))); ys[i] = y; cs[i] = Color(high, clampf(haz + roll * 0.30 * smoothstep(8.0, 20.0, f) * smoothstep(1.0, 0.8, haz), 0.0, 1.0), 0.5 + 0.5 * roll, 1.0)
	for i in n:          # no point stands much higher than the lowest one beside it: snow lies in slopes, not in folded curtains
		if deep[i]: continue
		if i % nx and not deep[i - 1]: ys[i] = minf(ys[i], ys[i - 1] + STEEP)
		if i >= nx and not deep[i - nx]: ys[i] = minf(ys[i], ys[i - nx] + STEEP)
	for i in range(n - 1, -1, -1):
		if deep[i]: continue
		if i % nx < nx - 1 and not deep[i + 1]: ys[i] = minf(ys[i], ys[i + 1] + STEEP)
		if i < n - nx and not deep[i + nx]: ys[i] = minf(ys[i], ys[i + nx] + STEEP)
	var raw := ys.duplicate()
	for i in n:
		if far[i] > 6.0 and i > nx and i < n - nx - 1: ys[i] = raw[i] * 0.4 + (raw[i - 1] + raw[i + 1] + raw[i - nx] + raw[i + nx]) * 0.15
		vs[i] = Vector3((x0 + i % nx) * STEP, ys[i], (z0 + i / nx) * STEP)
	for k_: Vector3i in hills_:          # each mountain stands as deep as the lowest snow round its foot: never a plate in the air
		var q: Array = hills_[k_]; var low_ := 0.5
		for o in 12: for t in [0.55, 0.85]: var at: Vector2 = q[0] + Vector2.from_angle(o * TAU / 12) * q[1] * t; var i := clampi(roundi(at.x / STEP) - x0, 0, nx - 1) + clampi(roundi(at.y / STEP) - z0, 0, nz - 1) * nx; if not deep[i]: low_ = minf(low_, ys[i] - 0.6)
		q.append(snappedf(maxf(low_, -6.0), 0.5))
	_crags(j, d, vs, cs, far, floor_, x0, z0, nx)
	var ns := PackedVector3Array(); ns.resize(n); var ix := PackedInt32Array(); var ax := PackedInt32Array()
	for z in nz:
		for x in nx:
			var i := z * nx + x; ns[i] = Vector3((ys[i - 1] if x > 0 else ys[i]) - (ys[i + 1] if x < nx - 1 else ys[i]), 2.0 * STEP, (ys[i - nx] if z > 0 else ys[i]) - (ys[i + nx] if z < nz - 1 else ys[i])).normalized()
			if x == nx - 1 or z == nz - 1: continue
			if deep[i] or deep[i + 1] or deep[i + nx] or deep[i + nx + 1] or minf(cs[i].g, minf(cs[i + 1].g, minf(cs[i + nx].g, cs[i + nx + 1].g))) > 0.98 or far[i] + far[i + 1] + far[i + nx] + far[i + nx + 1] == 0.0: continue
			(ix if maxf(cs[i].g, maxf(cs[i + 1].g, maxf(cs[i + nx].g, cs[i + nx + 1].g))) < THICK else ax).append_array([i, i + 1, i + nx, i + 1, i + nx + 1, i + nx])          # what goes into the mist is see-through
	j.field = null
	var m := ArrayMesh.new(); var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = vs; arr[Mesh.ARRAY_NORMAL] = ns; arr[Mesh.ARRAY_COLOR] = cs
	for q in [[ix, field_mat], [ax, field_air]]: if q[0]: arr[Mesh.ARRAY_INDEX] = q[0]; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); m.surface_set_material(m.get_surface_count() - 1, q[1]); j.field = m

## The ridge goes on behind itself: groups of snow-capped columns stand in the snow, many near the ridge and few farther out. Never where they would hide a valley floor, and none before the setting sun. Their places are fixed in the world, so they stay where they are when land is added.
const CRAGS := 6                        ## one group at most in a square of so many hexagons
func _crags(j: Dictionary, d: Draft, vs: PackedVector3Array, cs: PackedColorArray, far: PackedFloat32Array, floor_: PackedByteArray, x0: int, z0: int, nx: int) -> void:
	var a := PackedFloat32Array(); var n := vs.size(); var eye: Vector2 = j.sun[2]; var beam := Vector2.from_angle(j.sun[0]); var box: Rect2 = (j.box as Rect2).grow(34.0); var lo := Hex.at(box.position.x, box.position.y) / CRAGS - Vector2i.ONE; var hi := Hex.at(box.end.x, box.end.y) / CRAGS + Vector2i.ONE; var had: Dictionary = j.get("crags_", {}); var now := {}
	for gx in range(lo.x, hi.x): for gz in range(lo.y, hi.y):
		var r := absi(hash(Vector3i(gx, gz, 311))); var mid := Vector2i(gx * CRAGS + r % CRAGS, gz * CRAGS + r / 11 % CRAGS); var tall := 2 + r / 101 % 4
		for q: Array in Hex.near(mid.x & 1, 2):
			var v: Vector2i = mid + q[1]; var s := absi(hash(Vector3i(v.x, v.y, 97))); var lvl := tall - int(q[0]) - s % 2
			if lvl < 1 or q[0] == 2 and s / 7 % 3 or d.known(v): continue
			var c := Hex.centre(v); var x := roundi(c.x / STEP) - x0; var i := x + (roundi(c.y / STEP) - z0) * nx
			if x < 1 or x >= nx - 1 or i < nx or i >= n - nx: continue
			var f := far[i]; if f < 4.0 or f > 32.0 or cs[i].r < 0.75 or cs[i].g > (0.90 if f < 12.0 else 0.62) or r / 1009 % 100 > lerpf(110.0, 34.0, (f - 4.0) / 28.0): continue
			var y := minf(vs[i].y, minf(minf(vs[i - 1].y, vs[i + 1].y), minf(vs[i - nx].y, vs[i + nx].y))); var top := (vs[i].y + y) * 0.5 + lvl * Hex.LEVEL + 0.15; var clear := true
			for o in range(1, ceili((top + 3.0) * 1.3 / STEP) + 1): for w_ in [-1, 0, 1]: var e: int = i - o * nx + w_; if e >= 0 and floor_[e]: clear = false
			if not clear or c.distance_to(eye) > 50.0 and absf((c - eye).angle_to(beam)) < deg_to_rad(9.0): continue
			if j.hills_.values().any(func(h): return c.distance_to(h[0]) < h[1] * 0.62): continue
			now[v] = true; var tint := tones[3] * (0.97 + 0.05 * (s % 13 / 13.0)); var hazy_ := clampf(cs[i].g * lerpf(0.45, 1.0, smoothstep(6.0, 14.0, f)), 0.0, 0.9); a.append_array([1.0, 0.0, 0.0, c.x, 0.0, top - y + 4.0, 0.0, y - 4.0, 0.0, 0.0, 1.0, c.y, tint.r, tint.g, tint.b, 1.0, (hazy_ if had.has(v) or not j.piece else -float(num) if hazy_ < 0.01 else num + hazy_), 3.0, -9.0, 0.0])
	j.crags = a; j.crags_ = now
## No mountain lies on the valley: one that would cover an owned hexagon, or low land that may come next, gets narrower until it covers none, or it goes, and its shoulders with it.
static func _fit_hills(l: Dictionary, d: Draft) -> void:
	var at := PackedVector3Array(); for src: Dictionary in [d.bh, d.outer]: for v: Vector2i in src: if src == d.bh or src[v] < 4: var c := Hex.centre(v); at.append(Vector3(c.x, maxf(d.level(v), 0.0) * Hex.LEVEL + 0.05, c.y))
	for k: Vector3i in l.keys():
		if k.z > 0 and not l.has(Vector3i(k.x, k.y, 0)): l.erase(k); continue
		var h: Array = l[k]; var p: Vector2 = h[0]; var near := PackedVector2Array()          # how far, how high
		for q in at: if absf(q.x - p.x) < h[1] * 1.35 and absf(q.z - p.y) < h[1] * 1.35: near.append(Vector2(maxf(Vector2(q.x, q.z).distance_to(p) - 1.0, 0.0), q.y))
		var k_ := 1.0; while h[1] * k_ >= LEAST and Array(near).any(func(q): return 0.5 + slope(h[3], q.x / (h[1] * k_)) * (h[2] * k_ + 0.5) > q.y): k_ *= 0.88
		if h[1] * k_ < LEAST and (k_ < 1.0 or k.z == 0): l.erase(k); continue
		h[1] *= k_; h[2] *= k_
const LEAST := 11.0                     ## a narrower mountain is a tent
## How high the model of a mountain reaches at that distance from its middle, both as a share of the whole: the highest of all its sides.
static var _slope := {}
static func slope(k: String, r: float) -> float: var s: PackedFloat32Array = _slope[k]; var i := int(r * 20.0); return s[i] if i < s.size() else 0.0
static func slopes() -> void:
	for k in ["a", "b", "c", "d"]:
		if _slope.has(k): continue
		var s := PackedFloat32Array(); s.resize(32); var m := stone("mount_" + k)
		for i in m.get_surface_count():
			for v: Vector3 in m.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]: var q := int(Vector2(v.x, v.z).length() * 20.0); if q < 32: s[q] = maxf(s[q], v.y)
		for i in range(30, -1, -1): s[i] = maxf(s[i], s[i + 1])          # none between two points is missed
		_slope[k] = s
## Where the sun of the picture sets: over the lowest place of the skyline, not far from the middle of the hero view. [direction (angle of x, z), degrees up, the eye].
static func _sun_place(d: Draft, pieces: int) -> Array:
	var v: Array = hero_view(d.w, pieces); var eye: Vector3 = v[0]; var ahead := Vector2(v[1].x - eye.x, v[1].z - eye.z).angle(); var sky := PackedFloat32Array(); sky.resize(101); sky.fill(-13.0); var e := Vector2(eye.x, eye.z)          # half degrees, 25 to each side
	for src: Dictionary in [d.bh, d.outer]:
		for c: Vector2i in src:
			var h := d.level(c)
			if h < 0 or d.mist.get(c, 0.0) > 0.86: continue
			var to := Hex.centre(c) - e; var far := to.length(); var off := rad_to_deg(wrapf(to.angle() - ahead, -PI, PI))
			if far < 34.0 or absf(off) > 26.0: continue
			var up := rad_to_deg(atan((h * Hex.LEVEL + (1.2 if h > 6 else 0.4) - eye.y) / far)); var wide := rad_to_deg(1.0 / far)
			for k in range(maxi(floori((off - wide) * 2.0) + 50, 0), mini(ceili((off + wide) * 2.0) + 50, 100) + 1): sky[k] = maxf(sky[k], up)
	var best := 0.0; var least := INF; var height := -13.0
	for k in range(14, 87):          # 18 degrees to each side
		var top := -13.0; var mean := 0.0
		for q in range(-5, 6): top = maxf(top, sky[k + q] - 0.10 * absf(q)); mean += sky[k + q] / 11.0
		var off := (k - 50) * 0.5; var price := top + 0.5 * mean + 0.05 * absf(off)
		if price < least: least = price; best = off; height = top
	var kings_: Array = d.w.land.kings; var by := INF          # where two kings stand at the end of the view it sets between them, as in the picture
	for i in kings_.size(): for q in i:
		var p := (Hex.centre(kings_[i][0]) + Hex.centre(kings_[q][0])) / 2; if Hex.centre(kings_[i][0]).distance_to(Hex.centre(kings_[q][0])) > 26.0 or p.distance_to(e) < 40.0: continue
		var off := rad_to_deg(wrapf((p - e).angle() - ahead, -PI, PI)); if absf(off) > 18.0 or absf(off) >= by: continue
		var at := roundi(off * 2.0) + 50; var top := maxf(sky[at], maxf(sky[at - 1], sky[at + 1])); var foot := maxf(d.level(kings_[i][0]), 0.0) * Hex.LEVEL
		if top < rad_to_deg(atan((foot + 7.0 - eye.y) / p.distance_to(e))): by = absf(off); best = off; height = top
	return [ahead + deg_to_rad(best), clampf(height + Daylight.DIP + 0.9, 2.8, 8.5), e]

# ==================================================================== back on the main thread
## Lists what is to be done; _next() does one small thing of it.
func _hand_over() -> void:
	stage_ = 2; var d: Draft = job.draft; todo = [[_swap]]
	for ch in job.gone: todo.append([_drop, ch])
	for p: Array in d.packs:
		var set_: Dictionary = b.layers.get_or_add([p[0], p[1]], {})
		for k in set_: if not p[2].has(k): todo.append([_hide, p[0], p[1], k])
		for k in p[2]: todo.append([_batch, p[0], p[1], k, p[2][k]])
	for ch in d.plain: todo.append([_columns, ch, d.plain[ch]])
	for p in wild.signs.keys() + job.patches.keys(): if wild.signs.get(p) != (job.patches[p][0] if job.patches.has(p) else null): if not todo.any(func(q): return q[0] == wild.take and q[1] == p): todo.append([wild.take, p, job.patches.get(p)])
	todo.append([_river]); todo.append([_picture])
	for g in job.falls: todo.append([_cascade, g, job.falls[g]])
	todo.append([_marks]); todo.append([_country_now])
	for k in hills.keys(): if not job.hills_.has(k): todo.append([_sink, k])
	for k in job.hills_: if not hills.has(k): todo.append([_hill, k, job.hills_[k]])
	for k in job.hills_:
		if not hills.has(k): continue
		if job.hills_[k][1] < hills[k][3] - 0.02: todo.append([_narrow, k, job.hills_[k]])
		elif hills[k][6] != job.hills_[k][8]: todo.append([_refoot, k, job.hills_[k][8]])
	if job.has("leaving") and job.leaving: todo.append([_old_mist])
	todo.append([_awake])
func _next() -> void:
	var t := Time.get_ticks_usec(); var q: Array = todo.pop_front(); (q[0] as Callable).callv(q.slice(1)); t = Time.get_ticks_usec() - t; ran.append((q[0] as Callable).get_method())
	if t > slow[0]: slow = [t, (q[0] as Callable).get_method() + (" " + str(q[3]) if q.size() > 3 else "")]
func _swap() -> void:
	var d: Draft = job.draft; var w: World = job.world
	for p in w.get_property_list(): if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE: b.w.set(p.name, w.get(p.name))
	b.w.set_meta("coat", w.get_meta("coat")); b.w.set_meta("lands", w.get_meta("lands"))
	b.bh = d.bh; b.outer = d.outer; b.mist = d.mist; b.chunks = d.chunks; b.sunk = d.sunk; b.ways = d.ways; b.over_ways = d.over_ways; b.heaps = d.heaps; b.brows = d.brows; b.inland = {}; b.damp = d.damp; (b as Ground).wet = d.wet; (b as Ground).brink = d.brink; (b as Ground).torrents = d.torrents; (b as Ground).wild = d.wild; (b as Ground).home = d.home; (b as Ground).old = d.old; (b as Ground).dry.clear(); b.road = d.road; b.built = b.w.occ.duplicate(); b.late = {}
	ground = Rect2(b.w.land.box.position - Vector2(1.0, 0.9), b.w.land.box.size + Vector2(2.0, 1.8))
func _drop(ch: Vector3i) -> void:
	for g in [Board.GROUND, Board.PAVING, Board.NATURE]: for mi in b.layers.get([ch, g], {}).values(): b.who.erase(mi.multimesh); mi.queue_free()
	for g in [Board.GROUND, Board.PAVING, Board.NATURE]: b.layers.erase([ch, g])
	for x: Dictionary in [fars, woods, airs]: if x.has(ch): x[ch].queue_free(); x.erase(ch)
func _hide(ch: Vector3i, g: int, k: String) -> void: var mi: MultiMeshInstance3D = b.layers[[ch, g]][k]; mi.visible = false; mi.multimesh.visible_instance_count = 0; b.who[mi.multimesh] = PackedInt32Array()
func _batch(ch: Vector3i, g: int, k: String, l: Array) -> void: var mm := b.batch(ch, b.layers[[ch, g]], k); fill(mm, l[0], l[2], l[1].size()); b.who[mm] = l[1]
static func fill(mm: MultiMesh, list: PackedFloat32Array, room: int, n: int) -> void:
	mm.visible_instance_count = -1
	if mm.instance_count != room:
		mm.instance_count = room
		if room: mm.set_instance_transform(0, Transform3D())          # this way the lists stay in main memory too: to change one tree later does not wait for the card
	if room: mm.buffer = list
	mm.visible_instance_count = n
func _columns(ch: Vector3i, l: Array) -> void:
	if not fars.has(ch):
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = _prism(); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = far_mat; add_child(mi); fars[ch] = mi; mi.visible = false
	fill(fars[ch].multimesh, l[0], l[1], l[1])
	if l[5] and not airs.has(ch):
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = _prism(); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = air_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); airs[ch] = mi
	if airs.has(ch): fill(airs[ch].multimesh, l[4], l[5], l[5])
	if l[3] and not woods.has(ch):
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = model("wood_far"); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = b.plant_mat; add_child(mi); woods[ch] = mi; mi.visible = false
	if woods.has(ch): fill(woods[ch].multimesh, l[2], l[3], l[3])
func _river() -> void: if b.water_mi: fill(b.water_mi.multimesh, job.water, job.water.size() / 16, job.water.size() / 16)
## The new picture of the river, with its stones, in one go: water and shores must never read half of it.
func _picture() -> void:
	var m := b.land; var o: HighMap = job.draft.land; m.push = o.push; m.current = o.current; m._wet = o._wet; m._beside = o._beside; m._springs = o._springs; (m as HighMap).drains = o.drains; (m as HighMap).aloft = o.aloft; m._deep = o._deep; m._lo = o._lo; m._hi = o._hi; m._still = 0; m._dirty = false; m._stones_too = false; m.banks.clear(); m._img = o._img; m._tex = ImageTexture.create_from_image(m._img); m.stones = job.stones; m.near = job.near
	var a: Rect2 = job.area; var sm: ShaderMaterial = m._sheet.material; sm.set_shader_parameter("cells", m._tex)
	if a != m.area or m.first != o.first:
		m.area = a; m.first = o.first; m.dots = job.dots; if m.size != SHEET * Vector2i(1, 2): m.size = SHEET * Vector2i(1, 2)
		sm.set_shader_parameter("area", Vector4(a.position.x, a.position.y, a.size.x, a.size.y)); sm.set_shader_parameter("first", Vector2(m.first)); for x in m.mats: m._tell(x)
	if m.sand != 0.22: m.sand = 0.22; for x in m.mats: x.set_shader_parameter("sand", 0.22)
	if not parts:
		parts = Parts.new(); parts.setup(m); var sp := Spots.new(); sp.m = m; sp.material = m._spots.material; m._spots.queue_free(); m._spots = sp; m.add_child(sp)
	(m._spots as Spots).was_ = 0
	m._sheet.visible = false; parts.plain.visible = true; parts.take(job.parts, job.draft.damp); m.last.clear(); var fresh: Array = job.draft.fresh.keys(); for i in range(0, fresh.size(), maxi(1, fresh.size() / 12)): m.last.append(Hex.centre(fresh[i]))
	m._show()
	if job.piece: for i in clampi(roundi(b.waves.spots.size() / 9.0) - b.waves.groups.size(), 0, 6): b.waves.groups.append({"at": Vector2(-99, -99), "until": b.waves.clock + 2.5, "waves": []})
## Where one has dug the brow or the foot of a wild fall away, no water falls any more.
func _parch() -> void:
	var l: Array = (b as Ground).dry
	for g: Vector2i in torrents.keys(): if g.x > 2048 and torrents[g][0].any(func(f): return f.top in l or f.foot in l): _cascade(g, {})
	l.clear()
func _cascade(g: Vector2i, f: Dictionary) -> void:
	for n in torrents.get(g, [[], []])[1]: n.queue_free()
	if f.is_empty(): torrents.erase(g); return
	if not f.has("sheets"): torrents[g] = [f.list, []]; return
	var all: Array = [show_mesh(f.sheets[0], mat("torrent", {"veil": 0.0}, 1, "0")), show_mesh(f.sheets[1], mat("torrent", {"veil": 1.0}, 2, "1")), many(_plate(), mat("rings", {}, 1), f.rings), many(stone("puff"), mat("puff"), f.puffs)]; var quad := QuadMesh.new(); quad.size = Vector2(2, 2); all.append(many(quad, mat("spray", {}, 6), f.spray)); all[0].layers = 2; all[1].layers = 2; all[4].extra_cull_margin = 6.0
	for n: GeometryInstance3D in all: n.visibility_range_end = 240.0 if n == all[0] else 90.0; if job.piece and f.fresh: late_show(n, f.at)
	torrents[g] = [f.list, all]
## The landmarks: kings, frozen falls, crystals, falling water. They come up with the ground they stand on.
func _marks() -> void:
	var p: Grow.Piece = job.piece; var l: Land = p.land if p else b.w.land; var before := kings.size()
	for i in range(0, l.kings.size()):
		var k: Array = l.kings[i]; var pair: Array = l.kings.filter(func(o): return o != k); var mid := flat(k[0]).lerp(flat(pair[0][0]), 0.5) if pair else stand
		var key := "king%d_%d" % [num, i]; mat("monument", KINGLY.merged({"spot": Vector3(mid.x, 9.0, mid.y - 45.0)}), 8, key); var c := flat(k[0]); var mi := show_mesh(stone("king_" + "ab"[kings.size() % 2]), _mats["monument" + key], Vector3(c.x, maxf(b.level(k[0]), 0) * Hex.LEVEL, c.y), Hex.dir_yaw(k[1]), Vector3.ONE * (k[2] if k.size() > 2 else 1.0), true); mi.lod_bias = 2.0; kings.append(mi); come(mi, c, 14.0)
	glacier(l.ice)
	for v: Vector2i in l.crystal: if not b.things.has(v) and not b.w.occ.has(v): var n := Wonders.spring(b, v); b.add_child(n); n.rotation.y = n.get_meta("yaw"); n.position = b.spot(v); b.things[v] = n; pop(n, flat(v))
const KINGLY := {"haze": -0.02, "foot_haze": 0.0, "foot_air": 0.0, "in_run": 1.0}          ## one walks past them: clear stone down to the ground, no mist in it
func when(at: Vector2) -> float: return at.distance_to(job.mouth) / PACE if job.has("mouth") else 0.0
func come(n: Node3D, at: Vector2, deep: float) -> void:
	if not job.piece: return
	var y := n.position.y; n.position.y = y - deep; n.visible = false; rising.append(func(t: float) -> void: var k := clampf((t - when_(n, at) - 0.30) / 0.95, 0.0, 1.0); n.visible = k > 0.0; n.position.y = y - deep * pow(1.0 - k, 3.0))
func pop(n: Node3D, at: Vector2) -> void: if job.piece: n.scale = Vector3.ONE * 0.001; rising.append(func(t: float) -> void: var k := clampf((t - when_(n, at) - 0.70) / 0.45, 0.0, 1.0) - 1.0; n.scale = Vector3.ONE * maxf(1.0 + k * k * (2.7 * k + 1.7), 0.001))
func late_show(n: GeometryInstance3D, at: Vector2) -> void: n.visible = false; rising.append(func(t: float) -> void: var k := clampf((t - when_(n, at) - 0.85) / 0.5, 0.0, 1.0); n.visible = k > 0.0; n.transparency = 1.0 - k)
func when_(n: Node3D, at: Vector2) -> float:
	if not n.has_meta("when"): n.set_meta("when", at.distance_to(_from) / PACE)
	return n.get_meta("when")
var rising: Array[Callable] = []         ## what the main thread moves while land rises, each with the clock
var sunken: Array[Node3D] = []
var _from := Vector2.ZERO
func many(m: Mesh, material: Material, list: Array, shadow := false) -> MultiMeshInstance3D:
	if material == b.tile_mat and num: for q in list: q[1] = Color(-float(num), q[1].g, q[1].b, q[1].a)          # it rises with the hexagons
	return super(m, material, list, shadow)
var crags_ := {}
func _country_now() -> void: crags_ = job.crags_; fill(crags.multimesh, job.crags, job.crags.size() / 20, job.crags.size() / 20); field.mesh = job.field; sun_want = Vector2(job.sun[0], job.sun[1]); sun_eye = job.sun[2]
func _hill(k: Vector3i, h: Array) -> void:
	var p: Vector2 = h[0]; var key := "h%d_%d_%d" % [k.x, k.y, k.z]; var near: Vector2 = h[6]; mat("mount", {"land": Vector4(near.x - 10.0, near.y - 10.0, 20.0, 20.0), "spot": Vector3(near.x, 9.0, p.y - 45.0)}, 0, key)
	var mi := show_mesh(stone("mount_" + h[3]), _mats["mount" + key], Vector3(p.x, h[8], p.y), deg_to_rad(h[4]), Vector3(h[1], h[2] + 1.0 - h[8], h[1])); mi.set_instance_shader_parameter("line", h[5]); mi.lod_bias = 1.0; var q := [mi, p.x, p.y, h[1], h[2] + 1.0, 0.0, h[8]]; hills[k] = q; peaks.append(q)
	if job.piece: mi.position.y = -h[2] - 8.0; rising.append(func(t: float) -> void: mi.position.y = lerpf(-h[2] - 8.0, h[8], smoothstep(0.5, 2.5, t)))
## The snow round a mountain lies otherwise now: its foot goes down or comes up, its peak stays.
func _refoot(k: Vector3i, to: float) -> void: var q: Array = hills[k]; var mi: MeshInstance3D = q[0]; mi.scale.y = q[4] - to; mi.position.y = to; q[6] = to
## The valley comes nearer: the mountain draws back while the land rises.
func _narrow(k: Vector3i, h: Array) -> void:
	var q: Array = hills[k]; var mi: MeshInstance3D = q[0]; var a := mi.scale; var y := mi.position.y; var to := Vector3(h[1], h[2] + 1.0 - h[8], h[1]); q[3] = h[1]; q[4] = h[2] + 1.0; q[6] = h[8]
	if not job.piece: mi.scale = to; mi.position.y = h[8]; return
	rising.append(func(t: float) -> void: var s := smoothstep(0.0, 1.2, t); mi.scale = a.lerp(to, s); mi.position.y = lerpf(y, h[8], s))
## A mountain where the valley goes on now: it sinks back into the mist.
func _sink(k: Vector3i) -> void:
	var q: Array = hills[k]; hills.erase(k); peaks.erase(q); var mi: MeshInstance3D = q[0]; var y := mi.position.y; sunken.append(mi); rising.append(func(t: float) -> void: mi.position.y = y - (q[4] + 2.0) * smoothstep(0.0, 1.0, t))
func _old_mist() -> void: var mi := MultiMeshInstance3D.new(); mi.multimesh = MultiMesh.new(); mi.multimesh.transform_format = MultiMesh.TRANSFORM_3D; mi.multimesh.use_colors = true; mi.multimesh.use_custom_data = true; mi.multimesh.mesh = _prism(); mi.material_override = far_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); fill(mi.multimesh, job.leaving, job.leaving.size() / 20, job.leaving.size() / 20); sunken.append(mi)
func _awake() -> void: b.drawn = b.bh.hash()

# ------------------------------------------------------------------ every frame
var sun_now := Vector2(INF, 0.0)        ## where it stands (direction, degrees up); it glides to its new place while land rises
var sun_want := Vector2.ZERO
var sun_eye := Vector2.ZERO
## Leads the sun of Daylight to the place _sun_place() has found.
func shine(dt: float) -> void:
	if not light or not "notch" in light: return
	var fresh := sun_now.x == INF; var was_ := sun_now
	if fresh: sun_now = sun_want
	else: sun_now = Vector2(lerp_angle(sun_now.x, sun_want.x, 1.0 - exp(-dt * 1.8)), lerpf(sun_now.y, sun_want.y, 1.0 - exp(-dt * 1.8)))
	if fresh or absf(angle_difference(was_.x, sun_now.x)) > 0.0002:
		var home := Vector2(Daylight.STAND.x, Daylight.STAND.z + Daylight.STAND.w * cos(deg_to_rad(Daylight.LOW))); light.notch = (sun_eye + Vector2.from_angle(sun_now.x) * 1800.0 + home * 1.6) / 2.6; light.set_night(light.n)
	var r: float = light.hour; light.disc[0] = Daylight.along(Daylight.SUN_WAY, r) + Vector2(0, (sun_now.y - 2.8) * smoothstep(0.20, 0.42, r)); light.disc[1] = Daylight.along(Daylight.MOON_WAY, r) + Vector2(0, sun_now.y - 2.8); light.stand_discs()
func _process(dt: float) -> void:
	if b and (b as Ground).dry: _parch()
	super(dt); see(); shine(dt); var step := minf(dt, 0.034)
	if stage_ == 1:
		clock += step; _from = job.mouth; tell(Vector4(_from.x, _from.y, -1.0, num), Vector4(job.mid.x, job.mid.y, job.far, 0.82 * smoothstep(0.0, GATHER, clock)))
		if (clock > GATHER or hurry) and WorkerThreadPool.is_task_completed(task): WorkerThreadPool.wait_for_task_completion(task); _hand_over()
	elif stage_ == 2:
		var t := Time.get_ticks_usec(); var first := true
		while todo and Time.get_ticks_usec() - t < (8000 if hurry else BUDGET):
			if not hurry and (todo[0][0] as Callable).get_method() in ALONE:
				if first: _next()
				break
			_next(); first = false
		if todo.is_empty(): stage_ = 3; clock = LENGTH if hurry else HEAD; taken.emit(job.piece)
	elif stage_ == 3:
		clock += step; show_at(clock)
		if clock >= LENGTH: _done()
	elif stage_ == 4:
		if WorkerThreadPool.is_task_completed(task): _asked()
## The growing at a moment (seconds), for pictures too.
func show_at(t: float) -> void:
	tell(Vector4(_from.x, _from.y, t, num), Vector4(job.mid.x, job.mid.y, job.far, 0.82 - 0.82 * smoothstep(0.5, 2.2, t))); for c in rising: c.call(t)
func _done() -> void:
	for c in rising: c.call(99.0)
	for n in sunken: n.queue_free()
	sunken.clear(); rising.clear(); hurry = false; tell(Vector4(0, 0, 99, num), Vector4.ZERO); billows.visible = false; stage_ = 0; busy = false; var p: Grow.Piece = job.piece; job.draft.over_with(); job = {}; risen.emit(p)
func tell(rise: Vector4, veil: Vector4) -> void: for m in mats: m.set_shader_parameter("rise", rise); m.set_shader_parameter("veil", veil)
## Banks of mist over the place where the land will come.
func swell(p: Grow.Piece) -> void:
	var l: Array = p.land.h.keys(); var out: Array = p.land.beyond.keys(); var n := 90; var mm := billows.multimesh; mm.instance_count = n; billows.visible = true; var lo := Vector2(INF, INF); var hi := -lo
	for i in n:
		var v: Vector2i = l[(i * 37) % l.size()] if i % 3 else out[(i * 101) % out.size()]; var c := flat(v); var big := 2.6 + 2.4 * rolled(i, 3); lo = lo.min(c); hi = hi.max(c)
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(c.x, 0.4 + 2.2 * rolled(i, 4), c.y))); mm.set_instance_custom_data(i, Color(rolled(i, 5), big, 0.25 * rolled(i, 6), 0))
	billows.custom_aabb = AABB(Vector3(lo.x - 8, -4, lo.y - 8), Vector3(hi.x - lo.x + 16, 20, hi.y - lo.y + 16))
## Which chunks are near enough for the carved pieces. The plain columns of the misty ridges throw their shadow in either case.
func see(all := false) -> void:
	var c := get_viewport().get_camera_3d() if is_inside_tree() else null
	if not c: return
	var eye := c.global_position
	under.position.x = snappedf(eye.x, 8.0); under.position.z = snappedf(eye.z - 60.0, 8.0)
	for i in 3: sheets[i].position.x = snappedf(eye.x, 8.0); sheets[i].position.z = snappedf(eye.z - 60.0, 8.0)
	var reach: float = 9999.0 if all else Deck.look("carved"); for m in [b.tile_mat, b.plant_mat, far_mat]: m.set_shader_parameter("edge_at", Vector4(eye.x, eye.z, eye.y * 0.8, reach))
	wild.see(eye)
	for ch: Vector3i in fars:
		var n := float(Board.CHUNK * (2 if ch.z else 1)); var mid := Vector2((ch.x + 0.5) * n * 1.5, (ch.y + 0.5) * n * Hex.S3); var h: Node3D = (b as Ground).holder(ch); var f: MultiMeshInstance3D = fars[ch]; var away := Vector2(mid.x - eye.x, mid.y - eye.z).abs(); var half := Vector2(n * 0.75 + 1.0, n * 0.866 + 1.0)
		var near := Vector3(maxf(away.x - half.x, 0.0), eye.y * 0.8, maxf(away.y - half.y, 0.0)).length() < reach + 4.6; var far := Vector3(away.x + half.x, eye.y * 0.8, away.y + half.y).length() > reach - 4.6          # at the border both are there, and the shaders decide for each hexagon (far_off)
		h.visible = near; f.visible = far or ch.z == 1 or stage_ > 1
		if woods.has(ch): woods[ch].visible = far or ch.z == 1

# ------------------------------------------------------------------ the camera of grown land
## Where the eye stands: [position, what it looks at, field of view]. look: x and z in the middle of the picture, zoom: how far away (the game's 38), steep: radians added so that nothing hides the middle (game.clear_view).
static func play_view(look: Vector2, zoom: float, yaw := 0.0, under := 0.0, steep := 0.0) -> Array:
	var near := smoothstep(38.0, 12.0, zoom); var wide := smoothstep(46.0, 130.0, zoom); var p := deg_to_rad(lerpf(lerpf(50.0, 46.0, near), 58.0, wide)) + steep; var turn := Basis(Vector3.UP, yaw); var at := Vector3(look.x, under, look.y)
	return [at + turn * Vector3(0, sin(p), cos(p)) * zoom, at + turn * Vector3(0, 0, -zoom * 0.05), lerpf(44.0, 40.0, wide)]
## How far the player may draw back: until the piece he looks at and its neighbours fit, on large land until about half of it does.
static func play_far(w: World) -> float: return clampf(46.0 + 0.34 * maxf(w.land.box.size.y - 50.0, w.land.box.size.x * 1.2 - 70.0), 60.0, 150.0)
## Where sun and moon stand over grown land: straight up the valley, so far off that it hardly changes while the player looks round. For Daylight.notch, once at the start.
static func notch_of(l: Land) -> Vector2: return Vector2(l.look.x, Hex.centre(l.castle).y - 900.0)
## The view of the picture: low behind the castle, up the valley into the sun. It climbs a little as the land grows and turns to where most of it lies, 14 degrees at most.
static func hero_view(w: World, pieces: int) -> Array:
	var l := w.land; var c := Hex.centre(l.castle); var k := smoothstep(0.0, 20.0, pieces); var s := 0.0; var n := 0.0
	for v: Vector2i in l.h: var q := Hex.centre(v) - Vector2(l.look.x, c.y); if q.y < -8.0 and q.y > -110.0 and l.h[v] < 4: s += clampf(q.x / -q.y, -0.6, 0.6); n += 1.0
	var home := Vector2(l.look.x, c.y); var yaw := clampf(-atan(s / maxf(n, 1.0)), -0.245, 0.245); var tilt := deg_to_rad(lerpf(17.0, 19.0, k)); var high := lerpf(18.5, 29.5, k); var at := Vector3(home.x, 0, home.y) + Basis(Vector3.UP, yaw) * Vector3(0, high, lerpf(29.0, 41.0, k))
	return [at, at + Basis(Vector3.UP, yaw) * Vector3(0, -sin(tilt), -cos(tilt)) * 40.0, 46.0]
## Looking down on an open end, with room beyond it for the cards.
static func choice_view(mouth: Vector2) -> Array: return [Vector3(mouth.x, 44.0, mouth.y + 49.0), Vector3(mouth.x, 0.0, mouth.y - 6.0), 40.0]

# ------------------------------------------------------------------ small things
static func _mean(m: Mesh, top: bool) -> Color:
	var s := Vector3.ZERO; var n := 0.0
	for i in m.get_surface_count():
		var a := m.surface_get_arrays(i); if a.is_empty() or a[Mesh.ARRAY_VERTEX] == null: continue          # without a window (tests) a shape is now and then not there yet
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] else PackedColorArray(); var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] else PackedInt32Array(range(v.size()))
		if c.is_empty(): continue
		for t in range(0, ix.size(), 3):
			var x := (v[ix[t + 2]] - v[ix[t]]).cross(v[ix[t + 1]] - v[ix[t]]); var area := x.length()
			if area < 1e-7 or (x.y / area > 0.6) != top: continue
			for k in 3: var q := c[ix[t + k]]; s += Vector3(q.r, q.g, q.b) * area; n += area
	return Color(s.x / n, s.y / n, s.z / n) if n > 0.0 else Color(0.3, 0.3, 0.3)
static var _column: ArrayMesh
static func _prism() -> ArrayMesh:          ## a whole column 1 high: from afar no gap may show between two
	if _column: return _column
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 6:
		var a := i * PI / 3.0; var c := (i + 1) * PI / 3.0; var p := Vector3(cos(a), 0, sin(a)); var q := Vector3(cos(c), 0, sin(c)); var up := Vector3.UP; st.set_normal((p + q).normalized())
		for v in [p, q, q + up, p, q + up, p + up]: st.add_vertex(v)
		st.set_normal(Vector3.UP); for v in [up, p + up, q + up]: st.add_vertex(v)
	_column = st.commit(); return _column
