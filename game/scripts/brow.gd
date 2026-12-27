class_name Brow
## The round brow of raised land, for everybody who wants to know how high the ground lies away from the middle of a hexagon. One number for each hexagon says what lies beyond its six edges.
## THE SAME AS shaders/brow.gdshaderinc: keep them alike.
enum {EVEN, DOWN, DEEP, SHORE, UP, ROAD_DOWN, ROAD_UP, UP_ONE}
const MARK := 1 << 20                  ## INSTANCE_CUSTOM.y above this holds such a number
const BUILT := 1 << 18                 ## something stands here: the ground stays flat further out
const PAVED := 1 << 19                 ## for the shader: this piece is road or stairs
const IN := 0.8660254
static func wave(w: Vector2) -> float: return 0.045 + 0.045 * sin(w.x * 1.9 + 1.3 * sin(w.y * 1.1)) * sin(w.y * 2.3 + 0.7)
## What lies round v. 0 = level all round, or a bed of water.
static func code(b: Board, v: Vector2i) -> int:
	var l := b.level(v); if b.pond(v) > -9 or High.sort(b, v) == 4: return 0
	var all := 0; var way: Array = b.ways.get(v, [])
	for d in 6:
		var u := Hex.next(v, d); if not b.known(u): continue
		var n := b.level(u) - l; var road: bool = d in way; var pond := b.pond(u)
		var k := SHORE if pond == l else UP if pond > l else DEEP if pond > -9 else EVEN if n == 0 else (ROAD_UP if road else UP_ONE) if n == 1 else UP if n > 0 else ROAD_DOWN if road and n == -1 else DOWN if n == -1 else DEEP
		all |= k << (3 * d)
	return all | BUILT if all and b.w.occ.has(v) else all
static func kind(c: int, d: int) -> int: return c >> (3 * d) & 7
static func toward(p: Vector2) -> int: return int(p.angle() * 3.0 / PI + 8.0) % 6          ## the edge p looks to
## x how far over the brow, squared; y how deep a high brow falls, z how deep a low bank falls; w how high the ground swells at the foot of a slope: at p, measured from the middle of the hexagon.
## Only the edge that p looks to and the two beside it can reach that far.
static func at(c: int, p: Vector2, mid: Vector2) -> Vector4:
	var near := toward(p); if kind(c, (near + 5) % 6) + kind(c, near) + kind(c, (near + 1) % 6) == 0: return Vector4.ZERO
	var sum := 0.0; var hard := 0.0; var soft := 0.0; var foot := 1.0; var bank := 1.0; var w := wave(p + mid); var built := c & BUILT != 0
	for d: int in [(near + 5) % 6, near, (near + 1) % 6]:
		var k := kind(c, d); if k == EVEN: continue
		var n: Vector2 = Hex.DIRS[d]; var s := absf(p.dot(Vector2(-n.y, n.x))); var away := maxf(IN - p.dot(n), 0.0); var over := maxf(s - 0.5, 0.0); var far := sqrt(away * away + over * over); var side := smoothstep(0.28, 0.5, s)
		if k == UP: var q := maxf(1.0 - far / 0.42, 0.0); foot *= 1.0 - q * q; continue
		if k == ROAD_UP or k == UP_ONE: var q := maxf(1.0 - far / 0.40, 0.0) * (side if k == ROAD_UP else lerpf(0.35, 1.0, side) if built else 1.0); bank *= 1.0 - q * q; continue
		if k == DOWN or k == ROAD_DOWN:
			var t := maxf(1.0 - (far + w * smoothstep(0.0, 0.3, far)) / (0.60 * lerpf(0.42, 1.0, side) if built else 0.60), 0.0); if k == ROAD_DOWN: t *= side
			sum += t * t; soft += t * t * 0.42; continue
		var wide := 0.32 if k == SHORE else 0.52; var h := 0.10 if k == SHORE else 0.46
		if built: wide *= lerpf(0.42, 1.0, side)
		var t := clampf(1.0 - (far + (0.0 if k == SHORE else w)) / wide, 0.0, 1.0); sum += t * t; hard += t * t * h
	return Vector4(sum, hard / sum if sum > 0.0 else 0.0, soft / sum if sum > 0.0 else 0.0, maxf((1.0 - foot) * 0.15, (1.0 - bank) * 0.28))
## How much higher (above 0) or lower the ground lies at p, measured from the middle of the hexagon, than its flat middle.
static func dip(c: int, p: Vector2, mid: Vector2) -> float:
	if c == 0: return 0.0
	var a := at(c, p, mid); var x := minf(a.x, 1.0); return a.w - a.y * (1.0 - sqrt(1.0 - x)) - a.z * x
## The top of a hexagon for the shaders to bend: six fans, finer towards the rim. UV2.y = 1 tells them. fine = false: flat all over, for hexagons with even ground all round.
const RINGS := [[0.50, 2], [0.72, 4], [0.87, 8], [1.0, 8]]          ## how far out, points on each edge
const RINGS_SMALL := [[0.64, 2], [0.84, 4], [1.0, 8]]
static func top_mesh(fine: bool, c := Color.WHITE, by := RINGS) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_color(c); st.set_normal(Vector3.UP); st.set_uv2(Vector2(0, 1))
	var rings: Array = by if fine else [[1.0, 1]]; var rows := []; st.add_vertex(Vector3.ZERO); var n := 1
	for q: Array in rings:
		var row := []; for k in 6: var a := Vector3(cos(k * PI / 3.0), 0, sin(k * PI / 3.0)); var b := Vector3(cos((k + 1) * PI / 3.0), 0, sin((k + 1) * PI / 3.0)); for i: int in q[1]: st.add_vertex(a.lerp(b, float(i) / q[1]) * q[0]); row.append(n); n += 1
		rows.append(row)
	for i: int in rows[0].size(): for x in [0, rows[0][i], rows[0][(i + 1) % rows[0].size()]]: st.add_index(x)
	for r in rows.size() - 1:
		var a: Array = rows[r]; var b: Array = rows[r + 1]; var m := b.size() / a.size()
		for i in a.size():
			var a1: int = a[(i + 1) % a.size()]
			if m == 1: for x in [a[i], b[i], b[(i + 1) % b.size()], a[i], b[(i + 1) % b.size()], a1]: st.add_index(x)
			else: for x in [a[i], b[2 * i], b[2 * i + 1], a[i], b[2 * i + 1], a1, a1, b[2 * i + 1], b[(2 * i + 2) % b.size()]]: st.add_index(x)
	return st.commit()
## One side below the brow: a net of points along an edge, looking to -z, so many levels high. Nine columns, the points of the rim of top_mesh.
static func side_mesh(levels: int, each: int) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_color(Color.WHITE); st.set_normal(Vector3(0, 0, -1)); var rows := levels * each
	if each == 1: rows += 1          # the low bank: one row more, a little below its foot
	for r in rows + 1: for k in 9: st.set_uv(Vector2(k / 8.0, float(r) / each)); st.add_vertex(Vector3(k / 8.0 - 0.5, -1.2 if each == 1 and r == 2 else -r * Hex.LEVEL / each, -IN))
	for r in rows: for k in 8: var a := r * 9 + k; for q in [a, a + 9, a + 1, a + 1, a + 9, a + 10]: st.add_index(q)
	return st.commit()
## Where the grass ends on the way from the middle to p (outer corners are pulled in), and how far the land swells out over a lower neighbour there: brow_in and brow_push of the shader.
static func inside(c: int, p: Vector2, mid: Vector2) -> Vector2:
	var a := at(c, p, mid); if a.x <= 1.0 or a.y == 0.0: return p          # low banks run on to the edge
	var m0 := 1.0; var f0 := sqrt(a.x) - 1.0; var m1 := 1.0 - f0 * 0.45          # nearly a straight line, so two steps along it are enough
	for i in 2: var f1 := sqrt(at(c, p * m1, mid).x) - 1.0; var m := m1 if absf(f0 - f1) < 0.0001 else clampf(m1 - f1 * (m0 - m1) / (f0 - f1), 0.5, 1.0); m0 = m1; f0 = f1; m1 = m
	return p * m1
static func push(c: int, p: Vector2) -> Vector2:
	var all := Vector2.ZERO
	for k in 6:
		var a := kind(c, k); var b := kind(c, (k + 1) % 6); var fa := a == DEEP; var fb := b == DEEP
		if not (fa and b == EVEN or fb and a == EVEN): continue
		var end := Vector2.from_angle(k * PI / 3.0 - PI / 3.0); var q := maxf(1.0 - p.distance_to(end) / 0.5, 0.0); all += (Hex.DIRS[k if fa else (k + 1) % 6] * 1.7320508 - end) * 0.24 * q * q
	return all
