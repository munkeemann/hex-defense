extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.deed.dusk(); var kill := func(kind: String) -> void: var f: Foe = c.foe(kind, 1.0); f.shield = 0; c.g.strike(f, 9999.0, null)
	for i in 4: kill.call("orc")
	c.ok(t.deed.brings() == {"wood": 5, "stone": 5}, "four orcs fall in its reach: %s" % t.deed.brings()); kill.call("troll"); c.ok(t.deed.finds == 8.0 and t.deed.brings().wood == 15, "a troll counts as four: %s" % t.deed.brings()); kill.call("skeleton"); c.ok(t.deed.finds == 8.0, "a skeleton carries nothing")
	var i := 0; while t.cells.has(c.road[i]): i += 1
	var o: Foe = c.one("orc", i, 0.5, 1.0); c.g.strike(o, 9999.0, null); c.ok(t.deed.finds == 8.0, "nor does it get who falls elsewhere"); for k in 50: kill.call("goblin")
	c.ok(t.deed.finds == 32.0 and t.deed.brings() == {"wood": 40, "stone": 40}, "at 32 finds the heap is full: %s" % t.deed.brings()); var a: Dictionary = t.deed.brings(); c.ok(a == t.deed.brings(), "asked twice it says the same")
	c.learn(t, ["b", "a", "a"]); t.deed.dusk(); c.ok(t.deed.brings().is_empty(), "the next dusk clears it"); kill.call("troll"); c.ok(t.deed.brings() == {"wood": 34, "gold": 8} and t.deed.finds == 4.0, "Sorting Bins, Troll Hoist, Smelter: a troll is %s and still 4 finds" % t.deed.brings())
	var r: int = t.base_range(); c.learn(t, ["a", "a", "a"]); c.ok(t.base_range() == r + 1, "Long Sled: one hexagon farther")
	load("res://scripts/deed/hands_check.gd").run_for(c)
