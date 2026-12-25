class_name Choices
## The two cards of a tower's next step in its panel, the seals of what was picked, and the signs of what it has an answer to (Hud.inspect, Hud.say).
const LOOKS := ["bite", "gnaw", "sick", "burn", "blaze", "freeze", "mark", "knock", "mend", "gold", "twin", "finish", "bless", "first", "sunder", "through", "chain", "many", "hotter", "stagger", "arc", "near", "sweep", "splash", "slow", "colder", "slow_for", "range", "reach", "horn", "march", "mends", "hp", "again", "wait", "dmg"]          ## of several things a pick does the first of these gives its sign
const SAME := {"gnaw": "bite", "sunder": "armor", "slow_for": "slow", "colder": "slow", "reach": "range", "horn": "stagger", "march": "wait", "mends": "mend", "hp": "sweep", "again": "wait"}
const KNOWS := [["air", "Flyers", "Strikes flyers"], ["armor", "Armor", "Breaks armor"], ["sight", "Stealth", "Sees stealthed"], ["water", "Water", "Good in water"], ["bite", "Giants", "Takes a share of health"]]
const WIDE := 154.0           ## one card
const GREEN := Color("8dff9a")
const LESS := Color("ffb27a")          ## the price of a pick: one archer more, each arrow a little weaker
## The picture of a pick: assets/ui/sign_<this>.png (art/signs.py).
static func sign_of(r: Dictionary) -> String:
	var d: Dictionary = r.does; if d.has("can"): return d.can[0]
	if d.has("vs"): return d.vs.keys()[0]
	if r.has("sign"): return r.sign
	for k: String in LOOKS: if d.has(k): return SAME.get(k, k)
	return "dmg"
## Is there something to pick for this tower now?
static func open(g: Node3D, t: Tower) -> bool: return t != null and g.may_better() and (t.owes() > 0 or t.lvl < g.best_level())
static func row(t: Tower, pick: String) -> Dictionary:
	var r := Ups.row(t.id, t.picks.size(), pick); return r if r or pick == "b" else {"name": "Level %d" % (t.lvl + 1), "text": "Stronger", "does": {}}          # a designed tower without choices of its own: one card
## A small seal: gold with its sign, or an empty one for a step that is still to come.
static func seal(h: Hud, par: Node, id: String, step: int, pick: String, px: float) -> Control:
	var r := Ups.row(id, step, pick); var c := h.space(par, px, px); var a := h.pic(c, "seal" if r else "seal_empty", px); a.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if r: var s := h.pic(c, "sign_" + sign_of(r), px * 0.64); s.position = Vector2.ONE * px * 0.18; s.size = Vector2.ONE * px * 0.64
	return c
## All steps of a tower, those picked and those to come; the pointer on one says what it was.
static func seals(h: Hud, par: Node, t: Tower) -> void:
	var q := h.row(par, 5); q.name = "Seals"
	for i in h.g.best_level() - 1:
		var p: String = t.picks[i] if i < t.picks.size() else ""; var c := seal(h, q, t.id, i, p, 31.0)
		if p != "": c.mouse_filter = Control.MOUSE_FILTER_STOP; c.mouse_entered.connect(tells.bind(h, c, Ups.row(t.id, i, p))); c.mouse_exited.connect(h.unsay)
static func tells(h: Hud, c: Control, r: Dictionary) -> void: h.say("pick:%s:%s" % [r.name, r.text], c)
## Wing, broken shield, eye: what it has an answer to.
static func signs(h: Hud, par: Node, knows: Array) -> void:
	var l := KNOWS.filter(func(k): return k[0] in knows); if l.is_empty(): return
	var q := h.row(par, 4); q.name = "Knows"; q.custom_minimum_size.y = 26
	for k: Array in l: h.pic(q, "mini_" + k[0], 23); h.text(q, k[1], 17, Data.TRAITS.get({"sight": "stealth"}.get(k[0], k[0]), {"color": Woes.BITE}).color.lerp(Hud.PALE, 0.35)); if k != l[-1]: h.space(q, 5, 0)
## What the land, the decrees and the skills do for it, in gold. One of them with all its words, of several only the names: the numbers above have them in already, and the pointer brings the words.
static func helps(h: Hud, par: Node, says: Array, brief := false) -> void:
	if says.is_empty(): return
	var l := h.para(par, ("%d bonuses" % says.size() if says.size() > 1 else says[0].get_slice(": ", 0)) if brief else says[0] if says.size() == 1 else ", ".join(says.map(func(s): return s.get_slice(": ", 0).replace(" ", "\u00a0"))), 17, Hud.GOLD); l.name = "Helps"
	if says.size() > 1 or brief: l.mouse_filter = Control.MOUSE_FILTER_STOP; l.mouse_entered.connect(func(): h.say("pick:Bonuses:" + "\n".join(says), l)); l.mouse_exited.connect(h.unsay)
static func plate(look: String) -> StyleBoxFlat:
	var b := StyleBoxFlat.new(); b.set_corner_radius_all(9); b.set_border_width_all(2); b.shadow_color = Color(0.02, 0.03, 0.09, 0.5); b.shadow_size = 3; b.shadow_offset = Vector2(0, 2)
	b.bg_color = {"normal": Color("23397c"), "hover": Color("3155ae"), "pressed": Color("1b2c60"), "disabled": Color("222a44")}[look]; b.border_color = {"normal": Color("c99a45"), "hover": Color("ffe39a"), "pressed": Color("ffd169"), "disabled": Color("5d6684")}[look]; return b
## Both cards side by side, the price of either below them. Hud.pick_b holds the two buttons.
static func cards(h: Hud, par: Node, t: Tower) -> void:
	var g := h.g; var free: bool = t.owes() > 0; var cost: Dictionary = {} if free else g.up_cost(t); var ok: bool = free or (g.workers > 0 or g.state == g.NIGHT) and g.short_of(cost) == ""
	var q := h.row(par, 8); q.alignment = BoxContainer.ALIGNMENT_CENTER; var tall := 0.0
	for p: String in Ups.PICKS:
		var r := row(t, p); if r.is_empty(): continue
		var b := Button.new(); q.add_child(b); h.pick_b[p] = b; b.focus_mode = Control.FOCUS_NONE; b.disabled = not ok; b.set_meta("pick", p); for s in ["normal", "hover", "pressed", "disabled"]: b.add_theme_stylebox_override(s, plate(s))
		var s_ := seal(h, b, t.id, t.picks.size(), p, 42.0); s_.position = Vector2(WIDE / 2 - 21, 6); s_.size = Vector2(42, 42)
		var n := h.centred(h.text(b, r.name, 19, Hud.GOLD if ok else Color("c9b98c"), h.serif)); var y := lay(h, n, r.name, 48.0, h.serif, 19)
		var l := h.centred(h.text(b, tied(r.text), 17, Hud.PALE if ok else Color("c9cfde"), h.light_)); y = lay(h, l, tied(r.text), y + 1.0, h.light_, 17); tall = maxf(tall, y + 8.0)
		var k := h.sprite(b, "key", Vector2(5, 5), 0.8); var w := h.centred(h.text(k, {"a": "1", "b": "2"}[p], 17)); w.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); w.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; w.offset_top = 2; h.sign_on(k, w, "pick " + p)
		b.pressed.connect(func(): g.sfx.play("click", -9); h.once(func(): g.upgrade(t, p))); b.gui_input.connect(func(e): h.asleep(e, b, g.upgrade.bind(t, p))); b.mouse_entered.connect(peek.bind(h, t, p)); b.mouse_exited.connect(peek.bind(h, t, ""))
	for b: Button in h.pick_b.values(): b.custom_minimum_size = Vector2(WIDE, maxf(tall, 112.0))
	var c := h.row(par, 14 if cost.size() < 4 else 8); c.alignment = BoxContainer.ALIGNMENT_CENTER; c.custom_minimum_size.y = 30
	if free: h.text(c, "Free", 22, Hud.GOLD, h.serif); return
	for k: String in cost: h.afford(h.price(c, k, cost[k], 20, 26), g.res.get(k, 0) >= cost[k])
	if g.state != g.NIGHT: h.afford(h.price(c, "worker", 1, 20, 28), g.workers > 0)
## "+1" stays with the word before it, "4 s" together: no line begins with a lone number.
static func tied(s: String) -> String: return s.replace("castle +", "castle\u00a0+").replace(" s,", "\u00a0s,").trim_suffix(" s") + ("\u00a0s" if s.ends_with(" s") else "")
## Words across a card from y down; where they end.
static func lay(h: Hud, l: Label, words: String, y: float, f: Font, size: int) -> float:
	var w := WIDE - 14.0; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.add_theme_constant_override("line_spacing", -2); l.position = Vector2(7, y); var n := f.get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_CENTER, w, Hud.px(size)); var one := f.get_height(Hud.px(size)); var rows := maxi(1, roundi(n.y / one)); l.size = Vector2(w, rows * one); return y + rows * (one - 2.0)
## The numbers in a tower's window, by its kind: [name, word], and how each is written.
## A share of the enemy's health (Blows.bite) stands below them, whatever kind it is.
static func shares(d: Dictionary, law := {}) -> Array: return ([["bite", "Health"]] if Tower.bite_of(d, law) > 0.0 else []) + ([["gnaw", "Health/s"]] if Tower.gnaw_of(d, law)[0] > 0.0 else [])
static func share_says(d: Dictionary, law: Dictionary, k: String) -> String: return "-%s%%" % String.num((Tower.bite_of(d, law) if k == "bite" else Tower.gnaw_of(d, law)[0]) * 100.0, 1).trim_suffix(".0")
static func numbers(d: Dictionary, law := {}) -> Array: return plain(d) + shares(d, law)
static func plain(d: Dictionary) -> Array: return d.get("show", []).map(func(q): return [q[0] if q[0] in PLAIN else "own:" + q[0], q[1]]) if d.has("show") or d.kind == "deed" else [["many", "Soldiers"], ["hp", "Health"], ["dmg", "Damage"], ["again", "Next squad"]] if d.kind == "summon" else [["many", "Archers"], ["dmg", "Each arrow"], ["wait", "Every"], ["range", "Reach"]] if d.has("crew") else [["dmg", "Damage"], ["slow", "Slows"] if d.kind == "frost" else ["wait", "Every"], ["range", "Reach"]]
## A tower with a file of its own says in "show" what stands in its panel: [["dmg", "Damage"], ["burst", "Burst"], ["lasts", "Lasts", "s"], ["bonus", "Neighbors", "+%"]]. Those not in PLAIN are its "own" numbers.
const PLAIN := ["dmg", "wait", "range", "many", "hp", "again"]
static func own(d: Dictionary, k: String, n: float) -> String:
	var how := ""; for q: Array in d.get("show", []): if q[0] == k and q.size() > 2: how = q[2]
	var s := "%d" % roundi(n) if absf(n - roundf(n)) < 0.05 or absf(n) >= 20.0 else "%.1f" % n
	return "+%d%%" % roundi(n * 100.0) if how == "+%" else "%d%%" % roundi(n * 100.0) if how == "%" else s + (" " + how if how else "")
## The same for a tower that is not built yet, for the words over its card.
static func first(id: String, law: Dictionary) -> Array:
	var d: Dictionary = Data.TOWERS[id]; var o := []
	for q: Array in d.get("show", []):
		var x: float = {"dmg": d.dmg * law.get("dmg", 1.0), "wait": d.cd * law.get("wait", 1.0), "range": Tower.reach_of(id), "many": d.get("many", 0) + law.get("many", 0), "hp": d.get("hp", 0.0) * law.get("hp", 1.0), "again": d.get("again", 0.0) * law.get("again", 1.0) * law.get("wait", 1.0)}.get(q[0], 0.0) if q[0] in PLAIN else (float(d.get("own", {}).get(q[0], 0.0)) + law.get("own", {}).get(q[0], 0.0)) * law.get("times", {}).get(q[0], 1.0)
		o.append([q[1], ("%.1f s" % x if q[0] == "wait" else "%.0f s" % x if q[0] == "again" else "%d" % x) if q[0] in PLAIN else own(d, q[0], x)])
	return o
static func shown(t: Tower, o: Dictionary, k: String) -> String: return share_says(t.d, o.get("law", t.law), k) if k in ["bite", "gnaw"] else own(t.d, k.trim_prefix("own:"), Deed.number(t, k.trim_prefix("own:"), o.law)) if k.begins_with("own:") else "%d%%" % roundi(100 * (1.0 - t.slow(o.get("law", t.law)))) if k == "slow" else "%.0f s" % o[k] if k == "again" else ("%.2f s" if t.d.cd < 0.5 else "%.1f s") % o[k] if k == "wait" else "%d" % o[k]
## What the numbers of the panel become: in gold what the level itself brings, in green what the card under the pointer does beyond that, its new reach on the land too.
static func peek(h: Hud, t: Tower, pick: String) -> void:
	if not is_instance_valid(t) or h.nexts.is_empty(): return
	var g := h.g; var to: int = t.lvl + int(t.owes() == 0); var o := t.as_if(g.w, to, t.picks + [pick] if pick else t.picks); var now := t.as_if(g.w, t.lvl, t.picks); var bare := t.as_if(g.w, to, t.picks)
	for k: String in h.nexts:
		var l: Label = h.nexts[k]; var say := shown(t, o, k); var own: bool = say != shown(t, bare, k)          # the card itself does it, not only the level
		var word := say.get_slice(" ", 1) if " " in say else ""; if word.length() > 1 and shown(t, now, k).ends_with(" " + word): say = say.get_slice(" ", 0)          # "2 hexagons > 3": the word stands there already
		if k in ["bite", "gnaw"] and say != shown(t, now, k): l.text = say.trim_prefix("-").trim_suffix("%") if shown(t, now, k).length() > 3 else say; l.add_theme_color_override("font_color", GREEN if own else Hud.GOLD); (l.get_parent().get_child(l.get_index() - 1) as Control).visible = true; continue          # -0.8% > 1.4: the row is full
		l.text = say if say != shown(t, now, k).trim_suffix(" " + word) and say != shown(t, now, k) else ""; l.add_theme_color_override("font_color", LESS if own and k == "dmg" and o.dmg < now.dmg - 0.5 else GREEN if own else Hud.GOLD); (l.get_parent().get_child(l.get_index() - 1) as Control).visible = l.text != ""
	var add := {}
	if pick:
		for v in o.cells: if not t.cells.has(v): add[v] = Color(0.45, 1.0, 0.55, 0.34)
		if o.law.has("bless"): for x: Tower in Blows.helped(g, t, o.law.bless[0]): for v in x.foot: add[v] = Color(0.45, 1.0, 0.55, 0.55)
	g.marks.also(add)
## What a good player would pick (the bots): first an answer to somebody who comes tonight or in the next two nights and whom too few towers can deal with, else whatever brings most.
static func wise(g: Node3D, t: Tower) -> String:
	var need := {}; var all := 0.0
	for n in 3:
		if n and g.day + n >= g.nights(): break
		var l: Dictionary = g.count(g.day + n); for k: String in l:
			if not Data.FOES.has(k): continue
			var hp: float = l[k] * Data.FOES[k].hp; all += hp; for x: String in Data.FOES[k].get("traits", []): need[x] = need.get(x, 0.0) + hp
	for x: String in need: need[x] /= maxf(all, 1.0)
	return "b" if Ups.row(t.id, t.picks.size(), "b") and good(g, t, "b", need) > good(g, t, "a", need) else "a"
const GAIN := {"range": 0.25, "reach": 0.5, "splash": 0.6, "arc": 0.006, "near": -0.05, "sweep": 0.7, "slow_for": 0.06, "colder": 4.5, "stagger": 0.4, "hotter": 0.12, "gold": 0.08}
## What a share of health is worth beside plain damage: so much more, the more of tonight's health belongs to the great ones, and the smaller its own blow is beside them.
static func shares_worth(g: Node3D, t: Tower, d: Dictionary) -> float: return minf(1.2, (d.get("bite", 0.0) + d.get("gnaw", [0.0])[0] * t.wait()) * 520.0 * g.tough() * need_big(g) / maxf(t.dmg(), 20.0))
static func need_big(g: Node3D) -> float:
	var l: Dictionary = g.count(); var all := 0.0; var big := 0.0
	for k: String in l: if Data.FOES.has(k): var hp: float = l[k] * Data.FOES[k].hp; all += hp; big += hp * float("big" in Data.FOES[k].get("traits", []))
	return big / maxf(all, 1.0)
static func good(g: Node3D, t: Tower, pick: String, need: Dictionary) -> float:
	var d: Dictionary = row(t, pick).does; var o: float = d.get("dmg", 1.0) / d.get("wait", 1.0) - 1.0
	for x: String in d.get("can", []):
		var share: float = need.get({"sight": "stealth"}.get(x, x), 0.0); if t.knows.has(x): continue
		var have: int = g.towers.values().filter(func(q): return q.knows.has(x)).size(); o += share * (6.0 / (1.0 + have) + 1.0)
	for x: String in d.get("vs", {}): o += need.get(x, 0.0) * (d.vs[x] - 1.0) * float(x != "air" or t.knows.has("air"))
	for x: String in GAIN: if not (x in ["arc", "near"] and t.d.has("sees")): o += d.get(x, 0) * GAIN[x]          # a painted range has no fan and no blind spot
	for x: String in ["burn", "blaze"]: if d.has(x): o += d[x][0] * d[x][1] * 0.7 if d[x][0] > 0.0 else 0.35
	for x: Array in [["hp", 0.5], ["again", -0.6], ["march", 0.1]]: if d.has(x[0]): o += (d[x[0]] - 1.0) * x[1]
	if d.has("many"): o += d.many / float(t.many()) if not t.d.has("crew") else d.many * t.d.crew / (1.0 + (t.many() - 1) * t.d.crew)          # one archer more: what he adds to the others
	if d.has("chain"): o += 0.25
	if d.has("bite") or d.has("gnaw"): o += shares_worth(g, t, d)
	if d.has("through"): o += d.through / (1.0 - d.through)
	if d.has("twin"): o += 1.0 / d.twin
	if d.has("mark"): o += (d.mark[0] - 1.0) * 2.0
	if d.has("sunder"): o += need.get("armor", 0.0) * 1.2
	if d.has("slow"): o += (1.0 - d.slow) * 1.2
	if d.has("bless"): o += (1.0 / d.bless[1] - 1.0) * Blows.helped(g, t, d.bless[0]).size()
	for x: Array in [["knock", 0.3], ["finish", 0.18], ["first", 0.2], ["freeze", 0.3], ["mend", 0.08 if g.hp > 70.0 else 0.3], ["horn", 0.15], ["mends", 0.25]]: if d.has(x[0]): o += x[1]
	return o
