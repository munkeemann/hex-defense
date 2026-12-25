extends "res://scripts/runsmoke.gd"
## Three Roads, whatever a player may do to it, in the real game without a window: tools/roads3.sh play [--seed=5]. Roads are led together at three times the speed, a tower stands on a road nobody walks any more and is undone, everything is kept and taken up again,
## the twelve nights are won and it goes on, the same valley is asked for once more, it is given up, and the growing valley's own run is still there.
static var land := 0             ## what the land of this seed looks like on the first day
static var others := {}          ## the run of the growing valley that lies on the disk meanwhile
func run() -> void:
	g = get_parent(); var win := get_window(); win.mode = Window.MODE_WINDOWED; win.size = Vector2i(int(arg("size", "1600x900").get_slice("x", 0)), int(arg("size", "1600x900").get_slice("x", 1))); await frames(3); bad = bad_; bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 5; bot._sees.clear(); step += 1
	match step:
		1: Run.forget(); Run.level = Roads3.LEVEL; Run.forget(); Run.level = ""; g.anew({"seed": 4})          # first a day in the growing valley
		2: await wait(0.4); g.put_aside(); others = Run.kept_of(""); ok(not others.is_empty(), "the growing valley is kept"); bad_ = bad; g.anew()
		3: await from_title()
		4: await first(); await fast(); await over_the_old(); keep_it()
		5: await back(); await beyond(); await again_()
		6: await the_same(); await leave_it()
		7: await at_title(); print("ROADS3 failures: ", bad); get_tree().quit(mini(bad, 1))
	bad_ = bad; bot.free()
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func from_title() -> void:
	ok(named("Continue") != null and Hud.Front.small(named("Continue")).ends_with("A Growing Valley, day 1"), "the title goes on with the growing valley"); g.hud.front.show_page("levels"); await frames(3); var b := named("Three Roads"); ok(b != null and Hud.Front.small(b) == "12 nights, lead them into one", "and offers the third level"); ok(named("Continue, day 1") != null, "beside the growing valley with its day"); await wait(0.3); Run.coming = {}; bad_ = bad; g.anew({"seed": int(arg("seed", "5")), "level": Roads3.LEVEL})
func first() -> void:
	await wait(0.5); ok(g.run and g.run.three() and g.day == 0 and g.gates.size() == 3 and range(3).all(func(i): return g.awake(i)), "day 1: three gates are open"); land = g.w.h.hash()
	g.aim_camera(1.0); g.aim_camera(1.0); await frames(2); var free: Rect2 = g.hud.root.get_global_rect(); var over: Array = [g.hud.horn, g.hud.deck, g.hud.portrait].filter(func(c): return c is Control and c.is_visible_in_tree()).map(func(c): return c.get_global_rect())
	for i in 3: var at: Vector2 = g.cam.unproject_position(g.gates[i].position + Vector3(0, 0.6, 0)); ok(free.has_point(at) and not over.any(func(r): return r.has_point(at)), "gate %d stands in plain sight as the day opens: %s" % [i + 1, at])
	var from := {}; for q in g.groups(): from[q[4]] = true
	ok(from.size() > 1, "night 1 comes through %d gates" % from.size())
func skip() -> void:          ## a day and its night without the fight
	for k in Data.RES: g.res[k] += 600
	bot._sees.clear(); g.workers = 14; g.quiet = true; bot.build("good"); g.quiet = false; g.hp = 100.0
func decide() -> void: if g.run.asked: await until(func(): return g.hud.modal() or g.run.asked.is_empty(), 8.0); if g.run.asked: g.hud.decreed(g.run.asked[0]); await wait(0.3)
## Real nights at three times the speed until all three are one.
func fast() -> void:
	for n in 9:
		await decide(); skip(); await wait(0.3); await tap(KEY_SPACE); await until(func(): return g.state == g.NIGHT, 20.0); while g.speed < 3.0: await tap(KEY_TAB)
		ok(g.speed == 3.0, "night %d: three times as fast" % (g.day + 1)); var day_: int = g.day
		if n > 1: g.queue = g.queue.slice(0, 12); g.total = 12          # the test is about the way
		var t := Time.get_ticks_msec(); while g.day == day_ and Time.get_ticks_msec() - t < 90000: Engine.time_scale = 10.0; await wait(0.1); g.hp = 100.0
		Engine.time_scale = 3.0; await until(func(): return g.state in [g.BUILD, g.LAND], 20.0); ok(g.state == (g.LAND if g.run.grows(g.day) else g.BUILD), "morning %d: new land or a day, as it should be" % (g.day + 1))
		if g.state != g.LAND: continue
		ok(await until(func(): return g.growth.choice != null, 30.0), "the choice opens"); var c: Choose = g.growth.choice; await until(func(): return not c.busy and c.fresh == [null, null, null], 30.0)
		var joins: Array = range(3).filter(func(i): return c.cards[i].role == "join"); var bends: Array = range(3).filter(func(i): return c.cards[i].role == "bend"); var had: int = g.gates.size(); var gold: int = market()
		var d := await chosen(joins[0] if joins else bends[0] if bends else 0); whole("day %d, %s" % [g.day + 1, d.card])
		if d.role == "join": ok(g.gates.size() == had - g.run.pieces[-1].also.size(), "%s: %d gates, now %d" % [d.card, had, g.gates.size()]); ok(market() > gold, "%s: the market brings %d gold, before %d" % [d.card, market(), gold]); ok(one_way(), "%s: nobody walks a road that was led over" % d.card)
		if g.gates.size() == 1: break
	ok(g.gates.size() == 1, "day %d: one gate for all" % (g.day + 1)); Engine.time_scale = 1.0
func market() -> int: return g.gains().filter(func(q): return q[0] == "gold").reduce(func(a, q): return a + q[1], 0) - g.dawn_gift().gold
func old() -> Array: return g.still_roads(g.w)
func one_way() -> bool:
	var on := {}; for l in g.run.grow.old_roads(): for v in l.slice(1, -1): on[v] = true
	return range(g.gates.size()).all(func(i): return not g.way(i).slice(0, -3).any(func(v): return on.has(v)))
## A tower on the stones of a road nobody comes along any more, and undone again.
func over_the_old() -> void:
	await decide(); await wait(3.0); var l := old(); ok(l.size() == g.run.grow.idle.size() and l.all(func(p): return p.size() > 6), "their stones still lie there: %s" % [l.map(func(p): return p.size())]); if l.is_empty(): return
	var live := {}; for i in g.gates.size(): for v in g.way(i): live[v] = true
	for k in Data.RES: g.res[k] = 900
	g.workers = 5; var at: Array = l[0].filter(func(v): return not live.has(v) and g.why_not("archer", v) == ""); ok(at.size() > 4, "one may build on %d of its %d hexagons" % [at.size(), l[0].size()]); if at.is_empty(): return
	var v: Vector2i = at[at.size() / 2]; var ways: Array = range(g.gates.size()).map(func(i): return g.way(i).duplicate()); var purse: Dictionary = g.res.duplicate(); var hands_: int = g.workers
	g.hold("archer"); await click(v); if Deck.here(): await click(v)
	ok(g.towers.has(v), "a tower stands on the old road (a window open: %s)" % g.hud.modal()); await wait(1.5); ok(range(g.gates.size()).all(func(i): return g.way(i) == ways[i]), "and the enemy walks as before"); ok(not g.board.on_road(v), "no stones run under it"); g.hold(""); g.remove(v); await wait(0.6)
	ok(not g.towers.has(v) and g.res == purse and g.workers == hands_, "undone: everything is back: %s, %d hands" % [g.res, g.workers]); ok(g.board.on_road(v), "and the stones too")
	g.use("archer", at[0]); await wait(1.0)
func all_of_it() -> Dictionary: var o := picture(); o.old = old(); o.market = market(); o.idle = g.run.grow.idle.duplicate(); o.chain = g.run.chain.duplicate(true); o.stops = g.run.stops.duplicate(true); return o
func keep_it() -> void: g.workers = maxi(g.workers, 1); was = all_of_it(); bad_ = bad; g.anew({"load": true, "level": Roads3.LEVEL})
func back() -> void:
	await wait(0.6); ok(g.run and g.run.three(), "taken up again: Three Roads"); var now := all_of_it(); for k in was: ok(now[k] == was[k], "the same %s" % k)
	whole("taken up again")
## Won, and on without end: the next land comes after night 13.
func beyond() -> void:
	g.day = 11; g.begin_day(); g.start_night(); await wait(0.2); g.light_tw.kill(); g.queue.clear(); for f in g.foes.duplicate(): f.queue_free()
	g.foes.clear(); g.state = g.NIGHT; g.dawn(); await wait(2.2); ok(g.state == g.OVER and named("On, without end") == g.hud.main_b, "twelve nights held: won"); ok(Run.kept_of(Roads3.LEVEL).get("won", false), "and kept as won"); await press(g.hud.main_b); await until(func(): return g.state == g.BUILD, 20.0)
	ok(g.day == 12 and g.state == g.BUILD and g.groups().size() > 0, "day 13 begins: %d come" % g.groups().reduce(func(a, q): return a + q[2], 0)); g.start_night(); await wait(0.2); g.light_tw.kill(); g.queue.clear(); for f in g.foes.duplicate(): f.queue_free()
	g.foes.clear(); g.state = g.NIGHT; g.dawn(); ok(await until(func(): return g.growth.choice != null, 40.0) and g.day == 13, "after night 13 there is new land"); var c: Choose = g.growth.choice; await until(func(): return not c.busy and c.fresh == [null, null, null], 30.0); ok(c.cards.size() == 3 and c.cards.all(func(q): return not q.role in ["join", "bend"]), "three cards, none that bends or joins: %s" % [c.cards.map(func(q): return q.card)])
	await chosen(1); whole("day 14"); ok(g.gates.size() == 1, "still one gate")
	await until(func(): return g.state == g.BUILD and not g.run.later, 30.0); g.state = g.LAND; g.growth.cards = []; g.growth.waiting = true; g.run.later = Grow.Later.new(); g.run.later.begin(func(): pass); ok(await until(func(): return g.state == g.BUILD, 10.0) and not g.growth.waiting, "a morning on which no card fits becomes a day like any other")
	ok(Run.kept_of("").get("grow") == others.get("grow"), "the growing valley lies there untouched")
## Lost: the same valley once more.
func again_() -> void:
	await tap(KEY_SPACE); await wait(0.2); g.light_tw.kill(); g.state = g.NIGHT; g.finish(false); await wait(2.2); ok(Run.kept_of(Roads3.LEVEL).is_empty() and not Run.kept_of("").is_empty(), "a lost run is gone, the other level's is not"); var b := named("Again"); ok(b != null, "the same valley can be played again"); bad_ = bad; await press(b)
func the_same() -> void:
	await wait(0.6); ok(g.run and g.run.three() and g.day == 0 and g.gates.size() == 3 and g.w.h.hash() == land, "the same three roads from day 1")
func leave_it() -> void:
	await tap(KEY_ESCAPE); await wait(0.3); var b := named("Give up this valley"); ok(b != null, "it can be given up"); await press(b); await wait(0.1); bad_ = bad; await press(b)
func at_title() -> void:
	await wait(0.6); ok(g.state == g.TITLE and Run.level == "", "back at the title"); g.hud.front.show_page("levels"); await frames(3); var b := named("Three Roads"); ok(b != null and buttons().filter(func(q): return q.text.begins_with("Continue")).size() == 1, "it offers a new one"); ok(named("Continue, day 1") != null and Run.kept().get("grow") == others.get("grow"), "and the growing valley goes on as it was"); Run.forget()
