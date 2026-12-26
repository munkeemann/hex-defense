extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.deed.dusk(); var kill := func(kind: String, n: int) -> void: for i in n: var f: Foe = c.foe(kind, 1.0); c.g.strike(f, 99999.0, null, true)
	kill.call("orc", 9); c.ok(t.deed.laid == 9 and t.deed.brings().silver == 2 and t.deed.brings().gold == 8, "9 fallen pay %d silver, %d gold" % [t.deed.brings().silver, t.deed.brings().gold]); kill.call("troll", 1); c.ok(t.deed.brings().silver == 3, "a troll pays one more"); kill.call("goblin", 60); c.ok(t.deed.brings().silver == 8, "never more than 8 at level 1")
	c.learn(t, ["b"]); t.deed.dusk(); kill.call("orc", 9); c.ok(t.deed.brings().silver == 3 and t.deed.most() == 12, "Small Fee: 9 fallen pay 3; level 2 has room for 12"); c.learn(t, ["b", "b"]); c.ok(t.deed.brings().wood == 4, "Used Planks: 4 wood"); c.learn(t, ["b", "a"]); t.deed.dusk(); kill.call("orc", 6); kill.call("goblin", 3); c.ok(t.deed.brings().silver == 5, "Big Boots: six orcs and three goblins pay 5")
	c.learn(t, ["a", "a", "a"]); t.deed.dusk(); kill.call("goblin", 10); c.ok(t.deed.brings().silver == 5, "Second Coffin: ten goblins count for twenty"); kill.call("skeleton", 8); c.ok(t.deed.laid == 10, "who was buried before pays nothing")
	c.learn(t, []); t.deed.dusk(); var o_: Tower = null; for v: Vector2i in t.deed.beside(): if o_ == null and c.g.w.why_here("archer", v) == "": o_ = c.raise("archer", [v, 0])
	var far := 0; while t.cells.has(c.road[far]): far += 1
	c.g.strike(c.one("orc", far, 0.5, 1.0), 99999.0, o_, true); c.ok(t.deed.laid == 1, "whom a tower beside it fells is fetched from anywhere")
	t.deed.dusk(); t.deed.laid = 10; var i := 0; while t.cells.has(c.road[i]): i += 1
	var o: Foe = c.one("orc", i, 0.5, 1.0); c.g.strike(o, 99999.0, null, true); c.ok(t.deed.laid == 10, "who falls elsewhere is left lying")
