extends RefCounted
## Several towers beside each other on level land, as the game shows them at first: tools/shot.sh hits_trio@watch_post@war_drum@toll_house   -> out/hex_trio_<names>.png: by day above, by night below.
## A word like 4aba among them = level and picks of all of them, "near" = from close by, a single digit = turned that way. Called by hitshow.gd (c), which lends the ground and the camera.
static var hub_ := Vector2i(-9, -9)
static func strip(c: Node, words: Array) -> void:
	var g: Node3D = c.g; var ids: Array = words.filter(func(s): return Data.TOWERS.has(s)); var how: Array = words.filter(func(s): return s.length() > 1 and s[0].is_valid_int()); var turn: Array = words.filter(func(s): return s.length() == 1)
	c.clear(); await c.frames(2); var roads := {}; for i in g.w.land.spawn.size(): for v in g.way(i): roads[v] = true
	var clean := func(v: Vector2i) -> bool: return g.w.h.get(v, 9) in [0, 1, 2] and not g.w.feat.has(v) and not roads.has(v)
	if hub_.x < 0: var most := -1.0; for v: Vector2i in g.w.h: if clean.call(v) and Hex.dist(v, g.w.land.gate) > 6: var n := 0.0; for q: Array in Hex.near(v.x & 1, 7): if absi(q[1].y) < 5: n += float(clean.call(v + q[1])) - 0.8 * float(g.w.h.get(v + q[1], 9) > 3); if n > most: most = n; hub_ = v
	var hub := Hex.centre(hub_); var wide := 0.0; var room: Array = ids.map(func(i): var p: Array = Hex.stand(Data.shape(i), hub_, int(turn[0]) if turn else 0).map(func(v): return Hex.centre(v).x); return p.max() - p.min() + 3.2); for r in room: wide += r
	var x := -wide / 2; var mid := Vector3.ZERO; var got := 0
	for k in ids.size():
		var aim := hub + Vector2(x + room[k] / 2, 0); x += room[k]; var best := []; var least := 1e9
		for q: Array in Hex.near(hub_.x & 1, 9):
			var v: Vector2i = hub_ + q[1]
			var on: Array[Vector2i] = Hex.stand(Data.shape(ids[k]), v, int(turn[0]) if turn else 0); if not on.all(clean) or not g.w.misfits(ids[k], on).is_empty() or g.towers.values().any(func(t): return t.foot.any(func(u): return on.any(func(o): return Hex.dist(u, o) < 2))): continue
			var d := Hex.middle(on).distance_to(aim); if d < least: least = d; best = [v, int(turn[0]) if turn else 0]
		if best.is_empty(): print("no room for ", ids[k]); continue
		var t: Tower = c.raise(ids[k], best); if how: t.lvl = int(how[0][0]); t.picks = Array(how[0].substr(1).split("", false)); t.show_level(); t.aim_cells(g.w)
		var m := Hex.middle(t.foot); mid += Vector3(m.x, 0, m.y); got += 1; print(ids[k], " at ", best, " front ", Data.TOWERS[ids[k]].get("front", "-"))
	mid /= maxi(got, 1); g.want = mid; g.want_yaw = 0.0; g.want_zoom = 12.0 if "near" in words else Daylight.PLAY; g.look = g.want; g.zoom = g.want_zoom; g.yaw = 0.0; var pics: Array[Image] = []
	for by in [0.0, 1.0]: g.set_night(by); g.light.pass_day(0.3 if by == 0.0 else 1.0); g.set_process(true); g.aim_camera(1.0); await c.frames(40); pics.append(await c.shot())
	var a := mini(int(pics[0].get_height() * 1.25), pics[0].get_width()); var b := int(pics[0].get_height() * 0.5); var all := Image.create(a, b * 2 + 6, false, pics[0].get_format())
	for i in 2: all.blit_rect(pics[i], Rect2i((pics[0].get_width() - a) / 2, int(b * 0.5), a, b), Vector2i(0, i * (b + 6)))
	all.save_png("%s/hex_trio_%s.png" % [c.out, "_".join(words)]); printerr("SHOT ", words)
