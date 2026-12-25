extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var g: Node3D = c.g; var l: Array = c.reach(t); var mid: int = l[l.size() / 2]
	var on := []; for i in 7: on.append(c.one("orc", mid, 0.1 + 0.1 * i, 99.0))
	g.shots.clear(); t.deed.fires(null); var at := {}; for x in g.shots: at[x.foe] = true
	c.ok(g.shots.size() == 5 and at.size() == 5 and at.has(on[6]) and not at.has(on[0]), "five arrows, five enemies, the first of them"); for i in 5: on[i].dead = true
	g.shots.clear(); t.deed.fires(null); c.ok(g.shots.size() == 2, "two enemies, two arrows"); c.learn(t, ["a", "a", "b"]); g.shots.clear(); t.deed.fires(null); c.ok(g.shots.size() == 5 and c.near_(g.shots[4].dmg, t.dmg() * 0.5), "Shared Prey: the others help with half an arrow"); g.shots.clear()
