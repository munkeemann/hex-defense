extends "res://scripts/smoke.gd"
## What the tester of 23 December found in the growing valley, so that it stays mended: --runcheck. The scene starts anew several times: `step` says how far we are.
static var step := 0
static var bad_ := 0
static var was := {}
var bot: Node
func run() -> void:
	g = get_parent(); await wait(0.25); bad = bad_; bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 5; bot._sees.clear(); step += 1
	if step == 1: for at_: String in [Run.file(), Records.file()]: load("res://scripts/keepcheck.gd").unblock(at_)          # a check that broke off may have left its full disk behind
	if "--kept" in OS.get_cmdline_user_args(): await owners_run(); return
	for a: String in OS.get_cmdline_user_args(): if step == 1 and a.begins_with("--from="): Run.forget(); step = int(a.get_slice("=", 1)) - 1; again(); return          # --from=21: only the last ones (the Thane), half a minute
	match step:
		1: Run.forget(); g.anew({"seed": 2001})
		2: await strikes(); await market(); idle_hands(); await skills(); await faces(); await words(); await night_left()
		3: await second_try()
		4: await no_third_try()
		5: await dawn_left()
		6: await title_asks()
		7: await new_one(); await mist()
		8: await drag()
		9: await clock(); might(); await gate_alarm(); await won()
		10: await won_later()
		11: await beyond()
		12: await decree()
		13: await decree_kept()
		14: await decree_none()
		15: await decree_torn()
		16: await changed()
		17: await half_written()
		18: await records()
		19: await given_up()
		20: await told(); await asked(); await load("res://scripts/keepcheck.gd").run(self); g.state = g.OVER; Run.forget(); again()
		21, 22, 23, 24: await load("res://scripts/thanecheck.gd").step(self, step - 20)
	bad_ = bad; bot.free()
	if step == 24: Run.forget(); tidy(); print("RUN CHECK failures: ", bad); get_tree().quit(mini(bad, 1))
func again(how := {}) -> void: bad_ = bad; g.anew(how)
func button(t: String) -> Button:
	if g.hud.modal(): for b: Button in g.hud.window.find_children("*", "Button", true, false): if b.text.begins_with(t): return b
	return null
## The night stands there at once, with nobody on the way yet.
func fall() -> void:
	g.start_night(); await wait(0.2); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT
func empty() -> void:
	g.queue.clear()
	for f in g.foes: f.queue_free()
	g.foes.clear()
func strikes() -> void:
	ok(g.run != null and g.state == g.BUILD, "a run begins"); var p: Array = g.way(0); await fall(); ok(g.want.distance_to(g.w.pos(p[0])) < 9.0, "at the horn the view flies to the first gate that opens"); ok(Run.kept().night == true, "and the file says that it is night")
	empty(); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); var hp: float = g.hp; var gold: int = g.res.gold
	for q in [["goblin", 1.0, "", ""], ["orc", 1.0, "", ""], ["troll", 2.0, "The Troll King", "boss"]]:
		g.spawn([0.0, q[0], 0, q[1], q[2], q[3]]); var f: Foe = g.foes[-1]; f.i = f.path.size() - 1; f.s = 0.9; f.cell = f.path[-1]; hp -= g.run.hit(q[0], q[3])
	for i in 70: g.step(0.05)
	ok(g.foes.is_empty() and g.through == 3 and is_equal_approx(g.hp, hp), "whoever reaches the gate strikes once and is gone: castle %d" % g.hp); ok(g.res.gold == gold and g.slain == 0, "without gold, and not counted as slain"); ok(g.hud.slain().ends_with("3 through"), "the banner says so: %s" % g.hud.slain())
	await walls()
	hoards()
	g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); g.hud.shout("A Troll approaches!", Color.WHITE); await wait(1.4); g.hud.shout("The Troll King has fallen!", Color.WHITE); await wait(1.5); ok(g.hud.big_sub.modulate.a > 0.95 and g.hud.big_sub.text.begins_with("The Troll King"), "one shout soon after another: the second stands as long as any, %.2f" % g.hud.big_sub.modulate.a); g.queue.clear()
	# shields and those who stand up again
	g.spawn([0.0, "orc", 0, 1.0, "", ""]); var o: Foe = g.foes[-1]; o.carry(3); var full: float = o.hp; for i in 3: o.hurt(9999.0, g)
	ok(o.hp == full and o.shield == 0, "a shield stops three hits, however strong"); o.rises = 1; o.hurt(9999.0, g); ok(not o.dead and absf(o.hp - full * 0.33) < 1.0, "a slain orc stands up once more"); o.hurt(9999.0, g); ok(o.dead, "but only once")
	# signs at the edge, and G
	for k in 3: g.spawn([0.0, "goblin", 0, 1.0, "", ""])
	g.spawn([0.0, "orc", 0, 1.0, "", ""]); var near: Foe = g.foes[-1]; near.i = near.path.size() - 6; near.cell = near.path[near.i]; near.place(g); g.want = Vector3(-500, 0, -500); g.want_zoom = 14.0; g.fly(0.01); g.aim_camera(1.0); await wait(0.4)
	ok(g.bands().size() == 2 and g.bands()[0][0] == near and g.bands()[1][1] == 3, "two groups, the nearest first"); ok(g.hud.scouts.signs.size() >= 1, "a sign at the edge for those out of sight: %d" % g.hud.scouts.signs.size()); ok(g.hud.scouts.signs.size() < 2 or g.hud.scouts.signs[0][0].distance_to(g.hud.scouts.signs[1][0]) > Scouts.R * 2.0 + 6.0, "none on top of another: %s" % [g.hud.scouts.signs.map(func(s): return s[0].round())]); await tap(KEY_G); ok(g.want.distance_to(near.position * Vector3(1, 0, 1)) < 1.5, "G flies to the group nearest to the castle"); await tap(KEY_G); ok(g.want.distance_to(g.foes[0].position * Vector3(1, 0, 1)) < 3.0, "and then to the next")
	empty(); for at in [1, 7, 12, 17]: g.spawn([0.0, "goblin", 0, 1.0, "", ""]); var f: Foe = g.foes[-1]; f.i = mini(at, f.path.size() - 2); f.cell = f.path[f.i]; f.place(g)
	var worst := INF; g.hud.scouts.bands = g.bands(); var s: Array = g.hud.scouts.signs
	for i in 40: g.cam.position = g.home_view() + Vector3(cos(i * 0.157), 0.35, sin(i * 0.157)) * 70.0; g.cam.look_at(g.cam.position * 2.0 - g.home_view() + Vector3(0, -20 + i, 0)); g.hud.scouts.look(); s = g.hud.scouts.signs; for a in s.size(): for b in a: worst = minf(worst, s[a][0].distance_to(s[b][0]))
	ok(worst > Scouts.R * 2.0 + 6.0 and worst < INF, "four groups in one direction: no two signs nearer than %d" % worst); empty(); g.hp = 100.0
	await wait(0.3); Engine.time_scale = 8.0; var t := 0.0
	while g.state != g.BUILD and t < 20.0: await wait(0.1); t += 0.1
	Engine.time_scale = 1.0; ok(g.day == 1 and g.state == g.BUILD, "day 2"); plain()
func market() -> void:
	g.res.gold = 1000; var wood: int = g.res.wood; var hands: int = g.workers; await wait(0.2); g.hud.changed(); ok(g.hud.trade_b.is_visible_in_tree() and inside(g.hud.trade_b), "the trader stands beside the castle's stores"); await tap(KEY_T); ok(g.hud.modal() and inside(g.hud.window), "T opens his window"); var l: Array = g.hud.window.find_children("*", "Button", true, false).filter(func(b): return b.text == "100 gold"); ok(l.size() == 3, "three goods for 100 gold each")
	await press(l[0]); ok(g.res.wood == wood + 30 and g.res.gold == 900 and g.workers == hands, "wood for gold, without a worker"); ok(l[0].text == "120 gold", "the next deal is dearer"); await tap(KEY_ESCAPE); ok(not g.hud.modal(), "Escape closes it")
	g.hire(); g.hire(); var m: Dictionary = g.save(); var total: int = g.worker_total(); g.restore(m); await wait(0.1); ok(g.worker_total() == total and g.deal_price() == 120, "after loading the hired hands and the trader's price are the same: %d of %d" % [g.workers, g.worker_total()])
## Who has nothing to do at the horn breaks stone until dawn.
func idle_hands() -> void:
	var was: int = g.workers; var stone := func() -> int: return g.gains().reduce(func(a, q): return a + (q[1] if q[0] == "stone" else 0), 0)
	g.hewers = 0; var bare: int = stone.call(); g.hewers = 4; ok(stone.call() == bare + 4 * Data.RUN.idle.stone, "four idle workers: %d stone more at dawn" % (stone.call() - bare)); g.workers = 3; ok(g.hud.idle_says().contains("+%d stone" % (3 * Data.RUN.idle.stone)), "the horn says so before: %s" % g.hud.idle_says().strip_edges()); g.hewers = 0; g.workers = was
## The commander's skills with real clicks: the button, the key, the portrait; what is bought, what is refused, what is kept.
func skills() -> void:
	var own: Dictionary = g.res.duplicate(); g.skills = []; g.uphold(); for k in g.res: g.res[k] = 0
	g.hud.changed(); await wait(0.1); ok(g.hud.tree_b.is_visible_in_tree() and inside(g.hud.tree_b) and not g.hud.tree_b.get_node("Glint").visible, "the skills' button stands beside the trader's; with empty stores it does not glint"); ok(not g.hud.tree_b.get_global_rect().intersects(g.hud.trade_b.get_global_rect()) and not g.hud.tree_b.get_global_rect().intersects(g.hud.rank_b.get_global_rect()), "and lies on nothing")
	g.res = {"gold": 250, "wood": 200, "stone": 100, "mana": 100}; g.hud.changed(); await wait(0.1); ok(g.hud.tree_b.get_node("Glint").visible, "with full ones it does"); var tag: Control = g.hud.tree_b.get_node("Many"); var rim: Control = g.hud.tree_b.get_node("Rim"); ok(tag.visible and tag.get_child(0).text == "3" and g.hud.tree_b.get_global_rect().encloses(tag.get_global_rect()), "its plate counts three that can be paid"); ok(rim.visible, "none was ever learnt: its rim glows"); g.res.gold = 120; g.hud.changed(); ok(tag.visible and not rim.visible, "not while the gold is needed for a tower"); g.res.gold = 250; g.hud.changed(); await click_on(g.hud.tree_b); ok(not rim.visible, "looked at: no more glow today"); ok(g.hud.modal() and g.hud.window.has_meta("skills"), "a click opens the window"); await wait(0.4); ok(inside(g.hud.window), "all of it is on the screen: %s" % g.hud.window.get_global_rect())
	var l: Array = g.hud.window.get_meta("nodes"); var tree: Array = Commanders.skills(g.commander); ok(l.size() == 12 and l.all(func(q): return inside(q) and says(q).has(q.s.name) and says(q).has(q.s.text)), "twelve skills with name and words"); ok(l.filter(func(q): return not q.b.disabled).map(func(q): return q.s.id) == [tree[0].id, tree[4].id, tree[8].id], "the first of each branch is open")
	var tight: Array = l.filter(func(q): return q.says.position.y + q.says.get_line_count() * (q.says.get_line_height() - 3) > q.prices.position.y + 4.0).map(func(q): return q.s.name); ok(tight.is_empty(), "no words on a price: %s" % [tight])
	await click_on(l[1].b); ok(g.skills.is_empty() and g.res.gold == 250, "one for later: nothing happens"); await click_on(l[0].b); var left: int = 250 - tree[0].cost.gold; ok(g.skills == [tree[0].id] and g.res.gold == left and g.hud.modal(), "a click buys %s, the window stays" % tree[0].name); ok(not l[1].b.disabled and l[0].tick.visible, "the next one opens"); await click_on(l[0].b); ok(g.res.gold == left, "nobody pays twice")
	g.res.gold = 10; for q in l: q.paint()
	await click_on(l[1].b); ok(g.skills.size() == 1 and g.res.gold == 10, "too little gold: refused"); await tap(KEY_B); ok(not g.hud.modal(), "B closes it"); await wait(0.3); await tap(KEY_B); ok(g.hud.modal() and g.hud.window.has_meta("skills"), "and opens it"); await tap(KEY_ESCAPE); ok(not g.hud.modal(), "Escape closes it"); await wait(0.3)
	await click_on(g.hud.portrait); ok(g.hud.modal() and g.hud.window.has_meta("skills"), "so does a click on his portrait"); await click_on(g.hud.window.find_children("*", "Button", true, false)[0]); ok(not g.hud.modal(), "a click on Esc closes it")
	if g.commander == "marshal":          # the words beside the castle know what he has learnt
		var says_ := func(id: String) -> String: g.hud.say(id, g.hud.hp_medal); var t := " ".join(g.hud.tip_box.find_children("*", "Label", true, false).map(func(q): return q.text)); g.hud.unsay(); return t
		g.skills = ["menders", "dawnstar"]; ok(says_.call("castle").contains("Repairs %d a dawn" % (Data.RUN.mend + 4)), "the castle's sign counts the Menders: %s" % says_.call("castle")); g.skills = [tree[0].id]
	Heavens.wyrm(g, g.way(0).slice(0, 12)); await wait(0.1); g.deeds.clear(g); await wait(0.1); ok(not g.get_children().any(func(q): return q is Heavens.Wyrm), "a day that begins again finds no dragon in the air")
	var m: Dictionary = g.save(); g.skills = []; g.restore(m); await wait(0.1); ok(g.skills == [tree[0].id], "kept with the day"); g.skills = []; g.uphold(); g.res = own; g.hud.changed(); await wait(0.2)
func faces() -> void:
	ok(g.hud.note_b.visible and g.hud.note_l.text != "" and inside(g.hud.note_b) and not g.hud.says.visible, "the night in one line stands under the faces: %s" % g.hud.note_l.text); await click_on(g.hud.note_b); await wait(0.3); ok(g.hud.says.visible and g.hud.says_box.get_child_count() >= 1 and inside(g.hud.says), "a click opens the rest: %s" % g.hud.tonight_says()); await click_on(g.hud.note_b); await wait(0.3); ok(not g.hud.says.visible, "a second one closes it"); var d: int = g.day; g.day = 5; g.run.past = ["horde", "column", "waves", "hunt", "trickle"]; g.run.weather(); g.hud.day_begins(false); await wait(0.1)
	ok(g.hud.faces.has("boss"), "the Troll King has a face of his own"); await g.hud.say("boss", g.hud.tonight); ok(g.hud.tip_box.find_children("*", "Label", true, false).any(func(l): return l.text == "The Troll King") and g.hud.tip_box.find_children("*", "Label", true, false).any(func(l): return l.text == str(roundi(520.0 * g.tough() * 2.0))), "with his name and his real health"); g.hud.unsay()
	var seen := {}; for n in range(7, 12): var p: Dictionary = g.run.plan(n); seen[p.twist] = true; ok(p.twist_say != "", "night %d: %s. %s" % [n, p.say, p.twist_say])
	ok(seen.size() == 5, "five late nights, five different things to answer"); var one: Dictionary = g.count(8); var two: Dictionary = g.count(8, g.w.land.spawn.size() + 1); var sum := func(c: Dictionary) -> int: return c.values().reduce(func(a, b): return a + b, 0)
	ok(sum.call(two) > sum.call(one) * 1.05, "one gate more: %d enemies instead of %d" % [sum.call(two), sum.call(one)]); ok(Run.more_words(1, 2) == "+33% enemies every night" and Run.more_words(0, 1) == "", "and the card says it")
	var less := []; var firsts := {}; var twos := {}; var threes := {}; var me: int = g.run.seed_; var old: Array = g.run.past.duplicate(); var few := 999; var lots := 0
	for sd in 40:
		g.run.seed_ = 3000 + sd; g.run._plans.clear(); g.run.past = []
		for n in range(1, 13): var p: Dictionary = g.run.plan(n); g.run.past.append(p.mood); if n == 3: threes[p.mood] = threes.get(p.mood, 0) + 1
		firsts[g.run.past[0] + " " + g.run.past[1]] = true; twos["/".join(g.run.past.slice(2, 5))] = true
		for n in range(7, 12): var c: int = sum.call(g.count(n - 1)); few = mini(few, c); lots = maxi(lots, c)
		for n in range(3, 13): var a: int = sum.call(g.count(n - 1, 1)); var b: int = sum.call(g.count(n - 1, 2)); var c: int = sum.call(g.count(n - 1, 3)); if b <= a or c < b: less.append([sd, n, a, b, c, g.run.plan(n, 1).mood, g.run.plan(n, 2).mood])
	g.run.seed_ = me; g.run.past = old; g.run._plans.clear(); ok(firsts.size() >= 8 and twos.size() >= 20 and threes.values().max() <= 20, "forty seeds: %d openings, %d ways through nights 3 to 5, no kind of third night more than %d times" % [firsts.size(), twos.size(), threes.values().max()]); ok(few < 65 and lots > 95, "late nights of %d to %d enemies" % [few, lots])
	ok(less.is_empty(), "one gate more brings more enemies on every night of every seed: %s" % [less.slice(0, 6)])
	var own: int = g.run.seed_; while range(7, 12).all(func(n): return g.run.twist_of(n) != "fog"): g.run.seed_ += 1; g.run._plans.clear()
	for n in range(7, 12): if g.run.plan(n).twist == "fog": g.day = n - 1; g.run.weather(); ok(Tower.fog == 1 and Commanders.towers().all(func(id): return Tower.reach_of(id) == maxi(mini(1, Data.TOWERS[id].range), Data.TOWERS[id].range - int(not Data.TOWERS[id].kind in Tower.CLOSE and not Data.TOWERS[id].has("sees")))), "in fog all who shoot reach one hexagon less, but never less than one, already by day")
	g.run.seed_ = own; g.day = d; g.run.past = ["horde"]; g.run._plans.clear(); g.run.weather(); g.hud.day_begins(false); ok(Tower.fog == 0, "and the fog lifts")
	# the lanterns along the road (lanterns.gd): on the road's own hexagons, far enough apart, never under or beside something built
	g.regrow(); await wait(0.2); var L: Lanterns = g.growth.lamps; var road := {}; for p: Array in g.board.road: for v: Vector2i in p: road[v] = true
	var at_ := func() -> bool: return L.feet.keys().all(func(v): return road.has(v) and not g.w.occ.has(v) and not g.w.occ.has(Hex.next(v, L.feet[v])))
	ok(L.feet.size() >= 3 and L.feet.size() == L.spots.size() and at_.call(), "%d lanterns along %d hexagons of road, each with its light" % [L.feet.size(), road.size()])
	ok(L.feet.keys().all(func(v): return L.feet.keys().all(func(u): return u == v or Hex.dist(u, v) >= Lanterns.EVERY)), "no two nearer than %d hexagons" % Lanterns.EVERY)
	var was_: Dictionary = L.feet; var fine := true          # every one of them once: something is built where it leans, then on its own hexagon
	for v: Vector2i in was_: for u: Vector2i in [Hex.next(v, was_[v]), v]: g.w.occ[u] = u; L.lay(); fine = fine and at_.call() and L.feet.size() == L.spots.size(); g.w.occ.erase(u)
	L.lay(); ok(fine and L.feet == was_, "where something is built it makes way, and comes back afterwards")
	await torches()
	var blink := Glow.flash(Vector3.ZERO, Color.WHITE, 3.0, 1.0, 0.3); g.light.glow.paint(g.cam.global_position, g.look, 0.1); var there := blink in Glow._all; g.light.glow.paint(g.cam.global_position, g.look, 5.0); ok(there and not blink in Glow._all, "a flash dies, also in one very long frame")
## The torches on all that is built (torches.gd): places enough on every model, at its walls and not in them, and lights that come and go with the building and the night.
func torches() -> void:
	var few := []; var off := []; var many := 0; var parts := func(n: Node3D) -> PackedVector3Array:
		var o := PackedVector3Array(); for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): if m.is_visible_in_tree(): o.append_array(Transform3D(Basis.from_scale(n.scale)) * Tower.rest_of(m, n) * m.mesh.get_faces())
		return o
	var ids := Data.TOWERS.keys().map(func(k): return [k, "towers", Data.size(k)]) + Data.WORK_IDS.map(func(k): return [k, "terrain", 1]) + Commanders.ORDER.map(func(c): return ["castle_" + c, "towers", 7])
	for q: Array in ids:
		var grows: bool = Sconces.AT.has(q[0] + "_1")
		for l in ([1, 2, 3, 4] if grows else [1]):
			var own: String = "%s_%d" % [q[0], l] if grows else q[0]; if not Sconces.AT.has(own): few.append(own); continue
			for turn in 6: if Torches.pick(q[0], turn * PI / 3.0, q[2], 4).size() < mini(q[2], 2): few.append([own, turn]); break          # (the steps of the terrace move when it strikes: it has two and no more; a round urn on a single hexagon has room for one)
			var n: Node3D = Models.make(q[1], q[0]); add_child(n); if grows: Castle.dress(n, l)
			if Data.TOWERS.has(q[0]): Tower.swell(n, q[0])
			else: n.scale = Tower.drawn(q[0])
			var solid := TriangleMesh.new(); solid.create_from_faces(parts.call(n)); n.free()
			for k: String in ["W", "G"]: for p: Array in Sconces.AT[own][k]:
				var at := Torches.stand(q[0], p, k == "W"); var out_ := Vector3(p[3], 0, p[4]); many += 1
				if k == "G" and at.y < 0.02: continue          # beside the stones, on the ground
				var from_: Vector3 = at + (out_ * 0.35 if k == "W" else Vector3(0, 0.25, 0)); var to_: Vector3 = at - (out_ * 0.15 if k == "W" else Vector3(0, 0.25, 0)); var hit := solid.intersect_segment(from_, to_); var off_ := Vector3(0.011, 0.013, 0.007)
				if hit.is_empty(): hit = solid.intersect_segment(from_ + off_, to_ + off_)          # a ray right through the seam of two faces slips between them
				if hit.is_empty() or (hit.position as Vector3).distance_to(at) > 0.07: off.append([own, k, at, hit.get("position")])
	ok(few.is_empty(), "torches: %d buildings have places enough, however they are turned %s" % [ids.size(), few]); ok(off.is_empty(), "%d places: none floats, none sticks in a wall %s" % [many, [off.size(), off.slice(0, 6)]])
	var T_: Torches = g.light.torches; var hour: float = g.light.n; T_.tend(); T_.tend()          # (twice: whoever still grows gets none)
	var count := func() -> int: return T_.got.values().reduce(func(a, x): return a + x[1].size(), 0)
	var spots := func() -> int: return Glow._all.filter(func(s): return not s.gone).size()
	var before := [count.call(), spots.call(), T_.fires.multimesh.instance_count]
	ok(T_.got.size() == g.towers.size() + g.works.size() + 1 and before[0] == before[2] and before[0] > 0, "%d buildings carry %d torches" % [T_.got.size(), before[0]])
	var free: Array = g.w.h.keys().filter(func(v): return g.why_not("archer", v) == ""); g.workers = maxi(g.workers, 1); for r in Data.RES: g.res[r] += 500
	g.use("archer", free[0], 0); await until(func(): return g.towers.has(free[0]) and g.towers[free[0]].visible and g.towers[free[0]].scale.is_equal_approx(Vector3.ONE)); T_.tend(); T_.tend(); var with_: int = count.call()
	var old: Tower = g.towers[free[0]]; var was := old.lvl; var high := []
	for l in range(1, 9): old.lvl = l; T_.tend(); high.append(T_.got.get(old.get_instance_id(), [0, []])[1].size())
	old.lvl = was; T_.tend(); ok(high.min() > 0 and high.slice(3).all(func(x): return x == high[3]) and count.call() == with_, "torches at every level a tower can reach, also past the fourth: %s" % [high])
	g.remove(free[0]); await wait(0.1); T_.tend(); ok(with_ == before[0] + Torches.MANY[1] and count.call() == before[0] and spots.call() == before[1] and T_.fires.multimesh.instance_count == before[0], "a new tower gets its torch, a razed one takes its light with it (%d, %d, %d; spots %d, %d)" % [before[0], with_, count.call(), before[1], spots.call()])
	g.set_night(1.0); T_._process(0.0); var burn: bool = T_.fires.visible; g.set_night(0.0); T_._process(0.0); ok(burn and not T_.fires.visible, "they burn by night and not by day"); g.set_night(hour)
func words() -> void:
	var d: int = g.day; g.day = 8; ok(g.hud.still_to_come(false).ends_with("New land after night 10"), "day 9: %s" % g.hud.still_to_come(false)); g.day = 10; ok(g.hud.still_to_come(false).ends_with("No more new land\nThe Lich King: night 12"), "day 11: %s" % g.hud.still_to_come(false)); g.day = d
func night_left() -> void:
	await tap(KEY_ESCAPE); ok(button("Save and leave") != null, "by day: Save and leave"); await tap(KEY_ESCAPE); g.hp = 55.0; await fall(); g.hp = 3.0; await tap(KEY_ESCAPE); ok(button("Leave (night restarts)") != null and button("Quit (night restarts)") != null and g.hud.front.fits(), "by night the menu says what leaving means"); again({"load": true})
func second_try() -> void:
	ok(g.run.decrees.size() == 1 and g.run.asked.is_empty(), "its decree holds, and none is asked for again"); ok(g.state == g.BUILD and g.day == 1 and g.hp == 55.0, "the day before the night comes back, castle %d" % g.hp); ok(g.hud.big_sub.text.contains("Last retry"), "with the words: %s" % g.hud.big_sub.text); ok(Run.kept().second == true and Run.kept().night == false, "and the file knows that it is used"); await fall(); again({"load": true})
func no_third_try() -> void:
	ok(g.state in [g.DUSK, g.NIGHT] and g.day == 1, "the next time the night begins at once, without a build round"); await wait(0.6); ok(g.hud.big_sub.text.begins_with("Night restarted"), "and says why: %s" % g.hud.big_sub.text); ok(Run.kept().night == true, "still night in the file")
	g.light_tw.kill(); g.set_night(1.0); g.state = g.NIGHT; empty(); g.hp = 60.0; var res: Dictionary = g.res.duplicate(); g.step(0.05); ok(g.state == g.DAWN and g.day == 2, "the night is held"); var k: Dictionary = Run.kept(); ok(k.now.day == 2 and not k.night and k.land == true and k.now.hp == 64.0, "the new morning is kept before the signs rise, castle %d" % k.now.hp); ok(k.now.res.gold > res.gold and g.res.gold == res.gold, "with its gold: %d and %d" % [res.gold, k.now.res.gold]); was = k.now.res.duplicate(); again({"load": true})
func dawn_left() -> void:
	ok(g.day == 2 and g.state == g.LAND, "whoever leaves at dawn comes back to the new morning and its new land"); ok(g.res == was, "the income is not given twice: %s" % g.res); again()
func title_asks() -> void:
	ok(g.state == g.TITLE and g.hud.main_b.text == "Continue" and Hud.Front.small(g.hud.main_b).ends_with("A Growing Valley, day 3"), "the first line goes on with the kept run: %s" % Hud.Front.small(g.hud.main_b)); ok(g.hud.front.fits(), "the title fits"); g.hud.front.show_page("levels"); await wait(0.2); ok(g.hud.front.fits(), "the three valleys fit"); ok(button("The First Valley") != null and g.hud.root.get_global_rect().encloses(button("The First Valley").get_global_rect()), "the first valley is still there"); var b := button("A Growing Valley"); await press(b); await wait(0.2)
	ok(is_instance_valid(b) and Hud.Front.small(b) == "Give up day 3?" and not Run.kept().is_empty() and Run.kept().now.day == 2, "one click on the growing valley only asks"); ok(g.hud.root.get_global_rect().encloses(b.get_global_rect()), "and the question fits"); bad_ = bad; b.pressed.emit()
func new_one() -> void: ok(g.run != null and g.day == 0 and Run.kept().now.day == 0, "the second click begins a new valley")
func until(f: Callable, secs := 30.0) -> bool:
	var t := Time.get_ticks_msec(); while not f.call() and Time.get_ticks_msec() - t < secs * 1000: await get_tree().process_frame
	return f.call()
## It is day and all of the morning is on the screen: that takes a frame for every card (Game.later), on a busy computer a while.
func laid() -> void: await until(func(): return g.state == g.BUILD and g.soon.is_empty()); await wait(0.3)
func morning(n: int) -> void: g.day = n; g.collect(); g.morning_land()
## Esc in a morning with new land: before the cards are there, and while they lie on the table.
func mist() -> void:
	await wait(0.4); morning(2); await get_tree().process_frame; ok(g.growth.waiting and g.state == g.LAND, "the scouts look into the mist"); await tap(KEY_ESCAPE); ok(g.hud.modal() and button("Keep choosing") != null and Engine.time_scale < 0.01, "Esc opens the menu meanwhile")
	ok(await until(func(): return not g.growth.cards.is_empty()), "the cards are ready behind it"); await wait(0.4); ok(g.growth.choice == null and g.hud.modal(), "and they wait there"); await tap(KEY_ESCAPE); ok(not g.hud.modal() and Engine.time_scale == 1.0, "Esc closes it, and time runs again")
	ok(await until(func(): return g.growth.choice != null and not g.growth.choice.busy), "now the choice opens"); var c: Choose = g.growth.choice; await tap(KEY_ESCAPE); ok(g.hud.modal() and button("Keep choosing") != null and button("Save and leave") != null and button("Save and quit") != null and g.hud.front.fits() and not c.around, "Esc over the three cards opens the menu too"); await wait(0.2)
	await tap(KEY_2); ok(c.pick < 0, "the cards do not listen behind it"); await tap(KEY_ESCAPE); ok(not g.hud.modal() and g.growth.choice == c and Engine.time_scale == 1.0, "and closes it"); await tap(KEY_2); ok(c.pick == 1, "2 takes the second card"); await tap(KEY_ESCAPE); ok(c.pick < 0 and not g.hud.modal(), "Esc puts it back"); await tap(KEY_ESCAPE); await press(button("Keep choosing")); ok(not g.hud.modal() and c.pick < 0, "a click on Keep choosing does the same"); await tap(KEY_1); await until(func(): return not c.busy and c.fresh == [null, null, null]); var three: Array = c.cards.map(func(x): return x.card); c.add_it()
	ok(await until(func(): return g.growth.choice == null, 40.0) and g.state == g.BUILD and g.run.added() == 1 and Engine.time_scale == 1.0, "and the day begins as always"); var seen: Array = Array(g.run.grow.shown); ok(three.size() == 3 and seen == three and Run.kept().grow.shown == three and Array(Grow.from(g.run.grow.save()).shown) == three, "the land remembers what lay there, also in the kept run: %s" % [seen]); await tap(KEY_ESCAPE); ok(g.hud.modal() and button("Keep playing") != null, "with the menu it had"); bad_ = bad; g.anew({"seed": 2002})
## The right mouse button is down when the choice opens and is let go there.
func drag() -> void:
	await wait(0.4); await wheel()
	await wait(0.4); right_hand(true); await wait(0.1); ok(g.dragging, "the right button moves the view"); morning(2); await until(func(): return g.growth.choice != null and not g.growth.choice.busy); right_hand(false); await wait(0.1); var c: Choose = g.growth.choice; c.choose(0); await until(func(): return not c.busy and c.fresh == [null, null, null]); c.add_it(); await until(func(): return g.growth.choice == null, 40.0)
	await wait(1.0); var at: Vector3 = g.want; var e := InputEventMouseMotion.new(); e.position = Vector2(700, 400); e.relative = Vector2(120, 60); Input.parse_input_event(e); await wait(0.2); ok(not g.dragging and g.want.distance_to(at) < 0.1, "let go during the choice, it is let go afterwards"); ok(g.hover != g.NOWHERE, "and the mouse finds the ground: %s" % g.hover); bad_ = bad; g.anew({"seed": 2003})
func right_hand(down: bool) -> void: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_RIGHT; e.pressed = down; e.button_mask = MOUSE_BUTTON_MASK_RIGHT if down else 0; e.position = Vector2(760, 420); Input.parse_input_event(e)
## The clock belongs to the player: the speed of one night is the speed of the next, and days, dusk and dawn run as always.
func runs(x: float) -> bool: return is_equal_approx(Engine.time_scale, x) and is_equal_approx(g.pace_now(), x)
func clock() -> void:
	await wait(0.4); ok(g.speed == 1.0 and runs(1.0) and g.state == g.BUILD, "the first day, time runs as it does"); await tap(KEY_SPACE); ok(g.state == g.DUSK and runs(1.0), "dusk: 1x")
	await until(func(): return g.state == g.NIGHT, 6.0); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); await tap(KEY_TAB); await tap(KEY_TAB); ok(g.speed == 3.0 and runs(3.0) and g.hud.speed_num.text == "3×", "Tab, Tab: 3x")
	await tap(KEY_ESCAPE); ok(g.hud.modal() and runs(0.0001), "Esc stops the world"); await tap(KEY_ESCAPE); ok(runs(3.0), "and lets it go on at 3x")
	await tap(KEY_1); await tap(KEY_2); ok(g.tool == "" and runs(3.0), "1 and 2 take nothing into the hand")
	empty(); g.step(0.05); ok(g.state == g.DAWN and runs(1.0), "dawn: 1x"); await until(func(): return g.state == g.BUILD, 20.0); await wait(0.2); ok(g.state == g.BUILD and runs(1.0) and g.speed == 3.0, "the next day: 1x, and the speed is remembered"); plain()
	await tap(KEY_SPACE); ok(g.state == g.DUSK and runs(1.0) and g.hud.speed_num.text == "3×", "dusk again: 1x, the button says what will come"); await until(func(): return g.state == g.NIGHT, 6.0); await wait(2.0); ok(g.state == g.NIGHT and g.speed == 3.0 and runs(3.0) and g.began_at == 3.0, "two seconds into the second night: 3x without a press")
	g.speed = 2.0; g.keep_view("user://pace_test.cfg"); g.speed = 1.0; g.recall_view("user://pace_test.cfg"); ok(g.speed == 2.0, "and the next game knows it too"); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://pace_test.cfg")); g.speed = 3.0; g.pace()
## The angel's and the wyrm's blow grows with them.
func might() -> void: var d: int = g.day; g.day = 0; var first: float = g.might(); g.day = 8; ok(is_equal_approx(first, 90.0) and g.might() > 1.5 * first, "night 1: %d, night 9: %d" % [first, g.might()]); g.day = d
## A king who is slain leaves his hoard, one who comes through does not.
func hoards() -> void:
	empty(); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); var hp: float = g.hp; var many: int = g.slain; var past: int = g.through
	for q in [["troll", "The Troll King", 120, 60], ["lich", "The Lich King", 200, 100]]:
		var stone: int = g.res.stone; var mana: int = g.res.mana; g.spawn([0.0, q[0], 0, 2.0, q[1], "boss"]); var f: Foe = g.foes[-1]; f.i = f.path.size() / 2; f.cell = f.path[f.i]; f.place(g); f.hurt(1e9, g)
		ok(g.res.stone == stone + q[2] and g.res.mana == mana + q[3], "%s falls: %d stone and %d mana more" % [q[1], g.res.stone - stone, g.res.mana - mana]); ok(Data.hoard_says(q[1]) == "Hoard: %d stone, %d mana" % [q[2], q[3]], "and his tip had promised it: %s" % Data.hoard_says(q[1]))
		stone = g.res.stone; mana = g.res.mana; g.spawn([0.0, q[0], 0, 2.0, q[1], "boss"]); f = g.foes[-1]; f.i = f.path.size() - 1; f.s = 0.9; f.cell = f.path[-1]; var had: int = g.through
		for i in 70: g.step(0.05)
		ok(g.through == had + 1 and g.res.stone == stone and g.res.mana == mana, "%s comes through: nothing" % q[1])
	var stone_: int = g.res.stone; g.spawn([0.0, "troll", 0, 2.0, "The Troll King", "boss"]); g.state = g.OVER; g.foes[-1].hurt(1e9, g); g.state = g.NIGHT; ok(g.res.stone == stone_, "an arrow fells the king when the castle is lost already: no hoard, and no cheer over the end card")
	g.spawn([0.0, "troll", 0, 1.0, "", ""]); g.foes[-1].hurt(1e9, g); ok(g.res.stone == stone_, "a plain troll has no hoard"); g.hp = hp; g.slain = many; g.through = past; empty()
## The night slows down before a leak that costs something, and for nothing else.
func riders(hp := 0.0) -> void:
	for i in 6: g.spawn([0.0, "wolf_rider", 0, 1.0, "", ""]); var f: Foe = g.foes[-1]; f.i = f.path.size() - 5; f.s = 0.1 * i; f.cell = f.path[f.i]; f.place(g); if hp > 0.0: f.hp = hp
	for i in 6: await get_tree().process_frame          # (it looks at them in every fourth frame)
func gone() -> void:
	for f: Foe in g.foes.duplicate(): f.shield = 0; f.rises = 0; f.hurt(99999.0, g)
	await get_tree().process_frame; await get_tree().process_frame
func gate_alarm() -> void:
	empty(); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); g.hp = 100.0; g.speed = 3.0; g.pace(); await get_tree().process_frame; ok(g.alarms == 0 and runs(3.0), "nobody near: 3x")
	await riders(1.0); ok(g.alarm.is_empty() and runs(3.0), "six near the gate whom the castle's bowmen will stop: no alarm"); await gone()
	await riders(); ok(g.alarm.size() == 6 and runs(1.0) and g.speed == 3.0, "six wolf riders whom nobody stops: 1x at once"); ok(g.hud.speed_num.text == "1×" and g.hud.speed_arrows.all(func(a): return a.texture == Nine.pic("fast")) and g.hud.big_sub.text == "At the gate!", "the button says 1x, its arrows still 3x, and a shout says why")
	await tap(KEY_ESCAPE); ok(g.hud.modal() and runs(0.0001), "the menu stops an alarm too"); await tap(KEY_ESCAPE); ok(g.alarm.size() == 6 and runs(1.0), "and it is still on afterwards")
	await gone(); ok(g.alarm.is_empty() and runs(3.0) and g.hud.speed_num.text == "3×", "they are dead: 3x again")
	await riders(); ok(runs(1.0) and g.alarms == 2, "a second group: once more"); await gone(); await riders(); ok(runs(3.0) and g.alarms == 2, "a third one: no alarm"); await gone()
	g.alarms = 0; await riders(); ok(runs(1.0), "an alarm"); await tap(KEY_TAB); ok(g.speed == 3.0 and runs(3.0) and g.hud.speed_num.text == "3×", "one press of the speed button ends it, and the speed stays"); await gone(); await riders(); ok(runs(3.0) and g.alarms == 1, "and none follows this night"); await gone()
	g.calm = false; g.alarms = 0; g.speed = 1.0; g.pace(); await riders(); ok(g.alarms == 0 and runs(1.0), "at 1x there is nothing to slow"); await tap(KEY_TAB); await wait(0.1); ok(g.speed == 2.0 and runs(2.0), "who speeds up while they stand there is obeyed"); await gone(); empty(); g.speed = 1.0; g.pace(); g.state = g.BUILD
func won() -> void:
	await wait(0.4); g.day = 11; g.begin_day(); g.start_night(); await wait(0.2); g.light_tw.kill(); empty(); g.state = g.NIGHT; g.hp = 61.0; g.dawn(); ok(g.state == g.OVER and Run.kept().get("won", false), "won, and the valley is kept at once"); again()
func won_later() -> void:
	ok(g.state == g.TITLE and g.hud.main_b.text == "Continue" and Hud.Front.small(g.hud.main_b).ends_with("won, without end"), "whoever closed the end card can still go on: %s" % Hud.Front.small(g.hud.main_b)); ok(g.hud.root.get_global_rect().encloses(g.hud.main_b.get_global_rect()), "and the words fit"); again({"load": true})
func beyond() -> void: await wait(0.4); ok(g.run.endless and g.day == 12 and g.state == g.LAND, "it goes on with day 13 and new land, castle %d" % g.hp); again({"seed": 4})
# ---- the decrees (24 December)
## One that changes no reach and brings nothing at dawn: for tests about something else.
func plain() -> void:
	if g.run.asked.is_empty(): return
	var id: String = g.run.asked.filter(func(k): return not Data.DECREES[k].has("range") and not Data.DECREES[k].has("gains"))[0]
	if g.hud.modal() and g.hud.window == g.hud.decree_w: g.hud.decreed(id)
	else: g.run.enact(id)
func says(box: Node) -> Array: return box.find_children("*", "Label", true, false).map(func(l): return l.text)
## The three decrees in the window; below them lies the button for three others (tools/choice.sh).
func three_() -> Array: return g.hud.window.find_children("*", "Button", true, false).filter(func(b): return b != g.hud.others_b)
## The second morning of seed 4: the window comes by itself once the words of the morning have faded, nothing closes it but a pick, and what is picked can be seen.
func decree() -> void:
	await wait(0.4); ok(g.run.asked.is_empty() and not g.hud.asks, "none on the first day"); for id in ["mangonel", "archer"]: var x: Array = bot.offer("good", [id]); g.put_tower(id, x[1], true, x[2])
	ok(await until(func(): return g.hud.big.modulate.a < 0.01 and g.hud.band_age > 2.5, 6.0), "the first day is told"); g.day = 1; g.begin_day()
	var three: Array = g.run.asked.duplicate(); ok(three.size() == 3 and three == g.run.dealt(1), "day 2: three lie there: %s" % [three]); ok(not g.hud.modal(), "first the morning is told"); var t := Time.get_ticks_msec(); ok(await until(func(): return g.hud.modal(), 6.0) and g.hud.window == g.hud.decree_w and g.hud.band.modulate.a < 0.05, "then the window opens by itself, after %.1f s" % ((Time.get_ticks_msec() - t) / 1000.0))
	var w_: Array = says(g.hud.window); var l: Array = three_(); ok(l.size() == 3 and inside(g.hud.window) and "A decree" in w_ and "Pick one. Permanent." in w_ and three.all(func(k): return Data.DECREES[k].name in w_ and Data.DECREES[k].text in w_), "each with its name and one line: %s" % [w_])
	for b: Button in l: for q: Label in b.find_children("*", "Label", true, false): ok(q.position.x + q.size.x < b.size.x - 30, "%s fits on its button: %.0f of %.0f" % [q.text, q.position.x + q.size.x, b.size.x])
	var tight := []; var all: Array = Data.DECREES.keys()
	for i in range(0, all.size(), 3):          # the others too, three by three
		g.run.asked = all.slice(i, i + 3); g.hud.decree(); await wait(0.05); if not inside(g.hud.window): tight.append("the window")
		for b: Button in three_(): for q: Label in b.find_children("*", "Label", true, false): if q.position.x + q.size.x > b.size.x - 45 or q.position.y + q.size.y > b.size.y - 20: tight.append(q.text)
	ok(tight.is_empty(), "every decree there is fits with air to its right: %s" % [tight]); g.run.asked = three.duplicate(); g.hud.decree(); l = three_()
	l[0].pressed.emit(); ok(g.run.decrees.is_empty() and g.hud.modal(), "a click that was meant for the land picks nothing"); await tap(KEY_ENTER); await tap(KEY_SPACE); ok(g.run.decrees.is_empty() and g.hud.window == g.hud.decree_w and g.state == g.BUILD, "nor do Enter and Space")
	await tap(KEY_ESCAPE); ok(button("Keep playing") != null, "Esc: the pause menu"); await tap(KEY_ESCAPE); await wait(0.2); ok(g.hud.modal() and g.hud.window == g.hud.decree_w and g.run.asked == three, "after it the same three"); await tap(KEY_ESCAPE); bad_ = bad; g.anew({"load": true})
func decree_kept() -> void:
	await wait(0.4); ok(g.day == 1 and g.run.asked == g.run.dealt(1) and g.run.decrees.is_empty() and g.run.asked.size() == 3, "left and taken up again: the same three, %s" % [g.run.asked]); g.start_night(); ok(g.state == g.BUILD and g.hud.modal() and g.hud.window == g.hud.decree_w, "whoever sounds the horn at once is asked first"); await wait(0.8)
	ok("siege" in g.run.asked and "high" in g.run.asked, "among them the two that are tried here"); var m: Tower = g.towers.values().filter(func(t): return t.id == "mangonel")[0]; var a: Tower = g.towers.values().filter(func(t): return t.id == "archer")[0]; var one: Array = numbers(a); g.pick(m.cell)
	await press(three_()[g.run.asked.find("siege")]); await wait(0.2); ok(not g.hud.modal() and g.run.decrees == ["siege"] and g.run.asked.is_empty(), "a click picks it, and the window is gone"); ok(numbers(m) == [m.d.dmg, m.d.range, m.d.cd * 0.85, m.d.splash + 0.5] and numbers(a) == one, "the mangonel throws faster and wider, the archers are as they were: %s" % [numbers(m)])
	ok("Siege Masters: wider splash, 15% faster" in says(g.hud.info_box), "its panel says so"); for k in Data.RES: g.res[k] = 900
	g.hud.changed(); var name_of := func(id: String) -> Color: return g.hud.cards[id].label.get_theme_color("font_color")
	await wait(0.2); ok(name_of.call("mangonel") == Hud.GOLD and name_of.call("archer") == Hud.PALE, "its card wears its name in gold"); g.hold("mangonel"); await wait(0.2); g.hold(""); await wait(0.2); ok(name_of.call("mangonel") == Hud.GOLD, "also after it was in the hand"); await g.hud.say("mangonel"); ok("wider splash" in says(g.hud.tip_box) and "%.1f s" % (m.d.cd * 0.85) in says(g.hud.tip_box), "and its help counts it: %s" % [says(g.hud.tip_box)])
	ok(g.hud.seals.is_visible_in_tree() and g.hud.seals.get_child_count() == 1 and inside(g.hud.seals.get_child(0)) and not g.hud.seals.get_child(0).get_global_rect().intersects(g.hud.portrait.get_global_rect()), "a medal beside the marshal"); await g.hud.say("decree_siege", g.hud.seals.get_child(0)); ok("Siege Masters" in says(g.hud.tip_box) and Data.DECREES.siege.text in says(g.hud.tip_box), "that says what it is"); g.hud.unsay(); g.pick(g.NOWHERE)
	ok(Run.kept().decrees == ["siege"] and Run.kept().decided == 1, "kept at once"); g.start_night(); ok(g.state == g.DUSK, "now the horn sounds"); bad_ = bad; g.anew({"load": true})
## Each decree by itself: the numbers it names change by what it says, and no other.
func numbers(t: Tower) -> Array: return [t.dmg(), t.base_range(), t.wait(), t.splash() if t.d.has("splash") else 0.0]
func anywhere(id: String) -> void:
	for v: Vector2i in g.w.h: for i in 6: var on := Hex.stand(Data.shape(id), v, i); if not on.any(func(u): return not g.w.h.has(u) or g.w.occ.has(u)) and g.w.misfits(id, on).is_empty(): g.put_tower(id, v, true, i); return
## Two hundred runs of one commander, played by somebody who picks the first, the second or the third card. Whoever has nine cards that never run out never sees one twice.
func decks(who: String) -> void:
	var many := {}; var short := 0; var dead := {}; var twice := 0; var again_ := 0; var his: Array = Data.DECREES.keys().filter(func(k): return Run.suits(k, who)); var last: int = Data.DECREE_DAYS[-1]
	for sd in 200:
		var r := Run.new(); r.g = g; r.seed_ = sd; r.commander = who; var u := {}; var was_: int = g.day
		for day in Data.DECREE_DAYS:
			g.day = day - 1; r.deal(); short += int(r.asked.size() != 3); again_ += int(r.asked.any(func(k): return k in r.decrees)); for k in r.asked: twice += int(u.has(k)); u[k] = true; many[k] = many.get(k, 0) + 1; if not k in his: dead[k] = true
			if r.asked: r.decrees.append(r.asked[sd % r.asked.size()])
		g.day = was_
	var own: Array = his.filter(func(k): return Data.DECREES[k].get("until", 99) >= last); var name_: String = Commanders.ALL[who].name
	ok(short == 0 and again_ == 0, "%s, two hundred runs: three cards on every one of these mornings, none he has already (short %d, again %d)" % [name_, short, again_]); ok(dead.is_empty(), "every one speaks of something he can build: %s" % [dead.keys()])
	ok(many.size() == his.size() and (twice == 0 or own.size() < 9), "all his %d come, %d twice in a run: %s" % [his.size(), twice, many])
func decree_none() -> void:
	await wait(0.4); ok(g.run.decrees == ["siege"] and g.run.asked.is_empty() and Tower.laws.size() == 1, "after a night that was left it still holds"); ok(range(13).filter(func(n): return g.run.dealt(n).size() == 3) == [1, 5, 9] and range(13).all(func(n): return n in [1, 5, 9] or g.run.dealt(n).is_empty()), "three to pick from on the mornings of day 2, 6 and 10, on no other")
	g.run.decrees = ["crown"]; g.run.deal(); ok(g.run.asked.is_empty(), "another version of the game deals other cards: who has picked today is not asked twice"); g.run.decrees = [g.run.dealt(5)[0]]; g.day = 5; g.run.deal(); ok(g.run.asked.size() == 3 and not g.run.decrees[0] in g.run.asked and g.run.dealt(5).slice(1).all(func(k): return k in g.run.asked), "and what he has already is not laid before him again, the others are, and one moves up: %s" % [g.run.asked]); g.day = 1; g.run.asked = []; g.run.decrees = ["siege"]
	var idle := Data.DECREES.keys(); for who: String in Commanders.ALL: decks(who); idle = idle.filter(func(k): return not Run.suits(k, who))
	ok(idle.is_empty(), "every decree is of use to somebody: %s" % [idle])
	for v in g.towers.keys(): g.remove(v); g.towers.erase(v)
	g.state = g.BUILD; g.rank = 4; g.workers = 99; for k in Data.RES: g.res[k] = 99999
	var all_: Array = Commanders.towers().duplicate(); for who: String in Commanders.ORDER: for id: String in Commanders.ALL[who].towers: if not id in all_: all_.append(id)          # those of the others beside them, for their decrees
	all_.sort_custom(func(a, b): return Data.size(a) > Data.size(b)); var halves := [[], []]; for i in all_.size(): halves[i % 2].append(all_[i])          # with five commanders one valley is too small for all of them: half of them, and after those the other half
	if "frost" in halves[0]: halves.reverse()          # she is still needed when the last half stands
	var tried := 0; var stood := []; var high := 0
	for half: Array in halves:
		for v in g.towers.keys(): g.remove(v); g.towers.erase(v)
		g.run.decrees = []; g.run.uphold(); for id: String in half: anywhere(id)          # the widest first, while there is room
		for v: Vector2i in g.w.h: if g.works.is_empty() and g.why_not("mine", v) == "": g.put_work("mine", v, true)
		ok(g.towers.size() == half.size() and g.works.size() == 1, "one of each stands there, and a mine: %d of %d" % [g.towers.size(), half.size()])
		var before := {}; var count := func() -> void: before.clear(); for t: Tower in g.towers.values(): before[t] = numbers(t) + [t.slow() if t.d.has("slow") else 0.0, Tower.reach_of(t.id), g.up_cost(t).get("stone", 0), t.many(), t.health()] + t.d.get("own", {}).keys().map(func(k): return Deed.number(t, k, t.law)); before[null] = g.dawn_gift()
		count.call(); var bare: Dictionary = before.duplicate(true); stood.append_array(g.towers.values().map(func(t): return t.id)); high += g.towers.values().filter(func(t): return g.w.h[t.cell] >= 3).size()
		for id: String in Data.DECREES:
			var d: Dictionary = Data.DECREES[id]; g.run.decrees = [id]; g.run.uphold(); count.call(); var wrong := []; tried += 1
			for t: Tower in g.towers.values():
				var on: bool = t.id in d.get("who", []) or g.w.h[t.cell] >= d.get("high", 99); var b: Array = bare[t]; var shoots: int = int(not t.d.kind in Tower.CLOSE)
				var want := [b[0] * (d.get("dmg", 1.0) if on else 1.0), b[1] + (d.get("range", 0) * shoots if on else 0), b[2] * (d.get("wait", 1.0) if on else 1.0), b[3] + (d.get("splash", 0.0) if on else 0.0), b[4] - (d.get("colder", 0.0) if on else 0.0), b[5] + (d.get("range", 0) * shoots if on else 0), int(b[6] * d.get("up_stone", 1.0) / 5.0) * 5, b[7] + (d.get("many", 0) if on else 0), b[8] * (d.get("hp", 1.0) if on else 1.0)]
				var own_: Array = t.d.get("own", {}).keys(); for i in own_.size(): want.append((b[9 + i] + (d.get("own", {}).get(own_[i], 0.0) if on else 0.0)) * (d.get("times", {}).get(own_[i], 1.0) if on else 1.0))
				for i in want.size(): if not is_equal_approx(float(before[t][i]), float(want[i])): wrong.append([t.id, i, before[t][i], want[i]])
			if d.has("own") or d.has("times"): var known: Array = d.who.map(func(k): return Data.TOWERS[k].get("own", {}).keys()).reduce(func(a, k): return a + k, []); for k: String in d.get("own", {}).keys() + d.get("times", {}).keys(): if not k in known: wrong.append("nobody has the number " + k)
			for k in Data.RES + ["silver"]: if before[null].get(k, 0) != bare[null].get(k, 0) + d.get("gains", {}).get(k, 0): wrong.append([k, before[null].get(k, 0)])
			ok(wrong.is_empty(), "%s: %s, and nothing else %s" % [d.name, d.text, wrong])
	ok(stood.size() == all_.size() and all_.all(func(k): return k in stood), "both halves together: every one of the %d towers has stood" % all_.size())
	var f: Foe; g.run.decrees = ["winter"]; g.run.uphold(); g.spawn([0.0, "goblin", 0, 1.0, "", ""]); f = g.foes[-1]; f.take_cold(g.towers.values().filter(func(t): return t.id == "frost")[0].slow(), 1.0); ok(is_equal_approx(f.chill, 0.55), "whom the frost holds in a deep winter walks at %d%% of his pace" % roundi(f.chill * 100)); empty()
	ok(high > 0, "and %d towers of %d stood high enough for High Ground" % [high, stood.size()])
	# a frost tower near the ice reaches one further, and the hand has to say so before it is built: a place from where only that one more reaches their road
	var shore := []; var roads_: Dictionary = g.their_road(); for u: Vector2i in g.w.h: for i in 6:
		if shore or g.why_not("frost", u, i) != "": continue
		var n := []; for far in [0, 1]: n.append(Tower.cells_for(g.w, "frost", Hex.stand(Data.shape("frost"), u, i), i, Tower.reach_of("frost") + far).keys().filter(func(v): return roads_.has(v)).size())
		if n[0] == 0 and n[1] > 0: shore = [u, i, n[1]]
	var bowl := Grow.Piece.new(); bowl.card = "Glacier Bowl"; bowl.land = Land.new(); bowl.land.ice.append(shore[0]); var says_ := []; g.hold("frost"); g.side = shore[1]
	for near_ice in [false, true]:
		if near_ice: g.run.pieces.append(bowl)
		g.hover = shore[0]; g.refresh_marks(); says_.append([g.hits, "Near the ice" in g.hud.line()[0]])
	ok(says_ == [[0, false], [shore[2], true]], "a Frost Crystal in the hand near the ice: %s, it would hit %d" % [says_, shore[2]]); g.run.pieces.erase(bowl); g.hold("")
	g.run.decrees = []; g.run.decided = -1; g.run.second = true; g.day = 9; g.run.keep(g.save(), false, true); g.state = g.OVER; again({"load": true})
## A run from before the decrees that was left twice in the night of day 10: that night begins again at once, only the pick comes first.
func decree_torn() -> void:
	await wait(0.6); ok(g.day == 9 and g.state == g.BUILD and g.hud.modal() and g.hud.window == g.hud.decree_w, "left in the night of day 10 for the second time, without a decree: first he picks"); await wait(0.8); await press(g.hud.window.find_children("*", "Button", true, false)[1]); ok(g.run.decrees.size() == 1 and g.state == g.DUSK and Run.kept().night, "and the night begins again: %s" % [g.run.decrees]); await until(func(): return g.hud.big.text == "Night 10", 3.0); ok(g.hud.big_sub.text == "Night restarted", g.hud.big_sub.text); g.state = g.OVER; again({"seed": 2004})
# ---- what a kept run must live through (24 December)
func label(t: String) -> Label:
	for l: Label in g.hud.window.find_children("*", "Label", true, false): if l.text.begins_with(t): return l
	return null
func tidy() -> void: if Records.file().begins_with("user://records_"): DirAccess.remove_absolute(ProjectSettings.globalize_path(Records.file()))
## (level 2 and 3 of a run from before the choices are 3 and 4 now)
func built(m: Dictionary) -> Array: return m.towers.map(func(t): return [t[0], t[1], t[2] if t.size() > 8 or t[2] < 2 else t[2] + 1, t[5]]) + m.works.map(func(k): return [k[0], k[1]])
## A run whose towers are no longer what they were: one is gone from the data, one stands where another does, one lies outside the land.
func changed() -> void:
	await wait(0.4); for k in Data.RES: g.res[k] = 9000
	g.rank = 4; g.workers = 40; bot.build("good"); g.workers = 9; g.upgrade(g.towers.values()[0]); g.finish_orders(); g.catch_up()
	var m: Dictionary = g.save(); g.restore(m); await wait(0.3); ok(built(g.save()) == built(m) and g.res == m.res, "a run that nobody has changed comes back as it was: %d towers, %d works" % [m.towers.size(), m.works.size()])
	var n: Dictionary = m.duplicate(true); var a: Array = n.towers[0]; a[0] = "gone"; var twin: Array = n.towers[1].duplicate(true); twin[4] = {"gold": 111}; n.towers.append(twin); var far: Array = twin.duplicate(true); far[1] = Vector2i(400, 400); far[4] = {"wood": 77}; n.towers.append(far); n.towers.append(["archer", m.works[0][1], 1, 0, {"mana": 9}, 0, 1, 0.0]); n.works.append(["gone", Vector2i(400, 401), 0, {"stone": 5}])
	g.restore(n); ok(g.towers.size() == m.towers.size() - 1 and g.works.size() == m.works.size() and not g.towers.has(a[1]), "a tower the game no longer knows is not built, nor one on another's ground or a workplace, nor one outside the land"); ok(g.tower_at(twin[1]).id == twin[0] and g.tower_at(twin[1]).spent == m.towers[1][4], "of two on one hexagon the first stays")
	ok(g.res.gold == m.res.gold + a[4].gold + 111 and g.res.wood == m.res.wood + a[4].get("wood", 0) + 77 and g.res.stone == m.res.stone + a[4].get("stone", 0) + 5 and g.res.mana == m.res.mana + a[4].get("mana", 0) + 9, "all that was paid for them is back: %s, upgrades too" % a[4]); await until(func(): return g.hud.big_sub.text.begins_with("5 towers"), 9.0); ok(g.hud.big_sub.text == "5 towers outdated. Refunded." and g.hud.big.text == "Day 1", "and it is said: %s, %s" % [g.hud.big.text, g.hud.big_sub.text])
	n = m.duplicate(true); n.towers[0][0] = "gone"; g.run.second = true; g.run.keep(n, false, true); g.state = g.OVER; again({"load": true})
## The computer went down while the run was written: the file is cut in half, what was written beside it is whole.
func half_written() -> void:
	await until(func(): return g.hud.big_sub.text.begins_with("1 tower"), 9.0); ok(g.state == g.BUILD and g.hud.big_sub.text == "1 tower outdated. Refunded.", "left in a night, taken up from the title: he gets the day to build another one, though his second try is used, and it is said: %s" % g.hud.big_sub.text); var f := Run.file(); ok(FileAccess.file_exists(f) and not FileAccess.file_exists(f + ".tmp"), "after a good write nothing is left beside the file")
	g.res.gold = 4321; var t := Time.get_ticks_usec(); g.run.keep(g.save()); t = Time.get_ticks_usec() - t; ok(t < 30000, "to keep a run takes %.1f ms" % (t / 1000.0)); var whole: PackedByteArray = FileAccess.get_file_as_bytes(f); var put := func(to: String, b: PackedByteArray): var o := FileAccess.open(to, FileAccess.WRITE); o.store_buffer(b); o.close()
	var gold := func() -> int: return Run.kept().get("now", {}).get("res", {}).get("gold", 0)
	put.call(f + ".tmp", whole); put.call(f, whole.slice(0, whole.size() / 2)); ok(gold.call() == 4321, "a file cut in half: the run is taken from what lay beside it"); ok(FileAccess.get_file_as_bytes(f) == whole and not FileAccess.file_exists(f + ".tmp"), "and that is the file from now on")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(f)); put.call(f + ".tmp", whole); ok(gold.call() == 4321, "or if there is none at all"); put.call(f + ".tmp", whole.slice(0, whole.size() / 2)); ok(gold.call() == 4321, "cut short beside a whole one: the whole one counts")
	g.res.gold = 5432; g.run.keep(g.save()); DirAccess.rename_absolute(ProjectSettings.globalize_path(f), ProjectSettings.globalize_path(f + ".tmp")); put.call(f, whole); ok(gold.call() == 5432, "two whole ones: the later one counts"); g.res.gold = 4321
	put.call(f, whole.slice(0, whole.size() / 2)); put.call(f + ".tmp", whole.slice(0, 40)); ok(Run.kept().is_empty(), "both cut: there is no run, and nothing breaks"); g.run.keep(g.save()); ok(Run.kept().now.res.gold == 4321 and not FileAccess.file_exists(f + ".tmp"), "the next morning writes a whole one again")
	put.call(f + ".tmp", whole); Run.forget(); ok(Run.kept().is_empty(), "a run that is given up does not come back"); g.state = g.OVER; bad_ = bad; g.anew()
## What outlives the runs, on two of them that nobody has played; then the title and the end card with it.
func records() -> void:
	await wait(0.3); tidy(); ok(Records.file().begins_with("user://records_"), "the records of a test lie in a file of its own"); ok(Records.words() == "" and Records.best() == 0, "nothing was played yet: no word of it")
	for n in 4: Records.held(11, n)
	Records.held(11, 3); Records.ended(11, 3, false); var o := Records.read(); ok([o.begun, o.won, o.best, o.last, Records.fell] == [1, 0, 3, [[11, 3, false]], true], "a first run of three nights: a record"); ok(Records.words() == "Best 3 nights", Records.words())
	Records.held(12, 0); Records.held(12, 1); Records.ended(12, 1, false); o = Records.read(); ok([o.begun, o.won, o.best, o.last, Records.fell] == [2, 0, 3, [[11, 3, false], [12, 1, false]], false], "a second one of one night: none")
	Records.held(12, 0); Records.ended(12, 3, false); ok(Records.read().begun == 3 and not Records.fell, "the same valley again is another run, and as many nights are no new record")
	Records.held(13, 11); Records.ended(13, 12, true); o = Records.read(); ok(o.won == 1 and Records.fell and Records.words() == "Won 1   Best 12 nights", Records.words()); Records.held(13, 12, true); Records.held(13, 14, true); Records.ended(13, 14, false, true); o = Records.read(); ok([o.begun, o.won, o.best, o.last[-1], Records.fell] == [4, 1, 14, [13, 14, true], true], "won, and on without end: still the same run, and won only once")
	for i in 12: Records.held(100 + i, 1)
	o = Records.read(); ok(o.last.size() == 10 and o.last[-1][0] == 111 and o.begun == 16, "the last ten runs are kept"); ok(not FileAccess.file_exists(Records.file() + ".tmp"), "and nothing beside the file")
	g.run = Run.new(); g.run.g = g; g.run.grow = Grow.new(5); g.run.seed_ = 5; tidy(); g.run.keep({"day": 9, "res": {}}); g.run = null; tidy(); o = Records.read(); ok([o.begun, o.best, o.open] == [1, 9, true], "without a file it begins with the nights of the kept run: %s" % Records.words()); Records.held(6, 0); ok(Records.read().best == 9 and Records.read().begun == 2, "and they stay when a new valley takes its place"); Run.forget(); g.hud.title(); await wait(0.1)
	var l := label("Best 9 nights"); ok(l != null and inside(l), "the title says it"); again({"seed": 2005})
func given_up() -> void:
	await wait(0.4); ok(Records.read().begun == 3, "a new valley is counted when it begins"); g.day = 2; g.run.keep(g.save()); ok(Records.read().last[-1] == [2005, 2, false] and Records.read().open, "and every morning of it"); g.finish(false); await until(func(): return g.hud.modal(), 5.0); ok(label("Best: 9 nights") != null and label("New record") == null and g.hud.front.fits(), "the end card says what the best is")
	g.hud.close(); g.run.endless = true; Records.held(2005, 11, true); g.day = 11; g.finish(false); await until(func(): return g.hud.modal(), 5.0); ok(label("New record: 11 nights") != null and inside(g.hud.window), "and when it falls"); g.hud.close(); g.state = g.BUILD; g.day = 1; Records.held(7, 0); g.run.seed_ = 7; var b := Button.new(); g.add_child(b); g.hud.give_up(b); ok(Records.read().open, "one click on giving up only asks"); g.leaving = true; g.hud.give_up(b); ok(Records.read().last[-1] == [7, 1, false] and not Records.read().open, "a run that is given up is over"); g.leaving = false; again({"seed": 333410})
## A night in a valley where nothing was built, and what the morning says of it: on the ribbon, under the faces, with G. Then one that nobody survived, and what is left of it after loading.
func new_ones() -> Array: return g.hud.faces.keys().filter(func(k): return g.hud.faces[k].l.get_parent().find_child("New", true, false) != null)
func lines() -> Array: return g.hud.says_box.find_children("*", "Label", true, false).map(func(l): return l.text).filter(func(t): return t.length() > 3)
func told() -> void:
	await wait(0.4); ok(g.hud.big_sub.text == "Build before nightfall" or g.day > 0, "day 1: %s" % g.hud.big_sub.text); ok(g.night_says() == "" and lines().size() <= 2, "the first day knows of no night: %s" % [lines()]); ok(new_ones() == g.hud.faces.keys(), "and all who come are new: %s" % [new_ones()])
	var met: Dictionary = g.count(); await fall(); var t := 0
	while g.state == g.NIGHT and t < 9000: g.step(0.05); t += 1
	var sum: int = g.leaks.values().reduce(func(a, b): return a + b, 0); var lost: int = 100 - ceili(g.held_with); ok(g.state == g.DAWN and g.through > 0 and sum == g.through, "a night without a tower: %d came through, %d are counted: %s" % [g.through, sum, g.leaks]); ok(g.night_says().begins_with("Castle -%d: " % lost) and g.night_lost == lost, g.night_says())
	ok(g.hud.big.text == "Night 1 held" and g.hud.big_sub.text == "%d slain, %d through, castle %d" % [g.slain, g.through, 100 - lost] and g.hud.big_low.text == g.night_says(), "at dawn: %s / %s / %s" % [g.hud.big.text, g.hud.big_sub.text, g.hud.big_low.text]); ok(g.leak_at == g.w.land.spawn[0], "and the gate is known")
	await laid(); ok(lines()[-1] == g.last_says() and g.last_says().begins_with("Last night -%d: " % lost) and g.hud.says_box.get_child_count() <= 3 and inside(g.hud.says), "all day under the faces: %s" % [lines()]); ok(g.hud.big_low.text == "", "the day's own words have no third line"); ok(new_ones().all(func(k): return not met.has(k)), "new are only those who were not there: %s after %s" % [new_ones(), met.keys()])
	g.stats.met = ["goblin"]; g.hud.foes_panel(); ok(not "goblin" in new_ones() and new_ones().size() == g.hud.faces.keys().filter(func(k): return k != "goblin" and Data.FOES.has(k)).size(), "a gold tag over every other: %s" % [new_ones()])
	plain(); g.day = 2; await fall(); empty(); var rings := func() -> int: return g.fx.rings
	var goblins := func(n: int) -> void: for i in n: g.spawn([0.0, "goblin", 0, 1.0, "", ""])
	goblins.call(2); var old: int = rings.call(); g.foes[0].hurt(99999.0, g); ok(rings.call() == old, "one falls, another still walks: no ring"); g.foes[0].hurt(99999.0, g); ok(rings.call() == old + 1 and g.foes.is_empty(), "the last one of the night falls in a ring of gold"); g.step(0.05); ok(g.state == g.DAWN and g.night_says() == "Nobody through" and g.hud.big_sub.text == "2 slain, nobody through" and g.hud.big_low.text == "", "a night with nobody through: %s / %s" % [g.hud.big_sub.text, g.night_says()]); await laid(); ok(lines()[-1] == "Last night: nobody through", "and all day long: %s" % [lines()])
	g.restore(g.save()); await laid(); ok(g.night_says() == "" and g.leaks.is_empty() and not "Last night: nobody through" in lines(), "after loading there is no last night: %s" % [lines()])
	var told_ := []; g.through = 2; for n in [2, 1]: g.deeds.spared = n; g.hud.held(); told_.append(g.hud.big_sub.text.get_slice(", ", 1))
	g.through = 0; g.deeds.spared = 0; ok(told_ == ["nobody through", "1 through"], "two at the gate, the shield of light takes both, then only one: %s" % [told_])
	# a run from before the game counted whom it had met: its earlier nights say so, or on the second morning old acquaintances would wear the tag
	var kept_: Dictionary = g.save(); kept_.stats.erase("met"); g.restore(kept_); await wait(0.7); var came := {}; for i in g.day: came.merge(g.count(i))
	ok(g.day == 3 and g.stats.met.size() == came.size() and came.keys().all(func(k): return k in g.stats.met) and new_ones() == g.hud.faces.keys().filter(func(k): return Data.FOES.has(k) and not came.has(k)), "an old run knows whom it has met: %s, new: %s" % [g.stats.met, new_ones()])
	for i in 5: if g.gates.size() < 2: g.state = g.LAND; g.day += 2; var forks: Array = Array(g.run.grow.offers()).filter(func(k): return not Grow.CARDS[k].fork.is_empty()); var c: Array = [forks[0]] + g.run.grow.places(forks[0])[0] if forks else bot.land_for("good"); g.take_land(c[0], c[1], c[2], c[3])
	g.forget_night(true); g.leakers = {"orc": ["Orc", 2], "goblin": ["Goblin", 1], "boss": ["The Troll King", 25], "lich": ["Lich", 12]}; g.leaks = {"0/goblin": 7, "1/orc": 5, "1/lich": 2, "1/boss": 1}; g.night_lost = 66.0; g.count_night(); ok(g.night_says() == "Castle -66: The Troll King, 2 Liches, 5 Orcs", g.night_says())
	var at := func(i: int) -> bool: var c := Hex.centre(g.w.land.spawn[i]); return g.want.distance_to(Vector3(c.x, 0, c.y + 3.0)) < 0.1
	plain(); g.flown_on = -1; await tap(KEY_G); ok(g.gates.size() > 1 and at.call(1), "%d gates: G flies to the one that let the most through" % g.gates.size()); await tap(KEY_G); ok(not at.call(1), "and then on to the others")
## An order is refused for want of stores alone: the trader says what he asks for exactly that.
func asked() -> void:
	g.fly_to(g.home_view()); g.deals = 0; g.res = {"gold": 1000, "wood": 0, "stone": 0, "mana": 0}; for i in 3: g.trade("stone")
	ok(g.res.gold == 640 and g.res.stone == 90, "three deals, 100 + 120 + 140 gold, 90 stone"); for k in Data.RES: g.res[k] = 9000
	var h: Hud = g.hud; g.rank = 4; g.workers = 9; var home: Vector2i = g.w.land.castle; var near: Array = g.w.h.keys(); near.sort_custom(func(a, b): return Hex.dist(a, home) < Hex.dist(b, home)); for v: Vector2i in near: if g.why_not("mangonel", v) == "": g.use("mangonel", v); break
	g.finish_orders(); g.catch_up(); var m: Tower = g.towers.values()[-1]; m.lvl = 3; m.picks = ["a", "b"]; g.forget_night(true); m.dealt += 1240; g.count_night(); var c: Dictionary = g.up_cost(m); g.pick(m.cell); await wait(0.1); ok(h.info_box.find_children("*", "Label", true, false).any(func(l): return l.text == "Last night") and h.info_box.find_children("*", "Label", true, false).any(func(l): return l.text == "1240"), "the tower's panel says what it dealt last night")
	g.deals = 0; g.res = {"gold": 300 + c.gold, "wood": 900, "stone": c.stone - 45, "mana": 900}; h.changed(); await tap(KEY_U); ok(m.lvl == 3 and h.hint.text == "You need 45 more stone. T: 220 gold" and h.offered(), "an upgrade is refused: %s" % h.hint.text)
	await tap(KEY_T); ok(not h.modal() and g.deals == 2 and g.res.gold == 80 + c.gold and g.res.stone == c.stone + 15 and m.lvl == 3, "T buys the two deals and nothing else"); await tap(KEY_U); ok(m.lvl == 3, "U alone picks nothing"); await tap(KEY_2); ok(m.lvl == 4 and m.picks == ["a", "b", "b"] and g.res.gold == 80, "and the order goes through"); await tap(KEY_T); ok(h.modal(), "T without an offer opens his window"); await tap(KEY_ESCAPE)
	m.lvl = 3; m.picks = ["a", "b"]; g.deals = 0; g.res = {"gold": 219 + c.gold, "wood": 900, "stone": c.stone - 45, "mana": 900}; h.changed(); await tap(KEY_U); ok(h.hint.text == "You need 45 more stone." and not h.offered(), "one gold too few: only the refusal"); g.res.gold = 900; h.changed(); g.pick(g.NOWHERE); g.pick(m.cell); await wait(0.5); await click_on(h.pick_b.a); ok(m.lvl == 3 and h.offered(), "a click on a sleeping card is answered too: %s" % h.hint.text)
	await press(h.trade_b); ok(h.modal(), "his button opens his window all the same"); await tap(KEY_ESCAPE); await wait(0.1); ok(h.nudge_t <= 0.0 and not h.hint.text.begins_with("You need"), "and when he is gone the refusal does not come back: %s" % h.hint.text)
	g.pick(g.NOWHERE); g.res = {"gold": 900, "wood": 0, "stone": 0, "mana": 0}; h.changed(); h.take("mangonel"); await wait(0.1); ok(h.offered() and h.hint_bg.visible, "the offer stands there"); h.say("farm"); await wait(0.1); ok(not h.offered(), "the help of another card lies over it: then T is no price any more"); h.unsay()
	h.take("mangonel"); ok(h.hint.text.replace("\n", " ") == "You need 30 more wood and 10 more stone. T: 220 gold", h.hint.text); g.workers = 0; h.changed(); h.take("mangonel"); ok(not h.offered() and h.hint.text.begins_with("No workers left"), "without a worker he offers nothing")
	g.workers = 5; g.deals = 0; g.res = {"gold": 900, "wood": 900, "stone": 900, "mana": 0}; var bare: Array = near.filter(func(v): return g.why_not("archer", v) == "" and g.footing("archer", v) > 0)
	if bare: g.hold("archer"); g.hover = bare[0]; g.res.stone = 0; g.refresh_marks(); ok(g.why.begins_with("You need"), "bare rock wants stone for the footing: %s" % g.why); g.use("archer", bare[0]); ok(h.offered() and h.hint.text.contains("T: 100 gold"), "refused there with an offer: %s" % h.hint.text); h.buy_offer(); ok(g.tool == "archer" and g.why == "" and g.use("archer", bare[0]), "after T the tower is still in the hand and can stand there"); g.hold("")
	else: ok(false, "no bare rock in this valley")
	g.workers = 2; g.res = {"gold": 200, "wood": 60, "stone": 60, "mana": 30}; h.changed(); await wait(0.1); ok(h.tagged() and h.horn_free.text == "2" and inside(h.horn_idle), "two hands and 200 gold left: the horn says so")
	var low_: float = h.horn_idle.position.y; Gamepad.on = true; h.new_signs(); ok(h.horn_idle.position.y < low_ - 20.0 and inside(h.horn_idle), "a pad takes over: the tag makes room for Y and hold"); Gamepad.on = false; h.new_signs(); ok(h.horn_idle.position.y == low_, "and comes back")
	g.workers = 0; h.changed(); ok(not h.tagged(), "without a hand it does not"); g.workers = 2; g.res.gold = 0; h.changed(); ok(not h.tagged(), "nor without gold")
	h.nudge_t = 0.0; g.stats.erase("dug"); h.bare_t = 5.95; await wait(0.3); ok(h.hint.text == "F: raise land for more reach", "six seconds with empty hands: %s" % h.hint.text); h.dig_t = 0.0; h.bare_t = 5.95; await wait(0.3); ok(not h.hint.text.begins_with("F: raise"), "but only once in a run")
func click_on(b: Control) -> void: await mouse(b.get_global_rect().get_center()); await get_tree().process_frame
## The run the owner is playing (a copy of it): it opens, nothing is lost of it, and its next night can be played. tools/runtest.sh kept
func owners_run() -> void:
	if step == 1:
		was = Run.kept(); ok(not was.is_empty(), "the kept run can still be read%s" % (", but its land follows older rules" if Run.older else "")); if was: bad_ = bad; bot.free(); g.anew({"load": true}); return
	else:
		await wait(0.6); var m: Dictionary = was.now; var n: Dictionary = g.save(); var on: bool = was.get("won", false); ok(g.run != null and g.day == m.day + int(on), "it opens on day %d" % (g.day + 1)); ok(built(n) == built(m), "%d towers and %d works, all as they were: %s" % [n.towers.size(), n.works.size(), built(m).filter(func(q): return not q in built(n))]); ok(g.res.keys().all(func(k): return g.res[k] >= m.res.get(k, 0)) and g.hp >= m.hp if on else g.res.keys().all(func(k): return g.res[k] == m.res.get(k, 0)) and g.hp == m.hp, "stores and castle too: %s, %d" % [g.res, g.hp])
		if g.state == g.LAND: await until(func(): return g.growth.choice != null and not g.growth.choice.busy); var c: Choose = g.growth.choice; c.choose(0); await until(func(): return not c.busy and c.fresh == [null, null, null]); c.add_it(); await until(func(): return g.growth.choice == null, 40.0)
		var old: Array = m.towers.filter(func(t): return t.size() < 9 and t[2] > 1); ok(old.all(func(t): return g.towers[t[1]].lvl == t[2] + 1 and g.towers[t[1]].picks == [] and g.towers[t[1]].owes() == t[2]), "%d towers of level 2 and 3 from before the choices are 3 and 4 now, with picks for nothing" % old.size())
		if g.run.calls:          # somebody offers an alliance: he is taken, and his house is put down
			ok(await until(func(): return g.hud.modal(), 8.0) and g.hud.window.has_meta("alliance"), "day %d: three offer an alliance: %s" % [g.day + 1, g.run.calls.map(func(x): return x.who)]); Alliance.picked(g.hud, 0); await wait(0.2)
		if Alliance.homeless(g) != "": var id := Alliance.seat(Alliance.homeless(g)); var at := Alliance.place_for(g, id); ok(at.is_empty() or Alliance.place(g, id, at[0], at[1]), "his house stands: %s" % [at]); g.hold("")
		if not was.has("decrees"): ok(g.run.decrees.is_empty(), "a run from before the decrees has none")
		if g.day + 1 in Data.DECREE_DAYS and not was.get("decrees", []).any(func(k): return k in g.run.dealt(g.day)): ok(g.run.asked.size() == 3 and await until(func(): return g.hud.modal(), 8.0) and g.hud.window == g.hud.decree_w, "day %d: it is asked for one: %s" % [g.day + 1, g.run.asked]); g.hud.decreed(g.run.asked[0]); ok(g.run.decrees.size() == was.get("decrees", []).size() + 1 and not g.hud.modal(), "and it holds: %s" % [g.run.decrees])
		if old and g.state == g.BUILD and not g.hud.modal(): var t: Tower = g.towers[old[0][1]]; var purse: Dictionary = g.res.duplicate(); g.pick(t.cell); await wait(0.5); ok(g.hud.pick_b.size() == 2 and g.hud.info_box.find_children("*", "Label", true, false).any(func(l): return l.text == "Free"), "its panel says Free"); g.hud.pick_now("b"); ok(t.picks == ["b"] and g.res == purse and t.lvl == old[0][2] + 1, "and so it is"); g.pick(g.NOWHERE)
		var d: int = g.day; var came: Array = g.stats.get("met", []).duplicate(); g.hp = 1e6; if g.state == g.BUILD: g.start_night()
		came.append_array(g.count().keys())          # who really came: those the run has written down, and tonight's. Worked out again, an early night is another one if a gate has opened since
		await until(func(): return g.state == g.NIGHT); Engine.time_scale = 8.0; var t := Time.get_ticks_msec(); await until(func(): return g.state != g.NIGHT, 150.0); Engine.time_scale = 1.0; ok(g.day == d + 1 or g.state == g.OVER, "night %d is played to dawn in %d s: %s" % [d + 1, (Time.get_ticks_msec() - t) / 1000, g.hud.slain()])
		if g.state != g.OVER: await until(func(): return g.state in [g.BUILD, g.LAND], 20.0); ok(Run.kept().now.day == d + 1, "and the morning after it is kept")
		var seen := {}; for k in came: seen[k] = true
		if not m.stats.has("met"): for i in g.day: seen.merge(g.count(i))          # a run from before that was written down
		ok(g.state == g.OVER or not seen.keys().any(func(k): return g.is_new(k)), "nobody of the nights before is called new: %s have come, tonight %s" % [seen.keys(), g.count().keys()])
		await wait(0.5)
	ok(Records.file() == "" and Records.words() == "", "a game with words behind it knows nothing of the player's records"); bot.free(); Run.forget(); print("RUN CHECK failures: ", bad); get_tree().quit(mini(bad, 1))
