extends RefCounted
## For the pictures (runshow.gd, foes<n>): the new enemies on the road before the towers of night n, each doing what he does. --who=shaman,necromancer: only those
static func stage(g: Node3D, only: Array, share := "0.55") -> void:
	if only and Kings.ALL.has(only[0]): load("res://scripts/bossshow.gd").stage(g, only[0], float(share)); return
	g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; var road: Array[Vector2i] = g.way(0); var fly: Array[Vector2i] = g.way(0, Flight.FLY); var mid := road.size() * float(share)
	if only: for t: Tower in g.towers.values(): t.cool = 99.0
	if only and Data.FOES[only[0]].climb == Swim.SWIM: at_sea(g, only, "", float(share)); return
	var put := func(kind: String, at: float, lane: float, health := 1.0, path: Array[Vector2i] = road) -> Foe:
		var f := Foe.new(); g.add_child(f); f.setup(kind, path, 30.0); f.d = f.d.duplicate(); f.i = clampi(int(at), 0, path.size() - 2); f.s = fposmod(at, 1.0); f.cell = path[f.i]; f.lane = lane; f.hp = f.full * health; f.place(g); g.foes.append(f); return f
	var l := [["ironclad", 0.0, 0.2, 0.7], ["ironclad", -0.7, -0.2, 0.45], ["juggernaut", -2.2, 0.0, 0.8], ["shaman", 1.6, 0.0, 1.0], ["orc", 2.3, 0.25, 0.4], ["orc", 0.9, -0.25, 0.5], ["sneak", 3.6, 0.2, 1.0], ["sneak", 4.1, -0.2, 1.0], ["shade", 4.9, 0.0, 1.0], ["necromancer", -4.2, 0.0, 1.0], ["skeleton", -3.2, 0.25, 1.0], ["skeleton", -5.2, -0.2, 0.6], ["goblin", -4.7, 0.2, 1.0]]
	for q in l: if only.is_empty() or q[0] in only: put.call(q[0], mid + q[1], q[2], q[3])
	var near := 0; var c := Hex.centre(road[int(mid)]); for i in fly.size(): if Hex.centre(fly[i]).distance_to(c) < Hex.centre(fly[near]).distance_to(c): near = i
	for q in [["harpy", 0.0, 0.5, 1.0], ["harpy", -0.8, -0.6, 0.6], ["harpy", 0.9, -0.3, 1.0], ["wyvern", -2.4, 0.0, 0.7]]: if only.is_empty() or q[0] in only: put.call(q[0], near + q[1], q[2], q[3], fly)
	for i in 30: g.step(0.05)
	var at := Vector3.ZERO; for f: Foe in g.foes: at += f.position / g.foes.size()
	g.fly_to(at); g.want_zoom = 20.0; print("ON STAGE: ", g.foes.map(func(f): return f.kind + ("?" if f.hidden else "")))
## Those who come by water, at this share of their swim (1 = where they land): --who=newtling --at=0.6. then: "land" = a moment after the landing, "sink" = just struck down, "deep" and "ford" = the hexagon of that kind nearest to the middle
static func at_sea(g: Node3D, only: Array, then := "", share := 0.5) -> void:
	var gate := 0; var far := 0; for i in g.w.land.spawn.size(): var s := Swim.shore(g, i); if s > far: far = s; gate = i
	if far == 0: print("ON STAGE: nobody, there is no water here"); return
	g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; var path := Swim.way(g, gate); if then in ["deep", "ford"]: var l_ := range(1, far - 1).filter(func(i): return Swim.deep(g.w, path[i]) == (2 if then == "deep" else 1) and Swim.deep(g.w, path[i - 1]) == Swim.deep(g.w, path[i])); if l_: l_.sort_custom(func(a, b): return absi(a * 2 - far) < absi(b * 2 - far)); share = (l_[0] - 0.55) / far
	if then == "plunge":          # just before the highest waterfall of any way there is
		var best := 0; for i in g.w.land.spawn.size(): var p := Swim.way(g, i); for j in range(1, Swim.shore(g, i)): var d := Swim.surface(g.w, p[j - 1]) - Swim.surface(g.w, p[j]); if d > best: best = d; gate = i; path = p; far = Swim.shore(g, i); share = (j - 0.75) / far
		print("FALL of ", best, " levels"); if best == 0: return
	if then == "stands": var st := Swim.stands(g, gate); if st: share = (st[-1] - 0.45) / far
	var at := Vector3.ZERO; var l := []; var n := 0
	for k: String in only: for j in ({"newtling": 8, "orc_raft": 1, "river_troll": 1}.get(k, 1)): l.append([k, -0.55 * (j / 2) - 1.6 * n, (0.26 if j % 2 else -0.26) if k == "newtling" else 0.0]); n += int(j == 0)
	for q: Array in l:
		var f := Foe.new(); g.add_child(f); f.setup(q[0], path, 30.0); f.from = gate; var x := clampf(far * share + q[1], 0.0, path.size() - 2.0); f.i = int(x); f.s = fposmod(x, 1.0); f.cell = path[f.i]; f.lane = q[2]; g.foes.append(f); Swim.enters(g, f); f.sink = -Swim.depth(f); f.place(g)
	for t: Tower in g.towers.values(): t.cool = 99.0
	if then == "plunge": var p_: Vector2 = Hex.centre(path[int(far * share) + 1]); g.fly_to(Vector3(p_.x, 0.0, p_.y)); return
	for i in 16: g.step(0.05)
	if then == "land":
		for i in 400: if g.foes.all(func(f): return f.wet): g.step(0.05)
		for i in 6: g.step(0.05)
	for f: Foe in g.foes: at += f.position / g.foes.size()
	if then == "sink": for f: Foe in g.foes.duplicate(): f.hurt(1e9, g)
	g.fly_to(at); print("ON STAGE: ", g.foes.size(), " at step ", far * share, " of ", far, ", then ", path.size() - far, " on land")
## The kings on the road where nothing hides them, others beside them for the size (runshow.gd, court). spec = names, then words after a slash: "troll_king,troll,champion/day/zoom:20/gap:1.6/pose:attack@0.4/calm (he heals)/hard:frost/dropped/at:0.5/towers (where towers stand, and they shoot)"
static func court(g: Node3D, spec: String) -> void:
	var W := {}; for w in spec.split("/").slice(1): W[w.get_slice(":", 0)] = w.get_slice(":", 1) if ":" in w else ""
	g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; for t: Tower in g.towers.values(): t.cool = 0.5 if "towers" in W else 999.0
	if "help" in W: Kings.forced = spec.get_slice("/", 0).split(",")[0]; g.run._plans.clear()
	var only := spec.get_slice("/", 0).split(",") if not "rats" in W else PackedStringArray(); var gap := float(W.get("gap", "1.8")); var road: Array[Vector2i] = g.way(0); var mid := road.size() * float(W.get("at", "0.5")) if "at" in W else clear_of(g, road, "towers" in W); var n := 0; var at := Vector3.ZERO; if "deep" in W: road = river(g); mid = road.size() * 0.4
	for k: String in only:
		var K: Dictionary = Kings.ALL.get(k, {}); var kind: String = K.get("kind", k); var x := mid + ((only.size() - 1) / 2.0 - n) * gap; n += 1
		var f := Foe.new(); g.add_child(f); f.setup(kind, road, 30.0); f.d = f.d.duplicate(); f.i = clampi(int(x), 0, road.size() - 2); f.s = fposmod(x, 1.0); f.cell = road[f.i]; f.lane = 0.0
		if K: g.run.boss_came = 0; Kings.arm(g, f, [0.0, kind, 0, 1.0, "", "boss"], k); f.hp = f.full * 0.6
		f.place(g); g.foes.append(f)
	if "rats" in W:          # so many of them, as they come out of the gate one after the other
		var many := int(W.rats); g.run.boss_came = 0; if g.has_meta("rats"): Kings.file("rat_king").call("over", g)
		for j in many:
			var K: Dictionary = Kings.ALL.rat_king; var f := Foe.new(); g.add_child(f); f.setup(K.kind, road, 1.0); f.d = f.d.duplicate(); var x: float = mid + (many * 0.5 - j) * 0.055 * f.speed * K.pace / 1.732; f.i = clampi(int(x), 0, road.size() - 2); f.s = fposmod(x, 1.0); f.cell = road[f.i]; f.from = 0; f.tag = "boss"
			Kings.arm(g, f, [0.0, K.kind, 0, 1.0, "", "boss"], "rat_king"); f.hp = 12.0; f.full = 12.0; f.place(g); g.foes.append(f)
		if g.has_meta("rats"): g.get_meta("rats").all = many
	for i in 20: g.step(0.05)
	for f: Foe in g.foes: at += f.position / g.foes.size()
	if "gate" in W: at = g.castle.position
	for f: Foe in g.foes:
		if not f.court: continue
		if "calm" in W: f.court.calm = 5.0
		f.court.hard = W.get("hard", ""); if "dropped" in W: f.court.dropped = 1
		if Kings.knows(f.court.key, "step"): for i in 40: Kings.file(f.court.key).call("step", g, f, 0.05)
	if "pose" in W: for f: Foe in g.foes: if f.ap: f.now = "held"; f.speed = 0.0; f.ap.play(W.pose.get_slice("@", 0)); f.ap.seek(float(W.pose.get_slice("@", 1)), true); f.ap.pause()
	g.fly_to(at); g.want_zoom = float(W.get("zoom", "20")); print("COURT: ", spec)
## A way down the deep water, to see how one crosses it who can.
static func river(g: Node3D) -> Array[Vector2i]:
	var best: Array[Vector2i] = []
	for v: Vector2i in g.w.h:
		if g.w.h[v] > -2: continue
		for d in 6:
			var l: Array[Vector2i] = [v]
			while l.size() < 9:
				var c: Vector2 = Hex.centre(l[-1]) + Hex.DIRS[d] * Hex.S3; var u := Hex.at(c.x, c.y); if g.w.h.get(u, 0) > -2: break
				l.append(u)
			if l.size() > best.size(): best = l
	return best
## The step of the road with the least land in front of it, seen from the camera.
static func clear_of(g: Node3D, road: Array[Vector2i], towers := false) -> float:
	var best := road.size() / 2; var least := 1e9
	for i in range(6, road.size() - 8):
		var bad := 0.0
		for j in range(i - 3, i + 4):
			var c := Hex.centre(road[j]); for v: Vector2i in g.w.h: if Hex.dist(v, road[j]) <= 4: var o := Hex.centre(v); if o.y > c.y + 0.5 and absf(o.x - c.x) < 3.0: bad += maxf(0.0, g.w.h[v] - g.w.h.get(road[j], 0)) ; bad += 3.0 * float(g.towers.has(v))
		if towers: bad = bad * 0.12; for t: Tower in g.towers.values(): bad -= 6.0 * float(Hex.dist(t.cell, road[i]) <= 3) * (1.0 if Hex.centre(t.cell).y < Hex.centre(road[i]).y + 1.0 else 0.3)
		if bad < least: least = bad; best = i
	return best
