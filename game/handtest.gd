extends SceneTree
## Small things of the hand, with real events in the first valley: refusals are seen though the pointer rests on a card, G X Home, the help, held sticks in a window, RB and LB by night, what the skills say on the cards: tools/hand.sh
var bad := 0
var g: Node3D
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", what)
func frames(n := 2) -> void: for i in n: await process_frame
func wait(s: float) -> void: await create_timer(s, true, false, true).timeout
func tap(k: Key) -> void:
	for on in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.pressed = on; Input.parse_input_event(e); await frames()
func joy(b: JoyButton, on: bool) -> void: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = on; e.pressure = float(on); Input.parse_input_event(e); await frames()
func press(b: JoyButton) -> void: await joy(b, true); await joy(b, false)
func point(c: Control) -> void: await point_at(c.get_global_rect().get_center())
func point_at(at: Vector2) -> void: var p: Vector2 = root.get_final_transform() * at; var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; e.relative = Vector2(3, 0); Input.parse_input_event(e); await frames(3)
func seen() -> String: return g.hud.hint.text if g.hud.hint_bg.visible else ""
func _initialize() -> void: go.call_deferred()
func go() -> void:
	g = load("res://scenes/main.tscn").instantiate(); root.add_child(g); await frames(4); g.hud.begin(); g.begin_day(false); await wait(0.4)
	await refusals(); await flights(); await pad(); says()
	print("HAND failures: ", bad); quit(mini(bad, 1))
func refusals() -> void:
	var h: Hud = g.hud; var c: Button = h.cards.archer.b; g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0}; h.changed(); await point(c); ok(h.tip.visible and h.tip_for == "archer" and seen() == "", "the pointer on a card: its help, and no hint")
	await tap(KEY_K); await frames(); ok(seen() == "You need 100 gold" or seen().begins_with("You need"), "K without gold: %s" % seen()); ok(not h.tip.visible, "the help of the card makes way")
	await wait(2.7); ok(h.tip.visible and h.tip_for == "archer", "and comes back when it has been read")
	g.workers = 0; g.res.gold = 900; h.changed(); g.day = 1; h.changed(); g.res.gold = 0; await tap(KEY_H); await frames(); ok(seen().begins_with("You need") and not h.tip.visible, "H without gold: %s" % seen()); g.day = 0; h.nudge_t = 0.0; await frames(4)
	g.res = {"gold": 900, "wood": 900, "stone": 900, "mana": 900}; g.workers = 9; var v: Vector2i = g.w.h.keys().filter(func(u): return g.why_not("archer", u) == "")[0]; g.quiet = true; g.use("archer", v); g.quiet = false; g.res.gold = 0; g.pick(v); await point_at(Vector2(700, 300)); await point(c); h.changed()
	ok(h.tip.visible and h.tip_for == "archer", "a tower is chosen, the pointer rests on a card"); await tap(KEY_1); await frames(); ok(seen().begins_with("You need") and not h.tip.visible, "1 without gold: %s" % seen()); g.pick(g.NOWHERE); h.nudge_t = 0.0; await point_at(Vector2(700, 300))
func flights() -> void:
	var home: Vector3 = g.home_view(); var gate: Vector3 = g.w.pos(g.w.land.spawn[0]); g.want = home; await tap(KEY_G); ok(g.want.distance_to(gate) < 8.0, "first valley: G flies to their gate")
	await tap(KEY_X); ok(g.want.distance_to(home) < 0.1, "X to the castle"); await tap(KEY_G); await tap(KEY_HOME); ok(g.want.distance_to(home) < 0.1, "so does Home")
	g.hud.help(); await frames(); var t := " | ".join(g.hud.window.find_children("*", "Label", true, false).map(func(l): return l.text)); ok("Hire" in t and not "rader" in t and "To the enemy" in t, "its help names no trader"); g.hud.resume(); await frames()
func pad() -> void:
	await press(JOY_BUTTON_B); var p: Gamepad = g.pad; ok(Gamepad.on, "a gamepad has the word"); g.hud.menu(); await wait(0.2); var been := {}; await joy(JOY_BUTTON_DPAD_DOWN, true); var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 1000: been[p.lit] = true; await process_frame
	await joy(JOY_BUTTON_DPAD_DOWN, false); ok(Engine.time_scale < 0.001 and been.size() >= 4, "the cross held for a second in the pause menu: %d buttons" % been.size())
	g.hud.help(); await frames(); t = Time.get_ticks_msec(); var s := " | ".join(g.hud.window.find_children("*", "Label", true, false).map(func(l): return l.text)); ok("castle, skills, towers" in s and not "rader" in s, "the pad's help names no trader either"); g.hud.resume(); await frames()
	if g.hud.modal(): g.hud.resume(); await frames()
	g.speed = 1.0; g.start_night(); t = Time.get_ticks_msec(); while g.state != g.NIGHT and Time.get_ticks_msec() - t < 9000: await process_frame
	var o := []; for i in 4: await press(JOY_BUTTON_RIGHT_SHOULDER); o.append(g.speed)
	ok(o == [2.0, 3.0, 3.0, 3.0], "RB by night only makes it faster: %s" % [o]); g.alarm = [Node.new()]; g.set_process(false); await press(JOY_BUTTON_RIGHT_SHOULDER); ok(g.alarm.is_empty() and g.speed == 3.0 and Engine.time_scale == 3.0, "after the alarm at the gate it gives the speed back"); g.set_process(true)
	o = []; for i in 3: await press(JOY_BUTTON_LEFT_SHOULDER); o.append(g.speed)
	ok(o == [2.0, 1.0, 1.0], "LB slower: %s" % [o]); g.speed = 3.0; await tap(KEY_TAB); ok(g.speed == 1.0, "Tab still goes round")
func says() -> void:
	for who: String in Commanders.ALL:
		g.commander = who; for k: String in ["breakers", "dawnstar"]: if not Commanders.skill(who, k).is_empty(): g.skills = [k]; Tower.laws = Skills.laws(g); var l: Array = g.hud.decree_says("archer"); ok(l.size() == 1 and " to " in l[0], "on a tower's card: %s" % [l])
	g.skills = []; Tower.laws = []
