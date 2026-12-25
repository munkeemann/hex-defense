extends Node
## A designed tower, played at once in a copy of the game: tools/towercheck.sh net.tower.json. Its card, its key, its help, its ground, a crowd that passes, its upgrades, and the save.
var g: Node3D
var bad := 0
func _ready() -> void: go.call_deferred()
func ok(c: bool, what: String) -> void: bad += int(not c); print("ok   " if c else "FAIL ", what)
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func tap(k: Key) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e); await frames(2)
func rich() -> void:
	for k in Data.RES: g.res[k] = 5000
	g.workers = 40; g.rank = 4; g.hud.changed(); await frames(1)
func go() -> void:
	g = get_parent(); await frames(4); var ids := []
	for a in OS.get_cmdline_user_args(): if a.begins_with("--towercheck="): ids = Array(a.get_slice("=", 1).split(","))
	g.hud.begin(); g.begin_day(false); await frames(20); g.catch_up(); await rich(); await bar()
	for id: String in ids:
		if Data.TOWERS.has(id): await one(id)
		else: ok(false, "there is no tower called %s" % id)
	print("TOWERCHECK failures: ", bad); get_tree().quit(1 if bad else 0)
## Every page of every tier: up to six cards, whole, side by side, between the marshal and the horn, and nothing beside them moves.
func bar() -> void:
	var h: Hud = g.hud; h.deal(); h.changed(); await frames(3); var farm: Vector2 = h.cards.farm.b.global_position; var least := 1.0; var wide_: float = h.deck.get_global_rect().size.x; var free: float = h.horn.get_global_rect().position.x - (10.0 if h.small else h.portrait.get_global_rect().end.x)
	ok(wide_ <= free and h.deck.get_global_rect().end.x <= h.horn.get_global_rect().position.x, "the bar is %.0f wide, there are %.0f beside the horn; it is drawn at %d%%" % [wide_, free, roundi(h.deck.scale.x * 100)])
	for t in range(1, 5):
		for p in h.pages(t).size():
			h.show_tier(t, p); await frames(2); var purse: Dictionary = g.res.duplicate(); for k in g.res: g.res[k] = 0          # with an empty purse every number sits on its red plate: wider it never gets
			h.changed(); await frames(2); var l: Array = h.page_ids(); ok(l.size() in range(1, 7) and h.cards.farm.b.global_position == farm and h.cards.farm.kl.text == "4", "tier %d: %d towers, the farm stays where it is, on 4" % [t, l.size()]); var end := -INF; var says := []
			for id: String in l + ["farm"]:
				var c: Dictionary = h.cards[id]; var r: Rect2 = c.b.get_global_rect(); var key: Rect2 = c.key.get_global_rect(); var room: float = c.b.size.x; var words: float = c.label.get_theme_font("font").get_string_size(c.label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, c.label.get_theme_font_size("font_size")).x; var pays: float = c.row.get_combined_minimum_size().x
				if words > room - 2 or pays > room + 1: ok(false, "%s: its name is %.0f wide, its price %.0f, the card %.0f" % [id, words, pays, room])
				if key.position.x < end - 1.0: ok(false, "%s: its key lies on the card before it" % id)
				end = maxf(r.end.x, c.glyph.get_global_rect().end.x) - 8.0 if c.glyph else r.end.x; least = minf(least, c.label.get_theme_font_size("font_size") / float(Hud.px(18))); says.append("%s %s (%.0f, price %.0f)" % [c.kl.text, c.label.text, room, pays])
			print("     ", ", ".join(says)); g.res.merge(purse, true); h.changed()
	print("     the smallest name is drawn at %d%%" % roundi(least * 100))
func one(id: String) -> void:
	var h: Hud = g.hud; var d: Dictionary = Data.TOWERS[id]; h.bring(id); var i := h.page_ids().find(id); var key := Hud.TOWER_KEYS.substr(i, 1); await frames(2)
	var c: Dictionary = h.cards.get(id, {}); if c.is_empty(): ok(false, "%s has no card" % id); return
	ok(c.on and c.label.text == Data.short(id) and c.kl.text == key and c.im.texture != null, "%s: a card called %s, on key %s%s" % [d.name, c.label.text, c.kl.text, "" if Nine.pic("card_" + id) else " (a scaffold, its picture is not made yet)"])
	await tap(OS.find_keycode_from_string(key)); ok(g.tool == id, "the key %s takes it in the hand" % key); g.hold("")
	await h.say(id); var t_ := " ".join(h.tip_box.find_children("*", "Label", true, false).map(func(l): return l.text)); ok(h.tip.visible and t_.contains(d.name) and t_.contains(d.text), "its help: %s" % t_); h.unsay()
	if g.pad:          # the buttons LB and RB walk along the bar
		g.pad.last = ""; var seen := {}; for n in Commanders.towers().size() + 5: g.pad.cycle(1); seen[g.tool] = true
		ok(Commanders.towers().all(func(k): return seen.has(k)), "LB and RB come by every tower"); g.hold("")
	if d.has("sees"): painted(id)
	var show = load("res://scripts/hitshow.gd").new(); show.g = g; var at := []
	for part in [0.62, 0.5, 0.75, 0.38, 0.86, 0.26]:          # along the road, until there is a place from which it reaches the road
		if at.is_empty(): at = show.ground(id, part, true); if at and not Tower.cells_for(g.w, id, Hex.stand(d.shape, at[0], at[1]), at[1], Tower.reach_of(id)).keys().any(func(v): return v in show.road): at = []
	if at.is_empty(): ok(false, "the first valley has no place for it from which it reaches the road"); show.free(); return
	g.hold(id); g.side = at[1]; await frames(3); g.hold(""); await rich(); var had: Dictionary = g.res.duplicate(); ok(g.use(id, at[0], at[1]), "it is built at %s%s" % [at[0], "" if g.why == "" else ": " + g.why]); var t: Tower = g.towers.get(at[0]); if not t: show.free(); return
	ok(had.keys().all(func(k): return had[k] - g.res[k] == d.cost.get(k, 0)), "for %s" % d.cost); await frames(60); ok(t.find_children("*", "MeshInstance3D", true, false).size() > 0, "it can be seen%s" % ("" if ResourceLoader.exists("res://assets/towers/%s.glb" % id) else " (a plain stand-in, its model is not made yet)"))
	seed(11); show.crowd(t, 24, 60.0); show.fight(); var cold := 1.0; var pushed := 0.0
	for n in 60 * 12:
		await frames(1); if n % 15: continue
		for f: Foe in g.foes: if f.slow > 0.0: cold = minf(cold, f.chill)
		if g.state != g.NIGHT: break
	ok(t.dealt > 0.0, "a crowd passes: %d damage" % roundi(t.dealt)); if d.kind == "frost": ok(is_equal_approx(cold, d.slow), "the cold leaves them %d%% of their pace" % roundi(cold * 100))
	for f in g.foes: f.queue_free()
	g.foes.clear(); g.shots.clear(); g.queue = []; g.state = g.BUILD; await rich()
	while t.lvl < g.best_level(): var was := t.lvl; g.upgrade(t, Ups.PICKS[was % 2]); if t.lvl == was: ok(false, "it cannot be made better than level %d" % was); break
	await frames(60); g.pick(at[0]); await frames(3); ok(h.info.visible and h.info_box.find_children("*", "Label", true, false).any(func(l): return l.text == d.name), "upgraded to level %d, its window opens" % t.lvl); g.pick(g.NOWHERE); show.free()
	var b := StreamPeerBuffer.new(); b.put_var(g.save()); b.seek(0); var kept: Dictionary = b.get_var(); g.remove(at[0]); await frames(2); ok(not g.towers.has(at[0]), "taken down again"); g.restore(kept); await frames(20)          # through bytes, as a kept valley is
	var again: Tower = g.towers.get(at[0]); ok(again and again.id == id and again.side == at[1] and again.lvl == g.best_level() and kept.towers.any(func(x): return x[0] == id and is_equal_approx(x[7], again.dealt)) and again.foot.size() == Data.size(id), "the kept morning brings it back as it was"); await rich()
## A range painted by hand (sees): the same picture at every turn, in even and odd columns; exact, however high it stands; and the picture, the level and the bots know it.
func painted(id: String) -> void:
	var d: Dictionary = Data.TOWERS[id]; var pour: bool = d.kind == "pour"; var l := Land.new(); for x in 40: for y in 40: l.h[Vector2i(x, y)] = 0
	var w := World.new(l); var wrong := []; var r: int = d.range; var many: int = d.sees.size(); var pic := {}
	for v: Vector2i in [Vector2i(20, 20), Vector2i(21, 20)]: for t in 6: for up in [Tower.DROP, 5]:
		var on := Hex.stand(d.shape, v, t); for u in on: w.set_level(u, up)
		var see := Tower.cells_for(w, id, on, t, r); var o := Hex.centre(v); var want := {}
		for a: Vector2i in d.sees: var p := o + Vector2(1.5 * a.x, Hex.S3 * (a.y + a.x * 0.5)).rotated(t * PI / 3.0); want[Hex.at(p.x, p.y)] = true
		if see.size() != many or not want.has_all(see.keys()) or see.values().any(func(n): return n != 0): wrong.append([v, t, up])
		for u in on: w.set_level(u, 0)
	ok(wrong.is_empty(), "its %d painted hexagons, turned six ways in even and odd columns, two and five levels up: %s" % [many, "exactly these" if wrong.is_empty() else str(wrong)])
	for t in 6: var g_ := Glyph.drawn(id, t, r); pic[g_.sees.size()] = true; if not g_.blind.is_empty() or g_.round: pic[-1] = true
	ok(pic.keys() == [many], "the little picture shows them all, with an arrow and nothing blind")
	var v := Vector2i(20, 20); var on := Hex.stand(d.shape, v); for u in on: w.set_level(u, Tower.DROP)
	var see := Tower.cells_for(w, id, on, 0, r); var wide := Tower.cells_for(w, id, on, 0, r + 1); ok(wide.size() > many and wide.has_all(see.keys()) and wide.keys().all(func(u): return see.has(u) or range(6).any(func(k): return see.has(Hex.next(u, k)) or Hex.next(u, k) in on)), "one more range: the ring of its neighbours, %d hexagons" % wide.size())
	ok(Tower.cells_for(w, id, on, 0, r - 1, {"arc": 60, "near": -2}).size() == many, "fog and a wider fan change nothing"); if pour: for u in on: w.set_level(u, 1)
	if pour: ok(Tower.cells_for(w, id, on, 0, r).is_empty(), "one level is not enough for oil")
	var b = load("res://scripts/bot.gd").new(); b.g = g; b.look("good", [id]); var all: Array = b._all[id]; var odd := all.filter(func(p): var see_ := Tower.cells_for(g.w, id, Hex.stand(d.shape, p.cell, p.turn), p.turn, r).keys().filter(func(u): return b._ever.has(u)); return p.dig == b.NONE and (see_.size() != p.hits.size() or not see_.all(func(u): return u in p.hits)))
	ok(all.size() > 0 and odd.is_empty(), "the bots find %d places for it, %d of them wrong" % [all.size(), odd.size()]); b.free()
