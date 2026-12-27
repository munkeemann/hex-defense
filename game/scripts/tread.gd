class_name Tread
## How high the ground lies under whoever goes over the round land (Brow) on foot: prints, dust and arrows of a way, and the feet of those who walk it. World.along() knows roads, stairs and water; off the road a step of the land is a bank, and one goes over its brow and not up a wall.
const STEPS := 14                ## places on one hexagon, from edge to edge (Marks.LEG)
const ROW := STEPS + 1           ## and its end: where two hexagons meet both say the same
const OUT := 0.45                ## so far to each side of the middle of a way feet are looked after: further out nobody walks
const NONE: PackedFloat32Array = []
static var known := {}           ## kept: it only depends on the hexagon, its two neighbours on the way and what lies round them. By day the prints ask for it (Ways), so by night it is there
## Heights on hexagon i of a way in three rows, left, middle and right of it; empty where along() is right all over it.
static func rows(b: Board, p: Array[Vector2i], i: int) -> PackedFloat32Array: return _of(b, p, i)[0]
## For somebody who walks there: how much higher the ground is than along() has him, in the same three rows. Empty also on the road itself: it has stairs, and is flat.
static func feet(b: Board, p: Array[Vector2i], i: int) -> PackedFloat32Array: return NONE if b.on_road(p[i]) and step(b, p, i, i - 1) == 0 and step(b, p, i, i + 1) == 0 else _of(b, p, i)[1]
## Out of these: how much higher it is at s (0 to 1 over the hexagon), so far to the right of the middle.
static func at(l: PackedFloat32Array, s: float, side: float) -> float:
	var x := s * STEPS; var k := clampi(int(x), 0, STEPS - 1); x -= k; var q := clampf(side / OUT, -1.0, 1.0); k += ROW; var y := lerpf(l[k], l[k + 1], x); if absf(q) < 0.05: return y
	k += ROW if q > 0.0 else -ROW; return lerpf(y, lerpf(l[k], l[k + 1], x), absf(q))
## For the few who walk alone: our workers and soldiers. Kept with the road, which is forgotten when the land changes.
static func lift(b: Board, p: Array[Vector2i], i: int, s: float, side := 0.0) -> float:
	var r := b.w.road_of(p); if not r.feet.has(i): r.feet[i] = feet(b, p, i)
	var l: PackedFloat32Array = r.feet[i]; return at(l, s, side) if l else 0.0
static func _of(b: Board, p: Array[Vector2i], i: int) -> Array:
	var c := look(b, p, i); if c[0] == 0 and (i == 0 or look(b, p, i - 1)[0] == 0) and (i >= p.size() - 1 or look(b, p, i + 1)[0] == 0): return [NONE, NONE]
	var key := []; for j in [i - 1, i, i + 1]: if j >= 0 and j < p.size(): key.append_array([p[j], b.w.level_on(p, j), b.brow(p[j])])
	else: key.append(j < 0)
	if known.has(key): return known[key]
	if known.size() > 3000: known.clear()
	var out := PackedFloat32Array(); var more := PackedFloat32Array(); out.resize(3 * ROW); more.resize(3 * ROW)
	for k in ROW: var at := heights(b, p, i, k / float(STEPS), c); for q in 3: out[q * ROW + k] = at[q]; more[q * ROW + k] = at[3]
	if i > 0: var at := heights(b, p, i - 1, 1.0, look(b, p, i - 1)); for q in 3: out[q * ROW] = (out[q * ROW] + at[q]) * 0.5
	if i < p.size() - 1: var at := heights(b, p, i + 1, 0.0, look(b, p, i + 1)); for q in 3: out[q * ROW + STEPS] = (out[q * ROW + STEPS] + at[q]) * 0.5
	for k in more.size(): more[k] = out[k] - more[k]
	known[key] = [out, more]; return known[key]
## [what lies round it (Brow), does one step up a bank where one comes in, and where one goes out]
static func look(b: Board, p: Array[Vector2i], i: int) -> Array:
	var v := p[i]; if b.w.level_on(p, i) < 0 or b.w.land.under.has(v): return [0, false, false]
	var c := b.brow(v); if c == 0: return [0, false, false]
	return [c, step(b, p, i, i - 1) > 0, step(b, p, i, i + 1) > 0]
## From one hexagon of the way to the next: so many levels up or down over open ground; 0 on the level, on the stairs of a road and out of the water.
static func step(b: Board, p: Array[Vector2i], i: int, j: int) -> int:
	if j < 0 or j >= p.size(): return 0
	var l := b.w.level_on(p, i); var n := b.w.level_on(p, j) - l; return 0 if n == 0 or l < 0 or absi(n) == 1 and Hex.dir_to(p[i], p[j]) in b.ways.get(p[i], []) else n
## Left, middle, right, and what along() says.
static func heights(b: Board, p: Array[Vector2i], i: int, s: float, c: Array) -> Array:
	var a := b.w.along(p, i, s); var at: Vector3 = a[0]; if c[0] == 0: return [at.y, at.y, at.y, at.y]
	var way: Vector2 = a[1]; var mid := Hex.centre(p[i]); var y := World.foot(b.w.level_on(p, i)) if c[1 if s < 0.5 else 2] else at.y; var out := [y, y, y, at.y]
	for k in 3:
		var q := Vector2(at.x - way.y * OUT * (k - 1), at.z + way.x * OUT * (k - 1)) - mid
		if q.length_squared() > 0.04: out[k] += Brow.dip(c[0], q, mid)          # (in the very middle it is flat)
	return out
