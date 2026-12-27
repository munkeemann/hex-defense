extends "res://scripts/smoke.gd"
## Three others for gold, the floor under three decrees and the wager at dusk (Reroll, Wager): tools/choice.sh. The scene starts anew several times: `step` says how far we are.
static var step := 0
static var bad_ := 0
static var mem := {}
func run() -> void:
	g = get_parent(); await wait(0.25); bad = bad_; step += 1; Records.fell = false
	match step:
		1: Run.forget(); evenings(); lands(); again({"seed": 2001})
		2: floor_(); await decrees()
		3: await decrees_kept()
		4: await wagers()
		5: await wager_kept()
		6: await land()
		7: await land_kept()
		8: await land_taken()
		9: await older()
		10: await first()
	if step == 10: Run.forget(); print("CHOICE TEST failures: ", bad); get_tree().quit(mini(bad, 1))
func again(how := {}) -> void: bad_ = bad; g.anew(how)
func others(a: Array, b: Array) -> bool: return a.size() == 3 and b.size() == 3 and not a.any(func(k): return k in b)

# ------------------------------------------------------------------ by the rules alone
func evenings() -> void:
	var r := Run.new(); r.g = g; var many := []; var early := 0; var kings := 0; var close_ := 0; var far := 0; var wrong := 0
	for s in range(1, 201):
		r.seed_ = s; var l := range(1, 51).filter(func(n): return Wager.turn(r, n) >= 0); many.append(l.filter(func(n): return n < 12).size()); early += int(l[0] < 3 or l[0] > 4); kings += l.filter(func(n): return Wager.king(r, n)).size()
		for i in range(1, l.size()): close_ += int(l[i] - l[i - 1] < 2); far += int(l[i] - l[i - 1] > 4)
		for i in l.size(): wrong += int(Wager.turn(r, l[i]) != i)
	ok(early == 0 and kings == 0, "200 seeds, 50 nights: the first wager on night 3 or 4, never with a king"); ok(close_ == 0 and far == 0 and wrong == 0, "every second or third night, a king puts it off by one"); ok(many.min() >= 2 and many.max() <= 5, "in twelve nights %d to %d of them" % [many.min(), many.max()])
	ok(Data.WAGERS.size() >= 10 and Data.WAGERS.values().all(func(w): return Data.FOES.has(w.foe) and not "water" in Data.traits(w.foe) and not Wager.gain(Data.WAGERS.find_key(w), 5).is_empty()), "%d wagers, all with an enemy there is and something to win" % Data.WAGERS.size())
	for id: String in Data.WAGERS: print("     %-8s %-11s night 5: %-22s night 11: %s" % [id, Data.WAGERS[id].foe, Wager.words(Wager.gain(id, 5)), Wager.words(Wager.gain(id, 11))])
func lands() -> void:
	for level: String in ["", Roads3.LEVEL]:
		var n := 0; var none := 0; var same := 0; var kept := 0; var held := 0; var first := 0
		for s in range(1, 13):
			var how := {"seed": s}; if level: how.level = level
			var gr := Grow.begin(how); gr.enrich(); gr.sites = true
			for k in 5:
				var a := Array(gr.offers()); var plain := gr.clone(); gr.pass_over(gr.offers()); var b := Array(gr.offers()); n += 1; first += int(Array(plain.offers()) == a)
				if b.size() < 3: none += 1
				elif not others(a, b): same += 1
				var x := Grow.from(JSON.parse_string(JSON.stringify(gr.save()))); kept += int(x != null and Array(x.offers()) == b and x.kind == gr.kind)
				if level == "": held += int(b.size() < 3 or b.any(Goods.strong) and b.any(Goods.rich))
				var c: String = b[0] if b else a[0]; if b.is_empty(): gr.passed.clear(); gr._stamp = -1
				var q := gr.places(c)[0] as Array; gr.add(c, q[0], q[1], q[2]); gr.passed.clear()
		ok(same == 0 and first == n, "%s: %d times three others, none of those just seen" % [level if level else "valley", n - none]); ok(kept == n, "a kept run finds the same others"); if level == "": ok(held == n, "a strong and a rich one are among them, too")
		print("     fewer than three others: %d of %d (then there is no button)" % [none, n])
func floor_() -> void:
	var r: Run = g.run; var was := [r.seed_, r.commander, g.day, g.rank]; var n := 0; var lone := 0; var again_ := 0; var others_ := 0; var swapped := 0
	for who: String in Commanders.ALL:
		r.commander = who; Commanders.now = who
		for s in range(1, 41):
			r.seed_ = s; r.decrees = []; g.rank = 1
			for day: int in Data.DECREE_DAYS:
				g.day = day - 1; r.luck = {}; var plain: Array = r.dealt(g.day, r.decrees); r.asked = Reroll.morning(r); var a: Array = r.asked.duplicate(); n += 1; swapped += int(plain != a); lone += int(not a.any(func(k): return Reroll.fits(r, k))); again_ += int(Reroll.morning(r) != a)
				var b := Reroll.others(r); others_ += int(others(a, b) and b.any(func(k): return Reroll.fits(r, k)) and not b.any(func(k): return k in r.decrees)); r.decrees.append(a[s % 3])
	r.seed_ = was[0]; r.commander = was[1]; Commanders.now = was[1]; g.day = was[2]; g.rank = was[3]; r.decrees = []; r.asked = []; r.luck = {}
	ok(lone == 0, "%d mornings of all commanders: one of the three decrees always fits what may stand (%d were mended)" % [n, swapped]); ok(again_ == 0, "asked again they are the same"); ok(others_ == n, "and there are always three others, with the same floor: %d" % others_)

# ------------------------------------------------------------------ with the real screen
func decrees() -> void:
	g.day = 1; g.res.gold = 300; g.begin_day(); var h: Hud = g.hud; mem.a = g.run.asked.duplicate(); ok(await until_(func(): return h.modal() and h.window == h.decree_w, 8.0), "day 2: a decree is asked for"); h.others_b.pressed.emit(); ok(g.run.asked == mem.a and g.res.gold == 300, "an N in its first moment, meant for the board of damage, costs nothing"); await wait(0.7)
	ok(is_instance_valid(h.others_b) and h.others_b.is_visible_in_tree() and not h.others_b.disabled, "with the button for three others"); var at := h.window.get_global_rect(); ok(at.position.y >= 0 and at.end.y <= h.root.size.y and at.encloses(h.others_b.get_global_rect()), "all of it on the screen")
	await tap(KEY_N); await wait(0.2); mem.b = g.run.asked.duplicate(); ok(others(mem.a, mem.b), "N: %s, then %s" % [mem.a, mem.b]); ok(g.res.gold == 300 - Data.REROLL.gold, "it cost %d gold" % Data.REROLL.gold); ok(h.modal() and h.window == h.decree_w and not is_instance_valid(h.others_b), "the window stands there again, without the button")
	await tap(KEY_N); ok(g.run.asked == mem.b and g.res.gold == 300 - Data.REROLL.gold, "a second N does nothing"); ok(Run.kept().luck.rolls == 1, "written down at once"); again({"load": true})
func decrees_kept() -> void:
	await wait(0.3); ok(g.run.asked == mem.b and g.res.gold == 300 - Data.REROLL.gold, "left and taken up again: the same others, the gold is gone"); ok(not Reroll.can(g.run) and not Reroll.decrees(g.run), "and no third deal"); g.hud.close(); g.hud.try_again(); await wait(0.3)
	ok(g.run.asked == mem.b and g.res.gold == 300 - Data.REROLL.gold, "this day again: the same, and no gold comes back"); ok(Reroll.price(g.run) == Data.REROLL.gold + Data.REROLL.more, "the next one costs %d" % Reroll.price(g.run))
	g.put_tower("archer", bot_place(), true, 0); g.run.deal(); ok(g.run.asked == mem.b, "a tower built meanwhile changes nothing"); g.run.enact(mem.b[0]); g.day = 5; g.res.gold = Reroll.price(g.run) - 1; g.run.deal(); ok(Reroll.can(g.run) and not Reroll.decrees(g.run) and g.res.gold == Data.REROLL.gold + Data.REROLL.more - 1, "too little gold: nothing happens"); g.hud.decree(); ok(g.hud.others_b.disabled, "and the button sleeps"); g.hud.close(); again({"seed": 2001})
func bot_place() -> Vector2i: var bot: Node = load("res://scripts/bot.gd").new(); bot.g = g; bot._sees.clear(); var v: Vector2i = bot.offer("good", ["archer"])[1]; bot.free(); return v
## The first evening with a wager.
func to_wager() -> void:
	var n := 3; while Wager.turn(g.run, n) < 0: n += 1
	g.run.past = range(1, n).map(func(i): return g.run.plan(i).mood); g.run.past.assign(g.run.past); g.day = n - 1; g.run.decided = g.day; g.stats.met = ["goblin", "orc", "wolf_rider"]; g.begin_day(); g.run.asked = []
func wagers() -> void:
	ok(Wager.now(g.run).is_empty(), "the first day has none"); to_wager(); var h: Hud = g.hud; var w := Wager.now(g.run); await wait(0.6); ok(not w.is_empty() and not w.on, "night %d: %s" % [g.day + 1, w]); ok(h.note_b.is_visible_in_tree() and h.note_key.is_visible_in_tree() and h.note_face.is_visible_in_tree(), "the sign under the enemies shows it")
	await tap(KEY_O); await wait(0.4); ok(is_instance_valid(h.wager) and h.wager.is_visible_in_tree() and not w.on, "O opens it, nothing is taken yet"); var me := h.says.get_global_rect(); ok(me.encloses(h.wager.get_global_rect()) and Rect2(Vector2.ZERO, h.root.size).encloses(me) and not me.intersects(h.horn.get_global_rect()) and not me.intersects(h.tonight.get_global_rect()), "on the screen, not over the horn: %s" % me)
	var c: Dictionary = g.count(); var plain := JSON.stringify(g.run.plan(g.day + 1)); await tap(KEY_O); var d: Dictionary = g.count(); ok(w.on and d.get(w.foe, 0) == c.get(w.foe, 0) + w.many, "O: %d more of %s among the faces: %s" % [w.many, w.foe, h.faces[w.foe].l.text]); ok(h.faces[w.foe].l.text == str(d[w.foe]), "the faces say so at once")
	await tap(KEY_O); ok(not w.on and JSON.stringify(g.run.plan(g.day + 1)) == plain, "O again: the night is exactly as it was"); g.pick(g.NOWHERE); await press(h.wager_b); ok(w.on, "a click takes it, too"); mem.w = w.duplicate(); mem.c = d; ok(Run.kept().luck.wager.on, "written down"); again({"load": true})
func wager_kept() -> void:
	await wait(0.3); ok(Wager.now(g.run) == mem.w and g.count() == mem.c, "taken up again: the same wager, taken"); g.hud.try_again(); await wait(0.2); ok(Wager.now(g.run) == mem.w, "this day again: the same")
	var foe: String = mem.w.foe; for lost in [false, true]:
		g.run.luck.wager = mem.w.duplicate(); var n: int = mem.w.night; g.day = n - 1; g.run.asked = []; g.run.calls = []; g.run.decided = g.day; g.state = g.BUILD; g.run._plans.clear(); g.start_night(); ok(g.state == g.DUSK and g.queue.filter(func(q): return q[1] == foe).size() == g.count()[foe], "the horn: all of them are on their way"); g.light_tw.kill(); g.state = g.NIGHT; g.queue.clear()
		var f := Foe.new(); g.add_child(f); f.setup(foe, g.way(0), 1.0); f.from = 0; for i in mem.w.let + int(lost): g.count_leak(f)
		f.queue_free(); g.run.luck.wager.gate = 0; var gold: Dictionary = g.res.duplicate(); g.quiet = true; g.next_day(); Wager.settle(g); var b := Wager.boon(g.run); ok(b.won != lost, "%d of them through: %s" % [b.through, Wager.news(g)]); var win := Wager.won(g.run); ok(win.is_empty() == lost, "and the reward is %s" % win)
		if win.has("worker"): ok(g.worker_total() > g.hands(g.day) + g.works.size() - 1, "a hand more: %d" % g.worker_total())
		g.quiet = false; g.leaks = {}
	g.run.luck.boon = {"day": g.day, "won": true, "foe": "orc", "through": 0, "gain": {"worker": 2}}; var many: int = g.worker_total(); g.run.luck.boon.gain = {"towers": 0.8, "skills": 0.6, "stone": 50}; ok(many == g.worker_total() + 2, "two workers count for the day"); ok(g.cost_of("archer").gold == 50 and g.cost_of("farm").gold == Data.WORKS.farm.cost.gold and Skills.cost(g, "ranks").gold == 55, "towers a fifth cheaper, skills two fifths, works as ever"); ok(g.gains().any(func(q): return q[0] == "stone" and q[1] == 50), "stone comes with the dawn"); g.day += 1; ok(g.cost_of("archer").gold == 60 and g.worker_total() == g.hands(g.day), "and the day after it is over"); g.day -= 1
	answers(); again({"seed": 7})
## Nobody comes whom nothing standing can answer, nobody the run does not know, and it is a tenth to a quarter of the night.
func answers() -> void:
	for t: Tower in g.towers.values().duplicate(): g.remove(t.cell)
	g.towers.clear(); g.stats.met = Data.FOES.keys(); var bare := 0; var parts := []; var ids := {}
	for s in range(1, 60):
		g.run.seed_ = s; g.run._plans.clear(); g.run.past = []
		for n in range(3, 12):
			if n % 6 == 0: continue
			g.day = n - 1; g.run.luck = {}; Wager.offer(g.run); var w := Wager.now(g.run); if w.is_empty(): continue
			ids[w.id] = true; bare += int(Data.traits(w.foe).any(func(t): return Hud.ANSWER.has(t))); var a: float = weight(n); w.on = true; g.run._plans.clear(); parts.append(weight(n) / a - 1.0); bare += int(g.count(n - 1).size() > 6)
	ok(bare == 0 and ids.size() > 4, "without a tower that reaches them no flyers, no armor, nobody hidden; never a seventh face (%s)" % [ids.keys()]); ok(parts.min() > 0.05 and parts.max() < 0.30, "%d wagers: %d%% to %d%% more of a night" % [parts.size(), roundi(parts.min() * 100), roundi(parts.max() * 100)])
func weight(n: int) -> float: return g.run.plan(n).groups.reduce(func(a, q): return a + Data.FOES[q[1]].hp * q[2] * Data.RUN.dear.get(q[1], 1.0) * (q[5] if q.size() > 5 else 1.0), 0.0)
func until_(f: Callable, secs: float) -> bool:
	var t := Time.get_ticks_msec(); while not f.call() and Time.get_ticks_msec() - t < secs * 1000: await get_tree().process_frame
	return f.call()
func land() -> void:
	g.hud.still = true; g.day = 2; g.res.gold = 200; g.run.decided = 2; g.morning_land(); ok(await until_(func(): return g.growth.choice != null, 60.0), "day 3: the scouts are back"); var c: Choose = g.growth.choice; mem.a = c.cards.map(func(k): return k.card)
	ok(not c.others_b.visible or Reroll.can_land(g.run), "no button before the others are ready"); ok(await until_(func(): return c.others_b.visible, 60.0), "then the button is there"); await wait(0.3); await tap(KEY_N); mem.b = c.cards.map(func(k): return k.card); ok(others(mem.a, mem.b), "N: %s, then %s" % [mem.a, mem.b]); ok(g.res.gold == 200 - Data.REROLL.gold, "for %d gold" % Data.REROLL.gold)
	await wait(0.5); ok(not c.others_b.visible and c.pick < 0, "once a morning"); await tap(KEY_N); ok(g.res.gold == 200 - Data.REROLL.gold, "not twice"); ok(await until_(func(): return c.fresh == [null, null, null] and c.blocks.all(func(b): return b != null), 60.0), "their blocks lie there"); again({"load": true})
func land_kept() -> void:
	ok(await until_(func(): return g.growth and g.growth.choice != null, 60.0), "taken up again in the middle of it"); var c: Choose = g.growth.choice; ok(c.cards.map(func(k): return k.card) == mem.b and g.res.gold == 200 - Data.REROLL.gold, "the same others lie there, the gold is gone"); await wait(1.0); ok(not c.others_b.visible, "and no button"); c.still = true; c.ripe = 1.0; c.busy = false; c.choose(0); var name_: String = c.cards[0].card; c.add_it(); ok(await until_(func(): return g.growth.choice == null and g.state == g.BUILD, 60.0), "one of them is laid: %s" % name_)
	ok(g.run.grow.names.has(name_) and g.run.grow.passed.is_empty(), "the next choice begins anew"); ok(g.morning.res.gold == 200 - Data.REROLL.gold, "this day again begins without the gold"); mem.h = g.w.h.size(); again({"load": true})
func land_taken() -> void:
	await wait(0.3); ok(g.w.h.size() == mem.h and g.state == g.BUILD, "and the land is there after loading")
	g.run.drop_spare(); g.run.luck.rolled = g.day; g.run.think_spare(); ok(g.run.spare == null, "asked today: no more today"); g.state = g.NIGHT; g.run.think_spare(); ok(g.run.spare != null, "but the night thinks out others for tomorrow, though decrees were dealt anew today"); g.state = g.BUILD; g.run.rest(); again({"load": true})
## A run from before all this: nothing of it stands in its file.
func older() -> void:
	await wait(0.3); var d := Run.kept(); d.erase("luck"); d.grow.erase("passed"); var f := FileAccess.open(Run.file(), FileAccess.WRITE); f.store_var(d); f.close(); var r := Run.new(); var w := r.open(null, Run.kept()); ok(w != null and r.luck.is_empty() and r.grow.passed.is_empty(), "a run of the release opens"); again()
## The first valley has no run: nothing of all this is there, and nothing asks for it.
func first() -> void:
	await wait(0.4); ok(g.run == null, "the first valley"); ok(Wager.now(g.run).is_empty() and Wager.boon(g.run).is_empty() and Wager.won(g.run).is_empty(), "no wager, nothing won"); ok(g.worker_total() == g.hands(g.day), "its hands as ever: %d" % g.worker_total()); ok(g.gains().size() >= 0 and Wager.news(g) == "", "the dawn has its goods"); Wager.settle(g); Wager.horn(g)
	if g.state == g.TITLE: g.hud.begin(); await until_(func(): return g.state == g.BUILD, 8.0)
	g.start_night(); ok(await until_(func(): return g.state == g.NIGHT, 8.0), "its horn sounds"); await until_(func(): return g.foes.size() > 0, 8.0); ok(g.foes.size() > 0, "and they come"); if g.foes: g.count_leak(g.foes[0]); ok(g.leaks.size() == 1, "one through is counted")
