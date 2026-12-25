extends RefCounted
## (The castle's own bowmen may pick at them meanwhile: a few points are not the nail.)
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 99.0; var i: int = c.road.find(c.road[c.reach(t)[0]]); var orc: Foe = c.one("orc", i, 0.5, 9999.0); var iron: Foe = c.one("ironclad", i, 0.2, 9999.0); var iron2: Foe = c.one("ironclad", i, 0.1, 9999.0); var all := [orc, iron, iron2]; for f in all: f.frozen = 99.0
	var land := func() -> void: for k in 40: t.cool = 99.0; c.g.step(0.05)
	t.target = null; c.ok(t.deed.ready() and t.target == iron, "the first armored one before anybody else"); t.deed.fires(t.target); land.call(); c.ok(c.near_(c.lost(iron), t.dmg() + 0.03 * iron.full, 0.5) and c.lost(orc) < 60.0, "the nail goes through his armor: %d (the others lost %s)" % [c.lost(iron), all.map(c.lost)]); c.ok(iron.bare_for > 1.5, "and leaves a crack for %.1f s more" % iron.bare_for)
	var was := iron.hp; c.g.strike(iron, 10.0, null); c.ok(c.near_(was - iron.hp, 10.0), "a weapon without an answer to armor does him all of its damage"); iron.bare_for = 3.0; c.ok(t.deed.aims() == iron2, "the next nail is for whoever is still whole")
	c.learn(t, ["a", "a", "b"]); t.cool = 99.0; for f in all: f.hp = f.full; f.bare_for = 0.0
	t.deed.fires(iron); land.call(); c.ok(all.filter(func(f): return c.lost(f) > 60.0).size() == 2, "Long Nail: two of them %s" % [all.map(c.lost)]); var big: Foe = c.one("troll", i, 0.5, 9999.0); c.ok(c.near_(c.hit(big), 10.0 + 0.06 * big.full), "Tall Coffin: 6% of his health with every nail")
	c.learn(t, ["b", "b", "a"]); iron.woes.clear(); t.deed.struck(iron, 5.0); c.ok(c.near_(iron.woes.mark[0], 1.4), "Crowbar: whoever is cracked takes 40% more"); c.ok(int(t.law.twin) == 3, "Nail Box: every third strike is a double one")
