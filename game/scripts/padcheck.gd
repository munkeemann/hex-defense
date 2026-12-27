extends Node
## Plays a growing valley with a gamepad alone, real events, no window: tools/padcheck.sh. Title, building, turning, digging, the castle's orders, trader, horn, an upgrade in the night, speed, pause, help, new land, a lost match, and at the end mouse and keys again.
static var step := 0
static var bad := 0
var g: Node3D
var pad: Gamepad
func _ready() -> void: run.call_deferred()
func ok(yes: bool, what: String) -> void:
	if not yes: bad += 1
	print("ok   " if yes else "FAIL ", what)
signal never
func frames(n := 2) -> void:
	for i in n:
		if not is_inside_tree(): await never          # a new scene has begun, its own check goes on
		await get_tree().process_frame
func wait(s: float) -> void:
	if not is_inside_tree(): await never
	await get_tree().create_timer(s, true, false, true).timeout
func until(f: Callable, secs := 10.0) -> bool:
	var t := Time.get_ticks_msec(); while not f.call(): if Time.get_ticks_msec() - t > secs * 1000: return false
	else: await get_tree().process_frame
	return true
func joy(b: JoyButton, on: bool) -> void: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = on; e.pressure = float(on); Input.parse_input_event(e); await frames(2)
func tap(b: JoyButton) -> void: await joy(b, true); await joy(b, false); await frames(1)
func held(b: JoyButton, secs: float) -> void: await joy(b, true); await wait(secs); await joy(b, false); await frames(1)
func lean(a: JoyAxis, v: float) -> void: var e := InputEventJoypadMotion.new(); e.axis = a; e.axis_value = v; Input.parse_input_event(e)
func push(a: JoyAxis, v: float, secs: float) -> void: lean(a, v); await wait(secs); await frames(2); lean(a, 0.0); await frames(2)          # on a busy computer all of it would fall between two pictures
## The right stick brings the pointer there, as a thumb does: fast from afar, slowly at the end.
func steer(to: Callable) -> void:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 6000:
		var d: Vector2 = to.call() - pad.pos; if d.length() < 14.0: break
		var s := d.normalized() * clampf(d.length() / 300.0, 0.42, 1.0); lean(JOY_AXIS_RIGHT_X, s.x); lean(JOY_AXIS_RIGHT_Y, s.y); await frames(1)
	lean(JOY_AXIS_RIGHT_X, 0.0); lean(JOY_AXIS_RIGHT_Y, 0.0); await wait(0.45)
func see(p: Vector3) -> void: g.fly_to(p + Vector3(0, 0, 2.0)); g.want_zoom = 26.0; await until(func(): return g.look.distance_to(g.want) < 0.05 and absf(g.zoom - g.want_zoom) < 0.05, 4.0); await wait(0.15)
## To the ground for what the hand holds that lies nearest to the castle; not to one that hides behind a rock. NOWHERE if there is none.
func find(id: String, turn := 0) -> Vector2i:
	var l: Array = g.w.h.keys().filter(func(v): return g.why_not(id, v, turn) == "" and Hex.dist(v, g.w.land.gate) > 3); l.sort_custom(func(a, b): return Hex.dist(a, g.w.land.gate) < Hex.dist(b, g.w.land.gate))
	for i in mini(6, l.size()): await to_place(l[i * 3 % l.size()]); if g.hover == l[i * 3 % l.size()]: return g.hover
	return g.NOWHERE
func spot(v: Vector2i) -> Vector2: return g.cam.unproject_position(pad.rest_of(v))
func to_place(v: Vector2i) -> void: await see(g.w.pos(v)); await steer(spot.bind(v))
func rich() -> void: g.res = {"gold": 3000, "wood": 900, "stone": 900, "mana": 500}; g.workers = 9; g.hud.changed()
func lit() -> String: return pad.lit.text if is_instance_valid(pad.lit) else "-"
func go_to(word: String, by := JOY_BUTTON_DPAD_DOWN) -> bool:
	for i in 9: if lit().begins_with(word): return true
	else: await tap(by); await frames(2)
	return false
func run() -> void:
	g = get_parent(); get_window().size = Vector2i(1280, 800); await frames(4); pad = g.pad
	for a in OS.get_cmdline_user_args(): if a.begins_with("--monkey="): await monkey(int(a.get_slice("=", 1))); return
	if step == 0 and not Run.kept().is_empty(): Run.forget(); get_tree().reload_current_scene(); return
	step += 1
	match step:
		1: await title(); return
		2:
			await first_day(); await first_night(); if g.run.three(): await new_land()          # there it comes after the first night
			await second_day(); if not g.run.three(): await new_land()
			await lost(); return
		3: await afterwards(); await tap(JOY_BUTTON_B); await tap(JOY_BUTTON_START); await frames(3); ok(await go_to("Save and leave"), "in the pause: %s" % lit()); await tap(JOY_BUTTON_A); return
		4: await given_up(); return
		5:
			if left_ >= 0: ok(await until(func(): return g.state == g.BUILD, 6.0) and g.run.three() and g.day == left_ and not g.towers.is_empty(), "back on the three roads, day %d" % (g.day + 1))
			else: ok(await until(func(): return g.state == g.BUILD, 6.0) and g.day == 0 and g.towers.is_empty(), "a fresh valley")
	Run.forget(); print("PADCHECK failures: ", bad); get_tree().quit(mini(bad, 1))
func title() -> void:
	print("     the screen: %s, laid out on %s" % [get_window().size, g.hud.root.size]); ok(pad != null and not Gamepad.on, "nobody has touched the pad yet"); await tap(JOY_BUTTON_LEFT_SHOULDER); await frames(3)
	ok(Gamepad.on, "a pressed button and the pad is in the hand"); ok(pad.lit == g.hud.main_b and lit() == "Begin", "the light stands on the first line: %s" % lit()); ok(g.hud.front.fits(), "the title fits"); await tap(JOY_BUTTON_BACK); ok(g.hud.helping, "View opens the help, also here"); await tap(JOY_BUTTON_B); await frames(3)
	ok(not g.hud.helping and g.hud.modal() and g.state == g.TITLE, "B closes it, the title is back"); var seen := [lit()]; for i in 3: await tap(JOY_BUTTON_DPAD_DOWN); await frames(2); seen.append(lit())
	ok(seen == ["Begin", "New run", "Settings", "Quit"], "the cross goes down the list: %s" % [seen]); ok(await go_to("Settings", JOY_BUTTON_DPAD_UP), "up to: %s" % lit()); await tap(JOY_BUTTON_A); await frames(3); ok(g.hud.front.at == "settings" and line() == "Music: 3", "A opens the settings: %s" % line()); await tap(JOY_BUTTON_B); await frames(3); ok(g.hud.front.at == "title" and lit() == "Settings", "B, back on the line it came from: %s" % lit())
	await leaders(); await push(JOY_AXIS_LEFT_X, -1.0, 0.1); await push(JOY_AXIS_LEFT_X, -1.0, 0.1); await frames(2); seen = [lit()]; for i in 2: await push(JOY_AXIS_LEFT_X, 1.0, 0.1); await frames(2); seen.append(lit())
	await push(JOY_AXIS_LEFT_X, 1.0, 0.1); await frames(2); seen.append(lit()); ok(seen == ["The First Valley", "A Growing Valley", "Three Roads", "Fifty Nights"] and g.hud.front.fits(), "four valleys side by side: %s" % [seen]); for i in 2: await push(JOY_AXIS_LEFT_X, -1.0, 0.1); await frames(2)
	await frames(2); ok(lit() == "A Growing Valley", "the stick goes to: %s" % lit()); await joy(JOY_BUTTON_A, true); Run.coming = {"seed": 4}          # always the same land here
## New run: the eye flies to all who can lead. The cross goes from one to the next, A and he leads, B comes back to them. At the end the Marshal leads again.
func leaders() -> void:
	ok(await go_to("New run", JOY_BUTTON_DPAD_UP), "up to: %s" % lit()); await tap(JOY_BUTTON_A); await until(func(): return g.podium.way >= 1.0, 20.0); await frames(2); var led_ := Commanders.led(); ok(g.hud.front.at == "people" and pad.lit.name == "Lead_" + g.commander, "New run: the light is on who leads now: %s" % pad.lit.name); ok(g.hud.front.fits(), "all of them stand in the picture")
	for id: String in led_.slice(1) + [led_[0]]:
		for i in led_.size(): await tap(JOY_BUTTON_DPAD_LEFT); await frames(2)
		for i in led_.size(): if pad.lit.name != "Lead_" + id: await tap(JOY_BUTTON_DPAD_RIGHT); await frames(2)
		ok(pad.lit.name == "Lead_" + id, "the cross comes to %s: %s" % [id, pad.lit.name]); await tap(JOY_BUTTON_A); await frames(4); ok(g.commander == id and g.hud.front.at == "levels" and pad.hud == g.hud, "A, and he leads; the valleys come")
		if id != led_[0]: await tap(JOY_BUTTON_B); await until(func(): return g.podium.way >= 1.0, 20.0); await frames(2); ok(g.hud.front.at == "people" and pad.lit.name == "Lead_" + id, "B, back to them")
func line() -> String: return Hud.Front.says(pad.lit) if is_instance_valid(pad.lit) else "-"
func first_day() -> void:
	ok(await until(func(): return g.state == g.BUILD, 5.0) and g.run != null and Gamepad.on, "A begins a growing valley, the pad stays in the hand"); await wait(0.5); rich()
	var at: Vector3 = g.want; await push(JOY_AXIS_LEFT_X, 1.0, 0.3); ok(g.want.x > at.x + 1.0, "the left stick moves the view: %.1f" % (g.want.x - at.x)); var z: float = g.want_zoom; await push(JOY_AXIS_TRIGGER_RIGHT, 1.0, 0.3); ok(g.want_zoom < z * 0.85, "RT comes closer"); z = g.want_zoom; await push(JOY_AXIS_TRIGGER_LEFT, 1.0, 0.3); ok(g.want_zoom > z * 1.15, "LT goes away")
	await see(g.w.pos(g.w.land.gate)); var p := pad.pos; await push(JOY_AXIS_RIGHT_X, 0.8, 0.25); ok(pad.pos.x > p.x + 60, "the right stick moves the pointer by %d" % (pad.pos.x - p.x)); await wait(0.5); ok(g.hover != g.NOWHERE and pad.pos.distance_to(spot(g.hover)) < 1.5 and g.mouse.distance_to(pad.pos) < 0.1, "let go, it settles in the middle of its hexagon: %.2f away" % pad.pos.distance_to(spot(g.hover)))
	var v: Vector2i = g.hover; await push(JOY_AXIS_RIGHT_Y, -0.6, 0.06); await wait(0.45); ok(g.hover != v and Hex.dist(g.hover, v) == 1, "a short push goes one hexagon on: %s, %s" % [v, g.hover])
	at = Vector3(g.want_yaw, g.want_lean, 0); await joy(JOY_BUTTON_RIGHT_STICK, true); await push(JOY_AXIS_RIGHT_X, 1.0, 0.25); await push(JOY_AXIS_RIGHT_Y, 1.0, 0.25); await joy(JOY_BUTTON_RIGHT_STICK, false); ok(absf(g.want_yaw - at.x) > 0.2 and g.want_lean > at.y + 5.0, "the held right stick turns and tilts"); await wait(0.5)
	for i in 2: await joy(JOY_BUTTON_RIGHT_STICK, true); await joy(JOY_BUTTON_RIGHT_STICK, false)
	await wait(0.7); ok(absf(wrapf(g.want_yaw, -PI, PI)) < 0.01 and absf(g.want_lean - g.LEAN) < 0.01, "twice quickly: the usual view")
	# the bar
	var seen := []; var all_ := Hud.tower_ids(1) + Data.WORK_IDS; var n_ := all_.size(); for i in n_ + 1: await tap(JOY_BUTTON_RIGHT_SHOULDER); seen.append(g.tool)
	ok(seen.slice(0, n_) == all_ and seen[n_] == seen[0], "RB goes through the tier and the workplaces: %s" % [seen]); await tap(JOY_BUTTON_LEFT_SHOULDER); ok(g.tool == seen[n_ - 1], "LB goes back"); await tap(JOY_BUTTON_B); ok(g.tool == "" and not g.hud.modal(), "B puts it away")
	var three: String = Hud.tower_ids(1).filter(func(id): return Data.size(id) == 3)[0]; for i in n_ + 1: if g.tool != three: await tap(JOY_BUTTON_RIGHT_SHOULDER)
	var side: int = g.side; await tap(JOY_BUTTON_X); ok(g.tool == three and g.side == (side + 1) % 6, "X turns the %s" % three); side = g.side; await held(JOY_BUTTON_X, 0.75); ok(posmod(g.side - side, 6) >= 2, "held, it goes on turning")
	v = await find(three, g.side); ok(v != g.NOWHERE, "the pointer finds the ground of three hexagons: %s" % v); var n: int = g.towers.size(); pad.trail.clear(); await tap(JOY_BUTTON_A); ok(g.towers.size() == n + 1 and g.towers.has(v), "A places it"); ok("shake" in pad.trail, "and the pad shakes shortly"); if g.tool != "": await tap(JOY_BUTTON_B)
	await until(func(): return g.crew.is_empty(), 8.0); await steer(spot.bind(v)); await tap(JOY_BUTTON_A); ok(g.picked == v and g.hud.info.visible, "with empty hands A chooses it"); await tap(JOY_BUTTON_Y); ok(g.towers[v].lvl == 1, "Y only shows the two cards"); var tier_: int = g.hud.tier; await tap(JOY_BUTTON_DPAD_RIGHT); ok(g.towers[v].lvl == 2 and g.towers[v].picks == ["b"] and g.hud.tier == tier_, "the right side of the cross takes the right card: %s" % [g.towers[v].picks]); await wait(0.5); g.towers[v].lvl = 3; await tap(JOY_BUTTON_DPAD_LEFT); ok(g.towers[v].picks == ["b", "a"] and g.towers[v].lvl == 3, "the left side the left one, free if it is owed"); var hp_: int = g.day; await wait(0.5)
	await tap(JOY_BUTTON_X); await frames(3); ok(g.towers.has(v) and g.day == hp_, "a tap of X takes nothing down"); await held(JOY_BUTTON_X, 0.9); ok(not g.towers.has(v), "held it does"); ok(g.picked == g.NOWHERE, "and its panel is gone")
	for q in [[JOY_BUTTON_DPAD_UP, "raise", 1], [JOY_BUTTON_DPAD_DOWN, "lower", -1]]:
		await tap(q[0]); ok(g.tool == q[1], "the cross takes: %s" % g.tool); v = await find(q[1]); var h: int = g.w.h.get(v, 0); await tap(JOY_BUTTON_A); ok(v != g.NOWHERE and g.w.h[v] == h + q[2], "%s by one level at %s" % [q[1], v]); if g.tool != "": await tap(JOY_BUTTON_B)
	await until(func(): return g.crew.is_empty() and g.board.lift.is_empty(), 10.0)
	rich(); p = pad.pos; await tap(JOY_BUTTON_X); ok(pad.over() == g.hud.rank_b, "X with empty hands goes to the castle's orders"); await tap(JOY_BUTTON_B); ok(pad.pos.distance_to(p) < 60.0 and g.rank == 1, "B comes back, nothing was ordered"); await tap(JOY_BUTTON_X); await tap(JOY_BUTTON_A); await frames(3); ok(g.rank == 2, "A raises the castle"); await tap(JOY_BUTTON_B)
	await tap(JOY_BUTTON_DPAD_LEFT); ok(g.hud.tier == 1, "the cross goes from tier to tier"); await tap(JOY_BUTTON_DPAD_RIGHT); ok(g.hud.tier == 2, "and back"); seen = []; for i in n_ + Hud.tower_ids(2).size() + 1: await tap(JOY_BUTTON_RIGHT_SHOULDER); seen.append(g.tool)
	ok(Hud.tower_ids(2).all(func(id): return id in seen) and Hud.tower_ids(1).all(func(id): return id in seen), "RB now goes through both open tiers"); await tap(JOY_BUTTON_B)
	await shelves()
	# menus
	await tap(JOY_BUTTON_START); await frames(3); ok(g.hud.modal() and Engine.time_scale < 0.01 and pad.lit == g.hud.main_b, "Menu pauses, the light is on: %s" % lit()); ok(g.hud.front.fits(), "the pause fits"); ok(await go_to("Settings"), "down to: %s" % lit()); await tap(JOY_BUTTON_A); await frames(3); ok(g.hud.front.at == "settings" and Engine.time_scale < 0.01, "the settings, and the game stands still")
	await volumes()
	ok(await go_to("Rumble"), "down to: %s" % lit()); await tap(JOY_BUTTON_A); ok(not Gamepad.shakes and line() == "Rumble: off", "A switches the shaking off"); await tap(JOY_BUTTON_DPAD_RIGHT); ok(Gamepad.shakes and line() == "Rumble: on", "the cross on")
	ok(await go_to("Buttons"), "down to: %s" % lit()); await tap(JOY_BUTTON_A); await frames(3); ok(g.hud.helping, "the help opens"); await tap(JOY_BUTTON_B); await frames(3); ok(g.hud.front.at == "settings" and not g.hud.helping, "B goes back to the settings"); await tap(JOY_BUTTON_B); await frames(3); ok(g.hud.front.at == "pause" and lit() == "Settings" and Engine.time_scale < 0.01, "B, to the pause"); await tap(JOY_BUTTON_B); ok(not g.hud.modal() and Engine.time_scale == 1.0, "B, and back to the game")
	at = g.want; await tap(JOY_BUTTON_LEFT_STICK); ok(g.want.distance_to(at) > 2.0, "L3 flies to a gate"); await held(JOY_BUTTON_LEFT_STICK, 0.6); ok(g.want.distance_to(g.home_view()) < 0.5, "held, back to the castle")
	await tap(JOY_BUTTON_Y); await wait(0.2); ok(g.state == g.BUILD and pad.note_t > 0.0, "a tap of Y ends no day, it says: %s" % pad.note); await held(JOY_BUTTON_Y, 0.5); ok(g.state == g.BUILD, "half a second neither"); await held(JOY_BUTTON_Y, 1.2); ok(g.state == g.DUSK, "held long enough it sounds the horn")
	await tap(JOY_BUTTON_RIGHT_SHOULDER); ok(g.state == g.DUSK and g.speed == 2.0 and Engine.time_scale == 1.0, "RB while night falls: the speed it will have"); await tap(JOY_BUTTON_LEFT_SHOULDER); ok(g.speed == 1.0, "LB: back")
## The two volumes lie one below the other: left and right change them, A goes one step on and round again.
func volumes() -> void:
	var mute := func(b: String) -> bool: return AudioServer.is_bus_mute(AudioServer.get_bus_index(b))
	ok(g.hud.front.fits(), "the settings with all their lines lie in the picture"); ok(line() == "Music: 3", "the light begins at: %s" % line())
	for q in [["Music", "Music", 3], ["Effects", "Sound", 4]]:
		ok(await go_to(q[0]) and line() == "%s: %d" % [q[0], q[2]], "the pad comes to: %s" % line()); var seen := []; var still_ := []
		for i in 5: await tap(JOY_BUTTON_A); await frames(1); seen.append(line().get_slice(": ", 1)); still_.append(mute.call(q[1]))
		ok(seen == range(1, 6).map(func(i): return str((q[2] + i) % 5) if (q[2] + i) % 5 else "off") and range(5).all(func(i): return still_[i] == (seen[i] == "off")), "A, five times: %s" % [seen])
		seen = []; for i in 5: await tap(JOY_BUTTON_DPAD_LEFT); await frames(1); seen.append(line().get_slice(": ", 1))
		ok(seen[-1] == "off" and seen[-2] == "off" or q[2] == 4 and seen == ["3", "2", "1", "off", "off"], "the cross to the left, down to silence and no further: %s" % [seen]); for i in q[2]: await tap(JOY_BUTTON_DPAD_RIGHT)
		ok(line() == "%s: %d" % [q[0], q[2]] and not mute.call(q[1]), "and up again: %s" % line())
	for y: float in [0.45, -0.45]: lean(JOY_AXIS_LEFT_Y, y); await push(JOY_AXIS_LEFT_X, -0.85, 0.1); var one := line(); lean(JOY_AXIS_LEFT_Y, y); await push(JOY_AXIS_LEFT_X, 0.85, 0.1); lean(JOY_AXIS_LEFT_Y, 0.0); await frames(2); ok(one == "Effects: 3" and line() == "Effects: 4", "a crooked thumb stays on its line: %s, %s" % [one, line()])
	ok(await go_to("Theme") and line() == "Theme: Mill Wheel", "below both of them: %s" % line()); var all_ := []; for i in Sfx.THEMES.size(): await tap(JOY_BUTTON_A); await frames(1); all_.append(line())
	ok(all_ == ["Theme: Cloister", "Theme: Old", "Theme: Mill Wheel"], "A goes through the themes: %s" % [all_])
	ok(await go_to("Screen shake"), "down to: %s" % line()); await tap(JOY_BUTTON_A); ok(not Screen.shakes and line() == "Screen shake: off", "no blow shakes the picture"); await tap(JOY_BUTTON_A); ok(Screen.shakes, "and again")
	ok(await go_to("Path arrows") and line() == "Path arrows: off" and not Ways.arrows, "down to: %s, off at first" % line()); await tap(JOY_BUTTON_A); ok(Ways.arrows and line() == "Path arrows: on", "A: %s" % line()); var kept_ := "user://ways_test.cfg"; g.keep_view(kept_); Ways.arrows = false; g.recall_view(kept_); ok(Ways.arrows, "the next game knows it"); DirAccess.remove_absolute(ProjectSettings.globalize_path(kept_)); await tap(JOY_BUTTON_DPAD_LEFT); ok(not Ways.arrows, "the cross: %s" % line())
func first_night() -> void:
	ok(await until(func(): return g.state == g.NIGHT, 6.0), "night"); await wait(0.6)
	await tap(JOY_BUTTON_X); ok(g.tool == "", "X takes nothing into the hand"); await tap(JOY_BUTTON_Y); ok(g.tool == "", "nor does Y")
	var way: Array = g.way(0); var mid: Vector2i = way[way.size() / 2]; var free: Array = g.w.h.keys().filter(func(u): return Hex.dist(u, mid) in [2, 3] and g.w.why_here("archer", u) == ""); g.put_tower("archer", free[0], true); await wait(0.6)
	var t: Tower = g.towers[free[0]]; var rank_: int = g.rank; g.rank = 4; rich(); g.workers = 0; var l_: int = t.lvl; await see(t.position); await to_place(t.cell); await tap(JOY_BUTTON_A); ok(g.picked == t.cell and not g.hud.pick_b.is_empty(), "A on a tower shows its two upgrades: %s" % g.picked)
	await tap(JOY_BUTTON_DPAD_RIGHT); ok(t.lvl == l_ + 1 and t.picks[-1] == "b" and g.workers == 0, "right takes the second one, in the middle of the night"); await wait(0.6); await tap(JOY_BUTTON_DPAD_LEFT); ok(t.lvl == l_ + 2 and t.picks[-1] == "a", "left the first of the next"); await tap(JOY_BUTTON_B); ok(g.picked == g.NOWHERE, "B lets it go"); g.rank = rank_
	await tap(JOY_BUTTON_RIGHT_SHOULDER); await tap(JOY_BUTTON_RIGHT_SHOULDER); ok(g.speed == 3.0, "RB, RB: three times as fast"); await tap(JOY_BUTTON_LEFT_SHOULDER); ok(g.speed == 2.0 and Engine.time_scale == 2.0, "LB: slower")
	await until(func(): return g.foes.size() > 0, 8.0); await tap(JOY_BUTTON_LEFT_STICK); ok(g.band_seen == 0, "L3 flies to the enemies"); pad.shook = -9999; pad.trail.clear(); var f: Foe = g.foes[0]; g.foe_hits(f); ok("shake" in pad.trail, "the castle is struck, the pad shakes")
	await over_with()
## The pointer is on the skills' button: A opens the window, the light stands on the first skill, right and down go through what is open, A buys, B leaves. At the end the pointer is on the trader again.
func skills() -> void:
	await tap(JOY_BUTTON_A); await frames(4); ok(g.hud.modal() and g.hud.window.has_meta("skills") and pad.lit == g.hud.first_b, "A opens the skills"); await wait(0.4); ok(Rect2(Vector2.ZERO, g.hud.root.size).encloses(g.hud.window.get_global_rect()), "the window fits: %s" % g.hud.window.get_global_rect())
	var l: Array = g.hud.window.get_meta("nodes"); var had: Dictionary = g.res.duplicate(); await tap(JOY_BUTTON_DPAD_RIGHT); await frames(2); ok(pad.lit == l[4].b, "right: the next branch"); await tap(JOY_BUTTON_DPAD_LEFT); await frames(2); await tap(JOY_BUTTON_A); ok(g.skills == [l[0].s.id], "A buys %s" % l[0].s.name); await tap(JOY_BUTTON_DPAD_DOWN); await frames(2); ok(pad.lit == l[1].b, "down: the one that has opened")
	await tap(JOY_BUTTON_B); await frames(2); ok(not g.hud.modal(), "B leaves"); g.skills = []; g.uphold(); g.res = had; g.hud.changed()
	for i in 4: if pad.over() != g.hud.trade_b: await tap(JOY_BUTTON_X)
	ok(pad.over() == g.hud.trade_b, "X goes round to the trader")
func over_with() -> void: g.queue.clear(); for f: Foe in g.foes.duplicate(): f.shield = 0; f.hurt(99999.0, g)
func second_day() -> void:
	ok(await until(func(): return g.state == g.BUILD, 12.0) and g.day == 1, "day 2"); await decree(); await wait(1.0); rich(); var n: int = g.workers; var order: Array = [g.hud.rank_b, g.hud.hire_b, g.hud.trade_b, g.hud.tree_b]; for q in order: await tap(JOY_BUTTON_X); ok(pad.over() == q, "X goes on to: %s" % (q.text if q.text else "raise the castle"))
	await skills()
	await tap(JOY_BUTTON_A); await frames(4); ok(g.hud.modal() and pad.lit == g.hud.first_b, "the trader opens, the light on his first price"); var wood: int = g.res.wood; await tap(JOY_BUTTON_A); ok(g.res.wood > wood, "A buys wood"); await tap(JOY_BUTTON_DPAD_DOWN); await frames(2); var stone: int = g.res.stone; await tap(JOY_BUTTON_A); ok(g.res.stone > stone, "one down: stone"); await tap(JOY_BUTTON_B); ok(not g.hud.modal(), "B leaves him")
	await tap(JOY_BUTTON_X); await frames(1); for i in 3: if pad.over() != g.hud.hire_b: await tap(JOY_BUTTON_X)
	await tap(JOY_BUTTON_A); ok(g.workers == n + 1, "A hires a hand"); await tap(JOY_BUTTON_B); g.res.gold = 0; g.hud.changed(); await tap(JOY_BUTTON_RIGHT_SHOULDER); ok(g.tool == "" and g.hud.nudge_t > 0.0, "with an empty purse RB says why: %s" % g.hud.hint.text)
	var own: Dictionary = g.res.duplicate(); g.rank = 1; g.res = {"gold": 900, "wood": 500, "stone": 0, "mana": 0}; g.hud.changed(); await tap(JOY_BUTTON_X); for i in 3: if pad.over() != g.hud.rank_b: await tap(JOY_BUTTON_X)
	await tap(JOY_BUTTON_A); ok(g.rank == 1 and g.hud.offered() and g.hud.hint.text.contains("X: "), "the castle is refused for stone, the trader offers it: %s" % g.hud.hint.text); await tap(JOY_BUTTON_X); await frames(4); ok(g.hud.modal() and pad.lit == g.hud.first_b, "X opens his window"); await tap(JOY_BUTTON_A); ok(g.res.stone == 30 and g.res.wood == 500, "the light is on what was missing"); await tap(JOY_BUTTON_B); await tap(JOY_BUTTON_B); g.res = own; g.hud.changed()
	await asleep_too()
	pad.move_to(g.hud.horn.get_global_rect().get_center()); await frames(2); await held(JOY_BUTTON_A, 1.2); ok(await until(func(): return g.state == g.NIGHT, 6.0), "A held on the horn: the second night"); await until(func(): return g.foes.size() > 0, 8.0); await over_with()
## Down, down, A takes the third decree; B leads to the pause menu and back, never past the pick.
func decree() -> void:
	g.res.gold = maxi(g.res.gold, 200); ok(await until(func(): return g.hud.modal(), 8.0) and g.hud.window == g.hud.decree_w, "the decree opens by itself"); var three: Array = g.run.asked.duplicate(); await wait(0.7); ok(pad.lit == g.hud.first_b, "the light on the first of %s" % [three]); await tap(JOY_BUTTON_B); await frames(3); ok(g.hud.modal() and g.hud.window != g.hud.decree_w and g.run.decrees.is_empty(), "B: the pause menu"); await tap(JOY_BUTTON_B)
	ok(await until(func(): return g.hud.modal() and g.hud.window == g.hud.decree_w, 3.0), "B again: the decree is still asked for"); await wait(0.7); await tap(JOY_BUTTON_DPAD_DOWN); await tap(JOY_BUTTON_DPAD_DOWN); await frames(2); var b: Array = g.hud.window.find_children("*", "Button", true, false); ok(b.size() == 4 and pad.lit == b[2], "down, down: the third")
	await tap(JOY_BUTTON_DPAD_DOWN); await frames(2); ok(pad.lit == g.hud.others_b, "once more: the button for three others"); var gold: int = g.res.gold; await tap(JOY_BUTTON_A); await wait(0.7); ok(g.res.gold < gold and g.run.asked.size() == 3 and not g.run.asked.any(func(k): return k in three), "A deals them: %s" % [g.run.asked]); three = g.run.asked.duplicate(); b = g.hud.window.find_children("*", "Button", true, false); ok(b.size() == 3, "and it is gone"); for i in 4: if pad.lit != b[2]: await tap(JOY_BUTTON_DPAD_DOWN); await frames(2)
	await tap(JOY_BUTTON_A); await frames(3); ok(g.run.decrees == [three[2]] and not g.hud.modal(), "A takes it: %s" % [g.run.decrees])
## A on the upgrade's button while it is asleep.
func asleep_too() -> void:
	var own: Dictionary = g.res.duplicate(); g.res = {"gold": 900, "wood": 900, "stone": 900, "mana": 900}; g.workers = 3; if g.towers.is_empty(): for v: Vector2i in g.w.h: if g.why_not("archer", v) == "": g.use("archer", v); break
	g.workers = 1; g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0}; g.pick(g.towers.keys()[0]); g.hud.changed(); await wait(0.5); var t: Tower = g.towers[g.picked]; var n: int = t.lvl; pad.move_to(g.hud.pick_b.b.get_global_rect().get_center()); await frames(2)
	await tap(JOY_BUTTON_A); await frames(2); ok(t.lvl == n and g.hud.nudge_t > 0.0 and g.hud.hint.text.begins_with("You need"), "A on a sleeping card says why: %s" % g.hud.hint.text); g.pick(g.NOWHERE); g.res = own; g.hud.changed()
func new_land() -> void:
	ok(await until(func(): return g.growth.choice != null, 40.0), "new land is asked for"); var c: Choose = g.growth.choice; if not c: return
	await until(func(): return not c.busy, 20.0); await wait(0.3); ok(c.pad and c.hot < 0, "the choice speaks of the pad, no pointer lies on a card"); await push(JOY_AXIS_LEFT_X, 1.0, 0.1); ok(c.pick == 0, "the stick takes the first card"); await push(JOY_AXIS_LEFT_X, 1.0, 0.1); ok(c.pick == 1, "and the second")
	g.res.gold = maxi(g.res.gold, 300); if await until(func(): return Reroll.can_land(g.run), 40.0): var was: Array = c.cards.map(func(q): return q.card); await frames(2); await tap(JOY_BUTTON_DPAD_DOWN); await frames(3); ok(not c.cards.any(func(q): return q.card in was) and c.pick < 0, "the cross down: three other lands"); await until(func(): return c.fresh == [null, null, null], 20.0); await push(JOY_AXIS_LEFT_X, 1.0, 0.1); await push(JOY_AXIS_LEFT_X, 1.0, 0.1); ok(c.pick == 1, "and again the second")
	else: ok(false, "three others are ready")
	await tap(JOY_BUTTON_Y); ok(c.around, "Y looks around"); var at: Vector3 = c.want.at; var far: float = c.want.far; await push(JOY_AXIS_LEFT_Y, -1.0, 0.2); await push(JOY_AXIS_TRIGGER_RIGHT, 1.0, 0.2); ok(c.want.at.distance_to(at) > 1.0 and c.want.far < far, "the left stick moves, RT comes closer"); await tap(JOY_BUTTON_B); ok(not c.around and c.pick == 1, "B comes back")
	await tap(JOY_BUTTON_START); await frames(3); ok(g.hud.modal(), "Menu pauses here too"); await tap(JOY_BUTTON_B); await frames(2); ok(not g.hud.modal() and c.pick == 1, "and B keeps the card"); await tap(JOY_BUTTON_RIGHT_SHOULDER); await until(func(): return c.fresh == [null, null, null], 20.0); await wait(0.6)
	var had: int = g.w.h.size(); await held(JOY_BUTTON_A, 0.9); ok(await until(func(): return g.growth.choice == null and g.state == g.BUILD, 40.0) and g.w.h.size() > had and g.run.added() == 1, "A held adds the land: %d hexagons more" % (g.w.h.size() - had))
func lost() -> void:
	await until(func(): return g.state == g.BUILD, 12.0); await wait(0.6); await tap(JOY_BUTTON_LEFT_STICK); await held(JOY_BUTTON_Y, 1.2); await until(func(): return g.state == g.NIGHT, 6.0); await until(func(): return g.foes.size() > 0, 8.0); g.hp = 1.0; g.foe_hits(g.foes[0]); ok(g.state == g.OVER, "the castle falls"); ok(await until(func(): return g.hud.modal(), 6.0), "the end card"); await frames(4)
	ok(pad.lit == g.hud.main_b, "the light is on: %s" % lit()); await tap(JOY_BUTTON_B); ok(g.hud.modal(), "B does not close the end"); await tap(JOY_BUTTON_A)
func mouse(p: Vector2) -> void: var e := InputEventMouseMotion.new(); e.position = get_viewport().get_final_transform() * p; e.global_position = e.position; e.relative = get_viewport().get_final_transform().basis_xform(Vector2(9, 0)); Input.parse_input_event(e); await frames(2)
func press(p: Vector2, b := MOUSE_BUTTON_LEFT) -> void: for d in [true, false]: var e := InputEventMouseButton.new(); e.position = get_viewport().get_final_transform() * p; e.global_position = e.position; e.button_index = b; e.pressed = d; Input.parse_input_event(e); await frames(2)
func key(k: Key) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e); await frames(2)
## Ground for archers near v that the eye really sees: none that a rock or a roof hides.
func open_to(v: Vector2i) -> Vector2i:
	for x: Vector2i in g.w.h.keys().filter(func(q): return g.why_not("archer", q) == "" and Hex.dist(q, v) in [2, 3, 4]):
		await see(g.w.pos(x)); g.mouse = g.cam.unproject_position(g.w.pos(x)); if g.under_mouse() == x: return x
	return g.NOWHERE
func afterwards() -> void:
	ok(await until(func(): return g.state == g.BUILD, 6.0) and g.day == 0, "A starts a new valley"); await wait(0.5); rich(); var kl: Label = g.hud.cards.archer.kl; ok(not kl.visible and g.hud.cards.raise.key.get_node("Pad").visible, "the bar wears the pad's signs"); await see(g.w.pos(g.w.land.gate))
	var was := pad.pos; await mouse(was + Vector2(3, 0)); ok(Gamepad.on, "a nudge of the table changes nothing (%.1f)" % pad.moved); for i in 3: await mouse(was + Vector2(9 * i, 0))
	ok(not Gamepad.on and kl.visible, "the mouse moves: keys and arrow are back"); var v: Vector2i = g.w.h.keys().filter(func(u): return g.why_not("archer", u) == "" and Hex.dist(u, g.w.land.gate) == 5)[0]; await see(g.w.pos(v)); await key(KEY_1); ok(g.tool == "archer", "1 takes the archers"); await mouse(g.cam.unproject_position(g.w.pos(v))); await mouse(g.cam.unproject_position(g.w.pos(v)) + Vector2(1, 0)); ok(g.hover == v, "the mouse points: %s" % g.hover); await press(g.cam.unproject_position(g.w.pos(v))); ok(g.towers.has(v), "a click builds")
	await press(Vector2(700, 300), MOUSE_BUTTON_RIGHT); ok(g.tool == "", "the right button puts it away"); await key(KEY_ESCAPE); ok(g.hud.modal(), "Esc pauses"); await key(KEY_ESCAPE); ok(not g.hud.modal(), "and goes on")
	await tap(JOY_BUTTON_DPAD_UP); ok(Gamepad.on and g.tool == "raise", "and the pad takes over again at once"); await tap(JOY_BUTTON_B)
	var q := spot(g.hover if g.w.h.has(g.hover) else g.w.land.gate) + Vector2(40, 30); var tap_ := InputEventMouseMotion.new(); tap_.position = get_viewport().get_final_transform() * q; tap_.global_position = tap_.position; tap_.relative = get_viewport().get_final_transform().basis_xform(Vector2(500, 300)); Input.parse_input_event(tap_); await frames(1); await press(q); ok(g.mouse.distance_to(q) < 1.0, "a finger that jumps and clicks counts where it is")
	var u: Vector2i = await open_to(v); await key(KEY_1); var was_: int = Gamepad._deck; Gamepad._deck = 1; await wait(0.3); var at: Vector2 = g.cam.unproject_position(g.w.pos(u)); var n: int = g.towers.size(); tap_ = tap_.duplicate(); tap_.position = get_viewport().get_final_transform() * at; tap_.global_position = tap_.position
	Input.parse_input_event(tap_); await press(at); ok(g.towers.size() == n and g.hover == u, "with a tower in the hand the first touch only shows it"); await press(at); ok(g.towers.has(u), "the second touch builds"); Gamepad._deck = 0; u = await open_to(v); if g.tool == "": await key(KEY_1)
	at = g.cam.unproject_position(g.w.pos(u)); tap_ = tap_.duplicate(); tap_.position = get_viewport().get_final_transform() * at; tap_.global_position = tap_.position; await wait(0.3); Input.parse_input_event(tap_); await press(at); ok(g.towers.has(u), "a quick mouse at the desk builds at once"); Gamepad._deck = was_; await beside()
## What two hands do at once on the Deck: trackpad and left stick, trackpad and A, a stick still pushed when its window closes.
func beside() -> void:
	await tap(JOY_BUTTON_B); var was: int = Gamepad._deck; Gamepad._deck = 1; var p := Vector2(700, 420); for i in 4: await mouse(p + Vector2(9 * i, 0))
	ok(pad.by_mouse and Gamepad.on, "on the Deck the trackpad takes the pointer, the signs stay"); var at: Vector3 = g.want; lean(JOY_AXIS_LEFT_X, 1.0); await frames(2); for i in 6: await mouse(p + Vector2(40 + 9 * i, 0))
	await wait(0.2); ok(pad.by_mouse and g.want.distance_to(at) > 0.5 and g.mouse.distance_to(p + Vector2(85, 0)) < 1.0, "the left stick moves the view beside it, and takes nothing from it: %s" % g.mouse); lean(JOY_AXIS_LEFT_X, 0.0); await frames(2)
	await tap(JOY_BUTTON_START); await frames(4); g.hud.front.settings(); await wait(0.6); var q: Button = pad.stops().filter(func(b): return b.text.begins_with("Buttons"))[0]; for i in 4: await mouse(q.get_global_rect().get_center() + Vector2(3 * i, 0))
	await tap(JOY_BUTTON_A); await frames(2); ok(g.hud.helping, "A presses what the trackpad points at"); for i in 3: await tap(JOY_BUTTON_B); await frames(3)
	Gamepad._deck = was
	await push(JOY_AXIS_RIGHT_X, 0.7, 0.1); await wait(0.5); p = pad.pos; await tap(JOY_BUTTON_START); await frames(3); lean(JOY_AXIS_RIGHT_Y, 1.0); await wait(0.1); await tap(JOY_BUTTON_B); await frames(4); lean(JOY_AXIS_RIGHT_Y, 0.0); await frames(3); ok(not g.hud.modal() and pad.gesture.is_empty(), "a stick still pushed when its window closes"); await wait(0.5); await tap(JOY_BUTTON_BACK); await frames(3); p = pad.before; await tap(JOY_BUTTON_B); await frames(1); await frames(2); ok(pad.pos.distance_to(p) < 40.0, "after a window the pointer is where it was: %s, %s" % [p, pad.pos])
	pad.move_to(g.hud.horn.get_global_rect().get_center()); await frames(2); await tap(JOY_BUTTON_A); await wait(0.2); ok(pad.over() == g.hud.horn and g.state == g.BUILD and pad.note_t > 0.0, "one press on the horn ends no day either: %s" % pad.note)
func given_up() -> void:
	ok(g.state == g.TITLE and Gamepad.on, "back at the title"); await frames(3)
	if "--three" in OS.get_cmdline_user_args():          # the third level keeps a run of its own, below its piece of land
		left_ = Run.kept_of(Roads3.LEVEL).get("now", {}).get("day", -1); g.hud.front.show_page("levels"); await frames(4); await tap(JOY_BUTTON_DPAD_RIGHT); await tap(JOY_BUTTON_DPAD_RIGHT); ok(lit() == "Three Roads", "across to: %s" % lit()); ok(await go_to("Continue"), "down to: %s" % lit()); ok(lit() == "Continue, day %d" % (left_ + 1), "it says where he was: %s" % lit()); await tap(JOY_BUTTON_A); return
	ok(lit() == "Continue" and "A Growing Valley, day" in Hud.Front.small(pad.lit), "the light on: %s" % Hud.Front.small(pad.lit)); await tap(JOY_BUTTON_DPAD_DOWN); await tap(JOY_BUTTON_A); await until(func(): return g.podium.way >= 1.0, 20.0); await frames(2); await tap(JOY_BUTTON_A); await frames(4); ok(lit() == "A Growing Valley" and "Give up" not in Hud.Front.small(pad.lit), "New run, the same leader: %s" % lit())
	await tap(JOY_BUTTON_A); ok(Hud.Front.small(pad.lit).begins_with("Give up day") and g.state == g.TITLE, "one press only asks: %s" % Hud.Front.small(pad.lit)); await tap(JOY_BUTTON_A)

# ------------------------------------------------------------------ hands that plan nothing
## The cross goes through the pages of the bar, one after the other, as far as the next tier that is still closed; and the sheet of all towers.
func shelves() -> void:
	var h: Hud = g.hud; h.show_tier(1); var want_ := []; for t in range(1, mini(g.rank + 1, 4) + 1): for p in h.pages(t).size(): want_.append([t, p])
	var seen := []; for i in want_.size(): seen.append([h.tier, h.page]); await tap(JOY_BUTTON_DPAD_RIGHT)
	ok(seen == want_ and h.tier == 1 and h.page == 0, "the cross goes through %d pages and round again" % want_.size()); await tap(JOY_BUTTON_DPAD_LEFT); ok([h.tier, h.page] == want_[-1], "and backwards"); h.show_tier(1)
	if h.paged():
		await tap(JOY_BUTTON_DPAD_RIGHT); await tap(JOY_BUTTON_RIGHT_SHOULDER); ok(g.tool == h.page_ids()[0], "RB then begins on this page: %s" % g.tool); var i: int = h.page_ids().size(); if i > 1: await tap(JOY_BUTTON_RIGHT_SHOULDER); ok(g.tool == h.page_ids()[1], "and goes on: %s" % g.tool)
		await tap(JOY_BUTTON_B); for k in 6: if pad.over() != h.list_b: await tap(JOY_BUTTON_X)
		ok(pad.over() == h.list_b, "X comes to the sheet of all towers"); await tap(JOY_BUTTON_A)
	else: h.TowerList.open(h)
	await wait(0.3); await frames(3); ok(h.modal() and h.window.has_meta("towers") and pad.lit == h.first_b and pad.lit.name == "T_" + h.page_ids()[0], "it is open, the light stands on %s" % (String(pad.lit.name) if pad.lit else "nothing")); var c: Dictionary = h.window.get_meta("cards"); var cross := []; for t in range(1, 5): var own := Hud.tower_ids(t).filter(func(q): return not Hud.Shelf.shared(q)); var all_ := Hud.tower_ids(t).filter(Hud.Shelf.shared); if own and all_: pad.lit = c[own[-1]]; pad.step(Vector2.RIGHT); if pad.lit != c[all_[0]]: cross.append(own[-1])
	ok(cross.is_empty(), "right from the last of his own to the first shared one of that row: %s" % [cross]); pad.lit = h.first_b
	await tap(JOY_BUTTON_DPAD_RIGHT); await frames(3); var id := String(pad.lit.name).trim_prefix("T_"); ok(id == Hud.tower_ids(h.tier)[1] or h.page > 0, "the cross goes to the next: %s" % id); await tap(JOY_BUTTON_A); await frames(3); ok(not h.modal() and g.tool == id, "A takes it in the hand"); await tap(JOY_BUTTON_B); h.show_tier(2)
## tools/padcheck.sh 1280x800 --monkey=7: a minute and a half of any button in any order, mouse and keys in between. Whatever comes, the pad must never lose its light, its pointer or the time.
static var dice: RandomNumberGenerator
static var ends := 0
static var seen_ := {}
static var last_ := []
static var left_ := -1          ## the day on which the third level was left
func lost_it(what: String) -> void:
	bad += 1; if bad < 12: print("FAIL ", what, "   state ", g.state, " day ", g.day, " hand '", g.tool, "' after ", last_)
func monkey(first: int) -> void:
	if dice == null: dice = RandomNumberGenerator.new(); dice.seed = first; ends = Time.get_ticks_msec() + 95000; Run.forget(); Run.coming = {}
	for b_ in Gamepad.BUTTONS: var up_ := InputEventJoypadButton.new(); up_.button_index = b_; Input.parse_input_event(up_)          # what the hands of the last scene still held
	await frames(3)
	var all := Gamepad.BUTTONS.keys(); var keys := [KEY_1, KEY_2, KEY_3, KEY_R, KEY_F, KEY_V, KEY_TAB, KEY_U, KEY_K, KEY_H, KEY_T, KEY_G, KEY_ESCAPE, KEY_F6, KEY_F7, KEY_F8, KEY_F9, KEY_Z, KEY_Z, KEY_L, KEY_8, KEY_9, KEY_0]
	while Time.get_ticks_msec() < ends:
		var k := dice.randf(); var b: JoyButton = [JOY_BUTTON_A, JOY_BUTTON_B, all[dice.randi() % all.size()], all[dice.randi() % all.size()]][dice.randi() % 4]; var did := ""
		if g.hud.modal(): for q: Button in g.hud.window.find_children("*", "Button", true, false): if "uit" in q.text: q.disabled = true          # it may do all but leave
		if k < 0.5: did = "tap " + Gamepad.BUTTONS[b]; last_.append(did); await tap(b)
		elif k < 0.62: var s := dice.randf_range(0.05, 1.1); did = "hold %s %.1f" % [Gamepad.BUTTONS[b], s]; last_.append(did); await held(b, s)
		elif k < 0.70: var c: JoyButton = all[dice.randi() % all.size()]; did = "%s with %s" % [Gamepad.BUTTONS[b], Gamepad.BUTTONS[c]]; last_.append(did); await joy(b, true); await joy(c, true); await wait(dice.randf() * 0.5); await joy(b, false); await joy(c, false)
		elif k < 0.90: var x := dice.randi() % 6 as JoyAxis; did = "axis %d" % x; last_.append(did); await push(x, dice.randf_range(-1, 1) if x < 4 else dice.randf(), dice.randf_range(0.03, 0.5))
		elif k < 0.94: did = "mouse"; last_.append(did); var p := Vector2(dice.randf() * 1450, dice.randf() * 900); for i in 3: await mouse(p + Vector2(9 * i, 0))
		elif k < 0.96: did = "click"; last_.append(did); await press(g.mouse)
		elif k < 0.98: did = "key"; var y: Key = keys[dice.randi() % keys.size()]; last_.append("key %s" % OS.get_keycode_string(y)); await key(y); var up := InputEventKey.new(); up.keycode = y; Input.parse_input_event(up); await frames(1)
		else: did = "away"; last_.append(did); pad.notification(NOTIFICATION_APPLICATION_FOCUS_OUT); await frames(1)
		if last_.size() > 7: last_.pop_front()
		if g.state == g.TITLE and dice.randf() < 0.3: last_.append("a growing valley"); g.anew({"seed": dice.randi() % 50}); await frames(4)
		if dice.randf() < 0.08: rich()
		if g.state == g.BUILD and not g.hud.modal() and dice.randf() < 0.03: last_.append("horn"); await tap(JOY_BUTTON_B); await tap(JOY_BUTTON_B); await held(JOY_BUTTON_Y, 1.05)
		if g.state == g.NIGHT and dice.randf() < 0.25: await over_with()
		if g.state == g.NIGHT and g.foes and dice.randf() < 0.004: g.hp = 1.0; g.foe_hits(g.foes[0])
		await frames(3); seen_["%s%s" % [["title", "build", "dusk", "night", "dawn", "over", "land"][mini(g.state, 6)] if g.state is int else g.state, " window" if g.hud.modal() else ""]] = seen_.get("%s%s" % [["title", "build", "dusk", "night", "dawn", "over", "land"][mini(g.state, 6)] if g.state is int else g.state, " window" if g.hud.modal() else ""], 0) + 1; sane()
	print("     seen: ", seen_, "   day ", g.day); print("PADCHECK failures: ", bad); Run.forget(); get_tree().quit(mini(bad, 1))
func sane() -> void:
	if pad.held.values().any(func(q): return not q.is_empty()): lost_it("a button hangs: %s" % pad.held); pad.held.clear()
	if pad.tilts or pad.above: lost_it("the view hangs"); pad.tilts = false; pad.above = false
	var h: Hud = g.hud; if not h.modal() and g.state in [g.BUILD, g.DUSK, g.DAWN] and absf(Engine.time_scale - 1.0) > 0.001: lost_it("time runs %.4f" % Engine.time_scale); Engine.time_scale = 1.0
	var runs: float = 1.0 if g.alarm else g.speed          # reckoned here once more: asking the game would prove nothing
	if not h.modal() and g.state == g.NIGHT and absf(Engine.time_scale - runs) > 0.001: lost_it("the night runs %.4f, not %s" % [Engine.time_scale, runs]); g.pace()
	if h.modal() and g.state in [g.BUILD, g.NIGHT] and Engine.time_scale > 0.01 and not is_instance_valid(h.first_b): lost_it("a window is open and time runs")
	if Gamepad.on and not pad.by_mouse:
		if h.modal() and (not is_instance_valid(pad.lit) or not pad.lit in pad.stops()) and pad.stops(): lost_it("a window without a light")
		if pad.playing() and (not Rect2(Vector2(-1, -1), h.root.size + Vector2(2, 2)).has_point(pad.pos) or not pad.pos.is_finite()): lost_it("the pointer is outside: %s" % pad.pos)
		if pad.playing() and g.mouse.distance_to(pad.pos) > 0.6: lost_it("the game looks at %s, the pointer is at %s" % [g.mouse, pad.pos]); g.mouse = pad.pos
	for r in g.res: if g.res[r] < 0: lost_it("%s below nothing" % r); g.res[r] = 0
	if g.workers < 0: lost_it("fewer hands than none"); g.workers = 0
