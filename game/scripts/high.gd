class_name High
## Lays high rock, snow, table tops and ice (models: art/high.py). Every hexagon is its own pillar: a top, a cap under the rim, three-level pieces below it, brown rock at the foot.
## What the ground shader makes of a piece (INSTANCE_CUSTOM.w): -1 hewn granite, -2 snow, -3 ice.
const KIND := {"slab": -1.0, "slabearth": -0.25, "wall": -0.25, "rust": -0.25, "foot": -0.25, "cliff3": -1.2, "cliffcap": -1.2, "cliffmoor": -1.3, "moor": -1.0, "scree": -1.0, "snowflat": -2.0, "snowlip": -2.0, "ice": -3.0, "icewall": -3.0}
const SEAM := [Color(5.5, 7.0, 6.5), Color(6.6, 12.8, 24.0), Color(17, 40, 84), Color(7.4, 8.8, 6.6), Color(2.5, 14.0, 34.0), Color(6.2, 20.0, 6.6)]        ## what shows between the pillars, by sort (times the core's brown): half as light as the slab, never black
const GREY := Color(0.98, 0.97, 1.0)
## 0 = not high land, 1 grey rock, 2 snow, 3 table top, 4 ice, 5 a lawn up on the rock
static func sort(b: Board, v: Vector2i) -> int:
	if b.level(v) < 0: return 0
	var s: int = b.w.skin(v) if b.bh.has(v) and not b.sunk.has(v) else 0
	if s > 5: return s - 3
	var f := World.look(b.level(v)); return 0 if f < 4 else 5 if v in b.w.land.lawn else 2 if f == 5 else 1
## Tints that set each pillar apart from its neighbours, all the way down.
static func tone(b: Board, v: Vector2i) -> Color: var k := 1.0 + 0.16 * b.noise.get_noise_2d(v.x * 1.1 + 40.0, v.y * 1.3 + v.x * 0.65); return b.shade(v, 5, 0.025) * Color(k, k, k)

static func lay(b: Board, v: Vector2i, l: int, what: int, out: bool) -> void:
	var t := b.turn(v); var yaw := t % 6 * PI / 3.0; var tint := tone(b, v); var top := maxi(l, b.was.get(v, l)); var drops := []; var walls := []
	for d in 6:
		var u := Hex.next(v, d)
		if not b.known(u): continue
		if b.level(u) > l and not out: walls.append(d)
		var n := top - mini(b.level(u), b.was.get(u, 99))
		if b.was.has(v): n = maxi(n, 0) + 1
		elif b.was.has(u) and n > 0: n += 1
		if n > 0: drops.append([d, u, n])
		elif what == 2 and b.level(u) == l and sort(b, u) != 2: b.put("snowlip_a", v, Hex.dir_yaw(d))          # the blanket ends at a lawn or at the ice
	match what:
		1: slab(b, v, l, what, GRANITE)
		2: b.put("snowflat_a", v, 0.0, Color.WHITE, NAN, Vector3.ZERO, Vector2i.ZERO, corners(b, v, l, what))
		3: slab(b, v, l, what, SAND)
		5: b.put("turf_" + ("a" if out else "abc"[t / 6 % 3]), v, yaw, b.tints[0] * b.shade(v, 3, 0.035))
		4: b.put("ice_a", v, 0.0, Color.WHITE, NAN, Vector3.ZERO, Vector2i.ZERO, corners(b, v, l, what))
	for d: int in walls:
		if what == 5: b.put("foot_turf_" + "ab"[b.turn(v, 50 + d) % 2], v, Hex.dir_yaw(d), b.tints[0] * b.shade(v, 3, 0.035))
		elif what != 4 and what != 2: b.put("foot_rock_a", v, Hex.dir_yaw(d), Color(1.0, 0.72, 0.46) if what == 3 else GREY * tint * 1.1)
	if not out or drops.any(func(q): return b.bh.has(q[1])):          # where it is low on both ends of the seam between two pillars one could look right through: a post closes it
		var rim_ := out or [Vector2i(5, 0), Vector2i(-5, 0), Vector2i(0, 4), Vector2i(0, -4)].any(func(o): return not b.bh.has(v + o))
		for q in drops:
			for s in [1, 5]:
				var u: Vector2i = Hex.next(v, (q[0] + s) % 6); var x: Vector2i = Hex.next(v, (q[0] + 2 * s) % 6); var hi := mini(l, b.level(u))
				if (s == 5 and not rim_) or not b.known(u) or b.level(u) <= b.level(q[1]) or not (rim_ or b.level(x) < hi): continue          # the other pillar sees to it
				var c := (Hex.centre(v) + Hex.centre(u)) * 0.5; b._lists.get_or_add("core", []).append([Transform3D(Basis.from_scale(Vector3(0.12, hi * Hex.LEVEL + 2.5, 0.12)), Vector3(c.x, -2.7, c.y)), SEAM[what], v, 0.0, 1.0])
	var plinth := -9          # the brown rock at its foot ends at one height all round
	for q in drops: if stands(b, what, q[1], q[2]): plinth = maxi(plinth, b.level(q[1]))
	for q in drops: side(b, v, q[0], q[1], q[2], what, tint, out, plinth)
const GRANITE := Color("8f878e"); const SAND := Color("a5824a")
## Which of the six edges run on into a top of the same kind and height: one bit each, edge k lies between the corners k and k + 1 (Board.slab_mesh). No rim is seen there.
static func joined(b: Board, v: Vector2i, l: int, what: int) -> int:
	var all := 0
	for d in 6:
		var u := Hex.next(v, d)
		if b.known(u) and b.level(u) == l and sort(b, u) == what and not (what == 0 and u in b.w.land.lawn): all |= 1 << posmod(roundi((Hex.centre(u) - Hex.centre(v)).angle() / (PI / 3.0) - 0.5), 6)
	return all
## The top of a hexagon of rock (0 brown earth, 1 granite, 3 table top): always laid without a turn and without a tint of its own, so that it is one surface with its neighbours.
static func slab(b: Board, v: Vector2i, l: int, what: int, c: Color) -> void:
	b.put("slab" if what else "slabearth", v, 0.0, c.srgb_to_linear(), NAN, Vector3.ZERO, Vector2i.ZERO, 64.0 + joined(b, v, l, what) + (128.0 if what != 1 else 0.0))
## How high the snow lies in the middle of a hexagon.
static func middle(b: Board, v: Vector2i) -> float:
	var all: int = b.heaps.get(v, 0); var sum := 0.0; for k in 6: sum += ((all >> (4 * k)) & 15) / 90.0
	return sum * (0.22 + 0.8 * drift(Hex.centre(v)))
## How many hexagons lie between this one and the nearest lower one (0 = it stands at the brow), up to most.
static func inland(b: Board, v: Vector2i, most: int) -> int:
	if b.inland.has(v): return mini(b.inland[v], most)
	var l := b.level(v); var ring := [v]; var seen := {v: true}
	for n in 6:
		var next := []
		for a: Vector2i in ring:
			for d in 6:
				var u := Hex.next(a, d)
				if seen.has(u) or not b.known(u): continue
				if b.level(u) < l: b.inland[v] = n; return mini(n, most)
				seen[u] = true; next.append(u)
		ring = next
	b.inland[v] = 6; return most
## How far the ground shader lifts the six corners of a snow or ice hexagon, 0 to 15 each, packed into one number. Every rule looks at the three cells round a corner alike, so neighbours always meet.
## Snow swells up behind the brow and against walls; ice climbs from its broken front to the rocks behind it, never over them.
static func corners(b: Board, v: Vector2i, l: int, what: int) -> float:
	var all := 0
	for k in 6:
		var n := 9; var lid := 9.0
		for u: Vector2i in [v, Hex.next(v, (k + 1) % 6), Hex.next(v, (k + 2) % 6)]:
			if not b.known(u): continue
			var lu := b.level(u); var s := sort(b, u)
			if lu < l or (lu == l and s != what) or (what == 2 and b.w.occ.has(u)): n = -1
			elif lu > l: lid = minf(lid, (lu - l) * Hex.LEVEL + 0.04)
			else: n = mini(n, inland(b, u, 6 if what == 4 else 4))
		var q := 0
		if what == 4: q = roundi(minf((n + 1) * 0.34, lid) / 2.4 * 15.0)
		elif n >= 0: q = [4, 8, 11, 13, 15][mini(n, 4)] if lid > 8.0 else 5
		all |= clampi(q, 0, 15) << (4 * k)
	b.heaps[v] = all; return float(all)
## How high the snow or ice lies on a hexagon, at its highest corner: marks and ghosts float over it.
static func heap(b: Board, v: Vector2i) -> float:
	var all: int = b.heaps.get(v, 0); var top := 0.0
	if all == 0: return top
	for k in 6: top = maxf(top, ((all >> (4 * k)) & 15) / 15.0 * (2.4 if sort(b, v) == 4 else 0.22 + 0.8 * drift(Hex.centre(v) + Vector2.from_angle(k * PI / 3.0))))
	return top
## The wind's long waves in the snow, 0 to 1: the same as drift() in tile.gdshader.
static func drift(p: Vector2) -> float:
	p = Vector2(p.x * 0.8 + p.y * 0.6, p.y * 0.8 - p.x * 0.6) * Vector2(0.52, 1.05); p += 0.8 * Vector2(sin(p.y * 0.61 + 1.3), sin(p.x * 0.61 + 4.1)); return 0.5 + 0.27 * sin(p.x + 0.7 * sin(p.y * 0.8)) + 0.23 * sin(p.y * 1.13 + 1.7)
## Grey walls that rise from low land stand on brown rock.
static func stands(b: Board, what: int, u: Vector2i, n: int) -> bool: return what != 3 and what != 4 and n > 1 and b.level(u) >= 0 and sort(b, u) == 0
## One side of a pillar, n levels down from its rim.
static func side(b: Board, v: Vector2i, d: int, u: Vector2i, n: int, what: int, tint: Color, out: bool, plinth := -9) -> void:
	var yaw := Hex.dir_yaw(d); var h := b.turn(v, 40 + d); var p := b.turn(v, 41)
	var piece := func(name: String, deep: float, c := Color.WHITE, high := 1.0, code := 0.0) -> void: b.put(name, v, yaw, c, NAN, Vector3(0, -deep, 0), Vector2i(-99, -99), code, high)
	if what == 4: piece.call("icewall_a", 0.0)
	elif what == 2: piece.call("snowlip_" + ("a" if out else "ab"[h % 2]), 0.0)
	elif what == 5: piece.call("lip_" + ("a" if out else "abc"[h % 3]), 0.0, b.tints[0] * b.shade(v, 3, 0.035))
	if what == 4:          # the glacier's broken front, granite below it
		var k_ := 2.1; while k_ < n * Hex.LEVEL - 0.05: piece.call("cliff3_a", k_, tint, 1.0, beside(b, v, d)); k_ += 2.1
		return
	var by := beside(b, v, d); piece.call("cliffmoor_a" if what == 3 else "cliffcap_a", 0.0, tint, 1.0, by); var at := Hex.LEVEL
	while at < n * Hex.LEVEL - 0.05: piece.call("cliff3_a", at, tint, 1.0, by); at += 2.1
## How high the two cells stand that this side meets at its ends, if they are grey rock too: there the corner between two pillars is filled up (tile.gdshader).
static func beside(b: Board, v: Vector2i, d: int) -> float:
	var code := 0
	for i in 2: var x := Hex.next(v, (d + (5 if i == 0 else 1)) % 6); if b.known(x) and sort(b, x) in [1, 2, 3]: code |= clampi(b.level(x) + 3, 0, 31) << (5 * i)
	return float(code)
