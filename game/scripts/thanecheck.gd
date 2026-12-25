extends RefCounted
## The Red Thane in the real game: the choice on the title, a run of his, a night with an upgrade, and a run of his taken up again. Called by runcheck.gd (c), one step for each time the scene starts anew.
static func step(c: Node, n: int) -> void:
	match n:
		1: await title(c)
		2: await night(c)
		3: await kept(c)
		4: await kept_title(c)
static func face(c: Node, id: String) -> Button: return c.g.hud.window.find_child("Lead_" + id, true, false)
## The eye has arrived.
static func there(c: Node) -> void: await c.until(func(): return c.g.podium.way >= 1.0, 20.0); await c.wait(0.1)
static func title(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.state == g.TITLE and g.commander == "marshal", "the title, the Marshal leads"); c.ok(is_instance_valid(g.podium) and g.podium.men.size() == Commanders.led().size() and not g.marshal.visible, "all who can lead stand on the rock"); await c.press(c.button("New run")); await there(c); var old: Node = g.hud; var f := face(c, "thane"); c.ok(f != null and c.inside(f), "New run: the eye flies to them, the Thane can be pointed at"); var e := InputEventMouseMotion.new(); e.position = c.get_viewport().get_final_transform() * f.get_global_rect().get_center(); e.global_position = e.position; Input.parse_input_event(e); await c.wait(0.2); c.ok(c.label("The Red Thane") != null, "pointed at, his name is said")
	await c.mouse(f.get_global_rect().get_center()); await c.wait(0.3); c.ok(g.commander == "thane" and Commanders.now == "thane" and Commanders.picked == "thane", "a click on it, and the Thane leads")
	c.ok(not is_instance_valid(old) and g.state == g.TITLE and g.hud.modal() and c.label("The Thane leads") != null and c.button("The First Valley") != null, "the three valleys lie there, he leads, the old screen is gone"); c.ok(g.find_children("*", "Hud", false, false).size() <= 1, "one screen, not two")
	await c.tap(KEY_ESCAPE); await there(c); await c.tap(KEY_LEFT); await c.wait(0.2); c.ok(c.label("The White-Blue Marshal") != null and g.commander == "thane", "Esc goes back to the rock, the left arrow to the Marshal"); await c.tap(KEY_ENTER); await c.wait(0.2); c.ok(g.commander == "marshal", "Enter, and he leads"); await c.tap(KEY_ESCAPE); await there(c); await c.tap(KEY_RIGHT); await c.tap(KEY_ENTER); await c.wait(0.2); c.ok(g.commander == "thane", "the right one and Enter: the Thane")
	var file := "user://view_%s.cfg" % c.get_script().resource_path.get_file(); g.keep_view(file); var lean: float = g.want_lean; Commanders.picked = "marshal"; g.led = false; g.recall_view(file); c.ok(Commanders.picked == "thane", "the choice is kept for the next time"); g.want_lean = lean; DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	g.led = false; g.recall_view("user://no_such_view.cfg"); c.ok(g.led, "a first start without a file: what is written later in this game is not read as an old choice")
	var most := 0; for i in 7: var t0 := Time.get_ticks_usec(); g.lead("marshal" if g.commander == "thane" else "thane"); most = maxi(most, Time.get_ticks_usec() - t0); await c.get_tree().process_frame
	await c.wait(0.2); print("     one change of leader takes %d ms at the most" % (most / 1000)); g.lead("thane"); await c.wait(0.1); c.ok(g.get_children().filter(func(q): return q is Warm).size() <= 1 and g.get_children().filter(func(q): return q is Hud).size() == 1, "to and fro many times: still one screen, one that reads ahead")
	var b: Button = c.button("A Growing Valley"); c.bad_ = c.bad; b.pressed.emit(); g.lead("marshal"); c.ok(g.commander == "thane" and Commanders.picked == "thane", "once the new valley is on its way nobody changes its leader"); c.bad_ = c.bad
static func night(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.run != null and g.commander == "thane" and g.run.commander == "thane" and Commanders.towers().filter(func(id): return not id in Commanders.SHARED) == Data.TOWER_IDS.filter(func(id): return id in Commanders.ALL.thane.towers), "a new valley is his, with his towers"); c.ok(Hud.tower_ids(1).has("axes") and not Hud.tower_ids(1).has("archer"), "on the bar as well: %s" % [Hud.tower_ids(1)])
	for k in Data.RES: g.res[k] = 5000
	var x: Array = c.bot.offer("good", ["axes"]); g.put_tower("axes", x[1], true, x[2]); var t: Tower = g.towers[x[1]]; await c.fall(); c.empty(); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); g.spawn([0.0, "orc", 0, 1.0, "", ""]); g.foes[-1].frozen = 9999.0
	await c.wait(1.0); for k in [KEY_1, KEY_2]: await c.tap(k); c.ok(g.tool == "", "nothing to cast on this key")
	var rank_: int = g.rank; g.rank = 2; g.workers = 0; g.pick(t.cell); await c.tap(KEY_2); c.ok(t.lvl == 2 and t.picks == ["b"] and g.workers == 0, "but 2 makes the picked tower better, without a worker"); g.pick(g.NOWHERE); g.rank = rank_
	g.light_tw.kill(); c.empty(); g.step(0.05); await c.until(func(): return g.state in [g.BUILD, g.LAND, g.DAWN] and Run.kept().now.day == 1, 10.0); c.ok(Run.kept().commander == "thane", "the kept run is his"); Commanders.picked = "marshal"; c.again({"load": true})
static func kept(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.run != null and g.day == 1 and g.commander == "thane" and g.towers.values()[0].id == "axes", "taken up again he still leads it, day %d" % (g.day + 1)); Commanders.picked = "marshal"; c.again()
static func kept_title(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.commander == "marshal" and Hud.Front.small(g.hud.main_b) == "The Thane, A Growing Valley, day 2", "the Marshal leads, and the first line goes on with the Thane's valley: %s" % Hud.Front.small(g.hud.main_b))
	Commanders.picked = "marshal"
