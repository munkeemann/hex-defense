extends RefCounted
## One rule check for every skill of all commanders (called by tests.gd): a game put together by hand, without scene, pictures or sound.
var ok: Callable
var g: Node3D
var seen := {}
func game(who: String, learnt := []) -> Node3D:
	if g: close()
	Foe.bare = true; Foe.hush = {}; Tower.laws = []; Tower.fog = 0; Commanders.now = who; Commanders.allies = []
	g = load("res://scripts/game.gd").new(); g.quiet = true; g.w = World.new(); g.commander = who; g.board = Board.new(); g.board.w = g.w
	g.fx = Fx.new(); g.fx.quiet = true; g.sfx = Sfx.new(); g.sfx.quiet = true; g.hud = load("res://scripts/bot.gd").Mute.new(); g.castle = Node3D.new(); g.marshal = Node3D.new(); g.marks = Marks.new()
	for n in [g.board, g.fx, g.sfx, g.hud, g.castle, g.marshal, g.marks]: g.add_child(n)
	g.res = {"gold": 5000, "wood": 5000, "stone": 5000, "mana": 5000, "silver": 500}; g.hp = 60.0; g.state = g.BUILD
	for s: String in learnt: learn(s)
	return g
func close() -> void: Commanders.allies = []; Foe.hush = {}; Tower.laws = []; g.free(); g = null
func learn(id: String) -> void:
	seen[id] = true; var b := Commanders.before(g.commander, id); if b and not b in g.skills: g.skills.append(b)          # only this one and what lies before it
	ok.call(Skills.learn(g, id), "%s can be learnt" % id)
func foe(kind: String, left: int) -> Foe:          # so many hexagons before the gate
	var f := Foe.new(); g.add_child(f); f.setup(kind, g.way(0)); f.i = f.path.size() - 1 - left; f.cell = f.path[f.i]; f.s = 0.5; f.lane = 0.0; f.place(g); g.foes.append(f); return f
func tower(id: String, v: Vector2i) -> Tower:
	var t := Tower.new(); t.id = id; t.d = Data.TOWERS[id]; t.cell = v; t.foot = Hex.stand(t.d.shape, v); t.model = Node3D.new(); t.add_child(t.model); g.add_child(t); t.aim_cells(g.w); g.towers[v] = t; g.w.occ[v] = v; Deeds.stand(g); return t
func lost(f: Foe, n: float, t: Tower) -> float: var was := f.hp; g.strike(f, n, t); return was - f.hp
## The share a skill of the Toll Keeper promises on its card, the number between this sign and the next %: what it does is held against its own words, whatever the numbers are.
func promised(id: String, sign_: String) -> float: var n: int = Commanders.skill("tollkeeper", id).text.get_slice(sign_, 1).get_slice("%", 0).to_int(); ok.call(n > 0, "%s: its card names a number" % id); return n / 100.0
func near(a: float, b: float) -> bool: return absf(a - b) < 0.02 * maxf(1.0, absf(b))
func night(kinds := []) -> void: g.queue = kinds; g.deeds.clear(g); g.queue = []; g.state = g.NIGHT
func all(ok_: Callable) -> void:
	ok = ok_; order(); light(); realm(); fire(); forge(); greed(); silver(); debts(); feathers(); tide(); fleet(); pearl(); roots(); claws(); growth(); buying(); lent()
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
func fallen(kind := "orc") -> int: var was: int = g.res.silver; g.foe_dies(foe(kind, 5)); return g.res.silver - was
func silver() -> void:
	game("tollkeeper"); g.state = g.NIGHT; ok.call(fallen("troll") == 0, "nothing learnt: nobody pays"); g.state = g.BUILD; learn("coin"); night(); var got := 0; for i in 20: got += fallen()
	ok.call(got == 2, "Handling Fee: twenty fallen, two silver"); g.state = g.BUILD; g.res.silver = 45; ok.call(Toll.dawn(g).silver == Toll.KEEPS, "every dawn %d silver" % Toll.KEEPS); learn("purse"); g.res.silver = 45; ok.call(Toll.dawn(g).silver == Toll.KEEPS + 4, "Interest: 45 kept, 4 more"); g.res.silver = 900; ok.call(Toll.dawn(g).silver == Toll.KEEPS + 10, "10 at most")
	learn("scale"); night(); ok.call(fallen("troll") == 4 and fallen() == 0, "Grave Goods: a troll 4, an orc none"); g.state = g.BUILD
	learn("chest"); g.res.silver = 0; var t := tower("archer", Vector2i(6, 8)); var f := foe("troll", 5); g.res.silver = 52; ok.call(near(lost(f, 10.0, t), 10.0 * (1.0 + 10 * promised("chest", "+"))), "The Open Vault: 52 silver, ten times what its card promises"); g.res.silver = 900; ok.call(near(lost(f, 10.0, t), 10.0 * (1.0 + promised("chest", ", "))), "and at most as much as it says")
func debts() -> void:
	game("tollkeeper"); var t := tower("archer", Vector2i(6, 8)); var f := foe("troll", 5); Deed.mark(f, 1.2, 9.0); ok.call(near(lost(f, 10.0, t), 12.0), "a mark of a fifth"); learn("book"); ok.call(near(lost(f, 10.0, t), 12.0 * (1.0 + promised("book", "+"))), "First Reminder: on top what its card promises"); ok.call(near(lost(foe("troll", 5), 10.0, t), 10.0), "only on the marked")
	learn("seal"); g.hp = 60.0; var x := Deed.new(); x.t = t; x.g = g; ok.call(x.pay_health(3) and near(g.hp, 58.0) and x.pay_health(1) and near(g.hp, 57.0), "Small Print: 3 cost 2, 1 stays 1"); g.hp = 11.0; ok.call(not x.pay_health(3) and g.hp == 11.0, "and never below ten")
	learn("hourglass"); g.bled = 0.0; var o := foe("troll", 5); ok.call(near(lost(o, 10.0, t), 10.0), "Arrears: nothing lost, nothing owed"); Deed.bleeds(g, 12.0, null); ok.call(near(lost(o, 10.0, t), 11.2), "12 lost, +12%"); Deed.bleeds(g, 90.0, null); ok.call(near(lost(o, 10.0, t), 12.5), "25% at most")
	learn("chain"); g.bled = 0.0; night(); f.woes.clear(); o.woes.clear(); var king := foe("juggernaut", 9); g.deeds.step(g, 2.1); ok.call(king.woes.has("notice") and near(king.woes.mark[0], 1.4) and not f.woes.has("notice"), "The Final Notice: the strongest, 40% more"); var was: int = g.res.silver; g.foe_dies(king); ok.call(g.res.silver - was == 5, "and he pays 5 silver"); g.deeds.step(g, 5.0); ok.call(not f.woes.has("notice") and not o.woes.has("notice"), "then ten seconds none")
func feathers() -> void:
	game("tollkeeper", ["lantern"]); night(); var home: Vector2i = g.w.land.castle; var f := foe("orc", 3); f.bear(["stealth"])
	for i in f.path.size(): if Hex.dist(f.path[i], home) == 7: f.i = i; f.cell = f.path[i]
	Traits.look(g); ok.call(not f.hidden, "Raven Scouts: seen seven hexagons from the castle"); g.state = g.BUILD
	game("tollkeeper"); var t := tower("archer", Vector2i(6, 8)); var o := foe("troll", 6); o.bear(["air"]); var plain := lost(o, 10.0, t); learn("feather"); ok.call(near(lost(o, 10.0, t), plain * 1.4), "Clipped Wings: +40% on flyers")
	learn("raven"); night(); var m := tower("mangonel", Vector2i(12, 3)); ok.call(not Traits.may(m, o), "a mangonel strikes no flyer"); g.deeds.step(g, 1.1); ok.call(o.pulled and Traits.may(m, o) and lost(o, 5.0, m) > 0.0, "A Murder of Ravens: he is pulled down and it does"); for i in 62: Blows.step(g, 0.05)
	ok.call(not o.pulled and not Traits.may(m, o), "after 3 s he is up again")
	g.state = g.BUILD; learn("gargoyle"); night(); for q: Foe in g.foes.duplicate(): g.foes.erase(q); q.free()
	var close := foe("troll", 2); var off := foe("troll", 14); g.deeds.step(g, 1.1); ok.call(near(close.full - close.hp, Toll.GARGOYLE.dmg * g.might()) and off.hp == off.full and close.frozen > 0.0, "The Gate Gargoyle: strikes who is nearest to the gate and holds him"); var hp: float = close.hp; g.deeds.step(g, 1.0); ok.call(close.hp == hp, "and rests"); g.deeds.step(g, 2.1); ok.call(close.hp < hp, "3 s")
func tide() -> void:
	game("admiral"); var t := tower("archer", Vector2i(6, 8)); var o := foe("troll", 8); Tide.throw_back(g, o, 2.0); ok.call(near(o.woes.push, 1.0) and not o.woes.has("wet"), "nothing learnt: a troll thrown half as far, and dry")
	learn("spray"); o = foe("orc", 8); Tide.throw_back(g, o, 1.0); ok.call(near(o.woes.wet, 4.0), "Sea Spray: thrown, he is soaked for 4 s"); learn("boots"); night(); g.deeds.step(g, 0.3); ok.call(near(o.rate(), 0.8), "Wet Boots: a fifth slower"); var dry := foe("orc", 9); g.deeds.step(g, 0.3); ok.call(near(dry.rate(), 1.0), "who is dry is not")
	g.state = g.BUILD; var was := lost(o, 10.0, t); learn("undertow"); ok.call(near(was, 10.0) and near(lost(o, 10.0, t), 12.0) and near(lost(dry, 10.0, t), 10.0), "Undertow: a fifth more on the soaked, on nobody else")
	learn("squall"); night(); for q: Foe in g.foes.duplicate(): g.foes.erase(q); q.free()
	var l := range(6).map(func(k): return foe("orc", 9 + k % 2)); var bird := foe("harpy", 9); g.deeds.step(g, 0.3); ok.call(not g.deeds.tide.blown, "The Great Squall waits until they are near"); var first := foe("goblin", 5); var troll := foe("troll", 9)
	for i in 60: g.deeds.step(g, 0.05)
	ok.call(l.all(func(f): return near(f.woes.get("push", 0.0), 6.0) and f.woes.has("wet")) and near(first.woes.push, 6.0) and near(troll.woes.push, 3.0) and not bird.woes.has("push"), "then it blows all on foot back by 6, trolls by 3, no flyers"); for f: Foe in l: f.woes.erase("push")
	for i in 60: g.deeds.step(g, 0.05)
	ok.call(l.all(func(f): return not f.woes.has("push")), "once a night"); ok.call(l.all(func(f): return f.woes.get("throws", 0) == 0), "and it is not one of their four throws"); g.state = g.BUILD
func fleet() -> void:
	game("admiral", ["seas"]); var o := foe("orc", 8); ok.call(near(Tide.throw_back(g, o, 1.0), 1.5), "Heavy Seas: half a hexagon farther"); learn("headwind"); var h := foe("harpy", 8); night(); g.deeds.step(g, 0.3); ok.call(near(h.rate(), 0.75), "Headwind: flyers a quarter slower")
	g.state = g.BUILD; learn("landing"); o.hp = o.full; o.woes.erase("push"); night(); g.deeds.step(g, 0.3); ok.call(near(o.full - o.hp, o.full * 0.05), "Hard Landing: 5% when he comes down"); var hp := o.hp; g.deeds.step(g, 0.3); ok.call(o.hp == hp, "once for each throw")
	g.state = g.BUILD; learn("ride"); night(); for q: Foe in g.foes.duplicate(): g.foes.erase(q); q.free()
	var l := range(5).map(func(_k): return foe("orc", 9)); for i in 600: g.deeds.step(g, 0.05)
	ok.call(l.all(func(f): return near(f.rate(), 0.7) and near(f.woes.get("mark", [1.0])[0], 1.2)), "The Admiral Rides: under his ray 30% slower, 20% more damage"); var out := foe("orc", 1); g.deeds.step(g, 0.3); ok.call(near(out.rate(), 1.0), "elsewhere not"); g.state = g.BUILD
func pearl() -> void:
	game("admiral"); ok.call(Tide.dawn(g).is_empty(), "no pearls without divers"); learn("pearls"); ok.call(Tide.dawn(g).mana == 15 and g.gains().any(func(q): return q[0] == "mana" and q[1] == 15), "Pearl Divers: 15 mana each dawn")
	learn("salt"); night(); var i := foe("ironclad", 8); Tide.throw_back(g, i, 1.0); ok.call(near(i.bare_for, 4.0), "Salt Water: thrown, his armor is off for 4 s"); var k := foe("ironclad", 7); Deed.hold(k, 1.0); g.deeds.step(g, 0.3); ok.call(k.bare_for > 3.0, "held, too")
	var was: int = g.res.mana; var o := foe("orc", 6); var big := foe("troll", 6); Tide.throw_back(g, o, 1.0); Deed.hold(big, 1.0); g.deeds.step(g, 0.3); var brought: int = Tide.CATCH.one + Tide.CATCH.big; ok.call(g.res.mana == was + brought and Tide.CATCH.one > 0 and Tide.CATCH.big > Tide.CATCH.one, "the first throw or hold brings mana: %d, a troll %d" % [Tide.CATCH.one, Tide.CATCH.big]); o.woes.erase("again"); Tide.throw_back(g, o, 1.0); g.deeds.step(g, 0.3); ok.call(g.res.mana == was + brought, "only the first")
	g.state = g.BUILD; var wet := Vector2i(-1, -1); var far := wet; for v: Vector2i in g.w.h: if not g.w.wades(v): if Hex.near(v.x & 1, Tide.SHORE).any(func(q): return g.w.h.has(v + q[1]) and g.w.wades(v + q[1])): wet = v
	else: far = v
	var a := tower("archer", wet); var b := tower("archer", far); var n: float = b.dmg(); learn("shore"); ok.call(near(a.dmg(), n * 1.15) and near(b.dmg(), n), "Shore Lights: 15% more beside water, elsewhere nothing")
	learn("crab"); night(); for q: Foe in g.foes.duplicate(): g.foes.erase(q); q.free()
	var king := foe("juggernaut", 9); foe("orc", 8); for t_ in 14: g.deeds.step(g, 0.25)
	ok.call(king.woes.has("crab") and king.bare_for > 0.0 and king.rate() < 0.8 and near(king.woes.mark[0], 1.25), "Sea Change: the strongest is a crab: slow, without armor, easier to hit"); for t_ in 100: Blows.step(g, 0.05)
	ok.call(not king.woes.has("crab"), "for a while"); g.state = g.BUILD
## A hexagon beside a wood, and one far from any.
func by_wood(beside: bool) -> Vector2i:
	for v: Vector2i in g.w.h: if g.w.feat.get(v, "") != "forest" and not g.w.occ.has(v) and (g.w.near(v, func(u): return g.w.feat.get(u, "") == "forest") > 0) == beside: return v
	return Vector2i.ZERO
func roots() -> void:
	game("druid"); var t := tower("archer", Vector2i(6, 8)); var o := foe("orc", 8); lost(o, 10.0, t); ok.call(near(o.rate(), 1.0), "nothing learnt: a blow slows nobody"); learn("ivy"); lost(o, 10.0, t); ok.call(near(o.rate(), 0.9), "Ankle Ivy: a tenth slower"); g.strike(foe("orc", 9), 10.0, null); ok.call(near(g.foes[-1].rate(), 1.0), "only from the blow of a tower")
	var a := tower("archer", by_wood(true)); var b := tower("archer", by_wood(false)); var n := b.dmg(); learn("edge"); ok.call(near(a.dmg(), n * 1.15) and near(b.dmg(), n), "Wood's Edge: 15% more beside a wood, elsewhere nothing")
	learn("overgrown"); var w := foe("goblin", 9); var bird := foe("harpy", 9); ok.call(near(w.rate(), 0.9) and near(bird.rate(), 1.0), "Tall Grass: whoever walks a tenth slower, no flyer"); var far: Array = g.way(0); ok.call(far == w.path, "and no road has moved")
	g.w.feat[Hex.next(far[far.size() - 6], 0)] = "forest"; learn("wakes"); night(); ok.call(g.deeds.grove.trees.size() > 0 and g.deeds.grove.trees.size() <= 8, "The Wood Wakes: %d woods beside the road" % g.deeds.grove.trees.size()); for q: Foe in g.foes.duplicate(): g.foes.erase(q); q.free()
	var v: Vector2i = g.deeds.grove.trees[0][0]; var i := far.find_custom(func(u): return Hex.dist(u, v) <= 2); var x := foe("orc", far.size() - 1 - i); bird = foe("harpy", 1); bird.cell = x.cell; var other := foe("orc", 0); other.cell = Vector2i(-50, -50); for k in 80: g.deeds.step(g, 0.05)
	ok.call(x.hp < x.full and x.slow > 0.0 and other.hp == other.full and bird.hp == bird.full, "they strike whoever walks by, nobody farther off or in the air"); g.state = g.BUILD
func claws() -> void:
	game("druid"); var t := tower("archer", Vector2i(6, 8)); var o := foe("troll", 8); var dry := foe("troll", 9); Deed.slow(o, 0.8, 5.0); var was := lost(o, 10.0, t); learn("prey"); ok.call(near(lost(o, 10.0, t), was * 1.15) and near(lost(dry, 10.0, t), was), "Easy Prey: 15% more on whoever is slowed")
	var owls := tower("owl_hollow", Vector2i(10, 4)); var hives := tower("wild_hives", Vector2i(16, 4)); var n := hives.dmg(); var m := t.dmg(); learn("eyes"); ok.call(near(hives.dmg(), n * 1.2) and hives.knows.has("sight") and owls.knows.has("sight") and near(t.dmg(), m), "Night Eyes: beasts strike harder and see the stealthed, archers do not")
	learn("herd"); var weak := foe("troll", 7); weak.hp = weak.full * 0.12; lost(weak, weak.full * 0.04, t); ok.call(weak.dead, "Thin the Herd: below 12% he falls"); var king := foe("juggernaut", 7); king.tag = "boss"; king.hp = king.full * 0.08; lost(king, 0.5, t); ok.call(not king.dead, "a king at 8% stands"); king.hp = king.full * 0.055; lost(king, 0.5, t); ok.call(king.dead, "at 6% he falls too")
	learn("owl"); for q: Foe in g.foes.duplicate(): g.foes.erase(q); q.free()
	night(); var near_ := foe("orc", 3); var seen_ := foe("orc", 2); var thief := foe("sneak", 9); thief.hidden = true; t.cells = {seen_.cell: 0, near_.cell: 0}; owls.cells = {}; hives.cells = {}; ok.call(Grove.quarry(g) == thief, "The Brown Owl looks for whom no tower has before it"); for k in 60: g.deeds.step(g, 0.05)
	ok.call(thief.hp < thief.full and near_.hp == near_.full, "and strikes him"); g.foes.erase(thief); thief.free(); var bird := foe("harpy", 12); t.cells[bird.cell] = 0; t.knows.air = true; ok.call(Grove.quarry(g) == bird, "nobody like that: a flyer"); g.state = g.BUILD
func growth() -> void:
	game("druid"); g.day = 1; var t := tower("archer", Vector2i(6, 8)); t.day = 1; var n := t.dmg(); var r := t.base_range(); learn("rings"); ok.call(near(t.dmg(), n), "Tree Rings: a new tower has none"); g.day = 5; g.uphold(); ok.call(near(t.dmg(), n * 1.12), "four dawns: 12%"); g.day = 20; g.uphold(); ok.call(near(t.dmg(), n * 1.24), "24% at most")
	ok.call(Grove.dawn(g).is_empty(), "no camp, no wood"); learn("windfall"); g.works[Vector2i(2, 2)] = {"id": "lumber_camp"}; g.works[Vector2i(2, 3)] = {"id": "lumber_camp"}; ok.call(Grove.dawn(g).get("wood", 0) == 12, "Windfall: 6 wood for each of two camps"); g.works.clear()
	g.day = 5; learn("long_roots"); ok.call(t.base_range() == r, "Long Roots: not after four dawns"); g.day = 6; g.uphold(); ok.call(t.base_range() == r + 1, "after five it reaches one farther"); g.day = 20; learn("summers"); ok.call(near(t.dmg(), n * (1.0 + 0.06 * 19)), "Hundred Summers: twice as fast and without end")
## The Marshal with the Thane's Fire beside him.
func lent() -> void:
	game("marshal"); var plain := Commanders.towers().duplicate(); ok.call(not "axes" in plain and Commanders.skill("marshal", "tinder").is_empty() and Commanders.open_skills("marshal").size() == 12, "alone he has his own towers and twelve skills")
	var purse: Dictionary = g.res.duplicate(); Commanders.allies = [{"who": "thane", "branch": "fire", "day": 6}]; g.skills.append("tinder"); g.uphold()
	ok.call(near(Deeds.hot(g), 1.4) and g.res == purse, "the Thane's Fire: Tinder is there and nothing was paid"); ok.call(Commanders.towers().size() == plain.size() + 6 and Commanders.open_skills("marshal").size() == 16, "six towers and four skills more")
	ok.call(Skills.why_not(g, "spread") == "House level 2" and not Skills.learn(g, "spread"), "Wildfire waits for the house"); var h := tower("seat_thane", Vector2i(12, 8)); ok.call(Skills.why_not(g, "spread") == "House level 2" and g.rank_for("axes") == 1 and g.rank_for("hammer") == 1, "level 1 opens the first tier"); h.lvl = 2
	ok.call(Skills.learn(g, "spread") and g.res.gold == purse.gold - 150, "level 2: Wildfire, for its price"); ok.call(not Skills.learn(g, "anvil") and not "anvil" in Skills.can_learn(g), "Good Steel stays with him: another branch")
	var a := tower("axes", Vector2i(6, 8)); var n := a.dmg(); learn("drill"); ok.call(near(a.dmg(), n * 1.25), "the Marshal's Drill holds for the Thane's axes"); learn("banner"); for v in [Vector2i(3, 3), Vector2i(14, 3)]: tower("archer", v)
	ok.call(near(a.aid, 1.0), "three towers and a house are no four"); tower("archer", Vector2i(16, 3)); ok.call(near(a.aid, 1.05), "four towers are"); ok.call(near(h.dmg(), 0.0) and h.law.is_empty() and h.owes() == 0, "nothing holds for the house itself")
func buying() -> void:
	game("marshal"); g.res.gold = 100; ok.call(Skills.why_not(g, "drill").begins_with("First") and not Skills.learn(g, "drill"), "the first of a branch comes first"); ok.call(Skills.learn(g, "ranks") and g.res.gold == 10, "it costs what it says"); ok.call(not Skills.learn(g, "ranks"), "once only"); ok.call(Skills.why_not(g, "drill").begins_with("You need"), "and nothing on credit"); g.res.gold = 999; g.state = g.NIGHT; ok.call(not Skills.learn(g, "drill"), "only by day")
	ok.call(Skills.can_learn(g).is_empty() and not Skills.learn(g, "axes"), "no skill of that name"); g.state = g.BUILD; ok.call("drill" in Skills.can_learn(g), "what can be paid now")
