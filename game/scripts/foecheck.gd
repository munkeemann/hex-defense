extends "res://scripts/hitshow.gd"
## Flying, stealthed, armored, healing, raising: does each do what its card says, with and without the tower that has the answer? tools/foes.sh
func go() -> void:
	g = get_parent(); await frames(3)
	if g.run: plans(); watcher(); print("FOES failures: ", bad); g.leave(mini(bad, 1)); return
	g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); g.quiet = true; g.fx.quiet = true; road = g.way(0)
	in_the_air(); over_all(); unseen_(); armor(); shaman(); necromancer(); await seen_()
	print("FOES failures: ", bad); get_tree().quit(mini(bad, 1))
func near_(a: float, b: float, much := 0.01) -> bool: return absf(a - b) < much
func idle(secs: float) -> void:
	for x: Tower in g.towers.values(): x.cool = 99.0; x.wind = -1.0
	for i in roundi(secs * 20): g.step(0.05)
func fresh() -> void: clear(); g.fallen.clear(); g.castle_cd = 1e9; fight()
func lost(f: Foe) -> float: return f.full - f.hp
## Somebody in the air right over this hexagon, who hangs there.
func up(kind: String, v: Vector2i, hp := 100.0) -> Foe:
	var f := Foe.new(); g.add_child(f); var way: Array[Vector2i] = [v, v]; f.setup(kind, way, hp); f.lane = 0.0; f.frozen = 1e9; f.reels = true; f.place(g); g.foes.append(f); return f
func strikes(id: String, kind: String, secs := 9.0) -> float:
	fresh(); var t := raise(id, ground(id)); var in_ := reach(t); if in_.is_empty(): return -1.0
	var f := up(kind, road[in_[in_.size() / 2]]) if Data.FOES[kind].has("fly") else one(kind, in_[in_.size() / 2], 0.5, 100.0); f.frozen = 1e9; f.reels = true; var n := roundi(secs * 20)
	for i in n: g.step(0.05)
	return lost(f)
func in_the_air() -> void:
	for id: String in Commanders.ALL.marshal.towers if Commanders.ALL.marshal.has("towers") else Data.TOWER_IDS:
		if Data.TOWERS[id].kind in ["axe", "spit", "rocket", "vent", "lava", "flame", "pour", "summon"]: continue          # (the forge has checks of its own)
		var can: bool = Traits.answers(id, "air"); var a := strikes(id, "harpy"); var o := strikes(id, "orc"); ok(o > 0.0 and (a > 0.0) == can, "%s and a harpy: %.0f, an orc %.0f" % [id, a, o])
	# what strikes a whole place: the harpy over the orc is not even shaken
	for id in ["mangonel", "trebuchet", "knight", "colossus", "ballista"]:
		fresh(); var t := raise(id, ground(id)); var in_ := reach(t); var at: int = in_[in_.size() / 2]; var o := one("orc", at, 0.5, 100.0); o.frozen = 1e9; var h := up("harpy", road[at]); h.frozen = 0.0; h.speed = 0.0; g.quiet = false; g.fx.quiet = false; g.fx.jolts.clear(); var cold := false
		for i in 160: g.step(0.05); cold = cold or h.frozen > 0.0 or h.slow > 0.0 or g.fx.jolts.has(h.get_instance_id()) or h.reel_end > 0.0
		g.quiet = true; g.fx.quiet = true; ok(lost(o) > 0.0 and lost(h) == 0.0 and not cold, "%s shakes the orc and leaves the harpy above him alone" % id)
## One whole flight: straight, over a ridge, over a hole.
func over_all() -> void:
	fresh(); g.night_t = 0.0; var way: Array = g.way(0, Flight.FLY); var steps := range(1, way.size()).all(func(i): return Hex.dist(way[i - 1], way[i]) == 1); var a := Hex.centre(way[0]); var b := Hex.centre(way[-1]); var off := 0.0
	for v in way: off = maxf(off, absf((Hex.centre(v) - a).cross((b - a).normalized())))
	ok(steps and off < 1.1 and Hex.dist(way[-1], g.w.land.castle) == 2, "%d hexagons in a row, never more than %.2f beside the line, up to the walls" % [way.size(), off])
	g.queue = [[INF, "harpy", 0]]; ok(not g.routes_on(0).any(func(k): return k[1] == Flight.FLY), "no road of theirs lies on the ground")
	var kept: Dictionary = g.w.h.duplicate(); var hole: Vector2i = way[way.size() / 3]; var ridge: Vector2i = way[way.size() / 2]; g.w.h.erase(hole); g.w.h[ridge] = 6; g.w._ways.clear()
	Foe.bare = false; var f := Foe.new(); g.add_child(f); f.setup("harpy", g.way(0, Flight.FLY), 100.0); f.place(g); g.foes.append(f)
	var least := INF; var jump := 0.0; var was := f.at; var crossed := {}; var hp: float = g.hp; var t := 0.0
	while g.foes and t < 90.0:
		g.step(0.05); t += 0.05; if f.dead: break
		crossed[f.cell] = true; var y: float = maxf(g.w.h.get(Hex.at(f.at.x, f.at.z), -1) * Hex.LEVEL, Hex.WATER); least = minf(least, f.at.y - y); jump = maxf(jump, absf(f.at.y - was.y)); was = f.at
	ok(crossed.has(hole) and crossed.has(ridge) and least > 1.2, "over the hole and over the ridge, never lower than %.2f above the ground" % least); ok(jump < 0.30, "and softly up and down: %.2f at most in a twentieth of a second" % jump)
	ok(g.through == 1 and near_(hp - g.hp, Data.FOES.harpy.hit) and t < way.size() * 1.75 / 1.5 + 4.0, "it strikes the castle after %.0f s" % t); g.w.h = kept; g.w._ways.clear(); g.through = 0
	# a tower in their way: over its roof, and down again
	fresh(); way = g.way(0, Flight.FLY); var spot: Array = []
	for v in way.slice(4, way.size() - 4): if spot.is_empty() and g.w.why_here("archer", v) == "": spot = [v, 0]
	var roof: Tower = raise("archer", spot); roof.tall = 8.0; g.w._stale(); f = Foe.new(); g.add_child(f); f.setup("harpy", g.way(0, Flight.FLY), 100.0); f.i = way.find(spot[0]); f.s = 0.5; f.cell = spot[0]; f.lane = 0.0; f.place(g); g.foes.append(f)
	ok(f.at.y > roof.position.y + roof.tall + 0.3, "over the roof of a tower, not through it: %.2f above it (it is %.1f high)" % [f.at.y - roof.position.y - roof.tall, roof.tall])
	# who shoots straight at a flyer and at what moves
	fresh(); f = Foe.new(); g.add_child(f); f.setup("harpy", way, 100.0); f.i = 4; f.s = 0.2; f.cell = way[4]; f.lane = 0.0; f.place(g); g.foes.append(f); var to: Vector3 = g.will_be(f, 1.5); for i in 30: g.step(0.05)
	ok(Vector2(to.x - f.at.x, to.z - f.at.z).length() < 0.3 and absf(to.y - f.at.y) < 0.4, "where it will be is known: %.2f beside it" % to.distance_to(f.at)); g.quiet = true
func unseen_() -> void:
	fresh(); var far := road.size() / 4; var f := one("sneak", far, 0.5, 100.0); f.frozen = 1e9; g.step(0.05); ok(f.hidden, "nobody sees a sneak far out"); f.i = road.size() - 1; f.cell = road[f.i]; g.step(0.05); ok(not f.hidden, "before the castle everybody does")
	ok(strikes("archer", "sneak") == 0.0 and strikes("archer", "orc") > 0.0, "archers do not see him")
	ok(strikes("pikes", "sneak") > 0.0 and strikes("frost", "sneak") > 0.0 and strikes("spire", "sneak") > 0.0, "pikes, frost and the spire do")
	fresh(); var a := raise("archer", ground("archer")); var in_ := reach(a); f = one("sneak", in_[in_.size() / 2], 0.5, 100.0); f.frozen = 1e9; for i in 60: g.step(0.05)
	var before := lost(f); a.knows.sight = true; a.alone = false; for i in 60: g.step(0.05)
	ok(before == 0.0 and lost(f) > 0.0, "with a lantern the archers see him as well")
	fresh(); var m := raise("mangonel", ground("mangonel")); in_ = reach(m); f = one("sneak", in_[in_.size() / 2], 0.5, 100.0); f.frozen = 1e9; for i in 120: g.step(0.05)
	var alone_ := lost(f); var o := one("orc", in_[in_.size() / 2], 0.5, 100.0); o.frozen = 1e9; m.alone = false; for i in 120: g.step(0.05)
	ok(alone_ == 0.0 and lost(f) > 0.0, "no stone is aimed at him, one that falls beside him hurts him")
	fresh(); a = raise("archer", ground("archer")); in_ = reach(a); f = one("sneak", in_[in_.size() / 2], 0.5, 100.0); f.frozen = 1e9; for i in 20: g.step(0.05)
	var slept := a.alone; var man := Drill.Man.new(); g.add_child(man); man.foe = f; f.duel = man; for i in 60: g.step(0.05)
	ok(slept and not f.hidden and lost(f) > 0.0, "a soldier bumps into him: the tower that slept wakes and shoots: %.0f" % lost(f)); f.duel = null; man.free()
	# what it costs: a hundred of them and forty towers
	fresh(); var l := []; for i in 100: l.append(one("sneak", 1 + i % (road.size() - 3), 0.5, 100.0))
	var spots: Array = g.w.h.keys().filter(func(v): return g.w.why_here("archer", v) == "" and not v in road).slice(0, 40); for v in spots: raise("archer", [v, 0]).knows.sight = true
	var all_ := []; for i in 100: var t0 := Time.get_ticks_usec(); Traits.look(g); all_.append(Time.get_ticks_usec() - t0)
	all_.sort(); var t: int = all_[50]; ok(t < 400, "a hundred sneaks and %d towers that see: %d us a step" % [spots.size(), t])
func armor() -> void:
	fresh(); var f := one("ironclad", 5, 0.5, 1000.0); var t := raise("archer", ground("archer")); g.strike(f, 100.0, t); ok(near_(lost(f), 35.0), "armor leaves %.0f of 100" % lost(f)); g.strike(f, 100.0, null); ok(near_(lost(f), 70.0), "the castle's bowmen do not break it")
	g.strike(f, 100.0, null, true); ok(near_(lost(f), 170.0), "the angel does"); t.knows.armor = true; g.strike(f, 100.0, t); ok(near_(lost(f), 270.0), "Bodkin Points do"); t.knows.erase("armor"); f.bare_for = 1.0; g.strike(f, 100.0, t); ok(near_(lost(f), 370.0), "and while it hangs open everybody does"); idle(1.2); var was := lost(f); g.strike(f, 100.0, t); ok(near_(lost(f) - was, 35.0), "then it is closed again")
	# what still waits for somebody along his way is reckoned for his sort
	fresh(); raise("archer", ground("archer")); raise("pikes", ground("pikes")); g.waits.clear(); var got := []; for k in ["orc", "ironclad", "harpy"]: got.append(g.what_waits(up(k, road[1]) if k == "harpy" else one(k, 0))[2][0] * Data.FOES[k].speed / Data.FOES.orc.speed)
	ok(got[0] > 0.0 and near_(got[1], got[0] * Data.ARMOR, got[0] * 0.02) and got[2] == 0.0, "archers and pikes before them: %.0f for an orc, %.0f for an ironclad, %.0f for a harpy" % got); g.waits.clear()
func shaman() -> void:
	fresh(); var s := one("shaman", 8, 0.5); var o := one("orc", 9, 0.5, 10.0); var far := one("orc", 14, 0.5, 10.0); for x: Foe in [s, o, far]: x.speed = 0.0; x.hp *= 0.5
	idle(3.4); var got := (o.hp / o.full - 0.5) / Data.FOES.shaman.heals.share; ok(near_(got, roundf(got), 0.02) and got > 0.9 and got < 2.1, "the orc beside him gets %d%% of his health back" % roundi(100 * (o.hp / o.full - 0.5))); ok(near_(far.hp, far.full * 0.5) and near_(s.hp, s.full * 0.5), "one further away nothing, nor he himself")
	o.hp = o.full; idle(3.5); ok(o.hp <= o.full, "nobody gets more than he had"); s.frozen = 9.0; o.hp = o.full * 0.5; idle(4.0); ok(near_(o.hp, o.full * 0.5), "in the ice he heals nobody")
func necromancer() -> void:
	fresh(); g.total = 0; var gold: int = g.res.gold; var n := one("necromancer", 8, 0.5, 50.0); n.speed = 0.0; var l := []
	for i in 20: l.append(one("goblin", 9 if i < 16 else 14, 0.1 + 0.04 * i))
	for x: Foe in l: x.speed = 0.0
	idle(0.1); for x: Foe in l: x.hurt(1e6, g)
	ok(g.fallen.size() == 20, "twenty lie there"); var paid: int = g.res.gold - gold; idle(7.0); var up_: Array = g.foes.filter(func(x): return x.kind == "skeleton")
	ok(up_.size() in [2, 3] and up_.all(func(x): return Hex.dist(x.cell, n.cell) <= 6 and x.path == road), "after 7 s %d of them stand again and walk their road" % up_.size()); ok(g.total == up_.size() and g.risen == up_.size(), "they count for the night"); idle(4.0); ok(g.fallen.is_empty(), "whoever has lain too long stays down")
	for i in 40:
		for x: Foe in g.foes.duplicate(): if x.kind == "skeleton": x.hurt(1e6, g)
		var y := one("goblin", 9); y.speed = 0.0; y.hurt(1e6, g); idle(1.2)
	ok(n.raised == Data.FOES.necromancer.raises.most, "%d, then his strength is gone" % n.raised); ok(g.res.gold - gold - paid == 40 * Data.FOES.goblin.gold, "skeletons leave no gold")
	# a night ends when the last skeleton has gone
	fresh(); n = one("necromancer", 8); var y := one("goblin", 9); n.speed = 0.0; n.chant = 9.0; y.hurt(1e6, g); idle(0.1); g.queue.clear(); n.hurt(1e6, g); idle(0.1); var left: int = g.foes.size(); var day: int = g.day; ok(left == 1 and g.state == g.NIGHT, "he falls, his skeleton walks on and the night with it"); g.foes[0].hurt(1e6, g); g.step(0.05); ok(g.state != g.NIGHT and g.day == day + 1, "with it the night ends")
	g.day = day; g.state = g.NIGHT
	# a necromancer that ends at the gate leaves the night to its skeletons as well
	fresh(); n = one("necromancer", 8); y = one("goblin", 9); n.chant = 9.0; y.hurt(1e6, g); idle(0.1); g.queue.clear(); n.hurt(1e6, g); g.hp = 50.0; var hp: float = g.hp; for i in 4000: if g.state == g.NIGHT: g.step(0.05)
	ok(g.day == day + 1 and near_(hp - g.hp, Data.FOES.skeleton.hit, 10.1), "or it reaches the castle, and then it ends too"); g.day = day
	fresh(); y = one("orc", 9); y.rises = 1; y.hurt(1e6, g); idle(0.2); ok(not y.dead and y.frozen > 0.0 and y._tint != 2, "an orc that stands up again wears no crust of ice")
	var lie := []; var wet: Vector2i = road.slice(13).filter(func(v): return not g.w.land.under.has(v))[0]; var lay: int = g.w.h[wet]
	for deep: int in [lay, -2]: fresh(); n = one("necromancer", 8); n.speed = 0.0; g.w.h[wet] = deep; one("lich", 10).hurt(1e6, g); one("orc", 10).hurt(1e6, g); lie.append(g.fallen.size())
	g.w.h[wet] = lay; ok(lie == [2, 1], "a lich that falls before deep water cannot be raised, before dry land he can: %s" % [lie])
## With models and effects: hidden ones look hidden, and nothing is left behind.
func seen_() -> void:
	g.quiet = false; g.fx.quiet = false; fresh(); var kinds := Data.FOES.keys(); for i in kinds.size(): var f := one(kinds[i], 3 + i, 0.5, 10.0) if not Data.FOES[kinds[i]].has("fly") else up(kinds[i], road[3 + i], 10.0); f.hp *= 0.6
	raise("spire", ground("spire")); raise("mangonel", ground("mangonel")); raise("archer", ground("archer")); for i in 200: g.step(0.05); if i % 20 == 0: g.draw_bars(); await frames(1)
	for x: Tower in g.towers.values(): x.knows.erase("sight")          # nobody sees them any more: now they have to look like air
	var sly: Array = g.foes.filter(func(x): return x.sneaks); for i in sly.size(): sly[i].i = 2 + i; sly[i].s = 0.5; sly[i].cell = sly[i].path[2 + i]
	g.step(0.05); g.draw_bars()
	var s: Array = g.foes.filter(func(x): return x.hidden); ok(s.size() == 2 and s.all(func(x): return x.skin.all(func(m): return m.material_override == Foe.unseen)) and g.foes.filter(func(x): return not x.hidden).all(func(x): return x.skin.all(func(m): return m.material_override != Foe.unseen)), "%d hidden ones are air, all others are not" % s.size())
	for x: Tower in g.towers.values(): x.knows.sight = true; for f: Foe in s: x.cells[f.cell] = 0
	g.step(0.05); ok(s.all(func(x): return not x.hidden and x.skin.all(func(m): return m.material_override == null) and x.skin.any(func(m): return m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON)), "seen again they are solid, with a shadow")
	var sly_: Foe = s[0]; sly_.hidden = true; sly_.cloak(true); sly_.hurt(1e9, g); ok(sly_.dead and sly_.skin.all(func(m): return m.material_override == null) and sly_.skin.any(func(m): return m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON), "who dies unseen is seen to fall, with his shadow")
	warned()
	for x: Foe in g.foes.duplicate(): x.hurt(1e9, g)
	for i in 90: await frames(1)
	clear(); await frames(3); g.quiet = true
## By day: what is missing stands under the faces, also in the first valley, and goes when the tower stands; and who answers a trait is one of this commander's.
func warned() -> void:
	clear(); var day: int = g.day; g.day = 2; g.state = g.BUILD; g.hud.foes_panel(); var text_ := func() -> String: return " ".join(g.hud.says_box.get_children().map(func(c): return c.text if c is Label else ""))
	var first: String = text_.call()
	ok(g.hud.note_b.visible and g.hud.note_l.text == first and first == "No answer yet: Armored, Stealthed", "the first valley, third day: %s" % first); raise("mangonel", ground("mangonel")); g.hud.changed(); var then: String = text_.call(); raise("pikes", ground("pikes")); g.hud.changed()
	ok(then == "No tower sees stealthed" and not g.hud.note_b.visible, "a mangonel: %s; pikes as well: nothing" % then)
	for who: String in Commanders.ORDER:
		Commanders.now = who; var names: Array = Commanders.towers().map(Data.short); var wrong := []; var none := []
		for k: String in Data.FOES:
			var l: String = g.hud.answered_by(k) + ("," + g.hud.weak_to(Data.FOES[k]) if Data.FOES[k].has("weak") else ""); for q in ANSWERS: l = l.replace(q, "")
			for n in l.split(",", false): if not n.strip_edges() in names: wrong.append([k, n])
			if Data.traits(k).any(func(x): return Data.TRAITS.has(x)) and g.hud.answered_by(k).get_slice(": ", 1) == "": none.append(k)
		ok(wrong.is_empty() and none.is_empty(), "%s: every tip names towers of his own %s%s" % [who, wrong, none])
	Commanders.now = g.commander; clear(); g.day = day; g.state = g.NIGHT
const ANSWERS := ["Hit by: ", "Broken by: ", "Seen by: ", "Weak to: ", "Best: "]
## Growing valleys: who comes when.
func plans() -> void:
	var first: Dictionary = Data.RUN.first; var early := []; var many := []; var crowd_ := []; var come := {}; var none := []; var most := {}
	for sd in range(1, 61):
		g.run.seed_ = sd; g.run.past = []; g.run._plans.clear(); var met := {}
		for n in range(1, 13):
			g.run._plans.clear(); var p: Dictionary = g.run.plan(n); g.run.past.append(p.mood); var new := []
			for q: Array in p.groups:
				if first[q[1]] > n and q[1] != "troll" and q[1] != "wolf_rider": early.append([sd, n, q[1]])
				if not met.has(q[1]) and not q[1] in new and (q.size() < 8 or q[7] == ""): new.append(q[1])
			if sd <= 6 and new and n > 2: print("     valley %d, night %d, %s: first %s" % [sd, n, p.mood, new])
			var kinds := {}; for q: Array in p.groups: kinds[q[7] if q.size() > 7 else q[1]] = true
			if kinds.size() > 6: crowd_.append([sd, n, kinds.keys()])
			for k in new: met[k] = true; come[k] = come.get(k, 0) + 1
			if new.filter(func(k): return not k in ["goblin", "orc"]).size() > 2 + int(p.twist == "pack"): many.append([sd, n, new])
			var c := 0; for q: Array in p.groups: c += q[2]
			most[p.mood] = maxi(most.get(p.mood, 0), c)
		if not met.has("harpy") and not met.has("wyvern") or not met.has("ironclad") and not met.has("juggernaut") or not met.has("sneak") and not met.has("shade"): none.append(sd)
	ok(crowd_.is_empty(), "never more than six faces in the panel %s" % [crowd_.slice(0, 2)]); ok(early.is_empty(), "nobody comes before his night %s" % [early.slice(0, 4)]); ok(many.is_empty(), "never more than two new ones in a night %s" % [many.slice(0, 4)]); print("     in how many of 60 valleys each comes: ", come); print("     most in one night: ", most); ok(none.size() <= 6, "flyers, armor and stealth in nearly every valley; not all three in %d: %s" % [none.size(), none])
	ok(["harpy", "wyvern", "ironclad", "juggernaut", "sneak", "shade", "shaman", "necromancer", "champion"].all(func(k): return come.get(k, 0) >= 12), "each of the nine comes in at least every fifth")
## The playing bot looks up: before a night with many on foot and a few in the air it builds a tower that strikes them on their line, for the fair one too, on most evenings.
func watcher() -> void:
	var sky := 0; var tried := 0; g.hud.begin(); g.day = 3; g.begin_day(false)
	for sd in 8:
		for t: Tower in g.towers.values(): g.remove(t.cell)
		g.run.plan(4).groups = [[0.0, "goblin", 60, 0.75, 0], [5.0, "harpy", 4, 0.8, 0]]; g.workers = 3; g.res.merge({"gold": 400, "wood": 200, "stone": 100, "mana": 100}, true)
		var b: Node = load("res://scripts/bot.gd").new(); b.g = g; b.rng.seed = sd; var ids: Array = Commanders.towers().filter(func(id): return Data.tier(id) <= g.rank); b.look("fair", ids); if b.bare().size() != 1: bad += 1; print("FAIL one bare line in the sky: ", b.bare().size())
		b.skyward("fair", ids); tried += 1; sky += int(b.bare().is_empty()); b.free()
	ok(sky >= 4, "a fair bot sees to a bare line in the sky on %d of %d evenings" % [sky, tried])
