extends Control
## The board of damage at the left edge (N, X on the pad): by night which tower has dealt the most since the horn, by day how the last night ended. Every tower is a row of its own.
## Nothing is counted here. The number is the tower's own (Tower.dealt since the horn), the one the match log writes down too; what has no tower, the castle's bowmen and the commander's skills, has one row together (Game.unowned).
## Pointing at a row shows that tower and its reach on the land (Game.glance), a click flies there and picks it.
const Shelf := preload("res://scripts/shelf.gd")
const ROWS := 6
const TALL := 33.0               ## a row
const HEAD := 33.0
const CHIP := 38.0               ## one of the helpers
const BEAT := 0.5                ## so often it is looked at anew, in seconds
const LEAD := 1.05               ## by night a row only goes past another one with so much more: two that are level do not change places all the time
static var open := false         ## one small line until he opens it: the player's choice, kept with the view (Game.keep_view)
var g: Node3D
var h: Hud
var back: Panel
var head: Button
var name_l: Label
var when_l: Label
var arrow: Control
var key_: Control
var more_l: Label                ## the towers under the sixth,
var more_n: Label
var help_l: Label                ## and those whose work is not damage
var rows := {}                   ## key of a tower -> Row; the castle is under Game.NOWHERE
var chips := {}                  ## key -> Chip
var spare := {}                  ## rows and chips that are out of sight for now: making one anew costs a millisecond. Gone with the night.
var order := []                  ## who stands where, best first
var beat := 0.0
var out := 1.0                   ## 1 = away beyond the edge
var was := -1                    ## the state of the game it was drawn for
var moving := false
var wide := 236.0
var tall := HEAD

# ------------------------------------------------------------------ the numbers
## One row a tower: {"at", "id", "lvl", "n": damage, "got": what it brought}.
static func live(g_: Node3D) -> Array:
	var o := []; for t: Tower in g_.towers.values(): o.append({"at": t.key(), "id": t.id, "lvl": t.lvl, "n": t.dealt - t.get_meta("horn", t.dealt), "got": {}})
	if g_.unowned >= 1.0: o.append({"at": g_.NOWHERE, "id": "", "lvl": 0, "n": g_.unowned, "got": {}})
	return o
## The night is over: this is kept, with the run too. What a tower brings in the morning is known by now (Deed.brings), and the Parliament counts its fines.
static func count(g_: Node3D) -> Array:
	var o := live(g_); for r: Dictionary in o:
		r.n = roundi(r.n); var t: Tower = g_.towers.get(r.at); if not t or not t.deed: continue
		var b: Dictionary = t.deed.brings(); for k: String in b: if int(b[k]) > 0: r.got[k] = int(b[k])
		var fines: int = t.deed.get("fines") if t.deed.get("fines") != null else 0; if fines > 0: r.got.gold = r.got.get("gold", 0) + fines
	o.sort_custom(func(a, b): return a.n > b.n); return o
## 834, 1.2k, 12.4k, 124k, 1.2M
static func short(n: float) -> String:
	var i := roundi(n); if i < 1000: return str(i)
	return "%.1fk" % (floori(i / 100.0) / 10.0) if i < 100000 else "%dk" % (i / 1000) if i < 1000000 else "%.1fM" % (floori(i / 100000.0) / 10.0)
## Is something else than damage its work? Then no hit is no reproach.
static func helps(id: String) -> bool: return id != "" and Shelf.job(id) != "damage"
## Who stands where. calm: they stay as they were (before), only who is clearly better goes past.
static func rank(l: Array, before: Array, calm: bool) -> Array:
	var n := {}; for r: Dictionary in l: if r.n >= 1.0: n[r.at] = r.n
	var o := before.filter(func(k): return n.has(k)) if calm else []; var new := n.keys().filter(func(k): return not k in o); new.sort_custom(func(a, b): return n[a] > n[b]); o.append_array(new)
	for i in range(1, o.size()):
		var j: int = i; while j > 0 and n[o[j]] > n[o[j - 1]] * (LEAD if calm else 1.0): var k: Variant = o[j]; o[j] = o[j - 1]; o[j - 1] = k; j -= 1
	return o

# ------------------------------------------------------------------ the board
func setup(hud: Hud) -> void:
	h = hud; g = hud.g; name = "Tally"; wide = 262.0 if Hud.small else 236.0; mouse_filter = Control.MOUSE_FILTER_IGNORE; visible = false; position = Vector2(8, Hud.LINE + 54)
	back = Panel.new(); var b := StyleBoxFlat.new(); b.bg_color = Color(Hud.NAVY, 0.80); b.set_corner_radius_all(9); b.corner_detail = 1; b.border_color = Color(Hud.GOLD, 0.35); b.set_border_width_all(1); back.add_theme_stylebox_override("panel", b); add_child(back); h.framed.append(back)          # as the words about tonight, over on the right
	head = plain(self); head.size = Vector2(wide, HEAD); name_l = h.text(head, "Damage", 20, Hud.PALE, h.serif); name_l.position = Vector2(12, 3); when_l = h.text(head, "", 16, Hud.DIM, h.light_); when_l.position = Vector2(12 + h.wide_of("Damage", 20, h.serif) + 8, 7)
	key_ = h.sprite(head, "key", Vector2.ZERO, 0.74); var l := h.centred(h.text(key_, "N", 15)); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.offset_top = 2; h.sign_on(key_, l, "N")
	arrow = h.space(head, 12, 12); arrow.size = Vector2(12, 12); arrow.draw.connect(func(): arrow.draw_colored_polygon(PackedVector2Array([Vector2(0, 3), Vector2(12, 3), Vector2(6, 10)]) if open else PackedVector2Array([Vector2(3, 0), Vector2(10, 6), Vector2(3, 12)]), Hud.DIM))
	head.pressed.connect(fold); more_l = h.text(self, "", 16, Hud.DIM, h.light_); more_n = h.text(self, "", 16, Hud.DIM); more_n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; help_l = h.text(self, "", 16, Hud.DIM, h.light_)
## A button without a face of its own: it only grows a little lighter under the hand.
static var _look: Theme
static func plain(par: Node) -> Button:
	if not _look:
		_look = Theme.new(); var lit := StyleBoxFlat.new(); lit.bg_color = Color(1.0, 0.86, 0.5, 0.15); lit.set_corner_radius_all(6)
		for s in ["normal", "disabled", "focus", "hover", "pressed"]: _look.set_stylebox(s, "Button", lit if s in ["hover", "pressed"] else StyleBoxEmpty.new())
	var b := Button.new(); b.focus_mode = Control.FOCUS_NONE; b.theme = _look
	par.add_child(b); return b
## A tower's small picture without the earth under it; the castle and the house of an ally have theirs.
static var _pics := {}
static var _asked := {}
func pic_name(id: String, lvl: int) -> String: return h.castle_pic() if id == "" else Castle.pic(Data.TOWERS[id].seat, lvl) if Data.TOWERS[id].has("seat") else "chip_" + id
## Read from the disk on the side, before the first of them is wanted: one after the other in the middle of a fight would be felt.
func fetch() -> void:
	for t: Tower in g.towers.values(): var n := "chip_" + t.id; var p := "res://assets/ui/%s.png" % n; if not Nine._pics.has(n) and not _asked.has(n) and ResourceLoader.exists(p): ResourceLoader.load_threaded_request(p); _asked[n] = p
func pic_of(id: String, lvl: int) -> Texture2D:
	var n := pic_name(id, lvl); if _asked.has(n): Nine._pics[n] = ResourceLoader.load_threaded_get(_asked[n]); _asked.erase(n)
	if not Nine.pic(n): n = "chip_scaffold" if Nine.pic("chip_scaffold") else "scaffold"
	if not _pics.has(n): var a := AtlasTexture.new(); a.atlas = Nine.pic(n); var s := a.atlas.get_size(); a.region = Rect2(s.x * 0.05, s.y * 0.1, s.x * 0.9, s.y * 0.68); _pics[n] = a
	return _pics[n]
func picture(par: Control, id: String, lvl: int, at: Rect2) -> TextureRect:
	var t := TextureRect.new(); t.texture = pic_of(id, lvl); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; par.add_child(t); t.position = at.position; t.size = at.size; return t
class Row extends RefCounted:
	var b: Button; var pic: TextureRect; var name_: Label; var num: Label; var fill: ColorRect; var got: HBoxContainer
	var y := 0.0; var to := 0.0; var part := 0.0; var part_to := 0.0; var gone := false; var said := ""; var id := ""; var lvl := -1; var brought := {}
func row_for(r: Dictionary) -> Row:
	var x := Row.new(); x.b = plain(self); x.b.size = Vector2(wide - 8, TALL); x.b.position.x = 4; x.b.modulate.a = 0.0; x.id = r.id; x.pic = picture(x.b, r.id, r.lvl, Rect2(1, -1, 36, 35)); x.name_ = h.text(x.b, "", 16, Hud.PALE); x.name_.position = Vector2(41, 3); x.name_.clip_text = true; x.name_.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	x.num = h.text(x.b, "", 17, Hud.PALE); x.num.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; x.got = h.row(x.b, 1); x.got.position.y = 3
	for k in 2: var c := ColorRect.new(); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.position = Vector2(42, 26); c.size = Vector2(wide - 8 - 42 - 8, 4); c.color = [Color(0.45, 0.55, 0.85, 0.20), Color("e6b04a") if r.id else Color("9db4e8")][k]; x.b.add_child(c); x.fill = c
	x.b.mouse_entered.connect(point.bind(r.at)); x.b.mouse_exited.connect(unpoint.bind(r.at)); x.b.pressed.connect(go.bind(r.at)); return x
func chip_for(r: Dictionary) -> Button:
	var b := plain(self); b.size = Vector2(CHIP - 2, 38); picture(b, r.id, r.lvl, Rect2(2, 0, CHIP - 6, 34)); var m: Control = Shelf.Mark.of(Shelf.job(r.id), 18.0); b.add_child(m); m.position = Vector2(CHIP - 20, 18)
	b.mouse_entered.connect(point.bind(r.at)); b.mouse_exited.connect(unpoint.bind(r.at)); b.pressed.connect(go.bind(r.at)); return b
## Looks at the numbers anew and says who goes where. calm: by night.
func look(calm: bool) -> void:
	var night: bool = g.state == g.NIGHT; var l: Array = live(g) if night else g.tally; var of := {}; var all := 0.0; for r: Dictionary in l: of[r.at] = r; all += r.n
	if not pointed() or not calm or order.any(func(k): return not of.has(k)): order = rank(l, order, calm)          # under the hand nothing changes places
	var top := order.slice(0, ROWS); var idle: Array = l.filter(func(r): return r.n < 1.0 and r.id != "" and not helps(r.id) and not Data.TOWERS.get(r.id, {}).has("seat")); if order or not night: while top.size() < ROWS and idle: top.append(idle.pop_front().at)
	var best: float = maxf(1.0, of[top[0]].n) if top else 1.0
	for k: Variant in rows.keys():
		var x: Row = rows[k]; if of.has(k) and of[k].id != x.id: x.b.queue_free(); rows.erase(k)          # another tower stands there now
		elif not k in top: x.gone = true
	for i in top.size():
		var r: Dictionary = of[top[i]]; var new: bool = not rows.has(r.at); if new: var had: Variant = spare.get(r.at); spare.erase(r.at); rows[r.at] = had if had and had.id == r.id else row_for(r); rows[r.at].b.visible = open; if had and had.id != r.id: had.b.queue_free()
		var x: Row = rows[r.at]; x.to = HEAD + i * TALL; if new or x.gone and x.b.modulate.a < 0.1: x.y = x.to
		x.gone = false; x.part_to = r.n / best; write(x, r, all)
	var y := HEAD + top.size() * TALL + 2; var under := order.slice(ROWS); var say := []; if under: say.append("%d more" % under.size())
	if idle: say.append("%d idle" % idle.size())
	more_l.text = ", ".join(say) if top else "No hits yet"; more_l.visible = more_l.text != "" and open; more_n.visible = under.size() > 0 and open; more_n.text = short(under.reduce(func(a, k): return a + of[k].n, 0.0)); more_l.position = Vector2(14, y); more_n.position = Vector2(wide - 100 - 12, y); more_n.size.x = 100; if more_l.text: y += 21
	var aid: Array = l.filter(func(r): return helps(r.id) and Data.TOWERS.has(r.id) and not Data.TOWERS[r.id].has("seat") and not r.at in top); aid.sort_custom(func(a, b): return a.got.size() > b.got.size() or a.got.size() == b.got.size() and (a.at.x < b.at.x or a.at.x == b.at.x and a.at.y < b.at.y))          # those that brought something first, else always in the same places
	var room := floori((wide - 12) / CHIP); var over := maxi(0, aid.size() - room); aid = aid.slice(0, room); help_l.visible = aid.size() > 0 and open; aided = of; over_ = over; if help_l.visible: tell_aid()
	for k: Variant in chips.keys(): if not aid.any(func(r): return r.at == k and r.id == chips[k].get_meta("id")): chips[k].visible = false; spare[[k, chips[k].get_meta("id")]] = chips[k]; chips.erase(k)
	if aid: help_l.position = Vector2(14, y); y += 20
	for i in aid.size():
		var k: Variant = aid[i].at; if not chips.has(k): var had: Variant = spare.get([k, aid[i].id]); spare.erase([k, aid[i].id]); chips[k] = had if had is Button else chip_for(aid[i]); chips[k].set_meta("id", aid[i].id)
		chips[k].position = Vector2(8 + i * CHIP, y); chips[k].visible = open; chips[k].modulate.a = 1.0 if stands(k, aid[i].id) else 0.4
	if aid: y += 40
	tall = y + 4; moving = true; lay()
var aided := {}
var over_ := 0
## What one row says. The one under the hand says its share of the whole night instead of its number.
func write(x: Row, r: Dictionary, all: float) -> void:
	var here: bool = g.glance == r.at or r.id == "" and x.b.is_hovered(); var there := stands(r.at, r.id); var words := "%s|%d|%s|%s|%s" % [short(r.n), r.lvl, r.got, here, there]; if words == x.said: return
	x.said = words; x.num.text = "%d%%" % roundi(100.0 * r.n / maxf(all, 1.0)) if here else short(r.n); tint(x.num, Hud.GOLD if here else Hud.PALE if r.n >= 1.0 else Hud.DIM); x.pic.modulate = Color.WHITE if there else Color(0.6, 0.62, 0.7, 0.6)
	x.name_.text = "Castle, skills" if r.id == "" else Data.short(r.id) + ("" if Data.TOWERS.get(r.id, {}).has("seat") else " " + Hud.ROMAN[clampi(r.lvl, 1, 4)]); tint(x.name_, Hud.PALE if there else Hud.DIM)
	if x.lvl != r.lvl: x.lvl = r.lvl; x.pic.texture = pic_of(r.id, r.lvl)
	if x.brought != r.got: x.brought = r.got; for c in x.got.get_children(): x.got.remove_child(c); c.queue_free()
	if x.got.get_child_count() == 0: for k: String in r.got: h.coin(x.got, k, 18); h.text(x.got, "%d" % r.got[k], 15, Hud.KIND.get(k, Hud.PALE))
	var w := h.wide_of(x.num.text, 17) + 4; x.num.size.x = w; x.num.position = Vector2(wide - 8 - 8 - w, 2); var gw := x.got.get_combined_minimum_size().x if r.got else 0.0; x.got.position.x = x.num.position.x - gw - 6; x.name_.size.x = (x.got.position.x if r.got else x.num.position.x) - 41 - 4
## (Only when it is another colour: a label that is told its colour again is laid out again.)
func tint(l: Label, c: Color) -> void: if l.get_theme_color("font_color") != c: l.add_theme_color_override("font_color", c)
## Is that tower still there? (By day it may have been taken down since.)
func stands(k: Variant, id: String) -> bool: return id == "" or g.towers.has(k) and g.towers[k].id == id
## The line over the helpers: how many are left out, what they brought together, or what the one under the hand did.
func tell_aid() -> void:
	var sum := {}; for q: Dictionary in aided.values(): if helps(q.id): for k: String in q.got: sum[k] = sum.get(k, 0) + q.got[k]
	var r: Dictionary = aided.get(g.glance, {}) if chips.has(g.glance) else {}; var t := "Helpers" + (", %d more" % over_ if over_ else "")
	if sum and not r: t = "Helpers"; for k: String in Data.RES + ["silver"]: if sum.has(k): var more_ := t + (": " if t == "Helpers" else ", ") + "%d %s" % [sum[k], k]; if h.wide_of(more_, 16, h.light_) < wide - 26: t = more_          # in the morning: what they have brought together
	if r: t = "%s: %s" % [Data.short(r.id), ", ".join(r.got.keys().map(func(k): return "%d %s" % [r.got[k], k])) if r.got else Shelf.name_of(Shelf.job(r.id)).to_lower()] + (", " + short(r.n) if r.n >= 1.0 else "")
	if help_l.text != t: help_l.text = t; tint(help_l, Hud.GOLD if r else Hud.DIM)
func pointed() -> bool: return g.glance != g.NOWHERE or rows.has(g.NOWHERE) and rows[g.NOWHERE].b.is_hovered()

# ------------------------------------------------------------------ in the hand
func point(k: Vector2i) -> void:
	if g.glance != k and g.towers.has(k): g.glance = k; g.refresh_marks()
	beat = 0.0
func unpoint(k: Vector2i) -> void:
	if g.glance == k and k != g.NOWHERE: g.glance = g.NOWHERE; g.refresh_marks()
	beat = 0.0
func go(k: Vector2i) -> void:
	g.sfx.play("click", -10); if k == g.NOWHERE: g.fly_to(g.home_view()); return
	var t: Tower = g.towers.get(k); if not t: return
	if g.tool != "": g.hold("")
	g.fly_to(t.position); g.pick(k)
func fold() -> void:
	if not visible: return
	open = not open; g.sfx.play("click", -12, 1.1 if open else 0.9); drop(); look(false); g.keep_view()
func drop() -> void: if g.glance != g.NOWHERE: unpoint(g.glance)
## The pad's cross by night, and by day once X has brought the pointer here: from row to row.
func step(by: int) -> void:
	if not visible: return
	if not open: fold()
	var l := rows.values().filter(func(x): return not x.gone); l.sort_custom(func(a, b): return a.to < b.to); var all: Array = [head] + l.map(func(x): return x.b) + chips.values(); var i: int = all.find(g.pad.over())
	if g.pad.land_pos == Vector2.INF: g.pad.land_pos = g.pad.pos
	i = clampi(i + by, 0, all.size() - 1) if i >= 0 else mini(1, all.size() - 1); g.pad.move_to((all[i] as Control).get_global_rect().get_center()); g.sfx.play("click", -16, 1.2)
func has(c: Control) -> bool: return c != null and is_ancestor_of(c)

# ------------------------------------------------------------------ where it stands
func box() -> Rect2: return Rect2(position, back.size) if visible and out < 0.5 else Rect2()
func covers(p: Vector2, by := 0.0) -> bool: return visible and out < 0.5 and Rect2(position, back.size).grow(by).has_point(p)
func lay() -> void:
	var w := wide if open else 30.0 + h.wide_of("Damage", 20, h.serif) + 44.0; back.size = Vector2(w, tall if open else HEAD + 1); size = back.size; head.size.x = w; back.mouse_filter = Control.MOUSE_FILTER_STOP
	when_l.visible = open; when_l.text = "tonight" if g.state == g.NIGHT else "last night"; key_.position = Vector2(w - 26 - key_.size.x, 1 + (HEAD - key_.size.y) / 2); arrow.position = Vector2(w - 21, HEAD / 2 - 6); arrow.queue_redraw()
	for x: Row in rows.values(): x.b.visible = open
	if not open: for n in [more_l, more_n, help_l] + chips.values(): n.visible = false
func tick(dt: float) -> void:
	var here: bool = g.state == g.NIGHT or g.state == g.BUILD and not g.tally.is_empty()
	if not here and not visible: return
	if here and (was != g.state or not visible):
		was = g.state; order = []; beat = 0.0; visible = true; drop(); fetch()
		for x: Variant in spare.values(): (x.b if x is Row else x).queue_free()
		spare.clear()
	var away := out; out = float(not here) if h.still else move_toward(out, float(not here), dt * 3.0); if out >= 1.0: visible = false; drop(); h.seat_decrees(); return
	if out != away or h.still: position.x = 8.0 - (wide + 40.0) * smoothstep(0.0, 1.0, out)
	if not here: return          # as the night ended it slides away, and comes back in its final order
	beat -= dt; if beat <= 0.0: beat = BEAT; var tall_ := back.size; look(g.state == g.NIGHT); if back.size != tall_ or away == 1.0: h.seat_decrees()
	if moving: glide(1.0 if h.still else 1.0 - exp(-dt * 9.0))
## The rows go to their places, softly.
func glide(k: float) -> void:
	moving = false
	for key: Variant in rows.keys():
		var x: Row = rows[key]; var a: float = x.b.modulate.a; var to := 0.0 if x.gone else 1.0; x.y = lerpf(x.y, x.to, k); if absf(x.y - x.to) < 0.3: x.y = x.to
		x.part = lerpf(x.part, x.part_to, k); if absf(x.part - x.part_to) < 0.003: x.part = x.part_to
		a = lerpf(a, to, k); if absf(a - to) < 0.02: a = to
		if x.gone and a == 0.0: x.b.visible = false; x.b.modulate.a = 0.0; x.b.mouse_filter = Control.MOUSE_FILTER_IGNORE; spare[key] = x; rows.erase(key); continue
		x.b.modulate.a = a; x.b.position.y = x.y; x.b.mouse_filter = Control.MOUSE_FILTER_IGNORE if x.gone else Control.MOUSE_FILTER_STOP; x.fill.size.x = maxf(0.0, (wide - 8 - 42 - 8) * x.part); moving = moving or x.y != x.to or x.part != x.part_to or a != to
