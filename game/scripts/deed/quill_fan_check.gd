extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); var l := []; for k in ["orc", "harpy", "goblin"]: l.append(c.foe(k, 100.0))
	t.deed.fires(l[0]); c.ok(l.all(func(f): return c.near_(c.lost(f), t.dmg())), "one snap strikes all in the fan, flyers too: %.1f" % c.lost(l[0]))
	for i in 9: t.deed.fires(l[0])
	c.ok(c.near_(t.deed.left, 0.75) and t.deed.says()[0][1] == "75%", "after ten snaps a quarter of its quills is gone"); for i in 90: t.deed.fires(l[0])
	c.ok(c.near_(t.deed.left, 0.3) and t.deed.count() == 3, "bald it keeps a third"); t.deed.dusk(); c.ok(t.deed.left == 1.0, "next dusk all are back")
	c.learn(t, ["b", "b", "b"]); t.deed.fires(l[0]); c.ok(c.near_(t.deed.left, 0.985) and l[0].bare_for > 3.0, "Spare Quills: half as fast; Steel Nibs: armor off"); t.deed.step(2.0); c.ok(t.deed.left == 1.0, "Raven Tailor sews them back on")
	c.learn(t, ["a", "a"]); t.deed.fires(l[0]); c.ok(t.base_range() == 3 + Data.LEVELS[3].range and c.near_(l[0].rate(), 0.75), "Long Quills: reach %d; Bad Ink: pace %.2f" % [t.base_range(), l[0].rate()])
