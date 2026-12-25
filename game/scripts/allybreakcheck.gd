extends RefCounted
## The alliance, broken on purpose: tools/runtest.sh ally --break [--pair=2]. Every leader with every ally: the game is left and taken up again at each step (three cards on the table, no house yet, a house and lent towers, in the middle of the night), the choice and the house are done with a gamepad alone, orders are undone, the night runs at three times the speed, the run is lost, tried again, won and goes on, and the next run knows nothing of it. Called by allycheck.gd (c), about a quarter of a minute for each pair.
const PAIRS := [["marshal", "thane", "fire"], ["marshal", "tollkeeper", "silver"], ["thane", "marshal", "order"], ["thane", "tollkeeper", "feathers"], ["tollkeeper", "thane", "forge"], ["tollkeeper", "marshal", "light"], ["admiral", "marshal", "order"], ["admiral", "thane", "fire"], ["admiral", "tollkeeper", "silver"], ["marshal", "admiral", "tide"], ["thane", "admiral", "fleet"], ["tollkeeper", "admiral", "tide"], ["druid", "marshal", "light"], ["druid", "thane", "forge"], ["druid", "tollkeeper", "feathers"], ["druid", "admiral", "fleet"], ["marshal", "druid", "claws"], ["thane", "druid", "growth"], ["tollkeeper", "druid", "claws"], ["admiral", "druid", "growth"]]
static var n := -1
static var step := 0
static var mem := {}
static func run(c: Node) -> void:
	var g: Node3D = c.g; var last := PAIRS.size()
	for a: String in OS.get_cmdline_user_args(): if a.begins_with("--pair="): if n < 0: n = int(a.get_slice("=", 1)) - 1; step = 6
	else: last = int(a.get_slice("=", 1)) + 1
	step += 1; if n < 0 or step > 6: n += 1; step = 0
	if step == 0:
		if n > 0: c.ok(g.run != null or Commanders.allies.is_empty(), "nothing is left of the run before")
		if n >= last: Run.forget(); print("ALLY CHECK failures: ", c.bad); print("RUN CHECK failures: ", c.bad); c.get_tree().quit(mini(c.bad, 1)); return
		Run.forget(); Commanders.picked = PAIRS[n][0]; c.next({"seed": 2001 + n}); return
	print("--- %s, step %d" % [" + ".join(PAIRS[n]), step]); var x: Array = PAIRS[n]
	match step:
		1: await cards(c, x)
		2: await picks(c, x)
		3: await houses(c, x)
		4: await again(c, x)
		5: await torn(c, x)
		6: await beyond(c, x); Run.forget(); c.next({})
static func cards(c: Node, x: Array) -> void:
	var g: Node3D = c.g; c.ok(g.commander == x[0] and g.run.allies.is_empty() and Commanders.allies.is_empty() and g.towers.is_empty(), "a new run of %s begins alone" % x[0])
	c.rich(); g.rank = 3; g.day = 6; g.run.past = range(1, 7).map(func(i): return g.run.plan(i).mood); g.run.decided = 6; g.begin_day(); g.morning = g.save(); mem.three = g.run.calls.duplicate(true)
	c.ok(await c.until(func(): return g.hud.modal() and g.hud.window.has_meta("alliance"), 9.0), "three offer it"); c.next({"load": true})
static func picks(c: Node, x: Array) -> void:
	var g: Node3D = c.g; c.ok(g.run.calls == mem.three and g.run.allies.is_empty(), "left with the cards on the table: the same three lie there"); c.ok(await c.until(func(): return g.hud.modal() and g.hud.window.has_meta("alliance"), 9.0), "and are asked for again")
	g.run.calls[0] = {"who": x[1], "branch": x[2]}; g.hud.close(); g.hud.decree(); await c.wait(0.8); mem.silver = g.res.get("silver", 0); await tap(g, JOY_BUTTON_RIGHT_STICK); await tap(g, JOY_BUTTON_A)          # with the pad alone from here
	c.ok(Gamepad.on and not g.hud.main_b.disabled, "pad: A takes the card: %s" % g.hud.main_b.text); for i in 6: if g.pad.lit != g.hud.main_b: await tap(g, JOY_BUTTON_DPAD_DOWN)
	c.ok(g.pad.lit == g.hud.main_b, "down to the golden button"); await tap(g, JOY_BUTTON_A); c.ok(g.run.allies.size() == 1 and g.run.allies[0].who == x[1] and g.run.allies[0].branch == x[2] and not g.hud.modal(), "A: he has joined"); c.next({"load": true})
static func houses(c: Node, x: Array) -> void:
	var g: Node3D = c.g; var id := Alliance.seat(x[1]); c.ok(g.run.allies.size() == 1 and g.run.calls.is_empty() and Alliance.homeless(g) == x[1] and Alliance.skills(g.run.allies[0])[0].id in g.skills, "left before his house stood: he is there, with his gift"); c.ok(g.res.get("silver", 0) == mem.silver + (Alliance.SILVER if x[1] == "tollkeeper" else 0), "his silver came once: %d" % g.res.get("silver", 0))
	c.ok(await c.until(func(): return g.tool == id, 9.0), "the house comes into the hand by itself"); await tap(g, JOY_BUTTON_LEFT_STICK)
	await tap(g, JOY_BUTTON_B); await c.wait(0.3); c.ok(g.tool == "" and g.hud.line()[0].begins_with("Hold Y: place the house"), "B puts it away, the line says how to get it back: %s" % g.hud.line()[0]); await held(c, JOY_BUTTON_Y, 1.1); c.ok(g.tool == id and g.state == g.BUILD, "Y held: there it is, and it stays day")
	var s: int = g.side; await tap(g, JOY_BUTTON_X); c.ok(g.side == (s + 1) % 6, "X turns it"); var at: Array = Alliance.place_for(g, id); g.side = at[1]; g.hold(""); g.hold(id); await to(c, at[0]); c.ok(g.hover == at[0], "the stick brings it to %s: %s" % [at[0], g.hover]); var purse: Dictionary = g.res.duplicate(); await tap(g, JOY_BUTTON_A); var t := Alliance.house(g, x[1])
	c.ok(t != null and g.res == purse and g.tool == "", "A puts it down, for nothing"); if t == null: t = by_hand(g, id)
	await c.wait(0.9); await to(c, t.cell); await tap(g, JOY_BUTTON_A); c.ok(g.picked == t.key(), "A on it: its panel"); await c.wait(0.5); await tap(g, JOY_BUTTON_Y); c.ok(t.lvl == 2, "Y raises it: level %d" % t.lvl); await c.wait(0.5)
	await tap(g, JOY_BUTTON_X); c.ok(not "take down" in g.pad.note, "a short X does not speak of taking it down: %s" % g.pad.note); await held(c, JOY_BUTTON_X, 0.9); c.ok(g.tool == id, "X held: in the hand to be moved"); await tap(g, JOY_BUTTON_B); c.ok(Alliance.house(g, x[1]) == t and t.lvl == 2 and Alliance.why_not_move(g, t) == "", "B: it stays where it is and may still be moved")
	# a day full of orders, then left
	c.rich(); g.res.mana = 900; Alliance.raise(g, t); Alliance.raise(g, t); await c.wait(0.3); var stood := []
	for k: String in Alliance.loan(x[1]):
		g.workers = 9; var b: Array = c.best_for(k); if b.is_empty(): print("     no place for %s here" % k); continue
		if g.use(k, b[0], b[1]): stood.append(k)
		else: c.ok(false, "%s cannot be built: %s" % [k, g.why])
	c.ok(stood.size() >= 4, "level 4: his towers stand: %s" % [stood]); var sk := Alliance.skills(g.run.allies[0]); g.res = {"gold": 3000, "wood": 900, "stone": 1500, "mana": 900, "silver": 60}; for i in range(1, 4): c.ok(Skills.learn(g, sk[i].id), "his skill %s is learnt %s" % [sk[i].name, Skills.why_not(g, sk[i].id)])
	if x[0] == "marshal": for k: String in ["frost", "spire"]:          # a run from the time when they were his: what stands there stays his, and gets better
		var b: Array = c.best_for(k); c.ok(not k in Commanders.ALL.marshal.towers and not b.is_empty(), "%s is no longer the Marshal's" % k); if b.is_empty(): continue
		g.put_tower(k, b[0], true, b[1]); g.workers = 9; var old: Tower = g.towers.values().filter(func(t_): return t_.id == k)[0]; var hit: float = old.dmg(); g.upgrade(old, "a"); c.ok(old.lvl == 2 and old.dmg() > hit, "but an old one of his can still be raised: level %d" % old.lvl)
	g.hold(""); await c.wait(0.4); mem.day = tidy(g.save()); g.run.keep(g.save()); c.next({"load": true})
static func again(c: Node, x: Array) -> void:
	var g: Node3D = c.g; var now := tidy(g.save()); c.ok(now == mem.day, "left with everything built: all is as it was %s" % ["" if now == mem.day else differs(mem.day, now)])
	if x[0] == "marshal": c.ok(["frost", "spire"].all(func(k): return g.towers.values().any(func(t_): return t_.id == k and t_.lvl == 2)), "his old frost and lightning stand there again, level 2")
	for t: Tower in g.towers.values():
		if t.d.has("seat") or g.towers.get(t.key()) != t: continue
		var had: Dictionary = g.res.duplicate(); var paid: Dictionary = t.spent.duplicate(); var hands: int = g.workers; var id := t.id; g.remove(t.key()); if g.towers.has(t.key()) and g.towers[t.key()] == t: print("     %s stays: something stands on it" % id); continue
		c.ok(paid.keys().all(func(k): return g.res[k] == had[k] + paid[k]) and g.workers == hands + 1, "%s undone: %s and a worker are back" % [id, paid]); break
	# the same day once more, from its morning
	g.restore(g.morning); c.ok(Alliance.homeless(g) == x[1] and g.run.calls.is_empty() and g.skills == g.morning.skills and Alliance.skills(g.run.allies[0])[0].id in g.skills and g.res == g.morning.res, "the day again: he is there with his gift, the stores as in the morning"); c.ok(await c.until(func(): return g.tool == Alliance.seat(x[1]), 9.0), "and his house lies in the hand")
	var u := by_hand(g, Alliance.seat(x[1])); g.hold(""); c.rich(); for i in 3: Alliance.raise(g, u)
	for k: String in Alliance.loan(x[1]).slice(0, 4): g.workers = 9; var b: Array = c.best_for(k); if b: g.use(k, b[0], b[1])
	g.hold(""); await c.wait(0.4); mem.house = [u.cell, u.side, u.lvl]; g.hp = 90.0; g.start_night(); c.ok(await c.until(func(): return g.state == g.NIGHT, 8.0), "the horn sounds, night"); await c.wait(1.0); g.pick(u.key()); await c.wait(0.3); c.ok(g.hud.info.visible and c.button_in("Raise") == null and c.button_in("Move") == null, "by night its panel offers nothing"); var l := u.lvl; await c.tap(KEY_U); await c.tap(KEY_DELETE); c.ok(u.lvl == l and Alliance.house(g, x[1]) == u, "nor do the keys"); c.next({"load": true})
static func torn(c: Node, x: Array) -> void:
	var g: Node3D = c.g; var t := Alliance.house(g, x[1]); c.ok(g.state == g.BUILD and t != null and [t.cell, t.side, t.lvl] == mem.house, "left in the night: the day is back, his house where it was"); if t == null: t = by_hand(g, Alliance.seat(x[1]))
	await c.wait(0.5); g.hold(""); g.hp = 1e6; g.start_night(); await c.until(func(): return g.state == g.NIGHT, 8.0); var hut := t; g.speed = 3.0; g.pace(); await c.wait(3.0); c.ok(g.foes.size() > 0 and hut.is_inside_tree(), "three times as fast: they come"); Engine.time_scale = 8.0; await c.until(func(): return g.state != g.NIGHT, 90.0); Engine.time_scale = 1.0
	c.ok(g.day == 7 and Alliance.house(g, x[1]) == t and t.lvl == mem.house[2] and Alliance.figure(t) != null, "dawn: house and ally stand"); g.speed = 1.0; g.pace()
	c.ok(await c.until(func(): return g.state in [g.BUILD, g.LAND], 20.0), "the next morning"); if g.state == g.LAND: await c.until(func(): return g.growth.choice != null and not g.growth.choice.busy); var q: Choose = g.growth.choice; q.choose(0); await c.until(func(): return not q.busy and q.fresh == [null, null, null]); q.add_it(); await c.until(func(): return g.growth.choice == null, 40.0)
	await c.wait(1.0); g.hud.close(); g.run.asked = []; c.ok(g.run.calls.is_empty() and Alliance.homeless(g) == "" and Alliance.why_not_move(g, t) == "", "nobody new asks, the house may be moved again")
	# lost, and the day again from the end card
	g.state = g.NIGHT; g.finish(false); c.ok(await c.until(func(): return g.hud.modal(), 8.0) and c.inside(g.hud.window), "lost: the end card"); g.hud.try_again(); await c.wait(0.5); t = Alliance.house(g, x[1]); c.ok(g.state == g.BUILD and t != null and t.lvl == mem.house[2] and Commanders.allies.size() == 1, "the day again from there: his house stands")
	g.put_aside(); c.ok(Run.kept().get("allies", []).size() == 1, "and the file knows him"); g.hud.close(); g.run.asked = []
	# won
	g.day = 11; g.state = g.NIGHT; g.finish(true); c.ok(await c.until(func(): return g.hud.modal(), 8.0) and c.inside(g.hud.window), "won: the end card"); c.next({"load": true})
static func beyond(c: Node, x: Array) -> void:
	var g: Node3D = c.g; await c.until(func(): return g.state in [g.BUILD, g.LAND], 20.0); await c.wait(0.6); var t := Alliance.house(g, x[1]); c.ok(g.run.endless and g.run.allies.size() == 1 and t != null and t.lvl == mem.house[2] and g.run.calls.is_empty(), "won, left, and it goes on beyond the twelfth night: both are there, day %d" % (g.day + 1))
# ---- what stands where, without what may differ
static func tidy(m: Dictionary) -> Dictionary: var o := m.duplicate(true); o.erase("stats"); o.towers.sort_custom(func(a, b): return a[1] < b[1]); return o
static func differs(a: Dictionary, b: Dictionary) -> Array: return a.keys().filter(func(k): return a[k] != b.get(k)).map(func(k): return "%s: %s / %s" % [k, str(a[k]).left(700), str(b.get(k)).left(700)])
static func by_hand(g: Node3D, id: String) -> Tower: var at := Alliance.place_for(g, id); Alliance.place(g, id, at[0], at[1]); return Alliance.house(g, Data.TOWERS[id].seat)
# ---- a gamepad
static func joy(g: Node3D, b: JoyButton, on: bool) -> void: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = on; e.pressure = float(on); Input.parse_input_event(e); await g.get_tree().process_frame; await g.get_tree().process_frame
static func tap(g: Node3D, b: JoyButton) -> void: await joy(g, b, true); await joy(g, b, false); await g.get_tree().process_frame
static func held(c: Node, b: JoyButton, secs: float) -> void: await joy(c.g, b, true); await c.wait(secs); await joy(c.g, b, false)
static func to(c: Node, v: Vector2i) -> void:
	var g: Node3D = c.g; g.fly_to(g.w.pos(v) + Vector3(0, 0, 2)); g.want_zoom = 26.0; await c.until(func(): return g.look.distance_to(g.want) < 0.05 and absf(g.zoom - g.want_zoom) < 0.05, 4.0); await c.wait(0.15); var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 6000:
		var d: Vector2 = g.cam.unproject_position(g.pad.rest_of(v)) - g.pad.pos; if d.length() < 14.0: break
		var s := d.normalized() * clampf(d.length() / 300.0, 0.42, 1.0); lean(JOY_AXIS_RIGHT_X, s.x); lean(JOY_AXIS_RIGHT_Y, s.y); await g.get_tree().process_frame
	lean(JOY_AXIS_RIGHT_X, 0.0); lean(JOY_AXIS_RIGHT_Y, 0.0); await c.wait(0.45)
static func lean(a: JoyAxis, v: float) -> void: var e := InputEventJoypadMotion.new(); e.axis = a; e.axis_value = v; Input.parse_input_event(e)
