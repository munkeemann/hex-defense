extends RefCounted
## All towers of a commander on one sheet (key L, X on a pad, a click on the tier's name): a row for each tier, his own on the left, everybody's on the right. A press on a sign at the top leaves only those in the light that are there for it. A press on a tower takes it in the hand.
## One of the hud's windows, so it opens, closes and is walked through with a pad like all others.
const Shelf := preload("res://scripts/shelf.gd")
const SIGNS := ["damage", "slows", "support", "resources", "soldiers", "land", "air", "armor", "sight", "water"]
static var only := ""            ## the sign that is pressed
static func can_open(h: Hud) -> bool: return h.g.state == h.g.BUILD
static func open(h: Hud, first := "") -> void:
	if h.modal() or not can_open(h): return
	h.nudge_t = 0.0; h.unsay(); h.g.hold(""); only = first; var g: Node3D = h.g; var side := 92.0; var seam := 18.0
	var most := [0, 0]; var rows := {}; for i in range(1, 5): var l := Shelf.ids(i); rows[i] = [l.filter(func(id): return not Shelf.shared(id)), l.filter(Shelf.shared)]; for q in 2: most[q] = maxi(most[q], rows[i][q].size())
	var all: int = most[0] + most[1]; var room := minf(h.root.size.x - 30.0, clampf(60.0 + side + seam + all * 104.0, 860.0, 1240.0)); var inner := room - 60.0;
	var c := h.open(room, false, "panel", 7); h.window.add_theme_stylebox_override("panel", Nine.make("panel", [30, 14, 30, 26])); h.window.set_meta("towers", true); c.custom_minimum_size.x = inner
	var top := h.space(c, 0, 46); var t := h.text(top, "Towers", 34, h.PALE, h.serif); t.position = Vector2(4, 0)
	var x := h.button(top, "", 18, "slim"); h.key_on(x, "Esc"); x.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); x.offset_left = -76; x.offset_right = 0; x.offset_top = 0; x.offset_bottom = 46; x.pressed.connect(h.resume)
	for s in ["normal", "hover", "pressed", "disabled"]: x.get_theme_stylebox(s).content_margin_right = 4
	# the signs: those that some tower of his has
	var signs := h.row(top, 5); signs.position = Vector2(136, 6); var there := SIGNS.filter(func(k): return Commanders.towers().any(func(id): return Shelf.is_for(id, k))); var picks := {}
	var need: float = there.reduce(func(a, k): return a + h.wide_of(Shelf.name_of(k), 16) + 42.0, 0.0) + 5.0 * there.size(); var words := need < inner - 136 - 80
	for k: String in there:
		var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; signs.add_child(b); b.custom_minimum_size = Vector2(h.wide_of(Shelf.name_of(k), 16) + 42.0 if words else 44.0, 36); var m := Shelf.Mark.of(k, 26.0); b.add_child(m); m.position = Vector2(7 if words else 9, 5)
		var w := h.text(b, Shelf.name_of(k), 16); w.position = Vector2(35, 7 if not h.small else 5); w.visible = words; picks[k] = [b, w]
	var said := h.text(signs, "", 20, h.GOLD); said.visible = not words; said.size_flags_vertical = Control.SIZE_SHRINK_CENTER          # no room for the words: then only that of the sign he has pressed or stands on
	# the towers
	var cards := {}
	var across := inner - side - (seam if most[1] else 0.0); var wide := clampf(across / maxi(1, all), 74.0, 104.0); var fit := int(across / wide + 0.001); var cols := most.duplicate()          # both groups begin in every row at the same place
	if fit < all: cols[0] = clampi(ceili(float(fit) * most[0] / all), 1, fit - mini(1, most[1])); cols[1] = fit - cols[0]          # more than fit beside each other: each group takes a second line
	var at := [side, side + cols[0] * wide + seam]; var lines := func(i: int) -> int: return maxi(1, maxi(ceili(rows[i][0].size() / float(maxi(1, cols[0]))), ceili(rows[i][1].size() / float(maxi(1, cols[1])))))
	var sum: int = range(1, 5).map(lines).reduce(func(a, n): return a + n, 0); var high := minf(104.0, (h.root.size.y - 242.0) / sum - 6.0)
	if most[1] > 0:
		var hd := h.space(c, 0, 20); for q in 2: h.text(hd, ["Own", "Shared"][q], 16, [Commanders.ALL[g.commander].color.lerp(h.PALE, 0.4), Color("efe3c0")][q]).position = Vector2(at[q] + 6, -2)
	for i in range(1, 5):
		var shut: bool = i > h.reach_(); var r := h.space(c, inner, high * lines.call(i) + 4.0)
		var bg := Panel.new(); bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_child(bg); bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); var bs := StyleBoxFlat.new(); bs.set_corner_radius_all(9); bs.bg_color = Color("101a3c") if not shut else Color("151a2c"); bs.border_color = Color("3a4c86") if not shut else Color("2f3650"); bs.set_border_width_all(1); bg.add_theme_stylebox_override("panel", bs)
		var n := h.centred(h.text(r, Data.TIERS[i], 20, h.GOLD if not shut else Color("b9bfd2"), h.serif)); n.position = Vector2(0, high / 2 - (26 if shut else 14)); n.size.x = side
		if shut: h.lock(r, Vector2(side / 2, high / 2 + 16), 15.0)
		if most[1] > 0: var li := ColorRect.new(); li.color = Color(h.GOLD, 0.45); li.position = Vector2(at[1] - seam / 2 - 1, 10); li.size = Vector2(2, high * lines.call(i) - 16); li.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.add_child(li)
		for q in 2: for k in rows[i][q].size(): var id: String = rows[i][q][k]; cards[id] = card(h, r, id, Vector2(at[q] + (k % cols[q]) * wide, 2 + (k / cols[q]) * high), Vector2(wide - 3.0, high - 1.0))
	# what the light stands on: its words may take two lines, the sheet never grows for them
	var foot := h.row(c, 12); foot.custom_minimum_size.y = 46; h.space(foot, 0, 0); var f_name := h.text(foot, "", 22, h.PALE, h.serif); var f_marks := h.row(foot, 5); var f_says := h.para(foot, "", 18, h.DIM); f_says.size_flags_horizontal = Control.SIZE_EXPAND_FILL; f_says.size_flags_vertical = Control.SIZE_SHRINK_CENTER; f_says.max_lines_visible = 2; f_says.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; f_says.add_theme_constant_override("line_spacing", -4); var f_cost := h.row(foot, 10); h.space(foot, 0, 0)
	var tell := func(id: String) -> void:
		f_name.text = Data.TOWERS[id].name; var no := h.refusal(id); f_says.text = Data.TOWERS[id].text.replace("\n", " "); if no != "" and Data.tier(id) > g.rank_for(id): f_says.text += "   Needs %s" % (Data.TIERS[Data.tier(id)] if Alliance.lender(id) == "" else no)
		for o in f_cost.get_children() + f_marks.get_children(): o.free()
		var what := there.filter(func(k): return Shelf.is_for(id, k)); for k: String in what: f_marks.add_child(Shelf.Mark.of(k, 24.0)); if what.size() < 3: h.text(f_marks, Shelf.name_of(k), 17, Shelf.color_of(k).lerp(h.PALE, 0.35))          # one with four signs keeps the room for its words: the signs stand above with theirs
		var cost: Dictionary = g.cost_of(id); for k: String in cost: h.afford(h.price(f_cost, k, cost[k], 20, 24), g.res.get(k, 0) >= cost[k])
	for id: String in cards:
		cards[id].mouse_entered.connect(func(): tell.call(id)); cards[id].pressed.connect(func(): choose(h, id))
	var paint := func() -> void:
		for k: String in picks: for s in ["normal", "hover", "pressed", "disabled"]: picks[k][0].add_theme_stylebox_override(s, plate(k == only, s == "hover"))
		for k: String in picks: picks[k][1].add_theme_color_override("font_color", h.INK if k == only else h.PALE); picks[k][1].add_theme_color_override("font_shadow_color", Color(1, 1, 1, 0.35) if k == only else Color(0.02, 0.03, 0.09, 0.45))
		said.text = " " + Shelf.name_of(only) if only != "" else ""
		for id: String in cards:
			var lit: bool = only == "" or Shelf.is_for(id, only); cards[id].modulate = Color.WHITE if lit else Color(0.55, 0.58, 0.72, 0.30); if cards[id].has_meta("grey"): cards[id].get_meta("grey").set_shader_parameter("faint", 1.0 if lit else 0.30)
	for k: String in picks:
		picks[k][0].mouse_entered.connect(func(): said.text = " " + Shelf.name_of(k)); picks[k][0].mouse_exited.connect(func(): said.text = " " + Shelf.name_of(only) if only != "" else "")
		picks[k][0].pressed.connect(func(): only = "" if only == k else k; g.sfx.play("click", -10, 1.1); paint.call(); tell.call(cards.keys().filter(func(id): return only == "" or Shelf.is_for(id, only))[0]))
	if not picks.has(only): only = ""
	paint.call(); h.window.set_meta("cards", cards); h.window.set_meta("signs", picks); h.window.set_meta("name", f_name); var here: Array = h.page_ids().filter(func(id): return cards.has(id)); if only != "": here = cards.keys().filter(func(id): return Shelf.is_for(id, only))
	if here: h.first_b = cards[here[0]]; tell.call(here[0])
static func plate(on: bool, over: bool) -> StyleBoxFlat:
	var b := StyleBoxFlat.new(); b.set_corner_radius_all(9); b.set_border_width_all(1); b.bg_color = Color("f0b437") if on else Color("2c478f") if over else Color("18264f"); b.border_color = Color("fff0b4") if on else Color("8d7440"); return b
## One tower in small: its picture, its sign, its name. Grey is what he cannot have now.
static func card(h: Hud, par: Control, id: String, at: Vector2, size: Vector2) -> Button:
	var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.name = "T_" + id; par.add_child(b); b.position = at; b.size = size; b.clip_contents = true; var can: bool = h.refusal(id) == ""
	for s in ["normal", "hover", "pressed", "disabled"]:
		var st := StyleBoxFlat.new(); st.set_corner_radius_all(8); st.bg_color = Color("2c478f") if s == "hover" else Color("1b2a57") if s == "pressed" else Color(1, 1, 1, 0.0); st.border_color = Color("ffd169"); st.set_border_width_all(2 if s == "hover" else 0); b.add_theme_stylebox_override(s, st)
	var k := minf(size.x / 107.0, (size.y - 22.0) / 138.0); var im := h.sprite(b, "chip_" + (id if Nine.pic("chip_" + id) else "scaffold"), Vector2.ZERO, k); im.position = Vector2(size.x / 2 - im.size.x / 2, size.y - 22.0 - im.size.y)
	var m := ShaderMaterial.new(); m.shader = h.card_shader; m.set_shader_parameter("top", null); House.card(m, id); im.material = m
	if not can: m.set_shader_parameter("grey", 1.0); b.set_meta("grey", m)
	var mark := Shelf.Mark.of(Shelf.sign_of(id), 22.0); b.add_child(mark); mark.position = Vector2(size.x - 25, 4); mark.off = not can
	if Alliance.lender(id) != "": var fa := Alliance.Face.of(Alliance.lender(id), 22.0); b.add_child(fa); fa.position = Vector2(3, 4); fa.off = not can
	var words: String = Data.short(id); var fs := Hud.px(15); while fs > 9 and h.bold.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > size.x - 4: fs -= 1
	var l := h.centred(h.text(b, words, 15, h.PALE if can else Color("b9bfd2"))); l.add_theme_font_size_override("font_size", fs); l.position = Vector2(-10, size.y - 23); l.size = Vector2(size.x + 20, 20); return b
static func choose(h: Hud, id: String) -> void:
	h.resume(); h.g.catch_up(); h.bring(id); if h.g.pad and Gamepad.on and not h.g.pad.by_mouse: h.g.pad.last = id; h.g.pad.take(id)
	else: h.take(id)
