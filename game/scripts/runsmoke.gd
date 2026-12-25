extends "res://scripts/smoke.gd"
## Plays the first three nights of a growing valley as the player would, with one growth and one save and load, then both ends: --runsmoke [--seed=n]. The scene starts anew several times: `step` says how far we are.
static var step := 0
static var bad_ := 0
static var was := {}
var bot: Node
func arg(k: String, none: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--" + k + "="): return a.get_slice("=", 1)
	return none
func run() -> void:
	g = get_parent(); await get_tree().process_frame; await get_tree().process_frame; bad = bad_; bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 5; bot._sees.clear()
	if step == 0 and g.run == null and not Run.kept().is_empty() and int(arg("part", "1")) < 2: Run.forget(); get_tree().reload_current_scene(); return          # left over from another test: the title would offer to go on
	step += 1
	if arg("part", ""): await part(int(arg("part", ""))); return
	if "--leave" in OS.get_cmdline_user_args(): await leave(); return
	if "--land" in OS.get_cmdline_user_args(): await lands(); return
	match step:
		1: Run.forget(); await title()
		2: await two_nights(); await growth(); put_away()
		3: await taken_up(); await third_night(); await lost()
		4: await won()
	bad_ = bad; bot.free()
	if step == 5: print("RUN SMOKE failures: ", bad); get_tree().quit(mini(bad, 1))
## A whole run of twelve nights in four parts of about a minute, each its own program that goes on from the kept run: --runsmoke --seed=4 --part=1, then 2, 3, 4 (tools/runtest.sh whole 4). The hands are the bot's, the purse is full, the castle is mended: this proves the way, not the balance.
func part(n: int) -> void:
	if step == 1:
		if n == 1: Run.forget(); start(int(arg("seed", "4")))
		else: ok(not Run.kept_of(Roads3.LEVEL if "--three" in OS.get_cmdline_user_args() else "").is_empty(), "part %d: a run is kept" % n); bad_ = bad; g.anew({"load": true})
		bot.free(); return
	await wait(0.4); if n > 1: ok(g.day == n * 3 - 3 and g.state in [g.BUILD, g.LAND], "part %d goes on with day %d" % [n, g.day + 1])
	bot.rng.seed = int(arg("seed", "4")) * 10 + n; while g.day < n * 3 and g.state != g.OVER:
		if g.state == g.LAND: await until(func(): return g.growth.choice != null, 30.0); var had: int = g.w.h.size(); var joins: Array = range(3).filter(func(i): return g.growth.choice.cards[i].role == "join"); var d := await chosen(joins[0] if joins else bot.rng.randi() % 3, bot.rng.randi() % 3); ok(g.w.h.size() == had + d.hexagons and g.state == g.BUILD, "day %d: %s, now %d hexagons, %d gates" % [g.day + 1, d.card, g.w.h.size(), g.gates.size()]); whole("day %d" % (g.day + 1)); if joins: await joined(d)
		for k in Data.RES: g.res[k] += 150 + 60 * g.day
		bot._sees.clear(); g.workers = 14; bot.build("good"); g.hp = 100.0; await dig(3); await wait(0.8); whole("day %d, built and dug" % (g.day + 1)); gifts(); await looks(); g.workers = 0
		await tap(KEY_G); ok(range(g.gates.size()).any(func(i): return Vector2(g.want.x - g.w.pos(g.w.land.spawn[i]).x, g.want.z - g.w.pos(g.w.land.spawn[i]).z).length() < 6.0), "day %d: G flies to a gate" % (g.day + 1)); await tap(KEY_X); await night("night %d" % (g.day + 1))
	print("PART %d: day %d, %d pieces of land, %d towers, castle %d, slain %d" % [n, g.day + 1, g.run.added(), g.towers.size(), g.hp, g.stats.slain])
	if n == 4: await wait(2.2); ok(g.state == g.OVER and named("On, without end") == g.hud.main_b and g.day == 11, "twelve nights held: the run is won"); Run.forget()
	else: g.put_aside()
	bot.free(); print("RUN SMOKE failures: ", bad); get_tree().quit(mini(bad, 1))
## Whoever leaves while the land is chosen, or while it rises, is asked again, and nothing is lost or left behind; a key makes the land rise at once.
func leave() -> void:
	bot.free(); bad_ = bad; if step == 1: Run.forget(); start(int(arg("seed", "4"))); return
	var on := 1 if g.run.three() else 2          # the night after which the first land comes
	if step == 2: await wait(0.4); g.day = on; g.collect(); g.morning_land()
	await until(func(): return g.growth.choice != null, 30.0); var c: Choose = g.growth.choice; ok(c != null and g.state == g.LAND and g.day == on and g.run.added() == 0, "time %d: new land is asked for" % (step - 1)); await until(func(): return not c.busy, 20.0); bad_ = bad
	if step == 2: await wait(0.3); g.anew({"load": true}); return
	await tap(KEY_2); await until(func(): return c.fresh == [null, null, null], 30.0); await wait(0.6); await hold_enter(c); await until(func(): return g.scenery.busy, 20.0); bad_ = bad
	if step == 3: g.anew({"load": true}); return          # its thread is still at work
	await until(func(): return g.scenery.stage_ == 3, 20.0)
	if step == 4: await wait(0.5); bad_ = bad; g.anew({"load": true}); return
	var t := Time.get_ticks_msec(); await tap(KEY_SPACE); await until(func(): return g.growth.choice == null, 20.0); t = Time.get_ticks_msec() - t; ok(t < 2600, "a key ends the show: %d ms until the day" % t); await wait(0.4); ok(g.state == g.BUILD and g.run.added() == 1, "the day begins, the horn was not blown"); whole("after leaving three times")
	Run.forget(); print("RUN SMOKE failures: ", bad); get_tree().quit(mini(bad, 1))
## Many lands, five pieces each, and every card once: laid as the game lays them, with nothing asked of land that is not there yet. No mountain lies on an owned hexagon, no mist stays in the finished valley: --runsmoke --land --seed=1 --runs=6
static var cards_ := {}
func lands() -> void:
	bot.free(); var n := int(arg("runs", "6")); var s := int(arg("seed", "1")) + step - 2
	if step > 1:
		for i in 5:
			g.run.think(); var l: Array = g.run.cards(); var c: Dictionary = l[(s + i) % 3]; for q in l: if not cards_.has(q.card): c = q
			var d: Dictionary = c.at[(s * 7 + i) % c.at.size()]; cards_[c.card] = true; var p: Grow.Piece = g.run.take(g.run.grow.add_later(d.card, d.mouth, d.turn, d.mirror)); var h: Vector2 = g.growth.wonders.heart(p); g.growth.lay(p); await get_tree().process_frame
			if not h.is_equal_approx(g.growth.wonders.heart(p)): ok(false, "seed %d, %s: the eye is led to %s, its heart is %s" % [s, d.card, h, g.growth.wonders.heart(p)])
			var under := buried(); if under: ok(false, "seed %d, piece %d (%s): mountains cover owned hexagons: %s" % [s, i + 1, d.card, under])
		ok(g.run.added() == 5, "seed %d: five pieces, %d hexagons, %d mountains, the widest %.0f" % [s, g.w.h.size(), g.scenery.hills.size(), g.scenery.hills.values().reduce(func(a, q): return maxf(a, q[3]), 0.0)])
	if step <= n: start(s + 1); return
	Run.forget(); print("cards laid: ", cards_.size(), " of ", Grow.CARDS.size()); print("RUN SMOKE failures: ", bad); get_tree().quit(mini(bad, 1))
## How many owned hexagons lie under each mountain, measured on the mountain itself with a plumb line.
func buried() -> Dictionary:
	var o := {}
	for k: Vector3i in g.scenery.hills:
		var q: Array = g.scenery.hills[k]; var mi: MeshInstance3D = q[0]; var tm := mi.mesh.generate_triangle_mesh(); var back := mi.global_transform.affine_inverse()
		for v: Vector2i in g.w.h:
			var c := Hex.centre(v); if c.distance_to(Vector2(q[1], q[2])) > q[3] * 1.3: continue
			var y: float = maxf(g.w.h[v], 0) * Hex.LEVEL; var a := back * Vector3(c.x, 90, c.y); var hit := tm.intersect_segment(a, back * Vector3(c.x, y + 0.1, c.y)); if hit: o[k] = o.get(k, 0) + 1
	return o
## Some hexagons up, some down, where the game allows it.
func dig(n: int) -> void:
	for t in ["raise", "lower"]:
		var l: Array = g.w.h.keys().filter(func(v): return g.why_not(t, v) == ""); for i in n: if l: var v: Vector2i = l.pop_at(bot.rng.randi() % l.size()); if g.why_not(t, v) == "": g.workers += 1; g.use(t, v); await wait(0.15)
	await until(func(): return g.crew.is_empty() and g.board.lift.is_empty(), 12.0); await wait(0.3)
## The edge of higher ground in front takes the look by a hair, between two of the wide steps covered() makes: the slow and certain answer names the same ground, and it is higher than what was looked at, so it lies before it.
func flat(n: Node3D) -> float: return Vector2(n.position.x - g.cam.position.x, n.position.z - g.cam.position.z).length()          # how far before the eye, over the ground: a windmill that stands lower hides the foot of the tower behind it all the same
func grazed(got: Vector2i, other: Node3D, high: float) -> bool: return other == null and g.w.h.has(got) and g.board.y_of(got) > high and first_ground(g.mouse) == got
## Every building is found where one points at it, their roads are shown, a place says what it is, and the eye stays over the land.
func looks() -> void:
	var missed := []; var n := 0; g.want_zoom = 30.0
	for v: Vector2i in g.towers.keys() + g.works.keys():
		var t: Node3D = g.towers[v] if g.towers.has(v) else g.works[v].node; var tall: float = g.towers[v].tall if g.towers.has(v) else g.works[v].tall; g.want = t.position; g.aim_camera(1.0); g.aim_camera(1.0)
		for y in [0.1, 0.5, 0.9]:
			if y > tall: continue
			g.mouse = g.cam.unproject_position(t.position + Vector3(0, y, 0)); var got: Vector2i = g.under_mouse(); var other: Node3D = g.towers[got] if g.towers.has(got) else g.works[got].node if g.works.has(got) else null; n += 1
			if other == null and g.towers.has(v) and g.towers[v].hollow and not g.w.occ.has(got) and got == Hex.at(t.position.x, t.position.z): continue          # the yard of a bastion open towards the eye: there is only ground in its middle
			if got != v and not (other and flat(other) < flat(t) - 0.5) and not covered(t.position + Vector3(0, y, 0), v) and not grazed(got, other, t.position.y + y): missed.append([v, g.towers[v].id if g.towers.has(v) else g.works[v].id, y, got, g.towers[got].id if g.towers.has(got) else g.works[got].id if g.works.has(got) else "land"])
	ok(missed.is_empty(), "day %d: %d looks at %d buildings find them %s" % [g.day + 1, n, g.towers.size() + g.works.size(), missed]); ok(g.marks.routes.size() >= range(g.gates.size()).filter(func(i): return g.awake(i)).size(), "day %d: a road is shown for every gate that opens tonight" % (g.day + 1))
	g.want = Vector3(900, 0, -900); await wait(0.1); ok(g.w.land.box.grow(0.5).has_point(Vector2(g.want.x, g.want.z)), "day %d: the eye stays over the land" % (g.day + 1)); g.want_zoom = Daylight.PLAY; g.want = g.home_view(); await wait(0.1)
	var said := {}; for v: Vector2i in g.w.feat: var s: String = g.growth.about(v); if s: said[g.hud.place(v)] = s
	if said: print("     told: ", said)
## What the land gives is what the panel says.
func gifts() -> void:
	for t: Tower in g.towers.values():
		if t.gifts.is_empty(): continue
		g.pick(t.cell); var words: Array = g.hud.info_box.find_children("*", "Label", true, false).map(func(l): return l.text); ok(t.gifts.keys().all(func(k): return Growth.SAY[k] + "." in words and t.has_node("Gift_" + k)), "day %d: %s wears and tells its gift: %s" % [g.day + 1, t.d.name, t.gifts.keys()]); g.pick(g.NOWHERE); return
func buttons() -> Array: return g.hud.window.find_children("*", "Button", true, false).filter(func(b): return b.visible) if g.hud.modal() else []
func named(t: String) -> Button:
	for b: Button in buttons(): if b.text.begins_with(t): return b
	return null
func start(seed_: int) -> void: bad_ = bad; g.anew({"seed": seed_})
## The price on the card follows at once when a second farm is dearer than the first.
func price() -> void:
	var at: Vector2i = g.w.h.keys().filter(func(v): return g.why_not("farm", v) == "" or g.w.why_here("farm", v) == "")[0]; var was: int = g.cost_of("farm").gold; g.put_work("farm", at, true); g.hud.changed()
	var chip: Array = g.hud.cards.farm.chips.filter(func(x): return x[0] == "gold")[0]; ok(g.cost_of("farm").gold == was + Data.RUN.dearer.farm and chip[2].text == str(g.cost_of("farm").gold), "a second farm costs %d instead of %d, and its card says so" % [g.cost_of("farm").gold, was])
	g.works[at].node.queue_free(); g.works.erase(at); g.w.occ.erase(at); g.hud.changed()
func title() -> void:
	ok(g.state == g.TITLE and g.run == null, "the game begins with the title and the first valley"); ok(named("Begin") == g.hud.main_b and Hud.Front.small(g.hud.main_b) == "The First Valley", "its first line begins the first valley"); ok(named("Continue") == null, "nothing to go on with yet"); g.hud.front.show_page("levels"); await wait(0.1); ok(named("The First Valley") != null, "the first valley is among the three"); var b := named("A Growing Valley"); ok(b != null and g.hud.root.get_global_rect().encloses(b.get_global_rect()), "the title offers a growing valley")
	ok(not buttons().any(func(x): return x.text.begins_with("Continue")), "nor among the three"); start(int(arg("seed", "4")))
func night(what: String) -> void:
	var n: int = g.day; g.workers = maxi(g.workers, 0); await tap(KEY_SPACE); ok(g.state == g.DUSK and g.queue.size() == g.total and g.total > 0, "%s: the horn sounds, %d are coming" % [what, g.total]); Engine.time_scale = 12.0; var t := 0.0; var seen := 0
	while g.state in [g.DUSK, g.NIGHT] and t < 40.0: Engine.time_scale = 12.0; await wait(0.1); t += 0.1; seen = maxi(seen, g.foes.size())          # (nightfall gives the clock back to the player: Game.pace)
	Engine.time_scale = 6.0; while g.state == g.DAWN and t < 60.0: await wait(0.1); t += 0.1
	Engine.time_scale = 1.0; if g.state == g.LAND: await until(func(): return g.growth.choice != null, 30.0)
	ok(g.day == n + 1 and g.state in [g.BUILD, g.LAND] or n == 11 and g.state == g.OVER and g.hp > 0, "%s: held, castle %d, %d at once" % [what, g.hp, seen])
func two_nights() -> void:
	ok(g.run != null and g.state == g.BUILD and g.day == 0, "the run begins with day 1"); ok(g.hud.banner_title.text == "Day 1 of 12", "the banner counts to twelve"); ok(g.hud.pips.size() == 12, "twelve pips"); ok(absf(angle_difference(g.castle.rotation.y, Hex.dir_yaw(Hex.dir_to(g.w.land.castle, g.w.land.door)))) < 0.01, "the castle looks at its door")
	ok(g.gates.size() == g.w.land.spawn.size(), "a gate stands at every end of the land"); ok(g.hud.faces.size() == g.count().size(), "tonight's enemies are named"); ok(g.marks.routes.size() > 0, "their road is shown"); ok(FileAccess.file_exists(Run.file()) and Run.file() != Run.SAVE, "the run is kept, in the tests' own file")
	var x: Array = bot.offer("good", ["archer"]); await tap(KEY_1); ok(g.tool == "archer", "1 takes the archer in hand"); await click(x[1])
	if Deck.here(): ok(not g.towers.has(x[1]) and g.tool == "archer", "on the Deck the first tap of a finger only shows it"); await click(x[1])
	ok(g.towers.has(x[1]), "a click builds it"); await tap(KEY_ESCAPE); await tap(KEY_ESCAPE); if g.hud.modal(): await tap(KEY_ESCAPE)
	price()
	ok(g.why_not("archer", g.w.land.spawn[0] + Vector2i(1, 1)) == "Too near their gate", "nothing is built before their gate"); await tap(KEY_G); ok(g.want.distance_to(g.w.pos(g.w.land.spawn[0])) < 6.0, "G flies to their gate"); await tap(KEY_X); ok(g.want.distance_to(g.home_view()) < 0.1, "X flies home")
	for k in Data.RES: g.res[k] += 400          # the test is about the way, not about winning
	g.workers = 9; bot.build("good"); await wait(0.3); await night("night 1"); await wait(0.3); ok(g.hud.modal() == false, "no land after the first night"); ok(Run.kept().now.day == 1, "the second morning is kept")
	for k in Data.RES: g.res[k] += 400
	g.workers = 9; bot.build("good"); await wait(0.3); await night("night 2")
## New land is chosen with keys, rises, and the day begins. in_night: whether the cards were ready before the morning.
func chosen(card := 0, turns := 0) -> Dictionary:
	var c: Choose = g.growth.choice; ok(await until(func(): return not c.busy and c.fresh == [null, null, null], 30.0), "camera there, three blocks laid"); await tap(KEY_1 + card); ok(c.pick == card, "%d chooses that card" % (card + 1)); for i in turns: await tap(KEY_E)
	await until(func(): return not c.busy and c.fresh == [null, null, null], 30.0); await wait(0.6); var d := c.now(card); var t := Time.get_ticks_msec(); await hold_enter(c)
	ok(await until(func(): return g.growth.choice == null, 40.0), "%s is chosen, rises and the choice closes after %.1f s" % [d.card, (Time.get_ticks_msec() - t) / 1000.0]); await wait(0.3); return d
func until(f: Callable, secs := 20.0) -> bool:
	var t := Time.get_ticks_msec(); while not f.call() and Time.get_ticks_msec() - t < secs * 1000: await get_tree().process_frame
	return f.call()
## Three Roads: a piece that led roads together says so, its market stands where one sees it, and there its gold comes in.
func joined(d: Dictionary) -> void:
	var p: Grow.Piece = g.run.pieces[-1]; ok(await until(func(): return g.hud.big.text.ends_with("one gate") and g.hud.big_sub.text == Grow.card_of(d.card).gift[1], 8.0), "%s: the ribbon says %s, %s" % [d.card, g.hud.big.text, g.hud.big_sub.text])
	ok(g.w.land.spawn.size() == g.gates.size() and g.gates.size() == g.run.grow.mouths().size(), "%s: %d gates stand" % [d.card, g.gates.size()]); ok(g.growth.wonders.has_meta("market%d" % p.index), "%s: a market stands there" % d.card)
	ok(g.gains().any(func(q): return q[0] == "gold" and q[1] == Data.GIFTS.market.gold[p.also.size() - 1]), "%s: it brings %d gold each dawn" % [d.card, Data.GIFTS.market.gold[p.also.size() - 1]])
func hold_enter(c: Choose) -> void:
	var e := InputEventKey.new(); e.keycode = KEY_ENTER; e.pressed = true; Input.parse_input_event(e); await until(func(): return g.growth.next != null or g.growth.piece != null, 6.0); e = InputEventKey.new(); e.keycode = KEY_ENTER; e.pressed = false; Input.parse_input_event(e); await get_tree().process_frame
## The land as the game draws it is the land the rules know, and whoever stands on it stands on its ground.
func whole(what: String) -> void:
	ok(g.board.bh.size() == g.w.h.size() and g.w.h.keys().all(func(v): return g.board.bh.get(v) == g.w.h[v]), "%s: the board shows all %d hexagons at their height" % [what, g.w.h.size()]); ok(g.board.drawn == g.board.bh.hash(), "%s: and has drawn it" % what)
	ok(g.gates.size() == g.w.land.spawn.size() and g.gate_lamps.size() == g.gates.size(), "%s: a gate at every end (%d)" % [what, g.gates.size()])
	for i in g.gates.size(): if g.gates[i].position.distance_to(g.w.pos(g.w.land.spawn[i])) > 0.1 or not g.gates[i].visible: ok(false, "%s: gate %d stands on its hexagon: %s, %s" % [what, i + 1, g.gates[i].position, g.w.pos(g.w.land.spawn[i])])
	for t: Tower in g.towers.values(): var c := Hex.middle(t.foot); if absf(t.position.y - g.board.y_of(t.cell)) > 0.02 or Vector2(t.position.x, t.position.z).distance_to(c) > 0.02: ok(false, "%s: tower %s at %s stands on its ground: %s, %s" % [what, t.id, t.cell, t.position, g.board.spot(t.cell)])
	; ok(range(g.gates.size()).all(func(i): return g.way(i).size() > 2), "%s: every gate has a road" % what); ok(not g.scenery.busy and g.cam.current and g.hud.root.visible and g.marks.visible, "%s: the game is whole again" % what)
func growth() -> void:
	ok(g.state == g.LAND and g.growth.choice != null, "after the second night new land is offered"); ok(g.growth.choice.larder != null or g.growth.choice.blocks.all(func(b): return b != null), "its blocks were laid in the night"); await wait(0.3); ok(Run.kept().get("land", false), "whoever leaves now is asked again")
	var old: Vector2i = g.w.land.spawn[0]; var size: int = g.w.h.size(); var held: int = g.towers.size(); var d := await chosen()
	ok(g.w.h.size() == size + d.hexagons, "the valley has grown from %d to %d hexagons" % [size, g.w.h.size()]); ok(g.state == g.BUILD and g.growth.choice == null and g.day == 2, "day 3 begins"); ok(not old in g.w.land.spawn, "the old gate is gone"); ok(g.towers.size() == held, "every tower still stands"); whole("grown")
	for i in g.gates.size(): ok(old in g.way(i), "the road of gate %d runs through the old gate" % (i + 1))
	ok(g.why_not("archer", old) == "Enemy road: keep clear", "and that place stays free"); ok(await until(func(): return g.hud.deck.visible and g.hud.horn.visible, 1.0), "cards and horn are back")          # one card a frame, the horn last
func picture() -> Dictionary: return {"day": g.day, "rank": g.rank, "res": g.res.duplicate(), "hp": g.hp, "h": g.w.h.hash(), "gates": g.w.land.spawn.duplicate(), "towers": g.towers.keys().map(func(v): return [v, g.towers[v].id, g.towers[v].lvl, g.towers[v].side, g.towers[v].foot, g.towers[v].cells]), "works": g.works.keys().map(func(v): return [v, g.works[v].id]), "tonight": g.groups().duplicate(true), "roads": g.roads().duplicate(true), "workers": g.workers, "pieces": g.run.added(), "slain": g.stats.slain}
func put_away() -> void:
	bot._sees.clear(); g.workers = 4; bot.build("good"); turned_one(); g.workers = maxi(g.workers, 1); g.use("raise", g.w.h.keys().filter(func(v): return g.why_not("raise", v) == "")[0]); was = picture(); bad_ = bad; g.anew({"load": true})
## One more large tower, turned, so that the kept run has something to forget.
func turned_one() -> void:
	g.rank = maxi(g.rank, 3); g.workers += 1; for k in Data.RES: g.res[k] += 900
	var at := []; for v: Vector2i in g.w.h: if at.is_empty(): for c in [4, 2, 5]: if g.why_not("trebuchet", v, c) == "": at = [v, c]; break
	ok(at and g.use("trebuchet", at[0], at[1]) and g.towers[at[0]].side == at[1], "a trebuchet stands turned: %s" % [at])
func taken_up() -> void:
	await wait(0.2); var now := picture(); for k in was: ok(now[k] == was[k], "taken up again: the same %s" % k)
	ok(g.state == g.BUILD and not g.hud.modal() and g.hud.banner_title.text == "Day 3 of 12", "and the same day goes on"); ok(g.morning.day == 2, "with its morning"); whole("taken up again")
func third_night() -> void:
	await wait(1.2); g.hp = 100.0; g.workers = 9; for k in Data.RES: g.res[k] += 600
	bot.build("good"); await wait(0.2); await night("night 3")
func lost() -> void:
	await tap(KEY_SPACE); await wait(0.2); g.light_tw.kill(); g.state = g.NIGHT; g.finish(false); await wait(2.2); ok(g.hud.modal() and named("New valley") == g.hud.main_b, "a lost run ends with its words"); ok(g.hud.front.at == "over" and g.hud.front.fits(), "they fit on the screen"); ok(named("Title") != null, "the title is one press away"); var words: Array = g.hud.window.find_children("*", "Label", true, false).map(func(l): return l.text); ok("nights held" in words and "land added" in words and "slain" in words and words.any(func(t): return t.begins_with("Best tower")), "it tells nights, land, slain and the best tower")
	ok(g.life.fallen and g.castle.position.y < g.life.stands.origin.y - 1.1, "and its castle has fallen"); ok(Run.kept().is_empty(), "a lost run is not kept"); ok(named("Again") != null, "the same valley can be played again"); start(9)
func won() -> void:
	ok(upright() and not g.life.fire.visible and not g.life.fallen, "the next valley's castle stands upright, without smoke")
	g.day = 11; g.begin_day(); g.start_night(); await wait(0.2); g.light_tw.kill(); g.queue.clear(); for f in g.foes.duplicate(): f.queue_free()
	g.foes.clear(); g.state = g.NIGHT; g.dawn(); await wait(2.2); ok(g.state == g.OVER and named("On, without end") == g.hud.main_b, "twelve nights held: the run is won"); await press(g.hud.main_b); await wait(0.5); ok(await until(func(): return g.growth.choice != null, 30.0) and g.state == g.LAND and g.day == 12, "and it can go on, first with new land"); await chosen(); whole("day 13")
	ok(g.state == g.BUILD and g.hud.banner_title.text == "Day 13" and g.groups().size() > 0, "day 13 has a night to come"); Run.forget(); step = 5
