extends "res://scripts/hitshow.gd"
## Does every pick do what its card says? tools/blows.sh: each effect alone on a road, then every pick of every tower for a few seconds with and without effects.
var t: Tower
func go() -> void:
	g = get_parent(); await frames(3); g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); loud(false)
	numbers(); fire(); stops(); again(); spoils(); neighbours(); wise(); same(); await seen()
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
func numbers() -> void:
	stand("archer", ["a", "a", "a"]); ok(near_(hit(foe()), 10) and near_(hit(foe("harpy")), 20), "vs: Falconers strike flyers twice as hard, nobody else"); ok(t.base_range() == 5 and t.knows.has("sight"), "Longbows reach one further, the lantern sees")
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
func fire() -> void:
	stand("axes", ["a", "b"]); var f := foe(); hit(f); idle(1.5); ok(near_(lost(f), 10 + 3.0) and f.woes.has("burn"), "burn: a fifth of the blow each second"); idle(2.0); ok(near_(lost(f), 16.0) and not f.woes.has("burn"), "for 3 s, then it is out: %.2f" % lost(f)); ok(near_(t.dealt, 16.0), "and it is the tower's doing: %.2f" % t.dealt)
	f = foe(); hit(f); idle(1.0); hit(f); idle(3.5); ok(near_(lost(f), 28.0), "the same tower renews it: %.2f" % lost(f))
	f = foe(); hit(f); f.shield = 3; idle(3.5); ok(near_(lost(f), 10.0) and f.shield == 3, "a shield keeps it out"); f = foe(); f.shield = 1; hit(f); ok(f.woes.is_empty(), "and a blow it stops lights nobody")
	var one_ := t; var two := raise("kettle", ground("kettle")); f = foe(); g.strike(f, 10.0, one_); g.strike(f, 10.0, two); ok(f.woes.burn.size() == 2, "two towers: two fires on him"); idle(3.5); ok(near_(lost(f), 20 + 6 + 10.5), "side by side: %.2f" % lost(f))
	learn(two, ["a", "a", "a"]); ok(two.burn() == [0.35, 6.0], "Everburning adds to the kettle's own fire: %s" % [two.burn()]); t = one_; f = foe("ironclad"); g.strike(f, 10.0, two); ok(near_(lost(f), 3.5), "armor: 35%"); idle(1.0); ok(near_(lost(f), 3.5 + 3.5 * 0.35), "for the fire too, once: %.2f" % lost(f))
	stand("axes", ["a", "b"]); f = foe(); f.woes.mark = [1.2, 1.2]; hit(f); idle(3.5); ok(near_(lost(f), 12 + 2 * 1.2 + 4 * 1.0), "a marked one burns worse as long as the mark holds, no longer: %.2f" % lost(f))
	stand("trebuchet", ["a", "a", "a"]); f = foe(); f.frozen = 9.0; hit(f); ok(Blows.pools.has(f.cell), "blaze: where the boulder falls the ground burns"); idle(1.0); ok(near_(lost(f), 11.2), "whoever stands there: %.2f" % lost(f)); var o := foe("harpy"); o.cell = f.cell; idle(0.5); ok(near_(lost(o), 0.0), "not who flies over it"); idle(4.0); ok(Blows.pools.is_empty(), "for 4 s")
	Blows.fire_on(t, f.cell, 10.0); ok(Blows.pools.has(f.cell), "also where it hits nobody"); Blows.clear(g); ok(Blows.pools.is_empty(), "nothing burns on into the next night")
func stops() -> void:
	stand("cannon", ["a", "a", "a"]); var f := foe(); var held := 0.0; var most := 0.0; var ice := false
	for i in 200: hit(f, 0.01); g.step(0.05); most = maxf(most, f.frozen); ice = ice or f.frozen > 0.0 and not f.reels; held += float(f.frozen > 0.0) * 0.05; for x: Tower in g.towers.values(): x.cool = 99.0
	ok(most < 0.61 and held < 2.8 and held > 1.8, "stagger: struck without a pause for 10 s he stands still for %.1f s of them, he can always walk 2 s between" % held); ok(not ice, "shaken, not frozen")
	stand("frost", ["a", "a", "a"]); f = foe(); f.path = road; var cold := []; for i in 8: t.target = f; f.frozen = 0.0; f.woes.erase("free"); g.tower_fires(t); cold.append(f.frozen > 0.0)
	ok(cold == [false, false, false, true, false, false, false, true] and not f.reels, "freeze: every 4th pulse: %s" % [cold.map(func(x): return int(x))])
	stand("spire", ["a", "a", "b"]); f = foe(); f.frozen = 1.6; g.step(0.05); f.frozen = 0.0; hit(f, 0.01); ok(f.frozen <= 0.0, "after a star he can walk too"); f.woes.erase("free"); hit(f, 0.01); ok(near_(f.frozen, 0.4), "two seconds later Static holds him")
	stand("colossus", ["a", "b", "a"]); ok(near_(t.stagger(), 1.2), "Crushing Weight holds them 1.2 s"); f = foe(); f.woes.free = 2.0; t.target = f; g.tower_fires(t); for i in 30: for x: Tower in g.towers.values(): x.cool = 99.0; if i < 29 and f.frozen <= 0.0: g.step(0.05)
	ok(f.frozen > 0.9, "a quake holds them every time, as ever")
	stand("knight", ["b", "b"]); f = foe("orc"); f.i += 1; f.cell = road[f.i]; f.lane = 0.0; var at := f.i + f.s; hit(f); var least := at; for i in 8: idle(0.05); least = minf(least, f.i + f.s)
	ok(least < at - 0.8 and f.cell == road[f.i], "knock: back by a hexagon (%.2f to %.2f)" % [at, least]); var now := f.i + f.s; hit(f); idle(0.2); ok(f.i + f.s >= now, "but not again at once"); f.woes.erase("again"); f.i = 0; f.s = 0.2; f.cell = road[0]; hit(f); idle(0.05); idle(0.05); ok(f.i == 0 and f.s >= 0.0 and not f.woes.has("push"), "nor out of the land")
	stand("axes", ["a", "a", "b"]); f = foe(); f.hp = f.full * 0.2; hit(f, f.full * 0.06); ok(f.dead, "finish: Headsman fells below 15%"); f = foe(); f.tag = "boss"; f.hp = f.full * 0.1; hit(f, 0.1); ok(not f.dead, "but no king"); f = foe(); f.hp = f.full * 0.2; hit(f, 0.1); ok(not f.dead, "nor anybody above")
func again() -> void:
	for q in [["archer", ["a", "a", "b"], 3], ["mangonel", ["a", "a", "a"], 2], ["colossus", ["a", "a", "a"], 3], ["axes", ["a", "a", "a"], 2], ["rockets", ["a", "a", "a"], 3], ["magma", ["a", "a", "a"], 4]]:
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
	for id: String in Ups.STEPS: for p: String in Ups.PICKS:
		var sums := []
		for show in [false, true]:
			seed(7); loud(show); stand(id, [p, p, p]); g.hp = 90.0; crowd(t, 10, 6.0); seed(3); for i in 160: g.step(0.05)
			sums.append(snappedf(t.dealt, 0.01)); if not show: loud(false)
		loud(false); if sums[0] != sums[1]: wrong.append([id, p, sums])
		if sums[0] <= 0.0: none.append([id, p])
	ok(wrong.is_empty() and none.is_empty(), "8 s of %d towers with every pick: the same damage with and without effects %s %s" % [Ups.STEPS.size(), wrong, none])
## Flames and shards lie where they should, and nothing is left behind.
func seen() -> void:
	loud(true); stand("axes", ["a", "b"]); var f := foe(); f.woes.mark = [1.2, 2.0]; hit(f); Blows.pools[f.cell] = {1: [1.0, 4, t]}; f.seen = true; var x := Woes.of(g); await frames(2); x._process(0.6); x._process(0.1); ok(x.fires.multimesh.visible_instance_count == 8 and x.cracks.multimesh.visible_instance_count == 1, "three flames on him, five on the ground, one shard above him: %d, %d" % [x.fires.multimesh.visible_instance_count, x.cracks.multimesh.visible_instance_count])
	idle(3.5); x._process(0.1); ok(x.fires.multimesh.visible_instance_count == 0 and x.cracks.multimesh.visible_instance_count == 0, "and then they are out")
	g.foes.clear(); for i in 120: one(["orc", "goblin"][i % 2], 2 + i % 9, 0.3, 50.0).woes = {"burn": {}, "mark": [1.1, 9.0]}
	for q: Foe in g.foes: q.seen = true; q.woes.burn[1] = [0.0, 99, t]
	var us := Time.get_ticks_usec(); for i in 100: x._process(0.016)
	us = (Time.get_ticks_usec() - us) / 100; var rule := Time.get_ticks_usec(); for i in 100: Blows.step(g, 0.016)
	rule = (Time.get_ticks_usec() - rule) / 100; ok(us < 900 and rule < 900, "120 of them on fire cost %d us a frame to show and %d to reckon" % [us, rule])
