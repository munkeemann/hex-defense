extends RefCounted
## One rule check for every skill of both commanders (called by tests.gd): a game put together by hand, without scene, pictures or sound.
var ok: Callable
var g: Node3D
var seen := {}
func game(who: String, learnt := []) -> Node3D:
	if g: close()
	Foe.bare = true; Foe.hush = {}; Tower.laws = []; Tower.fog = 0; Commanders.now = who
	g = load("res://scripts/game.gd").new(); g.quiet = true; g.w = World.new(); g.commander = who; g.board = Board.new(); g.board.w = g.w
	g.fx = Fx.new(); g.fx.quiet = true; g.sfx = Sfx.new(); g.sfx.quiet = true; g.hud = load("res://scripts/bot.gd").Mute.new(); g.castle = Node3D.new(); g.marshal = Node3D.new(); g.marks = Marks.new()
	for n in [g.board, g.fx, g.sfx, g.hud, g.castle, g.marshal, g.marks]: g.add_child(n)
	g.res = {"gold": 5000, "wood": 5000, "stone": 5000, "mana": 5000}; g.hp = 60.0; g.state = g.BUILD
	for s: String in learnt: learn(s)
	return g
func close() -> void: Foe.hush = {}; Tower.laws = []; g.free(); g = null
func learn(id: String) -> void:
	seen[id] = true; var b := Commanders.before(g.commander, id); if b and not b in g.skills: g.skills.append(b)          # only this one and what lies before it
	ok.call(Skills.learn(g, id), "%s can be learnt" % id)
func foe(kind: String, left: int) -> Foe:          # so many hexagons before the gate
	var f := Foe.new(); g.add_child(f); f.setup(kind, g.way(0)); f.i = f.path.size() - 1 - left; f.cell = f.path[f.i]; f.s = 0.5; f.lane = 0.0; f.place(g); g.foes.append(f); return f
func tower(id: String, v: Vector2i) -> Tower:
	var t := Tower.new(); t.id = id; t.d = Data.TOWERS[id]; t.cell = v; t.foot = Hex.stand(t.d.shape, v); t.model = Node3D.new(); t.add_child(t.model); g.add_child(t); t.aim_cells(g.w); g.towers[v] = t; g.w.occ[v] = v; Deeds.stand(g); return t
func lost(f: Foe, n: float, t: Tower) -> float: var was := f.hp; g.strike(f, n, t); return was - f.hp
func near(a: float, b: float) -> bool: return absf(a - b) < 0.02 * maxf(1.0, absf(b))
func night(kinds := []) -> void: g.queue = kinds; g.deeds.clear(g); g.queue = []; g.state = g.NIGHT
func all(ok_: Callable) -> void:
	ok = ok_; order(); light(); realm(); fire(); forge(); greed(); buying()
	for who: String in Commanders.ORDER: for s: Dictionary in Commanders.skills(who): ok.call(seen.has(s.id), "%s has a check" % s.id)
	close()

func order() -> void:
	game("marshal"); var a := tower("archer", Vector2i(6, 8)); var b := tower("archer", Vector2i(6, 9)); var c := tower("archer", Vector2i(12, 3)); var base: float = c.dmg()
	learn("ranks"); ok.call(near(a.dmg(), base * 1.12) and near(b.dmg(), base * 1.12) and near(c.dmg(), base), "Close Ranks: two side by side, not the one alone")
	learn("drill"); ok.call(near(c.dmg(), base * 1.25) and near(a.dmg(), base * 1.25 * 1.12), "Drill: militia towers"); var d := tower("ballista", Vector2i(14, 3)); ok.call(near(d.law.get("dmg", 1.0), 1.0), "Drill: no guard tower")
	learn("banner"); ok.call(near(c.dmg(), base * 1.25 * 1.05), "One Banner: four towers, 5%"); g.towers.erase(d.cell); g.w.occ.erase(d.cell); Deeds.stand(g); ok.call(near(c.dmg(), base * 1.25), "One Banner: three are none"); g.towers[d.cell] = d
	learn("legion"); ok.call(near(c.wait(), Data.TOWERS.archer.cd * 0.75) and near(d.wait(), Data.TOWERS.ballista.cd * 0.75), "The Legion: militia and guard"); var e := tower("trebuchet", Vector2i(16, 3)); ok.call(near(e.wait(), Data.TOWERS.trebuchet.cd), "The Legion: no third tier")
func light() -> void:
	game("marshal", ["vigil"]); night(); var home: Vector2i = g.w.land.castle; var f := foe("orc", 3); f.bear(["stealth"])
	for i in f.path.size(): if Hex.dist(f.path[i], home) == 6: f.i = i; f.cell = f.path[i]
	Traits.look(g); ok.call(Hex.dist(f.cell, home) == 6 and not f.hidden, "Vigil: seen six hexagons from the castle")
	g.skills = []; Traits.look(g); ok.call(f.hidden, "without it he is not")
	game("marshal"); var arrow: float = g.bow(); learn("wall"); ok.call(near(g.bow(), arrow * 3.0), "Blessed Arrows: the castle's bowmen strike three times as hard")
	game("marshal"); var t := tower("archer", Vector2i(6, 8)); var o := foe("troll", 6); var plain := lost(o, 10.0, t); learn("dawnstar"); ok.call(near(lost(o, 10.0, t), plain), "Dawnstar: nothing more on the plain")
	for k in ["air", "stealth"]: o.bear([k]); ok.call(near(lost(o, 10.0, t), plain * 1.5), "Dawnstar: +50%% on %s" % k)
	game("marshal", ["angel"]); night(); var bird := foe("goblin", 2); bird.bear(["air"]); var weak := foe("orc", 1); var strong := foe("troll", 3); var out := foe("troll", 14); g.deeds.step(g, 1.1)
	ok.call(near(strong.full - strong.hp, g.deeds.angel_dmg(g)) and bird.dead and weak.hp == weak.full and out.hp == out.full, "Angel of Dawn: strikes who flies and the strongest, not the others"); var hp: float = strong.hp; g.deeds.step(g, 1.0); ok.call(strong.hp == hp, "and rests"); g.deeds.step(g, 1.6); ok.call(strong.hp < hp, "2.5 s")
	var times := [0, 0, 0]; strong.hp = 1e9; weak.hp = 1e9; for i in 1000:          # 70 seconds in steps that go into none of the pauses: what a step runs over counts for the next
		var was := [g.castle_cd, g.deeds.angel_in, g.deeds.burn_in]; g.guard(0.07); g.deeds.step(g, 0.07); var now := [g.castle_cd, g.deeds.angel_in, g.deeds.burn_in]; for k in 3: times[k] += int(now[k] > was[k])
	ok.call(times[0] >= 87 and times[1] >= 27 and times[2] >= 139, "the castle's bowmen, the angel and burning ground lose no time in large steps: %s of 87, 28 and 140" % [times])
func realm() -> void:
	game("marshal"); g.next_day(); var plain: float = g.hp; learn("menders"); g.hp = 60.0; g.next_day(); ok.call(near(g.hp, plain + 4.0), "Menders: +4 a dawn")
	game("marshal"); g.day = 2; var was: int = g.dawn_gift().gold; learn("toll"); ok.call(g.dawn_gift().gold == was + 20 * g.w.land.spawn.size() and Data.DAWN.gold == was, "Road Toll: +20 gold for each gate"); g.day = 0; ok.call(g.toll() == 20 * range(g.w.land.spawn.size()).filter(g.awake).size(), "only those that are open")
	game("marshal", ["sanctuary"]); night(); for i in 4: g.foe_hits(foe("orc", 0))
	ok.call(g.hp == 60.0 and g.foes.is_empty() and g.through == 4 and g.night_lost == 0.0, "Sanctuary: the first four do no harm"); g.foe_hits(foe("orc", 0)); ok.call(near(g.hp, 60.0 - Data.FOES.orc.hit), "the fifth does"); g.deeds.clear(g); g.foe_hits(foe("orc", 0)); ok.call(near(g.hp, 60.0 - Data.FOES.orc.hit), "the next night anew")
	game("marshal"); var f := foe("orc", 2); var r := f.rate(); var there: Vector3 = g.will_be(f, 0.8); learn("peace"); var out := foe("orc", 15); ok.call(near(f.rate(), r * 0.75) and near(out.rate(), 1.0), "King's Peace: a quarter slower near the castle, not elsewhere")
	ok.call(f.at.distance_to(g.will_be(f, 0.8)) < f.at.distance_to(there), "and stones are thrown where he will be then")
func fire() -> void:
	game("thane"); ok.call(Deeds.hot(g) == 1.0, "nothing learnt: fire burns as always"); learn("tinder"); ok.call(near(Deeds.hot(g), 1.4), "Tinder: burning +40%")
	var a := foe("orc", 5); var b := foe("orc", 5); var c := foe("orc", 9); ok.call(Deeds.leaps(g, a).is_empty(), "no Wildfire yet"); learn("spread"); ok.call(Deeds.leaps(g, a) == [b] and not c in Deeds.leaps(g, a), "Wildfire: leaps to who is near")
	var k := tower("kettle", Vector2i(3, 3)); Blows.ignite(a, k, 20.0, 3.0); a.hp = 1.0; for i in 6: Blows.step(g, 0.25)
	ok.call(a.dead or not a in g.foes, "he burns to death"); ok.call(b.woes.has("burn") and b.hp < Data.FOES.orc.hp and not c.woes.has("burn") and near(c.hp, Data.FOES.orc.hp), "his real fire goes on to his neighbour and hurts him, not the one far off")
	var big := tower("rockets", Vector2i(12, 3)); var small := tower("axes", Vector2i(14, 3)); var hit: float = big.dmg(); var wide: float = big.splash(); var blow: float = small.dmg(); learn("blast"); ok.call(near(big.dmg(), hit * 1.2) and near(big.splash(), wide + 0.4), "Big Bang: rockets +20%%, their blast %.1f, then %.1f" % [wide, big.splash()]); ok.call(near(small.dmg(), blow), "Big Bang: no axes")
	game("thane", ["wyrm"]); var crowd := []; for i in 10: crowd.append([0.0, "orc", 0])
	night(crowd); var l := []; for i in 10: l.append(foe("orc", 14 + i / 2))
	var alone := foe("orc", 25); g.queue = [[999.0, "orc", 0]]; g.deeds.step(g, 0.1); ok.call(not g.deeds.flown, "The Old Wyrm waits while the crowd grows")
	l[0].hp -= 89.0; g.deeds.step(g, 0.6); ok.call(g.deeds.flown and g.deeds.flight.cells.size() == Deeds.WYRM.road, "he comes when it begins to melt"); for i in 60: g.deeds.step(g, 0.1)
	ok.call(l.all(func(f): return f.dead) and not alone.dead, "his fire takes the crowd, not who is far behind"); g.deeds.peak = 9999.0; for i in 30: g.deeds.step(g, 0.1)
	ok.call(g.deeds.flight.is_empty(), "once a night"); g.deeds.clear(g); ok.call(not g.deeds.flown and g.deeds.embers.is_empty(), "the next night again")
	for f: Foe in g.foes.duplicate(): g.foes.erase(f); f.free()
	var road: Array = g.way(0); for i in 4: var h := foe("goblin", 9 + i); h.bear(["air"]); h.path = ([Vector2i(-40, -40)] as Array[Vector2i]) + h.path; h.i += 1          # a line of their own through the air
	var on: Array = g.deeds.thickest(g); ok.call(on[0] > 0.0 and on[1] == road, "flyers over a road call him too, and he burns the road")
func forge() -> void:
	game("thane"); var t := tower("axes", Vector2i(6, 8)); var n := t.dmg(); var c: Dictionary = g.up_cost(t); learn("anvil"); ok.call(near(t.dmg(), n * 1.1), "Good Steel: +10% damage")
	learn("forgeworks"); var less: Dictionary = g.up_cost(t); ok.call(less.gold == int(c.gold * 0.75 / 5.0) * 5 and less.get("wood", 0) == c.get("wood", 0), "Forgeworks: a quarter less gold, the same wood")
	var f := foe("troll", 5); var h := lost(f, 10.0, t); f.bear(["armor"]); learn("breakers"); ok.call(near(lost(f, 10.0, t), h * 1.5), "Armor Breakers: +50% on armor"); f.bear([]); ok.call(near(lost(f, 10.0, t), h), "and only there")
	learn("overheat"); ok.call(near(t.wait(), Data.TOWERS.axes.cd * 0.8), "Overheat: a fifth faster")
func greed() -> void:
	game("thane"); g.state = g.NIGHT; var was: int = g.res.gold; g.foe_dies(foe("orc", 5)); var plain: int = g.res.gold - was; g.state = g.BUILD; learn("loot"); was = g.res.gold; g.foe_dies(foe("orc", 5)); ok.call(g.res.gold - was == plain + 1 and Data.FOES.orc.gold == plain, "Plunder: +1 gold")
	for back in [0.6, 0.9]:
		if back == 0.9: learn("scrap")
		var t := tower("axes", Vector2i(6, 8)); t.spent = {"gold": 100}; t.day = -1; was = g.res.gold; g.remove(t.cell); ok.call(g.res.gold - was == int(back * 100) and g.towers.is_empty(), "Scrap: %d%% back" % (back * 100))
	g.res.gold = 0; var t := tower("axes", Vector2i(6, 8)); var f := foe("troll", 5); g.res.gold = 5000; learn("oath"); g.hp = 49.0; ok.call(near(lost(f, 10.0, t), 13.0), "Blood Oath: castle below half, +30%"); g.hp = 50.0; ok.call(near(lost(f, 10.0, t), 10.0), "not at half"); ok.call(near(lost(f, 10.0, null), 10.0 if not f.armored else 5.0), "and towers only")
	learn("hoard"); g.res.gold = 450; ok.call(near(lost(f, 10.0, t), 10.8), "Dragon Hoard: 450 gold, +8%"); g.res.gold = 9000; ok.call(near(lost(f, 10.0, t), 13.0), "30% at most")
func buying() -> void:
	game("marshal"); g.res.gold = 100; ok.call(Skills.why_not(g, "drill").begins_with("First") and not Skills.learn(g, "drill"), "the first of a branch comes first"); ok.call(Skills.learn(g, "ranks") and g.res.gold == 10, "it costs what it says"); ok.call(not Skills.learn(g, "ranks"), "once only"); ok.call(Skills.why_not(g, "drill").begins_with("You need"), "and nothing on credit"); g.res.gold = 999; g.state = g.NIGHT; ok.call(not Skills.learn(g, "drill"), "only by day")
	ok.call(Skills.can_learn(g).is_empty() and not Skills.learn(g, "axes"), "no skill of that name"); g.state = g.BUILD; ok.call("drill" in Skills.can_learn(g), "what can be paid now")
