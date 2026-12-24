class_name SkillTree
## The window with the commander's skills (key B, X on a pad, a click on his portrait): three branches side by side, each with its sign, four skills below it on a thread that fills with gold. A click buys at once. It is one of the hud's windows, so it opens, closes and is walked through with a pad like all others.
const TINT := {"order": Color("8db8ff"), "light": Color("ffe08a"), "realm": Color("e8e2d4"), "fire": Color("ff8a4a"), "forge": Color("b9c4d6"), "greed": Color("ffc845")}
const DIM := Color("aeb8d2")
static func can_open(h: Hud) -> bool: return h.g.state == h.g.BUILD
static func open(h: Hud) -> void:
	if h.modal() or not can_open(h): return
	h.nudge_t = 0.0; h.unsay(); h.g.hold(""); var g: Node3D = h.g; var tree: Dictionary = Commanders.ALL[g.commander].tree
	var c := h.open(900, false, "panel", 6); h.window.add_theme_stylebox_override("panel", Nine.make("panel", [34, 16, 34, 30])); h.window.set_meta("skills", true); c.custom_minimum_size.x = WIDE * 3 + 40
	var top := h.space(c, 0, 48); var t := h.centred(h.text(top, "Skills", 38, h.PALE, h.serif)); t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var x := h.button(top, "", 18, "slim"); h.key_on(x, "Esc"); x.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); x.offset_left = -76; x.offset_right = 0; x.offset_top = 0; x.offset_bottom = 46; x.pressed.connect(h.resume)
	for s in ["normal", "hover", "pressed", "disabled"]: x.get_theme_stylebox(s).content_margin_right = 4
	h.golden(h.space(c, 0, 8), 1.3); var all := h.row(c, 20); var nodes: Array[Card] = []
	for id: String in tree:
		var b: Dictionary = tree[id]; var col := h.col(all, 8); col.custom_minimum_size.x = WIDE
		var head := h.space(col, WIDE, 62); var im := h.sprite(head, "branch_" + id, Vector2(-7, -5)); im.size = Vector2(74, 74); var n := h.text(head, b.name, 28, TINT[id], h.serif); n.position = Vector2(72, 13)
		var th := Strand.new(); th.tint = TINT[id]; col.add_child(th); th.custom_minimum_size = Vector2(WIDE, HIGH * 4 + GAP * 3)
		for i in 4: var q := Card.new(); q.h = h; q.s = b.skills[i]; q.tint = TINT[id]; th.add_child(q); q.position = Vector2(46, i * (HIGH + GAP)); q.make(); th.nodes.append(q); nodes.append(q)
		th.settle(g)
	h.window.set_meta("nodes", nodes)
	for q in nodes: q.b.pressed.connect(buy.bind(h, q)); q.paint()
	h.first_b = first(nodes)
const WIDE := 326.0
const HIGH := 110.0
const GAP := 10.0
## Where a pad begins: at the first that can be paid, else at the first that is open.
static func first(nodes: Array[Card]) -> Button:
	for q in nodes: if q.why == "": return q.b
	for q in nodes: if not q.b.disabled: return q.b
	return null
static func buy(h: Hud, q: Card) -> void:
	var g: Node3D = h.g
	if q.why == "Learned": return
	if not Skills.learn(g, q.s.id): q.refuse(); g.sfx.play("click", -10, 0.6); return
	g.sfx.play("rune", -5); g.sfx.play("gold", -12); g.put_aside(); g.refresh_marks()
	var th: Strand = q.get_parent(); th.fill(g); for n: Card in h.window.get_meta("nodes"): n.paint()
	h.pop(q, 1.06); q.shine()
	for t: Tower in g.towers.values(): if Skills.FOR_TOWERS.any(func(k): return q.s.does.has(k)): if t.id in q.s.does.who if q.s.does.has("who") else Data.tier(t.id) <= q.s.does.get("tier", 9): g.fx.ring(t.position, Color(1, 0.85, 0.4), 1.8 * t.wide(), 0.9)          # one sees whom it helps
## Is there something to buy right now? Then a gentle light runs over the button from time to time.
static func dress(h: Hud) -> void:
	var b := h.tree_b; b.visible = can_open(h); b.position.y = 164 if h.trade_b.visible else 116 if h.hire_b.visible else 68
	(b.get_node("Glint") as Control).visible = b.visible and not Skills.can_learn(h.g).is_empty()
static func button(h: Hud, par: Control) -> Button:
	var b := h.button(par, "Skills", 18, "slim"); b.position = Vector2(404, 116); b.custom_minimum_size = Vector2(150, 46); h.key_on(b, "B"); b.pressed.connect(func(): open(h)); b.visible = false
	for s in ["normal", "hover", "pressed", "disabled"]: b.get_theme_stylebox(s).content_margin_left = 44
	var r := ColorRect.new(); r.name = "Glint"; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r); r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); r.offset_left = 6; r.offset_right = -6; r.offset_top = 6; r.offset_bottom = -8
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/sheen.gdshader"); r.material = m; return b

## The thread on which the four skills of a branch hang, with a knot beside each. Gold as far as he has learned.
class Strand extends Control:
	var tint := Color.WHITE
	var nodes: Array[Card] = []
	var full := 0.0               ## how far the gold has run, in skills
	func _init() -> void: mouse_filter = Control.MOUSE_FILTER_IGNORE
	func known(g: Node3D) -> int: return nodes.filter(func(q): return q.s.id in g.skills).size()
	func settle(g: Node3D) -> void: full = known(g); queue_redraw()
	func fill(g: Node3D) -> void: var h: Hud = g.hud; h.tw().tween_method(func(x: float): full = x; queue_redraw(), full, float(known(g)), 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	func _draw() -> void:
		var x := 22.0; var step := HIGH + GAP; var y := HIGH / 2.0; var gold := Color("ffd257"); var end := y + step * 3.0
		draw_line(Vector2(x, -8), Vector2(x, end), Color(0.02, 0.03, 0.09, 0.75), 9.0); draw_line(Vector2(x, -8), Vector2(x, end), Color("4d5b86"), 4.0)
		if full > 0.0: var to := minf(y + step * (full - 1.0) if full >= 1.0 else lerpf(-8.0, y, full), end); draw_line(Vector2(x, -8), Vector2(x, to), Color(gold, 0.28), 13.0); draw_line(Vector2(x, -8), Vector2(x, to), gold, 5.0)
		for i in 4:
			var p := Vector2(x, y + step * i); var on := full >= i + 0.99; var next := not on and full >= i - 0.01; var r := 15.0
			hexa(p, r + 3.0, Color(0.02, 0.03, 0.09, 0.85)); hexa(p, r, gold if on else tint if next else Color("5a678f")); hexa(p, r - 3.5, Color("2a3a72") if not on else Color("fff0b8")); if on: hexa(p, r - 7.5, tint.lerp(Color.WHITE, 0.25))
			elif next: hexa(p, 4.5, tint)
	func hexa(p: Vector2, r: float, c: Color) -> void: draw_colored_polygon(PackedVector2Array(range(6).map(func(i): return p + Vector2.from_angle(PI / 6.0 + i * PI / 3.0) * r)), c)

## One skill: its name, what it does, its price. Learned = lit in gold, open = blue, later = dark.
class Card extends Control:
	var h: Hud
	var s: Dictionary
	var tint := Color.WHITE
	var b: Button
	var name_: Label
	var says: Label
	var prices: HBoxContainer
	var chips := []
	var tick: TextureRect
	var why := ""
	func make() -> void:
		custom_minimum_size = Vector2(WIDE - 46, HIGH); size = custom_minimum_size; mouse_filter = Control.MOUSE_FILTER_IGNORE; offset_transform_pivot_ratio = Vector2(0.5, 0.5)
		b = h.button(self, "", 20, "blue"); b.position = Vector2.ZERO; b.size = custom_minimum_size; b.custom_minimum_size = custom_minimum_size
		name_ = h.text(b, s.name, 20, h.PALE, h.serif); name_.position = Vector2(18, 5)
		says = h.para(b, s.text, 17, h.PALE); says.position = Vector2(18, 33); says.custom_minimum_size.x = WIDE - 46 - 36; says.size = Vector2(WIDE - 46 - 36, 40); says.add_theme_constant_override("line_spacing", -3); says.vertical_alignment = VERTICAL_ALIGNMENT_TOP
		prices = h.row(b, 9); prices.position = Vector2(17, HIGH - 31); for k: String in Data.RES: if s.cost.has(k): chips.append([k, h.price(prices, k, s.cost[k], 18, 20)])
		tick = h.sprite(b, "tick", Vector2.ZERO); tick.size = Vector2(30, 30); tick.position = Vector2(WIDE - 46 - 40, 6)
		b.mouse_entered.connect(func(): if not b.disabled and why != "Learned": h.tw().tween_property(self, "offset_transform_scale", Vector2.ONE * 1.025, 0.10)); b.mouse_exited.connect(func(): h.tw().tween_property(self, "offset_transform_scale", Vector2.ONE, 0.12)); offset_transform_enabled = true
	func paint() -> void:
		var g: Node3D = h.g; why = Skills.why_not(g, s.id); var on := why == "Learned"; var later := why.begins_with("First"); b.disabled = later
		for k in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(k, enamel(k, on))
		b.mouse_default_cursor_shape = Control.CURSOR_ARROW if on or later else Control.CURSOR_POINTING_HAND
		name_.add_theme_color_override("font_color", Color("ffe08a") if on else Color.WHITE if not later else Color("c3cbe0")); says.add_theme_color_override("font_color", h.PALE if not later else DIM)
		tick.visible = on
		prices.visible = not on; prices.modulate.a = 0.6 if later else 1.0; for q in chips: h.afford(q[1], later or g.res[q[0]] >= s.cost[q[0]])
	## Enamel in a wire, as the small buttons have it: gold and lit when learned, blue when it can be bought, dark for later.
	func enamel(k: String, on: bool) -> StyleBoxFlat:
		var e := StyleBoxFlat.new(); e.set_corner_radius_all(10); e.corner_detail = 1; e.set_border_width_all(2); e.shadow_size = 5; e.shadow_color = Color(0.01, 0.02, 0.07, 0.55); e.shadow_offset = Vector2(0, 3); var gold := Color("ffd257")
		if on: e.bg_color = Color("74501c"); e.border_color = gold; e.set_border_width_all(3); e.shadow_color = Color(gold, 0.30); e.shadow_size = 7; e.shadow_offset = Vector2.ZERO
		elif k == "disabled": e.bg_color = Color("1c2549"); e.border_color = Color("43507c")
		elif k == "hover": e.bg_color = Color("3b5fce"); e.border_color = gold; e.set_border_width_all(3)
		elif k == "pressed": e.bg_color = Color("223a85"); e.border_color = gold; e.set_border_width_all(3)
		else: e.bg_color = Color("2b489f"); e.border_color = tint.lerp(Color("8fa4dd"), 0.35)
		return e
	## Not enough in the stores: what is missing jumps.
	func refuse() -> void: for q in chips: if h.g.res[q[0]] < s.cost[q[0]]: h.pop(q[1].get_parent(), 1.3)
	func shine() -> void:
		var r := ColorRect.new(); r.color = Color(1, 0.92, 0.6, 0.55); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r); r.position = Vector2(4, 4); r.size = custom_minimum_size - Vector2(8, 8); var t := h.tw(); t.tween_property(r, "modulate:a", 0.0, 0.45); t.tween_callback(r.queue_free)
