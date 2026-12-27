class_name Scouts
extends Control
## By night in a run: a sign at the edge of the screen for every group of enemies out of sight, with their number. Red and beating when they are near the castle. A click flies there, and so does G (Game.next_band).
var g: Node3D
var hud: Hud
var signs := []                  ## [where it stands, which way it points, how many, near the castle?, its first enemy, and his number]
var bands := []
var wait_ := 0.0
const NEAR := 10.0               ## steps to the castle
const R := 12.0                  ## small: they lie at the very edge, and never over a tower
const FAR := 50.0               ## farther from the eye than this they are specks: then a sign hangs over them although they are in the picture
const UP_ := Vector2(0, -40)
const TIP := 9.0
func top() -> float: return Hud.LINE + 14.0          ## below the line of panels, and a little air
const CORNER := Vector2(190, 118)          ## the four corners belong to the folded signs, the portrait, the speed and the horn
var shown := {}                  ## whom a sign belongs to -> where it is drawn, on its way to its place
var turn_ := false
var plates: Array[Rect2] = []    ## where panels lie now
func setup(game: Node3D, h: Hud) -> void:
	g = game; hud = h; set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_STOP; tooltip_text = ""
func _has_point(p: Vector2) -> bool: return signs.any(func(s): return s[0].distance_to(p) < R + 10.0)
func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT): return
	for s in signs: if s[0].distance_to(e.position) < R + 10.0 and is_instance_valid(s[4]): g.fly_to(s[4].position); g.sfx.play("click", -10); accept_event(); return
func tick(dt: float) -> void:
	visible = g.run != null and g.state == g.NIGHT and not hud.modal()
	if not visible: signs = []; bands = []; shown = {}; wait_ = 0.0; return
	wait_ -= dt; if wait_ <= 0.0:          # to find the free places takes a while: ten times a second, and between them the signs glide
		wait_ = 0.1; turn_ = not turn_; if turn_ or bands.is_empty(): bands = g.bands(); plates.clear(); if bands: _panels(hud.root)
		look()
	var now := {}; for s in signs: now[s[5]] = s[0] if not shown.has(s[5]) or shown[s[5]].distance_squared_to(s[0]) > 40000.0 else shown[s[5]].lerp(s[0], 1.0 - exp(-dt * 20.0))
	shown = now; queue_redraw()
## All panels that can be seen. What is as wide as the screen only holds others.
func _panels(from: Node) -> void:
	for c in from.get_children():
		if not c is Control or not c.visible or c == self or c.modulate.a < 0.1 or c == hud.big or c == hud.big_sub: continue
		var r: Rect2 = c.get_global_rect(); if r.size.x > size.x * 0.7 or r.size.y > size.y * 0.7 or r.size.x < 2.0 or r.size.y < 2.0: _panels(c)
		else: plates.append(r)
## How far down the panels reach at the top there, and how far up those at the bottom.
func _roof(x: float) -> float:
	var y := 0.0
	for _again in 3: for r in plates: if r.position.y <= y + R * 2.0 and r.end.y < size.y * 0.5 and r.position.x < x + R + 4.0 and r.end.x > x - R - 4.0: y = maxf(y, r.end.y)
	return maxf(y + 3.0, top()) + R + TIP
func _corner(p: Vector2) -> bool: return minf(p.x, size.x - p.x) < CORNER.x + R and minf(p.y, size.y - p.y) < CORNER.y + R
func _sill(x: float) -> float:
	var y := size.y
	for _again in 3: for r in plates: if r.end.y >= y - R * 2.0 and r.position.y > size.y * 0.5 and r.position.x < x + R + 4.0 and r.end.x > x - R - 4.0: y = minf(y, r.position.y)
	return y - R - TIP - 3.0
## What a sign must not lie on: towers, workplaces and the castle, as they stand in the picture.
func _stands() -> Array[Rect2]:
	var l: Array[Rect2] = []; var eye: Camera3D = g.cam; var side: Vector3 = eye.global_basis.x; var all: Array = g.towers.values().map(func(t): return [t.global_position, t.wide(), 2.8]); all.append([g.castle.global_position, 1.8, 5.0]); for w_ in g.works.values(): if is_instance_valid(w_.node): all.append([w_.node.global_position, 1.0, 2.2])
	for q in all:
		if eye.is_position_behind(q[0]): continue
		var p := eye.unproject_position(q[0]); var k := p.distance_to(eye.unproject_position(q[0] + side)); var top := eye.unproject_position(q[0] + Vector3(0, q[2], 0)).y; l.append(Rect2(p.x - k * q[1], top, k * q[1] * 2.0, p.y - top + k * 0.7).abs())
	return l
func look() -> void:
	signs = []; if bands.is_empty(): return
	var eye: Camera3D = g.cam; var s: Vector2 = hud.root.size; var free_ := Rect2(0, top(), s.x, s.y - top() - 40); var gap := R + TIP + 3.0; var stands: Variant = null; var mid := Vector2(s.x * 0.5, s.y * 0.5)
	for b in bands:
		if signs.size() >= 6 or not is_instance_valid(b[0]) or b[0].dead: continue
		var p: Vector3 = b[0].position; var at := eye.unproject_position(p) if not eye.is_position_behind(p) else Vector2.INF
		if at.is_finite() and free_.has_point(at) and not hud.tally.covers(at):
			var up := Vector2(at.x, maxf(at.y + UP_.y, top() + R))
			if eye.global_position.distance_to(p) > FAR and not _corner(up) and not signs.any(func(o): return o[0].distance_to(up) < R * 2 + 14): signs.append([up, Vector2.DOWN, b[1], b[0].progress() <= NEAR, b[0], b[0].get_instance_id()])
			continue
		var own := eye.global_transform.affine_inverse() * p; var d := Vector2(own.x, -own.y if own.z < 0.0 else absf(own.y) + absf(own.z) * 0.4).normalized(); if at.is_finite(): d = (at - mid).normalized()
		if d == Vector2.ZERO: d = Vector2.UP
		var k := minf((s.x * 0.5 - gap) / maxf(absf(d.x), 0.001), (s.y * 0.5 - gap) / maxf(absf(d.y), 0.001)); var q := mid + d * k; var flat := absf(d.y) * s.x > absf(d.x) * s.y; if stands == null: stands = _stands()
		var best := Vector2.INF; var way := 1.0 if (q.x < mid.x if flat else q.y < mid.y) else -1.0          # one behind the other along the edge, never on top
		for i in 64:          # first toward the middle of the edge, then to the other side
			var o := way * (i / 2 + i % 2) * 15.0 * (1.0 if i % 2 else -1.0); var x := q + (Vector2(o, 0) if flat else Vector2(0, o)); if flat: x.x = clampf(x.x, gap, s.x - gap)
			x.y = clampf(x.y, _roof(x.x), _sill(x.x)) if not flat else _roof(x.x) if d.y < 0.0 else _sill(x.x)
			if signs.any(func(e): return e[0].distance_to(x) < R * 2 + 9.0) or plates.any(func(r): return r.grow(R + 2.0).has_point(x)) or _corner(x) or hud.tally.covers(x, R + 4.0): continue
			if best == Vector2.INF: best = x
			if not stands.any(func(r): return r.grow(R - 2.0).has_point(x)): best = x; break
		signs.append([best if best != Vector2.INF else q, d, b[1], b[0].progress() <= NEAR, b[0], b[0].get_instance_id()])
func _draw() -> void:
	for s in signs:
		var p: Vector2 = shown.get(s[5], s[0]); var d: Vector2 = s[1]; var c := Color("ff4d38") if s[3] else Color("ffb04a"); var k := 1.0 + (0.10 * sin(hud.clock * 8.0) if s[3] else 0.0); var side := Vector2(-d.y, d.x)
		var tip := PackedVector2Array([p + d * (R + TIP) * k, p + d * (R - 0.5) + side * 6.5 * k, p + d * (R - 0.5) - side * 6.5 * k])
		draw_circle(p + Vector2(0, 2), (R + 2) * k, Color(0.02, 0.03, 0.09, 0.4), true, -1.0, true); draw_colored_polygon(tip, c); draw_circle(p, R * k, Color("2a0f1c") if s[3] else Color("10182f"), true, -1.0, true); draw_arc(p, R * k, 0, TAU, 32, c, 1.8, true)
		var t := str(s[2]); var n := 14 if t.length() < 3 else 11; draw_string(hud.bold, p + Vector2(-16, n * 0.36), t, HORIZONTAL_ALIGNMENT_CENTER, 32, n, Color("fff0d8"))
