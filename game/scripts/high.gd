class_name High
## Lays high rock, snow, table tops and ice (models: art/high.py). Every hexagon is its own pillar: a top, a cap under the rim, three-level pieces below it, brown rock at the foot.
## What the ground shader makes of a piece (INSTANCE_CUSTOM.w): -1 hewn granite, -2 snow, -3 ice.
const KIND := {"slab": -1.0, "slabearth": -0.25, "wall": -0.25, "rust": -0.25, "foot": -0.25, "cliffturf": -1.12, "cliffrock": -1.2, "cliffmoor": -1.3, "cliffsnow": -1.4, "moor": -1.0, "scree": -1.0, "snowflat": -2.0, "snowlip": -2.0, "ice": -3.0, "icewall": -3.0}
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

const GRANITE := Color("8f878e"); const SAND := Color("a5824a")
## Which of the six edges run on into a top of the same kind and height: one bit each, edge k lies between the corners k and k + 1 (Board.slab_mesh). No rim is seen there.
static func joined(b: Board, v: Vector2i, l: int, what: int) -> int:
	var all := 0
	for d in 6:
		var u := Hex.next(v, d)
		if b.known(u) and b.level(u) == l and sort(b, u) == what and not (what == 0 and u in b.w.land.lawn): all |= 1 << posmod(roundi((Hex.centre(u) - Hex.centre(v)).angle() / (PI / 3.0) - 0.5), 6)
	return all
## The top of a hexagon of rock (0 brown earth, 1 granite, 3 table top): always laid without a turn and without a tint of its own, so that it is one surface with its neighbours.
static func slab(b: Board, v: Vector2i, l: int, what: int, c: Color, look := "_f") -> void:
	b.put(("slab" if what else "slabearth") + look, v, 0.0, c.srgb_to_linear(), NAN, Vector3.ZERO, Vector2i.ZERO, 64.0 + joined(b, v, l, what) + (128.0 if what != 1 else 0.0))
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
## The broken front of the glacier, rock below it.
static func side(b: Board, v: Vector2i, d: int, _u: Vector2i, n: int, _what: int, _tint: Color, _out: bool) -> void:
	b.put("icewall_a", v, Hex.dir_yaw(d)); var at := 0.7; var part := 1
	while at < n * Hex.LEVEL - 0.05: b.put("cliffrock_3", v, Hex.dir_yaw(d), Color.WHITE, NAN, Vector3(0, -at, 0), Vector2i(-99, -99), b.side_code(v, d, n) + part); at += 2.1; part += 1
