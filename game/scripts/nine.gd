class_name Nine
extends StyleBox
## A carved frame from game/assets/ui (made by art/ui.py), drawn at half its picture size so it stays sharp on a big screen.
## Nine.make("panel", [22, 18, 22, 18])   the soft shadow in the picture's border falls outside the control.
## name: cuts from the slab's own edge (left, top, right, bottom), then how it grows: 0 = its blocks repeat both ways, more than 0 = made to be this high,
## so it changes height as one piece (its points stay whole); then the shadow border; then how many different blocks lie side by side in the middle,
## across and down. They are taken in turn, a whole block at a time, so seams stay seams and no crack comes back at every step. 0 = no blocks: it stretches.
const SET := {
	"window": [110, 110, 110, 110, 0, 24, 3, 2], "window_red": [110, 110, 110, 110, 0, 24, 3, 2], "panel": [45, 45, 45, 45, 0, 24, 3, 3], "stand": [45, 45, 45, 45, 0, 24, 3, 1],
	"plaque": [45, 26, 45, 26, 52, 24, 4, 0], "nameplate": [40, 17, 40, 17, 34, 24, 0, 0], "bar": [35, 14, 35, 14, 28, 24, 3, 0], "fill": [15, 7, 15, 7, 15, 2, 0, 0], "button": [50, 40, 50, 40, 80, 24, 2, 0],
	"hint": [40, 17, 40, 17, 34, 24, 0, 0], "slim": [30, 23, 30, 23, 46, 24, 0, 0], "tag": [12, 12, 12, 12, 24, 3, 0, 0], "glow": [40, 40, 40, 40, 0, 30, 1, 1], "soft_up": [30, 30, 30, 30, 60, 0, 0, 0],
	"ribbon": [205, 60, 205, 60, 190, 24, 0, 0], "hang": [95, 40, 95, 39, 79.5, 0, 0, 0]}
static var _pics := {}
var tex: Texture2D
var cut: Array
var tint := Color.WHITE
var inset := Vector2.ZERO          ## keeps the picture this far inside the control: the coloured part of a bar
static func pic(n: String) -> Texture2D:
	if not _pics.has(n): _pics[n] = load("res://assets/ui/%s.png" % n) if ResourceLoader.exists("res://assets/ui/%s.png" % n) else null
	return _pics[n]
static func make(n: String, margin := [0, 0, 0, 0], c := Color.WHITE) -> Nine:
	var s := Nine.new(); s.tex = pic(n); s.cut = SET[n] if SET.has(n) else SET[n.get_slice("_", 0)]; s.tint = c
	s.content_margin_left = margin[0]; s.content_margin_top = margin[1]; s.content_margin_right = margin[2]; s.content_margin_bottom = margin[3]; return s
func _get_draw_rect(r: Rect2) -> Rect2: return r.grow(cut[5])
func _draw(ci: RID, r: Rect2) -> void:
	if not tex: return
	r = r.grow_individual(-inset.x, -inset.y, -inset.x, -inset.y); var p: float = cut[5]; var t := tex.get_size() / 2.0; var k := 1.0
	if cut[4] > 0: k = r.size.y / cut[4]
	if r.size.x < (cut[0] + cut[2]) * k: r.size.x = (cut[0] + cut[2]) * k
	r = r.grow(p * k)
	var xs := cuts(t.x, cut[0] + p, cut[2] + p, r.size.x, k, cut[6]); var ys := [[0.0, t.y, 0.0, r.size.y]] if cut[4] > 0 else cuts(t.y, cut[1] + p, cut[3] + p, r.size.y, k, cut[7])
	for j in ys.size():
		for i in xs.size():
			if cut[4] == 0 and i > 0 and i < xs.size() - 1 and j > 0 and j < ys.size() - 1: continue     # the calm middle is one piece, below
			put(ci, r.position, xs[i], ys[j])
	if cut[4] == 0:
		var a: Array = xs[1]; var b: Array = ys[1]; put(ci, r.position, [a[0], a[1], a[2], xs[-1][2] - a[2]], [b[0], b[1], b[2], ys[-1][2] - b[2]])
func put(ci: RID, o: Vector2, x: Array, y: Array) -> void:
	RenderingServer.canvas_item_add_texture_rect_region(ci, Rect2(o + Vector2(x[2], y[2]), Vector2(x[3], y[3])), tex.get_rid(), Rect2(x[0] * 2, y[0] * 2, x[1] * 2, y[1] * 2), tint)
static func cuts(t: float, a: float, b: float, l: float, k: float, blocks: int) -> Array:
	## [from, length] in the picture and [from, length] on the screen, for both ends and every block between them
	var mid := l - (a + b) * k; var one := (t - a - b) / maxi(blocks, 1); var n := maxi(1, roundi(mid / (one * k))) if blocks else 1; var out := [[0.0, a, 0.0, a * k]]
	for i in n: out.append([a + one * (i * 2 % blocks if blocks != 2 else i % 2) if blocks else a, one if blocks else clampf(mid / k, 1.0, one), a * k + mid / n * i, mid / n])          # what has no blocks takes only a short bit of the picture for a short middle: squeezed, it would blur
	out.append([t - b, b, l - b * k, b * k]); return out
