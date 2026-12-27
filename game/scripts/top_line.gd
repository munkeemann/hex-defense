extends Control
## The one thin line along the upper edge of the picture: calm navy, and under it a lip of the stone every frame is made of. What stands on it the interface lays out (Hud.seat_line).
const LIP := 8.0
func _init() -> void: mouse_filter = Control.MOUSE_FILTER_IGNORE; name = "TopLine"
func _draw() -> void:
	var y := size.y - LIP; var k := LIP / 14.0; var one := 360.0 * k          # the lower rim of the plaque, four of its blocks at a time
	draw_rect(Rect2(0, -60, size.x, 60 + y + 1), Color(Color8(27, 34, 62), 0.95))
	for i in ceili(size.x / one): draw_texture_rect_region(Nine.pic("plaque"), Rect2(i * one, y, one, 32.0 * k), Rect2(138, 136, 720, 64))
	draw_rect(Rect2(0, y - 1, size.x, 1.5), Color("a98138"))
