class_name TraitSign
extends Control
## Wing, shield, eye: the small sign of a trait (Data.TRAITS) beside an enemy's face, the same that stands on the towers that answer it. The pictures mini_air, mini_armor and mini_sight if they are there, else drawn here.
const PICS := {"air": "mini_air", "armor": "mini_armor", "stealth": "mini_sight", "water": "mini_water"}
var kind := ""
var pic: Texture2D
static func of(k: String, size_ := 26.0) -> TraitSign:
	var o := TraitSign.new(); o.kind = k; o.pic = Nine.pic(PICS[k]); o.custom_minimum_size = Vector2(size_, size_); o.size = o.custom_minimum_size; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; o.name = "Sign_" + k; return o
const SHAPES := {
	"water": [Vector2(0.0, -1.0), Vector2(0.34, -0.42), Vector2(0.64, 0.10), Vector2(0.62, 0.55), Vector2(0.34, 0.90), Vector2(0.0, 0.98), Vector2(-0.34, 0.90), Vector2(-0.62, 0.55), Vector2(-0.64, 0.10), Vector2(-0.34, -0.42)],
	"air": [Vector2(-0.95, 0.55), Vector2(-0.75, -0.15), Vector2(-0.2, -0.65), Vector2(0.95, -0.92), Vector2(0.72, -0.45), Vector2(0.88, -0.35), Vector2(0.58, 0.02), Vector2(0.70, 0.12), Vector2(0.32, 0.42), Vector2(0.40, 0.55), Vector2(0.0, 0.78), Vector2(-0.45, 0.60), Vector2(-0.70, 0.78)],
	"armor": [Vector2(-0.80, -0.80), Vector2(0.0, -0.95), Vector2(0.80, -0.80), Vector2(0.72, 0.10), Vector2(0.42, 0.62), Vector2(0.0, 0.98), Vector2(-0.42, 0.62), Vector2(-0.72, 0.10)],
	"stealth": [Vector2(-1.0, 0.0), Vector2(-0.55, -0.42), Vector2(0.0, -0.58), Vector2(0.55, -0.42), Vector2(1.0, 0.0), Vector2(0.55, 0.42), Vector2(0.0, 0.58), Vector2(-0.55, 0.42)]}
func _draw() -> void:
	if pic: draw_texture_rect(pic, Rect2(Vector2.ZERO, size), false); return
	var r := minf(size.x, size.y) * 0.42; var p := PackedVector2Array(SHAPES[kind].map(func(v): return size / 2 + v * r)); var ink := Color("0e1022"); var rim := p.duplicate(); rim.append(p[0])
	draw_polyline(rim, ink, 5.0, true); draw_colored_polygon(p, Data.TRAITS[kind].color)
	if kind == "stealth": draw_circle(size / 2, r * 0.36, ink); draw_circle(size / 2, r * 0.18, Data.TRAITS[kind].color)
	elif kind == "armor": draw_line(size / 2 + Vector2(0, -0.9) * r, size / 2 + Vector2(0, 0.9) * r, Color(ink, 0.55), 1.6, true)
