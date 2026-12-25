class_name TacticSign
extends Control
## Which road an enemy takes where it parts (Data.TACTICS), as a small sign beside its face: two ways round a dot that stands for the towers. The bright one is his; a wanderer has a question mark. Only shown when his road parts tonight.
var how := ""
static func of(k: String, size_ := 26.0) -> TacticSign:
	var o := TacticSign.new(); o.how = k; o.custom_minimum_size = Vector2(size_, size_); o.size = o.custom_minimum_size; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; o.name = "Tactic_" + k; return o
## Each a line that ends in an arrow, on a disc with the radius 1; "at" = where the towers stand, if he cares.
const LINES := {
	"shortest": {"line": [Vector2(0, 0.66), Vector2(0, -0.60)]},
	"longest": {"line": [Vector2(-0.30, 0.66), Vector2(-0.34, 0.30), Vector2(0.38, 0.22), Vector2(0.44, -0.04), Vector2(-0.30, -0.14), Vector2(-0.30, -0.62)]},
	"careful": {"line": [Vector2(0.22, 0.66), Vector2(-0.36, 0.30), Vector2(-0.44, -0.10), Vector2(-0.06, -0.62)], "at": Vector2(0.34, 0.0)},
	"proud": {"line": [Vector2(0, 0.72), Vector2(0, 0.10)], "at": Vector2(0, -0.34)}}
func _draw() -> void:
	var c := size / 2; var r := minf(size.x, size.y) * 0.47; var ink := Color("0e1022"); var hue: Color = Data.TACTICS[how].color; draw_circle(c, r + 1.0, hue); draw_circle(c, r - 0.8, ink)
	if how == "wanders":
		var f := get_theme_default_font(); var n := roundi(r * 1.75); var w := f.get_string_size("?", HORIZONTAL_ALIGNMENT_LEFT, -1, n).x; for i in 2: draw_string(f, c + Vector2(-w / 2 + i * 0.7, n * 0.36), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, n, hue)
		return
	var l: Dictionary = LINES[how]; var p := PackedVector2Array(l.line.map(func(v): return c + v * r)); draw_polyline(p, hue, r * 0.24, true)
	var a := (p[-1] - p[-2]).normalized(); var b := Vector2(-a.y, a.x); var tip := p[-1] + a * r * 0.18; draw_colored_polygon(PackedVector2Array([tip, tip - a * r * 0.52 + b * r * 0.40, tip - a * r * 0.52 - b * r * 0.40]), hue)
	if l.has("at"):          # a tower: a small keep with two teeth
		var t: Vector2 = c + l.at * r; var k := r * 0.24; draw_rect(Rect2(t - Vector2(k, k * 0.5), Vector2(k * 2, k * 1.6)), Color("f4ead2")); for x in [-1.0, 0.36]: draw_rect(Rect2(t + Vector2(k * x, -k * 1.15), Vector2(k * 0.64, k * 0.7)), Color("f4ead2"))
