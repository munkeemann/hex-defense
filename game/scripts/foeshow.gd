extends RefCounted
## For the pictures (runshow.gd, foes<n>): the new enemies on the road before the towers of night n, each doing what he does. --who=shaman,necromancer: only those
static func stage(g: Node3D, only: Array, share := "0.55") -> void:
	g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; var road: Array[Vector2i] = g.way(0); var fly: Array[Vector2i] = g.way(0, Flight.FLY); var mid := road.size() * float(share)
	if only: for t: Tower in g.towers.values(): t.cool = 99.0
	var put := func(kind: String, at: float, lane: float, health := 1.0, path: Array[Vector2i] = road) -> Foe:
		var f := Foe.new(); g.add_child(f); f.setup(kind, path, 30.0); f.d = f.d.duplicate(); f.i = clampi(int(at), 0, path.size() - 2); f.s = fposmod(at, 1.0); f.cell = path[f.i]; f.lane = lane; f.hp = f.full * health; f.place(g); g.foes.append(f); return f
	var l := [["ironclad", 0.0, 0.2, 0.7], ["ironclad", -0.7, -0.2, 0.45], ["juggernaut", -2.2, 0.0, 0.8], ["shaman", 1.6, 0.0, 1.0], ["orc", 2.3, 0.25, 0.4], ["orc", 0.9, -0.25, 0.5], ["sneak", 3.6, 0.2, 1.0], ["sneak", 4.1, -0.2, 1.0], ["shade", 4.9, 0.0, 1.0], ["necromancer", -4.2, 0.0, 1.0], ["skeleton", -3.2, 0.25, 1.0], ["skeleton", -5.2, -0.2, 0.6], ["goblin", -4.7, 0.2, 1.0]]
	for q in l: if only.is_empty() or q[0] in only: put.call(q[0], mid + q[1], q[2], q[3])
	var near := 0; var c := Hex.centre(road[int(mid)]); for i in fly.size(): if Hex.centre(fly[i]).distance_to(c) < Hex.centre(fly[near]).distance_to(c): near = i
	for q in [["harpy", 0.0, 0.5, 1.0], ["harpy", -0.8, -0.6, 0.6], ["harpy", 0.9, -0.3, 1.0], ["wyvern", -2.4, 0.0, 0.7]]: if only.is_empty() or q[0] in only: put.call(q[0], near + q[1], q[2], q[3], fly)
	for i in 30: g.step(0.05)
	var at := Vector3.ZERO; for f: Foe in g.foes: at += f.position / g.foes.size()
	g.fly_to(at); g.want_zoom = 20.0; print("ON STAGE: ", g.foes.map(func(f): return f.kind + ("?" if f.hidden else "")))
