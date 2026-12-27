extends Node
## The screens round the game: the title, a new run (who leads, which valley), the settings, the pause. No windows: the land itself is the ground, a plain list stands on it, and choosing moves the eye (stand.gd).
## Each of them is a sheet over the whole picture that Hud knows as its open window: so the pad finds its buttons there as in every other window. One of them is always lit, whoever leads: pad, mouse or keys.
const Stand := preload("res://scripts/stand.gd")
const TAN := Color("f6dfb8"); const DEEP := Color("2a1420"); const SOFT := Color("e6d8c8")
const PLAYS := {"marshal": "Many towers, side by side", "thane": "Few towers, heavy blows", "tollkeeper": "Silver for every grave", "admiral": "Throws them back down the road", "druid": "Stronger with every dawn"}
const HUES := {"marshal": ["f2f4fa", "3f74e0"], "thane": ["d8412c"], "tollkeeper": ["55497a"], "admiral": ["1f9aa8"], "druid": ["4f9a3c"]}
const LEVELS := [["first", "The First Valley", "3 nights, to learn"], ["grow", "A Growing Valley", "12 nights, ever more land"], ["roads3", "Three Roads", "12 nights, lead them into one"], ["long", "Fifty Nights", "Five bosses, four allies"]]
static var anew_ := false            ## "Again" after the First Valley: the scene comes anew and its first day begins at once
static var page := ""                ## of the title: "" the list, "people", "levels". It outlives the screen, for a new leader makes a new one (Game.lead)
var h: Hud
var g: Node3D
var at := ""                         ## what lies open: title, people, levels, settings, pause; "" = nothing of this
var paused := false                  ## the settings were opened from the pause
var again := false                   ## the list of keys was opened from the settings
var box: Control
var lit: Button                      ## which one the keys and the mouse mean
var faces := {}                      ## commander -> his button on the page "people"
var about: VBoxContainer
var told: Button
var by_key := false                  ## a key presses it just now, wherever the mouse lies
var fresh := 0                       ## how many frames it is open

func pointing(b: Button) -> bool: return b.is_hovered() and not by_key and not (Gamepad.on and g.pad and not g.pad.by_mouse)
## For the checks: every word and button of the open sheet lies in the picture.
func fits() -> bool: return on() and (h.window.find_children("*", "Button", true, false) + h.window.find_children("*", "Label", true, false)).all(func(b): return not b.is_visible_in_tree() or h.root.get_global_rect().encloses(b.get_global_rect()))
static func small(b: Button) -> String: var l := b.get_node_or_null("Small") as Label; return l.text if l else ""
func on() -> bool: return at != "" and h.modal() and h.window.has_meta("front")
func now() -> Button:
	if Gamepad.on and g.pad and not g.pad.by_mouse and is_instance_valid(g.pad.lit) and g.pad.lit_in == h.window: lit = g.pad.lit
	return lit if is_instance_valid(lit) else null

# ------------------------------------------------------------------ makers
func sheet(name_: String) -> void:
	h.close(); h.unsay(); rests = get_viewport().get_mouse_position(); at = name_; told = null; faces = {}; fresh = 0; var w := PanelContainer.new(); w.add_theme_stylebox_override("panel", StyleBoxEmpty.new()); w.set_meta("front", name_); w.set_anchors_preset(Control.PRESET_FULL_RECT); h.desk.add_child(w); h.window = w
	box = Control.new(); box.mouse_filter = Control.MOUSE_FILTER_IGNORE; w.add_child(box); w.modulate.a = 0.0; h.tw().tween_property(w, "modulate:a", 1.0, 0.35)
## A soft dark side, so that pale words can be read on any land.
func dusk(side: String, wide: float, deep: float, c := Color("1a1024")) -> void:
	var t := TextureRect.new(); var gt := GradientTexture2D.new(); gt.width = 128; gt.height = 128; var gr := Gradient.new(); gr.offsets = [0.0, 0.45, 1.0]; gr.colors = [Color(c, deep), Color(c, deep * 0.72), Color(c, 0)]; gt.gradient = gr; t.texture = gt; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; box.add_child(t)
	if side == "left": t.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE); t.offset_right = wide
	elif side == "top": gt.fill_to = Vector2(0, 1); t.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); t.offset_bottom = wide
	elif side == "right": gt.fill_from = Vector2(1, 0); gt.fill_to = Vector2.ZERO; t.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE); t.offset_left = -wide
	else: gt.fill_from = Vector2(0, 1); gt.fill_to = Vector2.ZERO; t.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); t.offset_top = -wide
func words(par: Node, t: String, size := 22, c := SOFT, f: Font = null) -> Label:
	var l := h.text(par, t, size, c, f if f else h.serif); l.add_theme_constant_override("outline_size", 7 if size < 40 else 10); l.add_theme_color_override("font_outline_color", Color(DEEP, 0.80)); return l
## One line of a list: only its word, no box. Lit it is golden, larger by a breath, with a small stone before it.
func entry(par: Node, t: String, act: Callable, size := 46, small := "") -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_override("font", h.serif); b.add_theme_font_size_override("font_size", size); b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	for s in ["normal", "hover", "pressed", "disabled"]: var e := StyleBoxEmpty.new(); e.content_margin_left = 6; e.content_margin_right = 14; e.content_margin_top = 1; e.content_margin_bottom = 1 if small == "" else 30; b.add_theme_stylebox_override(s, e)
	b.add_theme_constant_override("outline_size", 11); b.add_theme_color_override("font_outline_color", Color(DEEP, 0.66)); b.add_theme_color_override("font_disabled_color", Color(SOFT, 0.45)); b.set_meta("line", true); tint(b, TAN)
	var s := h.sprite(b, "pip_now", Vector2.ZERO, 0.92); s.name = "Stone"; s.set_anchors_preset(Control.PRESET_TOP_LEFT); s.position = Vector2(-42, size * 0.70 - 13); s.modulate.a = 0.0
	if small != "": var l := words(b, small, 21, SOFT, h.light_); l.name = "Small"; l.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); l.offset_left = 8; l.offset_top = -33; b.custom_minimum_size.x = maxf(h.wide_of(small, 21) + 20.0, 0.0)
	b.mouse_entered.connect(func(): hover(b)); b.pressed.connect(func(): g.sfx.play("click", -9)); b.pressed.connect(act); par.add_child(b); return b
func tint(b: Button, c: Color) -> void: for k in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(k, c)
func point(b: Button) -> void:
	if b.disabled or b == lit: return
	lit = b; if fresh > 2 and not (Gamepad.on and g.pad and not g.pad.by_mouse): g.sfx.play("click", -20, 1.3)
## Only a mouse that was moved points at something: while the eye flies the lines pass below one that rests, and the keys lead.
var rests := Vector2.INF
func hover(b: Button) -> void: if get_viewport().get_mouse_position().distance_to(rests) > 1.5: rests = Vector2.INF; point(b)
func list(at_: Vector2, gap := 14) -> VBoxContainer: var c := h.col(box, gap); c.set_anchors_preset(Control.PRESET_CENTER_LEFT); c.grow_vertical = Control.GROW_DIRECTION_BOTH; c.offset_left = at_.x; c.offset_top = at_.y; c.offset_bottom = at_.y; return c
## At the lower left, small: the way back.
func way_back(t := "Back") -> Button: var b := entry(box, t, func(): h.resume(), 30); b.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE); b.grow_vertical = Control.GROW_DIRECTION_BEGIN; b.offset_left = 86; b.offset_top = -72; b.offset_bottom = -28; return b
func heading(t: String, small := "") -> void:
	dusk("top", 200, 0.30); var c := h.col(box, 0); c.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); c.offset_top = 34; h.centred(words(c, t, 58, TAN)); if small != "": h.centred(words(c, small, 23, SOFT, h.light_))

# ------------------------------------------------------------------ the title
func title() -> void:
	h.show_play(false); h.news = null
	if g.run or g.quiet: return          # a run begins at once (Game.go_on), a bot needs no title
	if not is_instance_valid(g.podium): g.podium = Stand.new(); g.add_child(g.podium); g.podium.setup(g, page if page else "title")
	Castle.dress(g.castle, 4)          # the title shows what his castle can become; the first day begins with the small one (Hud.begin)
	g.marshal.visible = false; g.podium.fly(page if page else "title"); paused = false
	if anew_: anew_ = false; h.begin.call_deferred(); return
	match page:
		"people": people()
		"levels": levels()
		_: home()
	Updater.at_title(h); h.tell_news()
## The runs that wait, the one last played first: [level, what is kept].
static func runs() -> Array:
	var o := []; var was := Run.level
	for l: String in ["", Roads3.LEVEL, Long.LEVEL]: Run.level = l; var k := Run.kept(); if k: o.append([l, k, FileAccess.get_modified_time(Run.file())])
	Run.level = was; o.sort_custom(func(a, b): return a[2] > b[2]); return o
static func level_name(l: String) -> String: return "Three Roads" if l == Roads3.LEVEL else "Fifty Nights" if l == Long.LEVEL else "A Growing Valley"
static func day_says(k: Dictionary) -> String: return "won, without end" if k.get("won", false) else "day %d" % (k.now.day + 1)
func go_on(l: String) -> void: g.anew({"load": true} if l == "" else {"load": true, "level": l})
func home() -> void:
	sheet("title"); var name_ := TextureRect.new(); name_.texture = Nine.pic("title_words"); name_.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; name_.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; name_.mouse_filter = Control.MOUSE_FILTER_IGNORE; box.add_child(name_); name_.name = "Name"
	name_.anchor_left = 0.17; name_.anchor_right = 0.83; name_.offset_top = 26; name_.offset_bottom = 26 + h.root.size.x * 0.66 * 210.0 / 1685.0
	var c := list(Vector2(124, 92), 10); var l := runs(); page = ""
	if l: var k: Dictionary = l[0][1]; h.main_b = entry(c, "Continue", go_on.bind(l[0][0]), 58, "%s, %s, %s" % [Commanders.ALL[k.get("commander", "marshal")].short, level_name(l[0][0]), day_says(k)])
	else: h.main_b = entry(c, "Begin", h.begin, 58, "The First Valley" if Run.older == 0 else "Save too old: day %d" % Run.older)
	entry(c, "New run", show_page.bind("people")); entry(c, "Settings", settings); entry(c, "Quit", func(): g.leave()); lit = h.main_b
	var low := h.col(box, 0); low.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); low.grow_vertical = Control.GROW_DIRECTION_BEGIN; low.offset_left = 130; low.offset_bottom = -22
	for t: String in [Records.words(), version()]: if t != "": words(low, t, 18, Color(SOFT, 0.85), h.light_)
## Of the installed game (deck/update.sh lays version.txt beside it); nothing in the editor.
static func version() -> String:
	var f := OS.get_executable_path().get_base_dir().path_join("version.txt"); return "Version " + FileAccess.get_file_as_string(f).strip_edges().get_slice("\n", 0).left(24) if not OS.has_feature("editor") and FileAccess.file_exists(f) else ""
func show_page(p: String) -> void: page = p; title()

# ------------------------------------------------------------------ a new run
## The eye has flown to the rock: whoever is lit is spoken of, a press and he leads.
func people() -> void:
	sheet("people"); dusk("low", 330, 0.80); heading("Who leads?"); about = h.col(box, 0); about.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); about.grow_vertical = Control.GROW_DIRECTION_BEGIN; about.offset_bottom = -20; about.alignment = BoxContainer.ALIGNMENT_END
	for id: String in Commanders.led():
		var b := Button.new(); b.name = "Lead_" + id; b.focus_mode = Control.FOCUS_NONE; for s in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
		b.mouse_entered.connect(func(): hover(b)); b.pressed.connect(choose.bind(id)); box.add_child(b); faces[id] = b; b.set_meta("who", id)
	h.first_b = faces.get(g.commander); lit = h.first_b; h.main_b = lit; seat(); way_back()
func choose(id: String) -> void:
	g.sfx.play("click", -9); page = "levels"
	if id != g.commander: g.lead(id)          # a new screen in his colours, which opens this page again
	else: g.salute(); title()
func seat() -> void:
	for id: String in faces:
		var b: Button = faces[id]; var p: Vector3 = Stand.spot(Stand.PLACE.get(id, 0)); var foot: Vector2 = g.cam.unproject_position(p); var head: Vector2 = g.cam.unproject_position(p + Vector3(0, 2.7, 0)); var tall := absf(foot.y - head.y); b.size = Vector2(tall * 0.62, tall * 1.04); b.position = Vector2(foot.x - b.size.x / 2, head.y)
## A small hexagon in one of his colours.
func hue(par: Node, c: Color) -> void:
	var p := h.space(par, 26, 28); p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var six := func(r: float) -> PackedVector2Array: return PackedVector2Array(range(6).map(func(i): return Vector2(13, 16) + Vector2.from_angle(PI / 6 + i * PI / 3) * r))
	p.draw.connect(func(): p.draw_colored_polygon(six.call(13.0), Color(DEEP, 0.8)); p.draw_colored_polygon(six.call(11.0), TAN); p.draw_colored_polygon(six.call(9.0), c))
func speak(id: String) -> void:
	for x in about.get_children(): x.queue_free()
	var who: Dictionary = Commanders.ALL[id]; var r := h.row(about, 14); r.alignment = BoxContainer.ALIGNMENT_CENTER; words(r, who.name, 50, TAN)
	for c: String in HUES.get(id, []): hue(r, Color(c))
	h.centred(words(about, who.say, 25, Color(who.color).lerp(Color.WHITE, 0.35), h.light_)); h.centred(words(about, PLAYS.get(id, ""), 23, SOFT, h.light_))
## Four pieces of land in the mist. Each keeps a run of its own; whoever begins anew there is asked once.
func levels() -> void:
	sheet("levels"); dusk("low", h.root.size.y * 0.5, 0.55); heading("Which valley?", "%s leads" % Commanders.ALL[g.commander].short); var kept := {"": Run.kept_of(""), Roads3.LEVEL: Run.kept_of(Roads3.LEVEL), Long.LEVEL: Run.kept_of(Long.LEVEL)}; var wide := minf(400.0, (h.root.size.x - 90.0) / 4.0)
	var r := h.row(box, 14); r.set_anchors_and_offsets_preset(Control.PRESET_CENTER); r.grow_horizontal = Control.GROW_DIRECTION_BOTH; r.grow_vertical = Control.GROW_DIRECTION_BOTH; r.offset_top = 48; r.offset_bottom = 48
	for q: Array in LEVELS:
		var c := h.col(r, 2); c.custom_minimum_size.x = wide; c.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; var b := Button.new(); b.text = q[1]; b.name = "Level_" + q[0]; b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(wide, wide * 0.70 + 84); b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		b.add_theme_font_override("font", h.serif); b.add_theme_font_size_override("font_size", 36 if wide > 380.0 else 31); b.add_theme_constant_override("outline_size", 10); b.add_theme_color_override("font_outline_color", Color(DEEP, 0.66)); for s in ["normal", "hover", "pressed", "disabled"]: var e := StyleBoxEmpty.new(); e.content_margin_top = wide * 0.70 - 6; e.content_margin_bottom = 34; b.add_theme_stylebox_override(s, e)
		var im := TextureRect.new(); im.name = "Land"; im.texture = Nine.pic("level_" + q[0]); im.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; im.mouse_filter = Control.MOUSE_FILTER_IGNORE; im.size = Vector2(wide, wide * 0.70); im.pivot_offset = im.size / 2; b.add_child(im); tint(b, TAN); b.set_meta("land", r.get_child_count())
		var l := h.centred(words(b, q[2] if q[0] != Long.LEVEL or Records.best_of(Long.LEVEL) <= 0 else "Best: " + Records.nights(Records.best_of(Long.LEVEL)), 22 if wide > 340.0 else 19, SOFT, h.light_)); l.name = "Small"; l.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); l.offset_top = -36
		b.mouse_entered.connect(func(): hover(b)); b.pressed.connect(func(): g.sfx.play("click", -9)); c.add_child(b); var lvl: String = Roads3.LEVEL if q[0] == "roads3" else Long.LEVEL if q[0] == Long.LEVEL else ""; var k: Dictionary = kept[lvl] if q[0] != "first" else {}
		if q[0] == "first": b.pressed.connect(h.begin)
		else: b.pressed.connect(anew.bind(b, lvl, k))
		if k:          # his colours fly over a land that is being held
			for x: String in ["flag_pole", "flag_cloth"]: var fl := h.sprite(im, x, im.size * (Vector2(0.27, 0.42) if q[0] == "grow" else Vector2(0.40, 0.40)) - Vector2(16, 102) * 0.65, 1.3); fl.modulate = Color(HUES.get(k.get("commander", "marshal"), ["3f74e0"])[-1]).lightened(0.18) if x == "flag_cloth" else Color.WHITE
		if k: var o := entry(c, "Continue, " + day_says(k), go_on.bind(lvl), 28); o.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		if q[0] == ("grow" if Records.best() > 0 or kept[""] or kept[Roads3.LEVEL] or kept[Long.LEVEL] else "first"): h.main_b = b
	lit = h.main_b; way_back()
func anew(b: Button, lvl: String, k: Dictionary) -> void:
	var l: Label = b.get_node("Small")
	if k and not b.has_meta("sure"): b.set_meta("sure", true); l.text = "Give it up?" if k.get("won", false) else "Give up day %d?" % (k.now.day + 1); l.add_theme_color_override("font_color", Color("ffb09a")); h.pop(l, 1.15); return
	g.anew({"seed": Run.next_seed()} if lvl == "" else {"seed": Run.new_seed(lvl), "level": lvl})

# ------------------------------------------------------------------ the pause
func pause() -> void:
	sheet("pause"); paused = true; dusk("left", 860, 0.93, Hud.NAVY); h.halt(); var c := list(Vector2(124, 6), 8); words(c, "Paused", 64, TAN); words(c, "%s %s, %s" % ["Night" if g.state in [g.DUSK, g.NIGHT] else "Day", h.day_of(), level_name(Run.level) if g.run else "The First Valley"], 22, SOFT, h.light_); h.space(c, 0, 6); h.line_of_gold(c, 330); h.space(c, 0, 8)
	h.main_b = entry(c, "Keep choosing" if g.state == g.LAND else "Keep playing", h.resume, 42); lit = h.main_b; entry(c, "Settings", settings, 42)
	if g.run:          # by day a run can wait; whoever leaves in a night fights it again (Run.keep)
		var night: bool = g.state in [g.DUSK, g.NIGHT]; if g.run.long and (g.may_again() or not night) and g.state != g.LAND: entry(c, "Try this day again" if not night else "Try this day again (once a chapter)", g.day_again if night else h.try_again, 42)
		var off := entry(c, "Leave (night restarts)" if night else "Save and leave", func(): pass, 42); off.pressed.connect(func(): if h.safe(off): g.anew())
		var end := entry(c, "Quit (night restarts)" if night else "Save and quit", func(): pass, 42); end.pressed.connect(func(): if h.safe(end): g.leave()); var up := entry(c, "Give up this valley", func(): pass, 42); up.pressed.connect(func(): h.give_up(up)); return
	entry(c, "Try this day again", h.try_again, 42).disabled = g.state == g.DAWN
	entry(c, "Start over", func(): h.close(); get_tree().reload_current_scene(), 42); entry(c, "Quit", func(): g.leave(), 42)

# ------------------------------------------------------------------ the end
## Beside the figures of the painting, whose right third is left empty for it: what happened, three numbers, the three towers that did most, the record, and where to go from here. facts, top: [picture, size, shift, number, room, word].
func over(won: bool, words_: String, facts: Array, top: Array, ways: Array) -> void:
	sheet("over"); dusk("right", 900, 0.90, Color("141a3c") if won else Color("240c16")); var pale := SOFT if won else Color("ecc4b8"); var c := h.col(box, 2); c.set_anchors_preset(Control.PRESET_CENTER_RIGHT); c.grow_vertical = Control.GROW_DIRECTION_BOTH; c.offset_left = -500; c.offset_right = -40; c.offset_top = 0; c.offset_bottom = 0
	words(c, "The valley holds!" if won else "The castle has fallen", 50, Color("ffd777") if won else Color("ffd0bd")); var l := words(c, words_, 22, pale, h.light_); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; h.space(c, 0, 6); h.line_of_gold(c, 420); h.space(c, 0, 8)
	three(c, facts, pale); h.space(c, 0, 6); if top: words(c, "Best tower" if top.size() == 1 else "Best towers", 19, pale, h.light_); three(c, top, pale)
	if g.run and Records.best() > 0: words(c, ("New record: " if Records.fell else "Best: ") + Records.nights(Records.best()), 23 if Records.fell else 19, Color("ffd267") if Records.fell else pale, h.serif if Records.fell else h.light_)
	h.space(c, 0, 12)
	for w: Array in ways: var b := entry(c, w[0], w[1], 46 if w == ways[0] else 36); if w == ways[0]: h.main_b = b; lit = b
## Side by side: a picture and its number, and below it in small letters what it is.
func three(c: Control, l: Array, pale: Color) -> void:
	var r := h.row(c, 26)
	for k: Array in l:
		var u := h.col(r, 0); u.set_meta("fact", k[5]); var q := h.row(u, 6); var room := h.space(q, k[4] * 0.8, 48); var i := h.sprite(room, k[0], Vector2.ZERO, k[1] * 0.8); i.position = (room.custom_minimum_size - i.size) / 2 + k[2] * 0.8; words(q, k[3], 34, TAN); words(u, k[5], 19, pale, h.light_)

# ------------------------------------------------------------------ the settings
## One narrow panel of stone, the same from the title and from the pause; beside it the valley goes on (or stands still).
func settings() -> void:
	var from := lit.text if is_instance_valid(lit) and at in ["title", "pause"] else ""; sheet("settings"); if paused: h.halt(); dusk("left", 860, 0.60, Hud.NAVY)
	if from == "": h.window.modulate.a = 1.0
	var p := h.panel(box, Nine.make("panel", [40, 24, 40, 32])); p.name = "Panel"; p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT); p.grow_vertical = Control.GROW_DIRECTION_BOTH; p.offset_left = 56; p.custom_minimum_size.x = 560; var c := h.col(p, 4)
	h.centred(h.text(c, "Settings", 42, Hud.PALE, h.serif)); h.golden(h.space(c, 0, 14), 1.3)
	part(c, "Sound"); for b: String in Sfx.steps: h.first_b = pips(c, b) if b == "Music" else h.first_b if pips(c, b) else null
	pick(c, "Theme", func(): return Sfx.THEMES[Sfx.theme][0], func(by: int): var l := Sfx.THEMES.keys(); g.sfx.set_theme(l[posmod(l.find(Sfx.theme) + by, l.size())]); g.sfx.keep())
	part(c, "Picture"); if Screen.asks(): pick(c, "Full screen", func(): return "on" if Screen.full else "off", func(_by: int): Screen.fill(not Screen.full); g.keep_view())
	pick(c, "Screen shake", func(): return "on" if Screen.shakes else "off", func(_by: int): Screen.shakes = not Screen.shakes; g.keep_view(); if Screen.shakes and not paused: g.fx.shake = 0.12)
	pick(c, "Path arrows", func(): return "on" if Ways.arrows else "off", func(_by: int): Ways.arrows = not Ways.arrows; g.keep_view(); h.show_roads())
	part(c, "Controls"); if Gamepad.signs(): pick(c, "Rumble", func(): return "on" if Gamepad.shakes else "off", func(_by: int): Gamepad.shakes = not Gamepad.shakes; g.keep_view(); if g.pad: g.pad.shake(0.4, 0.3, 0.15))
	bar(c, h.by("Keys and mouse", "Buttons")).pressed.connect(func(): again = true; h.help()); h.space(c, 0, 4)
	h.main_b = h.wide(h.button(c, "Back", 24, "slim")); h.main_b.mouse_entered.connect(func(): hover(h.main_b)); h.main_b.pressed.connect(h.resume); lit = h.first_b; refresh(); if from != "": h.slide(p, Vector2(-640, 0), 0.0, 0.40)
func part(c: Node, t: String) -> void: h.space(c, 0, 2); h.text(c, t, 19, Hud.GOLD); h.line_of_gold(c, 480)
func bar(c: Node, t: String) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_override("font", h.serif); b.add_theme_font_size_override("font_size", 25); b.custom_minimum_size = Vector2(480, 45)
	for s in ["normal", "hover", "pressed", "disabled"]: var e := StyleBoxFlat.new(); e.bg_color = Color(1, 1, 1, 0.0); e.set_corner_radius_all(7); e.corner_detail = 1; e.content_margin_left = 14; e.content_margin_right = 14; b.add_theme_stylebox_override(s, e)
	b.set_meta("bar", true); tint(b, Hud.PALE); b.mouse_entered.connect(func(): hover(b)); c.add_child(b); return b
## turn: one step to the left or the right; says: the whole in words, "Music: 3".
func pick(c: Node, t: String, says: Callable, turn_: Callable) -> Button:
	var b := bar(c, t); var r := h.row(b, 10); r.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE); r.grow_horizontal = Control.GROW_DIRECTION_BEGIN; r.offset_right = -12; r.alignment = BoxContainer.ALIGNMENT_END
	for by: int in [-1, 0, 1]:
		if by == 0: var l := h.centred(h.text(r, "", 22, Hud.GOLD)); l.name = "Value"; l.custom_minimum_size.x = 150; l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; continue
		var k := h.pic(r, "chevron", 22); k.size_flags_vertical = Control.SIZE_SHRINK_CENTER; k.pivot_offset = Vector2(11, 11); k.offset_transform_enabled = true; k.offset_transform_rotation = PI / 2 if by < 0 else -PI / 2; k.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var go := func(by: int) -> void: turn_.call(by); g.sfx.play("click", -9); refresh()
	b.set_meta("turn", go); b.set_meta("says", says); b.pressed.connect(func(): go.call(-1 if pointing(b) and b.get_local_mouse_position().x > b.size.x - 225 and b.get_local_mouse_position().x < b.size.x - 170 else 1)); return b
## Four stones: how loud. Off is none of them.
func pips(c: Node, name_: String) -> Button:
	var b := bar(c, "Music" if name_ == "Music" else "Effects"); var r := h.row(b, 7); r.name = "Pips"; r.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE); r.grow_horizontal = Control.GROW_DIRECTION_BEGIN; r.offset_right = -12; r.alignment = BoxContainer.ALIGNMENT_END
	var l := h.text(r, "off", 20, Hud.DIM); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; l.custom_minimum_size.x = 44; var most := Sfx.STEPS.size() - 1
	for i in most: var q := h.pic(r, "pip_now", 32); q.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var set_ := func(k: int) -> void: g.sfx.set_step(name_, k); g.sfx.keep(); g.sfx.play("click", -6); refresh()
	b.set_meta("turn", func(by: int): set_.call(clampi(Sfx.steps[name_] + by, 0, most))); b.set_meta("says", func(): return str(Sfx.steps[name_]) if Sfx.steps[name_] else "off"); b.set_meta("bus", name_)
	b.pressed.connect(func():
		var x := b.size.x - 12 - b.get_local_mouse_position().x; var k := most - int(x / 39.0)          # on a stone: so loud; elsewhere, or with keys and pad: one step on, and round again
		if pointing(b) and x > 0 and x < 39.0 * most: set_.call(k - 1 if k == Sfx.steps[name_] and k == 1 else k)
		else: set_.call((Sfx.steps[name_] + 1) % (most + 1)))
	return b
func rows() -> Array: return h.window.find_children("*", "Button", true, false).filter(func(b): return b.has_meta("bar")) if on() and at == "settings" else []
func refresh() -> void:
	for b: Button in rows():
		if b.has_meta("bus"): var n: int = Sfx.steps[b.get_meta("bus")]; var r: Array = b.get_node("Pips").get_children(); r[0].text = "off" if n == 0 else ""; for i in range(1, r.size()): r[i].texture = Nine.pic("pip_now" if i <= n else "pip_later")
		elif b.has_meta("says"): (b.find_child("Value", true, false) as Label).text = b.get_meta("says").call()
## A line of the settings in words, for the checks: "Music: 3".
static func says(b: Button) -> String: return b.text + (": " + str(b.get_meta("says").call()) if b.has_meta("says") else "")

# ------------------------------------------------------------------ the hands
## Left and right on a line of the settings change it. True: it was one.
func turn(b: Button, s: Vector2) -> bool:
	if s.x == 0.0 or not is_instance_valid(b) or not b.has_meta("turn"): return false
	b.get_meta("turn").call(int(signf(s.x))); return true
func key(k: int) -> void:
	var way: Vector2 = {KEY_UP: Vector2.UP, KEY_W: Vector2.UP, KEY_DOWN: Vector2.DOWN, KEY_S: Vector2.DOWN, KEY_TAB: Vector2.DOWN, KEY_LEFT: Vector2.LEFT, KEY_A: Vector2.LEFT, KEY_RIGHT: Vector2.RIGHT, KEY_D: Vector2.RIGHT}.get(k, Vector2.ZERO)
	rests = get_viewport().get_mouse_position()
	if k == KEY_ESCAPE: h.resume()
	elif now() == null: return
	elif way != Vector2.ZERO and g.pad: g.pad.lit = lit; g.pad.step(way); lit = g.pad.lit
	elif (k in [KEY_ENTER, KEY_KP_ENTER] or k == KEY_SPACE and at != "over") and not lit.disabled: by_key = true; lit.pressed.emit(); by_key = false
## Esc, B: one page back. False: nothing to go back to, whoever asked closes the window.
func back() -> bool:
	if not on():
		if h.helping and again: again = false; h.close(); settings(); return true
		at = ""; return false
	match at:
		"settings":
			if paused: pause()
			else: page = ""; title()
			for b: Button in h.window.find_children("*", "Button", true, false): if b.text == "Settings": lit = b; h.first_b = b
		"levels": show_page("people")
		"people": show_page("")
		"title", "over": pass          # an end has to be answered
		_: at = ""; return false
	return true
func _process(dt: float) -> void:
	if not on(): return
	fresh += 1; var real := minf(dt / maxf(Engine.time_scale, 0.0001), 0.1); var b := now(); var k := 1.0 if h.still else 1.0 - exp(-real * 14.0)
	if at == "people":
		seat(); if b != told and b and b.has_meta("who"): told = b; speak(b.get_meta("who")); if is_instance_valid(g.podium): g.podium.choose(b.get_meta("who"))
	for q: Button in h.window.find_children("*", "Button", true, false):
		var want := float(q == b and not q.disabled); var n: float = q.get_meta("glow", 0.0); if n == want and not q.has_meta("land"): continue
		n = lerpf(n, want, k); if absf(n - want) < 0.01: n = want
		q.set_meta("glow", n)
		if q.has_meta("line"): tint(q, TAN.lerp(Color("ffd267"), n)); q.offset_transform_enabled = true; q.offset_transform_position = Vector2(10.0 * n, 0); q.get_node("Stone").modulate.a = n
		elif q.has_meta("land"): tint(q, TAN.lerp(Color("ffd267"), n)); var im: TextureRect = q.get_node("Land"); im.scale = Vector2.ONE * (1.0 + 0.06 * n); im.position.y = -6.0 * n + (0.0 if h.still else sin(g.light.clock * 0.8 + q.get_meta("land") * 2.0) * 5.0); im.modulate = Color(0.93, 0.92, 0.95).lerp(Color.WHITE, n)
		elif q.has_meta("bar"): for s in ["normal", "hover", "pressed"]: var e: StyleBoxFlat = q.get_theme_stylebox(s); e.bg_color = Color(0.36, 0.52, 0.95, 0.30 * n); e.border_color = Color(Hud.GOLD, n); e.border_width_left = 4
		elif not q.has_meta("who"): q.self_modulate = Color.WHITE.lerp(Color(1.25, 1.2, 1.05), n)
