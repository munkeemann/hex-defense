extends RefCounted
## The Red Thane in the real game: the choice on the title, a run of his, his two powers with real clicks, and a run of his taken up again. Called by runcheck.gd (c), one step for each time the scene starts anew.
static func step(c: Node, n: int) -> void:
	match n:
		1: await title(c)
		2: await powers(c)
		3: await kept(c)
		4: await kept_title(c)
static func face(c: Node, id: String) -> Button: return c.g.hud.window.find_child("Face_" + id, true, false)
static func title(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.state == g.TITLE and g.commander == "marshal", "the title, the Marshal leads"); var old: Node = g.hud; var f := face(c, "thane"); c.ok(f != null and c.inside(f), "the Thane's face stands beside him")
	await c.mouse(f.get_global_rect().get_center()); await c.wait(0.3); c.ok(g.commander == "thane" and Commanders.now == "thane" and Commanders.picked == "thane" and g.power.keys() == ["keg", "frenzy"], "a click on it, and the Thane leads: %s" % [g.power.keys()])
	c.ok(not is_instance_valid(old) and g.state == g.TITLE and g.hud.modal() and c.label("The Red Thane") != null and g.hud.main_b.text == "The First Valley", "the title says his name, the old one is gone"); c.ok(g.find_children("*", "Hud", false, false).size() <= 1, "one screen, not two")
	await c.tap(KEY_LEFT); await c.wait(0.2); c.ok(g.commander == "marshal" and c.label("The White-Blue Marshal") != null, "the left arrow brings the Marshal back"); await c.tap(KEY_RIGHT); await c.wait(0.2); c.ok(g.commander == "thane", "the right one the Thane")
	var file := "user://view_%s.cfg" % c.get_script().resource_path.get_file(); g.keep_view(file); var lean: float = g.want_lean; Commanders.picked = "marshal"; g.led = false; g.recall_view(file); c.ok(Commanders.picked == "thane", "the choice is kept for the next time"); g.want_lean = lean; DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	g.led = false; g.recall_view("user://no_such_view.cfg"); c.ok(g.led, "a first start without a file: what is written later in this game is not read as an old choice")
	var most := 0; for i in 7: var t0 := Time.get_ticks_usec(); g.lead("marshal" if g.commander == "thane" else "thane"); most = maxi(most, Time.get_ticks_usec() - t0); await c.get_tree().process_frame
	await c.wait(0.2); print("     one change of leader takes %d ms at the most" % (most / 1000)); g.lead("thane"); await c.wait(0.1); c.ok(g.get_children().filter(func(q): return q is Warm).size() <= 1 and g.get_children().filter(func(q): return q is Hud).size() == 1, "to and fro many times: still one screen, one that reads ahead")
	var b: Button = c.button("A Growing Valley"); c.bad_ = c.bad; b.pressed.emit(); g.lead("marshal"); c.ok(g.commander == "thane" and Commanders.picked == "thane", "once the new valley is on its way nobody changes its leader"); c.bad_ = c.bad
static func powers(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.run != null and g.commander == "thane" and g.run.commander == "thane" and Commanders.towers() == Data.TOWER_IDS.filter(func(id): return id in Commanders.ALL.thane.towers), "a new valley is his, with his towers"); c.ok(Hud.tower_ids(1).has("axes") and not Hud.tower_ids(1).has("archer"), "on the bar as well: %s" % [Hud.tower_ids(1)])
	for k in Data.RES: g.res[k] = 5000
	var x: Array = c.bot.offer("good", ["axes"]); g.put_tower("axes", x[1], true, x[2]); var t: Tower = g.towers[x[1]]; await c.fall(); c.empty(); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); g.spawn([0.0, "orc", 0, 1.0, "", ""]); var o: Foe = g.foes[-1]; o.frozen = 9999.0
	# the keg: only on their road, the first of them sets it off, whoever flies is spared
	await c.wait(1.0); var way: Array = o.path; var at: Vector2i = way[7]; await c.tap(KEY_1); c.ok(g.tool == "keg", "1 takes the keg"); var off: Vector2i = g.w.h.keys().filter(func(u): return g.w.h[u] >= 0 and not g.w.blocked(u) and not g.roads_tonight().has(u) and Hex.dist(u, at) == 3)[0]
	await c.click(off); c.ok(g.kegs.is_empty() and g.power.keg <= 0.0 and g.hud.hint.text.begins_with("Only on their road"), "beside the road it is refused: %s" % g.hud.hint.text); await c.click(at); c.ok(g.kegs.has(at) and g.power.keg > 0.0 and g.tool == "", "a click on the road puts it there: %s" % [g.kegs.keys()])
	if not g.kegs.has(at): c.again({"load": true}); return
	g.set_process(false); var n: float = Thane.keg_dmg(g); g.spawn([0.0, "goblin", 0, 1.0, "", ""]); var a: Foe = g.foes[-1]; g.spawn([0.0, "goblin", 0, 1.0, "", ""]); var far: Foe = g.foes[-1]; g.spawn([0.0, "goblin", 0, 1.0, "", ""]); var up: Foe = g.foes[-1]; up.air = true
	for q in [[a, 6], [far, 4], [up, 6]]: q[0].hp = 9000.0; q[0].i = q[1]; q[0].cell = way[q[1]]; q[0].frozen = 9999.0; q[0].place(g)
	g.kegs[at].age = 0.0; Thane.step(g, 0.1); c.ok(g.kegs.has(at), "it does not go off in the very moment"); Thane.step(g, 0.6); c.ok(g.kegs.is_empty() and a.hp < 9000.0 and absf(9000.0 - a.hp - n) < 1.0, "the first beside it sets it off: %d damage of %d" % [9000.0 - a.hp, n]); c.ok(far.hp == 9000.0 and up.hp == 9000.0, "three hexagons away and in the air nobody is hurt")
	c.empty(); g.set_process(false); g.spawn([0.0, "orc", 0, 1.0, "", ""]); o = g.foes[-1]; o.frozen = 9999.0; g.power.keg = 0.0; c.ok(g.cast("keg", way[8]), "a second one"); Thane.step(g, 7.9); c.ok(g.kegs.size() == 1, "nobody comes: it burns"); Thane.step(g, 0.2); c.ok(g.kegs.is_empty(), "and goes off after 8 seconds")
	g.skills.append("blast"); c.ok(Thane.keg_wide(g) == 2 and absf(Thane.keg_dmg(g) - n * 1.6) < 0.5, "Big Bang: two hexagons wide, %d damage" % Thane.keg_dmg(g)); g.skills.erase("blast")
	# the drums
	var w: float = t.wait(); g.set_process(true); await c.tap(KEY_2); c.ok(g.tool == "frenzy", "2 takes the drums"); await c.click(t.cell); c.ok(g.drums.size() == 1 and is_equal_approx(t.wait(), w * 0.5), "a click, and the tower beside them strikes twice as fast: %.2f s, then %.2f" % [w, t.wait()])
	var d: Vector2i = Hex.at(g.drums[0].node.position.x, g.drums[0].node.position.z) if g.drums else t.cell; c.ok(g.drums.size() == 1 and g.drums[0].cell == t.cell and not g.w.occ.has(d) and Hex.dist(d, t.cell) <= 2, "the drums stand beside the tower, not in it: %s, the tower %s" % [d, t.cell])
	g.set_process(false); Thane.step(g, 6.1); c.ok(g.drums.is_empty() and is_equal_approx(t.wait(), w), "for six seconds"); g.power.frenzy = 0.0; g.cast("frenzy", t.cell); g.power.keg = 0.0; g.cast("keg", way[8]); Thane.clear(g); c.ok(g.drums.is_empty() and g.kegs.is_empty() and t.beat == 1.0, "nothing is left of them in the morning"); g.set_process(true)
	# in the middle of the night, with both of them out there, the day begins again
	g.speed = 3.0; g.pace(); g.spawn([0.0, "orc", 0, 1.0, "", ""]); g.foes[-1].frozen = 9999.0; g.power.keg = 0.0; g.power.frenzy = 0.0; var both: bool = g.cast("frenzy", t.cell) and g.cast("keg", way[8]); var left_: Array = [g.drums[0].node, g.kegs.values()[0].node] if both else []; await c.wait(0.3); c.ok(both and g.drums.size() == 1 and g.kegs.size() == 1 and t.beat == 0.5, "keg and drums at three times the speed")
	g.restore(g.morning); await c.wait(1.2); c.ok(both and g.state == g.BUILD and g.commander == "thane" and g.drums.is_empty() and g.kegs.is_empty() and left_.all(func(q): return not is_instance_valid(q)), "the day again: nothing of them is left"); g.speed = 1.0; g.pace(); g.put_tower("axes", x[1], true, x[2]); c.ok(g.towers[x[1]].beat == 1.0, "and nobody hears them any more"); await c.fall()
	g.light_tw.kill(); c.empty(); g.step(0.05); await c.until(func(): return g.state in [g.BUILD, g.LAND, g.DAWN] and Run.kept().now.day == 1, 10.0); c.ok(Run.kept().commander == "thane", "the kept run is his"); Commanders.picked = "marshal"; c.again({"load": true})
static func kept(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.run != null and g.day == 1 and g.commander == "thane" and g.towers.values()[0].id == "axes", "taken up again he still leads it, day %d" % (g.day + 1)); Commanders.picked = "marshal"; c.again()
static func kept_title(c: Node) -> void:
	var g: Node3D = c.g; await c.wait(0.4); c.ok(g.commander == "marshal" and g.hud.main_b.text == "Go on, day 2", "on the title the Marshal stands, and the golden button goes on with the Thane's valley")
	var face_: Array = g.hud.main_b.find_children("*", "TextureRect", true, false) + g.hud.main_b.find_children("*", "Sprite2D", true, false); c.ok(face_.any(func(s): return s.texture and s.texture.resource_path.contains("portrait_thane")), "with his face on it")
	Commanders.picked = "marshal"
