extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; c.g.hp = 100.0; var t: Tower = c.put(); var d: Deed = t.deed; c.g.slain = 0; c.ok(d.pick == 1, "a new one takes its offering unless told not to"); d.pick = 0
	Deed.nightfall(c.g); c.ok(c.g.hp == 100.0 and d.brings().silver == 0, "nothing offered, nothing in it"); d.pick = 1; Deed.nightfall(c.g); c.ok(c.g.hp == 95.0 and d.brings().silver == 10 and d.brings().gold == 30, "5 health for 10 silver and 30 gold")
	c.learn(t, ["a"]); c.ok(d.brings().silver == 17 and d.brings().gold == 50, "Deeper Bowl at level 2: 17 and 50 gold"); c.learn(t, ["a", "a"]); c.g.slain = 34; c.ok(d.brings().silver == 23, "Raven Clerk: 34 slain bring 3 more"); c.g.slain = 0
	c.learn(t, ["b", "b", "a"]); d.pick = 2; c.g.hp = 100.0; Deed.nightfall(c.g); c.ok(c.g.hp == 94.0 and d.brings().silver == 38 and d.options().size() == 3, "Soft Bargain and Second Bowl: 6 health for 38 silver")
	c.learn(t, ["a", "a", "b"]); d.pick = 1; c.g.hp = 90.0; Deed.nightfall(c.g); d.dawn(); c.ok(c.g.hp == 88.0, "Money Back: 3 of 5 come back"); Deed.nightfall(c.g); Deed.bleeds(c.g, 2.0, c.one("orc", 3)); var was: float = c.g.hp; d.dawn(); c.ok(c.g.hp == was, "not if an enemy got through")
	d.pick = 2; c.ok(d.toll() == 5, "without the second bowl it takes one offering")
