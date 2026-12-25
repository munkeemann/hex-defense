class_name Market
extends Node3D
## Three Roads: the market stall at the wayside where a side road was led into the middle one (model: art/roads3.py): where roads meet, people trade. It is what one sees of the reward: there the gold of the join comes in at dawn.
## It makes way for a tower or a road like all that grows (Wonders.built): it answers there as a batch of one would.
const CARDS := ["Meeting Waters", "Old Crossroads", "Three Kings' Meet"]
func set_instance_transform(_i: int, tr: Transform3D) -> void: transform = tr; visible = tr.basis.get_scale().y > 0.5
## One for every side road that comes in, unless two of them meet in the same place.
static func stand(o: Wonders, home: Node3D, p: Grow.Piece) -> void:
	if p.also.is_empty(): return
	var b := o.b; var gate := Hex.centre(p.land.spawn[0]) if p.land.spawn else Hex.centre(p.closed); var meet: Array = p.land.h.keys().filter(func(v): return b.ways.get(v, []).size() > 2); var done: Array[Vector2] = []
	meet.sort_custom(func(u, v): return Hex.centre(u).distance_squared_to(gate) < Hex.centre(v).distance_squared_to(gate))
	var at: Vector2 = Hex.centre(p.led[0][0]) if p.led and p.led[0] else gate; var way: Array = p.land.h.keys().filter(func(v): return b.on_road(v)); way.sort_custom(func(u, v): return Hex.centre(u).distance_squared_to(at) < Hex.centre(v).distance_squared_to(at))
	for clear: bool in [true, false]:          # first only where the eye sees it, not behind a rock; if there is no such place, anywhere
		for v: Vector2i in meet + way:          # way: where they meet just outside the new land, or in a ford with no level ground beside it, it stands at the road close by: no join without its market
			if done.size() >= p.also.size() or (done and not v in meet): break
			if done.any(func(q): return q.distance_to(Hex.centre(v)) < 9.0): continue
			var u := beside(o, p, v, clear); if u == Grow.NONE_CELL: continue
			var c := Hex.centre(u); var to := Hex.centre(v) - c; var tr := Wonders.turned(clampf(atan2(to.x, to.y), -0.6, 0.6), Vector3(c.x, o.own_level(p, u) * Hex.LEVEL, c.y)); var t := Market.new(); t.add_child(Models.make("wonders", "market")); t.transform = tr; home.add_child(t); done.append(Hex.centre(v))
			(o.stands.get_or_add(u, []) as Array).append([t, 0, tr]); if done.size() == 1: o.set_meta("market%d" % p.index, tr.origin)
			if o.light and o.light.has_method("lamp"): o.light.lamp(tr.origin + tr.basis * Vector3(0.3, 1.0, 1.0), Color("ffb84d"), 2.2, 4.0, t).set_meta("eve", 0.8)
## Where the sign of its gold rises at dawn.
static func pays(g: Node3D, p: Grow.Piece) -> Vector3: var at: Vector3 = g.board.over(p.closed) + Vector3(0, 1.2, 0); return g.growth.wonders.get_meta("market%d" % p.index) + Vector3(0, 2.4, 0) if g.growth and g.growth.wonders and g.growth.wonders.has_meta("market%d" % p.index) else at
## A free hexagon near the place, as high as the road and in plain sight: no rock south of it, open ground round it, and rather behind the road than before it, so that it hides nobody who walks there.
static func beside(o: Wonders, p: Grow.Piece, v: Vector2i, clear := false) -> Vector2i:
	var best := Grow.NONE_CELL; var top := -INF; var l := o.own_level(p, v)
	for q: Array in Hex.near(v.x & 1, 3):
		var u: Vector2i = v + q[1]; if q[0] == 0 or o.own_level(p, u) != l or o.b.on_road(u) or not o.firm(p, u) or p.land.spawn.any(func(g): return Hex.dist(g, u) < 4): continue          # nobody trades at the enemy's door
		var in_sight := Wonders.seen(o.b.w, u, 0.3, p.land.h); if clear and not in_sight: continue
		var open_ := range(6).filter(func(d): return o.own_level(p, Hex.next(u, d)) in [l, l - 1]).size(); var s: float = open_ * 0.5 - q[0] * 1.2 - (Hex.centre(u).y - Hex.centre(v).y) * 0.25 + (6.0 if in_sight else 0.0)
		if s > top: top = s; best = u
	return best
