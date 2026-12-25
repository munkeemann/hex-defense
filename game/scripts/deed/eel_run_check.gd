extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var t: Tower = c.put(); c.fight(); t.cool = 999.0; var o: Foe = c.foe("orc", 50.0); var dry: float = c.hit(o); Tide.soak(o, 9.0); var wet: float = c.hit(o); c.ok(c.near_(wet, dry * Tide.WET.bolt), "a soaked one takes a quarter more from its spark: %.1f, %.1f" % [dry, wet])
	var i: Foe = c.foe("ironclad", 50.0); c.ok(c.near_(c.hit(i), dry), "it goes through armor"); c.ok(t.chain() == 4, "it leaps to four")
	c.clear(); c.put(); t = c.t; c.fight(); t.cool = 999.0; var r: int = c.reach(t)[0]; var a: Foe = c.one("orc", r, 0.5, 50.0); var b: Foe = c.one("orc", maxi(0, r - 1), 0.5, 50.0); for f: Foe in [a, b]: f.frozen = 9.0
	b.at = a.at + Vector3(3.5, 0, 0); t.target = a; c.g.tower_fires(t); c.ok(b.hp == b.full, "3.5 away is too far for it"); Tide.soak(a, 9.0); t.target = a; c.g.tower_fires(t); c.ok(b.hp < b.full, "from a soaked one it leaps that far")
