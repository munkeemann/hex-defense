class_name Glyph
extends Control
## The ground a tower takes, as little hexagons seen from above: turned as it is turned now, a golden arrow at its front.
## far > 0: also what it hits from there on level ground, so far. All of it comes from the rules themselves (Hex.SHAPES, World.reach), nothing is drawn by hand.
const STONE := Color("ffe7b0"); const FRONT := Color("ffb42a"); const SEES := Color("3f86e8"); const OFF := Color("8b93a8")
var id := ""
var turn := 0
var far := 0
var more := {}                   ## what its picks change of that (Tower.law): the fan, the blind spot
var ink := STONE:
	set(v): if v != ink: ink = v; queue_redraw()
var plate := false               ## a plate of navy enamel in a gold wire behind it, as the keys on the cards have
var look := "up"                 ## of that plate: up, over, on, off
var still := false
var lag := 0.0                   ## it turns after the tower, softly
var plan := {}
static var _plans := {}
static var _flat: World
static func of(id_: String, turn_: int, size_: Vector2, far_ := 0, more_ := {}) -> Glyph:
	var o := Glyph.new(); o.more = more_; o.id = id_; o.far = far_; o.custom_minimum_size = size_; o.size = size_; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; o.turn = posmod(turn_, 6); o.plan = drawn(id_, o.turn, far_, more_); return o
func face(t: int) -> void:
	t = posmod(t, 6); if t == turn: return
	if not still: lag -= deg_to_rad(60.0 * (posmod(t - turn + 2, 6) - 2)); lag = clampf(lag, -PI, PI)
	turn = t; plan = drawn(id, t, far, more); queue_redraw()
func _process(dt: float) -> void:
	if lag != 0.0: lag = 0.0 if absf(lag) < 0.01 else lag * exp(-dt / maxf(Engine.time_scale, 0.001) * 26.0); queue_redraw()
## Level ground without end, to ask the rules.
static func flat() -> World:
	if not _flat:
		var l := Land.new(); for x in range(-14, 15): for y in range(-15, 16): l.h[Vector2i(x, y)] = 0
		_flat = World.new(l); _flat.plain = true
	return _flat
## Where everything lies, in hexagon units round the middle of its ground: {on, sees, blind, front, tip, box}.
static func drawn(k: String, t: int, r: int, more_ := {}) -> Dictionary:
	var key := [k, t, r, more_.get("arc", 0), more_.get("near", 0)]; if _plans.has(key): return _plans[key]
	var d: Dictionary = Data.TOWERS[k]; var on := Hex.stand(d.shape, Vector2i.ZERO, t); var m := Hex.middle(on); var f := Hex.front(d.shape, t); var out := 0.0; var at := func(v: Vector2i) -> Vector2: return Hex.centre(v) - m
	for v in on: for i in 6: out = maxf(out, (at.call(v) + Vector2.from_angle(i * PI / 3)).dot(f))
	var o := {"on": on.map(at), "sees": [], "blind": [], "front": f, "tip": f * (out + 0.16), "round": Tower.fan_of(d, more_) >= 360}
	if r > 0:
		o.sees = Tower.cells_for(flat(), k, on, t, r, more_).keys().map(at)
		if d.get("near", 0) > 1: o.blind = blind_of(flat(), k, on, t, r, more_).keys().map(at)
	var b := Rect2(o.on[0], Vector2.ZERO); for l: Array in [o.on, o.sees, o.blind]: for p: Vector2 in l: b = b.expand(p - Vector2(1, 0.866)).expand(p + Vector2(1, 0.866))
	if not o.round: b = b.expand(o.tip + f * 0.95)
	o.box = b; _plans[key] = o; return o
## What it would hit if it were not blind to what is close.
static func blind_of(w: World, k: String, on: Array[Vector2i], t: int, r: int, more := {}, sees := {}) -> Dictionary:          ## more: what its picks change (Tower.law); sees: its reach, if somebody has it already
	var d: Dictionary = Data.TOWERS[k]; var out := {}; if d.has("sees") or d.get("near", 0) + more.get("near", 0) < 2: return out          # what was not painted is not blind, it is not meant
	var seen := sees if sees else Tower.cells_for(w, k, on, t, r, more); var all := w.reach(on, int(d.near) + more.get("near", 0), d.kind in Tower.LOBS, Hex.guns(d.shape, on), Hex.front(d.shape, t), mini(360, d.arc + more.get("arc", 0)))
	for v in all: if all[v] == 0 and not seen.has(v): out[v] = 0
	return out
static func hexagon(c: Vector2, r: float) -> PackedVector2Array: return PackedVector2Array(range(6).map(func(i): return c + Vector2.from_angle(i * PI / 3) * r))
func _draw() -> void:
	if plan.is_empty(): return
	var room := size; var paint := ink
	if plate:
		var r := minf(size.x / 2, size.y / 1.732) - 1.5; var m := size / 2; var on: bool = look == "on"; var off_: bool = look == "off"; draw_colored_polygon(hexagon(m + Vector2(0, 2.5), r + 1.5), Color(0.02, 0.03, 0.10, 0.5)); draw_colored_polygon(hexagon(m, r + 1.0), Color("4a3208") if not off_ else Color("2c3040")); draw_colored_polygon(hexagon(m, r), Color("8f94a6") if off_ else Color("fff0b4") if on else Color("eab63f"))
		draw_colored_polygon(hexagon(m + Vector2(0, 0.7), r - 1.8), Color("5d6274") if off_ else Color("a8741a")); draw_colored_polygon(hexagon(m, r - 2.9), Color("363d55") if off_ else Color("e9a62c") if on else Color("22357a") if look == "over" else Color("14214f")); draw_colored_polygon(hexagon(m + Vector2(0, 1.2), r - 4.4), Color("2e3449") if off_ else Color("f5bd4b") if on else Color("1b2c68") if look == "over" else Color("0f1a3f"))
		room = Vector2(r * 1.50, r * 1.44); paint = OFF if off_ else Color("3a2408") if on else ink
	var b: Rect2 = plan.box; var k := minf(room.x / b.size.x, room.y / b.size.y); if far == 0: k = minf(k, room.y / 3.4)          # one hexagon alone does not fill the whole field
	var o := size / 2 - b.get_center() * k; draw_set_transform(size / 2, lag, Vector2.ONE); o -= size / 2; var thin := maxf(1.0, k * 0.10)
	for p: Vector2 in plan.sees: draw_colored_polygon(hexagon(o + p * k, k * 0.93), Color(SEES, 0.50)); draw_polyline(closed(hexagon(o + p * k, k * 0.90)), Color(0.66, 0.86, 1.0, 0.50), 1.0, true)
	for p: Vector2 in plan.blind:          # hatched: too close to be hit
		draw_polyline(closed(hexagon(o + p * k, k * 0.86)), Color(0.62, 0.68, 0.84, 0.42), 1.0, true)
		for i in [-0.5, 0.0, 0.5]: var c: Vector2 = o + (p + Vector2(i, 0) * 0.95) * k; var l := (0.62 if i == 0 else 0.42) * k; draw_line(c + Vector2(-l * 0.5, l * 0.87), c + Vector2(l * 0.5, -l * 0.87), Color(0.62, 0.68, 0.84, 0.55), maxf(1.0, k * 0.08), true)
	if not plate: for p: Vector2 in plan.on: draw_colored_polygon(hexagon(o + p * k, k * 1.02), Color(0.03, 0.05, 0.14, 0.9))
	for p: Vector2 in plan.on: draw_colored_polygon(hexagon(o + p * k, k * (0.90 if k > 7 else 0.84)), paint)
	if k > 9: for p: Vector2 in plan.on: draw_polyline(closed(hexagon(o + p * k, k * 0.70)), Color(paint.darkened(0.25), 0.7), thin, true)
	if not plan.round: var f: Vector2 = plan.front; var s := f.orthogonal(); var t: Vector2 = o + plan.tip * k; var a := PackedVector2Array([t + f * k * 0.88, t + s * k * 0.74, t + f * k * 0.18, t - s * k * 0.74]); draw_colored_polygon(a, paint if plate and look in ["on", "off"] else FRONT)
static func closed(p: PackedVector2Array) -> PackedVector2Array: p.append(p[0]); return p
