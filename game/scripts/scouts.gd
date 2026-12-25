class_name Scouts
extends Control
## By night in a run: a sign at the edge of the screen for every group of enemies out of sight, with their number. Red and beating when they are near the castle. A click flies there, and so does G (Game.next_band).
var g: Node3D
var hud: Hud
var signs := []                  ## [where it stands, which way it points, how many, near the castle?, its first enemy]
var bands := []
var wait_ := 0.0
const NEAR := 10.0               ## steps to the castle
const R := 21.0
const FAR := 50.0               ## farther from the eye than this they are specks: then a sign hangs over them although they are in the picture
const UP_ := Vector2(0, -56)
func setup(game: Node3D, h: Hud) -> void:
	g = game; hud = h; set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_STOP; tooltip_text = ""
func _has_point(p: Vector2) -> bool: return signs.any(func(s): return s[0].distance_to(p) < R + 8.0)
func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT): return
	for s in signs: if s[0].distance_to(e.position) < R + 8.0 and is_instance_valid(s[4]): g.fly_to(s[4].position); g.sfx.play("click", -10); accept_event(); return
func tick(dt: float) -> void:
	visible = g.run != null and g.state == g.NIGHT and not hud.modal()
	if not visible: signs = []; bands = []; return
	wait_ -= dt; if wait_ <= 0.0: wait_ = 0.2; bands = g.bands()
	look(); queue_redraw()
func look() -> void:
	signs = []; var eye: Camera3D = g.cam; var s: Vector2 = hud.root.size; var free_ := Rect2(0, 70, s.x, s.y - 130); var edge := Rect2(46, 158, s.x - 92, s.y - 158 - (98 if hud.hint_bg.visible and hud.hint.text != "" else 52)); var mid := edge.get_center()          # free of the panels above and of the hint below
	for b in bands:
		if signs.size() >= 6 or not is_instance_valid(b[0]) or b[0].dead: continue
		var p: Vector3 = b[0].position; var at := eye.unproject_position(p) if not eye.is_position_behind(p) else Vector2.INF
		if at.is_finite() and free_.has_point(at) and not hud.tally.covers(at):
			if eye.global_position.distance_to(p) > FAR and not signs.any(func(o): return o[0].distance_to(at + UP_) < R * 2 + 14): signs.append([at + UP_, Vector2.DOWN, b[1], b[0].progress() <= NEAR, b[0]])
			continue
		var own := eye.global_transform.affine_inverse() * p; var d := Vector2(own.x, -own.y if own.z < 0.0 else absf(own.y) + absf(own.z) * 0.4).normalized(); if at.is_finite(): d = (at - mid).normalized()
		if d == Vector2.ZERO: d = Vector2.UP
		var k := minf(edge.size.x / 2 / maxf(absf(d.x), 0.001), edge.size.y / 2 / maxf(absf(d.y), 0.001)); var q := mid + d * k
		if q.y > s.y - 225 and (q.x < 196 or q.x > s.x - 200): q.y = s.y - 225          # and of the marshal and the speed below
		if hud.tally.covers(q, R + 10.0): q.x = hud.tally.box().end.x + R + 14.0          # nor over the board of damage
		var along := Vector2(1 if q.x < mid.x else -1, 0) if absf(d.y) * edge.size.x > absf(d.x) * edge.size.y else Vector2(0, 1 if q.y < mid.y else -1)          # one behind the other along the edge, never on top
		for _again in 6: for o in signs: if o[0].distance_to(q) < R * 2 + 13: q = o[0] + along * (R * 2 + 14)
		signs.append([q, d, b[1], b[0].progress() <= NEAR, b[0]])
func _draw() -> void:
	for s in signs:
		var p: Vector2 = s[0]; var d: Vector2 = s[1]; var c := Color("ff4d38") if s[3] else Color("ffb04a"); var k := 1.0 + (0.10 * sin(hud.clock * 8.0) if s[3] else 0.0); var side := Vector2(-d.y, d.x)
		var tip := PackedVector2Array([p + d * (R + 17) * k, p + d * (R + 1) + side * 12 * k, p + d * (R + 1) - side * 12 * k])
		draw_circle(p + Vector2(0, 3), (R + 3) * k, Color(0.02, 0.03, 0.09, 0.4), true, -1.0, true); draw_colored_polygon(tip, c); draw_circle(p, R * k, Color("2a0f1c") if s[3] else Color("10182f"), true, -1.0, true); draw_arc(p, R * k, 0, TAU, 40, c, 3.0, true)
		var t := str(s[2]); draw_string(hud.bold, p + Vector2(-20, 7), t, HORIZONTAL_ALIGNMENT_CENTER, 40, 20, Color("fff0d8"))
