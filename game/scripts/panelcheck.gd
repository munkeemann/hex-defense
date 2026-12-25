extends "res://scripts/hitshow.gd"
## The panel of every tower at every step: do the cards hold their words, does it stay on the screen and off the horn, however many decrees and skills there are? And what is paid, given back and kept. tools/blows.sh panel
func go() -> void:
	g = get_parent(); for a in OS.get_cmdline_user_args(): if a.begins_with("--size="): get_window().size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1)))          # without a window --resolution is not heard
	await frames(3); g.hud.begin(); if not g.run.asked.is_empty(): g.run.asked = []
	g.begin_day(false); await frames(20); g.catch_up(); g.rank = 4; await orders(); for many in [0, 3, 7]: await panels(many)
	print("PANEL failures: ", bad); get_tree().quit(mini(bad, 1))
func rich() -> void: g.workers = 50; for k in Data.RES: g.res[k] = 90000
func panels(many: int) -> void:
	var h: Hud = g.hud; var low := 9999.0; var end := 0.0; var worst := ""; var horn: float = h.horn_pic.get_global_rect().position.y; var leaves := []; var deep := {}          # deep: whose panel lies over the horn
	var only := []; for a in OS.get_cmdline_user_args(): if a.begins_with("--only="): only = Array(a.get_slice("=", 1).split(","))          # --only=gargoyle_ledge,archer: these alone, and how high each part of their panels is
	for id: String in Data.TOWER_IDS if only.is_empty() else only:
		clear(); await frames(1); var t := raise(id, ground(id)); t.day = -1; rich()
		Tower.laws = range(many).map(func(i): return {"name": ["Siege Masters", "High Ground", "Armor Breakers", "Good Steel", "Overheat", "Crown Works", "Drill"][i], "text": ["Towers: wider splash, 15% faster", "Towers at height 3+: +20% damage", "Armored: +50% damage", "All towers: +10% damage", "All towers: 20% faster", "Bastion, Cathedral, Colossus: +30% damage", "Militia towers: +25% damage"][i], "all": true})
		for step in 4:
			t.lvl = step + 1; t.picks = ["a", "b", "a"].slice(0, step); t.aim_cells(g.w); t.dealt = 124000.0; g.night_dealt[t.get_instance_id()] = 31200.0; g.pick(g.NOWHERE); g.pick(t.cell); await frames(2)
			if only: print("     %s %d: " % [id, step + 1], h.info_box.get_children().map(func(q): return "%d %s" % [q.size.y, " / ".join(q.find_children("*", "Label", true, false).map(func(x): return x.text) if q.get_child_count() else [q.get("text")])]))
			var r: Rect2 = h.info.get_rect(); if r.position.y < low: low = r.position.y; worst = "%s %d" % [id, step + 1]
			end = maxf(end, r.end.y); if r.end.y > horn + 30.0: deep[id] = maxi(deep.get(id, 0), int(r.end.y))
			for q: Button in h.pick_b.values():
				if absf(q.size.y - h.pick_b.a.size.y) > 0.5: leaves.append("%s %d: cards of two heights" % [id, step])
				for l: Label in q.find_children("*", "Label", true, false):
					if not Rect2(Vector2.ZERO, q.size + Vector2.ONE).encloses(Rect2(l.get_global_rect().position - q.global_position, l.size)): leaves.append("%s: '%s' leaves its card" % [id, l.text])
					if l.get_line_count() > 2: leaves.append("%s: '%s' has %d lines" % [id, l.text, l.get_line_count()])
			var wide := h.info_box.size.x; var by := broad(h); for p: String in h.pick_b: Choices.peek(h, t, p); await frames(1); if h.info_box.size.x > wide: wide = h.info_box.size.x; by = broad(h)          # nor does it grow under the pointer
			if wide > h.info_box.custom_minimum_size.x + 1: leaves.append("%s %d: %d wide by %s" % [id, step, wide, by])
	ok(leaves.is_empty(), "every word lies in its card: %s" % [leaves]); ok(low >= 62.0 and end <= horn + 30.0, "with %d decrees and skills the panels lie between %d (%s) and %d, the horn begins at %d, the screen is %s %s" % [many, low, worst, end, horn, h.root.size, deep if deep else ""]); Tower.laws = []
## The row that makes a panel too wide, in its own words.
func broad(h: Hud) -> String:
	var most := 0.0; var out := "?"
	for q: Control in h.info_box.find_children("*", "HBoxContainer", true, false):
		var w := q.get_children().filter(func(x): return x is Label and x.visible and x.autowrap_mode == TextServer.AUTOWRAP_OFF); var n := q.get_combined_minimum_size().x
		if w.size() > 1 and n > most: most = n; out = " | ".join(w.map(func(x): return x.text)) + " %d" % n
	return out if out != "?" else " / ".join(h.info_box.find_children("*", "Label", true, false).map(func(x): return "%s %d" % [x.text, x.get_combined_minimum_size().x]))
func orders() -> void:
	clear(); rich(); g.workers = 9; var at := ground("archer", 0.6, true); var was: Dictionary = g.res.duplicate(); g.use("archer", at[0], at[1]); var t: Tower = g.towers[at[0]]
	for p in ["a", "b", "b"]: g.upgrade(t, p)
	ok(t.lvl == 4 and t.picks == ["a", "b", "b"] and g.workers == 5, "three steps while the scaffold still stands"); g.upgrade(t, "a"); ok(t.picks.size() == 3 and g.workers == 5, "a fourth one there is not"); g.remove(at[0]); ok(g.res == was and g.workers == 9, "taken back on the same day: all of it, %s" % [g.res])
	g.use("archer", at[0], at[1]); t = g.towers[at[0]]; g.upgrade(t, "b"); g.finish_orders(); g.catch_up(); var m: Dictionary = g.save(); g.upgrade(t, "a"); g.restore(m); g.catch_up(); t = g.towers[at[0]]; ok(t.lvl == 2 and t.picks == ["b"] and is_equal_approx(t.wait(), 0.8 * 0.94) and t.base_range() == int(Data.TOWERS.archer.range) + 1 and is_equal_approx(t.dmg(), Data.TOWERS.archer.dmg * 1.35 * 1.25), "the day once more: as it was, %s" % [t.picks]); g.remove(at[0]); ok(g.res == was and g.workers == 9, "and still all of it comes back")
	# a tower that owes two picks, chosen, kept, chosen again
	g.use("archer", at[0], at[1]); t = g.towers[at[0]]; t.lvl = 3; g.pick(t.cell); ok(t.owes() == 2, "two are owed"); g.workers = 0; g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0}; g.upgrade(t, "a"); m = g.save(); g.restore(m); g.catch_up(); t = g.towers[at[0]]; ok(t.owes() == 1 and t.lvl == 3 and t.picks == ["a"], "one of two taken, kept and opened again: one is owed"); g.upgrade(t, "b"); g.upgrade(t, "b"); ok(t.owes() == 0 and t.lvl == 3 and t.picks == ["a", "b"], "then they cost again")
	t.lvl = 1; t.picks = []; t.aim_cells(g.w); rich(); g.pick(g.NOWHERE); g.pick(t.cell); await frames(2); var hue := func(k: String) -> Color: return g.hud.nexts[k].get_theme_color("font_color")
	Choices.peek(g.hud, t, "b"); ok(hue.call("range") == Choices.GREEN and hue.call("dmg") == Choices.GREEN and hue.call("wait") == Hud.GOLD and g.hud.nexts.many.text == "", "Longbow: reach and damage in green, the pause in gold, for that is the level's doing")
	Choices.peek(g.hud, t, "a"); ok(g.hud.nexts.many.text == "2" and hue.call("many") == Choices.GREEN and hue.call("dmg") == Choices.LESS and g.hud.nexts.dmg.text == "%d" % t.as_if(g.w, 2, ["a"]).dmg, "Second Archer: 2 archers in green, %s for each arrow in amber" % g.hud.nexts.dmg.text); g.restore(m); g.catch_up(); t = g.towers[at[0]]; g.upgrade(t, "b")
	# by night the night's keys, in the evening nothing is bought
	rich(); g.pick(t.cell); g.start_night(); g.pick(t.cell); g.hud.pick_now("a"); ok(t.lvl == 3 and g.hud.pick_b.is_empty(), "not after the horn"); g.restore(m); g.light_tw = null; g.catch_up(); await frames(5); ok(g.state == g.BUILD and not Choices.open(g, null), "and back to the day")
	g.state = g.BUILD
