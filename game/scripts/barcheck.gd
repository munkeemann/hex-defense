extends "res://scripts/smoke.gd"
## The bar, its little pictures and the aim, with a real mouse and real keys: --barcheck [--part=bar|aim|night]. With --shot=run4_a,b,c it only takes pictures of them (see poses), files go to --out as hex_a.png.
func arg(k: String, none: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--" + k + "="): return a.get_slice("=", 1)
	return none
func until(f: Callable, secs := 20.0) -> void: var t := Time.get_ticks_msec(); while not f.call() and Time.get_ticks_msec() - t < secs * 1000: await get_tree().process_frame
func run() -> void:
	g = get_parent(); for i in 4: await get_tree().process_frame
	if arg("shot", "") != "": await pictures(); return
	await until(func(): return g.state == g.BUILD and g.hud.cards.size() >= 18 and g.hud.deck.get_meta("build", false)); await wait(1.0); var what := arg("part", "")
	if what in ["", "bar"]: await the_bar(); await the_pages(); await the_list(); await the_castle()
	if what in ["", "aim"]: await the_aim(); await steady()
	if what in ["", "night"]: await by_night()
	print("BAR failures: ", bad); get_tree().quit(mini(bad, 1))
func rich(rank := 4) -> void:
	for k in Data.RES: g.res[k] = 5000
	g.workers = 40; g.rank = rank; g.hud.changed(); await get_tree().process_frame
func shown() -> Array: return g.hud.cards.keys().filter(func(id): return g.hud.cards[id].on)
func towers_shown() -> Array: return shown().filter(func(id): return Data.TOWERS.has(id))
func rest() -> void: var e := InputEventMouseMotion.new(); e.position = Vector2(3, 440) * get_viewport().get_final_transform().get_scale(); e.global_position = e.position; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
func to_card(b: Control) -> void: var p: Vector2 = get_viewport().get_final_transform() * b.get_global_rect().get_center(); var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
func shift_tab() -> void: var e := InputEventKey.new(); e.keycode = KEY_TAB; e.shift_pressed = true; e.pressed = true; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
func the_bar() -> void:
	var h: Hud = g.hud; await rest(); ok(shown() == h.page_ids() + Data.WORK_IDS + ["raise", "lower"] and h.tier == 1 and h.page == 0, "the bar shows the Militia, the works and the land: %s" % [shown()])
	ok(shown().map(func(id): return h.cards[id].b.visible).min() and not h.cards.colossus.b.visible, "and nothing else")
	var free: float = h.horn.get_global_rect().position.x - h.portrait.get_global_rect().end.x; ok(h.deck.get_global_rect().size.x <= free, "it is %.0f wide, there are %.0f between the marshal and the horn" % [h.deck.get_global_rect().size.x, free]); var place := h.deck.get_global_rect(); var beside_ := []
	for t in range(1, 5):
		for p in h.pages(t).size(): h.show_tier(t, p); await get_tree().process_frame; ok(h.deck.get_global_rect() == place and towers_shown() == h.pages(t)[p].ids, "tier %d, %s: %d towers, the bar does not move" % [t, h.pages(t)[p].name, h.page_ids().size()]); beside_.append(h.cards.farm.b.global_position.x); await cells()
	ok(beside_.min() == beside_.max(), "nor do the works beside it"); h.show_tier(1)
	await tap(KEY_TAB); ok(h.tier == 2 and towers_shown() == h.pages(2)[0].ids, "Tab: the Guard, though it is still closed"); ok(h.cards.knight.lock.visible and not h.cards.knight.ok, "its cards wear a lock")
	await rest(); await wait(0.3); ok(h.hint.text.contains("Raise the castle: Guard") and h.hint.text.contains("Key: K"), "it says what opens it: %s" % h.hint.text)
	await tap(KEY_2); ok(g.tool == "", "2 takes nothing in hand"); ok(h.hint.text.contains("Raise the castle"), "but says why: %s" % h.hint.text); await tap(KEY_TAB); ok(h.tier == 1, "Tab again: the Militia"); await shift_tab(); ok(h.tier == 2, "Shift and Tab: back"); await mouse(h.tabs[3].b.get_global_rect().get_center()); ok(h.tier == 4 and towers_shown() == h.pages(4)[0].ids, "a click on IV shows the Legends"); await rest(); await wait(0.3); ok(h.hint.text.contains("Crown first"), "and what comes before them: %s" % h.hint.text)
	await mouse(h.tabs[0].b.get_global_rect().get_center()); ok(h.tier == 1, "a click on I the Militia"); await rich(1)
	var keys := {KEY_1: "archer", KEY_2: "pikes", KEY_3: "mangonel", KEY_4: "farm", KEY_5: Data.WORK_IDS[1], KEY_6: Data.WORK_IDS[2], KEY_7: Data.WORK_IDS[3], KEY_F: "raise", KEY_V: "lower"}
	for k in keys: await tap(k); if g.tool != keys[k]: ok(false, "%s takes %s" % [OS.get_keycode_string(k), g.tool]); 
	ok(g.tool == "lower", "1 to 3, 4 to 7, F and V take what their plates say"); await tap(KEY_ESCAPE); ok(g.tool == "", "Escape puts it away"); await tap(KEY_8); var fourth: String = (h.page_ids() + ["", "", "", ""])[3]; ok(g.tool == fourth, "8 is %s" % (fourth if fourth else "nothing")); g.hold("")
	await rich(4); await tap(KEY_TAB); await tap(KEY_9); var fifth: String = (h.pages(2)[0].ids + ["", "", "", "", ""])[4]; ok(g.tool == fifth, "9 of the Guard is %s" % (fifth if fifth else "nothing")); g.hold(""); await tap(KEY_TAB); await tap(KEY_TAB); ok(h.tier == 4, "with a high castle Tab reaches the Legends"); await tap(KEY_3); ok(g.tool == "colossus", "there 3 is the colossus: %s" % g.tool); await tap(KEY_TAB); ok(h.tier == 1 and g.tool == "colossus", "one may look at another tier with it in the hand"); await tap(KEY_ESCAPE)
	# the pictures of the ground
	var t0 := Time.get_ticks_usec(); Glyph._plans.clear(); Glyph._flat = null; Glyph.drawn("trebuchet", 2, Tower.reach_of("trebuchet")); var t1 := Time.get_ticks_usec() - t0; ok(t1 < 40000, "the first picture of a reach takes %.1f ms" % (t1 / 1000.0)); t0 = Time.get_ticks_usec(); g.hold("trebuchet"); g.hover = g.w.land.gate; g.refresh_marks(); print("     a large tower in the hand, moved by one hexagon: %.1f ms" % ((Time.get_ticks_usec() - t0) / 1000.0)); g.hold("")
	t0 = Time.get_ticks_usec(); h.deal(); t1 = Time.get_ticks_usec() - t0; print("     the whole bar laid out at once: %.1f ms" % (t1 / 1000.0)); h.changed(); await get_tree().process_frame
	for id: String in Commanders.towers():
		h.bring(id); var gl: Glyph = h.cards[id].glyph; for r in 6:
			g.side = r; h.turn_glyphs(); var on := Hex.stand(Data.shape(id), Vector2i.ZERO, r); var m := Hex.middle(on)
			if gl.plan.on.size() != Data.size(id) or not on.all(func(u): return gl.plan.on.any(func(p): return p.distance_to(Hex.centre(u) - m) < 0.001)): ok(false, "%s turned by %d: the picture shows another ground" % [id, r])
		await to_card(h.cards[id].b); ok(h.tip.visible and h.tip_for == id and inside(h.tip), "%s: its help is there and whole (%d high)" % [id, h.tip.size.y]); var pics: Array = h.tip_box.find_children("*", "Control", true, false).filter(func(x): return x is Glyph)
		var far := Tower.cells_for(Glyph.flat(), id, Hex.stand(Data.shape(id), Vector2i.ZERO, g.side), g.side, Tower.reach_of(id)); var sees_ := Tower.reach_of(id) > 0; ok(pics.size() == int(sees_) and (not sees_ or pics[0].plan.sees.size() == far.size()), "with the %d hexagons it reaches from level ground (%s)" % [far.size(), pics.map(func(x): return x.plan.sees.size())])
	g.side = 0; await rest(); g.turn_view(PI / 3); h.turn_glyphs(); ok(h.cards.pikes.glyph.turn == 1, "the view turns, the pictures turn with it"); g.turn_view(-PI / 3); h.turn_glyphs(); h.show_tier(1)
## Of every card on the bar: its name and its price fit into it, its sign lies on it (never on more land than the card had anyway), it is in the picture.
func cells() -> void:
	var h: Hud = g.hud
	var end := -INF
	for id in shown():
		var c: Dictionary = h.cards[id]; if c.key.get_global_rect().position.x < end - 9.0: ok(false, "%s: its key lies on the ground of the one before it" % id)
		end = c.glyph.get_global_rect().end.x if c.glyph else -INF; var room: float = c.b.size.x; var words: float = c.label.get_theme_font("font").get_string_size(c.label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, c.label.get_theme_font_size("font_size")).x; if words > room - 2: ok(false, "%s: its name is %.0f wide, the cell %.0f" % [id, words, room])
		if c.row.get_combined_minimum_size().x > room - 2: ok(false, "%s: its prices are %.0f wide, the cell %.0f" % [id, c.row.get_combined_minimum_size().x, room])
		if not inside(c.b): ok(false, "%s is out of the picture" % id)
		if c.mark and not c.b.get_global_rect().grow(0.5).encloses(c.mark.get_global_rect()): ok(false, "%s: its sign lies beside its card" % id)
## More towers in a tier than keys: pages, his own first, then everybody's. (Without invented towers there is one page each: tools/many.sh barcheck.sh)
func the_pages() -> void:
	var h: Hud = g.hud; await rich(4); g.hold(""); h.show_tier(1); var all := []; var old := 13.0 + Hud.TAB + Hud.ROOM + 17.0
	for l: Array in [Data.WORK_IDS, ["raise", "lower"]]: old += 30.0 + l.reduce(func(a, id): return a + h.cell_width(id), 0.0)
	ok(h.deck.custom_minimum_size.x <= old - 3.0 and h.deck.custom_minimum_size.y == 200.0, "the bar takes no more room than one with a single page: %.0f of %.0f, 200 high" % [h.deck.custom_minimum_size.x, old - 4.0])
	for t in range(1, 5):
		var own := Data.TOWER_IDS.filter(func(id): return Data.tier(id) == t and id in Commanders.ALL[Commanders.now].towers and not Data.TOWERS[id].get("shared", false)); var l: Array = h.pages(t); var seen := []; for q in l: seen.append_array(q.ids)
		ok(l[0].ids.slice(0, 5) == own.slice(0, 5) and range(mini(5, own.size())).all(func(i): return h.cards[own[i]].kl.text == "12389"[i]), "tier %d: his first %d are on the first page, on the keys they always had" % [t, mini(5, own.size())])
		ok(seen == Hud.tower_ids(t) and l.all(func(q): return q.ids.size() <= Hud.TOWER_KEYS.length() and (q.ids.is_empty() or q.ids.all(func(id): return Hud.Shelf.shared(id) == q.shared))), "every tower on one page, his own and the shared ones apart: %s" % [l.map(func(q): return "%s %d" % [q.name, q.ids.size()])]); all.append_array(seen)
	ok(all.size() == Commanders.towers().size(), "%d towers in all" % all.size())
	for id: String in all: h.bring(id); ok(h.cards[id].on and h.tier == Data.tier(id) and id in h.page_ids(), "%s stands on page %d of tier %d" % [id, h.page + 1, h.tier]) if not (h.cards[id].on and id in h.page_ids()) else null
	h.show_tier(1); var n: int = h.pages(1).size(); await tap(KEY_Z)
	if n < 2: ok(h.page == 0 and h.tier == 1, "one page: Z changes nothing"); return
	ok(h.page == 1 and h.tier == 1 and towers_shown() == h.pages(1)[1].ids, "Z turns the page: %s" % [towers_shown()]); var one: String = h.page_ids()[0]; await tap(KEY_1); ok(g.tool == one, "there 1 is %s" % one); await tap(KEY_ESCAPE); await tap(KEY_4); ok(g.tool == "farm", "and 4 the farm, as ever"); await tap(KEY_ESCAPE)
	for i in n - 1: await tap(KEY_Z)
	ok(h.page == 0, "after the last page the first again"); await tap(KEY_Z); await tap(KEY_TAB); ok(h.tier == 2 and h.page == 0, "Tab always begins with his own")
	h.show_tier(1); var last: int = n - 1; await mouse(h.leaves[last].b.get_global_rect().get_center()); ok(h.page == last and h.page_ids().all(Hud.Shelf.shared), "a click on its plate opens the shared ones"); await rest(); await to_card(h.leaves[last].b); ok(h.tip.visible and inside(h.tip), "and the pointer says which they are"); await rest()
	h.help(); var said_: Array = h.window.find_children("*", "Label", true, false).map(func(q): return q.text).filter(func(q): return q.contains(" to ") and q.length() < 9); ok(said_ == ["0 to 9" if Hud.TOWER_KEYS.contains("0") and range(1, 5).any(func(t): return h.pages(t).any(func(q): return q.ids.size() > 5)) else "1 to 9"], "the help names the number keys there are: %s" % [said_]); h.resume()
	for q: Dictionary in h.leaves: if q.b.visible and not h.deck.get_global_rect().encloses(q.b.get_global_rect()): ok(false, "a plate hangs over the edge of the bar")
	g.rank = 1; h.changed(); h.show_tier(2, h.pages(2).size() - 1); ok(h.page_ids().all(func(id): return h.cards[id].lock.visible and not h.cards[id].ok), "a closed tier: its shared towers wear locks too"); await rich(4); h.show_tier(1)
## All towers on one sheet: L.
func the_list() -> void:
	var h: Hud = g.hud; await rich(4); g.hold(""); await tap(KEY_L); ok(h.modal() and h.window.has_meta("towers"), "L opens the sheet of all towers"); await wait(0.4); var l: Dictionary = h.window.get_meta("cards"); var all := Commanders.towers(); ok(l.size() == all.size() and all.all(func(id): return l.has(id)), "%d of them" % l.size())
	var frame := h.window.get_global_rect(); ok(inside(h.window) and l.values().all(func(b): return frame.encloses(b.get_global_rect())), "all in the picture: %s" % frame); var apart := true; var v: Array = l.values(); for i in v.size(): for k in i: if v[i].get_global_rect().grow(-1).intersects(v[k].get_global_rect().grow(-1)): apart = false
	ok(apart, "none on top of another"); var signs: Dictionary = h.window.get_meta("signs"); ok(signs.values().all(func(q): return frame.encloses(q[0].get_global_rect())), "%d signs above them" % signs.size())
	var grown_ := []; for id: String in l: l[id].mouse_entered.emit(); await get_tree().process_frame; await get_tree().process_frame; if not h.window.get_global_rect().is_equal_approx(frame): grown_.append(id)
	ok(grown_.is_empty(), "whatever tower the pointer is on, the sheet keeps its size: %s" % [grown_])
	for k: String in signs: await mouse(signs[k][0].get_global_rect().get_center()); var lit := all.filter(func(id): return l[id].modulate.a > 0.9); ok(lit.size() > 0 and lit == all.filter(func(id): return Hud.Shelf.is_for(id, k)) and h.window.get_meta("name").text == Data.TOWERS[l.keys().filter(func(id): return id in lit)[0]].name, "%s: %s" % [Hud.Shelf.name_of(k), ", ".join(lit.map(Data.short))])
	var id: String = all[-1]; await mouse(l[id].get_global_rect().get_center()); ok(not h.modal() and g.tool == id and h.cards[id].on, "a click takes %s in the hand, the bar shows its page" % id); g.hold(""); await tap(KEY_L); await tap(KEY_L); ok(not h.modal(), "L again closes it"); await tap(KEY_L); await tap(KEY_ESCAPE); ok(not h.modal() and g.tool == "", "so does Escape")
	h.TowerList.open(h, "air"); l = h.window.get_meta("cards"); ok(all.all(func(k): return (l[k].modulate.a > 0.9) == Traits.answers(k, "air")), "from a flying enemy's face it opens with those in the light that reach him"); h.close()
	g.rank = 1; h.changed(); await tap(KEY_L); await wait(0.3); l = h.window.get_meta("cards"); await mouse(h.window.get_meta("signs").armor[0].get_global_rect().get_center()); ok(all.all(func(k): return not l[k].has_meta("grey") or l[k].get_meta("grey").get_shader_parameter("faint") == (1.0 if Hud.Shelf.is_for(k, "armor") else 0.30)), "the grey ones fade like the others"); id = Hud.tower_ids(4)[0]; await mouse(l[id].get_global_rect().get_center()); ok(g.tool == "" and h.tier == 4 and h.hint.text.contains("first"), "one of a closed tier: the bar shows it and what opens it: %s" % h.hint.text.replace("\n", " / ")); await rich(4); h.show_tier(1)
func the_castle() -> void:
	var h: Hud = g.hud; g.rank = 1; g.res = {"gold": 10, "wood": 10, "stone": 10, "mana": 0}; g.workers = 3; h.changed(); await rest(); ok(h.rank_b.visible and h.rank_b.disabled and inside(h.rank_b), "poor: the button for the castle is there, but dark"); ok(not h.hire_b.visible or not h.rank_b.get_global_rect().intersects(h.hire_b.get_global_rect()), "it does not cover the one for hiring")
	await tap(KEY_K); ok(g.rank == 1 and h.hint.text.begins_with("You need"), "K says what is missing: %s" % h.hint.text)
	for k in Data.RES: g.res[k] = 900
	g.workers = 0; h.changed(); await tap(KEY_K); ok(g.rank == 1 and h.hint.text.contains("worker"), "without a worker: %s" % h.hint.text); g.workers = 3; h.changed(); var c: Dictionary = g.rank_cost(); var was: Dictionary = g.res.duplicate()
	await to_card(h.rank_b); ok(h.tip.visible and h.tip_for == "rank" and inside(h.tip), "the pointer on it brings its help"); await rest()
	await mouse(h.rank_b.get_global_rect().get_center()); ok(g.rank == 2 and g.workers == 2 and c.keys().all(func(k): return g.res[k] == was[k] - c[k]), "a click raises the castle for %s and one worker" % [c]); ok(h.tier == 2 and not h.cards.knight.lock.visible, "the Guard stands on the bar, without locks"); ok(h.big.visible and h.big.text.contains("Guard"), "and is called out: %s" % h.big.text); await wait(1.2)
	await tap(KEY_1 + Hud.tower_ids(2).find("knight")); ok(g.tool == "knight", "its key takes the knight"); await tap(KEY_ESCAPE); ok(h.rank_words.text.contains("Crown"), "the next step is the Crown"); g.rank = 4; h.changed(); ok(not h.rank_b.visible, "above the Legends there is nothing"); await tap(KEY_K); ok(h.hint.text.contains("Highest rank"), "K says so"); await wait(2.6)
## A good place for this tower: [cell, turn], the one that sees most of their road (high: that owes most to its height).
func place_for(id: String, high := false, within := 15.0) -> Array:
	var road: Dictionary = g.their_road(); var best := []; var most := -1.0; var home := Hex.centre(g.w.land.gate)
	for v: Vector2i in g.w.h: for r in (6 if Tower.fan_of(Data.TOWERS[id]) < 360 or Data.size(id) > 1 else 1):
		var on := Hex.stand(Data.shape(id), v, r); if Hex.middle(on).distance_to(home) > within or g.why_not(id, v, r) != "" or on.any(func(u): return road.has(u)): continue
		var sees := Tower.cells_for(g.w, id, on, r, Tower.reach_of(id)); var n := 0.0
		for u in sees: n += (1.0 if road.has(u) else 0.0) + (0.5 * sees[u] if high else 0.0)
		n -= Hex.middle(on).distance_to(home) * 0.05; if n > most: most = n; best = [v, r]
	return place_for(id, high, 99.0) if best.is_empty() and within < 99.0 else best          # on some homes the ledges for the oil begin further from the castle
## A place where the tower in the hand fits and hits their road at a turn, but not at the two turns before that, however it settles under the mouse: [cell, turn].
func one_turn(id: String) -> Array:
	var home := Hex.centre(g.w.land.gate); var road: Dictionary = g.their_road(); var was: int = g.side; var out := []; var l: Array = g.w.h.keys().filter(func(v): return Hex.centre(v).distance_to(home) < 40.0 and g.w.misfits(id, [v] as Array[Vector2i]).is_empty())
	for v: Vector2i in l:
		if out: break
		for r in 6:
			if out: break
			var on := Hex.stand(Data.shape(id), v, r); if not g.w.misfits(id, on).is_empty(): continue
			g.at_mouse = Hex.middle(on); var fit := range(6).filter(func(k): g.side = k; return g.w.misfits(id, Hex.stand(Data.shape(id), g.anchor_for(v, false), k)).is_empty()); if r in fit and not (r + 4) % 6 in fit and not (r + 5) % 6 in fit and Tower.cells_for(g.w, id, on, r, Tower.reach_of(id)).keys().any(func(c): return road.has(c)) and g.why_not(id, v, r) == "": out = [v, r]
	g.side = was; g.at_was = Vector2.INF; return out
## The mouse over the middle of the ground of a tower that stands there.
func over_place(id: String, at: Array) -> void:
	var on := Hex.stand(Data.shape(id), at[0], at[1]); var m := Hex.middle(on); var y: float = g.board.y_of(at[0]); g.want = Vector3(m.x, y, m.y); g.look = g.want; g.aim_camera(1.0); await point_at(Vector3(m.x, y, m.y))
func point_at(at: Vector3) -> void: var p: Vector2 = get_viewport().get_final_transform() * g.cam.unproject_position(at); var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
func turn_to(r: int) -> void:
	for i in 6: if g.side != r: await tap(KEY_R)
func the_aim() -> void:
	await rich(4); var h: Hud = g.hud; var climbs := 0; var worst := 0.0
	for id: String in Commanders.towers():
		var at := place_for(id, true); if at.is_empty(): ok(false, "%s: no place for it anywhere" % id); continue
		g.hold(id); await turn_to(at[1]); ok(g.side == at[1], "%s: R turns it" % id); await over_place(id, at); await wait(0.02); var d: Dictionary = Data.TOWERS[id]
		ok(g.hover == at[0] and g.why == "" and g.ghost.visible, "%s stands where the mouse is: %s %s" % [id, g.hover, g.why]); var on := Hex.stand(d.shape, g.hover, g.side); var road: Dictionary = g.their_road()
		var sees := Tower.cells_for(g.w, id, on, g.side, Tower.reach_of(id)); var hit := sees.keys().filter(func(v): return road.has(v)).size(); var more := 0; for v in sees: more += 0 if road.has(v) else sees[v]
		ok(g.hits == hit and g.marks.strikes.multimesh.instance_count == hit and h.hint.text != "", "%s would hit the road on %d hexagons" % [id, hit]); var edged := sees.keys().filter(func(v): return road.has(v) and sees[v] > 0).size(); ok(g.marks.steps.multimesh.instance_count == more and g.marks.rims.multimesh.instance_count == edged, "%s: %d golden steps and %d golden rims for what it owes to its height" % [id, more, edged]); climbs += more + edged
		var wide := Tower.fan_of(d); ok(g.marks.beam.visible == (wide < 360), "%s: %s" % [id, "an arrow at its front" if wide < 360 else "no arrow, it looks all round"]); if wide < 360: var f := Hex.front(d.shape, g.side); var b: Vector3 = g.marks.beam_at; var m := Hex.middle(on); ok((Vector2(b.x, b.z) - m).normalized().dot(f) > 0.999, "%s: the arrow stands before its front" % id)
		ok(g.marks.rays.multimesh.instance_count == (sees.size() if wide == 0 else 0), "%s: %d stretches of a straight line" % [id, g.marks.rays.multimesh.instance_count]); if d.get("near", 0) > 1: var blind := Glyph.blind_of(g.w, id, on, g.side, Tower.reach_of(id)).size(); ok(g.marks.stripes.multimesh.instance_count == blind and (blind > 0 or d.arc <= 30), "%s: %d hexagons are striped, too close" % [id, blind])          # (a fan of 30 degrees runs between the two hexagons before it: none is left to stripe)
		await wait(0.35); ok(g.ghost.position.distance_to(g.ghost_at) < 0.02, "%s: the preview has arrived" % id); h.tick(0.05); ok(h.hint.text.contains(" road hexagon") or h.hint.text.contains("No road in reach") or h.hint.text.contains("No road below it"), "%s: %s" % [id, h.hint.text.replace("\n", " / ")]); if g.lifted > 0 and g.hits > 0: ok(h.hint.text.contains("Height: +%d reach" % g.lifted), "and what the height gives: +%d" % g.lifted)
		var before := {}; for v in sees: before[v] = 1
		var way: Vector2 = Hex.front(d.shape, g.side); await tap(KEY_R); if Data.size(id) > 1: worst = maxf(worst, Hex.middle(Hex.stand(d.shape, g.hover, g.side)).distance_to(g.at_mouse))
		ok(absf(way.angle_to(Hex.front(d.shape, g.side))) > 1.0, "%s: one more R, another front" % id); g.hold(""); await get_tree().process_frame; ok(not g.marks.beam.visible and g.marks.steps.multimesh.instance_count == 0 and g.marks.stripes.multimesh.instance_count == 0 and g.marks.strikes.multimesh.instance_count == 0, "%s: put away, the signs are gone" % id)
	ok(climbs > 0, "some of them owe something to their height"); ok(worst < 1.25, "turned, a large tower stays under the mouse (at most %.2f from its middle)" % worst)
	# it lies wrong under the hand, another turn would fit: the hint says how often R
	for id: String in ["cannon", "trebuchet"]:
		if not id in Commanders.towers(): continue
		g.hold(id); var at := one_turn(id); if at.is_empty(): ok(false, "%s: no place that takes it only after two turns" % id); g.hold(""); continue
		await turn_to(posmod(at[1] + 4, 6)); await over_place(id, at); h.tick(0.05); var says_: String = h.hint.text; ok(not g.red.is_empty() and g.turns_to_fit() == 2 and says_.contains("R 2 times: fits"), "%s lies wrong: %s" % [id, says_.replace("\n", " / ")])
		await tap(KEY_R); await tap(KEY_R); h.tick(0.05); ok(g.red.is_empty() and not h.hint.text.contains("times"), "%s: two times R, and it fits" % id); g.hold("")
	# it glides
	var p := place_for("knight"); g.hold("knight"); await turn_to(p[1]); await over_place("knight", p); await wait(0.4); var a: Vector3 = g.ghost.position; var there := Hex.centre(Hex.next(p[0], 2)) - Hex.centre(p[0]); var q := a + Vector3(there.x, 0, there.y)
	await tap(KEY_R); var model_: Node3D = g.ghost.get_child(0); var left := absf(angle_difference(model_.rotation.y, -g.side * PI / 3)); ok(left < deg_to_rad(60.1), "R: the preview turns towards its new front (%.0f degrees left)" % rad_to_deg(left)); await wait(0.25); ok(absf(angle_difference(model_.rotation.y, -g.side * PI / 3)) < 0.02, "and is there a quarter of a second later")
	# a click builds what is shown, the chosen tower shows the same
	await turn_to(p[1]); await over_place("knight", p); await wait(0.1); var on_ := Hex.stand("trio", g.hover, g.side) if Data.shape("knight") == "trio" else Hex.stand(Data.shape("knight"), g.hover, g.side); var cell: Vector2i = g.hover; var fit: bool = g.why == ""
	var e := InputEventMouseButton.new(); var at_: Vector2 = get_viewport().get_final_transform() * g.mouse; e.position = at_; e.global_position = at_; e.button_index = MOUSE_BUTTON_LEFT; e.pressed = true; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
	ok(fit and g.towers.has(cell) and on_.all(func(u): return g.w.occ.has(u)), "a click builds it where its preview stood"); g.hold(""); g.pick(cell); await get_tree().process_frame; await get_tree().process_frame
	ok(g.hud.info.visible and inside(g.hud.info), "its panel is whole") if "info" in g.hud else null; ok(g.hud.info_box.find_children("*", "Control", true, false).any(func(x): return x is Glyph and x.plan.sees.size() > 0), "with a picture of its ground and reach"); ok(g.marks.beam.visible, "and its front is marked on the land"); g.pick(g.NOWHERE)
## A slow hand over the land: no large tower may jump to and fro.
func steady() -> void:
	await rich(4); g.hold(""); var home: Vector3 = g.home_view(); g.want = home; g.look = home; g.aim_camera(1.0); var s := Vector2(get_viewport().get_visible_rect().size)
	for id: String in ["mangonel", "ballista", "trebuchet", "cannon", "cathedral", "bastion", "colossus"]:
		g.hold(id); g.side = 1; var jumps := 0; var back := 0; var far := 0.0; var most := 0.0; var last := [Vector2i(-999, 0), Vector2i(-999, 0)]; var from: Vector2 = Vector2.ZERO; var walked := 0.0; var fits := 0; var shivers := 0
		for i in 240:
			var p: Vector2 = Vector2(s.x * 0.30 + s.x * 0.40 * i / 240.0, s.y * 0.50 + sin(i * 0.05) * s.y * 0.09); var e := InputEventMouseMotion.new(); e.position = get_viewport().get_final_transform() * p; e.global_position = e.position; Input.parse_input_event(e); await get_tree().process_frame
			if g.hover == g.NOWHERE: continue
			if from != Vector2.ZERO: walked += from.distance_to(g.at_mouse)
			from = g.at_mouse; var m := Hex.middle(Hex.stand(Data.shape(id), g.hover, g.side)); far = maxf(far, m.distance_to(g.at_mouse)); fits += int(g.why == "")
			if g.hover != last[1]:
				jumps += 1; if g.hover == last[0]: back += 1
				if last[1].x > -900: most = maxf(most, Hex.centre(g.hover).distance_to(Hex.centre(last[1])))
				last = [last[1], g.hover]
			var here: Vector2i = g.hover; for k in [Vector2(1, 0), Vector2(-1, 1)]: g.mouse = p + k; if g.anchor_for(g.under_mouse()) != here: shivers += 1
			g.mouse = p; g.under_mouse()
		ok(back <= 2, "%s: over %.0f hexagons of ground it moved %d times, %d of them back again" % [id, walked / Hex.S3, jumps, back]); ok(jumps <= walked / Hex.S3 * 1.9 + 3, "  no more than the way asks for"); ok(far < 1.9, "  never further than %.2f from the mouse" % far); ok(shivers <= jumps * 2 + 6, "  a trembling hand moved it %d times of 480" % shivers); print("     the longest step %.2f, it fitted %d of 240 times" % [most, fits])
	g.hold("")
func by_night() -> void:
	await rich(4); g.workers = 0; await tap(KEY_SPACE); await until(func(): return g.state == g.NIGHT); await wait(0.8); ok(shown().is_empty() and not g.hud.deck.visible, "by night the bar has slid away: %s" % [shown()]); await tap(KEY_1); await tap(KEY_4); await tap(KEY_Z); await tap(KEY_L); ok(g.tool == "" and not g.hud.modal(), "its keys do nothing"); ok(not g.hud.rank_b.visible, "the castle cannot be raised now"); var was: float = g.speed; await tap(KEY_TAB); ok(g.speed != was, "Tab: faster, %.0fx" % g.speed); await tap(KEY_TAB); await tap(KEY_TAB); await tap(KEY_K); ok(g.rank == 4 and g.state == g.NIGHT, "K does nothing"); g.queue.clear(); for f: Foe in g.foes.duplicate(): f.queue_free()
	g.foes.clear(); await until(func(): return g.state == g.BUILD, 20.0); await wait(1.0); ok(g.hud.deck.visible and g.hud.deck.offset_transform_position.y == 0.0 and g.hud.cards.has("archer") and g.hud.cards.archer.b.visible, "in the morning it is back")

# ------------------------------------------------------------------ pictures
var folder := "/tmp"
func snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_png("%s/hex_%s.png" % [folder, n]); print("taken ", n)
func pictures() -> void:
	folder = arg("out", folder); RenderingServer.render_loop_enabled = false; Engine.max_fps = 30; if arg("size", ""): var win := get_window(); win.mode = Window.MODE_WINDOWED; win.size = Vector2i(int(arg("size", "").get_slice("x", 0)), int(arg("size", "").get_slice("x", 1)))
	g.mouse = Vector2(-9000, 500); await until(func(): return g.state == g.BUILD and g.hud.cards.size() >= 18); g.hud.big.visible = false; g.hud.big_sub.visible = false; var h: Hud = g.hud; var tag := arg("tag", "")
	for s: String in arg("shot", "").split(","):
		s = s.trim_prefix("run4_"); g.set_process(true); if g.tool != "": g.hold("")
		h.close(); g.pick(g.NOWHERE); h.unsay(); for c in h.cards.values(): c.over = false
		g.rank = 1; g.side = 0; g.turned = true; g.res = {"gold": 240, "wood": 85, "stone": 60, "mana": 30}; g.workers = 3; g.want = g.home_view(); g.want_zoom = Daylight.PLAY; h.show_tier(1); h.changed(); g.aim_camera(1.0); var id := s.get_slice("-", 1); await get_tree().process_frame
		if s.begins_with("tier"): h.show_tier(int(s.right(1)))
		if s.begins_with("open"): g.rank = int(s.right(1)); g.res = {"gold": 640, "wood": 285, "stone": 260, "mana": 90}; h.show_tier(g.rank)
		if s.begins_with("page"): g.rank = int(s[4]); g.res = {"gold": 640, "wood": 285, "stone": 260, "mana": 90, "silver": 24}; h.show_tier(g.rank, int(s[5]) - 1)          # page12: tier 1, its second page
		if s.begins_with("list"): g.rank = int(s[4]); g.res = {"gold": 640, "wood": 285, "stone": 260, "mana": 90, "silver": 24}; h.show_tier(1); h.changed(); h.TowerList.open(h); if s.contains("-"): var l: Dictionary = h.window.get_meta("cards"); (l[id].mouse_entered if l.has(id) else h.window.get_meta("signs")[id][0].pressed).emit()          # list2-air, list4-archer: the pointer is on him
		if s.begins_with("castle"): h.say("castle", h.hp_medal)
		if s.begins_with("rank"): h.say("rank", h.rank_b)
		if s.begins_with("tip"): g.rank = 4 if not s.begins_with("tipshut") else 1; h.bring(id); h.changed(); h.cards[id].over = true; h.say(id)
		if s.begins_with("hold") or s.begins_with("pick"):          # hold-cannon, holdlow-cannon, holdnew-pikes (he has never turned one), pick-cannon
			await rich(4); var at := place_for(id, not s.begins_with("holdlow")); g.res = {"gold": 640, "wood": 285, "stone": 260, "mana": 90}; if at.is_empty(): print("no place for ", id); continue
			h.bring(id); print(s, " at ", at); if s.begins_with("holdnew"): g.turned = false
			var m := Hex.middle(Hex.stand(Data.shape(id), at[0], at[1])); g.want = Vector3(m.x, 0.6, m.y + 1.5); g.want_zoom = Daylight.PLAY * (0.72 if s.begins_with("hold") else 0.8); g.aim_camera(1.0)
			if s.begins_with("pick"): g.quiet = true; print(g.put_tower(id, at[0], true, at[1])); g.quiet = false; g.pick(at[0])
			else: g.hold(id); g.side = at[1]; g.set_process(false); g.hover = at[0]; g.refresh_marks(); g.glide(1.0)
		if s.begins_with("joy"): for k in Data.RES: g.res[k] = 900
		if s.begins_with("joy"): h.still = false; h.big.visible = true; h.big_sub.visible = true; h.unsay(); g.raise_rank(); await get_tree().create_timer(0.7).timeout; Engine.time_scale = 0.01
		h.turn_glyphs(); h.tick(0.1); h.tick(0.5); g.aim_camera(1.0); for i in 5: await get_tree().process_frame
		if g.tool != "": h.tick(0.02)
		await snap(tag + s); if s.begins_with("joy"): Engine.time_scale = 1.0; h.still = true; h.big.visible = false; h.big_sub.visible = false
	get_tree().quit()
