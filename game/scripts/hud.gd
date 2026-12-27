class_name Hud
extends CanvasLayer
## Everything on screen that is not the world: pieces of the valley standing on white and gold marble sills, calm navy behind every word.
## The pictures come from art/ui.py, the frames are drawn by nine.gd. All sizes are in the 1600x900 layout; root.size is at least that.
const PALE := Color("f6eed8"); const DIM := Color("aebbdc"); const GOLD := Color("ffd169"); const BAD := Color("ff8672"); const INK := Color("35200a"); const NAVY := Color("0a1024")
## Five sizes of type: 18 words, 20 numbers, 24 buttons, 28 names of things, 40 windows. (Round and big announcements stand above them.)
const KIND := {"gold": Color("ffd169"), "wood": Color("eab27a"), "stone": Color("dde1ec"), "mana": Color("86cbff"), "silver": Color("dfe3f4"), "worker": PALE}
const SUN := Color(1.0, 0.78, 0.30)
const BIG := [22, 24]            ## the numbers on the line, on the desk and on a small screen; from a thousand on 20
const HANG := 0.86               ## how large the cloth in its middle is
const ORB := 54.0                ## sun and moon at its left end: larger than the line is high
const BESIDE := 24.0             ## so much further to the right the words begin
var orb: Moon.Sign
const NOTE := 32.0               ## how high the sign under the faces is
const ROMAN := ["", "I", "II", "III", "IV"]
const Shelf := preload("res://scripts/shelf.gd")
const TowerList := preload("res://scripts/towerlist.gd")
const Front := preload("res://scripts/front.gd")
const Tally := preload("res://scripts/tally.gd")
const TopLine := preload("res://scripts/top_line.gd")
var tally: Tally                 ## which tower has done how much tonight, at the left edge
var front: Node                  ## the screens round the game (front.gd)
var g: Node3D
var root := Control.new()
var serif: Font
var bold: Font
static var LINE := 43.0          ## how high the line along the top is (setup)
var top: Control                 ## that line: the castle and its stores at the left, the night in the middle, who comes at the right
var stores: Control              ## its left part with the orders under it
var lead: HBoxContainer
var orders: PanelContainer       ## what the castle can be told: one strip, no frame round each
var purse: Control               ## grave silver
var nums := {}
var worker_num: Label
var hire_b: Button
var trade_b: Button
var tree_b: Button               ## the commander's skills (skill_tree.gd)
var says: PanelContainer          ## what tonight will be like and the wager: opens from the small sign under the faces (note_b)
var says_box: VBoxContainer
var bets: VBoxContainer          ## the wager's place in it
var note_b: Button               ## that sign: the one line that matters most, all day long
var note_l: Label
var note_row: HBoxContainer
var note_face: Control
var note_key: Control            ## O, while a wager lies there
var note_pin := false            ## a click keeps it open
var note_shut := false           ## and a second one closes it, though the pointer is still there
var note_t := 0.0                ## so long yet it stays open
var scouts := Scouts.new()       ## signs at the edge for enemies out of sight
var shown := {}
var had := {}
var banner: Control
var banner_pic: PanelContainer
var banner_title: Label
var banner_sub: Label
var wave_bar: ProgressBar
var wave_ends := []
var pips := []
var hp_bar: ProgressBar
var hp_num: Label
var hp_medal: Control
var tonight: PanelContainer
var tonight_row: HBoxContainer
var faces := {}                  ## enemy -> its face, number, tick and road arrows at the top right
var left_at := -1
var deck: Control
var cards := {}                  ## all twelve towers, the works and the land tools; c.on = it is shown now (towers: only those of one tier)
var tier := 1                    ## the tier whose towers the bar shows (Data.TIERS)
var page := 0                    ## and which page of it (Shelf.pages): his own towers, the shared ones
var leaves := []                 ## the plates that choose the page: one above the other, as many as the tier has
var leaf_key: TextureRect        ## the key that turns it
var hue_line: Control            ## a thin line above the names: in his own colour over his own towers, pale over the shared ones
var list_b: Button               ## the name of the tier, with a small sheet of hexagons beside it: all towers (towerlist.gd)
var tier_t := 0.0                ## so long yet the hint says what opens the tier he has just looked at
var tabs := []                   ## the four little hexagons that choose it
var tier_name: Label
var rank_b: Button               ## raises the castle
var rank_words: Label
var rank_in: HBoxContainer
var rank_row: HBoxContainer
var glyphs := []                 ## every picture of a tower's ground on the screen: [Glyph, how far its tower is turned, -1 = as the hand turns it]
var glyph_turn := -1
var horn: Button
var horn_pic: TextureRect
var horn_glow: Control
var speed_b: Button
var speed_num: Label
var speed_arrows := []
var light_: Font                 ## the thinner cut for running words
var home := []                   ## where the camera stood at the title: the map says it, not the interface
var size_was := Vector2.ZERO
var tip: PanelContainer
var tip_box: VBoxContainer
var tip_tail: TextureRect
var info: PanelContainer
var info_box: VBoxContainer
var hint: Label
var hint_bg: PanelContainer
var big: Label
var big_sub: Label
var big_low: Label               ## a second line under it: what the night cost
var band: Control                ## the cloth that carries an announcement: blue by day, dark red by night
var band_age := 0.0
var main_b: Button               ## the golden button of the open window: Enter presses it
var shade: ColorRect
var veil: TextureRect             ## a soft shadow round an open window, so the valley behind it stays in full colour
var aside := false               ## the upper panels have slid away: the sky is on show
var banner_is := ""
var hurt_rect: TextureRect
var window: PanelContainer
var painting: TextureRect       ## the end of a match, painted: it lies over the valley and under the end card
var portrait: Control
var tip_for := ""
var nudge_t := 0.0
var nudge_at := []               ## what was in the hand and under it when a warning came up
var nudge_age := 0.0
var rest := 0.0                  ## how long the pointer has been still on one hexagon
var rest_at := Vector2i(-999, -999)
var framed := []                 ## frames and pictures that go blue at night (never the words)
var dark := -1.0
var clock := 0.0
var still := false               ## true pictures: every movement jumps to its end
var took_at := -9999
var low := false                 ## the little models on the cards have gone down behind their sills
var hint_card := ""              ## a refusal belongs to this card and stands above it
var fresh := {}                  ## every building that stands, to notice the one just placed
var info_at := Vector2i(-999, -999)  ## whose panel is open: it keeps its place while that stays so
var info_top := 0.0
var info_wait := 0.0             ## after a click in the panel its buttons sleep for a moment: a double click must never take the tower down
var ask_t := 0.0                 ## seconds left to say it again: "Really take down?"
var down_b: Button
var dealt_num: Label             ## the number in the open panel that grows while its tower fights
var card_shader: Shader = load("res://shaders/card.gdshader")
static var small := false        ## a small screen, above all the Deck's (7 inch, 1280x800): everything a tenth larger, small words larger still, the portrait makes room (setup, px)
var key_signs := []              ## every key on the screen: [its plate, its letter, which key, by night?]; with a pad in the hand its button is drawn there instead (gamepad.gd)
var pad_only: Array = []         ## what is only there for the pad
var horn_signs: Array = []       ## those on the horn
var spoken := []                 ## words that stay on the screen and name a key: [label, what it says]
var first_b: Button              ## where the pad begins in the open window, if not on the golden button
var helping := false             ## the help lies open
var is_pad := false

# ---------------------------------------------------------------- small makers
func panel(par: Node, st: StyleBox) -> PanelContainer:
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", st); par.add_child(p); return p
static func px(n: int) -> int: return n if not small or n >= 20 else n + 2          ## a size of type on this screen
## What is on the screen says its keys; the pad in the hand says its buttons.
func sign_on(k: Control, l: Label, key: String, night := false) -> void: key_signs.append([k, l, key, night]); dress_sign(key_signs[-1])
func dress_sign(q: Array) -> void:
	var on := Gamepad.signs(); var w := Gamepad.letter(q[2], q[3]); q[1].visible = not on; q[0].self_modulate.a = 0.0 if on else 1.0; var s: Control = q[0].get_node_or_null("Pad")
	if s: s.visible = on
	elif on and w != "": s = Gamepad.Sign.of(w, bold); s.name = "Pad"; q[0].add_child(s); s.set_anchors_preset(Control.PRESET_CENTER); s.offset_left = -s.custom_minimum_size.x / 2; s.offset_right = s.custom_minimum_size.x / 2; s.offset_top = -15; s.offset_bottom = 15
func new_signs() -> void:
	if is_pad == Gamepad.signs(): return
	is_pad = Gamepad.signs(); key_signs = key_signs.filter(func(q): return is_instance_valid(q[0]) and not q[0].is_queued_for_deletion()); for q in key_signs: dress_sign(q)
	pad_only = pad_only.filter(func(c): return is_instance_valid(c)); for c in pad_only: c.visible = is_pad
	spoken = spoken.filter(func(q): return is_instance_valid(q[0])); for q in spoken: q[0].text = q[1].call()
	unsay(); if g.state != g.TITLE: inspect(); g.refresh_marks()
	horn_tag()          # it makes room for the pad's own signs
## The sign of a button that is only there for the pad.
func pad_sign(par: Control, w: String, at: Vector2) -> Control: var s := Gamepad.Sign.of(w, bold); par.add_child(s); s.position = at; s.visible = Gamepad.signs(); pad_only.append(s); return s
func by(key: String, on_pad: String) -> String: return on_pad if Gamepad.signs() else key
func key_k() -> String: return by("Key: K", "Button: X")
## Where the hand points: the mouse, or the pad's pointer.
func at_hand() -> Vector2: return g.pad.pos if g.pad and Gamepad.on and not g.pad.by_mouse else root.get_local_mouse_position()
func text(par: Node, t: String, size := 20, c := PALE, f: Font = null) -> Label:
	size = px(size); var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", c); l.add_theme_font_override("font", f if f else bold); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_color_override("font_shadow_color", Color(0.02, 0.03, 0.09, 0.45)); l.add_theme_constant_override("shadow_offset_x", 0); l.add_theme_constant_override("shadow_offset_y", 2 if size < 40 else 3); par.add_child(l); return l
func wide_of(t: String, size: int, f: Font = null) -> float: return (f if f else bold).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px(size)).x
func centred(l: Label) -> Label: l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; return l
func pic(par: Node, n: String, px: float) -> TextureRect:
	## a small square picture: from assets/ui if it is there, else one of the game's icons
	var t := TextureRect.new(); var u := Nine.pic(n); t.texture = u if u else Models.icon(n); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.custom_minimum_size = Vector2(px, px); t.size_flags_vertical = Control.SIZE_SHRINK_CENTER; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(t); return t
func coin(par: Node, k: String, px: float) -> TextureRect:
	## coin, log, stone, crystal or worker: px high and only as wide as the thing itself, so signs and words share one left edge
	var t := pic(par, "mini_" + k, px); t.custom_minimum_size.x = roundf(px * t.texture.get_width() / t.texture.get_height()); return t
func sprite(par: Node, n: String, at: Vector2, k := 1.0) -> TextureRect:
	## a picture at its own size (times k), its top left corner at `at`
	var t := TextureRect.new(); t.texture = Nine.pic(n); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(t); t.position = at; t.size = (t.texture.get_size() if t.texture else Vector2.ONE) / 2 * k; return t
func row(par: Node, gap := 8) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", gap); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(h); return h
func col(par: Node, gap := 4) -> VBoxContainer:
	var h := VBoxContainer.new(); h.add_theme_constant_override("separation", gap); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(h); return h
func space(par: Node, w: float, h: float) -> Control: var c := Control.new(); c.custom_minimum_size = Vector2(w, h); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(c); return c
func button(par: Node, t: String, size := 24, kind := "gold") -> Button:
	## gold = the one main button of a window, in marble; blue = marble too; slim = all the others, enamel in a gold wire
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_override("font", serif); b.add_theme_font_size_override("font_size", px(size)); b.custom_minimum_size.y = 46 if kind == "slim" else size * 1.1 + 40
	for s in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(s, Nine.make("slim_" + s if kind == "slim" else "button_%s_%s" % [kind, s], [30, 4 if s == "pressed" else 1, 30, 1 if s == "pressed" else 4] if kind == "slim" else [34, 5 if s == "pressed" else 2, 34, 3 if s == "pressed" else 6]))
	for k in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(k, INK if kind == "gold" else PALE)
	b.add_theme_color_override("font_disabled_color", Color("c9cfde")); b.pressed.connect(func(): g.sfx.play("click", -9)); par.add_child(b); return b
func fix(c: Control, a: Control.LayoutPreset, off: Vector2) -> void:
	c.set_anchors_and_offsets_preset(a, Control.PRESET_MODE_MINSIZE); c.grow_horizontal = [Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BOTH, Control.GROW_DIRECTION_BEGIN][int(c.anchor_left * 2)]; c.grow_vertical = [Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BOTH, Control.GROW_DIRECTION_BEGIN][int(c.anchor_top * 2)]
	c.offset_left = off.x; c.offset_right = off.x; c.offset_top = off.y; c.offset_bottom = off.y
func bar(par: Node, fill: String, w: float) -> ProgressBar:
	var b := ProgressBar.new(); b.show_percentage = false; b.custom_minimum_size = Vector2(w, 28); b.size = b.custom_minimum_size; b.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.step = 0.01; par.add_child(b)
	b.add_theme_stylebox_override("background", Nine.make("bar")); paint_bar(b, fill); framed.append(b); return b
func paint_bar(b: ProgressBar, fill: String) -> void: var s := Nine.make("fill_" + fill); s.inset = Vector2(8, 6.5) * b.custom_minimum_size.y / 28.0; b.add_theme_stylebox_override("fill", s)
func strip(par: Node, stops: Array, h := 1) -> TextureRect:
	## a ribbon of colour that changes from left to right: [[place 0..1, colour], ...]
	var t := TextureRect.new(); var gt := GradientTexture2D.new(); gt.width = 256; gt.height = 1; var gr := Gradient.new(); gr.offsets = stops.map(func(q): return q[0]); gr.colors = stops.map(func(q): return q[1]); gt.gradient = gr; t.texture = gt; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size.y = h; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(t); return t
func field(par: Node, gap := 1) -> VBoxContainer:
	## a calm, slightly darker field with cut corners: numbers that belong together
	var b := StyleBoxFlat.new(); b.bg_color = Color(0.02, 0.035, 0.09, 0.62); b.set_corner_radius_all(7); b.corner_detail = 1; b.border_color = Color(0.45, 0.55, 0.85, 0.16); b.set_border_width_all(1); b.content_margin_left = 10; b.content_margin_right = 10; b.content_margin_top = 4; b.content_margin_bottom = 5
	var q := panel(par, b); q.mouse_filter = Control.MOUSE_FILTER_IGNORE; return col(q, gap)
func key_on(b: Button, t: String, dark := false) -> void:
	## a small key at the left end of a button, as on the cards
	var wide_ := t.length() > 1; var k := sprite(b, "key2" if wide_ else "key", Vector2.ZERO, 0.92); k.set_anchors_preset(Control.PRESET_CENTER_LEFT); k.offset_left = 9 if not dark else 20; k.offset_right = k.offset_left + k.texture.get_width() * 0.46; k.offset_top = -k.texture.get_height() * 0.23 - (1 if not dark else 2); k.offset_bottom = k.offset_top + k.texture.get_height() * 0.46
	var l := centred(text(k, t, 18)); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.offset_top = 3; l.add_theme_constant_override("shadow_offset_y", 1); sign_on(k, l, t)
	if wide_: for s in ["normal", "hover", "pressed", "disabled"]: b.get_theme_stylebox(s).content_margin_left = 66; b.get_theme_stylebox(s).content_margin_right = 12
## The calm dark plate with cut corners and a thin golden rim that lies on the land without a frame of stone. m = how far what is in it keeps from the rim.
static func sheet(m: Array, rim := 0.35) -> StyleBoxFlat:
	var b := StyleBoxFlat.new(); b.bg_color = Color(NAVY, 0.80); b.set_corner_radius_all(9); b.corner_detail = 1; b.border_color = Color(GOLD, rim); b.set_border_width_all(1 if rim < 0.9 else 2); b.content_margin_left = m[0]; b.content_margin_top = m[1]; b.content_margin_right = m[2]; b.content_margin_bottom = m[3]; return b
## An order on the strip under the line: its key and its word. It has no frame of its own and lights up under the hand.
func order(par: Node, t: String, key: String, right := 10.0) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_override("font", serif); b.add_theme_font_size_override("font_size", px(18)); b.custom_minimum_size.y = 34; par.add_child(b)
	for s in ["normal", "hover", "pressed", "disabled"]: var e := StyleBoxFlat.new(); e.bg_color = Color("2c478f") if s == "hover" else Color("223a85") if s == "pressed" else Color(0, 0, 0, 0); e.set_corner_radius_all(6); e.corner_detail = 1; e.content_margin_left = 36; e.content_margin_right = right; e.content_margin_bottom = 1; b.add_theme_stylebox_override(s, e)
	for k in ["font_color", "font_hover_color", "font_pressed_color"]: b.add_theme_color_override(k, PALE)
	b.add_theme_color_override("font_disabled_color", Color("98a2c0")); b.pressed.connect(func(): g.sfx.play("click", -9))
	var k := sprite(b, "key", Vector2(1, 1), 0.82); var l := centred(text(k, key, 16)); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.offset_top = 3; sign_on(k, l, key); return b
func helps(c: Control, id: String) -> void: c.mouse_filter = Control.MOUSE_FILTER_STOP; c.mouse_entered.connect(say.bind(id, c)); c.mouse_exited.connect(unsay)
func tw() -> Tween:
	## the interface moves at its own pace, whatever the speed of the night
	var t := create_tween(); t.set_ignore_time_scale(true); if still: t.set_speed_scale(1000.0)
	return t
func pop(c: Control, k := 1.25) -> void:
	c.offset_transform_enabled = true; c.offset_transform_scale = Vector2.ONE * k; tw().tween_property(c, "offset_transform_scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
func slide(c: Control, from: Vector2, wait := 0.0, time := 0.45) -> void:
	c.offset_transform_enabled = true; c.offset_transform_position = from; var t := tw(); if wait > 0: t.tween_interval(wait)
	t.tween_property(c, "offset_transform_position", Vector2.ZERO, time).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
func appear(c: Control, from := Vector2(0, 14), time := 0.18) -> void:
	c.offset_transform_enabled = true; c.offset_transform_position = from; c.modulate.a = 0; var t := tw().set_parallel(); t.tween_property(c, "offset_transform_position", Vector2.ZERO, time).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT); t.tween_property(c, "modulate:a", 1.0, time * 0.7)

func setup(game: Node3D) -> void:
	g = game; for a in OS.get_cmdline_user_args(): if a.begins_with("--shot"): still = true
	var win := get_window(); small = Gamepad.deck() or win.size.x > 640 and win.size.x < 1400 or "--small" in OS.get_cmdline_user_args(); win.content_scale_factor = 1.1 if small else 1.0; is_pad = Gamepad.signs()
	var f := FontVariation.new(); f.base_font = load("res://assets/fonts/Alegreya.ttf"); var ts := TextServerManager.get_primary_interface(); f.variation_opentype = {ts.name_to_tag("wght"): 800}; f.opentype_features = {ts.name_to_tag("lnum"): 1}; f.set_spacing(TextServer.SPACING_SPACE, 3); serif = f; bold = load("res://assets/fonts/FiraSans-Bold.ttf"); var th := FontVariation.new(); th.base_font = bold; th.variation_embolden = -0.32; light_ = th; home = [g.want, g.want_zoom]
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; add_child(root)
	hurt_rect = TextureRect.new(); var gt := GradientTexture2D.new(); gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.05, 1.05); var gr := Gradient.new(); gr.offsets = [0.55, 1.0]; gr.colors = [Color(0.9, 0.05, 0.02, 0), Color(0.9, 0.05, 0.02, 0.85)]; gt.gradient = gr; hurt_rect.texture = gt; hurt_rect.set_anchors_preset(Control.PRESET_FULL_RECT); hurt_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; hurt_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE; hurt_rect.modulate.a = 0; root.add_child(hurt_rect)
	# --- the line along the top. At the left the castle, its health, its stores and workers
	LINE = 44.0 if small else 43.0; MODEL = 0.75 if small else 0.80; FORT = Vector2(60, 80) if small else Vector2(66, 88); ROOM = 535.0 if small else 490.0; NUM = 20 if small else 18; PIECE = 21.0 if small else 18.0; top = TopLine.new(); root.add_child(top); top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); top.offset_bottom = LINE; framed.append(top)
	stores = space(root, 560, LINE); fix(stores, Control.PRESET_TOP_LEFT, Vector2.ZERO); lead = row(stores, 5); lead.position = Vector2(5, 0); lead.size.y = LINE - 8; lead.minimum_size_changed.connect(func(): seat_line.call_deferred())
	var fort := space(lead, FORT.x - 2, LINE); fort_pic = sprite(fort, castle_pic(), Vector2.ZERO); stand_fort(); framed.append(fort_pic); helps(fort, "castle")
	hp_bar = bar(lead, "life", 84 if small else 108); hp_bar.custom_minimum_size.y = 22; hp_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; paint_bar(hp_bar, "life"); hp_bar.max_value = Data.CASTLE_HP; helps(hp_bar, "castle")
	hp_medal = space(lead, 40, 30); hp_num = text(hp_medal, "100", 20); hp_num.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); hp_num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; helps(hp_medal, "castle")
	for k in Data.RES + ["silver"]:
		var r := row(lead, 5); r.custom_minimum_size.x = 76; coin(r, k, 24); nums[k] = text(r, "0", BIG[int(small)], KIND[k]); shown[k] = g.res.get(k, 0); had[k] = g.res.get(k, 0); helps(r, k)
	purse = nums.silver.get_parent(); purse.custom_minimum_size.x = 56; purse.visible = Deed.silver(g)          # grave silver, only for whoever deals in it
	var sep := ColorRect.new(); sep.color = Color(GOLD, 0.45); sep.custom_minimum_size = Vector2(2, 22); sep.size_flags_vertical = Control.SIZE_SHRINK_CENTER; lead.add_child(sep)
	var wr := row(lead, 3); wr.custom_minimum_size.x = 88; coin(wr, "worker", 28); worker_num = text(wr, "4/4", BIG[int(small)], PALE); worker_num.set_meta("kind", "worker"); helps(wr, "worker")
	orders = panel(stores, sheet([3, 2, 3, 2])); orders.position = Vector2(FORT.x + 10, LINE + 8); orders.mouse_filter = Control.MOUSE_FILTER_IGNORE; var told_ := row(orders, 3); framed.append(orders)
	rank_b = order(told_, "", "K"); rank_b.gui_input.connect(func(e): asleep(e, rank_b, g.raise_rank)); helps(rank_b, "rank"); rank_b.pressed.connect(func(): unsay(); g.raise_rank()); rank_b.visible = false
	rank_in = row(rank_b, 7); rank_in.position = Vector2(36, 0); rank_in.size.y = 34; var up := space(rank_in, 13, 16); up.size_flags_vertical = Control.SIZE_SHRINK_CENTER; up.draw.connect(func(): up.draw_colored_polygon(PackedVector2Array([Vector2(6.5, 0), Vector2(13, 8), Vector2(9, 8), Vector2(9, 16), Vector2(4, 16), Vector2(4, 8), Vector2(0, 8)]), GOLD))
	rank_words = text(rank_in, "", 18, PALE, serif); rank_row = row(rank_in, 7)
	hire_b = order(told_, "Hire: 80", "H"); helps(hire_b, "hire"); hire_b.pressed.connect(func(): unsay(); g.hire())
	trade_b = order(told_, "Trader", "T"); helps(trade_b, "trader"); trade_b.pressed.connect(trader); trade_b.visible = false
	tree_b = SkillTree.button(self, told_)
	# --- in its middle which round it is, on a cloth of stone that hangs a little deeper
	banner = space(root, 300, LINE); fix(banner, Control.PRESET_CENTER_TOP, Vector2.ZERO); helps(banner, "banner"); banner_pic = panel(banner, Nine.make("hang_day")); banner_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE; framed.append(banner_pic)
	var words := row(banner, 12); words.alignment = BoxContainer.ALIGNMENT_CENTER; banner_title = text(words, "", 28 if small else 24, PALE, serif); banner_sub = text(words, "", 18, DIM); for l in [banner_title, banner_sub]: l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	wave_bar = bar(banner, "wave", 100); wave_bar.custom_minimum_size = Vector2(0, 9.5); wave_bar.add_theme_stylebox_override("background", StyleBoxEmpty.new()); wave_bar.add_theme_stylebox_override("fill", Nine.make("fill_wave"))      # it runs in the groove of the cloth's own lower rail, from stone to stone
	for i in 2: wave_ends.append(sprite(banner, "stone_night", Vector2.ZERO, 0.9 * HANG)); framed.append(wave_ends[i])
	for i in (Long.LONG if g.run and g.run.long else g.nights()): pips.append(sprite(banner, "pip_later", Vector2.ZERO))
	orb = Moon.Sign.new(ORB); banner.add_child(orb); orb.position = Vector2(-3, LINE - 43.0)          # by day the sun, by night tonight's moon: it hangs over the left end of the cloth
	# --- at its right who is coming, and under them a sign that opens into the rest
	tonight = panel(root, StyleBoxEmpty.new()); tonight.mouse_filter = Control.MOUSE_FILTER_IGNORE; tonight.custom_minimum_size.y = LINE - 8; tonight_row = row(tonight, 8)
	note_b = Button.new(); note_b.focus_mode = Control.FOCUS_NONE; root.add_child(note_b); note_b.visible = false; note_b.pressed.connect(click_note); note_row = row(note_b, 6); note_row.position = Vector2(10, 0); note_row.size.y = NOTE
	note_face = space(note_row, 34, NOTE); note_l = text(note_row, "", 18, PALE, light_); note_l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; note_key = sprite(space(note_row, 24, 25), "key", Vector2.ZERO, 0.74); note_key.get_parent().size_flags_vertical = Control.SIZE_SHRINK_CENTER; var kl_ := centred(text(note_key, "O", 15)); kl_.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl_.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl_.offset_top = 2; sign_on(note_key, kl_, "wager"); var ar := space(note_row, 11, 11); ar.name = "More"; ar.size_flags_vertical = Control.SIZE_SHRINK_CENTER; ar.draw.connect(func(): ar.draw_colored_polygon(PackedVector2Array([Vector2(0, 2), Vector2(11, 2), Vector2(5.5, 9)]), DIM)); framed.append(note_b)
	says = panel(root, sheet([14, 6, 14, 9])); var both := col(says, 7); says_box = col(both, 1); bets = col(both, 0); says.visible = false; framed.append(says); scouts.setup(g, self); root.add_child(scouts)
	# --- bottom
	portrait = space(root, 92, 88); fix(portrait, Control.PRESET_BOTTOM_LEFT, Vector2(8, -8)); framed.append(sprite(portrait, portrait_of(g.commander), Vector2(-11.6, -21.6), 0.54)); helps(portrait, "marshal")          # his name stands in his help
	portrait.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	portrait.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: SkillTree.open(self))
	deck = Control.new(); deck.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(deck)
	tally = Tally.new(); root.add_child(tally); tally.setup(self)
	horn = button(root, ""); horn.custom_minimum_size = Vector2(136, 68); fix(horn, Control.PRESET_BOTTOM_RIGHT, Vector2(-9, -9)); horn.pressed.connect(func(): g.start_night()); horn.mouse_entered.connect(say.bind("horn", horn)); horn.mouse_exited.connect(unsay)
	horn_glow = panel(horn, Nine.make("glow")); horn_glow.show_behind_parent = true; horn_glow.mouse_filter = Control.MOUSE_FILTER_IGNORE; horn_glow.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); horn_glow.modulate.a = 0
	var hl := centred(text(horn, "Sound\nthe Horn", 20, INK, serif)); hl.add_theme_constant_override("line_spacing", -9); hl.add_theme_color_override("font_shadow_color", Color(1, 0.93, 0.66, 0.6)); hl.add_theme_constant_override("shadow_offset_y", 1); hl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); hl.offset_top = 1; hl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	horn_pic = sprite(horn, "horn", Vector2(12, -62), 0.72); horn_pic.pivot_offset = Vector2(51, 66); pad_sign(horn, "Y", Vector2(-10, -17)); var ho := panel(horn, Nine.make("tag", [6, 0, 6, 1], Color("26345c"))); ho.position = Vector2(20, -15); ho.mouse_filter = Control.MOUSE_FILTER_IGNORE; text(ho, "hold", 18); ho.visible = is_pad; pad_only.append(ho); horn_signs = pad_only.slice(-2)
	horn_idle = panel(horn, Nine.make("tag", [4, 0, 8, 1], Color("26345c"))); horn_idle.mouse_filter = Control.MOUSE_FILTER_IGNORE; var hi := row(horn_idle, 2); coin(hi, "worker", 28); horn_free = text(hi, "", 24, GOLD); horn_idle.visible = false; horn.button_down.connect(horn_pops)
	speed_b = button(root, "", 24, "blue"); speed_b.custom_minimum_size = Vector2(126, 50); fix(speed_b, Control.PRESET_BOTTOM_RIGHT, Vector2(-9, -9)); speed_b.pressed.connect(cycle_speed); speed_b.mouse_entered.connect(say.bind("speed", speed_b)); speed_b.mouse_exited.connect(unsay)
	framed.append(speed_b); for i in 3: speed_arrows.append(sprite(speed_b, "fast", Vector2(14 + i * 15, 11), 0.55)); framed.append(speed_arrows[i])
	speed_num = centred(text(speed_b, "1×", 28 if small else 24)); speed_num.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); speed_num.offset_left = 66; speed_num.offset_right = -12; speed_num.offset_top = -3; speed_num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; pad_sign(speed_b, "LB", Vector2(17, -20)); pad_sign(speed_b, "RB", Vector2(65, -20))
	thread.mouse_filter = Control.MOUSE_FILTER_IGNORE; thread.draw.connect(draw_thread); thread.visible = false; root.add_child(thread)
	hint_bg = panel(root, Nine.make("hint", [34, 4, 34, 7])); hint_bg.custom_minimum_size.y = 36; hint_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; hint = centred(text(hint_bg, "", 18)); hint.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	info = panel(root, Nine.make("panel", [27, 22, 27, 27])); info_box = col(info, 9); info.visible = false; framed.append(info)
	tip = panel(root, Nine.make("panel", [27, 21, 27, 27])); tip_box = col(tip, 10); tip.mouse_filter = Control.MOUSE_FILTER_IGNORE; tip.visible = false; framed.append(tip); tip_tail = sprite(root, "pointer", Vector2.ZERO); tip_tail.visible = false; framed.append(tip_tail)
	band = panel(root, Nine.make("ribbon")); band.modulate.a = 0; band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	big = centred(text(root, "", 70, PALE, serif)); fix(big, Control.PRESET_CENTER_TOP, Vector2(0, 147)); big_sub = centred(text(root, "", 24, PALE)); fix(big_sub, Control.PRESET_CENTER_TOP, Vector2(0, 262))
	big_low = centred(text(root, "", 22, BAD)); fix(big_low, Control.PRESET_CENTER_TOP, Vector2(0, 295)); big_low.modulate.a = 0
	for l: Label in [big, big_sub]: l.modulate.a = 0
	var rule := space(big, 0, 0); rule.name = "Rule"; rule.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	golden(rule, 1.6)
	shade = ColorRect.new(); shade.color = Color(0.03, 0.04, 0.10, 0.55); shade.set_anchors_preset(Control.PRESET_FULL_RECT); shade.visible = false; root.add_child(shade)
	veil = TextureRect.new(); var vt := GradientTexture2D.new(); vt.fill = GradientTexture2D.FILL_RADIAL; vt.fill_from = Vector2(0.5, 0.5); vt.fill_to = Vector2(0.5, 1.0); var vg := Gradient.new(); vg.offsets = [0.35, 0.65, 1.0]; vg.colors = [Color(NAVY, 0.62), Color(NAVY, 0.28), Color(NAVY, 0)]; vt.gradient = vg; veil.texture = vt; veil.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; veil.mouse_filter = Control.MOUSE_FILTER_IGNORE; shade.add_child(veil); desk = root
	front = Front.new(); front.h = self; front.g = g; add_child(front); title()

# ---------------------------------------------------------------- windows
func modal() -> bool: return is_instance_valid(window)
## Where windows open: on the interface, or on a sheet of its own while the choice of new land has put the interface away.
var desk: Control
func stage(on: Control) -> void: close(); desk = on if on else root; if is_instance_valid(shade): shade.reparent(desk, false)
func open(w := 620.0, red := false, look := "window", gap := 10) -> VBoxContainer:
	close(); unsay(); shade.visible = true; shade.color.a = 0.42 if red else 0.20; veil.modulate.a = 1.0; shade.modulate.a = 0; tw().tween_property(shade, "modulate:a", 1.0, 0.2); window = panel(desk, Nine.make(look + ("_red" if red else ""), [50, 40, 50, 46])); var c := col(window, gap); c.custom_minimum_size.x = w - 100; fix(window, Control.PRESET_CENTER, Vector2.ZERO); window.item_rect_changed.connect(func(): if is_instance_valid(window): veil.size = window.size * Vector2(1.7, 1.75); veil.position = window.position + (window.size - veil.size) / 2); appear(window, Vector2(0, 26), 0.3); return c
func close() -> void:
	if is_instance_valid(window): window.queue_free()
	if is_instance_valid(painting):          # the painting sinks away over the valley, it does not snap away
		if still: painting.queue_free()
		else: var t := tw(); t.tween_property(painting, "modulate:a", 0.0, 0.45); t.tween_callback(painting.queue_free)
	window = null; painting = null; main_b = null; first_b = null; helping = false; shade.visible = false
	halts = false; g.pace()
var halts := false               ## the open window stops the world: the pause menu, the help. (The trader's does not)
func stops() -> bool: return halts and modal()
func halt() -> void: halts = true; g.pace()
func resume() -> void:
	if front.back(): return
	if modal() and window == decree_w: close(); menu(); return          # a decree has to be picked: whoever wants out of it gets the pause menu, and after it the same three
	close(); if g.state == g.TITLE: title(); return
	g.pace()
func _input(e: InputEvent) -> void:
	if g.state == g.TITLE or not e is InputEventKey or e.keycode == KEY_F11: return
	if modal():          # while a window is open the keys belong to it, not to the valley behind it
		get_viewport().set_input_as_handled(); if not e.pressed or e.echo: return
		var over_: bool = g.state == g.OVER; if front.on(): front.key(e.keycode); return
		if e.keycode == KEY_ESCAPE and not over_: resume()
		elif e.keycode == KEY_B and window.has_meta("skills") or e.keycode == KEY_L and window.has_meta("towers"): resume()          # the key that opened it closes it
		elif e.keycode == KEY_TAB and window.has_meta("skills"): SkillTree.turn(self)
		elif e.keycode == KEY_N and window == decree_w and is_instance_valid(others_b): if not others_b.disabled: others_b.pressed.emit()
		elif is_instance_valid(main_b) and (e.keycode in [KEY_ENTER, KEY_KP_ENTER] or (e.keycode == KEY_SPACE and not over_)): main_b.pressed.emit()
	elif e.pressed and not e.echo and g.state in [g.BUILD, g.NIGHT]:
		if e.keycode == KEY_T and offered(): get_viewport().set_input_as_handled(); buy_offer(); return
		if e.keycode == KEY_DELETE and info.visible: get_viewport().set_input_as_handled(); once(take_down)
		if e.keycode in [KEY_1, KEY_2] and Choices.open(g, g.towers.get(g.picked)): get_viewport().set_input_as_handled(); pick_now("a" if e.keycode == KEY_1 else "b"); return
		for id in cards: if cards[id].on and e.keycode == cards[id].code: get_viewport().set_input_as_handled(); take(id); return
func para(par: Node, t: String, size := 20, c := PALE) -> Label:
	var l := text(par, t, size, c, light_); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.add_theme_constant_override("line_spacing", 1); return l
func line_of_gold(par: Node, w: float) -> void: strip(par, [[0.0, Color(GOLD, 0.8)], [1.0, Color(GOLD, 0)]], 2).custom_minimum_size.x = w
func show_play(on: bool) -> void:
	for c in [top, stores, banner, tonight, deck, portrait, horn, speed_b, hint_bg]: c.visible = on
	if not on: tally.visible = false; tally.out = 1.0; note_b.visible = false; says.visible = false
	if small: portrait.visible = false
func title() -> void: front.title()
## On the title at the lower right, only when GitHub has a newer version (updater.gd): one line and one button.
var news: Control; var news_l: Label; var news_b: Button
func tell_news() -> void:
	var say_: Array = Updater.me.words() if Updater.me else []
	if g.state != g.TITLE or helping or not modal() or front.at != "title" or say_.is_empty():
		if is_instance_valid(news): news.visible = false
	else:
		if not is_instance_valid(news):
			news = panel(front.box, Nine.make("hint", [30, 5, 10, 8])); news.custom_minimum_size = Vector2(404, 58); fix(news, Control.PRESET_BOTTOM_RIGHT, Vector2(-28, -24)); news.name = "News"; var q := row(news, 12); news_l = text(q, "", 20); news_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; news_l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			news_b = button(q, "", 20, "slim"); news_b.custom_minimum_size = Vector2(158, 46); news_b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; key_on(news_b, "U"); for s in ["normal", "hover", "pressed", "disabled"]: news_b.get_theme_stylebox(s).content_margin_left = 46; news_b.get_theme_stylebox(s).content_margin_right = 14
			news_b.mouse_entered.connect(func(): front.hover(news_b)); news_b.pressed.connect(func(): Updater.me.press()); appear(news, Vector2(0, -12), 0.3)
		news.visible = true; news_l.text = say_[0]; news_l.add_theme_color_override("font_color", BAD if Updater.me.state == "failed" else PALE); news_b.text = say_[1]; news_b.visible = say_[1] != ""
static func portrait_of(id: String) -> String: return "portrait" if id == "marshal" or not Nine.pic("portrait_" + id) else "portrait_" + id
## His castle in small: in the corner and on the card at the end.
func castle_pic() -> String: return Castle.pic(g.commander, g.rank)
## It stands at the head of the line and is larger than that is high: its foot hangs over the land.
static var FORT := Vector2(66, 88)
func stand_fort() -> void:
	fort_pic.texture = Nine.pic(castle_pic()); var s := fort_pic.texture.get_size(); var top_ := float(fort_pic.texture.get_image().get_used_rect().position.y); var k := minf(FORT.x / s.x, (FORT.y - 3.0) / (s.y - top_))
	fort_pic.size = s * k; fort_pic.position = Vector2((FORT.x - 2 - s.x * k) / 2, FORT.y - s.y * k)
var fort_pic: TextureRect         ## the one in the corner: it changes with the rank
func begin() -> void:
	if g.state != 0: return
	close(); Front.page = ""; Castle.rise(g.castle, 4, g.rank); g.marshal.visible = true; show_play(true); g.want_yaw = 0.0; g.yaw = fposmod(g.yaw + PI, TAU) - PI; g.want = home[0]; g.want_zoom = home[1]; g.begin_day(false); announce("Day %d" % (g.day + 1), "Build before nightfall" if g.day == 0 else tonight_says(true)); g.sfx.play("horn", -12, 1.2)
	slide(top, Vector2(0, -70)); slide(stores, Vector2(0, -170)); slide(tonight, Vector2(0, -90), 0.08); slide(portrait, Vector2(0, 220), 0.1); slide(horn, Vector2(0, 140), 0.25)
## The golden line with its star, on the middle of n.
func golden(n: Control, big_: float) -> void:
	for k in [[Vector2(0, 3), Color(0.03, 0.04, 0.12, 0.6)], [Vector2.ZERO, Color(1.12, 1.08, 1.0)]]: var ru := sprite(n, "rule", Vector2.ZERO, big_); ru.set_anchors_preset(Control.PRESET_CENTER_TOP, true); ru.position = Vector2(-ru.size.x / 2, 6 - ru.size.y / 2) + k[0]; ru.modulate = k[1]
func menu() -> void:
	if modal():
		if not g.state in [g.TITLE, g.OVER]: resume()
		return
	if g.state in [g.TITLE, g.OVER]: return
	g.keep_new(); front.pause()
## Before he leaves by day the valley is kept. If that cannot be done the button says so, and only a second press goes.
func safe(b: Button) -> bool:
	if b.text == LOST or g.put_aside(): return true
	b.add_theme_font_size_override("font_size", px(20)); b.text = LOST; return false
const LOST := "Not saved. Leave anyway?"
const NOT_KEPT := "Not saved. Disk full?"
## The valley could not be kept, or can be again (Run.lost). As long as it is so it stands under the faces by day, and below the large words of the morning and the horn.
func kept_or_not() -> void: if g.state == g.BUILD and says_box: tell()
func swing_says() -> String: return by("Hold mouse wheel: tilt, turn", "Hold R3: turn, tilt")
const PAD_HELP := [["LS", "Move view"], ["RS", "Move pointer"], ["R3", "Held: turn, tilt"], ["LT RT", "Zoom out, in"], ["A", "Select, place"], ["B", "Cancel, back"], ["menu", "Pause"], ["L3", "To the enemy. Held: castle"],
	["LB RB", "Towers, works"], ["sides", "Tower pages"], ["ends", "Raise, lower land"], ["X", "Turn tower"], ["X", "Else: castle, trader, skills, towers"], ["X", "Selected tower, held: take down"], ["sides", "Selected tower: upgrade"], ["Y", "Else, held: sound the horn"],
	["sides", "Night: upgrade"], ["LB RB", "Night: slower, faster"], ["X", "Night: tower damage. ends: its rows"]]
const KEY_HELP := [["W A S D", "Move view. Also: right-drag"], ["Wheel", "Zoom. Held: tilt, turn"], ["Q E", "Turn view"], ["C", "Held: top view"], ["G", "To the enemy"], ["Home", "To the castle"], ["Esc", "Cancel, back, pause"], ["F11", "Full screen"],
	["1 to 7", "Towers, works"], ["Tab Z", "Tower tiers, pages"], ["L", "All towers"], ["F V", "Raise, lower land"], ["R", "Turn tower"], ["1 2", "Selected tower: upgrade"], ["Del", "Take down"], ["K", "Raise castle"], ["H T", "Hire, trader"], ["B", "Skills"], ["O", "Take the wager"], ["Space", "Sound the horn"],
	["N", "Tower damage: fold, unfold"], ["1 2", "Night: upgrade, no worker"], ["Tab", "Night: speed"]]
## Everything the hands can do, on one page.
func help() -> void:
	if g.state == g.OVER: return
	var c := open(900, false, "panel", 10); window.add_theme_stylebox_override("panel", Nine.make("panel", [44, 24, 44, 36])); c.custom_minimum_size.x = 820; halt()
	helping = true; var pad_ := Gamepad.signs(); centred(text(c, "Buttons" if pad_ else "Keys and mouse", 40, PALE, serif)); golden(space(c, 0, 10), 1.3); var two := row(c, 28); two.alignment = BoxContainer.ALIGNMENT_CENTER; var l: Array = PAD_HELP if pad_ else KEY_HELP; if Gamepad.deck(): l = l.slice(0, 8) + [["L4", "Held: top view"], ["R4", "Turn tower"], ["R5", "To the enemy"]] + l.slice(8)
	if not g.run: l = l.filter(func(q): return q[0] != "O").map(func(q): return ["H", "Hire"] if q[0] == "H T" else [q[0], q[1].replace("trader, ", "")])          # neither trader nor wager in the first valley
	for half in [l.slice(0, l.size() - 11), l.slice(l.size() - 11)]:
		var v := col(two, 5); v.custom_minimum_size.x = 390
		for q: Array in half:
			var r := row(v, 12); r.custom_minimum_size.y = 33; var s := row(r, 4); s.custom_minimum_size.x = 96; s.alignment = BoxContainer.ALIGNMENT_END
			if pad_: for w: String in (["LT", "RT"] if q[0] == "LT RT" else ["LB", "RB"] if q[0] == "LB RB" else [q[0]]): s.add_child(Gamepad.Sign.of(w, bold))
			else: text(s, number_keys() if q[0] == "1 to 7" else q[0], 20, GOLD).size_flags_vertical = Control.SIZE_SHRINK_CENTER
			text(r, q[1], 20, Color("e4e6ee"), light_).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	main_b = wide(button(c, "Back", 24)); key_on(main_b, "Esc"); main_b.pressed.connect(resume)
## The number keys that take something: 4 to 7 the works, the others the towers of the open page. A sixth one is on 0.
func number_keys() -> String: var most: int = range(1, 5).map(func(t): return pages(t).map(func(q): return q.ids.size()).max()).max(); return "0 to 9" if most > 5 else "1 to %d" % maxi(7, most + 4)
## The trader's window: three goods, one price for all of them. good: what was missing when an order was refused; the pad begins there.
func trader(good := "") -> void:
	if modal() or not g.can_trade(): return
	offer = {}; nudge_t = 0.0          # or the refusal would stand there again when he is gone
	unsay(); g.hold(""); var c := open(470, false, "panel", 10); window.add_theme_stylebox_override("panel", Nine.make("panel", [44, 24, 44, 36])); c.custom_minimum_size.x = 372; centred(text(c, "The Trader", 40, PALE, serif)); golden(space(c, 0, 10), 1.3); centred(para(c, "+%d gold per deal today" % g.rules().trader.more, 18, DIM)); var gives: Dictionary = g.rules().trader.gives; var l := []
	for k: String in gives:
		var r := row(c, 12); var a := row(r, 6); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; coin(a, k, 28); text(a, "%d %s" % [gives[k], k], 22, KIND[k]); var have := text(a, "", 18, DIM, light_); var b := button(r, "", 20, "slim"); b.custom_minimum_size.x = 150; l.append([k, have, b])
	var show_ := func(): for x in l: x[1].text = "  you have %d" % g.res[x[0]]; x[2].text = "%d gold" % g.deal_price(); x[2].disabled = g.res.gold < g.deal_price()
	for x in l: x[2].pressed.connect(func(): g.trade(x[0], good != ""); show_.call())
	first_b = l[maxi(0, gives.keys().find(good))][2]
	show_.call(); space(c, 0, 0); main_b = button(c, "Done", 24); if small: key_on(main_b, "Esc", true)
	main_b.pressed.connect(resume)
func give_up(b: Button) -> void:
	if b.text != "Really give it up?": b.text = "Really give it up?"; return
	Records.ended(g.run.seed_, g.day, false, g.run.endless)
	g.state = g.OVER; Run.forget(); g.anew()
func try_again() -> void:
	close(); if g.light_tw: g.light_tw.kill()          # else the sun of the old evening keeps setting on the new morning
	g.restore(g.morning)
func over(won: bool) -> void:
	g.pick(Vector2i(-999, -999)); unsay(); nudge_t = 0.0
	banner_is = ""; banner.offset_transform_enabled = true; tw().tween_property(banner, "offset_transform_position", Vector2(0, -150), 0.4); var tale := "victory" if won else "defeat"; Growth.Painting.fetch(tale); Growth.Painting.fetch("arrival"); await get_tree().create_timer(0.05 if still else 1.0).timeout
	if g.state != g.OVER: return
	# first the painting sinks in over the valley, then the words come in beside its figures (front.gd)
	var p := Growth.Painting.hang(root, tale); root.move_child(p, shade.get_index()); p.modulate.a = 0.0; p.pivot_offset = p.size * Vector2(0.3, 0.4); p.scale = Vector2.ONE * 1.06; tw().tween_property(p, "modulate:a", 1.0, 0.9); tw().tween_property(p, "scale", Vector2.ONE, 7.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(0.05 if still else 0.6).timeout
	if g.state != g.OVER: p.queue_free(); return
	g.pick(g.NOWHERE)
	var words := "3 nights held" if won else "Lost in night %d" % (g.day + 1); var facts := [[castle_pic(), 0.26, Vector2(0, -13), "%d%%" % roundi(g.hp), 58, "castle left"], ["foe_goblin", 0.72, Vector2(0, -10), str(g.stats.slain), 74, "slain"], ["mini_gold", 0.80, Vector2(0, 0), str(g.stats.gold), 40, "gold earned"]]
	if g.run: words = "Castle left: %d%%" % roundi(g.hp) if won else "Lost in night %d" % (g.day + 1); var held: int = g.day + int(won); facts = [[castle_pic(), 0.26, Vector2(0, -13), str(held), 58, "night held" if held == 1 else "nights held"], ["chip_raise", 0.46, Vector2(0, -16), str(g.run.added()), 74, "land added"], facts[1]]
	if g.run and not won and g.has_method("night_says"): words = g.night_says()
	var best: Array = g.towers.values().map(func(t): return [t.id, t.dealt]); if g.run and g.run.worth: best.append([Data.TOWERS.keys().filter(func(id): return Data.TOWERS[id].name == g.run.worth[0]).front(), g.run.worth[1]])          # that one was sold
	best = best.filter(func(q): return q[0] != null and q[1] >= 1.0); best.sort_custom(func(a, b): return a[1] > b[1]); var top_: Array = best.slice(0, 3).map(func(q): return ["chip_" + q[0], 0.46, Vector2(0, -16), Tally.short(q[1]), 58, Data.TOWERS[q[0]].short])
	if g.run and Records.fell: g.sfx.play("horn", -8, 1.2)
	var ways := []; var title_ := func(): get_tree().reload_current_scene()
	if g.run:
		var fresh_ := func(): g.anew(Run.anew())
		var same := func(): g.anew({"seed": g.run.seed_} if Run.level == "" else {"seed": g.run.seed_, "level": Run.level})
		if not won and g.may_again(): ways.append(["Try day %d again" % (g.day + 1), g.day_again])
		if won: ways.append(["On, without end", func(): close(); g.go_beyond()])
		ways.append_array([["New valley", fresh_], ["Again", same], ["Title", func(): g.anew()]])
	else: ways = ([] if won else [["Try day %d again" % (g.day + 1), try_again]]) + [["Again", func(): Front.anew_ = true; title_.call()], ["Title", title_], ["Quit", func(): g.leave()]]
	front.over(won, words, facts, top_, ways); painting = p
func wide(b: Button) -> Button: b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; b.custom_minimum_size.x = 360; return b

# ---------------------------------------------------------------- rounds
func announce(a: String, b := "", c := PALE) -> void:
	big_low.text = ""
	band_age = 0.0; band.add_theme_stylebox_override("panel", Nine.make("ribbon_night" if g.state in [g.DUSK, g.NIGHT] else "ribbon")); big.text = a; big_sub.text = b; big.add_theme_color_override("font_color", c); big.get_node("Rule").visible = a != ""
	for l: Label in [big, big_sub]:
		if still: l.modulate.a = 1.0; continue
		if l.has_meta("told"): l.get_meta("told").kill()          # the one before is over: or it would fade these words away in the middle
		l.offset_transform_enabled = true; l.offset_transform_pivot_ratio = Vector2(0.5, 0.5); l.offset_transform_scale = Vector2.ONE * (1.18 if l == big else 1.0); var t := tw(); t.tween_property(l, "modulate:a", 1.0, 0.3); t.parallel().tween_property(l, "offset_transform_scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); t.tween_interval(1.8); t.tween_property(l, "modulate:a", 0.0, 0.6); l.set_meta("told", t)
	if a != "" and g.run and g.run.lost: below(NOT_KEPT, BAD)
## One line more under an announcement, to be called right after it.
func below(t: String, c: Color) -> void:
	if big_low.has_meta("told"): big_low.get_meta("told").kill()
	big_low.text = t; big_low.add_theme_color_override("font_color", c); big_low.modulate.a = 1.0 if still else 0.0; if not still: var w := tw(); big_low.set_meta("told", w); w.tween_interval(0.25); w.tween_property(big_low, "modulate:a", 1.0, 0.3); w.tween_interval(1.55); w.tween_property(big_low, "modulate:a", 0.0, 0.6)
func shout(t: String, c: Color) -> void: announce("", t); big_sub.add_theme_color_override("font_color", c.lightened(0.3))
func turn_banner(night: bool) -> void:
	## the banner is drawn up out of sight and comes down again in the other colour
	var want := "hang_night" if night else "hang_day"; var swap := dye.bind(want, night)
	var at: int = g.day % Long.LONG if g.run and g.run.long else g.day          # fifty would not fit: the ten of this chapter
	for i in pips.size(): pips[i].visible = not night; pips[i].texture = Nine.pic("pip_done" if i < at else ("pip_now" if i == at else "pip_later"))
	if g.run and g.run.long: place_pips()
	var now := "%s %d" % [want, g.day]
	if still or now == banner_is: banner.offset_transform_position = Vector2.ZERO; swap.call(); return
	banner_is = now; banner.offset_transform_enabled = true; var t := tw(); t.tween_property(banner, "offset_transform_position", Vector2(0, -140), 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN); t.tween_callback(swap); t.tween_interval(0.35); t.tween_property(banner, "offset_transform_position", Vector2.ZERO, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
func dye(want: String, night: bool) -> void:
	banner_pic.add_theme_stylebox_override("panel", Nine.make(want)); wave_bar.visible = night; for e: Control in wave_ends: e.visible = night
	banner_sub.add_theme_color_override("font_color", Color("ffcfae") if night else DIM); banner_wide = 0.0; round_words()
func slain() -> String: return "%d of %d slain%s" % [g.slain, g.total, ", %d through" % g.through if g.through else ""] if g.total > 0 else "Incoming"
func round_words() -> void:
	var night: bool = g.state in [g.DUSK, g.NIGHT]; banner_title.text = "%s %s" % ["Night" if night else "Day", day_of()]; banner_sub.text = slain() if night else "New land" if g.state == g.LAND else "Build round"; orb.tell(night, Moon.tonight(g)); size_banner()
## As wide as its words need. Through a night it only grows, or every fallen enemy would make it twitch.
var banner_wide := 0.0
func size_banner() -> void:
	var words: HBoxContainer = banner_title.get_parent(); var w := ceilf((words.get_combined_minimum_size().x + 88.0 + BESIDE) / 20.0) * 20.0; if w <= banner_wide: return
	banner_wide = w; banner.custom_minimum_size.x = w; banner.size = Vector2(w, LINE); var y := LINE - 52.0          # (y: where the cloth begins, above the edge of the picture)
	banner_pic.position = Vector2(-22, y); banner_pic.size = Vector2(w + 44, 79.5 * HANG); words.position = Vector2(BESIDE, -3); words.size = Vector2(w - BESIDE, LINE - 10)
	wave_bar.position = Vector2(41, y + 45.5 * HANG - 4.75); wave_bar.size = Vector2(w - 82, 9.5); for i in 2: wave_ends[i].position = Vector2(35.2 if i == 0 else w - 35.2, y + 47.0 * HANG) - wave_ends[i].size / 2
	place_pips(); seat_line()
func day_begins(news: bool) -> void: for j: Callable in day_jobs(news): j.call()
func day_jobs(news: bool) -> Array:
	return [func() -> void: if g.tool != "": g.hold("")
	, turn_banner.bind(false)] + deal_jobs() + [func() -> void: horn.visible = true; speed_b.visible = false; foes_panel(); big_sub.add_theme_color_override("font_color", PALE)
	, func() -> void:
		var chapter: Array = Long.opening(g.run, g.day) if g.run and g.run.long else []; if news and chapter: announce(chapter[0], chapter[1], Color("ffe2a0"))
		if news: if chapter.is_empty(): announce("Day %d" % (g.day + 1), tonight_says(true), PALE); big_sub.add_theme_color_override("font_color", Color("ffc0a4")); slide(horn, Vector2(0, 140), 0.2)
		changed()] + (unseen + [changed] if unseen else [])
## What the horn changes on the screen. The game does these a frame each, or the horn would cost one long frame.
func night_jobs() -> Array: return [turn_banner.bind(true), clear_deck, night_buttons, night_is_called, foes_panel]
func night_begins() -> void: for j: Callable in night_jobs(): j.call()
func night_buttons() -> void:
	horn.visible = false; speed_b.visible = true; slide(speed_b, Vector2(0, 120), 0.2); show_speed(); changed()
func night_is_called() -> void: announce("Night %d" % (g.day + 1), "Night restarted" if torn_ else "Defend the castle", Color("ffcfae")); torn_ = false; big_sub.add_theme_color_override("font_color", PALE)
## The player had left in the middle of a night: said when he comes back.
var torn_ := false
func torn(again: bool) -> void:
	if again: torn_ = true
	else: announce("Day %d" % (g.day + 1), "Day restarted. Last retry.", PALE)
func dawn() -> void: g.hold(""); held(); speed_b.visible = false; deck.visible = false; unsay(); turn_banner(false)
## The night in three numbers: how many fell, how many came through, what is left of the castle. Under them, in red, who it was.
func held() -> void:
	var n: int = g.through - g.deeds.spared          # whom the shield of light took at the gate did no harm
	announce("Night %d held" % g.day, "%d slain, %s" % [g.slain, "%d through, castle %d" % [n, ceili(g.held_with)] if n else "nobody through"], Color("ffe2a0")); big_sub.add_theme_color_override("font_color", PALE if n else Color("ffe2a0"))
	if g.leaks: below(g.night_says(), BAD)
	elif Wager.news(g) != "": below(Wager.news(g), GOLD)
func cycle_speed(by_ := 1) -> void:
	if not g.state in [g.DUSK, g.NIGHT]: return
	if g.alarm: g.wave_away(); show_speed(); pop(speed_b, 1.08); return          # that is what the press was for: the speed itself stays
	if by_ > 0 and g.speed < 3.0 and g.dear(g.leaking()): g.calm = true          # who speeds up now has seen them
	g.speed = {1.0: 2.0, 2.0: 3.0, 3.0: 1.0}[g.speed] if by_ > 0 else maxf(1.0, g.speed - 1.0); g.pace(); show_speed(); pop(speed_b, 1.08); g.keep_view()
func show_speed() -> void: speed_num.text = "%d×" % (1.0 if g.alarm else g.speed); for i in 3: speed_arrows[i].texture = Nine.pic("fast" if i < int(g.speed) else "fast_off")
## The gate alarm (Game.watch_gate): the button says 1x while its arrows keep the speed that comes back.
func at_the_gate() -> void:
	shout("At the gate!", Color("ff5a44")); show_speed(); pop(speed_b, 1.15)
func alarm_over() -> void: show_speed(); pop(speed_b, 1.08)
func foes_panel(gates := 0) -> void:
	## by day who is coming and by which arrows, by night how many of each are left
	for c in tonight_row.get_children(): tonight_row.remove_child(c); c.queue_free()
	var night: bool = g.state in [g.DUSK, g.NIGHT]; var n: Dictionary = g.count(g.day, gates); if night and g.risen > 0: n.skeleton = 0
	if night and g.landed > 0 and not n.has("orc"): n.orc = 0
	faces.clear(); looking = ""; left_at = -1; note_b.visible = not night and (g.run != null or lacking().size() > 0); if night: says.visible = false; note_pin = false
	tonight_row.add_theme_constant_override("separation", 6 if small else 14); var sign_ := 23.0 if small else 20.0; var under := LINE - 9.0          # under = where the stone of the line begins
	if note_b.visible: tell(gates)
	for k in n:
		var wide_: float = {"goblin": 50.0, "wolf_rider": 44.0}.get(k, 42.0); var r := row(tonight_row, 6); r.custom_minimum_size.y = LINE - 8; var h := space(r, wide_, LINE - 8); var f := sprite(h, face_of(k), Vector2.ZERO, 0.54); f.position = Vector2((wide_ - f.size.x) / 2, under + 3.0 - f.size.y); framed.append(f); var l := text(r, "%d" % n[k], 20); l.custom_minimum_size.x = ceilf(wide_of(l.text, 20)); var t := sprite(h, "tick", Vector2(wide_ / 2 - 10, under - 26), 0.62); t.visible = false; if k == "boss" and f.texture == Nine.pic("foe_" + who(k)): crown(h, Vector2(wide_ / 2, 11))
		if k == "purse": sprite(h, "mini_gold", Vector2(wide_ / 2 + 4, under - 20), 0.5)
		for t_: String in Data.traits(who(k)): if Data.TRAITS.has(t_): var s_ := TraitSign.of(t_, sign_); h.add_child(s_); s_.position = Vector2(wide_ - sign_ + 5, under - sign_ + 1)          # what it takes to strike him
		var how: String = "" if night else g.tactic_of(k); if how: var s_ := TacticSign.of(how, sign_); h.add_child(s_); s_.position = Vector2(-4, under - sign_ + 1)          # which road it takes where it has the choice
		var m := ShaderMaterial.new(); m.shader = card_shader; f.material = m; var a := row(h, -3); a.alignment = BoxContainer.ALIGNMENT_CENTER; a.position = Vector2(wide_ / 2 - 37, under + 1); a.size = Vector2(74, 20); faces[k] = {"m": m, "l": l, "t": t, "arrows": a, "n": n[k], "hues": []}; helps(r, k); answers_on_click(r, k)
		if not night and g.is_new(k): new_tag(h, wide_ + 6 + l.custom_minimum_size.x / 2, LINE - 4, wide_ + 8 + l.custom_minimum_size.x)
		if not night: r.mouse_entered.connect(look_at.bind(k)); r.mouse_exited.connect(look_at.bind(""))
	show_roads(); fix(tonight, Control.PRESET_TOP_RIGHT, Vector2(-8, 0)); seat_line.call_deferred(); dark = -1.0
## While one points at an enemy only its own roads show. Where they part, all in the colour of its tactic; for one who wanders all he may take, thinner.
var looking := ""
func look_at(k: String) -> void:
	looking = k; if k == "": g.marks.only = []; g.marks.tint = null; return
	var how: String = g.tactic_of(k); g.marks.only = paths_of(k); if Data.FOES[who(k)].climb == Swim.SWIM: for q in g.groups(): if q[1] == k: g.marks.only.append_array(paths_of(k).map(func(p): return p.slice(Swim.shore(g, q[4]))))          # and where they walk once they are ashore
	g.marks.tint = Data.TACTICS[how].color if how else null; g.marks.slim = 0.68 if how == "wanders" else 1.0
func paths_of(k: String) -> Array:
	## the ways this enemy will take tonight, one for each gate it comes from
	var out := []; var d: Dictionary = Data.FOES[who(k)]
	for q in g.groups(): if (q[7] if q.size() > 7 else q[1]) == k: for b: Variant in g.sides(q[1], q[4], q[7] if q.size() > 7 else ""): var p: Array = g.way(q[4], d.climb, d.get("float", false), b); if not p in out: out.append(p)
	return out
## What kind of enemy a face shows: a boss and the troll with the purse have a face of their own.
func face_of(k: String) -> String: return Kings.face(g.run.king_key(g.day + 1)) if k == "boss" and g.run and g.run.long else "foe_" + who(k)
func who(k: String) -> String: return lone(k)[1] if not Data.FOES.has(k) else k
func lone(k: String) -> Array:
	for q in g.groups(): if q.size() > 7 and q[7] == k: return q
	return [0.0, "troll", 1, 1.0, 0, 1.0, "", k]
## Under the number of a kind that this run has not seen yet.
func new_tag(par: Control, x: float, y: float, end: float) -> void:
	var b := StyleBoxFlat.new(); b.bg_color = Color("ffcf55"); b.set_corner_radius_all(5); b.corner_detail = 1; b.border_color = Color("5a3208"); b.set_border_width_all(2); b.content_margin_left = 7; b.content_margin_right = 7; b.content_margin_top = 0; b.content_margin_bottom = 1          # the crown's gold: the carved tag is red and stays dark in any tint
	var q := panel(par, b); q.mouse_filter = Control.MOUSE_FILTER_IGNORE; q.name = "New"; var l := text(q, "New", 15, INK); l.add_theme_constant_override("shadow_outline_size", 0); l.add_theme_color_override("font_shadow_color", Color(1, 1, 1, 0.35)); q.reset_size(); q.position = Vector2(minf(x - q.size.x / 2, end - q.size.x), y)
func crown(par: Control, at: Vector2) -> void:
	var c := space(par, 0, 0); c.position = at; c.scale = Vector2(0.72, 0.72); c.draw.connect(func():
		var p := PackedVector2Array([Vector2(-15, 6), Vector2(-18, -9), Vector2(-8, -2), Vector2(0, -13), Vector2(8, -2), Vector2(18, -9), Vector2(15, 6)]); var rim := p.duplicate(); rim.append(p[0]); c.draw_colored_polygon(p, Color("ffcf55")); c.draw_polyline(rim, Color("5a3208"), 2.0, true); c.draw_line(Vector2(-13, 3), Vector2(13, 3), Color("a8641a"), 2.0); for x in [-18, 0, 18]: c.draw_circle(Vector2(x, -13 if x == 0 else -9), 3.0, Color("fff0b8")))
## Which traits come tonight and no tower that stands has the answer to.
const ANSWER := {"air": "air", "armor": "armor", "stealth": "sight", "water": "water"}
## By day a click on an enemy who flies, hides or wears armor opens the sheet of all towers, those in the light that are the answer to him.
func answers_on_click(c: Control, k: String) -> void:
	var l: Array = Data.traits(who(k)).filter(func(q): return ANSWER.has(q)); if l.is_empty() or g.state != g.BUILD: return          # by night the sheet stays shut, so no hand over them
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND; c.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and TowerList.can_open(self): g.sfx.play("click", -9); TowerList.open(self, ANSWER[l[0]]))
func lacking() -> Array:
	var o := []; for q in g.groups(): for k: String in Data.traits(q[1]): if ANSWER.has(k) and k != "water" and not k in o and not g.towers.values().any(func(t): return t.knows.has(ANSWER[k])): o.append(k)
	return o
func lacks_say(l: Array) -> String: return {"air": "No tower strikes flyers", "armor": "No tower breaks armor", "stealth": "No tower sees stealthed"}[l[0]] if l.size() == 1 else "No answer yet: " + ", ".join(l.map(func(k): return Data.TRAITS[k].name)) if l else ""
## "Hit by: Archer, Frost": who of this commander's towers answers it, first those the castle can build now. "" for whoever has no trait.
## The great ones who have no other weakness: who takes a share of their health (Blows.bite).
func eaten_by() -> String: var l: Array = Commanders.towers().filter(func(id): return Choices.shares(Data.TOWERS[id], Tower.law_of(id))); return "Best: " + ", ".join(l.slice(0, 4).map(Data.short)) if l else ""
func answered_by(kind: String) -> String:
	for k: String in Data.traits(kind):
		if not ANSWER.has(k): continue
		var l: Array = Commanders.towers().filter(func(id): return Traits.answers(id, ANSWER[k])); var now: Array = l.filter(func(id): return Data.tier(id) <= g.rank); if now: l = now
		return {"air": "Hit by: ", "armor": "Broken by: ", "stealth": "Seen by: ", "water": "Best: "}[k] + ", ".join(l.slice(0, 4).map(Data.short))
	return ""
## "Weak to: Pikes, Frost": of these the ones this commander has.
func weak_to(d: Dictionary) -> String:
	var l := Array(d.weak.split(", ")).filter(func(k): return Commanders.towers().any(func(id): return Data.short(id) == k)); return "Weak to: " + ", ".join(l) if l else ""
var lacked := []
## The night in words under the faces, for as long as it is day.
func tell(gates := 0) -> void:
	for c in says_box.get_children(): says_box.remove_child(c); c.queue_free()
	if not g.run: tell_lack(); return
	var p: Dictionary = g.run.plan(g.day + 1, gates)
	var last: String = g.last_says(); var red: bool = not g.leaks.is_empty(); var words := [["" if g.run.long and p.mood == "boss" else p.say, PALE], [p.twist_say, GOLD]].filter(func(q): return q[0] != ""); lacked = lacking(); if lacked: words = words.slice(1 if words.size() + int(last != "") > 2 else 0) + [[lacks_say(lacked), BAD]]          # what is missing takes the place of the name of the night if there is no room; never more than three lines: the night, its twist, the one before
	if g.run.lost: words = [[NOT_KEPT, BAD]] + words.slice(maxi(0, words.size() + int(last != "") - 2))
	note([NOT_KEPT, BAD] if g.run.lost else [lacks_say(lacked), BAD] if lacked else [last, BAD] if red else [Wager.TITLE, GOLD] if Wager.now(g.run) else [Wager.news(g), GOLD] if Wager.news(g) != "" else words[0] if words else [last, DIM])
	for q in words: var l := para(says_box, q[0], 18, q[1]); l.custom_minimum_size.x = minf(wide_of(q[0], 18, light_) + 6, 600); l.size_flags_horizontal = Control.SIZE_SHRINK_END; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	if red or g.run.added() > 0 and words.size() + int(last != "") < 3:          # G: to where they came through, or, in a grown valley, to a gate that lies far off
		var q := row(says_box, 12 if small else 6); q.size_flags_horizontal = Control.SIZE_SHRINK_END; var k := sprite(q, "key", Vector2.ZERO, 0.74); k.custom_minimum_size = k.size; k.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var kl := centred(text(k, "G", 15)); kl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl.offset_top = 2; sign_on(k, kl, "G"); text(q, last if red else "Enemy gate", 18 if red else 17, BAD if red else GOLD if g.run.added() == 1 else DIM, light_)
	if last != "" and not red: text(says_box, last, 18, DIM, light_).size_flags_horizontal = Control.SIZE_SHRINK_END
	boss_row(); seat_says()
## The sign itself: its one line, the face of whoever a wager is about, and an arrow if there is more to open.
func note(q: Array) -> void:
	note_l.text = q[0]; note_l.add_theme_color_override("font_color", q[1]); note_b.set_meta("more", g.run != null); dress_note()
func dress_note() -> void:
	var w := Wager.now(g.run) if g.run else {}; note_face.visible = not w.is_empty(); for c in note_face.get_children(): note_face.remove_child(c); c.queue_free()
	if w: var f := sprite(note_face, "foe_" + w.foe, Vector2.ZERO, 0.44); f.position = Vector2(17 - f.size.x / 2, NOTE - 2 - f.size.y); framed.append(f); if w.on: sprite(note_face, "tick", Vector2(17, 10), 0.6)
	note_key.get_parent().visible = not w.is_empty(); if w and note_b.get_meta("of", 0) != w.night: note_b.set_meta("of", w.night); if not still: pop(note_b, 1.2)
	note_row.get_node("More").visible = note_b.get_meta("more", false); var taken: bool = w.get("on", false)
	for s in ["normal", "hover", "pressed", "disabled"]: var b := sheet([0, 0, 0, 0], 0.95 if taken or s == "hover" else 0.45); b.bg_color = Color("223a85") if s == "hover" else Color(NAVY, 0.80); note_b.add_theme_stylebox_override(s, b)
	note_row.size = Vector2(note_row.get_combined_minimum_size().x, NOTE); note_b.custom_minimum_size = Vector2(note_row.size.x + 20.0, NOTE); note_b.reset_size(); fix(note_b, Control.PRESET_TOP_RIGHT, Vector2(-10, LINE + 18)); seat_says()
## Under its sign; with the panel of a tower open beside that.
func seat_says() -> void:
	says.reset_size(); fix(says, Control.PRESET_TOP_RIGHT, Vector2(-10 - (info.size.x + 14 if info.visible else 0.0), LINE + 18 + NOTE + 6)); fix.call_deferred(says, Control.PRESET_TOP_RIGHT, Vector2(-10 - (info.size.x + 14 if info.visible else 0.0), LINE + 18 + NOTE + 6))
## A click keeps the sign open, the next one closes it.
func click_note() -> void:
	if note_pin: shut_note(); return
	if note_b.visible and note_b.get_meta("more", false): g.sfx.play("click", -12); note_shut = false; note_pin = true; watch_note(0.0)
func shut_note() -> void: g.sfx.play("click", -12); note_pin = false; note_shut = true; watch_note(0.0)
## Its key: the first press opens it, so nobody takes a wager he has not read; the next one takes it. Without a wager it closes again.
func ask_note() -> void:
	if not says.visible: click_note()
	elif Wager.now(g.run): note_pin = true; Wager.press(g)
	else: shut_note()
## It opens while one points at it or at what it has opened, and stays open after a click until the next one.
func watch_note(dt: float) -> void:
	var m := at_hand(); var near := note_b.is_visible_in_tree() and (note_b.get_global_rect().grow(5).has_point(m) or says.visible and says.get_global_rect().grow(9).has_point(m)); if not near: note_shut = false
	note_t = 0.25 if near and not note_shut else 0.0 if note_shut else note_t - dt; var on: bool = note_b.visible and note_b.get_meta("more", false) and not modal() and (note_pin or note_t > 0.0)
	if on != says.visible: says.visible = on; if on: seat_says(); if not still: appear(says, Vector2(0, -8), 0.15)
## The long run: from two days before, the boss who comes: his face, his name, what he can and what helps, and the arrow of his road.
var boss_arrow: Control = null
func boss_row() -> void:
	boss_arrow = null; var n: int = g.run.boss_soon() if g.run.long else 0; if n == 0: return
	var key: String = g.run.king_key(n); var left: int = n - g.day - 1; var r := row(says_box, 8); r.size_flags_horizontal = Control.SIZE_SHRINK_END; var c := col(r, -2); c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for q in [[Kings.ALL[key].name + ["", " tomorrow", " in 2 nights"][left], GOLD, 18], [Kings.can(key), PALE, 17], [Kings.helps(key), DIM, 17]]: text(c, q[0], q[2], q[1], light_).size_flags_horizontal = Control.SIZE_SHRINK_END
	var h := space(r, 58, 62); framed.append(sprite(h, Kings.face(key), Vector2(-9, -12), 0.68)); boss_arrow = space(h, 0, 0); boss_arrow.position = Vector2(16, 44); boss_arrow.set_meta("gate", -1 if range(g.day + 1, n).any(func(k): return g.run.grows(k)) else g.run.boss_gate(n)); boss_road()
## Said only as long as no new land comes before him: that may change the gates.
func boss_road() -> void:
	if not is_instance_valid(boss_arrow): return
	for c in boss_arrow.get_children(): boss_arrow.remove_child(c); c.queue_free()
	var gate: int = boss_arrow.get_meta("gate"); if not Ways.arrows or gate < 0 or gate >= g.w.land.spawn.size(): return
	for r in g.marks.routes: if r[0][0] == g.way(gate)[0]: var i := pic(boss_arrow, "chevron", 27); i.modulate = Color(Marks.hue(r[1]), 1.0); return
## The first valley has no moods: there only what is missing.
func tell_lack() -> void:
	lacked = lacking(); note_b.visible = lacked.size() > 0; if lacked: text(says_box, lacks_say(lacked), 18, BAD, light_)
	if lacked: note([lacks_say(lacked), BAD])
## The three parts of the line: the middle one makes room for the others, and who is coming draws together, still standing on the stone, if even that is not enough.
func seat_line() -> void:
	if faces.is_empty() and tonight_row.get_child_count() == 0 or banner_wide == 0.0: return
	var w := tonight.get_combined_minimum_size().x; var from := lead.position.x + lead.get_combined_minimum_size().x + 10.0; var mid := maxf(minf(root.size.x / 2, root.size.x - 18.0 - w - banner_wide / 2), from + banner_wide / 2)
	fix(banner, Control.PRESET_CENTER_TOP, Vector2(roundf(mid - root.size.x / 2), 0)); fix(tonight, Control.PRESET_TOP_RIGHT, Vector2(-8, 0)); tonight.pivot_offset = Vector2(w, LINE - 9.0); tonight.scale = Vector2.ONE * clampf((root.size.x - 18.0 - mid - banner_wide / 2) / w, 0.6, 1.0)
## While a card of the choice is looked at: tonight with so many gates as it would bring. 0 = as it is.
func foresee(gates := 0) -> void: if g.run and g.state == g.LAND: foes_panel(gates)
func show_roads() -> void:
	## a small arrow under each face, in the colour of the arrows it will follow on the land
	look_at(looking); boss_road()          # something was ordered: whoever is looked at stays in the light
	for k in faces:
		var hues := []; if g.state == g.BUILD and Data.FOES[who(k)].climb == Flight.FLY: hues.append(Flight.HUE)          # the colour of the dots
		elif g.state == g.BUILD and Data.FOES[who(k)].climb == Swim.SWIM: hues.append(Swim.HUE)
		elif g.state == g.BUILD: for p in paths_of(k): for r in g.marks.routes: if r[0] == p and not Marks.hue(r[1]) in hues: hues.append(Marks.hue(r[1]))
		var a: HBoxContainer = faces[k].arrows; a.visible = Ways.arrows; if faces[k].hues == hues: continue          # (without the arrows on the land no colour means anything)
		faces[k].hues = hues; for c in a.get_children(): a.remove_child(c); c.queue_free()
		for h in hues: var i := pic(a, "chevron", 27); i.modulate = Color(h, 1.0)
func count_left() -> void:
	if left_at == g.slain + g.through or not g.state in [g.DUSK, g.NIGHT]: return
	if g.risen > 0 and not faces.has("skeleton"): foes_panel(); faces.skeleton.n = -1
	if g.landed > 0 and not faces.has("orc"): foes_panel(); faces.orc.n = -1
	left_at = g.slain + g.through; var n := {}
	for q in g.queue: var k: String = q[5] if q.size() > 5 and q[5] != "" else q[1]; n[k] = n.get(k, 0) + 1
	for f in g.foes: var k: String = f.tag if f.tag != "" else f.kind; n[k] = n.get(k, 0) + 1
	for k in faces:
		var c: Dictionary = faces[k]; var m: int = n.get(k, 0); if m == c.n: continue
		c.n = m; c.l.text = str(m); c.l.visible = m > 0; c.t.visible = m == 0; c.m.set_shader_parameter("grey", 1.0 if m == 0 else 0.0); pop(c.l if m > 0 else c.t, 1.3)
	seat_line.call_deferred()
func hurt() -> void: hurt_rect.modulate.a = 0.75; tw().tween_property(hurt_rect, "modulate:a", 0.0, 0.5); pop(hp_medal, 1.3)
func bump(k: String) -> void: pop(nums[k], 1.3)

# ---------------------------------------------------------------- cards
func deal() -> void: for j: Callable in deal_jobs() + unseen: j.call()
var unseen: Array = []           ## the cards of tiers and pages that are not open, one job each: they come last, after the words of the morning
var dealt := 0
## Laying out the cards, one at a time: all at once they cost a frame of 30 ms (a run does one a frame, Game.later). By day the first sill holds the tier and its three towers; those of the other tiers are laid out last and wait unseen.
const TAB := 118.0
const SILL := 137.0              ## where the stone of the bar begins, in its own 200: what is above it are the models, and the land between them
static var MODEL := 0.80         ## how large they are drawn (setup)
func deal_jobs() -> Array:
	unseen = []; sorted.clear(); if tier > g.rank: tier = maxi(1, g.rank); page = 0          # a new day never begins with a closed tier
	page = mini(page, pages(tier).size() - 1)
	var d := {"x": 0.0, "n": 0}; dealt += 1; var mine := dealt; var out: Array = []          # a newer deal (the horn in the first moment of a day) puts an older one off
	var job := func(f: Callable) -> void: out.append(func() -> void: if mine == dealt: f.call())
	var sill := func(last := false) -> void:          # one stone under all of it, that grows with every group; a golden line between them
		if not d.has("sill"): d.sill = panel(d.sills, Nine.make("stand")); d.sill.position = Vector2(0, SILL); framed.append(d.sill)
		if not last: var l := ColorRect.new(); l.color = Color(GOLD, 0.55); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; d.front.add_child(l); l.position = Vector2(d.x + 5, SILL + 16); l.size = Vector2(2, 40); d.x += 12
		d.sill.custom_minimum_size = Vector2(d.x + 13, 128); d.sill.size = d.sill.custom_minimum_size
	job.call(func() -> void:
		deck.visible = true; deck.set_meta("build", true); deck.offset_transform_position.y = 0.0; cards.clear(); tabs.clear(); leaves.clear(); unsay()
		for c in deck.get_children(): deck.remove_child(c); c.queue_free()
		for k in ["back", "sills", "front"]: d[k] = layer())
	job.call(func() -> void:
		d.x = 13.0; var many := paged(); var w := TAB - 10.0 if many else TAB; tier_cell(d.x, w, d.front); d.x += w
		if many: page_cell(d.x, Shelf.CELL, d.front); d.x += Shelf.CELL
		d.t = d.x; d.room = tier_room())
	var first := page_ids(); for id: String in first: job.call(tower_card.bind(id, d))
	job.call(func() -> void:
		if paged(): hue_line = strip(d.front, [[0.0, Color(1, 1, 1, 0)], [0.12, Color.WHITE], [0.88, Color.WHITE], [1.0, Color(1, 1, 1, 0)]], 3); hue_line.position = Vector2(d.t, SILL + 7); hue_line.size = Vector2(d.room, 3); d.front.move_child(hue_line, 0); paint_pages()
		d.x = d.t + d.room; sill.call())
	var keys := "4567FV"
	for ids: Array in [Data.WORK_IDS, ["raise", "lower"]]:
		for id: String in ids: job.call(func() -> void:
			var w := beside_width(id); card(id, keys[d.n], d.x, w, d.n + 3, d.back, d.front, id != ids[0]); d.x += w; d.n += 1
			if id == ids[-1]: sill.call(id == "lower"))
	job.call(func() -> void:
		deck.custom_minimum_size = Vector2(d.x + 13, 200); deck.reset_size(); place_deck(); dark = -1.0)
	var rest_: Array = []; for t in range(1, 5): for id: String in tower_ids(t): if not id in first: rest_.append(func() -> void: if mine == dealt: tower_card(id, d))
	if g.growth: unseen = rest_          # those are spread over the frames anyway
	else: job.call(func() -> void: g.later(rest_ + [changed]))
	return out
## At the horn: nothing on the bar is of use in a night, so it slides away (tick).
func clear_deck() -> void:
	dealt += 1; unsay(); cards.clear(); tabs.clear(); leaves.clear(); deck.set_meta("build", false); place_deck()
	for b: Button in deck.find_children("*", "Button", true, false): b.disabled = true; b.mouse_filter = Control.MOUSE_FILTER_IGNORE
const DOWN := 280.0
func sink_deck(dt: float) -> void:
	if deck.get_meta("build", false) and g.state != g.OVER or not deck.visible: return
	deck.offset_transform_enabled = true; var y := DOWN if still else move_toward(deck.offset_transform_position.y, DOWN, dt * 560.0); deck.offset_transform_position.y = y; if y >= DOWN: deck.visible = false
static func tower_ids(t: int) -> Array: return Shelf.ids(t)
var sorted := {}                 ## tier -> its pages, until the bar is laid out anew
func pages(t: int) -> Array:
	if not sorted.has(t): sorted[t] = Shelf.pages(t, func(l): var w: Array = l.map(func(id): return cell_width(id, true)); var s := shares(w, ROOM - 35.0); return range(l.size()).all(func(i): return s[i] > w[i] * 0.68))          # no smaller than five with three prices each are drawn
	return sorted[t]
func page_ids() -> Array: return pages(tier)[page].ids
func paged() -> bool: return range(1, 5).any(func(t): return pages(t).size() > 1)
## All tiers get the same room, so nothing beside them moves when one looks from tier to tier. Never more than ROOM: a tier of four then makes its cards narrower, or the bar would no longer fit between the marshal and the horn.
static var ROOM := 535.0          ## (setup: on the desk, where the prices are written a little smaller, less)
static var NUM := 20             ## how large they are written
static var PIECE := 21.0         ## and how high the coin beside them is
func tier_room() -> float:
	var most := 0.0; for t in range(1, 5): for q: Dictionary in pages(t): most = maxf(most, q.ids.reduce(func(a, id): return a + cell_width(id), 0.0))
	if not paged(): return minf(ROOM, most)
	return minf(ROOM + 10.0 - Shelf.CELL + (Data.WORK_IDS + ["raise", "lower"]).reduce(func(a, id): return a + cell_width(id) - beside_width(id), 0.0), most)          # the bar grows by nothing: what the page cell needs the tiers, the works and the land tools give
## A work or a land tool: with a page cell on the bar only as wide as its words.
func beside_width(id: String) -> float: return cell_width(id, false, 78.0 if Data.WORKS.has(id) else 76.0) if paged() else cell_width(id)
const TOWER_KEYS := Shelf.KEYS          ## of the open page: the fourth has 8, the fifth 9, so the farm stays on 4 whatever is open
func tower_card(id: String, d: Dictionary) -> void:
	var t := Data.tier(id); var at := pages(t).find_custom(func(q): return id in q.ids); var l: Array = pages(t)[at].ids; var i := l.find(id); var wide_ := shares(l.map(func(k): return cell_width(k)), d.room); var more: float = (d.room - wide_.reduce(func(a, b): return a + b, 0.0)) / l.size(); var x: float = d.t
	more = minf(more, 60.0)          # two on a page do not stretch over all of it
	for k in i: x += wide_[k] + more
	card(id, TOWER_KEYS.substr(i, 1), x, wide_[i] + more, i, d.back, d.front, true); var c: Dictionary = cards[id]; c.tier = t; c.page = at; show_card(c, t == tier and at == page)
## Cards that need more than there is: each gives up the same share, but none gets so narrow that its ground lies on the key of the next one.
static func shares(w: Array, room: float) -> Array:
	var all: float = w.reduce(func(a, b): return a + b, 0.0); if all <= room: return w
	var k := room / all
	for n in w.size():
		var free := w.filter(func(x): return x * k > SLIMMEST); if free.is_empty(): break
		k = (room - SLIMMEST * (w.size() - free.size())) / free.reduce(func(a, b): return a + b, 0.0)
	return w.map(func(x): return maxf(x * k, SLIMMEST))
const SLIMMEST := 78.0
func show_card(c: Dictionary, on: bool) -> void:
	c.on = on; c.over = c.over and on; for n: Control in [c.im, c.b, c.cell]: n.visible = on
## The first cell of the bar: whose towers are shown, and the four tiers to choose from. A closed one wears a lock.
func tier_cell(x: float, w: float, front: Control) -> void:
	var cell := space(front, w, 80); cell.position = Vector2(x, 123); var kc := sprite(cell, "key2", Vector2(w / 2 - 36, -10)); var kl := centred(text(kc, "Tab", 18)); kl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl.offset_top = 3; kl.add_theme_constant_override("shadow_offset_y", 1); sign_on(kc, kl, "Tab"); pad_sign(cell, "LB", Vector2(w / 2 - 45, -48)); pad_sign(cell, "RB", Vector2(w / 2 + 3, -48))
	tier_name = centred(text(cell, "", 18)); tier_name.position = Vector2(-10, 27); tier_name.size.x = w + 20; list_b = null
	if paged():          # so many that one may want to see them all: the name opens the sheet
		list_b = Button.new(); list_b.focus_mode = Control.FOCUS_NONE; front.add_child(list_b); list_b.position = Vector2(x - 6, 146); list_b.size = Vector2(w + 6, 24); for s in ["normal", "hover", "pressed", "disabled"]: var st := StyleBoxFlat.new(); st.set_corner_radius_all(6); st.bg_color = Color("2c478f") if s == "hover" else Color(0, 0, 0, 0); list_b.add_theme_stylebox_override(s, st)
		front.move_child(list_b, cell.get_index()); tier_name.position.x = -21; var sheet := space(cell, 15, 16); sheet.position = Vector2(w - 22, 28); sheet.draw.connect(func(): for i in 6: sheet.draw_colored_polygon(Glyph.hexagon(Vector2(2.5 + (i % 3) * 5.4, 4.0 + (i / 3) * 6.2 + (3.1 if i % 3 == 1 else 0.0)), 2.9), Color("d8b264")))
		list_b.mouse_entered.connect(func(): say("towers", list_b)); list_b.mouse_exited.connect(unsay); list_b.pressed.connect(func(): g.sfx.play("click", -9); TowerList.open(self))
	for i in range(1, 5):
		var apart := 32.0 if w >= TAB else 27.0; var full := apart / 32.0; var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; front.add_child(b); b.size = Vector2(apart, 34); b.position = Vector2(x + w / 2 + (i - 3) * apart - (32.0 - apart) * 0.4, 165); for s in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
		var p := sprite(b, "key", Vector2(apart / 2 - 20.5 * full, -1.5 + 18.5 * (1.0 - full)), full); var l := centred(text(p, ROMAN[i], 16 if full == 1.0 else 14, PALE, serif)); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.offset_top = 1; l.add_theme_constant_override("shadow_offset_y", 1); l.add_theme_constant_override("line_spacing", 0); var k := lock(p, p.size / 2, 11.0 * full)
		b.mouse_entered.connect(func(): p.modulate = Color(1.3, 1.3, 1.35); say("tier%d" % i, b)); b.mouse_exited.connect(func(): p.modulate = Color.WHITE; unsay()); b.pressed.connect(func(): g.sfx.play("click", -9); show_tier(i)); tabs.append({"b": b, "p": p, "l": l, "k": k, "look": ""})
	paint_tabs()
## Beside it, once some tier has more than fits: whose towers these are, his own or everybody's. One plate for each page.
func page_cell(x: float, w: float, front: Control) -> void:
	var cell := space(front, w, 80); cell.position = Vector2(x, 123); leaf_key = sprite(cell, "key", Vector2(w / 2 - 20.5, -10)); var kl := centred(text(leaf_key, "Z", 18)); kl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl.offset_top = 3; kl.add_theme_constant_override("shadow_offset_y", 1); sign_on(leaf_key, kl, "Z"); leaves = []
	for i in range(1, 5).map(func(t): return pages(t).size()).max():
		var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; front.add_child(b); var l := centred(text(b, "", 15)); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.add_theme_constant_override("shadow_offset_y", 1)
		b.mouse_entered.connect(func(): say("page%d" % i, b)); b.mouse_exited.connect(unsay); b.pressed.connect(func(): g.sfx.play("click", -9); show_tier(tier, i)); leaves.append({"b": b, "l": l, "at": Vector2(x, 151), "w": w})
func paint_pages() -> void:
	var l := pages(tier); var line_ := {}; for q: Dictionary in l: line_.get_or_add(q.shared, []).append(q)          # his own in the first line, everybody's in the second; what does not fit on one page has a small number behind it
	for i in leaves.size():
		var q: Dictionary = leaves[i]; q.b.visible = i < l.size() and l[i].ids.size() > 0; if not q.b.visible: continue
		var on := i == page; var mates: Array = line_[l[i].shared]; var n := mates.find(l[i]); var small_: float = 0.0 if mates.size() < 2 else minf(13.0, 24.0 / (mates.size() - 1)); var first_: float = q.w - 2.0 - small_ * (mates.size() - 1)
		q.b.size = Vector2(first_ if n == 0 else small_ + 1.0, 22); q.b.position = q.at + Vector2(1.0 if n == 0 else first_ + small_ * (n - 1), 24.0 if l[i].shared else 0.0); q.l.text = l[i].name if n == 0 else str(n + 1)
		var fs := px(15); while fs > 9 and bold.get_string_size(q.l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > q.b.size.x - (3 if mates.size() > 1 else 7): fs -= 1
		q.l.add_theme_font_size_override("font_size", fs)
		for s in ["normal", "hover", "pressed", "disabled"]:
			var st := StyleBoxFlat.new(); st.set_corner_radius_all(6); st.set_border_width_all(1); st.bg_color = Color("f0b437") if on else Color("2c478f") if s == "hover" else Color("18264f"); st.border_color = Color("fff0b4") if on else Color("ffd169") if l[i].shared == l[page].shared else Color("8d7440"); q.b.add_theme_stylebox_override(s, st)
		q.l.add_theme_color_override("font_color", INK if on else PALE); q.l.add_theme_color_override("font_shadow_color", Color(1, 1, 1, 0.35) if on else Color(0.02, 0.03, 0.09, 0.45))
	if is_instance_valid(hue_line): hue_line.modulate = Color("efe3c0") if l[page].shared else (Commanders.ALL[g.commander].color as Color)
	if is_instance_valid(leaf_key): leaf_key.texture = Nine.pic("key" if l.size() > 1 else "key_off"); leaf_key.modulate.a = 1.0 if l.size() > 1 else 0.6
func paint_tabs() -> void:
	if tabs.is_empty(): return
	paint_pages()
	tier_name.text = Data.TIERS[tier]; tier_name.add_theme_color_override("font_color", GOLD if tier <= g.rank else Color("b9bfd2"))
	var up_to := reach_(); for i in tabs.size():
		var t: Dictionary = tabs[i]; var on: bool = i + 1 == tier; var shut: bool = i + 1 > up_to; var look := "%s%s" % [on, shut]; if t.look == look: continue
		t.look = look; t.p.texture = Nine.pic("key_on" if on else "key_off" if shut else "key"); t.l.visible = not shut; t.k.visible = shut; t.k.set_meta("ink", INK if on else Color("d5dbea")); t.k.queue_redraw(); t.l.add_theme_color_override("font_color", INK if on else PALE); t.l.add_theme_color_override("font_shadow_color", Color(1, 1, 1, 0.4) if on else Color(0.02, 0.03, 0.09, 0.45))
## A small padlock, its middle at `at`.
func lock(par: Control, at: Vector2, px: float) -> Control:
	var c := space(par, 0, 0); c.position = at; c.draw.connect(func():
		var k := px / 11.0; var ink: Color = c.get_meta("ink", Color("ffd169")); var body := Rect2(Vector2(-5.5, -0.8) * k, Vector2(11, 7.6) * k); var dark_ := Color(0.03, 0.05, 0.14, 0.85)
		if px > 16: c.draw_arc(Vector2(0, -1.6) * k, 3.6 * k, PI, TAU, 16, dark_, 4.6 * k, true); c.draw_rect(body.grow(1.3 * k), dark_)
		c.draw_arc(Vector2(0, -1.6) * k, 3.6 * k, PI, TAU, 16, ink, 1.9 * k, true); c.draw_rect(body, ink); c.draw_circle(Vector2(0, 2.4) * k, 1.4 * k, dark_); c.draw_rect(Rect2(Vector2(-0.6, 2.4) * k, Vector2(1.2, 2.6) * k), dark_))
	return c
## The highest tier in which something can be built: the castle's, or that of a house beyond it.
func reach_() -> int:
	var o: int = g.rank; for id: String in Commanders.towers(): if Alliance.lender(id) != "" and Data.tier(id) <= g.rank_for(id): o = maxi(o, Data.tier(id))
	return o
## Tab by day: from tier to tier, as far as the next one that is still closed, then from the first again.
func next_tier(by := 1) -> void:
	var n := mini(reach_() + 1, 4); show_tier(posmod(mini(tier, n) - 1 + by, n) + 1); g.sfx.play("click", -12, 1.1)
func show_tier(t: int, p := 0) -> void:
	if t == tier and p == page or tabs.is_empty(): return
	var l: Array = pages(t)[clampi(p, 0, pages(t).size() - 1)].ids; while g.soon and not l.all(func(id): return cards.has(id)): g.soon.pop_front().call()          # in the first moment of a day its cards may still be on their way: only as far as them, all at once would be a jerk
	var other := t != tier; tier = t; page = clampi(p, 0, pages(t).size() - 1); tier_t = 6.0; nudge_t = 0.0; paint_tabs(); unsay(); pop(tabs[t - 1].b if other or page >= leaves.size() else leaves[page].b, 1.2); var i := 0
	for id: String in cards:
		var c: Dictionary = cards[id]; if c.tier == 0: continue
		show_card(c, c.tier == t and c.page == page); if c.on: c.up = 0.0 if still else -70.0; c.v = 0.0; c.wait = i * 0.03; i += 1
	changed()
## Z by day: the next page of this tier. What stands on it is all that changes.
func next_page(by := 1) -> void:
	var n := pages(tier).size(); if n < 2: g.sfx.play("click", -14, 0.7); return
	show_tier(tier, posmod(page + by, n)); g.sfx.play("click", -12, 1.25)
## The two sides of the pad's cross: page after page, through all the tiers Tab reaches.
func turn_page(by: int) -> void:
	var l := []; var n := 0; for t in range(1, mini(reach_() + 1, 4) + 1): for p in pages(t).size(): if t < tier or t == tier and p < page: n += 1
	for t in range(1, mini(reach_() + 1, 4) + 1): for p in pages(t).size(): l.append([t, p])
	var to: Array = l[posmod(mini(n, l.size() - 1) + by, l.size())]; show_tier(to[0], to[1]); g.sfx.play("click", -12, 1.1)
## The page on which this tower stands.
func bring(id: String) -> void: var t := Data.tier(id); show_tier(t, pages(t).find_custom(func(q): return id in q.ids))
## What opens a tier, in plain words.
func opens(t: int) -> String:
	if t > g.rank + 1: return "%s first, then %s" % [Data.TIERS[t - 1], Data.TIERS[t]]
	return "Raise the castle: %s\n%s" % [Data.TIERS[t], key_k()]
## The towers of a tier in words: many of them stand in two short rows of words, whose they are before them.
func holds(t: int) -> String:
	if tower_ids(t).size() < 6: return "\n".join(tower_ids(t).map(func(k): return Data.TOWERS[k].name))
	var o := PackedStringArray(); for s in [false, true]: var l := tower_ids(t).filter(func(k): return Shelf.shared(k) == s).map(func(k): return Data.short(k).replace(" ", "\u00a0")); if l: o.append(("Shared: " if s else "Own: ") + ", ".join(l))
	return "\n".join(o)
func new_ones() -> String: var l := tower_ids(g.rank).filter(func(id): return Alliance.lender(id) == ""); return "New towers: %s" % ", ".join(l.map(func(id): return Data.TOWERS[id].name)) if l.size() < 6 else "%d new towers" % l.size()
## The castle has just been raised: the new tier shows itself.
func risen() -> void:
	g.catch_up()          # in the first moment of a day the bar is still being laid out
	if g.rank > 1 and fort_pic: pop(fort_pic, 1.15)
	announce("%s unlocked" % Data.TIERS[g.rank], new_ones(), Color("ffe2a0")); big_sub.add_theme_color_override("font_color", PALE)
	if tier == g.rank: tier = 0
	show_tier(g.rank); changed(); pop(tier_name, 1.4)
func place_deck() -> void:
	## in the middle of the screen, or as near to it as the portrait and the horn allow
	var w: float = deck.custom_minimum_size.x; var mid := root.size.x / 2; size_was = root.size; var left := 10.0 if small else 176.0; var k := minf(1.0, (root.size.x - 156 - left) / w) if small or Commanders.lent or range(1, 5).any(func(t): return tower_ids(t).size() > 3) else 1.0; deck.scale = Vector2(k, k); deck.pivot_offset = Vector2(w / 2, 200)
	fix(deck, Control.PRESET_CENTER_BOTTOM, Vector2(clampf(mid, left + w * k / 2, maxf(left + w * k / 2, root.size.x - 156 - w * k / 2)) - mid, 0))
	seat_decrees()
func cell_width(id: String, plain := false, least := 89.0) -> float:
	## as wide as its price needs, so nothing touches a seam even when every number sits on a red plate. plain = by its first price: a page must not break elsewhere because something has become dearer
	var c: Dictionary = Data.TOWERS[id].cost if plain else g.cost_of(id); var w := 0.0
	for k in c: var t := Nine.pic("mini_" + k); w += roundf(PIECE * t.get_width() / t.get_height()) + 4 + wide_of(str(c[k]), NUM) + 4
	return ceilf(maxf(maxf(w - 4 + 11, wide_of(Data.short(id), 18) + 13), least))
## This size of type, that much smaller: on a small screen, too, where px() makes small type larger.
static func less(n: int, k: float) -> int:
	if k == 1.0: return n
	var q := floori(px(n) * k); return q - 2 if small and q < 22 else q
## How much smaller its price must be to stay between the seams of a card this wide, even when every number sits on a red plate.
func squeeze(id: String, w: float) -> float:
	var c: Dictionary = g.cost_of(id)
	for q in range(19, 12, -1):
		var k := q / 20.0 + 0.001; var all := 2.0 * c.size() - 2
		for x: String in c: var t := Nine.pic("mini_" + x); all += roundf(COIN * k * t.get_width() / t.get_height()) + 6 + wide_of(str(c[x]), less(NUM, k))
		if all <= w - 3.0: return k          # a little air at the seams, or two prices read as one
	return 0.6
const COIN := 16.5              ## how high a coin beside a number of 20 is on a narrow card (elsewhere 21): there the room belongs to the number
func layer() -> Control: var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; deck.add_child(c); return c
static var _highs := {}          ## where the picture of a card begins: looking for it takes a while
func card(id: String, key: String, x: float, w: float, n: int, back: Control, front: Control, seam := false) -> void:
	## the land stands behind the marble sill and is slid up and down there; the words lie on the sill's calm face
	var narrow: bool = w < cell_width(id) + maxi(0, 4 * g.cost_of(id).size() - 12); var tight := squeeze(id, w) if narrow else 1.0; var slim := clampf(w / 122.0, 0.75, 1.0) if Data.TOWERS.has(id) else 1.0; var pic := id if Nine.pic("card_" + id) else "scaffold"          # in a tier of four: how much smaller its price is, and its key and its ground
	var u := 43.0 * MODEL; var mid := x + w / 2 - (22.0 * slim if Data.TOWERS.has(id) else 0.0); var ground := 107.0      # pixels per hexagon unit; height of the grass's middle
	var im := sprite(back, "card_" + pic, Vector2(mid - 1.22 * u, ground - 2.40 * u), MODEL); var m := ShaderMaterial.new(); m.shader = card_shader; m.set_shader_parameter("top", Nine.pic("top_" + pic)); m.set_shader_parameter("rim", Nine.pic("rim")); House.card(m, pic); im.material = m
	var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; front.add_child(b); for s in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	if not _highs.has(id): _highs[id] = im.texture.get_image().get_used_rect().position.y / 2.0
	var high: float = im.position.y + _highs[id] * MODEL; b.position = Vector2(x, high); b.size = Vector2(w, 200 - high)
	var cell := space(front, w, 80); cell.position = Vector2(x, 123)
	if seam: for k in [[24, 26, 0.32], [50, 26, 0.15]]: var se := ColorRect.new(); se.color = Color(GOLD, k[2]); se.size = Vector2(1.5, k[1]); se.position = Vector2(-0.75, k[0]); se.mouse_filter = Control.MOUSE_FILTER_IGNORE; cell.add_child(se)          # clear beside the names, fainter beside the prices
	var tower: bool = Data.TOWERS.has(id); var kc := sprite(cell, "key", Vector2(w / 2 - (47.5 * slim if tower else 20.5), -10)); var kl := centred(text(kc, key, 18)); kl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl.offset_top = 3; kl.add_theme_constant_override("shadow_offset_y", 1); sign_on(kc, kl, key); var gl: Glyph = null; var shut: Control = null; var mark: Control = null
	if tower:          # its ground, beside its key, as it is turned now
		gl = Glyph.of(id, side_now(-1), Vector2(56, 48) * slim); gl.plate = true; gl.still = still; gl.position = Vector2(w / 2 + 11 * slim, 19 - 48 * slim); cell.add_child(gl); glyphs.append([gl, -1]); shut = lock(im, im.size * Vector2(0.5, 0.40), 21.0); shut.visible = false; mark = Shelf.Mark.of(Shelf.sign_of(id), 23.0 if slim > 0.9 else 21.0); cell.add_child(mark); mark.position = gl.position + Vector2(-5.0, -3.0)
		if Alliance.lender(id) != "": var fa := Alliance.Face.of(Alliance.lender(id), 23.0 if slim > 0.9 else 20.0); fa.name = "Lender"; cell.add_child(fa); fa.position = gl.position + Vector2(56.0 * slim - fa.size.x + 5.0, -3.0)          # whose tower it is
	var l := centred(text(cell, Data.short(id), less(18, minf(1.0, (w - 13) / wide_of(Data.short(id), 18)) if tight < 1.0 else 1.0))); l.position = Vector2(-10, 27); l.size.x = w + 20; var chips := []; var cost: Dictionary = g.cost_of(id); var r: HBoxContainer = null; var none: HBoxContainer = null
	r = row(cell, 2 if narrow else 4); none = row(cell, 4)
	for q in [r, none]: q.alignment = BoxContainer.ALIGNMENT_CENTER; q.position = Vector2(-10, 50); q.size.x = w + 20
	for k in (cost if cost else {"worker": 1}): chips.append([k, cost.get(k, 1), price(r, k, cost.get(k, 1), less(NUM, tight), (minf(COIN, PIECE) if tight < 1.0 else PIECE) * tight)]); if tight < 1.0: chips[-1][2].set_meta("thin", true)
	price(none, "worker", 0, NUM, PIECE).add_theme_color_override("font_color", DIM); none.modulate.a = 0.75; none.visible = false          # nobody left to do it: that is the reason, not the price
	var ct := centred(text(cell, "", 40)); ct.position = Vector2(-10, -78); ct.size.x = w + 20; ct.add_theme_constant_override("outline_size", 12); ct.add_theme_color_override("font_outline_color", Color(0.03, 0.04, 0.12, 0.95))
	cards[id] = {"b": b, "im": im, "chips": chips, "row": r, "none": none, "glyph": gl, "mark": mark, "lock": shut, "cell": cell, "tier": 0, "page": 0, "on": true, "label": l, "key": kc, "kl": kl, "code": OS.find_keycode_from_string(key), "m": m, "high": high, "at": im.position, "ground": ground, "up": 0.0 if still else -100.0, "v": 0.0, "wait": n * 0.035, "shake": 0.0, "over": false, "ok": true, "was": {}, "pose": -1}; var c: Dictionary = cards[id]
	b.mouse_entered.connect(func(): c.over = true; say(id)); b.mouse_exited.connect(func(): c.over = false; unsay()); b.pressed.connect(func(): if id != g.tool or Time.get_ticks_msec() - took_at > 350: take(id))          # a double click takes it once; a key pressed twice still puts it away
func refusal(id: String) -> String:
	## why this card cannot be taken in hand at all, or ""
	if Alliance.lender(id) != "" and Data.tier(id) > g.rank_for(id): return Alliance.shut_says(id, Data.tier(id))
	if Data.tier(id) > g.rank_for(id): return "Raise the castle: %s\n%s" % [Data.TIERS[Data.tier(id)], key_k()] if Data.tier(id) == g.rank + 1 else opens(Data.tier(id))
	if g.state != g.BUILD: return ""
	return "No workers left today" if g.workers <= 0 else g.short_of(g.cost_of(id))
func take(id: String) -> void:
	## a click or a key on a card. What cannot be used is not taken in hand: the card shakes its head and says why
	var c: Dictionary = cards[id]; var no := refusal(id) if g.tool != id else ""; took_at = Time.get_ticks_msec()
	if no == "": g.sfx.play("click", -9); c.v -= 260.0; g.hold(id); return
	if g.tool != "": g.hold("")
	if no.begins_with("You need"): wants = g.cost_of(id)
	unsay(); g.sfx.play("click", -10, 0.6); c.shake = 0.28; nudge(no, id)
	for x in c.chips: if x[2].get_meta("ok", 1) == 0: pop(x[2], 1.3)
func price(r: Control, k: String, n: int, size: int, px: float) -> Label:
	## one coin, log, stone or crystal and its number; a number you cannot pay sits on a red plate
	var q := row(r, 2); coin(q, k, px); var l := text(q, str(n), size, KIND[k]); l.set_meta("kind", k); afford(l, true); return l
func afford(l: Label, ok: bool) -> void:
	if l.get_meta("ok", 2) == int(ok): return
	l.set_meta("ok", int(ok)); l.add_theme_color_override("font_color", KIND[l.get_meta("kind")] if ok else Color("fff0d8")); var s: StyleBox = StyleBoxEmpty.new() if ok else Nine.make("tag"); var edge := 2 if ok or l.has_meta("thin") else 3; s.content_margin_left = edge; s.content_margin_right = edge; s.content_margin_top = 0; s.content_margin_bottom = 0; l.add_theme_stylebox_override("normal", s)
func changed() -> void:
	if not g: return
	g.think_again()
	if seals and seals.get_meta("loose", false) and Alliance.homeless(g) == "": seat_decrees()          # his house stands: the medals may lie on one another again
	for id in cards:
		var c: Dictionary = cards[id]; var shut: bool = c.tier > g.rank_for(id) if Data.TOWERS.has(id) else false; c.ok = g.state != g.BUILD or (not shut and g.workers > 0 and g.short_of(g.cost_of(id)) == "")
		if g.dearer(id): var now: Dictionary = g.cost_of(id); for x in c.chips: x[1] = now.get(x[0], x[1]); x[2].text = str(x[1])          # in a run every further farm or cannon costs more
		for x in c.chips: afford(x[2], shut or (g.workers > 0 if x[0] == "worker" else g.res.get(x[0], 0) >= x[1]))
		if c.lock: c.lock.visible = shut; c.row.modulate.a = 0.62 if shut else 1.0          # a closed tier only shows what it will cost one day
		if c.none: c.none.visible = g.workers <= 0 and g.state == g.BUILD and not shut; c.row.visible = not c.none.visible
	if g.run: for id in cards: if Data.TOWERS.has(id) and not Data.RUN.dearer.has(id): var now: Dictionary = g.cost_of(id); for x in cards[id].chips: if x[0] == "gold" and x[1] != now.gold: x[1] = now.gold; x[2].text = str(now.gold); afford(x[2], g.res.gold >= now.gold)          # cheaper for a day
	purse.visible = Deed.silver(g)
	for k in nums:
		if g.res.get(k, 0) != had[k]: had[k] = g.res.get(k, 0); pop(nums[k], 1.18)
	var wt := "%d/%d" % [g.workers, maxi(g.workers, g.worker_total())]
	if wt != worker_num.text: worker_num.text = wt; pop(worker_num, 1.18)
	hire_b.visible = g.can_hire(); hire_b.text = "Hire: %d" % (Data.HIRE[0] + Data.HIRE[1] * g.hired); hire_b.disabled = g.res.gold < Data.HIRE[0] + Data.HIRE[1] * g.hired; trade_b.visible = g.can_trade(); paint_tabs(); paint_rank()
	SkillTree.dress(self); orders.visible = [rank_b, hire_b, trade_b, tree_b].any(func(b): return b.visible); orders.reset_size()
	if says and (note_b.visible or not g.run) and g.state == g.BUILD and lacking() != lacked: tell()
	horn_tag()
	afford(worker_num, g.workers > 0 or g.state != g.BUILD); if g.state == g.BUILD: show_roads()
	for v: Vector2i in g.towers.keys() + g.works.keys():
		if not fresh.has(v): fresh[v] = true; nudge_t = 0.0; g.marks.fresh = g.hover if g.tool != "" and g.state == g.BUILD else Vector2i(-999, -999)
	for v: Vector2i in fresh.keys(): if not g.towers.has(v) and not g.works.has(v): fresh.erase(v)
	gild(); inspect(); if g.run: Wager.plaque(self)
var wager: PanelContainer        ## the plaque above the horn (Wager)
var wager_b: Button
## Beside the horn: so many workers have nothing to do, though a tower or an upgrade could be paid right now. It asks nothing and stops nothing.
var horn_idle: PanelContainer
var horn_free: Label
func horn_tag() -> void:
	horn_idle.visible = g.state == g.BUILD and g.workers > 0 and (Commanders.towers().any(func(id): return Data.tier(id) <= g.rank_for(id) and g.short_of(g.cost_of(id)) == "") or g.towers.values().any(func(t): return t.lvl < g.best_level() and g.short_of(g.up_cost(t)) == ""))
	horn_free.text = str(g.workers); horn_idle.reset_size(); horn_idle.position = Vector2(-10, -46 if is_pad else -17)
## What those bring who have nothing to do when the horn sounds.
func idle_says() -> String: return "" if not g.run else "\nIdle at the horn: +%d stone each" % g.rules().idle.stone if g.workers <= 0 or g.state != g.BUILD else "\n%d idle: +%d stone at dawn" % [g.workers, g.rules().idle.stone * g.workers]
func horn_pops() -> void: if tagged(): pop(horn_idle, 1.15)
func tagged() -> bool: return horn_idle != null and horn_idle.visible and horn.visible
func paint_rank() -> void:
	if fort_pic and fort_pic.get_meta("rank", 0) != g.rank: fort_pic.set_meta("rank", g.rank); stand_fort()
	var c: Dictionary = g.rank_cost(); rank_b.visible = g.state == g.BUILD and not c.is_empty(); if not rank_b.visible: return
	rank_b.disabled = g.why_not_rank() != ""; rank_words.text = Data.TIERS[g.rank + 1]; rank_words.add_theme_color_override("font_color", PALE if not rank_b.disabled else Color("d3d8e6"))
	if rank_row.get_meta("rank", 0) != g.rank:
		rank_row.set_meta("rank", g.rank); for x in rank_row.get_children(): rank_row.remove_child(x); x.queue_free()
		var l := []; for k in c: l.append([k, c[k], price(rank_row, k, c[k], 18, 20)])
		l.append(["worker", 1, price(rank_row, "worker", 1, 18, 22)]); rank_row.set_meta("chips", l)
	for x in rank_row.get_meta("chips"): afford(x[2], g.workers > 0 if x[0] == "worker" else g.res[x[0]] >= x[1])
	rank_b.custom_minimum_size.x = 46.0 + rank_in.get_combined_minimum_size().x
## How far a picture of a tower's ground must be turned to lie as it lies on the screen: the view turns too.
func side_now(own: int) -> int: return posmod((g.side if own < 0 else own) + roundi(g.want_yaw / (PI / 3)), 6)
func turn_glyphs() -> void:
	var now := side_now(-1) * 6 + side_now(0); if now == glyph_turn: return
	glyph_turn = now; glyphs = glyphs.filter(func(q): return is_instance_valid(q[0]) and not q[0].is_queued_for_deletion()); for q in glyphs: q[0].face(side_now(q[1]))
## Something in the hand, the evening's wide view or the fall of night: then the ground behind the cards matters more than their models. They come up again under the pointer.
func sink() -> void:
	var m := at_hand(); var d := deck.get_global_rect(); var over: bool = m.x > d.position.x and m.x < d.end.x and m.y > root.size.y - (74 if low else 148) and m.y < root.size.y
	var want: bool = (g.tool != "" or g.zoom > 41.5 or g.state in [g.DUSK, g.DAWN]) and not over
	if want == low and deck.get_meta("low", false) == low: return
	low = want; deck.set_meta("low", low)
	for id in cards: var c: Dictionary = cards[id]; var y: float = SILL - 14.0 if low else c.high; c.b.position.y = y; c.b.size.y = 200 - y          # what lies behind them can be clicked
func move_cards(dt: float) -> void:
	sink()
	for id in cards:
		var c: Dictionary = cards[id]; if not c.on: continue
		var on: bool = g.tool == id; var ok: bool = c.ok; c.wait -= dt
		var want: float = c.high - SILL - 10.0 if low else 20.0 if on else (-6.0 if not ok else (8.0 if c.over else 0.0)); var pose := int(low) + 2 * int(ok) + 4 * int(c.over)
		if c.pose == pose and c.v == 0.0 and c.up == want and c.shake == 0.0 and not on: continue          # it lies there as it lay in the last frame
		c.pose = pose if not on else -1
		if still: c.up = want
		elif c.wait <= 0:
			var t := minf(dt, 0.05)
			for i in 3: c.v += ((want - c.up) * 420.0 - c.v * 24.0) * t / 3; c.up += c.v * t / 3
			if absf(want - c.up) < 0.02 and absf(c.v) < 0.5: c.up = want; c.v = 0.0          # it has come to rest
		c.shake = maxf(0.0, c.shake - dt); c.im.position = c.at - Vector2(sin(c.shake * 44.0) * 6.0 * minf(1.0, c.shake / 0.12), c.up); c.im.visible = not low or c.up > c.high - SILL - 6.0
		var glow := 0.86 + 0.14 * sin(clock * 5.0); var light := Color(SUN, glow) if on else Color(0, 0, 0, 0)
		put(c, "light", light); put(c, "grey", 0.0 if ok else 1.0); put(c, "lit", 1.14 if c.over and ok and not on else 1.0)
		var look := "on" if on else ("off" if not ok else ("over" if c.over else "up"))
		if c.was.get("look") != look:
			c.was.look = look; c.key.texture = Nine.pic("key" + {"on": "_on", "off": "_off"}.get(look, "")); if c.glyph: c.glyph.look = look; c.glyph.queue_redraw(); c.mark.off = look == "off"
			c.kl.add_theme_color_override("font_color", INK if on else PALE); c.kl.add_theme_color_override("font_shadow_color", Color(1, 1, 1, 0.4) if on else Color(0.02, 0.03, 0.09, 0.45)); c.label.add_theme_color_override("font_color", {"on": GOLD, "off": Color("b9bfd2"), "over": Color.WHITE}.get(look, GOLD if c.get("dear") else PALE))
func put(c: Dictionary, k: String, v: Variant) -> void:
	if not c.was.has(k) or c.was[k] != v: c.was[k] = v; c.m.set_shader_parameter(k, v)
func inspect() -> void:
	for c in info_box.get_children(): info_box.remove_child(c); c.queue_free()      # out at once, so the panel measures only what is new
	var open_ := info.visible; info.visible = false; down_b = null; dealt_num = null; g.marks.also({})
	pick_b = {}; nexts = {}
	var v: Vector2i = g.picked; var t: Tower = g.towers.get(v); if t: v = t.cell
	if not t and not g.works.has(v):
		info_at = Vector2i(-999, -999); for id_ in cards: if cards[id_].code in [KEY_1, KEY_2]: cards[id_].key.modulate.a = 1.0
		return
	info.visible = true; info_box.custom_minimum_size.x = 268 if not t else 336 if small else 316; if not open_: appear(info, Vector2(60, 0), 0.25)
	if t and t.d.has("seat"):          # the house of an ally: who lives there, and what its next level opens
		Alliance.panel(self, t); if info_at != v: info_at = v; ask_t = 0.0; info_top = clampf((root.size.y - info.get_combined_minimum_size().y) / 2 - 20, LINE + NOTE + 26.0 if note_b.visible else LINE + 20.0, 400)
		settle_info(); settle_info.call_deferred(); return
	var id: String = t.id if t else g.works[v].id; var d: Dictionary = t.d if t else Data.WORKS[id]
	var r := row(info_box, 8); r.custom_minimum_size.y = 94; var h := space(r, 84, 94); sprite(h, "chip_" + (id if Nine.pic("chip_" + id) else "scaffold"), Vector2(-23, -58), 0.94); var c := col(r, 0); c.alignment = BoxContainer.ALIGNMENT_CENTER; c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var nm := para(c, d.name, 28); nm.add_theme_font_override("font", serif); nm.add_theme_constant_override("line_spacing", -6); para(c, "Level %d%s" % [t.lvl, height(v)] if t else "Working", 18, DIM)
	if t: Choices.seals(self, c, t)
	var made: int
	if t:
		made = t.day; var better := Choices.open(g, t); var f := field(info_box); var both := row(f, 8); var left := col(both, 1); left.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var is_ := {"dmg": t.dmg(), "wait": t.wait(), "range": t.base_range(), "many": t.many(), "hp": t.health(), "again": t.again()}; is_.law = t.law
		for q in Choices.numbers(t.d, t.law):
			var l := stat(f if q[0] in ["bite", "gnaw"] else left, q[1], Choices.shown(t, is_, q[0]), "-" if better else ""); if better: nexts[q[0]] = l.get_parent().get_child(-1)          # what it becomes is written there by Choices.peek
		if t.deed: Deed.panel(self, left, t)
		var up_: int = t.cells.values().max() if t.cells else 0; if up_ > 0: stat(left, "Height", "+%d" % up_)
		if t.base_range() > 0: aim_picture(both, t.id, t.side, t.base_range(), Vector2(92, 100), t.law)
		Choices.signs(self, f, t.knows.keys() + (["bite"] if Choices.shares(t.d, t.law) else []))
		var helps_: Array = t.gifts.keys().map(func(k): return Growth.SAY[k]) + decree_says(t.id, g.w.h[v]) + t.lent.map(func(r): return "%s: %s" % [r.name, r.get("text", "helps")])
		var rows_ := left.get_child_count() + Choices.shares(t.d, t.law).size(); var brief: bool = rows_ > 5 or rows_ > 4 and helps_.size() > 3 or t.deed != null and g.state == g.BUILD and not t.deed.options().is_empty()          # many numbers, or a switch, which needs the room of two lines: then the bonuses are only counted, and both sums of damage share a line
		Choices.helps(self, info_box, helps_, brief)
		if t.idle_says(g) != "": para(info_box, t.idle_says(g), 17, GOLD)
		dealt_num = stat(f, "Damage dealt", "%d" % t.dealt) if t.dealt > 0 or g.state != g.BUILD else null          # by night it counts on (tick)
		if g.state == g.BUILD and g.night_dealt.has(t.get_instance_id()):
			var last: int = g.night_dealt[t.get_instance_id()]
			if brief and dealt_num: dealt_num.text = "%s (%s)" % [Tally.short(t.dealt) if t.dealt >= 10000.0 else str(int(t.dealt)), Tally.short(last) if last >= 10000 else str(last)]; dealt_num.get_parent().get_child(0).text = "Dealt (last night)"; dealt_num = null
			else: stat(f, "Last night", "%d" % last)
		if t.deed: Deed.switch_(self, info_box, t)
		if g.may_better():
			var slot := col(info_box, 5); slot.custom_minimum_size.y = 150; slot.alignment = BoxContainer.ALIGNMENT_CENTER          # as high with the cards as without them: nothing below ever moves up under the pointer
			if better: Choices.cards(self, slot, t); Choices.peek(self, t, "")
			else: var q := row(slot, 9); q.alignment = BoxContainer.ALIGNMENT_CENTER; pic(q, "tick", 34); var w := col(q, -3); text(w, "Fully upgraded", 24, GOLD, serif)
	else: made = g.works[v].day; para(info_box, work_says(id), 18, Color("e4e6ee")); stat(field(info_box), "Each dawn", brings_say(id, v))
	if g.state == g.BUILD:
		var back := roundi(Skills.number(g, "scrap", 0.6) * 100)          # the Thane may get more (Scrap)
		down_b = button(info_box, by("Undo (full refund)" if made == g.day else "Take down (%d%% back)" % back, "Hold: undo (all back)" if made == g.day else "Hold: take down (%d%%)" % back), 18, "slim"); key_on(down_b, "Del"); down_b.set_meta("sure", made == g.day and (not t or t.lvl == 1)); down_b.set_meta("words", down_b.text); down_b.pressed.connect(func(): once(take_down)); if ask_t > 0 and info_at == v: ask()
	if info_at != v: info_at = v; ask_t = 0.0; info_top = clampf((root.size.y - info.get_combined_minimum_size().y) / 2 - 20, LINE + NOTE + 26.0 if note_b.visible else LINE + 20.0, 400)
	for id_ in cards: if cards[id_].code in [KEY_1, KEY_2]: cards[id_].key.modulate.a = 0.25 if pick_b else 1.0          # while two cards lie in the panel 1 and 2 are theirs
	settle_info(); settle_info.call_deferred()
## U, or Y on the pad: never picks by itself, it only shows where to pick, or says why nothing can be bought.
func ask_pick() -> void:
	var t: Tower = g.towers.get(g.picked); if not t: return
	if pick_b.is_empty() or t.owes() == 0 and pick_b.a.disabled: g.upgrade(t); return
	g.sfx.play("click", -12, 1.2); for b: Button in pick_b.values(): pop(b, 1.08)
## 1 and 2, or left and right on the pad.
func pick_now(p: String) -> void: var t: Tower = g.towers.get(g.picked); if Choices.open(g, t): once(func(): g.upgrade(t, p))
func once(f: Callable) -> void:
	## the panel hears one click at a time
	if info_wait > 0: return
	info_wait = 0.4; f.call()
func take_down() -> void:
	## today's work is undone at once; a tower that has stood a night is only taken down when it is said twice
	if not is_instance_valid(down_b) or not info.visible: return
	if down_b.get_meta("sure") or ask_t > 0: ask_t = 0.0; g.remove(g.picked)
	else: ask_t = 2.6; ask()
## The house of an ally has just been raised.
func house_risen(t: Tower) -> void: announce("%s: level %d" % [Alliance.short(t.d.seat), t.lvl], Alliance.opens(Alliance.of(t.d.seat), t.lvl).replace("\n", ", "), Commanders.ALL[t.d.seat].color.lerp(PALE, 0.35)); big_sub.add_theme_color_override("font_color", PALE); if t.lvl <= 4 and Alliance.lent_at(t.d.seat, t.lvl): show_tier(t.lvl); changed()
func ask() -> void: down_b.text = "Really take it down?"; dress_down("slim_warn")
func dress_down(n: String) -> void:
	for s in ["normal", "hover", "pressed"]: var x := Nine.make(n if n == "slim_warn" else "slim_" + s, [66, 4 if s == "pressed" else 1, 12, 1 if s == "pressed" else 4]); down_b.add_theme_stylebox_override(s, x)
## Never over the horn, however much there is to say: rather over the words about tonight.
func settle_info() -> void:
	if not info.visible: return
	var top := minf(info_top, maxf(root.size.y - 142.0 - info.get_combined_minimum_size().y, 62.0)); fix(info, Control.PRESET_TOP_RIGHT, Vector2(-14, top))
func stat(par: Node, a: String, b: String, next := "", unit := "") -> Label:
	## a name and its number; next = what it would become, in gold
	var r := row(par, 5); text(r, a, 18, DIM, light_).size_flags_horizontal = Control.SIZE_EXPAND_FILL; var n := text(r, b + (unit if next == "" else ""), 20)
	if next != "": var i := pic(r, "fast", 17); i.custom_minimum_size.x = 14; text(r, next + unit, 20, GOLD)
	return n

# ---------------------------------------------------------------- new land, in plain words
static func cap(t: String) -> String: return t.left(1).to_upper() + t.substr(1)

# ---------------------------------------------------------------- how far it is
func day_of() -> String: return str(g.day + 1) if g.run and g.run.endless else "%d of %d" % [g.day + 1, g.nights()]
func boss_on(i: int) -> bool: return g.run != null and not g.run.king_of(i + 1 + (g.day / Long.LONG * Long.LONG if g.run.long else 0)).is_empty()
## One stone for each night, of the long run for each of this chapter; that of a boss is larger.
func place_pips() -> void:
	var many := pips.size(); var far_ := 34.0 if many < 4 else minf(34.0, (banner_wide - 92.0 - BESIDE) / (many - 1))
	for i in many: var k := (0.75 if many < 4 else 0.56) * (1.32 if boss_on(i) else 1.0); pips[i].position = Vector2((banner_wide + BESIDE) / 2 + (i - (many - 1) / 2.0) * far_ - 18.0 * k, LINE - 52.0 + 47.0 * HANG - 17.06 * k); pips[i].size = pips[i].texture.get_size() / 2 * k
## short: only what matters most, for the cloth in the middle of the screen.
func tonight_says(short := false) -> String:
	if g.run: var p: Dictionary = g.run.plan(g.day + 1); return (p.twist_say if p.twist_say else p.say) if short else p.say + ("\n" + p.twist_say if p.twist_say else "")
	return "New gate: the waterfall" if g.day == 2 else "Wolf riders, one troll"
func still_to_come(night: bool) -> String:
	if not g.run: return (["2 more nights", "1 more night", "Last night"] if night else ["3 nights left", "2 nights left", "Last night"])[g.day]
	if g.run.endless: return "Endless"
	if g.run.long: return Long.still(g.run, g.day, night)
	var left: int = g.nights() - g.day - int(night); var next: int = range(1, 4).filter(func(k): return g.run.grows(g.day + k))[0]
	return "Last night" if left == int(not night) else "%d %s\n%s" % [left, ("more night" if left == 1 else "more nights") if night else "nights left", "New land after night %d" % (g.day + next) if g.day + next < g.nights() else "No more new land\n%s: night %d" % [g.run.king_of(g.nights()).name, g.nights()]]

# ---------------------------------------------------------------- the three things the interface asks of the land
func land(v: Vector2i, by := 0) -> String: return g.w.name_of(v, by)
## The same, or what stands there: for a hand that only looks.
func place(v: Vector2i) -> String: return Sites.title(g, v) if g.w.feat.get(v, "") == "site" else Commanders.ALL[g.commander].short + "'s hill" if g.w.feat.get(v, "") == "marshal" else Data.PLACES.get(g.w.feat.get(v, ""), land(v))
## Extra stone that what the hand holds would need here.
## The first valley has no wheat, so nothing is said of it there.
func work_says(id: String) -> String: return "\n".join(Array(Data.WORKS[id].text.split("\n")).filter(func(l): return g.w.wheat or not "wheat" in l))
func brings_say(id: String, v: Vector2i) -> String: var o: Dictionary = g.brings(id, v); return ", ".join(o.keys().map(func(k): return "+%d %s" % [o[k], k]))
func height(v: Vector2i, by := 0) -> String: var l: int = g.w.h[v] + by; return ", height %d" % l if l >= 0 and l <= 7 else ""          # above that more height gives no more reach. "Level" is what a tower has, "height" what the ground has
func footing(v: Vector2i) -> int: return g.footing(g.tool, v)
func way(gate: int, d: Dictionary) -> Array: return g.way(gate, d.climb, d.get("float", false))

# ---------------------------------------------------------------- hover help
## Its ground and its reach in one small picture. own: how far this one is turned, -1 = as the hand turns it.
func aim_picture(par: Node, id: String, own: int, far: int, size_: Vector2, more := {}) -> void:
	space(par, 0, 2); var gl := Glyph.of(id, side_now(own), size_, far, more); gl.still = still; gl.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; par.add_child(gl); glyphs = glyphs.filter(func(q): return is_instance_valid(q[0])); glyphs.append([gl, own]); space(par, 0, 1)
static func hexes(n: int) -> String: return "1 hexagon" if n == 1 else "%d hexagons" % n
## The numbers in the help of a card, with what decrees and skills bring.
func numbers_of(id: String, law: Dictionary) -> Array:
	var d: Dictionary = Data.TOWERS[id]; if d.kind == "summon": return [["Soldiers", "%d" % (d.many + law.get("many", 0))], ["Health", "%d" % (d.hp * law.get("hp", 1.0))], ["Damage", "%d" % (d.dmg * law.get("dmg", 1.0))], ["Next squad", "%.0f s" % (d.again * law.get("again", 1.0) * law.get("wait", 1.0))]]
	return [["Damage", "%d" % (d.dmg * law.get("dmg", 1.0))], ["Every", ("%.2f s" if d.cd < 0.5 else "%.1f s") % (d.cd * law.get("wait", 1.0))], ["Reach", str(Tower.reach_of(id))]] if d.kind != "deed" and not d.has("show") else Choices.first(id, law)
## What decrees and skills do for a tower beyond those numbers: all of it in one line, or its help would grow by a line with every skill.
const AGAINST := {"air": "flyers", "armor": "armored", "stealth": "stealthed", "big": "giants"}
static func against(vs: Dictionary) -> String:
	var alike := {}; for k: String in vs: var n := roundi((vs[k] - 1.0) * 100.0); if n: alike[n] = alike.get(n, []) + [AGAINST.get(k, k)]
	var l := alike.keys(); l.sort(); l.reverse(); var o := []; for n: int in l: o.append("%+d%%%s to %s" % [n, "" if o else " damage", " and ".join(alike[n]) if alike[n].size() < 3 else ", ".join(alike[n])])
	return ", ".join(o)
func gifts_say(id: String) -> String:
	var d: Dictionary = Data.TOWERS[id]; var law := Tower.law_of(id); var o := []; var here: Array = ["many", "hp", "dmg", "again", "wait"] if d.kind == "summon" else ["dmg", "wait", "range"] if d.kind != "deed" and not d.has("show") else d.get("show", []).map(func(q): return q[0])
	var hurts: bool = d.get("dmg", 0.0) > 0.0; if hurts and law.get("dmg", 1.0) != 1.0 and not "dmg" in here: o.append("%+d%% damage" % roundi((law.dmg - 1.0) * 100.0))
	if hurts and law.get("wait", 1.0) < 1.0 and not "wait" in here: o.append("%d%% faster" % roundi((1.0 - law.wait) * 100.0))
	var vs: Dictionary = law.get("vs", {}).duplicate() if hurts else {}; if not "air" in d.get("can", []) + law.get("can", []): vs.erase("air")          # what it cannot hit takes no more from it
	var a := against(vs); if a: o.append(a)
	if law.get("splash", 0.0) > 0.0: o.append("wider splash")
	for r: Dictionary in Tower.laws: if Tower.touches(r, id):
		var left := r.keys().filter(func(k): return not k in Tower.ELSE + ["dmg", "wait", "range", "reach", "splash", "vs"] + here and not (k in ["own", "times"] and r[k].keys().all(func(q): return q in here)))
		if left: for q: String in r.text.get_slice(": ", 1).split(", "): if not IN_NUMBERS.search(q) and not q in o: o.append(q)
	return ", ".join(o)
static var IN_NUMBERS := RegEx.create_from_string("^[+]?\\d+% (damage|faster)$|^[+]\\d+ reach$")
func unsay() -> void: tip.visible = false; tip_tail.visible = false; tip_for = ""
func say(id: String, near: Control = null) -> void:
	if tip_box == null: return          # the pointer lies on the portrait while the scene is still being made
	tip_for = id
	for c in tip_box.get_children(): c.free()
	tip_box.custom_minimum_size.x = 296; var name_ := ""; var body := ""; var stats := []; var cost := {}; var more := ""; var takes := 0; var shut := ""
	if Data.TOWERS.has(id): var d: Dictionary = Data.TOWERS[id]; var law := Tower.law_of(id); name_ = d.name; body = d.text; cost = g.cost_of(id); stats = numbers_of(id, law)
	if Data.TOWERS.has(id): var d: Dictionary = Data.TOWERS[id]; more = "Front on their road" if d.kind == "summon" else ("Hits only these hexagons" if d.kind != "pour" else "Hits these if %d lower" % Tower.DROP) if d.has("sees") else "Needs its front %d lower" % Tower.DROP if d.kind == "pour" else ("Melee: road within %s" % ("1 level" if d.range < 2 else "2 levels")) if d.kind in Tower.CLOSE else ("Blind within %d\n" % (d.near - 1) if d.get("near", 0) > 1 else "") + "High ground: up to +3"; more = d.get("note", more if d.range > 0 else ""); takes = Data.size(id); shut = refusal(id) if Data.tier(id) > g.rank_for(id) else ""; var law := Tower.law_of(id); var bites := Choices.shares(d, law); stats += bites.map(func(q): return [q[1], Choices.share_says(d, law, q[0])]); more += "\nKings lose half as much" if bites else ""
	elif Data.WORKS.has(id): var d: Dictionary = Data.WORKS[id]; name_ = d.name; body = work_says(id) + "\n" + (d.need if g.w.wheat or id != "farm" else "Valley floor only"); cost = g.cost_of(id)
	elif Data.TOOLS.has(id): name_ = Data.TOOLS[id].name; body = Data.TOOLS[id].text
	elif Data.FOES.has(id): var d: Dictionary = Data.FOES[id]; name_ = d.name; body = (d.text if "pikes" in Commanders.towers() else d.text.replace(" Pikes throw him.", "")) + g.parts_say(id); stats = [["Castle", "%d" % (g.rules().hit[id] if g.run else d.hit)], ["Health", "%d" % roundi(d.hp * g.tough())], ["Speed", "%.1f" % d.speed]]; more = weak_to(d) if d.has("weak") else {"shields": "Tonight: shields, block 3 hits", "rise": "Tonight: rise once, 1/3 health"}.get(g.run.plan(g.day + 1).twist, "") if g.run and id == "orc" else answered_by(id); more = more if more or not "big" in Data.traits(id) else eaten_by()
	elif id in ["boss", "purse"]: var q := lone(id); var d: Dictionary = Data.FOES[q[1]]; name_ = q[6]; body = "Boss\nFrost: half effect" + Kings.says(g) if id == "boss" else "Comes last\nSlain: %d gold" % Data.TWISTS.purse.gold; stats = [["Castle", "%d" % g.run.hit(q[1], id)], ["Health", "%d" % roundi(d.hp * g.tough() * q[5])], ["Speed", "%.1f" % d.speed]]
	elif id.begins_with("pick:"): name_ = id.get_slice(":", 1); body = id.split(":", true, 2)[2]
	elif id.begins_with("ally_"): name_ = Commanders.ALL[id.trim_prefix("ally_")].name; var q: Tower = Alliance.house(g, id.trim_prefix("ally_")); body = "Your ally\nHouse: level %d of %d" % [q.lvl, Alliance.TOP] if q else "Your ally\nNo house yet: click to place it"
	elif id.begins_with("page"): var q: Dictionary = pages(tier)[mini(int(id.right(1)), pages(tier).size() - 1)]; name_ = "Shared Towers" if q.shared else "Own Towers"; body = "\n".join(q.ids.map(func(k): return Data.TOWERS[k].name)); shut = opens(tier) if tier > g.rank else ""
	elif id == "heap": var l: Array = Commanders.allies.map(func(a): return Alliance.short(a.who)) + g.run.decrees.map(func(k): return Data.DECREES[k].name); name_ = "In Force"; body = "" if spread else "\n".join(l); more = "%s: %s" % [by("Click", "Button: A"), "stack them" if spread else "show all"]
	elif id == "towers": name_ = "All Towers"; body = "What each is for\n" + by("Key: L", "Button: X")
	elif id.begins_with("decree_"): var d: Dictionary = Data.DECREES[id.trim_prefix("decree_")]; name_ = d.name; body = d.text
	elif id.begins_with("tier"): var t := int(id.right(1)); name_ = Data.TIERS[t]; body = "\n".join(tower_ids(t).map(func(k): return Data.TOWERS[k].name)); shut = opens(t) if t > g.rank else ""; cost = g.rank_cost() if t == g.rank + 1 else {}
	elif id == "rank": name_ = "Raise the Castle"; body = "Unlocks %s:\n%s" % [Data.TIERS[g.rank + 1], "\n".join(tower_ids(g.rank + 1).map(func(k): return Data.TOWERS[k].name))]; more = "Permanent. 1 worker."; cost = g.rank_cost()
	else: name_ = {"gold": "Gold", "wood": "Wood", "stone": "Stone", "mana": "Mana", "silver": "Grave Silver", "worker": "Workers", "hire": "Hire a Hand", "trader": "The Trader", "castle": "Your Castle", "banner": ("Night %s" if g.state in [g.DUSK, g.NIGHT] else "Day %s") % day_of(), "horn": "Sound the Horn", "speed": "Speed", "marshal": Commanders.ALL[g.commander].name}[id]; body = {"gold": "+%d a dawn\nMore: farms, mines, enemies" % g.dawn_gift().gold, "wood": "+%d a dawn\nMore: lumber camps" % g.dawn_gift().wood, "stone": "+%d a dawn\nMore: mines" % g.dawn_gift().stone, "mana": "From mana wells", "silver": "From the fallen and the dead\nBuys black towers and skills", "hire": "+1 worker, today only\n" + ("Price rises each time" if g.run else "Once a day, price rises"), "worker": "1 job a day each\nMore: farms",
		"trader": "Sells wood, stone, mana\nNo worker needed\n+%d gold per deal today" % g.rules().trader.more, "castle": "Repairs %d a dawn\nFalls at 0%s%s" % [(g.rules().mend if g.run else 10) + int(Skills.number(g, "mend", 0.0)), "\nArchers: stronger each night" if g.run else "", "\nTonight your towers take %d" % Deed.tolls(g) if g.state == g.BUILD and Deed.tolls(g) > 0 else ""], "banner": (still_to_come(true) if g.state in [g.DUSK, g.NIGHT] else "No time limit\n" + still_to_come(false)) + ("\n" + tonight_says() if g.run else ""), "horn": "Starts the night\n" + by("Key: Space", "Hold Y"), "speed": "1×, 2×, 3×\n" + by("Key: Tab", "Buttons: LB, RB"), "marshal": "You\n" + by("Key: B, skills", "X: skills")}[id]
	if id == "boss": more = Data.hoard_says(name_)
	if id == "castle" and g.state == g.BUILD and g.rank_cost(): more = "Raise the castle: %s\n%s" % [Data.TIERS[g.rank + 1], key_k()]; cost = g.rank_cost()
	if g.dearer(id): more = (more + " " if more else "") + "Next one: +%d gold" % g.dearer(id)
	if id.begins_with("tier"): body = holds(int(id.right(1)))
	elif id == "rank": body = "Unlocks %s:\n%s" % [Data.TIERS[g.rank + 1], holds(g.rank + 1)]
	if id in ["worker", "horn"]: body += idle_says()
	elif id == "stone" and g.run: body += ", idle workers"
	var top := col(tip_box, 0); text(top, name_, 25, PALE, serif); para(top, body, 17, Color("e4e6ee"))
	if takes: tells_job(id)
	if stats or takes and Tower.reach_of(id) > 0:
		var f := field(tip_box); var far: int = Tower.reach_of(id) if takes else 0; var beside: HBoxContainer = row(f, 8) if far > 0 and stats else null; var l: VBoxContainer = col(beside, 1) if beside else f
		var bare: Array = numbers_of(id, {}) if takes else stats; var law := Tower.law_of(id) if takes else {}; var w := 0.0
		for i in stats.size(): var n := stat(l, stats[i][0], stats[i][1]); w = maxf(w, wide_of(stats[i][0], 18, light_) + 5 + wide_of(stats[i][1], 20)); if i < bare.size() and stats[i][1] != bare[i][1] or stats[i][0] == "Reach" and law.get("range", 0) + law.get("reach", 0) > 0: n.add_theme_color_override("font_color", GOLD)          # raised by decrees and skills
		if far > 0: aim_picture(col(beside, 0) if beside else f, id, -1, far, Vector2(clampf(268.0 - w, 112.0, 160.0), 104) if beside else Vector2(276, 104)); if beside: l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.alignment = BoxContainer.ALIGNMENT_CENTER          # beside the numbers, not under them
	if more != "" or takes:
		var notes := col(tip_box, 1); if more != "": para(notes, more, 17, DIM)
		if takes: var q := row(notes, 12); text(q, hexes(takes) + (", level" if takes > 1 else ""), 17, DIM, light_); if g.state == g.BUILD and shut == "": text(q, "%s turn" % by("R", "X"), 17, GOLD, light_)
	if shut != "": para(tip_box, shut, 18, GOLD)
	if takes: var s_ := gifts_say(id); if s_: para(tip_box, s_, 17, GOLD)
	if not takes: for k: String in decree_says(id): para(tip_box, k, 17, GOLD)
	if Ways.arrows and faces.has(id) and faces[id].hues and (g.state != g.BUILD or not g.tactic_of(id)):          # (whoever has the choice: his road shines in the colour of his sign while one reads this)
		var q := row(tip_box, 3); for h in faces[id].hues: pic(q, "chevron", 24).modulate = Color(h, 1)
		text(q, "  Dotted line" if Data.FOES[who(id)].climb == Flight.FLY else "  By water" if Data.FOES[who(id)].climb == Swim.SWIM else "  Road: %s" % ", ".join(faces[id].hues.map(func(h): return Marks.name_of(h))), 18, PALE, light_)
	if cost and not (takes and shut != "") or Data.TOOLS.has(id):
		var r := row(tip_box, 14); r.custom_minimum_size.y = 28
		for k in cost: afford(price(r, k, cost[k], 20, 26), g.res.get(k, 0) >= cost[k])
		afford(price(r, "worker", 1, 20, 28), g.workers > 0)
	tip.modulate.a = 0; tip.visible = true; tip.reset_size(); await get_tree().process_frame
	if tip_for != id: return
	tip.reset_size(); var s := root.size; var at := at_hand() + Vector2(0, 30); var tail := false
	if cards.has(id) or id.begins_with("tier") or id.begins_with("page"): var b: Button = cards[id].b if cards.has(id) else tabs[int(id.right(1)) - 1].b if id.begins_with("tier") else near; at = Vector2(b.global_position.x + b.size.x / 2, s.y - (188 if g.tool == id else 170) - tip.size.y); tail = true
	elif near and is_instance_valid(near):
		var b := near.get_global_rect(); tail = b.position.y > s.y / 2; at = Vector2(b.get_center().x, b.position.y - tip.size.y - (26 if near != horn else 66) if tail else maxf(b.end.y, 66) + 14)
	var x := clampf(at.x - tip.size.x / 2, 14, s.x - tip.size.x - 14); var open_ := Rect2(info.position, info.size)
	if info.visible and Rect2(Vector2(x, at.y), tip.size).grow(6).intersects(open_): x = open_.position.x - tip.size.x - 12          # never one frame on top of the other
	tip.position = Vector2(x, at.y); tip_tail.position = Vector2(clampf(at.x, 60, s.x - 60) - tip_tail.size.x / 2, at.y + tip.size.y - 13)
	tip_tail.visible = tail and tip_tail.position.x > x + 14 and tip_tail.position.x < x + tip.size.x - 44; appear(tip, Vector2(0, 8), 0.14); appear(tip_tail, Vector2(0, 8), 0.14)
## In its help: what it is there for, and the traits it answers, each sign with its word.
func tells_job(id: String) -> void:
	var can: Array = Data.TOWERS[id].get("can", []) + Tower.law_of(id).get("can", []); var j: String = Shelf.job(id); var both := row(tip_box, 14); var q := row(both, 5); q.custom_minimum_size.y = 26; q.add_child(Shelf.Mark.of(j, 24.0)); text(q, Shelf.name_of(j), 17, Shelf.color_of(j).lerp(PALE, 0.35))
	Choices.signs(self, both, can + (["bite"] if Choices.shares(Data.TOWERS[id], Tower.law_of(id)) else []))
	if both.get_combined_minimum_size().x > tip_box.custom_minimum_size.x: var s := both.get_child(1); both.remove_child(s); tip_box.add_child(s)          # both in one line where there is room
func nudge(t: String, id := "") -> void:
	## a refusal: in red, for two seconds, beside the hexagon or the card it is about
	if g.marks.fresh.x > -900: g.marks.fresh = Vector2i(-999, -999); g.refresh_marks()
	if t == "": return
	offer = g.deals_for(wants) if wants else {}; wants = {}
	Diary.no(t); hint_card = id; hint.text = fold(t + (by(" T: %d gold", " X: %d gold") % offer.gold if offer else ""), id == "" and g.tool != ""); hint.add_theme_color_override("font_color", Color("fff0d8")); nudge_t = 2.4; nudge_age = 0.0; nudge_at = [g.tool, g.picked, g.hover, g.side]; hint_bg.set_meta("red", true); pop(hint_bg, 1.1)
	if offer: nudge_t = 4.5          # there is something to decide
	if offer or tip.visible and cards.has(tip_for): unsay()          # and it must be seen: under the help of a card no hint shows
## What an order cost that was refused for want of stores (set right before nudge), and what the trader asks for what is missing: {} or {"gold", "for"}.
var wants := {}
var offer := {}
func offered() -> bool: return not offer.is_empty() and nudge_t > 0.0 and g.can_trade() and g.res.gold >= offer.gold
var pick_b := {}                 ## the two cards of the next step in the open panel: "a", "b" -> its button (Choices)
var nexts := {}                  ## and the numbers that change with it: "dmg", "wait", "range" -> label
## A click on the castle's or the upgrade's button while it is asleep says why, as its key does.
func asleep(e: InputEvent, b: Button, order: Callable) -> void: if b.disabled and e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: order.call()
## T while the refusal shows: exactly the deals that are missing. The order itself the player gives again.
func buy_offer() -> void: var l: Array = offer["for"]; offer = {}; nudge_t = 0.0; for k: String in l: g.trade(k, true); if k == l[-1] and g.tool != "": g.refresh_marks()          # what is in the hand can stand there now
## Two sentences stand under each other, and beside a hexagon a long one is cut in two: a long bar would lie across the valley.
static func fold(t: String, about := false) -> String:
	if t.length() <= (32 if about else 48): return t
	var out := []
	for s: String in t.replace(". ", ".\n").split("\n"):
		if about and s.length() > 36:
			var k := 0; for i in s.length(): if s[i] == " " and absi(i * 2 - s.length()) < absi(k * 2 - s.length()): k = i
			s = s.left(k) + "\n" + s.substr(k + 1)
		out.append(s)
	return "\n".join(out)
## Beside a hexagon a hint wears a small plate with cut corners, elsewhere the pointed one.
func wear(about: bool, red: bool) -> void:
	var k := int(about) + int(red) * 2; if hint_bg.get_meta("wears", -1) == k: return
	hint_bg.set_meta("wears", k)
	if about:
		var b := StyleBoxFlat.new(); b.bg_color = Color("451020") if red else Color(NAVY, 0.94); b.set_corner_radius_all(11); b.corner_detail = 1; b.border_color = Color("d8a548"); b.set_border_width_all(2); b.shadow_color = Color(0.02, 0.03, 0.09, 0.38); b.shadow_size = 7; b.shadow_offset = Vector2(0, 3); b.content_margin_left = 17; b.content_margin_right = 17; b.content_margin_top = 6; b.content_margin_bottom = 8; hint_bg.add_theme_stylebox_override("panel", b)
	else: hint_bg.add_theme_stylebox_override("panel", Nine.make("hint_red" if red else "hint", [34, 4, 34, 7]))
func put_hint(about: bool) -> void:
	## what is said about one hexagon stands beside it where it hides least, a card's refusal above the card, everything else over the cards by day and at the lower edge by night
	var s := root.size; var red := nudge_t > 0; about = about and (g.w.h.has(g.hover) or g.marks.on.size() > 1) and not (red and cards.has(hint_card)); wear(about, red); thread.visible = about
	if not about: var box: Nine = hint_bg.get_theme_stylebox("panel"); var side := 52 if "\n" in hint.text else 34; if box.content_margin_left != side: box.content_margin_left = side; box.content_margin_right = side; box.content_margin_top = 4 if side == 34 else 8; box.content_margin_bottom = 7 if side == 34 else 12
	var w := hint_bg.get_combined_minimum_size(); hint_bg.size = w; var at := Vector2(s.x / 2 - w.x / 2, s.y - 56) if g.state in [g.DUSK, g.NIGHT] else Vector2(deck.get_global_rect().get_center().x - w.x / 2, s.y - (94 if low else 160) - w.y)
	if red and cards.has(hint_card): var b: Button = cards[hint_card].b; at = Vector2(b.global_position.x + b.size.x / 2 - w.x / 2, s.y - 200 + cards[hint_card].high - w.y - 10)
	elif about: hint_bg.position = beside(w).round(); return
	at.x = clampf(at.x, 12, s.x - w.x - 12)
	if info.visible and Rect2(at, w).intersects(info.get_global_rect()): at.x = info.global_position.x - w.x - 10
	hint_bg.position = at.round()
var thread := Control.new()      ## a fine line from the hint to the ground it is about
var line_ := [Vector2.ZERO, Vector2.ZERO]
var spot_for := []
var spot := Vector2.ZERO
var spot_side := 0
const AROUND := [Vector2(1, 0), Vector2(-1, 0), Vector2(1, -1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(0, 1), Vector2(0, -1)]
## The place next to the hexagons under the hand that hides least of the roads, gates, towers and the castle. It stays on its side as long as that side is no worse.
func beside(w: Vector2) -> Vector2:
	var eye: Camera3D = g.cam; var s := root.size; var key := [g.hover, g.side, hint.text, eye.global_position.snappedf(0.04), s, info.visible, low]
	if key == spot_for: return spot
	spot_for = key; var on: Array = g.marks.on if g.hover in g.marks.on else [g.hover]; var foot := Rect2(eye.unproject_position(g.marks.top(on[0])), Vector2.ZERO)
	for v: Vector2i in on: for i in 6: foot = foot.expand(eye.unproject_position(g.marks.top(v) + Marks.corner(i)))
	var body := foot
	if g.ghost and g.ghost.visible: body = body.expand(eye.unproject_position(g.ghost_at + Vector3(0, 3.7 if on.size() > 1 else 1.9, 0)))
	var whole := Rect2(12, 12, s.x - 24, s.y - 24); var near_ := whole.grow(9); var keep := []          # [a point on the screen, how much it matters]
	var road := {}; for r in g.marks.routes: for v: Vector2i in r[0]: road[v] = road.get(v, 0) + 1
	for v: Vector2i in road: var p := eye.unproject_position(g.board.over(v)); if near_.has_point(p): keep.append([p, float(road[v])])          # (what is not in the picture cannot be hidden)
	if g.marks.beam.visible: for k in 5: keep.append([eye.unproject_position(g.marks.beam_at + g.marks.beam_way * (k * 0.9 - 0.4)), 4.0])          # what the tower in the hand looks at stays in sight
	for n: Node3D in g.gates: for y in [0.2, 1.5]: keep.append([eye.unproject_position(n.position + Vector3(0, y, 0)), 5.0])
	for t: Tower in g.towers.values(): for y in [0.1, 0.85]: keep.append([eye.unproject_position(t.position + Vector3(0, t.top * y, 0)), 3.0])
	for v: Vector2i in g.works: keep.append([eye.unproject_position(g.board.over(v) + Vector3(0, 0.5, 0)), 2.0])
	for q in [Vector3(0, 0.5, 0), Vector3(-1.6, 1.5, 0), Vector3(1.6, 1.5, 0), Vector3(0, 2.6, 0), Vector3(0, 4.2, 0), Vector3(1.2, 0.5, 2.4)]: keep.append([eye.unproject_position(g.castle.position + q), 5.0])
	var taken: Array[Rect2] = [Rect2(0, 0, s.x, LINE + 14.0), orders.get_global_rect() if orders.is_visible_in_tree() else Rect2(), says.get_global_rect() if says.visible else Rect2(), note_b.get_global_rect() if note_b.visible else Rect2(), Rect2(0, s.y - 104, 108, 104), Rect2(s.x - 154, s.y - 142, 154, 142), Rect2(0, s.y - (94 if low else 158), s.x, 170)]
	if info.visible: taken.append(info.get_global_rect())
	taken.append(tally.box())
	if seals.visible: for c: Control in seals.get_children(): if c.visible: taken.append(c.get_global_rect())
	var least := INF
	for far in 3: for i in AROUND.size():
		var d: Vector2 = AROUND[i]; var gap: float = [24.0, 80.0, 150.0][far] * (1.0 if d.x * d.y == 0 else 0.75); var c := body.get_center() + d * (body.size / 2 + w / 2 + Vector2(gap, gap)); if d.y == 0: c.y = foot.get_center().y - w.y * 0.35
		if d == Vector2(0, 1): c.y = foot.end.y + w.y / 2 + gap * 0.6
		var r := Rect2(c - w / 2, w); var bad := far * 1.4 + i * 0.15 - (1.6 if i + far * 8 == spot_side else 0.0)
		if not whole.encloses(r): r.position = r.position.clamp(whole.position, whole.end - w); bad += 3.0
		if r.intersects(body.grow(4)): bad += 60.0
		if bad >= least: continue          # it only gets worse
		for t in taken: if r.intersects(t): bad += 40.0
		if bad >= least: continue
		var wide_ := r.grow(8); for k in keep: if wide_.has_point(k[0]): bad += k[1]; if bad >= least: break
		if bad < least: least = bad; spot = r.position; spot_side = i + far * 8
	var to := foot.get_center(); var from := to.clamp(spot, spot + w); var way := from - to; var edge := 1.0 / maxf(sqrt(pow(way.x / maxf(foot.size.x / 2, 1.0), 2) + pow(way.y / maxf(foot.size.y / 2, 1.0), 2)), 0.001); line_ = [from, to + way * minf(edge, 1.0)]; thread.queue_redraw(); return spot
func draw_thread() -> void:
	var a: Vector2 = line_[0]; var b: Vector2 = line_[1]; if a.distance_to(b) < 6.0: return
	thread.draw_line(a, b, Color(0.02, 0.03, 0.09, 0.55), 4.5, true); thread.draw_line(a, b, Color("e6b65a"), 2.0, true); thread.draw_circle(b, 4.0, Color("e6b65a"))
func line() -> Array:
	## what the hint says, its colour, and whether it is about the hexagon under the hand
	var v: Vector2i = g.hover; var t: String = g.tool; if g.pad and g.pad.note_t > 0.0: return [g.pad.note, GOLD, false]
	if g.state == g.BUILD:
		if dig_t > 0.0 and t == "" and g.workers > 0: return [by("F: raise land for more reach", "D-pad up: raise land for more reach"), GOLD, false]
		if t != "":
			if Alliance.is_seat(t): return [g.why if g.why != "" else "Place the house, free   %s turn" % by("R", "X"), BAD if g.why != "" else PALE, g.w.h.has(v)]
			if t in Data.TOWER_IDS and g.hits >= 0 or g.w.h.has(v) or g.why != "":
				if g.marks.is_fresh(v): return ["Building. %s left" % ("1 worker" if g.workers == 1 else "%d workers" % g.workers), GOLD, true]
				if g.why != "": return [g.why + ("   %s turn" % by("R", "X") if g.why.begins_with("Front must") and g.turns_help(g.tool, [v]) else fit_says()), BAD, true]
				if t == "raise": return ["Raise to %s%s" % [land(v, 1).to_lower(), height(v, 1)], PALE, true]
				if t == "lower": return ["Lower to %s%s" % [land(v, -1).to_lower(), height(v, -1)], PALE, true]
				if Data.TOWERS.has(t): 
					var rock := ", %d extra stone" % footing(v) if footing(v) > 0 else ""
					var tail := "\nHeight: +%d reach" % g.lifted if g.lifted > 0 else ""; var turn := "   %s turn" % by("R", "X")
					if g.hits == 0 and Data.TOWERS[t].kind == "pour": return ["No road below it%s\n%s%s%s" % [turn, land(v), height(v), rock], GOLD, true]
					if g.hits == 0 and Data.TOWERS[t].kind == "summon": return ["Not their road tonight%s\n%s%s%s" % [turn, land(v), height(v), rock], GOLD, true]
					if g.hits == 0 and Data.TOWERS[t].kind in Tower.CLOSE and not Data.TOWERS[t].has("sees"): return ["No road in reach%s\n%s%s%s\nMelee: road within %s" % [turn, land(v), height(v), rock, "1 level" if Data.TOWERS[t].range < 2 else "2 levels"] + Sites.hint(g, t, v, g.side), GOLD, true]
					var more: String = "".join(g.run.gifts_at(t, v).keys().map(func(k): return "\n" + Growth.SAY[k]) + decree_says(t, g.w.h[v]).slice(decree_says(t).size()).map(func(k): return "\n" + k)) if g.run else ""          # and what is decreed for ground as high as this
					more += Sites.hint(g, t, v, g.side)
					if g.hits == 0: return ["No road in reach%s\n%s%s%s%s" % [turn if Tower.fan_of(Data.TOWERS[t]) < 360 or not g.turned else "", land(v), height(v), rock, more], GOLD, true]
					var held: int = Drill.holds(g, t, Hex.stand(Data.shape(t), v, g.side), g.side) if Data.TOWERS[t].kind == "summon" else g.hits
					return ["%s%s\n%s%s%s%s%s" % ["%s %d road hexagon%s" % ["Soldiers hold" if Data.TOWERS[t].kind == "summon" else "Hits", held, "" if held == 1 else "s"], "" if g.turned else turn, land(v), height(v), rock, tail, more], PALE, true]
			if Data.WORKS.has(t) and g.w.h.has(v): return ["%s each dawn" % brings_say(t, v), PALE, true]
			return [by("R turn   Right-click cancel", "X turn   B cancel") if Data.TOWERS.has(t) else by("Right-click cancel", "B cancel"), PALE, false]
		if Alliance.waits(g): return [by("Space: place the house of your ally", "Hold Y: place the house of your ally"), GOLD, false]
		if tier > reach_() and tier_t > 0.0 and deck.get_meta("build", false): return [opens(tier), GOLD, false]
		if not g.run and g.day == 0 and first_words() != "": return [first_words(), GOLD, false]
		if g.w.h.has(v) and rest > 0.35 and not g.w.occ.has(v): var tells: String = g.growth.about(v) if g.growth else ""; return [place(v) + (height(v) if g.w.feat.get(v, "") != "site" else "") + (". " + tells if tells else ""), PALE, true]          # with empty hands the land keeps quiet until one looks at it
		if tier > reach_() and deck.get_meta("build", false): return [opens(tier), GOLD, false]
		if g.workers <= 0 and knows("horn") < 3 and not (g.towers.has(g.picked) or g.works.has(g.picked)): return ["No workers left today. " + by("Space: sound the horn", "Hold Y: sound the horn"), GOLD, false]
		return [swing_says(), GOLD, false] if not g.swung and g.day < 2 else ["", PALE, false]
	if g.state == g.NIGHT and t == "" and g.day == 0 and g.night_t < 12.0 and not g.swung: return [swing_says(), GOLD, false]
	if g.state == g.NIGHT and not g.stats.has("nightly") and knows("nightly") < 2 and not g.towers.has(g.picked) and could_better(): return [by("Click a tower: upgrade", "A on a tower: upgrade"), GOLD, false]
	return ["", PALE, false]
## What the player has done by himself so often that no line has to say it any more. Kept with the view, so a new run does not begin with it again.
static var learned := {}
static func knows(k: String) -> int: return learned.get(k, 0)
func learn(k: String) -> void: if not g.quiet and knows(k) < 9: learned[k] = knows(k) + 1; g.keep_view()
## The first day of all: what a newcomer has to know stands there with empty hands, one thing after the other, each until it was done or read. (How a tower is turned is said while one is in the hand.)
const FIRST := [["A job takes a worker", 14.0], ["High ground: up to +3 reach", 9.0], ["Roads and water are fixed", 9.0]]
var first_t := 0.0
func first_words() -> String:
	var t := first_t; for q: Array in FIRST: if t < q[1]: return q[0]
	else: t -= q[1]
	return ""
## A large tower that does not lie right: which turn would, where the hand is now.
func fit_says() -> String: var n: int = g.turns_to_fit() if g.red and not g.why.begins_with("Front must") else 0; return "\n%s%s: fits" % [by("R", "X"), "" if n == 1 else " %d times" % n] if n else ""
## By night: does the gold reach for a better tower somewhere? Looked at twice a second, and said until it was done once.
var rich := [-1, false]
func could_better() -> bool:
	var now := floori(clock * 2.0); if rich[0] != now: rich = [now, g.towers.values().any(func(t): return not t.d.has("seat") and t.lvl < g.best_level() and g.short_of(g.up_cost(t)) == "")]
	return rich[1]
## The gold of the night comes in while the panel is open: its cards wake up as soon as they can be paid.
func wake_picks() -> void:
	if g.state != g.NIGHT or not info.visible or pick_b.is_empty(): return
	var t: Tower = g.towers.get(g.picked); if t and pick_b.a.disabled == (t.owes() > 0 or g.short_of(g.up_cost(t)) == ""): inspect()
## Once in a run, to whoever has a worker left and has held nothing for six seconds. Whoever had the spade in his hand knows it already.
var bare_t := 0.0
var dig_t := 0.0             ## so long yet the hint says it
func dig_tells(dt: float) -> void:
	dig_t -= dt; bare_t = bare_t + dt if g.run and knows("dug") < 2 and g.state == g.BUILD and g.tool == "" and g.workers > 0 and not modal() else 0.0
	if g.tool == "raise": if not g.stats.has("dug"): learn("dug")
	if g.tool == "raise": g.stats.dug = true
	if bare_t >= 6.0 and not g.stats.has("dug"): g.stats.dug = true; dig_t = 9.0
var told := {}               ## the numbers that stand there now: words are only made anew when they change
## A bar glides to its number and is there at last: else it would be drawn anew in every frame of a night.
static func follow(b: ProgressBar, to: float, k: float) -> void:
	if b.value != to: var x := lerpf(b.value, to, k); b.value = x if absf(x - to) > 0.02 else to
func tick(dt: float) -> void:
	if g.state == g.TITLE: return
	clock += dt; tier_t -= dt; var away: bool = g.state in [g.DUSK, g.DAWN, g.OVER]
	if away != aside:
		aside = away
		for k in [[top, -70.0], [stores, -190.0], [tonight, -110.0]]: k[0].offset_transform_enabled = true; tw().tween_property(k[0], "offset_transform_position", Vector2(0, k[1] if away else 0.0), 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
		var gone: bool = g.state == g.OVER
		for c: Control in [portrait, speed_b, horn, seals]: c.offset_transform_enabled = true; tw().tween_property(c, "offset_transform_position", Vector2(0, 280 if gone else 0), 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)          # the end window stands alone
	sink_deck(dt); wake_picks(); if asks: decree_soon()
	if root.size != size_was: place_deck(); seat_line()
	count_left(); band.modulate.a = maxf(big.modulate.a if big.visible and big.text != "" else 0.0, big_sub.modulate.a if big_sub.visible else 0.0)
	band_age += dt
	if band.modulate.a > 0:          # it unrolls from the middle, then the words stand on it
		var tall := (200.0 if big_low.text == "" else 236.0) if big.text != "" else 84.0; var full := maxf(maxf(big.size.x if big.text != "" else 0.0, maxf(big_sub.size.x, big_low.size.x if big_low.text != "" else 0.0)) + (300.0 if big.text != "" else 150.0), 640.0 if big.text != "" else 0.0); var w := full if still else lerpf(full * 0.62, full, 1.0 - pow(1.0 - clampf(band_age / 0.4, 0, 1), 3)); band.position = Vector2((root.size.x - w) / 2, 142 if big.text != "" else 240); band.size = Vector2(w, tall)
	for k in nums:
		var has_: int = g.res.get(k, 0); shown[k] = move_toward(shown[k], has_, dt * maxf(60, absf(shown[k] - has_) * 6)); if still: shown[k] = float(has_)
		var whole := roundi(shown[k]); if whole == told.get(k, -1): continue
		told[k] = whole; nums[k].text = str(whole) if whole < 10000 else "%.1fk" % (whole / 1000.0)          # late in fifty nights: five figures would run into the next coin
		if (whole >= 1000) != nums[k].get_meta("long", false): nums[k].set_meta("long", whole >= 1000); nums[k].add_theme_font_size_override("font_size", 20 if whole >= 1000 else BIG[int(small)])          # four figures would touch the next coin
	follow(hp_bar, g.hp, 1.0 if still else minf(1, dt * 10)); if ceili(g.hp) != told.get("hp", -1): told.hp = ceili(g.hp); hp_num.text = str(told.hp)
	var low: bool = g.hp <= 35.0
	if low != hp_bar.get_meta("low", false): hp_bar.set_meta("low", low); paint_bar(hp_bar, "low" if low else "life"); hp_num.add_theme_color_override("font_color", Color("ffb3a2") if low else PALE)
	if low and g.state == g.NIGHT: hp_medal.offset_transform_enabled = true; hp_medal.offset_transform_scale = Vector2.ONE * (1.06 + 0.06 * sin(clock * 7.0))
	if g.state in [g.DUSK, g.NIGHT]: wave_bar.max_value = maxi(1, g.total); follow(wave_bar, g.slain + g.through, 1.0 if still else minf(1, dt * 8)); if wave_bar.visible and banner_sub.text != slain(): banner_sub.text = slain(); size_banner()
	move_cards(dt); turn_glyphs(); tally.tick(dt); scouts.tick(dt)
	watch_note(dt)
	if absf(dark - g.night) > 0.01:
		dark = g.night; var c := Color.WHITE.lerp(Color(0.80, 0.84, 0.96), dark); framed = framed.filter(func(x): return is_instance_valid(x) and not x.is_queued_for_deletion())
		for x: Control in framed: x.self_modulate = c
		for q in cards.values() + faces.values(): q.m.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))
	if horn.visible:
		var call: float = 1.0 if g.workers <= 0 else 0.0; horn_glow.modulate.a = move_toward(horn_glow.modulate.a, call * (0.85 + 0.15 * sin(clock * 3.0)), 1.0 if still else dt * 2.0); if still: call = 0.0
		horn_pic.rotation = sin(clock * 9.0) * 0.05 * call * maxf(0, sin(clock * 1.6)); horn_pic.scale = Vector2.ONE * (1.05 if horn.is_hovered() else 1.0)      # no hands left: the horn glows and stirs
	if is_pad and horn.visible: for c: Control in horn_signs: c.modulate.a = 0.35 if g.towers.has(g.picked) else 1.0          # with a tower chosen Y makes that one better
	nudge_t -= dt; nudge_age += dt; rest += dt
	dig_tells(dt); if not g.run and g.day == 0 and g.state == g.BUILD and g.tool == "" and not modal(): first_t = maxf(first_t + dt, FIRST[0][1] if not g.towers.is_empty() else 0.0)
	if g.hover != rest_at: rest_at = g.hover; rest = 0.0; if not g.marks.is_fresh(g.hover): g.marks.fresh = Vector2i(-999, -999)
	if nudge_t > 0 and (g.tool != nudge_at[0] or g.picked != nudge_at[1] or ((g.hover != nudge_at[2] or g.side != nudge_at[3]) and nudge_age > 0.4 and not (offer and g.tool == ""))): nudge_t = 0.0          # the player has moved on
	info_wait -= dt
	if dealt_num and info.visible and g.towers.has(g.picked): var d := "%d" % g.towers[g.picked].dealt; if d != dealt_num.text: dealt_num.text = d
	if ask_t > 0: ask_t -= dt; if ask_t <= 0 and is_instance_valid(down_b): down_b.text = down_b.get_meta("words"); dress_down("normal")
	var about: bool = g.tool != ""
	if nudge_t <= 0:
		var l := line(); hint.text = fold(l[0], l[2]); if hint.get_theme_color("font_color") != l[1]: hint.add_theme_color_override("font_color", l[1])          # setting it draws the words anew
		about = l[2]
		if hint_bg.get_meta("red", false):
			hint_bg.set_meta("red", false); hint_card = ""
			for id in cards: if cards[id].on and cards[id].over and not tip.visible: say(id)          # the help comes back when the refusal has been read
	hint_bg.visible = hint.text != "" and not modal() and g.state != g.OVER and not (tip.visible and cards.has(tip_for))
	if hint_bg.visible: put_hint(about)
	else: thread.visible = false
	if offer and not hint_bg.visible: nudge_t = 0.0          # the help of a card lies over it: T is only a price while one can read it

# ---------------------------------------------------------------- the decrees of a run (Data.DECREES, Run.dealt)
var asks := false                ## this morning one is to be picked: the window opens as soon as the words of the morning have faded
var decree_w: Control            ## that window
var seals: Control               ## what holds: small medals beside the marshal, two and more of them in a stack
var heap: Button                 ## lies over the stack, or stands where it was: a click spreads the medals out or gathers them again
static var spread := false       ## (kept with the view)
func ask_decree() -> void: asks = g.run != null and (g.run.owes_pick() or Alliance.homeless(g) != "")
func decree_soon() -> void:
	if not g.run or g.state != g.BUILD: asks = false; return
	if modal() or band.modulate.a >= 0.01 or band_age <= 0.6 or not g.soon.is_empty() or g.leaving: return
	if g.run.owes_pick(): decree(); return
	asks = false; if g.tool == "": Alliance.housed(g)          # everything is picked: now his house
## Three of them, one under the other. There is no way round it: Esc leads to the pause menu, and from there back to it.
func decree() -> void:
	if g.run and g.run.calls: Alliance.open(self); return          # first who comes, then what holds
	if not g.run or g.run.asked.is_empty(): return
	unsay(); g.hold(""); asks = true; var c := open(700, false, "panel", 9); decree_w = window; window.add_theme_stylebox_override("panel", Nine.make("panel", [44, 22, 44, 40])); c.custom_minimum_size.x = 740 if small else 700
	centred(text(c, "A decree", 40, PALE, serif)); golden(space(c, 0, 10), 1.3); centred(para(c, "Pick one. Permanent.", 18, DIM)); space(c, 0, 8); var since := Time.get_ticks_msec()
	for id: String in g.run.asked:
		var d: Dictionary = Data.DECREES[id]; var b := button(c, "", 24, "blue"); b.custom_minimum_size.y = 114; emblem(b, d.icon, Vector2(98, 99), 1.1); var n := text(b, d.name, 28, GOLD, serif); n.position = Vector2(180, 18); var l := text(b, d.text, 22, PALE, light_); l.position = Vector2(180, 56)
		b.pressed.connect(func(): if Time.get_ticks_msec() - since > 600: decreed(id))          # it opens where he may just be clicking on the land
		if not first_b: first_b = b
	others_b = null; if Reroll.can(g.run): others_b = Reroll.button(self, c, other_decrees); others_b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; key_on(others_b, "N")
var others_b: Button             ## three others for gold (Reroll), once a morning
func other_decrees() -> void:
	if not Reroll.decrees(g.run): return
	g.put_aside(); decree(); g.sfx.play("portal", -12); changed()
## The small picture of a building standing on its ground, or of what it brings; at = the middle of its foot.
func emblem(par: Control, n: String, at: Vector2, k: float) -> TextureRect:
	var s := sprite(par, n, Vector2.ZERO, k if n.begins_with("chip_") else k * 1.6); s.position = at - Vector2(s.size.x / 2, s.size.y if n.begins_with("chip_") else s.size.y * 1.06); return s
func decreed(id: String) -> void:
	g.run.enact(id); asks = Alliance.homeless(g) != ""; close(); g.sfx.play("horn", -10); g.put_aside(); seat_decrees(); g.refresh_marks(); changed()
	if medals(): pop(medals()[-1], 1.6)
	if torn_: g.start_night(); return          # he had left in this night and has used up his second try: it only waited for the pick (a run from before the decrees)
	for t: Tower in g.towers.values(): if Tower.touches(Data.DECREES[id], t.id, g.w.h[t.cell]): g.fx.ring(t.position, Color(1, 0.85, 0.4), 1.8 * t.wide(), 0.9)          # one sees whom it helps
## What is decreed for a tower or a work, in words; height = of the ground it stands on.
static func law_says(d: Dictionary) -> String: return against(d.vs) if d.has("vs") else d.text.get_slice(": ", 1)          # ("Flyers: +40% damage" must not become "+40% damage")
func decree_says(id: String, height_ := 0) -> Array:
	var o := []; for d: Dictionary in Tower.laws: if d.has("who") and Tower.touches(d, id): o.append("%s: %s" % [d.name, law_says(d)])
	for d: Dictionary in Tower.laws: if not d.has("who") and Tower.touches(d, id, height_): o.append("%s: %s" % [d.name, law_says(d)])
	return o
## Whom a decree helps has his name in gold on his card.
func gild() -> void:
	if not g.run: return
	for id: String in cards:
		var c: Dictionary = cards[id]; var dear := Tower.laws.any(func(d): return Tower.touches(d, id)); if c.get("dear", false) != dear: c.dear = dear; c.was.erase("look"); c.pose = -1          # move_cards colours it
## One above the other beside the marshal; on the Deck, where he makes room, above the signs of LB and RB. By day: that is when one builds by them; by night the place belongs to the signs of the enemies.
const ROW := 7                   ## medals one above the other; a long run has up to fourteen of them, so there is a second row beside the first
func seat_decrees() -> void:
	if not seals: seals = Control.new(); root.add_child(seals); root.move_child(seals, deck.get_index() + 1); seals.mouse_filter = Control.MOUSE_FILTER_IGNORE; fix(seals, Control.PRESET_BOTTOM_LEFT, Vector2.ZERO)
	var l: Array = Commanders.allies.map(func(a): return "ally_" + a.who) + (g.run.decrees if g.run else [])
	if l != seals.get_meta("of", []):
		seals.set_meta("of", l.duplicate()); heap = null; for c in seals.get_children(): seals.remove_child(c); c.queue_free()
		for id: String in l:
			var m := space(seals, 64, 60); framed.append(sprite(m, "medal", Vector2(-31.7, -29), 1.18))
			if id.begins_with("ally_"): Alliance.medal(self, m, id.trim_prefix("ally_")); continue
			var e := emblem(m, Data.DECREES[id].icon, Vector2(32, 50), 0.52); helps(m, "decree_" + id)
			if Data.DECREES[id].icon.begins_with("chip_"): var a := AtlasTexture.new(); a.atlas = e.texture; a.region = Rect2(Vector2.ZERO, e.texture.get_size() * Vector2(1, 0.84)); e.texture = a; e.size.y *= 0.84; e.position.y = 53 - e.size.y          # its tower and the grass; the earth below would fill the medal
			else: e.position = Vector2(32, 36.5) - e.size * Vector2(0.5, 0.53)
		if l.size() > 1: make_heap(l.size())
	seals.visible = deck.get_meta("build", false)
	var foot := [182, 182] if small else [74, 218]; var up := [ROW, ROW]          # the first column begins beside the marshal, the others above the bar
	if tally and tally.visible and tally.out < 1.0 and tally.back.size.x > (200.0 if small else 174.0): up = foot.map(func(f): return mini(ROW, maxi(1, floori((root.size.y - f - tally.position.y - tally.back.size.y - 6) / 66.0) + 1)))          # so many fit under the open board of damage, the others stand beside them
	var at := func(i: int) -> Vector2: var j: int = i - up[0]; return Vector2(20.0 if small else 106.0, -foot[0]) + (Vector2(0, -66 * i) if j < 0 else Vector2(66 * (1 + j / up[1]), foot[0] - foot[1] - 66 * (j % up[1])))
	var all := medals(); var loose := Alliance.homeless(g) != ""; seals.set_meta("loose", loose)          # an ally without a house waits for a click on his own medal: then none lies under another
	var flat := heap != null and not spread and not loose; if heap: heap.visible = not loose; heap.position = at.call(0) + Vector2(0, -10); heap.get_node("Gather").visible = not flat; heap.get_node("Count").visible = flat
	for i in all.size():
		var c: Control = all[i]; var under := all.size() - 1 - i if flat else 0; c.visible = under < 3; c.modulate = Color.WHITE.darkened(0.24 * under)
		c.position = at.call(0) + Vector2(5, -5) * under if flat else at.call(i + int(heap != null and not loose))
func medals() -> Array: return seals.get_children().filter(func(c): return c != heap) if seals else []
## The newest medal lies on top, the edges of two more look out behind it, and a number says how many there are. Spread out, the place of the stack has an arrow that gathers them.
func make_heap(n: int) -> void:
	heap = Button.new(); heap.name = "Heap"; heap.flat = true; heap.focus_mode = Control.FOCUS_NONE; heap.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND; seals.add_child(heap); heap.size = Vector2(74, 70)
	for s: String in ["normal", "hover", "pressed", "focus"]: heap.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	var to := space(heap, 64, 60); to.name = "Gather"; to.position = Vector2(0, 10); framed.append(sprite(to, "medal", Vector2(-31.7, -29), 1.18)); var a := space(to, 64, 60)
	a.draw.connect(func(): for q: Array in [[2.0, Color(0.02, 0.03, 0.09, 0.55)], [0.0, GOLD]]: a.draw_polyline(PackedVector2Array([Vector2(20, 25 + q[0]), Vector2(32, 38 + q[0]), Vector2(44, 25 + q[0])]), q[1], 6.0, true))
	var c := Panel.new(); c.name = "Count"; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; heap.add_child(c); c.position = Vector2(41, 44); c.size = Vector2(27, 27); var b := StyleBoxFlat.new(); b.bg_color = NAVY; b.border_color = GOLD; b.set_border_width_all(2); b.set_corner_radius_all(14); c.add_theme_stylebox_override("panel", b)
	var l := centred(text(c, str(n), 17)); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.offset_top = 1
	helps(heap, "heap"); heap.pressed.connect(heap_up)
func heap_up() -> void:
	spread = not spread; g.sfx.play("click", -12, 1.1 if spread else 0.9); unsay(); seat_decrees(); g.keep_view(); var all := medals()
	if spread: for i in all.size(): slide(all[i], heap.position + Vector2(0, 10) - all[i].position, 0.012 * i, 0.26)
	else: pop(all[-1], 1.12)
