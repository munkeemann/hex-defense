extends "res://scripts/runshow.gd"
## tools/long.sh save: the long run through the real game and the real disk: kept on day 23 with two allies and eight pieces of land, left by day and by night, a king of each kind with his trick, the pages of the skills, and the end of night 50 with its records. The scene starts anew; `step` says how far we are.
static var step := 0
static var bad := 0
static var was := {}
func ok(what: bool, say: String) -> void: print("ok   " if what else "FAIL ", say); bad += int(not what)
func run() -> void:
	g = get_parent(); bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear(); step += 1
	for i in 20: await get_tree().process_frame
	if "--bar" in OS.get_cmdline_user_args(): await bars(); return
	match step:
		1: await begins()
		2: by_day()
		3: await by_night()
## tools/long.sh bar: after every ally all towers of all tiers have their card, at once, left by day and taken up again, and left in the night (24 December: all but the open tier were gone until the next morning).
static var joined := 0          ## so many have joined
static var part_ := 0
func bars() -> void:
	if not g.run: Run.forget(); step = 0; g.anew({"seed": int(arg("seed", "2")), "level": Long.LEVEL}); return
	if part_ == 0:
		if joined == Long.RULES.allies.size(): ok(joined == 4 and g.run.allies.size() == 4, "four mini bosses, four allies: all have joined"); Run.forget(); print("LONG failures: ", bad); get_tree().quit(mini(bad, 1)); return
		var due: int = Long.RULES.allies[joined]; skip(due + 1);
		if g.run.calls.is_empty(): ok(joined >= Commanders.led().size() - 1, "night %d: nobody is left to call after %d allies" % [due, joined]); Run.forget(); print("LONG failures: ", bad); get_tree().quit(mini(bad, 1)); return
		g.hud.show_tier(1); shows("day %d, before the ally" % (g.day + 1)); Alliance.open(g.hud); await frames(3); Alliance.picked(g.hud, 0); joined += 1; await until(func(): return g.soon.is_empty()); shows("%s has joined" % g.run.allies[-1].who); bot.ally_pick("good"); part_ = 1; ok(g.put_aside(), "left by day"); g.anew({"load": true, "level": Long.LEVEL}); return
	await until(func(): return g.soon.is_empty())
	if part_ == 1: shows("taken up again by day"); into_night(); for i in 40: g.step(0.05)
	if part_ == 1: part_ = 2; g.anew({"load": true, "level": Long.LEVEL}); return
	shows("taken up again after the night was left"); part_ = 0; await bars()
func shows(when: String) -> void:
	var gone := []; var hid := []; var many := 0; var was_: int = g.hud.tier
	for n in range(1, 5):
		for id: String in Hud.tower_ids(n): many += 1; if not g.hud.cards.has(id): gone.append(id)
		for p_ in g.hud.pages(n).size(): g.hud.show_tier(n, p_); for id: String in g.hud.page_ids(): if not g.hud.cards.has(id) or not g.hud.cards[id].b.visible: hid.append(id)
	g.hud.show_tier(was_); ok(gone.is_empty() and hid.is_empty() and many == Commanders.towers().size(), "%s: %d towers have their card, missing %s, not shown %s" % [when, many, gone, hid])
func now() -> Dictionary: return {"day": g.day, "groups": g.groups().duplicate(true), "muster": g.run.muster(g.day + 1).duplicate(true), "towers": g.towers.values().map(func(t): return [t.id, t.cell, t.side, t.lvl, t.picks]), "allies": g.run.allies.duplicate(true), "decrees": g.run.decrees.duplicate(), "skills": g.skills.duplicate(), "res": g.res.duplicate(), "hosts": g.run.hosts.duplicate(), "numbers": [g.run.numbers, Tower.sums, Tower.swing, g.towers.values().map(func(t): return [snappedf(t.dmg(), 0.01), snappedf(t.wait(), 0.001)])], "first": g.run.R.first, "land": g.run.grow.names, "hexes": g.w.h.size(), "said": Long.still(g.run, g.day, false)}
func same(when: String) -> void:
	var n := now(); var off := was.keys().filter(func(k): return n[k] != was[k]); ok(off.is_empty(), "%s: day %d, %d towers, allies %s, %d decrees, %d hexagons: all as it was %s" % [when, n.day + 1, n.towers.size(), n.allies.map(func(a): return a.who), n.decrees.size(), n.hexes, off.map(func(k): return "%s: %s, was %s" % [k, n[k], was[k]])])
func begins() -> void:
	if not g.run: Run.forget(); step = 0; g.anew({"seed": int(arg("seed", "2")), "level": Long.LEVEL}); return
	ok(g.run.long and Run.level == Long.LEVEL and g.nights() == 50 and g.hud.pips.size() == 10, "the long run: %d nights, ten pips" % g.nights())
	await day(23, false); was = now(); ok(g.run.allies.size() == 2 and g.day == 22, "day 23 with %d allies" % g.run.allies.size()); print("     ", was.said.replace("\n", " | "))
	SkillTree.open(g.hud); var seen := []; for i in 4: await frames(2); seen.append(g.hud.window.get_meta("page")); ok(g.hud.window.size.x <= g.hud.root.size.x and g.hud.window.size.y <= g.hud.root.size.y, "page %d fits: %s of %s" % [seen[-1], g.hud.window.size, g.hud.root.size]); SkillTree.turn(g.hud)
	ok(seen == [0, 1, 2, 0], "Tab goes from his own skills to the first ally, to the second and back: %s" % [seen]); g.hud.close()
	ok(g.put_aside() and Run.kept().now.day == 22, "left by day: %d bytes on the disk" % FileAccess.get_file_as_bytes(Run.file()).size()); ok(Run.kept_of("").is_empty() or not Run.kept_of("").get("kind", "") == Long.LEVEL, "the other valley knows nothing of it"); g.anew({"load": true, "level": Long.LEVEL})
func by_day() -> void:
	ok(g.state == g.BUILD and g.run.long, "taken up again by day"); same("by day"); into_night(); for i in 200: g.step(0.05)
	ok(Run.kept().night, "the file says that it is night"); g.anew({"load": true, "level": Long.LEVEL})
## Every further strong tower of one kind costs Data.AGAIN of its price more (0: nothing), a small one never.
func dearer() -> void:
	var first: int = Data.TOWERS.spire.cost.gold; var small: int = g.cost_of("archer").gold; var had: int = g.towers.values().filter(func(t): return t.id == "spire").size(); var asks := []
	for i in 3:
		asks.append(g.cost_of("spire").gold); g.rank = 4; g.workers = 99; for r in Data.RES + ["silver"]: g.res[r] = 99999
		for v: Vector2i in g.w.h: if g.why_not("spire", v, 0) == "" and g.use("spire", v, 0): break
	var have: int = g.towers.values().filter(func(t): return t.id == "spire").size() - had
	ok(have >= 2 and asks == range(asks.size()).map(func(i): return first + (had + i) * roundi(first * Data.AGAIN)) and g.cost_of("archer").gold == small, "spires at %s gold, %d built, an archer still %d" % [asks, have, small])
func into_night() -> void:
	g.start_night(); if g.light_tw: g.light_tw.kill()
	g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.castle_cd = 1e9
func by_night() -> void:
	ok(g.state == g.BUILD and g.foes.is_empty(), "left in the night: the day before comes back"); same("the second try"); dearer()
	into_night(); for i in 40: g.step(0.05)
	ok(not g.run.second and g.may_again() or g.run.second, "the second try is %s" % ("used" if g.run.second else "left")); g.run.second = false; g.hp = 0.0; g.finish(false); await sleep(3.0); var ways: Array = g.hud.front.box.find_children("*", "Button", true, false).map(func(b): return b.text); ok(ways.size() > 0 and ways[0] == "Try day 23 again", "a lost night, and once a chapter the day comes back: %s" % [ways]); g.day_again(); await frames(5); same("after the lost night"); ok(g.run.second and not g.may_again() and Run.kept().second, "once")
	for n: int in [29, 39, 50]: skip(n); await king()
	ok(g.run.allies.size() == 3 if Commanders.ALL.size() < 5 else g.run.allies.size() == 4, "%d allies by day 50, and nobody is waited for when no colour is left" % g.run.allies.size()); await frames(3); var low: float = g.hud.seals.get_children().reduce(func(a, m): return maxf(a, m.position.x), 0.0); print("     medals: %d, the last row at x = %d" % [g.hud.seals.get_child_count(), low])
	g.finish(true); await sleep(3.0); ok(g.hud.front.at == "over", "night 50 is held: the end card: %s" % [g.hud.front.box.find_children("*", "Label", true, false).map(func(l): return l.text)]); g.go_beyond(); await frames(3); ok(g.run.endless and g.day == 50 and g.run.plan(51).groups.size() > 0 and g.run.plan(59).mood == "boss", "without end: night 51 and the boss of night 59")
	Run.forget(); print("LONG failures: ", bad); get_tree().quit(mini(bad, 1))
## The king of this night alone, on his way: does his trick work?
func king() -> void:
	var K: Dictionary = g.run.king_of(g.day + 1); into_night(); g.queue.clear(); var q: Array = g.groups().filter(func(x): return x.size() > 7 and x[7] == "boss")[0]; g.spawn([0.0, q[1], q[4], q[5], q[6], "boss", 0]); g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); var f: Foe = g.foes[-1]; ok(f.trick == K.trick and f.d.name == K.name, "%s comes with %d health and can: %s" % [f.d.name, f.full, f.trick])
	ok(f.model.has_node("Crown") or ResourceLoader.exists("res://assets/units/%s.glb" % K.key) if not Kings.crowd(K.key) else g.get_meta("rats").swarm.rats.any(func(r): return r.f == f), "and wears his crown or a body of his own (one of a crowd: he is drawn with the pack)"); var own: Array = g.towers.values(); var t: Tower = own.filter(func(x): return x.dmg() > 0.0)[0]
	if g.foes.size() and Kings.file(K.key): print("     his own script: ", K.key)
	if K.trick in ["harden", "crowns"]:
		f.shield = 0; var before := f.hp; g.by = t; f.hurt(f.full * 0.13, g); f.hurt(f.full * 0.01, g); g.by = null; ok(f.court.hard == t.id and before - f.hp < f.full * 0.137, "he hardens against %s" % t.id); var o: Tower = own.filter(func(x): return x.id != t.id)[0]; var h := f.hp; g.by = o; f.hurt(10.0, g); g.by = null; ok(absf(h - f.hp - 10.0) < 0.01, "but not against %s" % o.id)
	if K.trick == "drop": var n: int = g.foes.size(); f.i = f.path.size() / 2 + 1; f.cell = f.path[f.i]; f.place(g); Kings.step(g, 0.05); ok(g.foes.size() == n + Kings.TRICKS.drop.many, "half way he lets %d down" % (g.foes.size() - n))
	if K.trick == "mist": put(f, t); Kings.step(g, 0.05); ok(own.any(func(x): return x.murk < 1.0), "his mist lies on %d towers" % own.filter(func(x): return x.murk < 1.0).size()); f.hurt(1e9, g); Kings.step(g, 0.05); ok(own.all(func(x): return x.murk == 1.0), "and lifts when he falls")
	if K.trick == "heal": f.hurt(f.full * 0.5, g); var h := f.hp; for i in 80: Kings.step(g, 0.05)
	if K.trick == "cloak":
		g.spawn([0.0, "orc", q[4], 1.0, "", "", 0]); var o: Foe = g.foes[-1]; o.path = f.path; o.i = f.i; o.cell = f.cell; f.hidden = true; Kings.step(g, 0.05); ok(o.hidden and not o.plain, "whoever walks beside him is hidden"); f.hidden = false; Kings.step(g, 0.05); ok(not o.hidden and o.plain, "seen, they are seen too")
	if K.trick == "crowns":
		var worn := []; for i in 5: worn.append(Kings.now(f)); f.hp = f.full * (0.79 - 0.2 * i); Kings.step(g, 0.05)
		ok(worn == Kings.CROWNS, "one crown after the other: %s" % [worn]); f.hp = 1.0
	for x: Foe in g.foes: x.queue_free()
	g.foes.clear(); g.queue.clear(); Kings.clear(g); g.run.boss_done(g.day + 1); g.shots.map(func(s): s.node.queue_free()); g.shots.clear(); g.forget_night(); g.state = g.BUILD; g.set_night(0.0); await frames(2)
func put(f: Foe, t: Tower) -> void: f.cell = t.cell; f.i = 1
## To the morning of day n with nothing new built (the bot would think for minutes over so much gold).
func skip(n: int) -> void:
	g.quiet = true
	while g.day < n - 1:
		if (g.day + 1) % Long.LONG == 0: g.run.second = false          # as next_day does it: a new chapter, a new second try
		if g.run.past.size() <= g.day: g.run.past.append(g.run.plan(g.day + 1).mood)
		g.day += 1; g.run.deal(); if g.run.calls and not ("--bar" in OS.get_cmdline_user_args() and g.day == n - 1): g.run.ally(0)
		if g.run.asked: g.run.enact(g.run.asked[0])
		if g.run.grows(g.day): take()
	g.quiet = false; g.begin_day()
