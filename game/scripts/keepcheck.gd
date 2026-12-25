extends RefCounted
## A valley by day: what was ordered is kept although nobody asks for it, a disk that takes nothing more is said and not kept quiet, the records survive the same, and three rules of the roads and the works. Called by runcheck.gd (c) at the end of its twentieth step, in a grown valley of several mornings.
static func run(c: Node) -> void:
	var g: Node3D = c.g; g.state = g.BUILD; g.hold(""); g.pick(g.NOWHERE); g.hud.nudge_t = 0.0; g.finish_orders(); g.catch_up()
	await by_day(c); await full_disk(c); records(c); fords(c); dead_end(c); await scrap(c)
static func gold() -> int: return Run.kept().get("now", {}).get("res", {}).get("gold", -1)
static func by_day(c: Node) -> void:
	var g: Node3D = c.g; g.res.gold = 700; g.run.keep(g.save()); g.res.gold = 710; g.keep_in = 0.15; await c.wait(0.6); c.ok(gold() == 710 and g.keep_in > g.KEEP - 1.0, "by day what is new is kept by itself, every %d seconds" % g.KEEP)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Run.file())); g.keep_in = 0.1; await c.wait(0.4); c.ok(gold() == -1, "as long as nothing is new nothing is written")
	g.res.gold = 720; g.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT); c.ok(gold() == 720, "another window comes to the front: kept"); g.res.gold = 730; await c.tap(KEY_ESCAPE); c.ok(g.hud.modal() and gold() == 730, "the pause menu opens: kept"); await c.tap(KEY_ESCAPE)
	g.workers = 3; for v: Vector2i in g.w.h: if g.why_not("raise", v) == "": g.use("raise", v); g.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT); c.ok(Run.kept().now.h[v] == g.w.h[v] and Run.kept().now.workers == 2, "land that was raised for nothing but a worker is something new too"); break
	var a := 1 << 40; for i in 3: g.res.gold = 733 - i; var b := Time.get_ticks_usec(); g.keep_new(); a = mini(a, Time.get_ticks_usec() - b)
	g.res.gold = 730; g.keep_new(); c.ok(a < 16000, "what is new is kept in %.1f ms" % (a / 1000.0))
	var t := Time.get_ticks_usec(); for i in 10: g.keep_new()
	t = (Time.get_ticks_usec() - t) / 10; c.ok(t < 8000, "to see that nothing is new takes %.2f ms" % (t / 1000.0)); g.state = g.NIGHT; g.res.gold = 1; g.keep_new(); g.keep_in = 0.0; c.ok(gold() == 730, "never in a night"); g.state = g.BUILD
## The place of the new file is taken by a folder with something in it: nobody can write there, as on a full disk.
static func block(at_: String) -> void: DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(at_ + ".tmp/full"))
static func unblock(at_: String) -> void:
	for x in ["/full", ""]: if DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(at_ + ".tmp" + x)): DirAccess.remove_absolute(ProjectSettings.globalize_path(at_ + ".tmp" + x))
static func full_disk(c: Node) -> void:
	var g: Node3D = c.g; var h: Hud = g.hud; g.res.gold = 740; block(Run.file()); c.ok(not g.put_aside() and g.run.lost and gold() == 730, "a disk that takes nothing more: the day that was kept before stays"); c.ok(Hud.NOT_KEPT in c.lines() and h.says_box.get_child_count() <= 3 and c.inside(h.says), "it stands under the faces: %s" % [c.lines()])
	h.announce("Night 3", "Defend the castle"); c.ok(h.big_low.text == Hud.NOT_KEPT, "and below the large words of morning and horn"); await c.tap(KEY_ESCAPE); await c.wait(0.1)
	for k in ["Save and leave", "Save and quit"]:
		var b: Button = c.button(k); var wide: float = h.window.size.x; b.pressed.emit(); await c.wait(0.1); c.ok(b.text == Hud.LOST and not g.leaving and b.get_minimum_size().x <= b.size.x and is_equal_approx(h.window.size.x, wide), "%s: the button asks first, and fits (%.0f of %.0f)" % [k, b.get_minimum_size().x, b.size.x])
		c.ok(h.safe(b), "a second press goes all the same")
	await c.tap(KEY_ESCAPE); unblock(Run.file()); g.keep_in = 0.1; await c.wait(0.5); c.ok(not g.run.lost and gold() == 740 and not Hud.NOT_KEPT in c.lines(), "there is room again: it is kept by itself, although nothing new was ordered")
	block(Run.file()); g.res.gold = 750; g.keep_in = 0.1; await c.wait(0.5); c.ok(g.run.lost and Hud.NOT_KEPT in c.lines(), "and that says it too when it fails"); unblock(Run.file()); Run.older = 7; c.ok(g.put_aside() and not g.run.lost and gold() == 750 and not Hud.NOT_KEPT in c.lines(), "there is room again: kept, and the words are gone"); c.ok(Run.older == 0, "the title no longer speaks of an old save once a new valley is kept")
static func put(at_: String, t: String) -> void: var f := FileAccess.open(at_, FileAccess.WRITE); f.store_string(t); f.close()
static func records(c: Node) -> void:
	c.tidy(); var f := Records.file(); Records.held(50, 3); Records.held(51, 2); var o := Records.read(); var begun: int = o.begun; var x := ConfigFile.new(); o.best = 9; for k: String in o: x.set_value("runs", k, o[k])
	x.save(f + ".tmp"); c.ok(Records.read().best == 9 and not FileAccess.file_exists(f + ".tmp") and Records.read().best == 9, "records written beside the old ones count, and take their place"); put(f + ".tmp", "[runs]\n\nbegun=77\nwon=5\n"); c.ok(Records.read().begun == begun, "cut short they do not"); DirAccess.remove_absolute(ProjectSettings.globalize_path(f + ".tmp"))
	block(f); Records.held(51, 8); Records.ended(51, 12, true); unblock(f); o = Records.read(); c.ok(o.last[-1] == [51, 2, false] and o.best == 9 and not Records.fell, "a full disk: the old ones stay"); Records.ended(51, 12, true); o = Records.read(); c.ok(o.last[-1] == [51, 12, true] and o.won == 1 and o.best == 12 and not o.open and Records.fell, "nights and win go down in one")
	put(f, ""); c.ok(Records.read().best == Run.kept().now.day, "an empty file: they begin with the kept run again"); c.tidy()
## A brook in a high valley, laid across their road by hand.
static func fords(c: Node) -> void:
	var g: Node3D = c.g; var road: Array = g.way(0).filter(func(u): return g.w.h[u] >= 0 and g.w.feat.get(u, "") == "" and not g.w.brook.has(u) and is_equal_approx(g.run.pace_on(u, false), 1.0)); var all: Array = g.way(0); var mid := road.filter(func(u): var at := all.find(u); return at > 0 and at < all.size() - 1 and all[at - 1] in road and all[at + 1] in road); var v: Vector2i = mid[mid.size() / 2]; var x: Dictionary = g.run.pieces[-1].extra; var was: Array = x.get("brook", []); x.brook = was + [v]; g.run.settle(g.w); var wade: float = Data.GIFTS.wade.pace; var pace := func() -> float: return g.run.pace_on(v, false)
	c.ok(is_equal_approx(pace.call(), wade) and is_equal_approx(g.run.pace_on(v, true), 1.0), "a ford at height %d: who walks is slowed to %d%%, who floats is not" % [g.w.h[v], roundi(wade * 100)]); c.ok(g.growth.about(v) == "Slows enemies", "and the hand says so"); var l: int = g.w.h[v]
	c.ok(g.why_not_dig("raise", v) == World.WATER and g.why_not_dig("lower", v) == World.WATER and g.w.h[v] == l, "nobody digs in it")
	g.run.muster(g.day + 1); var tried := 0
	for key: Array in g.run.haste:
		if Data.FOES[key[0]].climb != 1 or Data.FOES[key[0]].get("float", false): continue
		var p: Array = g.way(key[1], 1, false, key[2]); var i := p.find(v); if i > 0 and p[i - 1] in road and p[i + 1] in road: tried += 1; c.ok(g.run.haste[key][i] < maxf(g.run.haste[key][i - 1], g.run.haste[key][i + 1]) * 0.7, "tonight's %s wade through it" % Data.many(key[0]))
	c.ok(tried > 0, "somebody comes that way"); x.brook = was; g.run.settle(g.w)
## An old gate walled in on all sides but one: the stretches of the road meet there.
static func dead_end(c: Node) -> void:
	var g: Node3D = c.g; var w: World = g.w; var tried := 0; var worst := 0; var bad := []; g.towers.keys().map(func(k): g.remove(k)); g.catch_up()
	for gate in g.run.courses.size():
		var course: Array = g.run.courses[gate]
		for s: Array in course.slice(1):
			var old: Vector2i = s[0]; var near: Array = range(6).map(func(d): return Hex.next(old, d)).filter(func(u): return w.h.has(u) and not w.blocked(u))
			for open_: Vector2i in near:
				var wall: Array[Vector2i] = []; wall.assign(near.filter(func(u): return u != open_)); for u in wall: w.build([u] as Array[Vector2i])
				var had := w.laid; w.laid = {}          # as an old run finds it
				var plain := []; for q: Array in course: plain.append_array(w.path(q[0], q[1]).slice(1))
				var p := Run.walk(w, course); if p and plain.count(open_) > 1:
					tried += 1; var twice := {}; for u in p: twice[u] = true
					worst = maxi(worst, plain.size() + 1 - p.size()); if twice.size() != p.size() or p[0] != course[0][0] or p[-1] != course[-1][1] or range(1, p.size()).any(func(i): return Hex.dist(p[i - 1], p[i]) != 1): bad.append([gate, old, open_])
				w.clear(wall); w.laid = had
	c.ok(tried > 0 and bad.is_empty(), "%d walled-in old gates: nobody comes twice over the same hexagon, up to %d steps in and out saved %s" % [tried, worst, bad])
static func scrap(c: Node) -> void:
	var g: Node3D = c.g; var who: String = g.commander; var had: Array = g.skills; for k in Data.RES: g.res[k] = 900
	g.workers = 5; var x: Array = c.bot.offer("good", ["mangonel"]); g.use("mangonel", x[1], x[2]); g.finish_orders(); g.catch_up(); var t: Tower = g.towers.values()[-1]; g.pick(t.cell); c.ok(g.hud.down_b.text == "Undo (full refund)", "today's tower: %s" % g.hud.down_b.text); t.day = g.day - 1; g.hud.changed(); c.ok(g.hud.down_b.text == "Take down (60% back)", g.hud.down_b.text)
	g.commander = "thane"; g.skills = ["loot", "scrap"]; g.hud.inspect(); c.ok(g.hud.down_b.text == "Take down (90% back)", "with the Thane's Scrap: %s" % g.hud.down_b.text); Gamepad.on = true; g.hud.inspect(); c.ok(g.hud.down_b.text == "Hold: take down (90%)", "on the pad: %s" % g.hud.down_b.text); Gamepad.on = false; var gold_: int = g.res.gold; var paid: int = t.spent.gold; g.remove(t.cell); c.ok(g.res.gold == gold_ + int(paid * 0.9), "and so much comes: %d of %d" % [g.res.gold - gold_, paid])
	g.commander = who; g.skills = had; g.hud.changed(); await c.wait(0.1)
