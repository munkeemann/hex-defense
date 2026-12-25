extends "res://scripts/runshow.gd"
## tools/water.sh save: a run on the real disk, through the real game: kept by day, left in the middle of a night with a raft on the river, taken up again each time. The scene starts anew three times; `step` says how far we are.
static var step := 0
static var bad := 0
static var was := {}
func ok(what: bool, say: String) -> void: print("ok   " if what else "FAIL ", say); bad += int(not what)
func run() -> void:
	g = get_parent(); bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear(); step += 1
	for i in 20: await get_tree().process_frame
	match step:
		1: await begins()
		2: by_day()
		3: second_day()
		4: await by_night()
## All that must be the same on this night: who comes, one after the other, and by which way.
func tonight() -> Dictionary:
	var n: int = g.day + 1; var ways := []; for q: Array in g.groups(): if Data.FOES[q[1]].climb == Swim.SWIM: ways.append([q[1], q[2], q[4], g.way(q[4], Swim.SWIM), Swim.shore(g, q[4]), Swim.stands(g, q[4])])
	return {"day": n, "groups": g.groups().duplicate(true), "muster": g.run.muster(n).duplicate(true), "ways": ways, "towers": g.towers.keys(), "res": g.res.duplicate(), "hp": g.hp, "seed": g.run.seed_}
func same(when: String) -> void:
	var now := tonight(); var off := was.keys().filter(func(k): return now[k] != was[k]); ok(off.is_empty(), "%s: day %d, %d heads, %s: all as it was %s" % [when, now.day, now.muster.size(), now.ways.map(func(w): return "%d x %s over %d hexagons of water" % [w[1], w[0], w[4]]), off])
## Into the night until one of them swims, some way from where he came in.
func sail() -> bool:
	g.start_night(); if g.light_tw: g.light_tw.kill()
	g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.castle_cd = 1e9
	for i in 8000: g.step(0.05); if g.foes.any(func(f): return f.wet and f.i > 3): return true
	return false
func begins() -> void:
	if not g.run: Run.forget(); step = 0; g.anew({"seed": int(arg("seed", "2"))}); return
	Run.forget(); var n := 4; while n < 13:
		await day(n, false); if g.groups().any(func(q): return q[1] == arg("who", "orc_raft")): break
		n += 1
	was = tonight(); ok(not was.ways.is_empty(), "a day before a night by water"); ok(g.put_aside() and Run.kept().now.day == g.day and not Run.kept().night, "left by day: it lies on the disk, %d bytes" % FileAccess.get_file_as_bytes(Run.file()).size()); g.anew({"load": true})
func by_day() -> void:
	ok(g.state == g.BUILD, "taken up again by day"); same("by day"); ok(Swim.rivers(g, g.day).size() == was.ways.size(), "its blue way is there again")
	ok(sail(), "by night %d swim, the first at step %d of %d" % [g.foes.filter(func(f): return f.wet).size(), g.foes.filter(func(f): return f.wet)[0].i, g.foes.filter(func(f): return f.wet)[0].shore]); ok(Run.kept().night, "the file says that it is night"); g.anew({"load": true})
func second_day() -> void:
	ok(g.state == g.BUILD and g.foes.is_empty(), "left with them in the water: the day before comes back once"); same("the second try"); ok(sail(), "again they swim"); g.anew({"load": true})
func by_night() -> void:
	ok(g.state in [g.DUSK, g.NIGHT], "left once more: the night begins at once"); var l: Array = g.queue.map(func(q): return [q[1], q[2]]); var w_: Array = was.muster.map(func(q): return [q[1], q[2]]); ok(l == w_ and g.foes.is_empty() and g.landed == 0, "with the same %d heads in the same order" % l.size())
	if g.light_tw: g.light_tw.kill()
	g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.hp = 99999.0; var ashore := 0; var t := 0
	while g.state == g.NIGHT and t < 9000: g.step(0.05); t += 1; ashore = maxi(ashore, g.landed)
	ok(g.state != g.NIGHT and g.slain + g.through == g.total, "and it ends: %d slain, %d through of %d, %d came ashore from rafts, after %.0f s" % [g.slain, g.through, g.total, ashore, t * 0.05])
	Run.forget(); print("WATER failures: ", bad); get_tree().quit(mini(bad, 1))
