class_name Alliance
extends RefCounted
## A second commander for the run (Run.allies): he lends towers and one branch of his skills, and lives in a house of his own that the player puts on the land. The house is a tower without a weapon (scripts/deed/seat_<who>.json, "seat" in its row), so it is saved, brought back, picked and turned like any other; its level is the tower's level.
## Its level opens his towers up to that tier, and as many skills of the lent branch. It costs nothing, cannot be sold and nobody attacks it; once a day it may be moved for nothing. No rule here asks which land one plays on.
## loan = the towers he lends (never his greatest), lend = the branch he brings and the one he brings if he is dealt twice, creature = whom that branch ends in.
const LOAN := {
	"marshal": {"towers": ["archer", "pikes", "knight", "drill_ring", "boiling_oil", "bastion"], "lend": ["light", "order"], "creature": "angel"},
	"thane": {"towers": ["axes", "kettle", "hammer", "rockets", "magma", "volcano"], "lend": ["fire", "forge"], "creature": "wyrm"},
	"tollkeeper": {"towers": ["grave_lantern", "coffin_nailer", "roost_tree", "ledger_house", "toll_house", "nine_black_bells"], "lend": ["feathers", "silver"], "creature": "gargoyle"},
	"admiral": {"towers": ["conch_horn", "harpoon_skiff", "eel_run", "spire", "whirlpool_ring", "kraken_cradle"], "lend": ["fleet", "tide"], "creature": "ray"},
	"druid": {"towers": ["thorn_hedge", "bough_bow", "owl_hollow", "wild_hives", "elven_treewalk", "vine_serpent"], "lend": ["claws", "growth"], "creature": "owl"}}
const SHARE := 0.6            ## what a level of his house costs, as a share of the same rank of the castle
const TOP := 4
const STEP := 0.13            ## how high the paving of a house lies
const SILVER := 10            ## grave silver the Toll Keeper brings along, or nobody could pay her towers

# ------------------------------------------------------------------ who comes
## What the deal has to know of everybody: whoever has too few finished towers to lend stays away.
static func table() -> Dictionary:
	var o := {}; for id: String in Commanders.ORDER: if LOAN.has(id) and loan(id).size() >= 4: o[id] = {"colors": Commanders.ALL[id].colors, "lend": LOAN[id].lend}
	return o
## What he lends to him who leads now: what the leader has himself is no gift, another tower comes for it.
const SPARE := {"archer": "spear_thrower"}
static func lends(who: String) -> Array: var own: Array = Commanders.ALL.get(Commanders.now, {}).get("towers", []); return LOAN[who].towers.map(func(t): return SPARE.get(t, t) if t in own and who != Commanders.now else t)
static func loan(who: String) -> Array: return lends(who).filter(func(t): return Data.TOWERS.has(t) and (Commanders.drafts or not Data.TOWERS[t].get("draft", false)))
## Three cards [{"who", "branch"}], from the seed alone: never a colour that is there already, one of each colour first, and if there are too few commanders those shown come a second time with their other branch. colors = what the leader has.
static func offer(seed_: int, colors: Array, allies: Array, all := table()) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 53, allies.size()]); var gone := colors.duplicate(); for a: Dictionary in allies: if all.has(a.who): gone.append(all[a.who].colors[0])
	var by := {}; var o := []
	for id: String in Run.shuffled(all.keys(), r): var c: String = all[id].colors[0]; if not c in gone: by.get_or_add(c, []).append(id)
	var order := Run.shuffled(by.keys(), r)
	for n in 3: for c: String in order: if o.size() < 3 and n < by[c].size(): o.append({"who": by[c][n], "branch": all[by[c][n]].lend[0]})
	for i in o.size(): if o.size() < 3: o.append({"who": o[i].who, "branch": all[o[i].who].lend[1]})
	return o
static func known(a: Variant) -> bool: return a is Dictionary and LOAN.has(a.get("who", "")) and a.get("branch", "") in Commanders.ALL[a.who].tree
## Whom his lent branch ends in: the same who comes to him when he leads himself.
static func creature(who: String) -> String: return LOAN[who].creature if Toll.is_there("units", LOAN[who].creature) else "wyvern"
static func short(who: String) -> String: return Commanders.ALL[who].short
static func skills(a: Dictionary) -> Array: return Commanders.ALL[a.who].tree[a.branch].skills

# ------------------------------------------------------------------ his house
static func is_seat(id: String) -> bool: return Data.TOWERS.has(id) and Data.TOWERS[id].has("seat")
static func seat(who: String) -> String: return "seat_" + who
static func house(g: Node3D, who: String) -> Tower:
	for t: Tower in g.towers.values(): if t.id == "seat_" + who: return t
	return null
static func level(g: Node3D, who: String) -> int: var t := house(g, who); return t.lvl if t else 0
## Up to which tier this lent tower may be built: the best house of those who lend it.
static func level_for(g: Node3D, id: String) -> int:
	var o := 0; for a: Dictionary in Commanders.allies: if id in lends(a.who): o = maxi(o, level(g, a.who))
	return o
static func lender(id: String) -> String:
	for a: Dictionary in Commanders.allies: if id in lends(a.who): return a.who
	return ""
## The first who has no house yet, "" if everybody lives somewhere.
static func homeless(g: Node3D) -> String:
	for a: Dictionary in Commanders.allies: if house(g, a.who) == null: return a.who
	return ""
## Is a house still to be placed today? (Not if there is no room for it.)
static func waits(g: Node3D) -> bool: return not Commanders.allies.is_empty() and g.get_meta("no_room", -1) != g.day and homeless(g) != "" and not g.hud.asks
## What it costs to raise a house to this level.
static func price(to: int, ranks: Array = Data.RANKS) -> Dictionary:
	var o := {}; if to < 2 or to > TOP: return o
	for k: String in ranks[to]: o[k] = int(round(ranks[to][k] * SHARE / 5.0)) * 5
	return o
## "" if his house may stand here, else the reason; Game.red gets the hexagons in the way. Money and workers do not matter, and the ground it stands on now counts as free.
static func why_not(g: Node3D, id: String, v: Vector2i, turned: int) -> String:
	g.red = {}; var on := Hex.stand(Data.shape(id), v, turned); var old := house(g, Data.TOWERS[id].seat); if old: for u in old.foot: g.w.occ.erase(u)
	var bad: Dictionary = g.w.misfits(id, on)
	if old: for u in old.foot: g.w.occ[u] = old.foot[0]
	if bad: g.red = bad; return bad.why
	return ""
## Is there any place for it at all? Looked at from the castle outwards, and it stops at the first.
static func room(g: Node3D, id: String) -> bool: return place_for(g, id) != []
static func place_for(g: Node3D, id: String, bad := {}) -> Array:
	var home: Vector2i = g.w.land.castle; var l: Array = g.w.h.keys().filter(func(v): return not bad.has(v) and g.w.why_here(id, v) == "").map(func(v): return [Hex.dist(v, home), v]); l.sort(); var red_: Dictionary = g.red
	var way := facing(id, 0.0)
	for q: Array in l:
		for i in 6:
			var t := (way + i) % 6
			if bad and Hex.stand(Data.shape(id), q[1], t).any(func(u): return bad.has(u)): continue
			if why_not(g, id, q[1], t) == "": g.red = red_; return [q[1], t]
	g.red = red_; return []
## The house is put down: for the first time, or on another place. It stands at once, nobody has to build it.
static func place(g: Node3D, id: String, v: Vector2i, turned := 0) -> bool:
	if g.state != g.BUILD: return false
	g.why = why_not(g, id, v, turned); if g.why != "": g.sfx.play("click", -10, 0.6); g.hud.nudge(g.why); return false
	var who: String = Data.TOWERS[id].seat; var old := house(g, who); var was := {}
	if old: was = {"lvl": old.lvl, "day": old.day, "spent": old.spent, "hands": old.hands, "memory": old.deed.memory}; was.memory.moved = g.day; g.finish_orders(old.foot); g.puff(old.foot, 8, 0.36); g.towers.erase(old.key()); g.w.clear(old.foot); old.queue_free()
	g.put_tower(id, v, true, turned); var t: Tower = g.towers[Tower.key_of(id, v)]
	if was: t.lvl = was.lvl; t.day = was.day; t.spent = was.spent; t.hands = was.hands; t.deed.memory = was.memory; t.show_level()
	Diary.say("house", {"who": who, "at": Diary.at(v), "turn": turned, "level": t.lvl, "moved": not was.is_empty()})
	if not g.quiet:
		t.scale = Vector3(0.8, 0.1, 0.8); t.create_tween().tween_property(t, "scale", Vector3.ONE, 0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); g.puff(t.foot, 12, 0.42); g.fx.ring(t.position, Commanders.ALL[who].color, 1.6 * t.wide(), 0.8); g.sfx.play("build", -5); greet(t)
	g.board.road = g.roads(); g.later([g.hud.changed, g.regrow, g.show_routes, g.stand_idlers]); return true
static func why_not_raise(g: Node3D, t: Tower) -> String: return "Highest level already" if t.lvl >= TOP else "Only by day" if g.state != g.BUILD else "No workers left today" if g.workers <= 0 else g.short_of(price(t.lvl + 1, g.rules().get("ranks", Data.RANKS)))
static func raise(g: Node3D, t: Tower) -> bool:
	var s := why_not_raise(g, t); var c := price(t.lvl + 1, g.rules().get("ranks", Data.RANKS)); if s.begins_with("You need"): g.hud.wants = c
	if s != "": g.sfx.play("click", -10, 0.6); g.hud.nudge(s); return false
	g.pay(c); g.workers -= 1; t.hands += int(t.day == g.day); t.lvl += 1; for k: String in c: t.spent[k] = t.spent.get(k, 0) + c[k]
	Diary.say("house", {"who": t.d.seat, "at": Diary.at(t.cell), "level": t.lvl, "price": c}); g.stand_idlers(); g.refresh_marks(); g.hud.changed(); if g.quiet: return true
	var p := t.position; Castle.rise(t.model, t.lvl - 1, t.lvl); g.puff(t.foot, 14, 0.42); g.fx.ring(p, Commanders.ALL[t.d.seat].color, 2.0 * t.wide(), 0.9); g.fx.burst(p + Vector3(0, 1.2, 0), g.fx.quad, g.fx.additive(Color(1, 0.8, 0.35)), 30, 3.6, 1.0, 0.26, 1.0, 1.0, 60, 1.0); g.sfx.play("raise", -5); g.sfx.play("chest", -9); greet(t); g.hud.house_risen(t); return true
## It is taken in the hand again to be put elsewhere; until then it stays where it is.
static func why_not_move(g: Node3D, t: Tower) -> String: return "Only by day" if g.state != g.BUILD else "Moved already today" if int(t.deed.memory.get("moved", -1)) == g.day else ""
static func move(g: Node3D, t: Tower) -> bool:
	var s := why_not_move(g, t); if s != "": g.sfx.play("click", -10, 0.6); g.hud.nudge(s); return false
	g.side = t.side; if g.tool != t.id: g.hold(t.id)
	return true
## The morning has said what it had to say, or the horn is to sound: whoever has no house yet gets it into the player's hand. True if everybody lives somewhere, or if there is no room today.
static func housed(g: Node3D) -> bool:
	var who := homeless(g); if who == "": return true
	if not room(g, seat(who)):
		if g.get_meta("no_room", -1) != g.day: g.set_meta("no_room", g.day); g.hud.announce("No room", "%s's house: place it tomorrow" % short(who), Commanders.ALL[who].color)
		return true
	if g.tool != seat(who): g.side = facing(seat(who), g.want_yaw); g.hold(seat(who))
	return false
## Turned like this one sees him before his house, wherever one looks from (yaw: Game.want_yaw), and not only its back.
static func facing(id: String, yaw: float) -> int:
	var at := Vector2(Data.TOWERS[id].stands[0], Data.TOWERS[id].stands[1]); var eye := Vector2(sin(yaw), cos(yaw)); var l := range(6); l.sort_custom(func(a, b): return at.rotated(a * PI / 3.0).dot(eye) > at.rotated(b * PI / 3.0).dot(eye) + 0.001)
	return l[0]

# ------------------------------------------------------------------ himself
## He stands before his house on its own paving, where its model has kept room for him at every level ("stands" in its row: x, z of the model at turn 0), and looks where it looks.
static func stand(g: Node3D, t: Tower) -> void:
	if g.quiet: return
	var n := Commanders.figure(t.d.seat); n.name = "Ally"; t.add_child(n); var at := Vector2(t.d.stands[0], t.d.stands[1]).rotated(t.side * PI / 3.0) * Tower.drawn(t.id).x
	n.position = Vector3(at.x, STEP, at.y); n.rotation.y = Hex.yaw(t.front()); n.scale = Vector3.ONE * 1.05; g.pose(n, "idle")
static func figure(t: Tower) -> Node3D: return t.get_node_or_null("Ally") as Node3D
static func greet(t: Tower) -> void:
	var n := figure(t); if not n: return
	var p := Models.anim(n); if p and p.has_animation("cast"): p.play("cast", 0.15); if p.has_animation("idle"): p.queue("idle")
## Where a commander stands in this match: the leader on his hill, an ally before his house.
static func whereabouts(g: Node3D, who: String) -> Node3D:
	if g.commander == who: return g.marshal
	var t := house(g, who); var n := figure(t) if t else null; return n if n else g.marshal

# ------------------------------------------------------------------ his skills
## "" if the house is good enough for this skill, else the reason.
static func why_not_skill(g: Node3D, id: String) -> String:
	for a: Dictionary in Commanders.allies:
		var l := skills(a); for i in l.size(): if l[i].id == id: return "" if level(g, a.who) >= i + 1 else "House level %d" % (i + 1)
	return ""

# ------------------------------------------------------------------ what one sees and reads
const DOES := {"air": "Strikes flyers", "armor": "Breaks armor", "stealth": "Sees stealthed", "water": "Strikes in water"}
## The traits that come in these nights, that no tower which stands answers, and that he answers.
static func answers(g: Node3D, who: String, plans: Array) -> Array:
	var need := {}; for p: Dictionary in plans: for q: Array in p.groups: for x: String in Data.traits(q[1]): if DOES.has(x): need[x] = true
	return need.keys().filter(func(x): var k: String = Hud.ANSWER[x]; return loan(who).any(func(id): return Traits.answers(id, k)) and not g.towers.values().any(func(t): return t.knows.has(k)))
static func shut_says(id: String, to: int) -> String: var who := lender(id); return "%s's house: level %d" % [short(who), to]
static func lent_at(who: String, tier: int) -> Array: return loan(who).filter(func(id): return Data.tier(id) == tier)
## What a level of his house opens, in words.
static func opens(a: Dictionary, to: int) -> String:
	var l := lent_at(a.who, to).map(func(id): return Data.TOWERS[id].name); var s := skills(a); if to <= s.size(): l.append("Skill: " + s[to - 1].name)
	return "\n".join(l)
static func of(who: String) -> Dictionary:
	for a: Dictionary in Commanders.allies: if a.who == who: return a
	return {}
## The panel of a house (Hud.inspect): who, which level, what the next one opens, its price, a button.
static func panel(h: Hud, t: Tower) -> void:
	var g := h.g; var a := of(t.d.seat); if a.is_empty(): return
	var c := h.info_box; var r := h.row(c, 10); r.custom_minimum_size.y = 92; var f := h.space(r, 84, 92); face(h, f, a.who, 88.0); var w := h.col(r, 0); w.alignment = BoxContainer.ALIGNMENT_CENTER; w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var nm := h.para(w, t.d.name, 26, Commanders.ALL[a.who].color.lerp(Hud.PALE, 0.45)); nm.add_theme_font_override("font", h.serif); nm.add_theme_constant_override("line_spacing", -6); h.para(w, "Level %d of %d" % [t.lvl, TOP], 18, Hud.DIM)
	if t.lvl < TOP:
		var b := h.field(c); h.text(b, "Level %d opens" % (t.lvl + 1), 18, Hud.GOLD); for s: String in opens(a, t.lvl + 1).split("\n", false): h.para(b, s, 20)
		var cost := price(t.lvl + 1, h.g.rules().get("ranks", Data.RANKS)); var q := h.row(c, 14); q.alignment = BoxContainer.ALIGNMENT_CENTER; q.custom_minimum_size.y = 30; for k: String in cost: h.afford(h.price(q, k, cost[k], 20, 26), g.res.get(k, 0) >= cost[k])
		h.afford(h.price(q, "worker", 1, 20, 28), g.workers > 0)
		if g.state == g.BUILD: var up := h.button(c, "Raise the house", 22, "blue"); up.name = "Raise"; h.key_on(up, "U"); up.disabled = why_not_raise(g, t) != ""; up.gui_input.connect(func(e): h.asleep(e, up, raise.bind(g, t))); up.pressed.connect(func(): h.once(raise.bind(g, t)))
	else: var q := h.row(c, 9); q.alignment = BoxContainer.ALIGNMENT_CENTER; h.pic(q, "tick", 34); h.text(q, "Highest level", 24, Hud.GOLD, h.serif)
	if g.state != g.BUILD: return
	var no := why_not_move(g, t); h.down_b = h.button(c, h.by("Move (once a day)", "Hold: move (once a day)") if no == "" else no, 18, "slim"); h.down_b.name = "Move"; h.key_on(h.down_b, "Del"); h.down_b.set_meta("sure", true); h.down_b.set_meta("words", h.down_b.text); h.down_b.disabled = no != ""; h.down_b.pressed.connect(func(): h.once(h.take_down))
## His face in a frame of so many pixels.
static func face(h: Hud, par: Control, who: String, px: float) -> TextureRect:
	var n := Hud.portrait_of(who); var i := h.pic(par, n, px); i.size = Vector2(px, px); i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; i.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; i.mouse_filter = Control.MOUSE_FILTER_IGNORE; return i

## Only his face, round, with a rim in his colour: on the card of a tower he lends, and in his medal.
class Face extends Control:
	var who := ""; var off := false:
		set(v): if v != off: off = v; queue_redraw()
	static func of(k: String, px: float) -> Face: var o := Face.new(); o.who = k; o.size = Vector2(px, px); o.custom_minimum_size = o.size; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; return o
	func _draw() -> void:
		var c := size / 2; var r := size.x / 2; draw_circle(c + Vector2(0, 1.5), r, Color(0.02, 0.03, 0.10, 0.55), true, -1.0, true); draw_circle(c, r, Color("2c3040") if off else Color("4a3208"), true, -1.0, true); draw_circle(c, r - 0.8, Color("8f94a6") if off else (Commanders.ALL[who].color as Color).lerp(Color.WHITE, 0.15), true, -1.0, true)
		var on := PackedVector2Array(); var from := PackedVector2Array(); var k := r - maxf(1.8, r * 0.09)          # the face lies in the upper middle of the portrait
		for i in 32: var d := Vector2.from_angle(TAU * i / 32.0); on.append(c + d * k); from.append(Vector2(0.505, 0.42) + d * 0.20)
		draw_polygon(on, PackedColorArray([Color(0.62, 0.65, 0.74) if off else Color.WHITE]), from, Nine.pic(Hud.portrait_of(who)))

# ---- the choice: three cards, a golden button
static func open(h: Hud) -> void:
	var g := h.g; var l: Array = g.run.calls; if l.is_empty(): return
	h.unsay(); g.hold(""); h.asks = true; var c := h.open(1110, false, "panel", 8); h.decree_w = h.window; h.window.set_meta("alliance", true); h.window.add_theme_stylebox_override("panel", Nine.make("panel", [40, 18, 40, 30])); c.custom_minimum_size.x = 1040
	h.centred(h.text(c, "An alliance", 38, h.PALE, h.serif)); h.golden(h.space(c, 0, 8), 1.3); var plans: Array = g.run.foretell(3); coming(h, c, plans)
	var all := h.row(c, 20); all.alignment = BoxContainer.ALIGNMENT_CENTER; var since := Time.get_ticks_msec(); var pick := [-1]; var cards := []
	for i in l.size():
		var b := card(h, all, l[i], answers(g, l[i].who, plans)); cards.append(b); if not h.first_b: h.first_b = b
	var go := h.wide(h.button(c, "Pick one", 24)); go.disabled = true; h.main_b = go; h.window.set_meta("cards", cards)
	for i in cards.size(): cards[i].pressed.connect(func():
		if Time.get_ticks_msec() - since < 600: return          # it opens where he may just be clicking on the land
		pick[0] = i; g.sfx.play("click", -9); go.disabled = false; go.text = "Ally with %s" % short(l[i].who).replace("The ", "the "); for k in cards.size(): rim(cards[k], k == i))
	go.pressed.connect(func(): if pick[0] >= 0 and not go.disabled: picked(h, pick[0]))
## Who comes in the next nights, new kinds with the sign of their trait: the pick is an answer to them.
static func coming(h: Hud, par: Node, plans: Array) -> void:
	var kinds := []; for p: Dictionary in plans: for q: Array in p.groups: if not q[1] in kinds: kinds.append(q[1])
	kinds.sort_custom(func(a, b): return Data.traits(a).size() > Data.traits(b).size()); var r := h.row(par, 8); r.alignment = BoxContainer.ALIGNMENT_CENTER; r.custom_minimum_size.y = 50; h.text(r, "Next %d nights:" % plans.size(), 18, Hud.DIM)
	for k: String in kinds.slice(0, 10):
		var s := h.space(r, 46, 48); var i := h.pic(s, "foe_" + k, 46); i.size = Vector2(46, 46); var l: Array = Data.traits(k).filter(func(x): return DOES.has(x)); if l: s.add_child(h.Shelf.Mark.of(Hud.ANSWER[l[0]], 22.0)); s.get_child(-1).position = Vector2(28, 28)
static func card(h: Hud, par: Node, x: Dictionary, helps: Array) -> Button:
	var d: Dictionary = Commanders.ALL[x.who]; var br: Dictionary = d.tree[x.branch]; var tint: Color = d.color.lerp(Hud.PALE, 0.25)
	var b := Button.new(); par.add_child(b); b.focus_mode = Control.FOCUS_NONE; b.custom_minimum_size = Vector2(330, 404); b.set_meta("who", x); rim(b, false)
	var f := h.space(b, 176, 158); f.position = Vector2(4, 6); face(h, f, x.who, 176.0)
	var hut := h.pic(b, "chip_" + seat(x.who), 128); hut.position = Vector2(182, -16); hut.size = Vector2(128, 184); hut.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; hut.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; hut.mouse_filter = Control.MOUSE_FILTER_IGNORE          # him and the house he brings: that one is going to place it needs no word
	var n := h.centred(h.text(b, d.short, 28, tint, h.serif)); n.position = Vector2(0, 176); n.size.x = 330
	var r := h.row(b, 2); r.position = Vector2(9, 214); r.size = Vector2(312, 68); r.alignment = BoxContainer.ALIGNMENT_CENTER
	for id: String in loan(x.who):
		var s := h.space(r, 49, 68); var p := h.pic(s, "chip_" + id if Nine.pic("chip_" + id) else "chip_scaffold", 49); p.size = Vector2(49, 68); p.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; p.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; h.helps(s, id); s.mouse_filter = Control.MOUSE_FILTER_PASS
	var g_ := h.sprite(b, "branch_" + x.branch, Vector2(22, 288)); g_.size = Vector2(62, 62); var bn := h.text(b, "Skills: " + br.name, 22, SkillTree.TINT[x.branch], h.serif); bn.position = Vector2(92, 290); var gi := h.text(b, "Gift: %s" % br.skills[0].name, 18, h.PALE, h.light_); gi.position = Vector2(92, 320); var does := h.centred(h.text(b, br.skills[0].text, 16, Hud.DIM, h.light_)); does.position = Vector2(0, 346); does.size.x = 330
	var w := h.centred(h.text(b, ", ".join(helps.map(func(k): return DOES[k])), 17, Choices.GREEN)); w.position = Vector2(0, 372); w.size.x = 330; return b
static func rim(b: Button, on: bool) -> void:
	for k: String in ["normal", "hover", "pressed", "disabled"]:
		var e := StyleBoxFlat.new(); e.set_corner_radius_all(12); e.set_border_width_all(4 if on else 2); e.bg_color = Color("2b489f") if on else Color("263f8c") if k == "hover" else Color("1c2f6b"); e.border_color = Color("ffd257") if on else Color("ffe39a") if k == "hover" else Color("8a7440"); e.shadow_size = 9 if on else 4; e.shadow_color = Color(1.0, 0.82, 0.34, 0.35) if on else Color(0.01, 0.02, 0.07, 0.5); b.add_theme_stylebox_override(k, e)
static func picked(h: Hud, i: int) -> void:
	var g := h.g; g.run.ally(i); var a: Dictionary = g.run.allies[-1]; h.close(); g.sfx.play("horn", -8); g.put_aside(); h.sorted.clear(); g.later(h.deal_jobs() + h.unseen + [h.seat_decrees, h.changed]); h.announce(short(a.who), "Place the house", Commanders.ALL[a.who].color); wake(a.who)
	h.asks = true          # as soon as these words have faded: the house, or a decree that is due as well
## What he brings is loaded while the player looks for a place: his creature must not cost a frame in the night.
static func wake(who: String) -> void: for q: Array in [["units", creature(who)], ["towers", "drill_soldier"]]: if ResourceLoader.exists("res://assets/%s/%s.glb" % q): Models.scene(q[0], q[1])
## A click on his medal: to his house, or his house into the hand.
static func visit(g: Node3D, who: String) -> void:
	var t := house(g, who)
	if t: g.hold("") if g.tool != "" else null; g.fly_to(t.position); g.pick(t.cell)
	elif g.state == g.BUILD: housed(g)
## His medal beside the marshal's portrait: his face in it.
static func medal(h: Hud, m: Control, who: String) -> void:
	var f := Face.of(who, 46.0); m.add_child(f); f.position = Vector2(9, 7); var b := Button.new(); b.flat = true; b.focus_mode = Control.FOCUS_NONE; b.name = "Ally"; m.add_child(b); b.size = Vector2(64, 60); for s: String in ["normal", "hover", "pressed"]: b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	h.helps(b, "ally_" + who); b.pressed.connect(func(): h.unsay(); h.g.sfx.play("click", -9); visit(h.g, who))
## Beside the lent branches in the window of the skills: who lends them, and what his house has to do with it.
static func beside(h: Hud, all: Node, i := 0) -> void:
	for a: Dictionary in [Commanders.allies[i]]:
		var c := h.col(all, 6); c.custom_minimum_size.x = 300; c.alignment = BoxContainer.ALIGNMENT_CENTER; var s := h.space(c, 300, 230); var f := face(h, s, a.who, 230.0); f.position = Vector2(35, 0)
		h.centred(h.text(c, short(a.who), 30, Commanders.ALL[a.who].color.lerp(Hud.PALE, 0.35), h.serif)); var n := level(h.g, a.who); h.centred(h.text(c, "House: level %d of %d" % [n, TOP] if n else "No house yet", 20)); h.centred(h.para(c, "Each level opens the next skill.", 18, Hud.DIM))
static func model(id: String) -> Node3D: var n := Models.make("towers", id) if Castle.is_there(id) else Castle.small(Data.TOWERS[id].seat); Castle.dress(n, 1); return n
