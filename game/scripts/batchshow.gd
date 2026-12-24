extends "res://scripts/hitshow.gd"
## The new towers together: tools/shot.sh batch,batchday   -> out/hex_batch_0.png to _4 (five moments of one blow; night in the first valley: Archer Tower with four, Spear Thrower, Drill Ring with its soldiers, Boiling Oil), out/hex_batchday.png (three of them close, by day).
## batch2 = the second best place, batch0near = closer, batch0men = the soldiers, batchdayarcher = one tower from very near; more words in game.gd: --at=x,z,distance,turn moves the eye.
const FOUR := ["archer", "spear_thrower", "drill_ring", "boiling_oil"]
var spots := []
func go() -> void:
	g = get_parent(); Engine.max_fps = 60; g.mouse = Vector2(-9000, 500); var list := []; var size := Vector2i(1600, 900)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = Array(a.substr(7).split(","))
		if a.begins_with("--out="): out = a.substr(6)
		if a.begins_with("--size="): size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1)))
	if DisplayServer.get_name() != "headless": get_window().mode = Window.MODE_WINDOWED; get_window().size = size
	await frames(3); g.hud.begin(); g.begin_day(false); g.hud.visible = false; g.marks.visible = false; g.light.turning = false; await frames(10)
	for s: String in list:
		seed(7); Engine.time_scale = 1.0
		if s.begins_with("batchday"): await by_day(s)
		else: await by_night(s)
	get_tree().quit()
func rich() -> void: g.state = g.BUILD; g.rank = 4; g.workers = 60; for k in g.res: g.res[k] = 9999
func look_at_(p: Vector3, far: float, turn := 0.0) -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--at="): var q := a.substr(5).split_floats(","); p = Vector3(q[0], 0, q[1]); far = q[2]; turn = deg_to_rad(q[3])
	g.want = Vector3(p.x, 0, p.z); g.want_zoom = far; g.want_yaw = turn; g.look = g.want; g.zoom = far; g.yaw = turn; g.aim_camera(1.0); g.aim_camera(1.0); printerr("eye: ", g.want, " ", far)
## How much of the fight on the road is covered by whoever stands on these.
func hides(on: Array, k: int) -> float:
	var n := 0.0; for u: Vector2i in on: for i in range(k - 5, k + 1): var a := Hex.centre(u) - Hex.centre(road[i]); n += float(absf(a.x) < 1.7 and a.y > 0.3 and a.y < 4.0)
	return n
## Where all four may stand beside one stretch of road, close together: the soldiers' ground in the middle, the rest round it. Best first: [worth, {tower: [cell, turn]}, the front's place on the road].
func places() -> Array:
	rich(); road = g.way(0); var o := []; var free := {}
	for id: String in FOUR:
		free[id] = []; var d: Dictionary = Data.TOWERS[id]
		for v: Vector2i in g.w.h: if road.any(func(u): return Hex.dist(u, v) <= 3): for c in 6:
			if d.arc == 360 and c > 0 or Hex.stand(d.shape, v, c).any(func(u): return u in road) or g.why_not(id, v, c) != "": continue
			var see := Tower.cells_for(g.w, id, Hex.stand(d.shape, v, c), c, d.range); var on := range(road.size()).filter(func(i): return see.has(road[i])); if on: free[id].append([v, c, on])
	for r: Array in free.drill_ring:
		var k: int = road.find(Drill.front(Tower.cells_for(g.w, "drill_ring", Hex.stand("ring", r[0], r[1]), r[1], 1))); if k < 8: continue
		var foot := Hex.stand("ring", r[0], r[1]); var mid := Hex.centre(road[k - 3]); var all := {"drill_ring": r}; var sum := 1.2 * Hex.middle(foot).distance_to(mid) + 0.5 * Hex.middle(foot).y - 0.5 * mid.y + 2.0 * hides(foot, k)
		for id: String in ["boiling_oil", "spear_thrower", "archer"]:
			var best := []; var least := INF
			for q: Array in free[id]:
				if q[0] in foot or q[0] == road[k]: continue
				var n: float = q[2].filter(func(i): return i >= k - 6 and i <= k + 1).size(); if n == 0: continue
				var p := Hex.centre(q[0]); var w := p.distance_to(mid) + 0.7 * maxf(p.y - mid.y, 0.0) - 0.8 * minf(n, 4.0) + 2.0 * hides([q[0]], k); for u in foot: w += 2.0 * float(Hex.dist(u, q[0]) < 2)
				if w < least: least = w; best = q
			if best.is_empty(): break
			all[id] = best; foot.append(best[0]); sum += least
		if all.size() == 4: o.append([sum, all, k])
	o.sort_custom(func(a, b): return a[0] < b[0]); var kept := []
	for q in o: if kept.all(func(z): return absi(z[2] - q[2]) > 4): kept.append(q)
	for q in kept: printerr("place ", snappedf(q[0], 0.1), " at ", q[2], " ", q[1].keys().map(func(i): return [i, q[1][i][0], q[1][i][1]]))
	return kept
func by_night(s: String) -> void:
	clear(); await frames(2); if spots.is_empty(): spots = places()
	var at: Array = spots[mini(int(s.trim_prefix("batch").left(1)), spots.size() - 1)]; var t := {}; rich(); road = g.way(0)
	for id: String in ["drill_ring", "boiling_oil", "spear_thrower", "archer"]:
		var q: Array = at[1][id]; var y: String = g.why_not(id, q[0], q[1]); if y != "": printerr("not lawful: ", id, " ", y)
		t[id] = raise(id, q)
	t.archer.picks = ["a", "a", "a"]; t.archer.lvl = 4; t.archer.show_level()
	for x: Tower in t.values(): x.aim_cells(g.w)
	g.regrow(); g.light.pass_day(1.0); g.set_night(1.0); road = g.way(0); var k: int = road.find(Drill.front(t.drill_ring.cells)); var mid := Hex.centre(road[maxi(k - 3, 0)])
	for x: Tower in t.values(): mid = mid.lerp(Vector2(x.position.x, x.position.z), 0.2 if x.id != "drill_ring" else 0.42)
	look_at_(Vector3(mid.x, 0, mid.y), 9.0 if s.contains("near") else 12.5); g.set_process(true); await frames(40)
	for i in 2: one(["orc", "orc", "goblin", "orc", "wolf_rider"][i % 5], clampi(k - 5 - i / 2, 0, road.size() - 2), 0.45 * (i % 2) + 0.1, 60.0).lane = [-0.2, 0.2, 0.0][i % 3]
	for x: Tower in t.values(): x.cool = 0.0 if x.id == "drill_ring" else 99.0
	fight(); await until(func(): return g.men.size() > 0, 5.0); for m in g.men: m.full *= 3.0; m.hp = m.full          # they shall still stand when the others have come
	await until(func(): return g.men.filter(func(m): return m.fights()).size() >= 4, 9.0); await until(func(): return false, 0.8)
	for id: String in ["boiling_oil", "spear_thrower", "archer"]:          # only four in the reach of the archers, far apart: so each takes another; the rest is still coming
		var full := func(i): return g.men.any(func(m): return Hex.at(m.at.x, m.at.z) == road[i]) or g.foes.filter(func(f): return f.cell == road[i]).size() > 1
		var on := range(1, road.size() - 2).filter(func(i): return t[id].cells.has(road[i])); on.sort_custom(func(a, b): return int(full.call(a)) < int(full.call(b)) or full.call(a) == full.call(b) and a < b)
		if on and id != "spear_thrower": for j in (1 if id == "boiling_oil" else 4): var i: int = on[0] if id == "boiling_oil" else maxi(0, on.min() - [0, 2, 3, 4][j]); one(["orc", "goblin"][j % 2], i, 0.25 + 0.4 * (j % 2), 60.0).lane = 0.2 - 0.35 * (j % 2)
		printerr("  ", id, " has before it: ", g.foes.filter(func(f): return t[id].cells.has(f.cell)).size())
	if s.contains("men"): look_at_(g.men[0].at, 4.0)
	printerr("  soldiers: ", g.men.map(func(m): return [m.nr, m.at.snapped(Vector3.ONE * 0.01), m.model.position.snapped(Vector3.ONE * 0.01)]))
	t.boiling_oil.cool = 0.0; await until(func(): return false, 0.28); t.spear_thrower.cool = 0.0; t.spear_thrower.alone = false; await until(func(): return false, 0.02); t.archer.cool = 0.0; t.archer.alone = false
	var n := 0; for wait_ in [0.13, 0.12, 0.10, 0.12, 0.12]: await until(func(): return false, wait_); await keep("%s_%d" % [s, n]); n += 1
func by_day(s: String) -> void:
	clear(); g.state = g.BUILD; g.light.pass_day(0.25); g.set_night(0.0); await frames(2)
	var most := -INF; var ways := {}; for i in g.w.land.spawn.size(): for u in g.way(i): ways[u] = true          # a wide lawn, nothing high round it, no road through it
	for v: Vector2i in g.w.h:
		if g.w.h[v] < 0 or g.w.h[v] > 2: continue
		var n := 0.0; for q: Array in Hex.near(v.x & 1, 4): var u: Vector2i = v + q[1]; var l: int = g.w.h.get(u, 9); n += -2.0 if l < 0 else -0.3 if l < g.w.h[v] else -3.0 if l > g.w.h[v] + 1 else 0.2 if l > g.w.h[v] else 1.0; n -= 1.5 * float(g.w.feat.has(u) or ways.has(u))
		if n > most: most = n; heart = v
	printerr("lawn: ", heart, " ", most)
	clear(); var mid := Hex.centre(heart); var on: Array = []
	for q: Array in [["drill_ring", Vector2(0, -1.0), 3], ["archer", Vector2(-4.4, 0.2), 0], ["spear_thrower", Vector2(4.2, 0.6), 3]]:
		var best := Vector2i(-99, 0); var least := INF
		for v: Vector2i in g.w.h: var foot := Hex.stand(Data.shape(q[0]), v, q[2]); var n := Hex.middle(foot).distance_to(mid + q[1]); n += 0.8 * absf(g.w.h[v] - g.w.h[heart]); if n < least and g.w.misfits(q[0], foot).is_empty() and not foot.any(func(u): return on.any(func(o): return Hex.dist(o, u) < 2)): least = n; best = v
		var t := raise(q[0], [best, q[2]]); on.append_array(t.foot); printerr("  ", q[0], " ", best)
		if q[0] == "archer": t.picks = ["a", "a", "a"]; t.lvl = 4; t.aim_cells(g.w); t.show_level()
	g.regrow(); await frames(5)          # flowers and grass make way, as after every order
	var c := Vector3.ZERO; for t: Tower in g.towers.values(): c += t.position / g.towers.size()
	for t: Tower in g.towers.values(): if s.ends_with(t.id): look_at_(t.position, 4.5); g.set_process(true); await frames(20); t.play("fire"); await frames(6); await keep(s); return          # batchdayarcher: that one alone
	var xs: Array = g.towers.values().map(func(t): return t.position.x); c.x = (xs.min() + xs.max()) / 2.0; look_at_(c, 10.5); g.set_process(true); await frames(60); await keep(s)
## Waits by the clock of the game.
func until(is_so: Callable, secs: float) -> void: while secs > 0.0 and not is_so.call(): await frames(1); secs -= get_process_delta_time()
func keep(name_: String) -> void: Engine.time_scale = 0.0; (await shot()).save_png("%s/hex_%s.png" % [out, name_]); Engine.time_scale = 1.0; printerr("SHOT ", name_)
