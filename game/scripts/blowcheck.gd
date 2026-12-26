extends "res://scripts/hitshow.gd"
## Does every pick do what its card says? tools/blows.sh: each effect alone on a road, then every pick of every tower for a few seconds with and without effects.
var t: Tower
func go() -> void:
	g = get_parent(); await frames(3); g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); loud(false)
	if "--only=share" in OS.get_cmdline_user_args(): await share(); print("BLOWS failures: ", bad); get_tree().quit(mini(bad, 1)); return
	await share(); numbers(); archers(); await seen_archers(); fire(); oil(); spear(); squire(); animals(); stops(); again(); spoils(); neighbours(); wise(); same(); await seen()
	print("BLOWS failures: ", bad); get_tree().quit(mini(bad, 1))
func loud(on: bool) -> void: g.quiet = not on; g.fx.quiet = not on
func near_(a: float, b: float, much := 0.01) -> bool: return absf(a - b) < much
## A tower by the road with these picks, and nobody there yet.
func stand(id: String, picks := []) -> Tower:
	clear(); t = raise(id, ground(id)); learn(t, picks); Blows.clear(g); fight(); return t
func learn(x: Tower, picks: Array) -> void: x.lvl = 1 + picks.size(); x.picks = picks; x.aim_cells(g.w); Blows.blessings(g)
func foe(kind := "orc", hp := 100.0) -> Foe: var l := reach(t); return one(kind, l[l.size() / 2], 0.5, hp)
func lost(f: Foe) -> float: return f.full - f.hp
func hit(f: Foe, n := 10.0) -> float: var was := f.hp; g.strike(f, n, t); return was - f.hp
## So many seconds pass and no tower strikes.
func idle(secs: float) -> void:
	for x: Tower in g.towers.values(): x.cool = 99.0; x.wind = -1.0
	for i in roundi(secs * 20): g.step(0.05)
## A tower that takes this share of health with every blow, or gnaws at them so.
func biter(share_: float, gnaw_ := []) -> Tower:
	stand("archer"); t.law = {"bite": share_}; if gnaw_: t.law.gnaw = gnaw_
	t.busy = true; return t
## So many seconds of a hail of blows that hurt by their share alone: how long until he falls, 99 if he does not.
func hail(f: Foe, every: float, secs := 60.0) -> float:
	var s := 0.0; var next := 0.0; f.speed = 0.0
	while s < secs:
		if next <= 0.0: g.strike(f, 0.001, t); next += every
		if f.dead: return s
		g.step(0.05); t.cool = 99.0; next -= 0.05; s += 0.05
	return 99.0
func with_(kind: String, hp: float) -> Foe: var f := foe(kind); f.hp = hp; f.full = hp; return f
## A share of health (Blows.bite): the one rule for every tower that has it.
func share() -> void:
	biter(0.03); var f := with_("troll", 1000.0); ok(near_(hit(f), 40.0), "share: 10 damage and 3%% take %.1f from a troll of 1000" % lost(f)); f = with_("juggernaut", 1000.0); hit(f); ok(near_(lost(f), 33.5), "armor weakens the blow, not the share: %.1f" % lost(f))
	f = with_("goblin", 30.0); hit(f); ok(near_(lost(f), 10.9), "to a goblin of 30 it is %.1f more" % (lost(f) - 10.0)); f = with_("troll", 1000.0); f.tag = "boss"; hit(f); ok(near_(lost(f), 25.0), "a king loses half the share, never nothing: %.1f" % (lost(f) - 10.0))
	f = with_("troll", 1000.0); f.woes.mark = [1.2, 9.0]; hit(f); ok(near_(lost(f), 42.0), "marks make the blow harder, not the share"); f = with_("troll", 1000.0); f.shield = 1; hit(f); ok(lost(f) == 0.0, "a shield stops both"); f = with_("troll", 1000.0); t.dealt = 0.0; t.bitten = 0.0; hit(f); ok(near_(t.dealt, 40.0) and near_(t.bitten, 30.0), "and it is the tower's doing")
	f = with_("troll", 1000.0); f.hp = 20.0; hit(f, 1.0); ok(f.dead, "it can fell him")
	f = with_("troll", 1e6); for i in 40: g.strike(f, 0.001, t)
	ok(near_(lost(f), 150000.0, 1.0), "forty blows at once: %d%% of him, no more" % roundi(100 * lost(f) / f.full))
	var far := []; for hp: float in [500.0, 5e4, 5e6]: far.append(snappedf(hail(with_("troll", hp), 0.7), 0.05))
	ok(far.max() - far.min() < 0.06 and far[0] > 17.0 and far[0] < 26.0, "one tower, 3%% every 0.7 s: a troll of 500, 50,000 and 5,000,000 falls after %s s" % [far])
	var many_ := hail(with_("troll", 5e4), 0.05); var king := with_("troll", 5e4); king.tag = "boss"; var his := hail(king, 0.05); ok(many_ > 16.0 and many_ < 18.0 and his > 33.0 and his < 38.0, "fourteen such towers at once: %.1f s; a king %.1f s" % [many_, his])
	biter(0.0, [0.02, 4.0]); f = with_("troll", 1000.0); f.speed = 0.0; g.strike(f, 0.001, t); idle(6.0); ok(near_(lost(f), 80.0, 0.5) and not f.woes.has("gnaw"), "gnaw: 2%% a second for 4 s, then it is over: %.1f" % lost(f))
	var other := raise("archer", ground("archer", 0.4)); other.law = {"gnaw": [0.01, 4.0]}; other.busy = true; f = with_("troll", 1000.0); f.speed = 0.0; g.strike(f, 0.001, t); g.strike(f, 0.001, other); idle(6.0); ok(near_(lost(f), 80.0, 0.5), "of two only the worse one bites: %.1f" % lost(f))
	var law_ := {}; Tower.add(law_, {"bite": 0.02}); Tower.add(law_, {"bite": 0.01, "gnaw": [0.01, 3.0]}); Tower.add(law_, {"gnaw": [0.0, 2.0]}); ok(near_(law_.bite, 0.03, 1e-6) and law_.gnaw == [0.01, 5.0], "picks and decrees add up"); ok(Choices.numbers(Data.TOWERS.archer, law_).slice(-2) == [["bite", "Health"], ["gnaw", "Health/s"]] and Choices.shown(t, {"law": law_}, "bite") == "-3%" and Choices.sign_of({"does": {"bite": 0.02, "dmg": 1.1}}) == "bite", "and the window says -3%")
	biter(0.04); loud(true); f = with_("troll", 1000.0); f.seen = true; var before: int = g.fx.get_child_count(); hit(f); ok(f.gone > 0.03 and g.fx.get_child_count() > before and f.lost == 0.0, "one sees it: the piece in his bar, the number over him"); g.foes.assign([f]); f.woes.clear(); var x := Woes.of(g); for i in 60: x._process(0.05)
	ok(f.gone == 0.0, "and it goes out again"); loud(false); clear(); await frames(1)
func numbers() -> void:
	stand("archer", ["b", "a", "b"]); ok(near_(hit(foe()), 10) and near_(hit(foe("harpy")), 20), "vs: the Falcon Bow strikes flyers twice as hard, nobody else"); ok(t.base_range() == int(Data.TOWERS.archer.range) + 2 and t.knows.has("sight"), "the Longbow reaches one further, the Lookout sees"); hit(foe("ironclad")); ok(near_(hit(foe("ironclad")), 3.5), "without Bodkin Bows armor holds"); stand("archer", ["b", "b"]); ok(near_(hit(foe("ironclad")), 10), "with them it does not")
	stand("ballista", ["a", "b", "a"]); var king := foe("orc"); king.tag = "boss"; ok(near_(hit(foe("troll")), 20) and near_(hit(king), 20) and near_(hit(foe()), 10), "vs: Giant Slayer knows trolls and any king")
	var f := foe(); hit(f); ok(near_(f.rate(), 0.75) and near_(f.slow, 1.5) and f.woes.has("tar"), "slow without frost: Barbed Bolts leave %d%% of his pace for %.1f s, and no crust of ice" % [roundi(f.rate() * 100), f.slow])
	stand("ballista", ["a", "a", "b"]); f = foe(); ok(near_(hit(f), 20) and near_(hit(f), 10) and near_(hit(foe()), 20), "first: only the first blow on each counts twice"); f = foe(); f.shield = 1; hit(f); ok(near_(hit(f), 20), "and one that a shield has stopped was none")
	stand("frost", ["a", "a", "b"]); f = foe(); hit(f); ok(near_(hit(f), 11.5), "mark: Brittle Ice, 15% more"); var was := f.hp; g.strike(f, 10.0, null); ok(near_(was - f.hp, 11.5), "from everyone, the castle's bowmen too"); idle(2.1); ok(near_(hit(f, 1.0), 1.0), "for two seconds"); ok(near_(t.slow(), 0.55) and near_(t.dmg(), 4.0 * 2.8 * 5.0), "Deep Cold, Ice Lances")
	stand("mangonel", ["a", "a", "b"]); f = foe("ironclad"); f.hp = 9999; was = hit(f); ok(f.bare_for > 3.9, "sunder: Shatter Stones take his armor for 4 s"); f = foe("ironclad"); g.strike(f, 10.0, null); ok(near_(lost(f), 3.5), "whoever cannot break it does 35%"); hit(f); was = f.hp; g.strike(f, 10.0, null); ok(near_(was - f.hp, 10.0), "now he does all of it"); idle(4.1); was = f.hp; Blows.sear(g, null, f, 1.0); g.strike(f, 10.0, null); ok(near_(was - f.hp, 3.5), "and after 4 s it is back")
	stand("trebuchet", []); var far := Glyph.blind_of(g.w, t.id, t.foot, t.side, t.base_range()).size(); var sees := t.cells.size(); learn(t, ["b", "a"]); ok(t.near() == 2 and t.cells.size() > sees and Glyph.blind_of(g.w, t.id, t.foot, t.side, t.base_range(), t.law).size() < far, "near: Short Arm sees closer"); learn(t, ["a"]); ok(near_(t.splash(), 2.9), "splash: Great Boulders")
	stand("mangonel", []); sees = t.cells.size(); learn(t, ["a", "b"]); ok(Glyph.drawn("mangonel", 0, 5, t.law).sees.size() > Glyph.drawn("mangonel", 0, 5).sees.size(), "and the small picture in the panel shows it"); ok(t.arc() == 120 and t.cells.size() > sees, "arc: Swivel Base, %d hexagons instead of %d" % [t.cells.size(), sees])
	stand("bastion", ["a"]); ok(t.many() == 5, "many: a fifth crossbow"); for i in 6: foe()
	t.target = g.foes[0]; g.tower_fires(t); ok(g.shots.size() == 5, "and it shoots: %d quarrels" % g.shots.size())
	stand("spire", ["a"]); for i in 9: foe()
	t.target = g.foes[0]; g.tower_fires(t); ok(g.foes.filter(func(x): return lost(x) > 0).size() == 8, "chain: Forked Lightning leaps to %d" % g.foes.filter(func(x): return lost(x) > 0).size())
	stand("cathedral", ["a", "a", "a"]); f = foe("troll", 900.0); t.held = f; t.heat = 99.0; t.target = f; g.tower_fires(t); t.heat = 99.0; ok(near_(lost(f), t.dmg() * 10.0, 0.5), "hotter: White Fire at ten times")
	stand("knight", ["a"]); f = foe(); var o: Foe = null; for i in reach(t): if road[i] != f.cell and not o: o = one("orc", i, 0.5, 100.0)
	t.target = f; g.tower_fires(t); ok(o and near_(lost(o), lost(f)), "sweep: Broad Sweep, all the same")
	stand("colossus", []); sees = t.cells.size(); learn(t, ["a"]); ok(t.cells.size() > sees, "reach: Long Stride, %d hexagons instead of %d" % [t.cells.size(), sees])
	stand("frost", []); var cold := t.slow(); learn(t, ["a"]); var deep := t.slow(); Tower.laws = [Data.DECREES.winter]; learn(t, []); var decreed := t.slow(); learn(t, ["a"]); var both := t.slow(); var word := Choices.shown(t, {}, "slow"); Tower.laws = []
	ok(near_(deep, 0.55) and near_(decreed, 0.55) and near_(both, 0.43) and word == "57%", "slow: the frost leaves %.2f of his pace, with Deep Cold %.2f, with Deep Winter %.2f, with both %.2f, and its window says %s" % [cold, deep, decreed, both, word])
	var same_ := []; for id: String in Ups.STEPS: for i in 3: for p: String in Ups.PICKS: for k: String in Ups.row(id, i, p).get("does", {}).get("can", []): if k in Data.TOWERS[id].get("can", []): same_.append([id, Ups.row(id, i, p).name, k])
	ok(same_.is_empty(), "no pick sells an answer its tower has from the first level: %s" % [same_]); stand("axes", ["a", "a"]); ok(near_(hit(foe("harpy")), 20) and near_(hit(foe()), 10), "vs: Chained Axes, flyers twice as hard")
## Arrows of one order until all have left and landed; nobody else shoots.
func volley_() -> void: t.target = null; t.cool = 99.0; t.wind = -1.0; t.target = t.choose(g); g.tower_fires(t); idle(2.5)
## One to four archers on one tower: all round, each with an enemy of his own, and no more damage than the panel says.
func archers() -> void:
	var on := Hex.stand("dot", Vector2i.ZERO); var all := Tower.cells_for(Glyph.flat(), "archer", on, 0, 3); ok(Data.TOWERS.archer.arc == 360 and all.size() == 36, "archers see all round: %d hexagons of level ground" % all.size())
	for p: Array in [[], ["a"], ["a", "a"], ["a", "a", "a"], ["b", "b", "a"], ["b", "a", "a"], ["b", "b", "b"]]:
		stand("archer", p); var n: int = 1 + p.count("a"); var f := foe("orc", 9999.0); volley_(); ok(t.many() == n and near_(lost(f), n * t.dmg()) and near_(t.dealt, lost(f)), "%s: %d on one enemy, %.1f each, %.1f together" % ["".join(p) if p else "new", t.many(), t.dmg(), lost(f)])
		var l := [f]; for i in 3: var o := foe("orc", 9999.0); l.append(o)
		for x: Foe in l: x.hp = x.full
		volley_(); ok(l.filter(func(x): return near_(lost(x), t.dmg())).size() == n and l.filter(func(x): return lost(x) == 0.0).size() == 4 - n, "     four enemies: each archer has one of his own")
	stand("archer", ["a", "a", "a"]); g.yard = {}; var all_: float = g.fire_tonight()[0].get(road[reach(t)[0]], 0.0); g.yard_of = Vector2i(-99, -99); ok(near_(all_, 4 * t.dmg() / t.wait()), "the gate alarm reckons with all four: %.0f a second" % all_)
	stand("archer", ["a", "a", "a"]); ok(t.gap() * 3.0 < t.wait() * 0.65, "the last arrow leaves long before the next order"); var a := foe("orc", 1.0); a.i += 1; a.cell = road[a.i]; var b := foe("orc", 9999.0); t.target = t.choose(g); t.aims = [a, a, a, a]; t.late = [[0.05, 1, 10.0], [0.10, 2, 10.0]]; a.hp = 0.0; a.dead = true; idle(2.0); ok(near_(lost(b), 20.0), "who has nobody left to shoot at takes the next one: %.0f" % lost(b))
	t.late = [[0.5, 1, 10.0]]; Blows.clear(g); ok(t.late.is_empty(), "no arrow is left for the next night"); var plain: float = Data.TOWERS.archer.dmg; var sum := 0.0; t.law = {}; t.lvl = 1; sum = t.dmg(); ok(near_(sum, plain), "one alone does all of his damage")
## The men one sees. The real models if they are there, else plain stand-ins with the same parts.
func seen_archers() -> void:
	var was: Dictionary = Models._scenes.duplicate(); var t0: Node3D = Models.make("towers", "archer"); if not Archers.here(t0): stand_ins()
	t0.free(); var wrong := []; var close := 9.0
	for x in 27:
		var p := []; for k in [x % 3, x / 3 % 3, x / 9]: if k: p.append("ab"[k - 1])
		stand("archer", p); t.show_level(); var men := t.men.men; var bow := 0; for i in p.size(): if p[i] == "b": bow = i + 1
		if men.size() != t.many(): wrong.append([p, "men", men.size()])
		for i in men.size():
			var m: Archers.Man = men[i]; for k in 4: var q := m.node.find_child(Archers.BOWS[k], true, false) as Node3D; if q and q.visible != (k == bow): wrong.append([p, i, Archers.BOWS[k]])
			for part in ["Cloak", "Hood"]: var c := m.node.find_child(part + "Royal", true, false) as Node3D; var c0 := m.node.find_child(part, true, false) as Node3D; if c and (c.visible != (m.step == 3) or c0.visible == c.visible): wrong.append([p, i, part])
			for j in i: close = minf(close, m.node.position.distance_to(men[j].node.position))
		if p.size() == 3 and p[2] == "a" and not men.any(func(m): return m.step == 3): wrong.append([p, "no royal archer"])
	ok(wrong.is_empty(), "every pick shows its men, their bows and the royal cloak: %s" % [wrong.slice(0, 4)]); ok(close > 0.25, "nobody stands in another: %.2f apart" % close)
	stand("archer", ["a", "a", "a"]); t.show_level(); var men := t.men.men; var l := reach(t); var foes := []; for i in 4: foes.append(one("orc", l[i * (l.size() - 1) / 3], 0.5, 9999.0))
	t.target = t.choose(g); t.pair(g); t.men.draw(t.gap()); var starts := []; var on := 0.0
	for k in 60: t.men._process(1.0 / 60); on += 1.0 / 60; for i in 4: if i >= starts.size() and men[i].ap and men[i].ap.current_animation == "fire": starts.append(on)
	var off := range(4).map(func(i): var p := men[i].node.global_position; var f := t.whom(i); return absf(angle_difference(men[i].node.global_rotation.y, Hex.yaw(Vector2(f.position.x - p.x, f.position.z - p.z)))))
	ok(range(4).all(func(i): return range(i).all(func(j): return t.aims[i] != t.aims[j])) and off.max() < 0.05, "four archers look at four enemies (%.3f off at most)" % off.max()); ok(starts.size() == 4 and range(3).all(func(i): return starts[i + 1] > starts[i] + 0.04), "and draw one after the other: %s" % [starts.map(func(s): return snappedf(s, 0.01))]); ok(men.all(func(m): return m.busy <= 0.0 and m.ap.current_animation == "idle"), "then they stand at ease again")
	var whom_ := t.aims.duplicate(); for f: Foe in foes: f.dead = true
	for k in 30: t.men._process(1.0 / 60)
	ok(range(4).all(func(i): return absf(angle_difference(men[i].node.global_rotation.y, Hex.yaw(Vector2(whom_[i].position.x - men[i].node.global_position.x, whom_[i].position.z - men[i].node.global_position.z)))) < 0.05), "his enemy has fallen: he looks after his arrow for a moment"); for k in 150: t.men._process(1.0 / 60)
	var ways := men.map(func(m): return m.node.rotation.y); ok(range(4).all(func(i): return range(i).all(func(j): return absf(angle_difference(ways[i], ways[j])) > 0.2)), "nobody comes: they look out in different directions")
	if men[0].grip:          # wherever he looks, the eye sees a bow and no line: his bow never points at it
		var worst := 1.0; for k in 16:
			var m := men[0]; m.node.rotation.y = k * TAU / 16; t.men.eye = m.node.global_position + Vector3(0, 30.0, 23.4); for i in 3: t.men.lean(m, 1.0)
			var v: Vector3 = m.node.global_basis.orthonormalized().inverse() * (t.men.eye - m.node.global_position).normalized(); worst = minf(worst, absf(sin(Vector2(v.x, v.y).angle_to(Vector2(0, 1).rotated(m.grip.rotation.z)))))
		ok(worst > 0.5, "wherever an archer looks, one sees his bow from the side: %.2f of it at least" % worst)
	var them := t.men; clear(); await frames(2); ok(not is_instance_valid(them) and men.all(func(m): return not is_instance_valid(m.node)), "nobody is left behind when the tower is gone")
	# what twelve towers of four cost a frame: half of them shooting, half looking about. The best of five, for the computer may be busy
	fight(); g.quiet = true; var on_: Array = g.w.h.keys().filter(func(v): return g.w.why_here("archer", v) == "" and not v in road).slice(0, 12); var all: Array[Tower] = []; for v in on_: var x := raise("archer", [v, 0]); learn(x, ["a", "a", "a"]); x.show_level(); all.append(x)
	for i in 30: one("orc", 1 + i * (road.size() - 3) / 30, 0.5, 1e7)
	for x in all: x.target = x.choose(g); if x.target: x.pair(g)
	var least := INF; for r in 5:
		for i in all.size(): if i % 2: all[i].men.draw(0.09)
		var us := Time.get_ticks_usec(); for k in 30: for x in all: x.men._process(1.0 / 60)
		least = minf(least, (Time.get_ticks_usec() - us) / 30.0)
	ok(all.size() == 12 and least < 3000.0, "twelve towers of four archers: %d us a frame (about 270 on a computer at rest; more than 3000 is a mistake)" % least); g.quiet = false; clear(); Models._scenes = was
func stand_ins() -> void:
	var a := Node3D.new(); var places := ["Stand"]; for n in [2, 3, 4]: for i in n: places.append("Ring%d_%d" % [n, i + 1])
	for s: String in places: var q := Node3D.new(); q.name = s; a.add_child(q); q.owner = a; q.position = Vector3(0, 1.6, 0); if s != "Stand": q.position += Vector3(0, 0, -0.36).rotated(Vector3.UP, int(s[-1]) * TAU / int(s[4]))
	var m := Node3D.new(); for s: String in Archers.BOWS + ["Cloak", "CloakRoyal", "Muzzle"]: var q := Node3D.new(); q.name = s; m.add_child(q); q.owner = m; q.position = Vector3(0, 0.6, -0.3)
	var ap := AnimationPlayer.new(); m.add_child(ap); ap.owner = m; var lib := AnimationLibrary.new(); for k in [["idle", 2.0], ["fire", 0.5]]: var an := Animation.new(); an.length = k[1]; an.loop_mode = Animation.LOOP_LINEAR if k[0] == "idle" else Animation.LOOP_NONE; lib.add_animation(k[0], an)
	ap.add_animation_library("", lib); for x: Array in [["archer", a], ["archer_man", m]]: var s := PackedScene.new(); s.pack(x[1]); Models._scenes["res://assets/towers/%s.glb" % x[0]] = s; x[1].free()
func fire() -> void:
	stand("axes", ["a", "b"]); var f := foe(); hit(f); idle(1.5); ok(near_(lost(f), 10 + 3.0) and f.woes.has("burn"), "burn: a fifth of the blow each second"); idle(2.0); ok(near_(lost(f), 16.0) and not f.woes.has("burn"), "for 3 s, then it is out: %.2f" % lost(f)); ok(near_(t.dealt, 16.0), "and it is the tower's doing: %.2f" % t.dealt)
	f = foe(); hit(f); idle(1.0); hit(f); idle(3.5); ok(near_(lost(f), 28.0), "the same tower renews it: %.2f" % lost(f))
	f = foe(); hit(f); f.shield = 3; idle(3.5); ok(near_(lost(f), 10.0) and f.shield == 3, "a shield keeps it out"); f = foe(); f.shield = 1; hit(f); ok(f.woes.is_empty(), "and a blow it stops lights nobody")
	var one_ := t; var two := raise("kettle", ground("kettle")); f = foe(); g.strike(f, 10.0, one_); g.strike(f, 10.0, two); ok(f.woes.burn.size() == 2, "two towers: two fires on him"); idle(3.5); ok(near_(lost(f), 20 + 6 + 10.5), "side by side: %.2f" % lost(f))
	learn(two, ["a", "a", "a"]); ok(two.burn() == [0.35, 6.0], "Everburning adds to the kettle's own fire: %s" % [two.burn()]); t = one_; f = foe("ironclad"); g.strike(f, 10.0, two); ok(near_(lost(f), 3.5), "armor: 35%"); idle(1.0); ok(near_(lost(f), 3.5 + 3.5 * 0.35), "for the fire too, once: %.2f" % lost(f))
	stand("axes", ["a", "b"]); f = foe(); f.woes.mark = [1.2, 1.2]; hit(f); idle(3.5); ok(near_(lost(f), 12 + 2 * 1.2 + 4 * 1.0), "a marked one burns worse as long as the mark holds, no longer: %.2f" % lost(f))
	stand("trebuchet", ["a", "a", "a"]); f = foe(); f.frozen = 9.0; hit(f); ok(Blows.pools.has(f.cell), "blaze: where the boulder falls the ground burns"); idle(1.0); ok(near_(lost(f), 11.2), "whoever stands there: %.2f" % lost(f)); var o := foe("harpy"); o.cell = f.cell; idle(0.5); ok(near_(lost(o), 0.0), "not who flies over it"); idle(4.0); ok(Blows.pools.is_empty(), "for 4 s")
	Blows.fire_on(t, f.cell, 10.0); ok(Blows.pools.has(f.cell), "also where it hits nobody"); Blows.clear(g); ok(Blows.pools.is_empty(), "nothing burns on into the next night")
	stand("volcano", ["a", "a", "a"]); f = foe("orc", 1.0); f.frozen = 9.0; var where := f.cell; t.target = f; g.tower_fires(t); while g.shots: g.fly_shots(0.05)
	ok(f.dead and Blows.pools.has(where), "Lava Fields too: the ground burns where the bomb falls, also when nobody there is left alive"); Blows.clear(g)
## Oil down a wall: only from two levels above, only on what lies before it, and the ground burns on.
func window() -> Array: g.hud.inspect(); return g.hud.info_box.find_children("*", "Label", true, false).map(func(l): return l.text)
func oil() -> void:
	clear(); road = g.way(0); var w: World = g.w; var v := Vector2i(-99, 0); var side := 0
	for r in road.slice(3, road.size() - 6):
		for c in 6: var u := Hex.next(r, c); if v.x == -99 and w.h.has(u) and not u in road and w.why_here("boiling_oil", u) == "" and w.h[r] >= 0: v = u; side = range(6).filter(func(k): return Hex.next(u, k) == r)[0]
	var at := Hex.next(v, side); var was: int = w.h[v]; var on := Hex.stand("dot", v, side); w.land.under[at] = w.h[at] - 3; ok(w.below(on, 1, Hex.front("dot", side), 30, 99).is_empty() and w.below(on, 1, Hex.front("dot", side), 30, w.h[v] - w.h[at] + 1).is_empty(), "of a bridge the deck counts, not the ground below"); var dry: int = w.h[at]; w.h[at] = -1; ok(w.below(on, 1, Hex.front("dot", side), 30, 0).is_empty(), "no oil into water"); g.workers = 9; g.rank = 4; for k in g.res: g.res[k] = 9999
	var s0: int = g.state; g.state = g.BUILD; w.h[v] = 2; var says: String = g.why_not("boiling_oil", v, side); ok(says == "Front must be dry land", "and it says so: " + says); w.h[v] = was; g.state = s0; w.h[at] = dry; w.land.under.erase(at); g.workers = 9; g.rank = 4; for k in g.res: g.res[k] = 9999
	var state_: int = g.state; g.state = g.BUILD; w.h[v] = w.h[at] + 1; ok(g.why_not("boiling_oil", v, side) == "Front must be 2 lower" and g.red.has(v), "oil: one level above the road is not enough"); w.h[v] = w.h[at] + 2; var why: String = g.why_not("boiling_oil", v, side); ok(why != "Front must be 2 lower", "two are: '%s'" % why); g.state = state_
	t = raise("boiling_oil", [v, side]); learn(t, []); Blows.clear(g); fight(); ok(t.cells.keys() == [at], "it reaches one hexagon, the one before it"); var i := road.find(at)
	var f := one("orc", i, 0.5, 500.0); f.frozen = 1e9; f.reels = true; var far := one("orc", i + 2, 0.5, 500.0); far.frozen = 1e9; var up_ := one("harpy", i, 0.5, 500.0); up_.frozen = 1e9; up_.cell = at
	t.target = f; g.tower_fires(t); ok(lost(f) == 0.0, "the oil is still falling"); idle(0.6); ok(lost(f) >= 130.0 and lost(far) == 0.0 and lost(up_) == 0.0 and Blows.pools.keys() == [at], "it strikes whoever stands below, nobody else, no flyer: %.1f" % lost(f)); idle(4.5); ok(near_(lost(f), 130.0 * (1.0 + 0.243 * 4.0), 0.5) and Blows.pools.is_empty(), "then the ground burns for 4 s: %.2f" % lost(f)); ok(near_(lost(far), 0.0), "and nobody two hexagons on feels it")
	for u in [Hex.next(v, side - 1), Hex.next(v, side + 1)]: if w.h.has(u): w.h[u] = w.h[at]
	learn(t, ["a", "a", "a"]); ok(t.cells.size() == 3 and near_(t.blaze()[1], 8.0), "Great Cauldron: %d hexagons, Long Burn: %.0f s" % [t.cells.size(), t.blaze()[1]]); f = one("orc", i, 0.5, 5000.0); hit(f); ok(near_(f.rate(), 0.6), "Sticky Oil: %d%% of his pace" % roundi(f.rate() * 100))
	clear(); t = raise("boiling_oil", [v, side]); learn(t, []); g.state = g.BUILD; loud(true); g.pick(v); var calm_ := window(); ok(t.cells.size() == 1 and g.use("lower", v), "its own ground is dug lower"); g.catch_up(); g.pick(v); ok(not "Nothing below it" in calm_ and g.hud.big_sub.text == t.d.name + ": nothing below it" and "Nothing below it" in window(), "then nothing lies below it any more: the player is told, and its window says so"); g.pick(g.NOWHERE); loud(false); w.set_level(v, w.h[v] + 1); g.state = s0
	learn(t, ["b", "b", "b"]); ok(near_(t.wait(), 4.0 * 0.78 * 0.6) and t.knows.has("armor") and t.law.get("blue", false), "Tipping Winch, Mage Fire"); clear(); g.w.h[v] = was
## The squire: one straight line of three hexagons, one spear for one enemy, and what each of his six picks does.
func spear() -> void:
	var flat := func(law: Dictionary, r: int) -> Array: return Tower.cells_for(Glyph.flat(), "spear_thrower", Hex.stand("dot", Vector2i.ZERO), 0, r, law).keys()
	var row: Array = flat.call({}, 3); ok(row.size() == 3 and row.all(func(v): return v.x == 0 and v.y < 0), "spear: three hexagons straight before him: %s" % [row]); ok(flat.call({"arc": 60}, 3).size() > 6, "Wide Deck: %d" % flat.call({"arc": 60}, 3).size())
	stand("spear_thrower", []); var base: float = t.d.dmg; var l := reach(t); var f := one("orc", l[0], 0.5, 900.0); f.frozen = 1e9; var o := one("orc", l[0], 0.55, 900.0); o.frozen = 1e9; t.target = f; g.tower_fires(t); var x: Variant = g.shots[0]; var top := 0.0; ok(g.shots.size() == 1 and lost(f) == 0.0, "the spear is on its way"); var secs := 0.0
	while x in g.shots and secs < 2.0: g.fly_shots(0.01); secs += 0.01
	top = x.from.distance_to(x.to) * x.arc; ok(near_(lost(f), base) and lost(o) == 0.0, "one spear, one enemy: %d" % lost(f)); ok(secs < 0.45 and top < 0.3, "flat and quick: %.2f s, %.2f high" % [secs, top])
	learn(t, ["a", "a", "a"]); ok(near_(t.dmg(), base * 2.8 * 1.3, 0.1) and t.knows.has("armor") and t.law.twin == 2, "Heavy Spears, Barbed Heads, Second Squire"); f = foe("ironclad", 900.0); ok(near_(hit(f), 10.0), "barbs go through armor")
	learn(t, ["b"]); ok(t.base_range() == 4 and near_(t.dmg(), base * 1.35 * 1.15, 0.1), "Long Throw: one further and harder"); learn(t, ["a", "b", "b"]); ok(t.arc() == 90 and near_(t.wait(), 2.4 * 0.78 * 0.75), "Wide Deck: a fan of 90, a quarter faster")
	# straight through: everyone on the line, nobody beside it
	for show in [false, true]:
		loud(show); clear(); t = raise("spear_thrower", ground("spear_thrower")); learn(t, ["a", "b", "b"]); Blows.clear(g); fight(); for i in reach(t): for s in [0.1, 0.4, 0.7]: one("orc", i, s, 900.0).frozen = 1e9
		f = t.choose(g); t.target = f; var from := t.eye(); g.tower_fires(t); for i in 80: g.fly_shots(0.01)
		var a := Vector2(from.x, from.z); var way := (Vector2(f.at.x, f.at.z) - a).normalized(); var right := 0; var struck := 0; var rest := []
		for q: Foe in g.foes: var u := Vector2(q.at.x, q.at.z) - a; var on: bool = q == f or u.dot(way) > 0.0 and absf(u.cross(way)) <= g.LINE; right += int((lost(q) > 0.0) == on); struck += int(lost(q) > 0.0); if q != f and on: rest.append(lost(q))
		rest.sort(); rest.reverse(); ok(near_(lost(f), t.dmg()) and right == g.foes.size() and struck > 1 and g.shots.is_empty() and range(rest.size()).all(func(i): return near_(rest[i], t.dmg() * pow(0.3, i + 1))), "Straight Through: %d of %d struck, all on his line, each less than the one before%s" % [struck, g.foes.size(), " (with effects)" if show else ""])
	loud(false); clear()
## All eight ways to choose his picks, played: with and without effects, in small steps and in large ones (3x speed); then flyers, armor, a hill, the second squire, his roof, a kept game and his sale.
func squire() -> void:
	var said := []; var wrong := []
	for k in 8:
		var p := [["a", "b"][k & 1], ["a", "b"][k >> 1 & 1], ["a", "b"][k >> 2]]; var sums := []; var cliff := 0
		for how in [[false, 0.0167], [true, 0.0167], [false, 0.05]]:
			seed(7); loud(how[0]); stand("spear_thrower", p); g.hp = 90.0; crowd(t, 12, 40.0); for f in g.foes: f.frozen = 1e9; f.reels = true
			for i in roundi(12.0 / how[1]):
				g.step(how[1]); for x: Variant in g.shots: if x.runs: var e: Vector2 = Vector2(x.from.x, x.from.z) + (Vector2(x.to.x, x.to.z) - Vector2(x.from.x, x.from.z)).normalized() * (x.far - 0.3); cliff += int(not t.cells.has(Hex.at(e.x, e.y)) and x.far > Vector2(x.to.x - x.from.x, x.to.z - x.from.z).length() + 1.1)
			sums.append(t.dealt)
		if sums[0] != sums[1] or absf(sums[2] / sums[0] - 1.0) > 0.12 or cliff: wrong.append([p, sums, cliff])
		said.append("%s %d" % ["".join(p), sums[0]])
	loud(false); ok(wrong.is_empty(), "squire: 12 s with all eight sets of picks, the same with and without effects, nearly so in large steps, no spear beyond his reach: %s %s" % [", ".join(said), wrong])
	stand("spear_thrower", ["a", "b", "a"]); var l := reach(t); var fly := one("harpy", l[0], 0.5, 900.0); fly.frozen = 1e9; ok(t.choose(g) == null, "he throws at no flyer"); var f := one("ironclad", l[0], 0.5, 900.0); f.frozen = 1e9; t.target = f; g.tower_fires(t); for i in 60: g.fly_shots(0.01)
	ok(lost(fly) == 0.0 and near_(lost(f), t.dmg() * Data.ARMOR, 0.1), "nor through one, and armor stops two thirds without the barbs: %.1f" % lost(f))
	t.blows = 1; ok(t.both(), "every second throw is one for two"); f = one("orc", l[0], 0.2, 900.0); f.frozen = 1e9; Blows.waiting.clear(); g.shots.clear(); t.target = f; g.tower_fires(t); Blows.step(g, 0.2); var seen := func(p: Vector3) -> Vector3: return t.position + (p - t.position) * Tower.drawn(t.id)          # the rules throw from the hand as it was made, one sees it as large as it is drawn
	ok(g.shots.size() == 2 and g.shots[0].from.distance_to(t.start(0)) < 0.01 and g.shots[1].from.distance_to(t.start(1)) < 0.01 and t.eye().distance_to(seen.call(t.start(0))) < 0.02 and t.mouth(1).distance_to(seen.call(t.start(1))) < 0.02 and t.mouths.size() == 2 and t.eye().distance_to(t.mouth(1)) > 0.3, "one spear from the hand of each: %s" % [g.shots.map(func(x): return x.from.snapped(Vector3.ONE * 0.1))])
	var turned := []; for c in 6: t.side = c; t.show_level(); turned.append(is_equal_approx(absf((t.model.find_child("Lee", true, false) as Node3D).rotation.y), PI))
	ok(turned == [false, false, true, true, true, false], "his roof always stands on the far side"); var low := t.cells.size(); var at := t.cell; var h0: int = g.w.h[at]; t.side = 0; t.aim_cells(g.w); low = t.cells.size(); g.w.h[at] = 6; t.aim_cells(g.w); ok(t.cells.size() >= low, "from a hill he sees %d instead of %d" % [t.cells.size(), low]); g.w.h[at] = h0
	# a kept game and his sale
	stand("spear_thrower", ["b", "a", "a"]); var v := t.cell; var side := t.side; g.state = g.BUILD; t.day = g.day; t.spent = {"gold": 200, "wood": 30, "stone": 5}; for f_ in g.foes: f_.queue_free()
	g.foes.clear(); var m: Dictionary = g.save(); g.restore(m); t = g.towers.get(v); ok(t and t.id == "spear_thrower" and t.picks == ["b", "a", "a"] and t.lvl == 4 and t.side == side and t.base_range() == 5 and t.trimmed.keys() == ["B1", "A2", "A3"] and g.save().towers == m.towers, "kept and taken up again: the same tower, parts and all")
	if t: g.state = g.BUILD; var gold: int = g.res.gold; g.remove(v); ok(g.res.gold == gold + 200 and not g.towers.has(v) and not g.w.occ.has(v), "taken down the same day: all is paid back")
	clear()
## The little trebuchet: its narrow view, its splat, what each of its six picks does, all eight ways to choose them played with and without effects, a kept game.
func animals() -> void:
	var id := "little_trebuchet"; var on := Hex.stand(Data.shape(id), Vector2i.ZERO); var law := {}; var flat := func(r: int) -> Dictionary: return Tower.cells_for(Glyph.flat(), id, on, 0, r, law)
	var steps := on.map(func(v): return Hex.axial(v)); ok(steps == [Vector2i(0, 0), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 2)] and Hex.front(Data.shape(id)).distance_to(Vector2(0.5, -sqrt(0.75))) < 0.001, "little trebuchet: four hexagons, it looks along the long way of them")
	var sees: Array = flat.call(5).keys(); var mid := Hex.middle(on); var off := sees.map(func(v): return absf(rad_to_deg((Hex.centre(v) - mid).angle_to(Hex.front(Data.shape(id)))))); var far := sees.map(func(v): return on.map(func(u): return Hex.dist(u, v)).min())
	ok(sees.size() == 8 and off.max() <= 16.0 and far.min() == 2 and far.max() == 5, "level ground: %d hexagons within %.0f degrees, %d to %d away, a Mangonel has 18" % [sees.size(), off.max(), far.min(), far.max()])
	# one pig: a high arc, all within the splat, those near the middle harder
	stand(id, []); var base: float = t.d.dmg; var l := reach(t); var i: int = l[l.size() / 2]; var f := one("orc", i, 0.5, 900.0); for q: Array in [[0, 0.1], [1, 0.0], [1, 0.4], [2, 0.5], [-1, 0.2], [-2, 0.5]]: one("orc", i + q[0], q[1], 900.0)
	var fly := one("harpy", i, 0.5, 900.0); for o: Foe in g.foes: o.frozen = 1e9
	t.target = f; g.tower_fires(t); var x: Variant = g.shots[0]; ok(g.shots.size() == 1 and x.kind == "pig" and x.from.distance_to(x.to) * x.arc > 2.0, "a pig, thrown %.1f high" % (x.from.distance_to(x.to) * x.arc)); while g.shots: g.fly_shots(0.02)
	var wrong: Array = g.foes.filter(func(o): var r := Vector2(o.at.x - x.to.x, o.at.z - x.to.z).length(); return not near_(lost(o), 0.0 if o == fly or r >= 2.35 else base if r < 2.35 * 0.52 else base * 0.65)); ok(wrong.is_empty() and near_(lost(f), base), "its splat: %s, no flyer" % [g.foes.map(func(o): return roundi(lost(o)))])
	# cows: harder, and whoever stands near the middle is thrown back
	learn(t, ["a"]); ok(t.beast() == "cow" and near_(t.dmg(), base * 1.35 * 1.35, 0.1), "Cows: %.1f" % t.dmg()); for o: Foe in g.foes: o.woes.clear()
	t.target = f; g.tower_fires(t); x = g.shots[0]; while g.shots: g.fly_shots(0.02)
	var moved: Array = g.foes.filter(func(o): return o.woes.has("push")); ok(x.kind == "cow" and f in moved and moved.all(func(o): return Vector2(o.at.x - x.to.x, o.at.z - x.to.z).length() < 2.35 * 0.52) and moved.size() < g.foes.size() - 1 and near_(f.woes.push, 0.5), "and %d of %d are thrown back half a hexagon, nobody at the edge" % [moved.size(), g.foes.size()])
	# goats: two at once, a little apart
	learn(t, ["b"]); for o: Foe in g.foes: o.hp = o.full
	t.target = f; g.tower_fires(t); var two: Array = g.shots.duplicate(); ok(two.size() == 2 and two.all(func(s): return s.kind == "goat") and near_(Vector2(two[0].to.x - two[1].to.x, two[0].to.z - two[1].to.z).length(), g.APART) and two[1].dur > two[0].dur, "Goats: two, %.1f apart" % g.APART); while g.shots: g.fly_shots(0.02)
	ok(near_(lost(f), t.dmg() * 2.0, 0.1), "who stands between them gets both: %d" % lost(f))
	# sick, ripe, long arm, second loader
	learn(t, ["a", "a"]); f = foe("orc", 900.0); hit(f, 100.0); f.speed = 0.0; ok(f.woes.has("burn") and t.law.sick, "Diseased"); var b := t.burn(); idle(b[1] + 0.6); ok(near_(lost(f), 100.0 * (1.0 + b[0] * b[1]), 0.5) and f.woes.get("burn", {}).is_empty(), "sick for %.0f s: %.0f more" % [b[1], lost(f) - 100.0])
	learn(t, ["a", "b"]); ok(near_(t.splash() / 2.35, 1.4), "Ripened: %.1f times as wide" % (t.splash() / 2.35)); var r0 := t.base_range(); learn(t, ["a", "b", "a"]); ok(t.base_range() == r0 + 1, "Long Arm: one further"); learn(t, ["a", "b", "b"]); ok(near_(t.wait(), 2.6 * 0.78 * 0.75), "Second Loader: every %.2f s" % t.wait())
	var said := []; wrong = []
	for k in 8:
		var p := [["a", "b"][k & 1], ["a", "b"][k >> 1 & 1], ["a", "b"][k >> 2]]; var sums := []
		for how in [[false, 0.0167], [true, 0.0167], [false, 0.05]]:
			seed(7); loud(how[0]); stand(id, p); g.hp = 90.0; crowd(t, 12, 40.0); for i_ in roundi(12.0 / how[1]): g.step(how[1])
			sums.append(t.dealt)
		if sums[0] != sums[1] or absf(sums[2] / sums[0] - 1.0) > 0.15: wrong.append([p, sums])
		said.append("%s %d" % ["".join(p), sums[0]])
	loud(false); ok(wrong.is_empty(), "12 s with all eight sets of picks, the same with and without effects, nearly so in large steps: %s %s" % [", ".join(said), wrong])
	stand(id, ["b", "a", "a"]); var v := t.cell; var side := t.side; g.state = g.BUILD; t.day = g.day; t.spent = {"gold": 200, "wood": 30, "stone": 5}; for f_ in g.foes: f_.queue_free()
	g.foes.clear(); var m: Dictionary = g.save(); g.restore(m); t = g.towers.get(v); ok(t and t.id == id and t.beast() == "goat" and t.side == side and g.w.occ.values().count(v) == 4 and g.save().towers == m.towers, "kept and taken up again, on all four hexagons")
	g.state = g.BUILD; t.day = g.day; var gold: int = g.res.gold; var foot := t.foot.duplicate(); g.remove(v); ok(g.res.gold == gold + 200 and foot.all(func(u): return not g.w.occ.has(u)), "undone the same day: all is paid back, the ground is free"); clear()
	# all six ways it can stand: the same fan, turned; its models too: the right animal in the sling, what flies looks along its way and ends on its back, near whom it was meant for
	var n0 := []; for c in 6: var on6 := Hex.stand(Data.shape(id), Vector2i.ZERO, c); n0.append([Tower.cells_for(Glyph.flat(), id, on6, c, 5, {}).size(), on6.size()])
	ok(n0.all(func(q): return q == n0[0]), "turned all six ways: %s" % [n0]); wrong = []; var off_ := []
	for c in 6:
		for p: Array in [[], ["a"], ["b"]]:
			loud(true); clear(); road = g.way(0); var best := []; for i_ in range(2, road.size() - 2): for q: Array in Hex.near(road[i_].x & 1, 7): if best.is_empty(): var v_: Vector2i = road[i_] + q[1]; var on_ := Hex.stand(Data.shape(id), v_, c); if on_.all(func(u): return g.w.h.has(u) and u not in road) and g.w.misfits(id, on_).is_empty() and Tower.cells_for(g.w, id, on_, c, 5).has(road[i_]): best = [v_, c]
			if best.is_empty(): wrong.append([c, "no ground"]); continue
			t = raise(id, best); learn(t, p); t.show_level(); fight(); f = foe("troll", 900.0); f.speed = 0.0; f.frozen = 1e9; t.target = f; g.tower_fires(t); x = g.shots[0]; var way: Vector3 = g.way_dir(x.from, x.to); var kind: String = ["pig", "cow", "goat"][["", "a", "b"].find("".join(p))]
			if x.kind != kind or absf(x.node.basis.x.normalized().dot(Vector3(-way.z, 0, way.x))) < 0.97: wrong.append([c, p, x.kind])
			for k: String in Tower.BEASTS: var q := t.model.find_child("Shot" + k.capitalize(), true, false) as Node3D; if not q or q.visible != (k == kind): wrong.append([c, p, "sling", k])
			var up := Vector3.UP; var node_: Node3D = x.node; while g.shots.has(x): up = node_.basis.y.normalized(); g.fly_shots(0.0167)
			if up.y > -0.9: wrong.append([c, p, "lands with its back at", up])
			while g.shots: g.fly_shots(0.0167)
			off_.append(lost(f) / t.dmg())
	loud(false); ok(wrong.is_empty() and off_.all(func(q): return q >= 0.99), "six ways, three animals: %s" % [wrong]); clear()
	# from a height it sees further; armor takes its share; who walks is still hit; three times as fast is the same fight
	stand(id, []); f = foe("ironclad", 900.0); f.frozen = 1e9; t.target = f; g.tower_fires(t); while g.shots: g.fly_shots(0.02)
	ok(near_(lost(f), base * Data.ARMOR), "armor leaves %.1f of %.0f" % [lost(f), base]); var all_f: Foe = null; wrong = []
	for q: String in ["goblin", "orc", "wolf_rider", "troll"]:
		stand(id, []); l = reach(t); all_f = one(q, l[0], 0.1, 900.0); t.target = all_f; g.tower_fires(t); while g.shots: g.step(0.0167)
		if lost(all_f) < base * 0.99: wrong.append([q, lost(all_f)])
	ok(wrong.is_empty(), "whoever walks on is hit squarely: %s" % [wrong]); clear()
	var plain := Glyph.flat(); var low: int = Tower.cells_for(plain, id, on, 0, 5, {}).size(); for u in on: plain.h[u] += 2
	var high: int = Tower.cells_for(plain, id, on, 0, 5, {}).size(); for u in on: plain.h[u] -= 2
	ok(high >= low and high > 0, "from two steps up: %d hexagons instead of %d" % [high, low]); clear()
func stops() -> void:
	stand("cannon", ["a", "a", "a"]); var f := foe(); var held := 0.0; var most := 0.0; var ice := false
	for i in 200: hit(f, 0.01); g.step(0.05); most = maxf(most, f.frozen); ice = ice or f.frozen > 0.0 and not f.reels; held += float(f.frozen > 0.0) * 0.05; for x: Tower in g.towers.values(): x.cool = 99.0
	ok(most < 0.61 and held < 2.8 and held > 1.8, "stagger: struck without a pause for 10 s he stands still for %.1f s of them, he can always walk 2 s between" % held); ok(not ice, "shaken, not frozen")
	stand("frost", ["a", "a", "a"]); f = foe(); f.path = road; var cold := []; for i in 8: t.target = f; f.frozen = 0.0; f.woes.erase("free"); g.tower_fires(t); cold.append(f.frozen > 0.0)
	ok(cold == [false, false, false, true, false, false, false, true] and not f.reels, "freeze: every 4th pulse: %s" % [cold.map(func(x): return int(x))])
	stand("knight", ["b", "b"]); f = one("orc", road.size() - 1, 0.9, 1e6); idle(0.2); var there := f.at_gate; Blows.shove(f, 1.0); var still_ := 0; for i in 12: idle(0.05); still_ += int(f.at_gate or f.now == "attack")
	ok(there and still_ == 0, "knocked back from the gate he walks up to it again and does not strike on the way: %d of 12 moments" % still_); idle(4.0); ok(f.dead, "then he strikes it")
	stand("knight", ["b", "b"]); f = one("orc", road.size() - 1, 0.9, 1e6); idle(0.2); var s1: int = g.state; g.state = g.OVER; Blows.shove(f, 1.0); idle(4.0); var past_ := f.s; g.state = s1
	ok(past_ < 1.0 and f.at_gate, "a last boulder knocks him back when the castle has fallen already: he stays at the gate and does not walk on through the walls (%.1f)" % past_)
	stand("pikes", []); f = one("wolf_rider", road.size() - 1, 0.9, 1e6); idle(0.2); var drew := f.now; f.unseat(0.9); idle(0.2); ok(drew == "attack" and f.now == "thrown", "thrown in the middle of his blow at the gate he tumbles, he does not freeze in it: %s, then %s" % [drew, f.now])
	for q in [["hammer", ["b", "b", "a"], 0.8 * 0.8], ["colossus", ["b", "b", "a"], 1.0]]:          # (the hammer with its Bellows and the Thane's Overheat)
		var part := []; for every: float in [snappedf(Data.TOWERS[q[0]].cd * 0.78 * q[2], 0.05), 0.2]:          # one of them alone, then many out of step
			stand(q[0], q[1]); f = foe("orc", 1e6); f.speed = 0.0; held = 0.0; var stood := 0; var blows := 0; var was_ := false
			for i in 240:
				for x: Tower in g.towers.values(): x.cool = 99.0
				if i % roundi(every * 20) == 0 and i < 230: g.rush(t, 0.01); blows += 1
				g.step(0.05); held += float(f.frozen > 0.0) / 240; stood += int(f.frozen > 0.0 and not was_); was_ = f.frozen > 0.0
			part.append([held, stood, blows])
		ok(part[0][1] == part[0][2], "%s: one alone shakes him with every blow, %d of %d" % [q[0], part[0][1], part[0][2]]); ok(part[1][0] < 0.7 and part[1][0] > 0.5, "however many strike, he walks between: held for %d%% of the time" % roundi(100 * part[1][0]))
	stand("spire", ["a", "a", "b"]); f = foe(); f.frozen = 1.6; g.step(0.05); f.frozen = 0.0; hit(f, 0.01); ok(f.frozen <= 0.0, "thawed he can walk too"); f.woes.erase("free"); hit(f, 0.01); ok(near_(f.frozen, 0.4), "two seconds later Static holds him")
	stand("colossus", ["a", "b", "a"]); ok(near_(t.stagger(), 1.2), "Crushing Weight holds them 1.2 s"); f = foe(); f.woes.free = 2.0; t.target = f; g.tower_fires(t); for i in 30: for x: Tower in g.towers.values(): x.cool = 99.0; if i < 29 and f.frozen <= 0.0: g.step(0.05)
	ok(f.frozen > 0.9, "a quake holds them every time, as ever")
	stand("knight", ["b", "b"]); f = foe("orc"); f.i += 1; f.cell = road[f.i]; f.lane = 0.0; var at := f.i + f.s; hit(f); var least := at; for i in 8: idle(0.05); least = minf(least, f.i + f.s)
	ok(least < at - 0.8 and f.cell == road[f.i], "knock: back by a hexagon (%.2f to %.2f)" % [at, least]); var now := f.i + f.s; hit(f); idle(0.2); ok(f.i + f.s >= now, "but not again at once"); f.woes.erase("again"); f.i = 0; f.s = 0.2; f.cell = road[0]; hit(f); idle(0.05); idle(0.05); ok(f.i == 0 and f.s >= 0.0 and not f.woes.has("push"), "nor out of the land")
	stand("axes", ["a", "a", "b"]); f = foe(); f.hp = f.full * 0.2; hit(f, f.full * 0.06); ok(f.dead, "finish: Headsman fells below 15%"); f = foe(); f.tag = "boss"; f.hp = f.full * 0.1; hit(f, 0.1); ok(not f.dead, "but no king"); f = foe(); f.hp = f.full * 0.2; hit(f, 0.1); ok(not f.dead, "nor anybody above")
func again() -> void:
	for q in [["mangonel", ["a", "a", "a"], 2], ["colossus", ["a", "a", "a"], 3], ["axes", ["a", "a", "a"], 2], ["spear_thrower", ["a", "a", "a"], 2], ["rockets", ["a", "a", "a"], 3], ["magma", ["a", "a", "a"], 4]]:
		stand(q[0], q[1]); var n := 0
		for i in q[2] * 2: var f := foe("orc", 9999.0); t.target = f; g.tower_fires(t); n += Blows.waiting.size(); g.step(0.2); for x: Tower in g.towers.values(): x.cool = 99.0; x.wind = -1.0
		ok(n == 2 and Blows.waiting.is_empty() and t.blows == q[2] * 2, "twin: %s, every %d. blow is two: %d in %d" % [t.d.name, q[2], n, t.blows])
func spoils() -> void:
	stand("hammer", ["a", "a", "b"]); var f := foe(); f.hp = 1.0; var was: int = g.res.gold; hit(f); ok(g.res.gold == was + f.d.gold + 2, "gold: Coin Press, 2 more"); f = foe(); f.hp = 11.0; hit(f); was = g.res.gold; Blows.ignite(f, t, 10.0, 2.0); idle(1.0); ok(f.dead and g.res.gold == was + f.d.gold + 2, "also when the fire fells him")
	stand("cathedral", ["a", "a", "b"]); g.hp = 50.0; for i in 20: f = foe(); f.hp = 1.0; hit(f)
	ok(near_(g.hp, 52.0), "mend: Mercy, 20 felled, castle +%d" % (g.hp - 50.0)); g.hp = Data.CASTLE_HP; for i in 10: f = foe(); f.hp = 1.0; hit(f)
	ok(g.hp == Data.CASTLE_HP, "never above whole"); g.hp = 0.0; g.state = g.OVER; for i in 10: f = foe(); f.hp = 1.0; hit(f)
	ok(g.hp == 0.0, "and a fallen castle stays down"); g.state = g.NIGHT; g.hp = Data.CASTLE_HP
func neighbours() -> void:
	stand("bastion", ["a", "a", "b"]); var plain := t.wait(); var beside: Tower; for q: Array in Hex.near(t.cell.x & 1, 5): var v: Vector2i = t.cell + q[1]; if not beside and g.w.h.has(v) and not g.w.occ.has(v) and t.foot.any(func(u): return Hex.dist(u, v) == 2) and not t.foot.any(func(u): return Hex.dist(u, v) < 2): beside = raise("archer", [v, 0])
	Blows.blessings(g); ok(beside and near_(beside.wait(), 0.8 * 0.88) and near_(t.wait(), plain), "bless: Crown Law, the archer two hexagons away shoots 12% faster, the bastion itself does not"); var far := raise("archer", ground("archer", 0.2)); Blows.blessings(g); if not far in Blows.helped(g, t, 2): ok(near_(far.wait(), 0.8), "nor one far away")
	var choir := raise("magma", ground("magma")); learn(choir, ["a", "a", "b"]); if beside in Blows.helped(g, choir, 2): ok(near_(beside.wait(), 0.8 * 0.88), "of two only the stronger counts")
	learn(t, ["a", "a", "a"]); choir.picks = []; choir.aim_cells(g.w); Blows.blessings(g); ok(near_(beside.wait(), 0.8), "and without it he is as before")
## What the good bot would pick against those who come (Choices.wise), without looking at the land.
func wise() -> void:
	stand("archer", ["a"]); var w := func(need: Dictionary) -> String: return "a" if Choices.good(g, t, "a", need) >= Choices.good(g, t, "b", need) else "b"
	ok(w.call({"stealth": 0.3}) == "a" and w.call({"armor": 0.3}) == "b", "the good bot: an eye against the stealthed, points against armor"); stand("ballista", ["a"]); ok(w.call({"air": 0.2}) == "a" and w.call({}) == "b", "a Sky Mount only if something flies"); stand("ballista", ["a", "a"]); ok(w.call({"big": 0.6}) == "a", "the Giant Slayer against trolls")
## The same seconds of every tower with every pick, once with everything one sees and once without: the damage is the same.
func same() -> void:
	var wrong := []; var none := []
	for id: String in Ups.STEPS.keys().filter(func(k): return not Data.TOWERS[k].get("draft", false)): for p: String in Ups.PICKS:
		var sums := []
		for show in [false, true]:
			seed(7); loud(show); stand(id, [p, p, p]); g.hp = 90.0; g.castle_cd = 0.0; if t.deed and t.d.kind == "summon": g.res.silver = 99; t.deed.pick = 1; t.deed.dusk()          # who fights for silver is paid first
			seed(5); crowd(t, 10, 6.0); seed(3); for i in 160: g.step(0.05)          # (the effects of dusk throw dice too: the same crowd again)
			sums.append(snappedf(t.dealt, 0.01)); if not show: loud(false)
		loud(false); if sums[0] != sums[1]: wrong.append([id, p, sums])
		if sums[0] <= 0.0 and Data.TOWERS[id].kind != "deed": none.append([id, p])
	ok(wrong.is_empty() and none.is_empty(), "8 s of %d towers with every pick: the same damage with and without effects %s %s" % [Ups.STEPS.size(), wrong, none])
## Flames and shards lie where they should, and nothing is left behind.
func seen() -> void:
	loud(true); stand("axes", ["a", "b"]); var f := foe(); f.woes.mark = [1.2, 2.0]; hit(f); Blows.pools[f.cell] = {1: [1.0, 4, t]}; f.seen = true; var x := Woes.of(g); await frames(2); x._process(0.6); x._process(0.1); ok(x.fires.multimesh.visible_instance_count == 8 and x.cracks.multimesh.visible_instance_count == 1, "three flames on him, five on the ground, one shard above him: %d, %d" % [x.fires.multimesh.visible_instance_count, x.cracks.multimesh.visible_instance_count])
	idle(3.5); x._process(0.1); ok(x.fires.multimesh.visible_instance_count == 0 and x.cracks.multimesh.visible_instance_count == 0, "and then they are out")
	g.foes.clear(); t = raise("little_trebuchet", ground("little_trebuchet")); learn(t, ["a", "a"]); f = foe(); f.seen = true; hit(f, 1.0); x._process(0.1); ok(x.sicks.multimesh.visible_instance_count == 4 and x.fires.multimesh.visible_instance_count == 0 and f.woes.has("sick"), "sick: four green puffs and no flame: %d, %d" % [x.sicks.multimesh.visible_instance_count, x.fires.multimesh.visible_instance_count]); idle(4.6); x._process(0.1); ok(x.sicks.multimesh.visible_instance_count == 0 and not f.woes.has("sick"), "and well again")
	g.foes.clear(); for i in 120: one(["orc", "goblin"][i % 2], 2 + i % 9, 0.3, 50.0).woes = {"burn": {}, "mark": [1.1, 9.0]}
	for q: Foe in g.foes: q.seen = true; q.woes.burn[1] = [0.0, 99, t]
	var us := Time.get_ticks_usec(); for i in 100: x._process(0.016)
	us = (Time.get_ticks_usec() - us) / 100; var rule := Time.get_ticks_usec(); for i in 100: Blows.step(g, 0.016)
	rule = (Time.get_ticks_usec() - rule) / 100; ok(us < 900 and rule < 900, "120 of them on fire cost %d us a frame to show and %d to reckon" % [us, rule])
