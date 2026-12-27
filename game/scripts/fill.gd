class_name Fill
extends Node3D
## The wild land of a run: woods in masses, glades with flowers and stones, old walls and stone circles, pools and falling water on the empty land outside and on bare rock nobody can use. Every kind of land (regions.gd) has a face of its own.
## Looks only. No rule reads this, nothing stands on a hexagon one would build on (the few crags a small tower could climb far from every road lose their trees as soon as something stands there), and nothing hides an enemy, a tower, a road or a workplace: tall() says how tall a thing may be.
## Grown calls plan() on its thread, then hands over the lists of the patches that look different now. The same run always gets the same land.
enum {FIRS, GROVES, WATERS, RUINS, THORNS}
const PATCH := 12                       ## hexagons along each side of a batch
const AWAY := 6                         ## so many steps from every road bare rock is of no use: the small towers that can climb it reach three
const WOODS := [0.74, 0.58, 0.54, 0.44, 0.54]          ## how much of the land is wood, by kind
const LEAFY := [6, 42, 24, 16, 4]       ## leafy trees of 100
const SITES := [0.42, 0.46, 0.40, 0.95, 0.60]          ## how often an old place lies in a square of the map
const FALLS := [0.55, 0.45, 1.0, 0.40, 0.45]
const KIND := {
	"The Old Wood": FIRS, "Rock Steps": FIRS, "Glacier Bowl": FIRS, "High Side Valley": FIRS, "Hook Rock": FIRS, "Hanging Valley": FIRS,
	"Long Meadow": GROVES, "The Balcony": GROVES, "The Horseshoe": GROVES, "The Long Bend": GROVES, "Willow Bend": GROVES, "The Golden Oak": GROVES, "Wide Basin": GROVES,
	"Crescent Lake": WATERS, "Ford of the Islands": WATERS, "Lake beyond the Pass": WATERS, "Two Rivers": WATERS, "Twin Shores": WATERS, "Blue Bend": WATERS, "Meeting Waters": WATERS, "The Serpent": WATERS,
	"Twin Tables": RUINS, "The Stair": RUINS, "Stone Kings": RUINS, "Fortress Rock": RUINS, "Broken Bridge": RUINS, "Old Crossroads": RUINS, "Three Kings' Meet": RUINS, "High Road, Low Road": RUINS,
	"The Narrows": THORNS, "Raven Gate": THORNS, "Crystal Gorge": THORNS, "Island Rock": THORNS}
const NEAR := -3.0; const FAR := -4.0; const EVER := -2.0          ## INSTANCE_CUSTOM.y in plant.gdshader: only near the eye, only far from it, always
const SNOWY := 20.0                     ## INSTANCE_CUSTOM.z: snow lies on it
const OLD_STONE := Color(0.66, 0.62, 0.64)          ## weathered, not as pale as what the player builds
const STEEP := 1.28                     ## how steeply the eye looks down (52 degrees)
static var salt := 0                    ## the run's own number: the first land differs from run to run too
var g: Grown.Ground
var near := {}                          ## patch -> what is drawn close to the eye
var far := {}                           ## patch -> its plain trees
var signs := {}                         ## patch -> what it was made of
var _seen := Vector3.INF

# ==================================================================== on the thread
static func rolled(v: Vector2i, s: int) -> int: return absi(hash(Vector4i(v.x, v.y, s, salt)))
## The face of the land by a hexagon outside: that of the nearest one inside.
static func kind_of(w: World, v: Vector2i) -> int: return KIND.get(w.get_meta("lands", {}).get(v, ""), absi(salt) % 4)
## Which crags nobody needs, whose face the land outside has, where water falls. Before anything is laid.
static func plan(d: Grown.Draft) -> void:
	var steps := {}; var open := []; d.wild = {}; d.home = {}
	for v: Vector2i in d.ways: if d.bh.has(v): steps[v] = 0; open.append(v)
	for v: Vector2i in open:
		if steps[v] >= AWAY - 1: continue
		for k in 6: var u := Hex.next(v, k); if d.bh.has(u) and not steps.has(u): steps[u] = steps[v] + 1; open.append(u)
	for v: Vector2i in d.bh: if not steps.has(v) and d.bh[v] >= 5 and d.w.steep(v) and not d.w.feat.has(v) and not Wonders.coated(d.w, v) and not d.sunk.has(v): d.wild[v] = true
	var front := []; var from := {}
	for v: Vector2i in d.outer: for k in 6: var u := Hex.next(v, k); if d.bh.has(u): from[v] = u; front.append(v); break
	for v: Vector2i in front: for k in 6: var u := Hex.next(v, k); if d.outer.has(u) and not from.has(u): from[u] = from[v]; front.append(u)
	d.home = from; _pools(d); d.old = _places(d); for f in d.spills: d.old.erase(f.top); d.old.erase(f.foot)
## Water that falls: over a brow that looks at the player, from ground nobody needs, into the river or into a pool of its own on the land outside. One place at most in a square.
static func _pools(d: Grown.Draft) -> void:
	var by := {}; d.spills = []
	for src: Dictionary in [d.outer, d.wild]:
		for v: Vector2i in src:
			var l: int = d.level(v)
			if l < 5 or d.mist.get(v, 0.0) > 0.5: continue
			for k: int in [3, 2, 4]:
				var u := Hex.next(v, k)
				if not d.known(u) or d.ways.has(u) or d.w.occ.has(u) or d.w.feat.has(u) or d.mist.get(u, 0.0) > 0.5: continue
				var e := d.level(u); var out := not d.bh.has(u)
				if l - e < 4 or e > 1 or not out and e >= 0: continue          # never onto dry land the player may build on
				var c := Hex.centre(v); var sq := Vector2i(floori(c.x / 17.0), floori(c.y / 17.0)); var r := rolled(v, 30 + k) % 1000 - (1500 if e < 0 else 800 if out else 0) - (120 if k == 3 else 0)          # rather into water
				if not by.has(sq) or r < by[sq][0]: by[sq] = [r, v, u, e, out]
	for sq: Vector2i in by:
		var q: Array = by[sq]; var v: Vector2i = q[1]; var u: Vector2i = q[2]
		if rolled(sq, 33) % 100 >= FALLS[kind_of(d.w, d.home.get(v, v))] * 100.0: continue
		if q[4] and q[3] >= 0:          # a pool to fall into, three or four hexagons wide, well away from the land of the player
			var pool := [u]; for k in 6: var x := Hex.next(u, k); if d.outer.has(x) and d.outer[x] == q[3] and pool.size() < 4: pool.append(x)
			pool = pool.filter(func(x): return range(6).all(func(k): return not d.bh.has(Hex.next(x, k)) and d.known(Hex.next(x, k))))
			if u in pool: for x: Vector2i in pool: d.outer[x] = -1
		d.spills.append({"top": v, "foot": u, "wide": (0.9 + rolled(v, 34) % 60 / 100.0) if d.level(u) < 0 else 0.55, "wild": true, "thin": d.level(u) >= 0})
## How tall a thing may be on this hexagon so that nothing that counts behind it is hidden from a player who looks north.
static func tall(b: Board, v: Vector2i) -> float:
	var most := 12.0; var y := b.level(v) * Hex.LEVEL; var c := Hex.centre(v); var wild: Dictionary = (b as Grown.Ground).wild
	for dx in [0, -1, 1]:
		for k in 6:
			var u := v + Vector2i(dx, -k); var dz := c.y - Hex.centre(u).y
			if dz < 0.5 or not b.bh.has(u) or wild.has(u) and not b.w.occ.has(u): continue
			most = minf(most, (dz - (0.35 if dx == 0 else 0.1)) * STEEP + b.y_of(u) - y)
	return most
static func woody(b: Board, v: Vector2i) -> float: return b.noise.get_noise_2d(v.x * 0.62 + salt % 811, v.y * 0.70 + v.x * 0.35 + salt % 577)          ## -0.5 to 0.5, in patches of some ten hexagons
static func edge_of(kind: int, snow: bool) -> float: return (0.5 - WOODS[kind]) * 0.72 + (0.05 if snow else 0.0)          ## above this the wood begins
## The lists of all patches of the land outside: patch -> [number of what it is made of, {model: [list, how many]}].
static func patches(d: Grown.Draft) -> Dictionary:
	var by := {}; var all := {}
	for v: Vector2i in d.outer: if d.mist.get(v, 0.0) < 0.88: (by.get_or_add(Vector2i(floori(v.x / float(PATCH)), floori(v.y / float(PATCH))), []) as Array).append(v)
	for p: Vector2i in by:
		var o := {}; var sign_ := [rolled(p, 1)]
		for v: Vector2i in by[p]: var n := outside(d, v, p, o, d.old.get(v, [])); sign_.append([v, n, d.level(v), snappedf(d.mist[v], 0.05)])
		all[p] = [hash(sign_), o]
	return all
static func _add(d: Grown.Draft, o: Dictionary, k: String, v: Vector2i, t: Transform3D, tint: Color, how: float, code := 0.0) -> void:
	var q: Array = o.get_or_add(k, [PackedFloat32Array(), 0]); var x := t.basis.x; var y := t.basis.y; var z := t.basis.z; var c := t.origin; q[1] += 1
	q[0].append_array([x.x, y.x, z.x, c.x, x.y, y.y, z.y, c.y, x.z, y.z, z.z, c.z, tint.r, tint.g, tint.b, 1.0, d.flag(v, d.mist.get(v, 0.0)), how, code, float(Brow.MARK + d.brow(v)) if d.brow(v) else 0.0])          # the last number: the round ground it stands on (plant.gdshader)
static func _at(b: Board, v: Vector2i, yaw: float, wide := 1.0, high := 1.0, push := Vector3.ZERO) -> Transform3D: var c := Hex.centre(v); return Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(wide, high, wide)), Vector3(c.x, b.level(v) * Hex.LEVEL, c.y) + push)
## What stands on one hexagon outside; gives back a number for what was chosen.
static func outside(d: Grown.Draft, v: Vector2i, p: Vector2i, o: Dictionary, place: Array) -> int:
	var l: int = d.level(v); var r := rolled(v, 2); var yaw := r % 6 * PI / 3.0; var kind := kind_of(d.w, d.home.get(v, v)); var face := Regions.of(d.w, d.home.get(v, v)); var most := tall(d, v)
	if l < 0:
		if d.outer.get(v, 0) < 0 and r % 100 < 22 and d.mist[v] < 0.4: _add(d, o, "lily_" + "ab"[r / 100 % 2], v, _at(d, v, yaw, 0.9, 1.0, Vector3(0, Hex.WATER + 0.02 - l * Hex.LEVEL, 0)), d.shade(v, 3, 0.06), 0.0)
		return 1
	if place:
		for q: Array in place: _add(d, o, q[0], v, _at(d, v, q[1], q[2], q[2], q[3]), d.shade(v, 3, 0.05) * OLD_STONE, EVER, SNOWY if l >= 10 else 0.0)
		return 2 + place.size()
	var snow := l >= 10; var far_: bool = d.mist[v] > 0.55; var dense: float = woody(d, v) - edge_of(kind, snow)
	if dense > 0.0 and most > 1.15:
		var tint := d.shade(v, 11, 0.06) * (0.84 + 0.26 * (d.noise.get_noise_2d(v.x * 1.7, v.y * 1.8 + 30.0) + 0.5)); var high := minf((1.05 + 0.75 * smoothstep(0.0, 0.16, dense)) * (0.86 + r / 600 % 30 / 100.0) * (0.82 if snow else 1.0), most / 2.05); var wide := clampf(0.80 + high * 0.22, 0.85, 1.12); var code := SNOWY if snow else 0.0
		if kind == THORNS and r / 7 % 100 < 34: _add(d, o, "snag_" + "ab"[r / 11 % 2], v, _at(d, v, r % 360 * PI / 180.0, 1.0, minf(1.1, most / 2.1)), tint, 0.0); return 20
		if not snow and l <= 6 and r / 7 % 100 < LEAFY[kind]: _add(d, o, "wood_d", v, _at(d, v, yaw, wide, high), tint, NEAR, 1.0 + Regions.leaves(d.w, d.home.get(v, v))); _add(d, o, "wood_far", v, _at(d, v, yaw, wide, high), tint * Color(1.25, 1.12, 0.9), FAR); return 21
		if not far_: _add(d, o, "wood_" + "abc"[posmod(p.x + p.y * 2 + r / 13 % 2, 3)], v, _at(d, v, yaw, wide, high), tint, NEAR, code)
		_add(d, o, "wood_far", v, _at(d, v, yaw, wide, high), tint, EVER if far_ else FAR, code + 1.0 if snow else 0.0); return 22
	if far_: return 0
	var walls := []; for k in 6: var u := Hex.next(v, k); if d.known(u) and d.level(u) > l: walls.append(k)
	if snow:
		if r % 100 < 9: _add(d, o, "snag_" + "ab"[r / 100 % 2] if r / 300 % 2 and most > 1.8 else "tip_" + "ab"[r / 100 % 2], v, _at(d, v, r / 7 % 360 * PI / 180.0, 1.0, 1.0, Vector3(0, High.middle(d, v), 0)), Color.WHITE, 0.0)
		return 30
	if walls and r % 100 < (62 if l < 5 else 38):          # at the foot of a wall
		var e: int = walls[r / 100 % walls.size()]; var what: String = (["hedge_a", "fallen_a", "hedge_a"] if kind != THORNS else ["thorn_a", "fallen_a", "thorn_a"])[r / 700 % 3]
		_add(d, o, what, v, _at(d, v, Hex.dir_yaw(e), 1.0, minf(1.15, maxf(most, 0.5))), d.shade(v, 12, 0.07), 0.0, 1.0 + face[0]); return 31
	var glade := d.noise.get_noise_2d(v.x * 0.9 + 11.0, v.y * 0.95 + v.x * 0.4 - 25.0)
	if r % 100 < (10 if l < 5 else 15) and most > 0.8: _add(d, o, "rocks_" + "ab"[posmod(p.x + p.y, 2)], v, _at(d, v, yaw, 0.8 + r / 100 % 40 / 100.0, minf(0.8 + r / 700 % 50 / 100.0, most)), d.shade(v, 13, 0.06), 0.0); return 32
	if l < 5 and glade > 0.02: _add(d, o, "blossom_a", v, _at(d, v, yaw, 1.05, 1.0), d.shade(v, 14, 0.05), 0.0, 1.0 + face[0]); return 33
	if r / 9 % 100 < (60 if l < 5 else 26): _add(d, o, "green_" + "bdgc"[posmod(p.x * 3 + p.y, 4)] if l < 4 else "straw_a", v, _at(d, v, yaw), d.shade(v, 15, 0.06), 0.0); return 34
	return 0
## Old places, one at most in a square of nine hexagons: a ring of broken walls open to the player, a stone circle, fallen columns, a lone tower. Hexagon -> [[model, turn, size, moved by], ...].
static func _places(d: Grown.Draft) -> Dictionary:
	var by := {}; var o := {}; var like := func(u: Vector2i, l: int) -> bool: return (d.outer.has(u) or d.wild.has(u)) and d.level(u) == l
	for v: Vector2i in d.outer.keys() + d.wild.keys():
		var l: int = d.level(v); var m: float = d.mist.get(v, 0.0)
		if m > 0.30 or l < 0 or l > 11: continue
		var even := range(6).filter(func(k): return like.call(Hex.next(v, k), l)).size()
		if even < 3: continue
		var sq := Vector2i(floori(v.x / 9.0), floori(v.y / 9.0)); var price := rolled(v, 40) % 1000 - even * 400 + int(m * 1500.0)
		if not by.has(sq) or price < by[sq][0]: by[sq] = [price, v]
	for sq: Vector2i in by:
		var v: Vector2i = by[sq][1]; var kind := kind_of(d.w, d.home.get(v, v)); var r := rolled(sq, 41)
		if r % 100 >= SITES[kind] * 100.0: continue
		var here := [v]; for k in 6: var u := Hex.next(v, k); if like.call(u, d.level(v)): here.append(u)
		var most: float = here.map(func(u): return tall(d, u)).min(); var what := r / 100 % 100; var mid := Hex.centre(v)
		if kind == RUINS and what < 30 and most > 6.0: o[v] = [["fort_keep", r / 900 % 3 * PI / 9.0, 0.92, Vector3.ZERO]]
		if o.has(v): for u: Vector2i in here.slice(1): o[u] = [["fallen_a", Hex.dir_yaw(r / 7 % 6), 1.0, Vector3.ZERO]] if rolled(u, 42) % 2 else [["hedge_a", Hex.dir_yaw(r / 9 % 6), 1.0, Vector3.ZERO]]
		elif most > 1.9 and what < (72 if kind == RUINS else 40):
			for u: Vector2i in here:
				var l := []
				for k in [0, 1, 5, 4, 2]:          # open to the south: whoever looks sees into it
					if Hex.next(u, k) in here or rolled(u, 43 + k) % 100 < 26: continue
					l.append(["fort_wall_" + ("a" if k == 0 and rolled(u, 50) % 3 == 0 else "b" if k in [0, 1, 5] else "c"), Hex.dir_yaw(k), 1.0, Vector3.ZERO])
				if u == v: l.append(["fort_keep", r / 900 % 3 * PI / 9.0, 0.60, Vector3.ZERO] if most > 3.7 else ["relic_" + "ab"[r / 800 % 2], Hex.dir_yaw(r / 11 % 6), 1.1, Vector3.ZERO])          # the stump of a tower in the middle, or what is left of a column
				if l: o[u] = l
		elif most > 1.7:
			for u: Vector2i in here:
				if u == v: o[u] = [["tomb_" + "ab"[r / 800 % 2], r % 360 * PI / 180.0, 1.0, Vector3.ZERO]]; continue
				if rolled(u, 44) % 100 < 14: continue
				var to := (mid - Hex.centre(u)) * 0.22; o[u] = [["menhir_" + "ab"[rolled(u, 45) % 2], rolled(u, 46) % 40 / 40.0 - 0.5 + Hex.dir_yaw(Hex.dir_to(u, v)), 1.0 + rolled(u, 47) % 30 / 100.0, Vector3(to.x, 0, to.y)]]
	return o

# ==================================================================== on crags inside the land (Board.nature_in)
static func rock(b: Board, v: Vector2i) -> void:
	if (b as Grown.Ground).wild.has(v) and b.level(v) >= 5: crag(b, v)
	else: rim(b, v)
## Trees on bare rock nobody needs.
static func crag(b: Board, v: Vector2i) -> void:
	if (b as Grown.Ground).old.has(v): for q: Array in (b as Grown.Ground).old[v]: b._lists.get_or_add(q[0], []).append([_at(b, v, q[1], q[2], q[2], q[3]), b.shade(v, 3, 0.05) * OLD_STONE, v, 0.0, SNOWY if b.level(v) >= 10 else 0.0, v]); return
	var r := rolled(v, 2); var kind := kind_of(b.w, v); var l := b.level(v); var most := tall(b, v); var snow := l >= 10; var dense: float = woody(b, v) - edge_of(kind, snow)
	if dense > 0.0 and most > 1.15:
		var high := minf((1.05 + 0.75 * smoothstep(0.0, 0.16, dense)) * (0.86 + r / 600 % 30 / 100.0) * (0.82 if snow else 1.0), most / 2.05)
		b.put("wood_" + b.look3(v, r / 13), v, r % 6 * PI / 3.0, b.shade(v, 11, 0.06), NAN, Vector3.ZERO, Vector2i(-99, -99), SNOWY if snow else 0.0, high)
	else: rim(b, v)
## Bare rock where a small tower may stand: only its edges get something, the middle stays free. Young firs and bushes at the foot of a wall and on the brow to the left and right.
static func rim(b: Board, v: Vector2i) -> void:
	var r := rolled(v, 60); var l := b.level(v); var some := b.noise.get_noise_2d(v.x * 0.9 - 70.0, v.y * 1.0 + v.x * 0.5 + 9.0); var spots := []
	for k in 6:
		var u := Hex.next(v, k)
		if not b.known(u) or b.w.occ.has(u) or b.on_road(u): continue
		if b.level(u) > l: spots.append(k)
		elif b.level(u) < l - 1 and k in [2, 4]: spots.append(k)
	if l < 10 and rolled(v, 62) % 100 < (34 if l == 4 else 20): b.put("dry_a" if (r / 13) % 3 or l > 4 else "green_f", v, r % 6 * PI / 3.0, b.shade(v, 63, 0.08))          # low grass in the cracks
	if spots.is_empty() or r % 100 >= (74 if some > 0.0 else 26): return
	var e: int = spots[r / 100 % spots.size()]; var to: Vector2 = Hex.DIRS[e] * 0.48; var s := 0.42 + r / 700 % 14 / 100.0
	if l >= 5 or r / 31 % 3: var t := Transform3D(Basis(Vector3.UP, r % 360 * PI / 180.0) * Basis.from_scale(Vector3(s, s * 1.15, s)), Vector3(Hex.centre(v).x + to.x, l * Hex.LEVEL, Hex.centre(v).y + to.y)); b._lists.get_or_add("wood_" + b.look3(v, r / 13), []).append([t, b.shade(v, 61, 0.07), v, b.mist.get(v, 0.0), SNOWY if l >= 10 else 0.0, v])
	else: b.put("hedge_a", v, Hex.dir_yaw(e), b.shade(v, 61, 0.07), NAN, Vector3.ZERO, Vector2i(-99, -99), 1.0 + Regions.of(b.w, v)[0])

# ==================================================================== back on the main thread
## One patch, or null where there is none any more. It is one small step of Grown's handing over.
func take(p: Vector2i, l: Variant) -> void:
	for all: Dictionary in [near, far]: if all.has(p): all[p].queue_free(); all.erase(p)
	signs.erase(p); _seen = Vector3.INF
	if l == null: return
	signs[p] = l[0]; var home := Node3D.new(); add_child(home); near[p] = home
	for k: String in l[1]:
		var q: Array = l[1][k]
		if k == "wood_far":
			var plain := _batch(k, q); add_child(plain); far[p] = plain
			continue
		var ever: bool = k.begins_with("fort") or k.begins_with("menhir") or k.begins_with("tomb") or k.begins_with("relic"); var mi := _batch(k, q); mi.name = k; home.add_child(mi)
		if ever: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		elif k.begins_with("wood"): mi.set_meta("tree", true)
		var head := k.get_slice("_", 0); if Board.SMALL.has(head) and not ever: mi.visibility_range_end = Board.SMALL[head] + 14.0
func _batch(k: String, q: Array) -> MultiMeshInstance3D:
	var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = model(k); mm.instance_count = q[1]; mm.buffer = q[0]; mi.multimesh = mm; mi.material_override = g.plant_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi
const OLD := ["fort", "menhir", "tomb", "lily"]          ## what lies with the landmarks (assets/wonders), but is lit like a plant: painted in the corners of its faces
static func model(k: String) -> Mesh: return Models.mesh("wonders", k.replace("tomb", "slab")) if k.get_slice("_", 0) in OLD else Grown.model(k)
## Which patches are near enough for the full trees; at the border both are there, and the shader decides for each hexagon.
func see(eye: Vector3) -> void:
	if eye.distance_squared_to(_seen) < 0.5: return
	_seen = eye; var reach := Deck.look("woods") as float; var shade := Deck.look("woods_shade") as float
	for p: Vector2i in near:
		var mid := Vector2((p.x + 0.5) * PATCH * 1.5, (p.y + 0.5) * PATCH * Hex.S3); var away := Vector2(mid.x - eye.x, mid.y - eye.z).abs(); var half := Vector2(PATCH * 0.75 + 1.0, PATCH * 0.866 + 1.0)
		near[p].visible = Vector3(maxf(away.x - half.x, 0.0), eye.y * 0.8, maxf(away.y - half.y, 0.0)).length() < reach + 5.0; var on: bool = near[p].visible and Vector3(maxf(away.x - half.x, 0.0), eye.y * 0.8, maxf(away.y - half.y, 0.0)).length() < shade          # only near trees throw a shadow
		if near[p].get_meta("shade", false) != on: near[p].set_meta("shade", on); for c in near[p].get_children(): if c.has_meta("tree"): c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
