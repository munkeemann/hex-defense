extends RefCounted
static func run(c: Node) -> void:
	c.clear(); c.g.w.put_back(c.bare); c.g.state = c.g.BUILD; var g: Node = c.g; var t: Tower = c.put(); Deed.lend(g); c.ok(t.deed.banners() == 0 and t.deed.lends().is_empty(), "alone it has no banner")
	var own := []; for id: String in ["archer", "axes", "watch_post"]:
		for q: Array in Hex.near(t.cell.x & 1, 3): var v: Vector2i = t.cell + q[1]; if own.all(func(x): return x.id != id) and g.w.why_here(id, v) == "": g.put_tower(id, v, true, 0); own.append(g.towers[v])
	Deed.lend(g); c.ok(own.size() == 3 and t.deed.peoples() == ["humans", "dwarves", "free"], "an archer, axe throwers and a watch post: %s" % [t.deed.peoples()]); var a: Tower = own[0]; c.ok(c.near_(a.dmg(), a.d.dmg * 1.3), "all three hit 30% harder, the archer does " + "%.1f" % a.dmg()); c.ok(a.lent.size() == 1 and a.lent[0].text == "+30% damage", "his panel says %s" % a.lent[0].text)
	c.learn(t, ["b", "b", "b"]); Deed.lend(g); c.ok(t.deed.banners() == 4 and c.near_(a.dmg(), a.d.dmg * 1.4) and c.near_(a.wait(), a.d.cd * 0.92) and a.base_range() == a.d.range + 1, "Hearth Fire, Guest Seat, Signal Mast: %s" % a.lent[0].text)
	c.learn(t, ["a", "a", "a"]); Deed.lend(g); c.ok(c.near_(a.dmg(), a.d.dmg * 1.42) and c.near_(a.law.vs.big, 1.3), "Long Table, Old Oaths, Giant Slayers: %s" % a.lent[0].text); g.remove(own[1].cell); c.ok(c.near_(a.dmg(), a.d.dmg * 1.28), "the dwarves leave, their banner goes: %.1f" % a.dmg())
	for id: String in Data.TOWERS: if not id in ["war_machine"]: var k: String = t.deed.people_of(id); if not t.deed.PEOPLES.has(k): c.ok(false, "%s belongs to nobody" % id)
	load("res://scripts/deed/hands_check.gd").run_for(c)
	var H: GDScript = load("res://scripts/deed/hands_check.gd"); var x: Dictionary = H.gain(c, ["archer", "archer", "archer", "archer"], 3); var y: Dictionary = H.gain(c, ["archer", "spire", "cannon", "barrel_ramp", "ballista", "trebuchet"], 3)
	c.ok(y.more > x.more, "many peoples are worth more than one")
