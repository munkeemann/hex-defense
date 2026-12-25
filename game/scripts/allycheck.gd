extends "res://scripts/runcheck.gd"
## The castles that grow, the alliance and the ally's house: tools/runtest.sh ally. Rules first, then a valley with real clicks; the scene starts anew several times.
static var at_ := 0
static var badly := 0
static var mem := {}
func run() -> void:
	g = get_parent(); await wait(0.25); bad = badly; at_ += 1; print("\nSTEP ", at_)
	if "--break" in OS.get_cmdline_user_args(): await load("res://scripts/allybreakcheck.gd").run(self); badly = bad; return
	match at_:
		1: castles(); offers(); loans(); Run.forget(); next({"seed": 2001})
		2: await seventh()
		3: await taken_up()
		4: await old_file()
	badly = bad
	if at_ == 4: Run.forget(); print("ALLY CHECK failures: ", bad); print("RUN CHECK failures: ", bad); get_tree().quit(mini(bad, 1))
func next(how: Dictionary) -> void: badly = bad; g.anew(how)
## A model whose parts say at which rank they stand, as the castles have them.
func castles() -> void:
	var n := Node3D.new(); add_child(n)
	for k: String in ["R1_4", "R1_1", "R2_4", "R3_4", "R4_4"]: var q := Node3D.new(); q.name = k; q.position.x = 1.0; n.add_child(q)
	var seen := func() -> String: return " ".join(n.get_children().filter(func(q): return q.visible).map(func(q): return String(q.name)))
	var want_ := ["R1_4 R1_1", "R1_4 R2_4", "R1_4 R2_4 R3_4", "R1_4 R2_4 R3_4 R4_4"]; var got := []; for r in 4: Castle.dress(n, r + 1); got.append(seen.call())
	ok(got == want_, "each rank shows its own parts: %s" % [got]); Castle.dress(n, 1); Castle.rise(n, 1, 2); var tw: Tween = n.get_meta("rising"); tw.custom_step(1.3); ok(seen.call() == want_[1] and not tw.is_valid() or seen.call() == want_[1], "raised it shows the next ones within about a second: %s" % seen.call())
	Castle.rise(n, 2, 3); (n.get_meta("rising") as Tween).custom_step(0.2); Castle.dress(n, 1); ok(seen.call() == want_[0] and n.get_children().all(func(q): return q.scale.is_equal_approx(Vector3.ONE) and q.position.x == 1.0), "taken back in the middle of it everything is as it was"); n.queue_free()
	for c: String in Commanders.ORDER:
		var m := Castle.make(c); var low := range(1, 5).map(func(r): Castle.dress(m, r); return Castle.parts(m).filter(func(q): return q.visible).size()); ok(range(1, 5).all(func(r): return Nine.pic(Castle.pic(c, r)) != null), "%s: a castle and its picture at every rank (%s, parts %s, %s)" % [c, "its own" if Castle.is_there("castle_" + c) else "stand-in", low, Castle.pic(c, 4)]); m.free()
func offers() -> void:
	var all := {}; for i in 15: all["c%d" % i] = {"colors": [["white", "blue", "red", "green", "black"][i % 5]], "lend": ["x%d" % i, "y%d" % i]}
	var wrong := []; var seen := {}
	for s in 200:
		var lead: Array = [["white", "blue"], ["red"], ["black"]][s % 3]; var a: Array = Alliance.offer(s, lead, [], all); var cs: Array = a.map(func(x): return all[x.who].colors[0]); for x in a: seen[x.who] = true
		if a.size() != 3 or a != Alliance.offer(s, lead, [], all) or cs.any(func(c): return c == lead[0]) or cs[0] == cs[1] or cs[1] == cs[2] or cs[0] == cs[2]: wrong.append(s)
		var b: Array = Alliance.offer(s, lead, [{"who": a[0].who, "branch": a[0].branch}], all); if b.any(func(x): return all[x.who].colors[0] == cs[0]) or b.size() != 3: wrong.append(-s)
	ok(wrong.is_empty() and seen.size() == 15, "fifteen commanders, 200 seeds: three colours, never one that is there already, and everybody comes some day: %s" % [wrong.slice(0, 5)])
	for c: String in Commanders.ORDER: var a: Array = Alliance.offer(7, Commanders.ALL[c].colors, []); var t := Alliance.table(); ok(a.size() == (3 if t.keys().filter(func(k): return k != c).size() > 1 else 2) and a.all(func(x): return x.who != c), "%s is offered: %s" % [c, a.map(func(x): return "%s with %s" % [x.who, x.branch])])
func loans() -> void:
	for c: String in Alliance.LOAN:
		var l: Array = Alliance.LOAN[c].towers; var ready_ := Alliance.loan(c); ok(l.size() == 6 and l.all(func(id): return Data.TOWERS.has(id) and id in Commanders.ALL[c].towers and not id in Commanders.SHARED and Data.tier(id) < 5), "%s lends six of his own, %d of them finished: %s" % [c, ready_.size(), ready_])
		ok(Alliance.LOAN[c].lend.all(func(b): return Commanders.ALL[c].tree.has(b)) and Data.TOWERS.has("seat_" + c) and Data.size("seat_" + c) in [2, 3, 4], "     two branches, and a house on %d hexagons" % Data.size("seat_" + c))
		var was := Commanders.now; Commanders.now = c          # what he really gets when he leads: a lent tower he has himself is changed for another (Alliance.SPARE)
		for d: String in Alliance.LOAN: if d != c: var gets := Alliance.lends(d); ok(not gets.any(func(id): return id in Commanders.ALL[c].towers) and gets.all(func(id): return id in Commanders.ALL[d].towers and gets.count(id) == 1) and gets.size() == 6, "     nothing %s lends does %s have himself: %s" % [d, c, gets])
		Commanders.now = was
	for c: String in Commanders.ORDER: for d: String in Alliance.LOAN: if d != c:
		for b: String in Alliance.LOAN[d].lend:
			var mine := {}; for s: Dictionary in Commanders.skills(c): for k: String in s.does: if not k in Skills.FOR_TOWERS + Skills.FARTHEST + ["tier", "who", "arc"]: mine[k] = s.id
			var twice := []; for s: Dictionary in Commanders.ALL[d].tree[b].skills: for k: String in s.does: if mine.has(k): twice.append("%s and %s: %s" % [mine[k], s.id, k])
			ok(twice.is_empty(), "%s with the %s branch: no skill hides another %s" % [c, b, twice])
	ok(range(1, 6).map(Alliance.price)[0].is_empty() and Alliance.price(5).is_empty() and Alliance.price(2) == {"gold": 60, "wood": 20, "stone": 25}, "a level of the house: %s" % [range(2, 5).map(Alliance.price)])
## Two for each commander who can come at all, three at most.
func cards_() -> int: return mini(3, 2 * Alliance.table().keys().filter(func(k): return k != g.commander).size())
func rich() -> void: g.res = {"gold": 3000, "wood": 900, "stone": 1500, "mana": 500, "silver": 60}; g.workers = 12; g.hud.changed()
func spot(id: String) -> Array: return Alliance.place_for(g, id)
func seventh() -> void:
	ok(g.run != null and g.run.allies.is_empty() and Commanders.allies.is_empty(), "a run begins without an ally"); rich(); g.rank = 2; g.day = 6; g.run.past = range(1, 7).map(func(n): return g.run.plan(n).mood); g.run.decided = 6; g.begin_day(); mem.three = g.run.calls.duplicate(true)
	ok(g.run.calls.size() == cards_() and not g.hud.modal(), "day 7: three offer an alliance, first the morning is told: %s" % [g.run.calls.map(func(x): return x.who + "/" + x.branch)]); ok(await until(func(): return g.hud.modal(), 9.0) and g.hud.window.has_meta("alliance") and inside(g.hud.window), "then the window opens by itself")
	var cards: Array = g.hud.window.get_meta("cards"); ok(cards.size() == cards_() and cards.all(inside) and g.hud.main_b.disabled, "three cards, nothing picked yet"); ok(cards.all(func(b): return b.get_children().all(func(q): return not q is Label or q.get_minimum_size().x <= 326.0)), "every word stands on its card, and his house beside him"); cards[1].pressed.emit(); ok(g.hud.main_b.disabled, "a click that was meant for the land picks nothing"); await wait(0.7)
	await tap(KEY_ENTER); ok(g.run.allies.is_empty(), "Enter without a card does nothing"); await tap(KEY_ESCAPE); ok(button("Keep playing") != null, "Esc: the pause menu"); await tap(KEY_ESCAPE); await wait(0.3); ok(g.hud.modal() and g.hud.window.has_meta("alliance") and g.run.calls == mem.three, "after it the same three")
	await tap(KEY_ESCAPE); await tap(KEY_ESCAPE); await wait(0.8); g.hud.close(); g.start_night(); ok(g.state == g.BUILD and g.hud.window.has_meta("alliance"), "the horn asks first, too"); var plans: Dictionary = g.run._plans.duplicate(); g.run.foretell(3); ok(g.run._plans.keys() == plans.keys() and g.run.past.size() == 6, "looking ahead changes nothing")
	await wait(0.7); cards = g.hud.window.get_meta("cards"); var i := maxi(0, mem.three.find_custom(func(x): return x.who == ("tollkeeper" if Commanders.drafts else "thane"))); await press(cards[i]); ok(not g.hud.main_b.disabled and g.hud.main_b.text.begins_with("Ally with"), "a card, then the golden button: %s" % g.hud.main_b.text); await press(g.hud.main_b)
	var a: Dictionary = g.run.allies[0]; mem.who = a.who; var gift: String = Alliance.skills(a)[0].id; ok(not g.hud.modal() and g.run.allies.size() == 1 and a.who == mem.three[i].who and Commanders.allies == g.run.allies, "%s has joined" % a.who); ok(gift in g.skills and gift in g.morning.skills, "his first skill is a gift: %s" % gift); ok(Run.kept().allies == g.run.allies, "kept at once")
	var id := Alliance.seat(a.who); var lent: Array = Alliance.loan(a.who); ok(lent.all(func(t): return t in Commanders.towers() and g.rank_for(t) == 0), "his towers are on the bar, closed as long as he has no house");
	g.catch_up(); var gone: Array = range(1, 5).reduce(func(o, n): return o + Hud.tower_ids(n).filter(func(q): return not g.hud.cards.has(q)), []); ok(gone.is_empty(), "every tower of every tier keeps its card when an ally joins, missing: %s" % [gone])
	for n in range(1, 5): g.hud.show_tier(n); ok(g.hud.page_ids().all(func(q): return g.hud.cards.has(q) and g.hud.cards[q].b.visible), "     tier %d shows its %d towers" % [n, g.hud.page_ids().size()])
	g.hud.show_tier(1)
	g.start_night(); ok(g.state == g.BUILD and g.tool == id, "the horn waits for his house and puts it into the hand"); g.hold("");
	if g.tool != id: g.hold(id)
	# placing it: free, no worker, turned with R, refused where no tower could stand
	var at: Array = spot(id); ok(at.size() == 2, "there is room for it: %s" % [at]); var res_: Dictionary = g.res.duplicate(); var hands: int = g.workers; ok(Alliance.why_not(g, id, g.w.land.castle, 0) != "" and not Alliance.place(g, id, g.w.land.castle, 0), "not on the castle's hill")
	var s0: int = g.side; await tap(KEY_R); ok(g.side != s0, "R turns it"); g.side = at[1]; ok(g.use(id, at[0], g.side), "it is put down: %s" % g.why); g.hold(""); var t: Tower = Alliance.house(g, a.who); ok(t != null and t.lvl == 1 and t.side == at[1] and g.res == res_ and g.workers == hands, "it stands at once, free of cost and work")
	await wait(0.7); ok(Alliance.figure(t) != null and Hex.at(Alliance.figure(t).global_position.x, Alliance.figure(t).global_position.z) in t.foot, "he stands beside it, on its ground"); ok(not id in Data.TOWER_IDS and t.owes() == 0, "it is on no card and owes no pick")
	var one: Array = lent.filter(func(x): return Data.tier(x) == 1); var two: Array = lent.filter(func(x): return Data.tier(x) == 2); ok(one.all(func(x): return g.hud.refusal(x) == ""), "level 1 opens %s" % [one]); ok(two.all(func(x): return g.hud.refusal(x).contains("house")), "and not %s: %s" % [two, g.hud.refusal(two[0]) if two else ""]); g.catch_up(); g.hud.changed()
	# its panel, its levels, its skills
	g.pick(t.cell); await wait(0.45); ok(g.hud.info.visible and button_in("Raise") != null and inside(g.hud.info), "a click on it opens its panel"); var sk: Array = Alliance.skills(a); g.res.gold = 9000; ok(Skills.why_not(g, sk[1].id) == "House level 2", "his second skill waits for the house: %s" % Skills.why_not(g, sk[1].id))
	var c: Dictionary = Alliance.price(2); res_ = g.res.duplicate(); hands = g.workers; await tap(KEY_U); ok(t.lvl == 2 and g.workers == hands - 1 and g.res.gold == res_.gold - c.gold and g.res.stone == res_.stone - c.stone, "U raises it for %s and a worker" % [c]); ok(two.all(func(x): return g.hud.refusal(x) == "" ), "level 2 opens %s" % [two])
	ok(Skills.why_not(g, sk[1].id) == "" and Skills.learn(g, sk[1].id), "and his second skill"); ok(Skills.why_not(g, sk[2].id) == "House level 3", "not the third");
	await wait(1.4); if two: var b := best_for(two[0]); ok(not b.is_empty() and g.use(two[0], b[0], b[1]), "one of his towers is built: %s" % two[0])
	# moved once a day, never sold
	g.pick(t.cell); await wait(0.45); var was_: Vector2i = t.cell; await tap(KEY_DELETE); ok(g.tool == id and Alliance.house(g, a.who) == t, "Delete does not take it down, it takes it into the hand; the old one still stands"); var to: Array = other_place(id, was_); ok(to.size() == 2 and g.use(id, to[0], to[1]), "it is moved to %s" % [to]); g.hold("")
	t = Alliance.house(g, a.who); ok(t.lvl == 2 and t.cell != was_ and g.towers.values().filter(func(x): return x.d.has("seat")).size() == 1 and not g.w.occ.has(was_), "same level, one house, its old ground is free"); g.pick(t.cell); g.remove(t.cell); ok(g.tool == "" and Alliance.why_not_move(g, t) == "Moved already today", "only once a day")
	ok(Alliance.why_not(g, id, t.cell, t.side) == "", "its own ground does not stand in its way")
	# the night, and the same day again
	g.run.asked = []; g.hold(""); g.pick(g.NOWHERE); g.start_night(); ok(g.state == g.DUSK, "now the horn sounds"); ok(Alliance.why_not_move(g, t) == "Only by day" and Alliance.why_not_raise(g, t) == "Only by day", "by night it is left alone"); g.hud.changed()
	mem.cell = t.cell; mem.side = t.side; mem.gift = gift; next({"load": true})
func button_in(n: String) -> Button: return g.hud.info.find_child(n, true, false) as Button
func best_for(id: String) -> Array:
	for v: Vector2i in g.w.h: for t in 6: if g.why_not(id, v, t) == "": return [v, t]
	return []
func other_place(id: String, not_: Vector2i) -> Array:
	for v: Vector2i in g.w.h: if Hex.dist(v, not_) > 4: for t in 6: if Alliance.why_not(g, id, v, t) == "": return [v, t]
	return []
func taken_up() -> void:
	await wait(0.6); var t := Alliance.house(g, mem.who); ok(g.run.allies.size() == 1 and Commanders.allies.size() == 1 and t != null and t.lvl == 2 and t.cell == mem.cell and t.side == mem.side, "left in the night and taken up again: he and his house are there, level %d" % (t.lvl if t else 0)); if not t: next({"seed": 2001}); return
	ok(g.rank == 2 and Castle.pic(g.commander, 2) == g.hud.castle_pic(), "the castle has its rank"); ok(mem.gift in g.skills and int(t.deed.memory.get("moved", -1)) == 6, "his gift, and that the house was moved")
	if g.state != g.BUILD: g.state = g.BUILD
	# the day again from its morning: he stays, his house has to be placed anew, for it was not there in the morning
	g.restore(g.morning); ok(g.rank == 2 and Commanders.allies.size() == 1 and Alliance.homeless(g) == mem.who and mem.gift in g.skills, "the same day once more: he is there, his house is to be placed again"); ok(g.run.calls.is_empty(), "nobody asks twice")
	ok(await until(func(): return g.tool == Alliance.seat(mem.who), 9.0), "it lies in the hand after the words of the morning"); var at: Array = spot(g.tool); g.use(g.tool, at[0], at[1]); g.hold(""); t = Alliance.house(g, mem.who); ok(t and t.lvl == 1, "placed again")
	# levels up to the last, and the wealth of a run
	rich(); g.res.mana = 900; for i in 3: Alliance.raise(g, t)
	ok(t.lvl == 4 and Alliance.why_not_raise(g, t) == "Highest level already" and Alliance.price(5).is_empty(), "up to level 4"); g.pick(t.cell); await wait(0.4); ok(g.hud.info.visible and button_in("Raise") == null, "its panel then has no button to raise"); g.pick(g.NOWHERE)
	ok(Alliance.loan(mem.who).all(func(x): return g.hud.refusal(x) == "" or not g.hud.refusal(x).contains("house")), "all he lends is open")
	var m: Dictionary = g.save(); g.restore(m); t = Alliance.house(g, mem.who); ok(t.lvl == 4 and t.cell == at[0], "saved and back: level 4")
	# his skills in the window
	rich(); await tap(KEY_B); ok(g.hud.modal() and g.hud.window.get_meta("nodes").size() == 12, "the skills: his own twelve"); await tap(KEY_TAB); ok(g.hud.window.get_meta("nodes").size() == 4 and inside(g.hud.window), "Tab: the four lent ones"); await tap(KEY_TAB); ok(g.hud.window.get_meta("nodes").size() == 12, "and back"); await tap(KEY_ESCAPE)
	ok(g.hud.seals.get_child_count() == 1 and inside(g.hud.seals.get_child(0)), "his medal beside the portrait")
	# no room: he waits until tomorrow
	g.towers.erase(t.key()); g.w.clear(t.foot); t.queue_free(); var free_: Array = g.w.h.keys().filter(func(v): return not g.w.occ.has(v)); for v in free_: g.w.occ[v] = v
	ok(not Alliance.room(g, Alliance.seat(mem.who)) and Alliance.housed(g) and g.tool == "", "no room anywhere: said, and the horn is free"); for v in free_: g.w.occ.erase(v)
	ok(Alliance.room(g, Alliance.seat(mem.who)) and not Alliance.housed(g), "room again: it lies in the hand"); g.hold("")
	for r in range(1, 5): g.rank = r; g.restore(g.save()); ok(g.rank == r and Castle.parts(g.castle).all(func(q): return q.visible == Castle.stands(q, r)), "the castle comes back with rank %d" % r)
	# a file from before there were allies, on day 9
	g.day = 8; g.run.allies = []; Commanders.allies = []; g.skills = []; for x: Tower in g.towers.values(): if x.d.has("seat"): g.towers.erase(x.key())
	g.morning = g.save(); g.run.keep(g.morning); var d := Run._read(Run.file()); d.erase("allies"); var f := FileAccess.open(Run.file(), FileAccess.WRITE); f.store_var(d); f.close(); g.leaving = false; badly = bad; g.run.allies = []; Run.coming = {"load": true}; get_tree().reload_current_scene()
func old_file() -> void:
	await wait(0.6); ok(g.run != null and g.day == 8 and g.run.allies.is_empty() and g.run.calls.size() == cards_(), "a run from before the allies, day 9: it opens, and they ask on this day"); ok(await until(func(): return g.hud.modal() and g.hud.window.has_meta("alliance"), 9.0), "the window opens")
	var i := maxi(0, g.run.calls.find_custom(func(x): return x.who == "tollkeeper")); var before_: int = g.res.get("silver", 0); await wait(0.7); var b: Button = g.hud.window.get_meta("cards")[i]; await press(b); var who: String = g.run.calls[i].who; await press(g.hud.main_b); ok(g.run.allies.size() == 1 and g.run.calls.is_empty(), "picked: %s" % who)
	if who == "tollkeeper": ok(g.res.silver == before_ + Alliance.SILVER and g.gains().any(func(q): return q[0] == "silver" and q[1] > 0), "she brings silver, and more each dawn"); g.hud.changed(); ok(g.hud.nums.silver.is_visible_in_tree(), "which one sees")
	g.run.deal(); ok(g.run.calls.is_empty(), "only once")
