extends RefCounted
## Pictures of the hexagons under the hand: tools/shot.sh run7_hexes9 with MORE="--views=archer/grass/day/22;/rock/night/22"      -> out/hex_run7_hexes9_0.png ...
## A view: what is in the hand (nothing, archer, trebuchet, raise ...) / where (grass, high, brown, grey, snow, moor, edge: beside a drop, road, water) / day or night / how near / so many columns, so many rows further (that hexagon, though it does not fit) / turned so often
const SKINS := {"grass": [0], "high": [1, 2], "brown": [3], "grey": [4], "snow": [5], "moor": [6]}
static func play(show: Node, g: Node3D, s: String) -> void:
	var nr := 0; g.finish_orders(); g.workers = 9; g.rank = 4; for r in Data.RES: g.res[r] = 9000
	for view: String in show.arg("views", "/grass/day/24;archer/grass/day/24").split(";"):
		var q := view.split("/"); q.resize(6); var tool: String = q[0]; var what := tool if tool != "" else "archer"; g.side = int(q[5]); g.hold(""); var best := -1.0; var at: Vector2i = g.w.land.gate; var home: Vector2 = Hex.centre(g.w.land.gate)
		for v: Vector2i in g.w.h:
			var fine: bool = g.why_not(what, v, g.side) == "" if what != "" and Data.TOWERS.has(what) else g.w.why_here("archer", v) == ""; if not fine and not q[1] in ["brown", "grey", "snow", "road", "water"]: continue
			var round_ := Hex.near(v.x & 1, 3).map(func(x): return v + x[1]); var n := 0.0; var level: int = g.w.h[v]
			for u: Vector2i in round_:
				if not g.w.h.has(u): n -= 1.0; continue
				match q[1]:
					"edge": n += 1.0 if absi(g.w.h[u] - level) == 1 else -0.2 if g.w.occ.has(u) else 0.3
					"road": n += 1.0 if g.board.on_road(u) else 0.2 * float(g.w.why_here("archer", u) == "")
					"water": n += 1.0 if g.w.h[u] < 0 else 0.4 * float(g.w.why_here("archer", u) == "")
					_: n += float(g.w.skin(u) in SKINS.get(q[1], [0]) and not g.w.feat.has(u) and not g.w.occ.has(u)) + 0.5 * float(g.w.h[u] == level)
			if q[1] in ["edge", "road", "water"] and g.w.why_here("archer", v) != "": continue
			if SKINS.has(q[1]) and not g.w.skin(v) in SKINS[q[1]]: continue
			n -= Hex.centre(v).distance_to(home) * 0.05; if n > best: best = n; at = v
		if q[4] != "": at += Vector2i(int(q[4].get_slice(",", 0)), int(q[4].get_slice(",", 1)))
		var dark: bool = q[2] == "night"; g.light.pass_day(1.0 if dark else 0.0); g.set_night(1.0 if dark else 0.0); g.light.tilt = 0.0; g.light.turning = false
		g.set_process(false); g.hold(tool); g.side = int(q[5]); g.hover = at; var c := Hex.centre(at); g.at_mouse = c; g.fly_to(Vector3(c.x, 0, c.y)); g.want_zoom = float(q[3]) if q[3] != "" else 24.0; g.set_process(true); g.mouse = Vector2(-9000, 500); await show.frames(2)
		for i in 40: g.aim_camera(0.2)
		g.set_process(false); g.hover = at; g.at_mouse = c; g.refresh_marks(); g.glide(1.0); g.hud.tick(0.1); g.hud.root.visible = false; await show.sleep(0.7); g.hover = at; g.refresh_marks(); await show.frames(3)
		print("HEXES ", view, ": ", at, " level ", g.w.h.get(at), " skin ", g.w.skin(at) if g.w.h.has(at) else -1, " says ", g.why, "; patch ", g.marks.patch.visible, " ", snappedf(g.marks.patch.strength, 0.01)); await show.snap("%s_%d" % [s, nr]); nr += 1
	g.hold(""); g.set_process(true)
## Numbers instead of pictures, no window: godot --headless --path game --audio-driver Dummy -- --shot=run7_tread9      How far from the round land prints, arrows and feet are, and what the patch of hexagons finds round the hand.
static func measure(show: Node, g: Node3D) -> void:
	var b: Board = g.board; var m: Marks = g.marks; g.regrow(); g.show_routes(); await show.frames(2); var off := []; var wide := []; var steep := {}; var worst := []; var banks := {}; var paths := {}; var spent := []
	for v: Vector2i in g.w.h: b.brow(v)
	for r in g.routes_on(g.day): if r[1] < Swim.SWIM: paths[g.way.callv(r)] = r
	for p: Array[Vector2i] in paths:
		for i in p.size() - 1:
			var c: Array = Tread.look(b, p, i); if b.on_road(p[i]) or c[0] == 0: continue
			var most := maxi(absi(Tread.step(b, p, i, i - 1)), absi(Tread.step(b, p, i, i + 1))); banks[most] = banks.get(most, 0) + 1; var l: Array = m.leg(p, i); var next: Array = m.leg(p, i + 1); Tread.known.clear(); var t := Time.get_ticks_usec(); Tread.feet(b, p, i); spent.append(Time.get_ticks_usec() - t)
			for k in l.size():
				var o: Vector3 = l[k].origin; var o2: Vector3 = l[k + 1].origin if k + 1 < l.size() else next[0].origin; var e := absf(o.y - 0.11 - b.ground_at(Vector2(o.x, o.z))); if k > 0: off.append(e)
				if k > 0 and e > 0.02: worst.append([snappedf(e, 0.01), p[i], k])
				var d := o2 - o; steep[most] = snappedf(minf(steep.get(most, 1.0), Vector2(d.x, d.z).length() / d.length()), 0.01)
			var s: Array = g.ways.strip(p, i); for k in range(2, 28, 2): for x: float in [-0.35, 0.35]: var n: Vector3 = s[1][k + 1]; var o: Vector3 = s[0][k + 1] + n / Vector2(n.x, n.z).length() * x; wide.append(absf(o.y - 0.11 - b.ground_at(Vector2(o.x, o.z))))
	off.sort(); wide.sort(); worst.sort(); worst.reverse(); spent.sort()
	if off: print("TREAD off the road: %d places, hexagons by the highest step beside them %s; ribbon off by: middle %.3f, 95 of 100 under %.3f, worst %.3f; beside its middle: %.3f, %.3f, %.3f; steepest there, normal.y %s; worst places %s; what is reckoned once for a hexagon: middle %d us, worst %d us" % [off.size(), banks, off[off.size() / 2], off[off.size() * 95 / 100], off[-1], wide[wide.size() / 2], wide[wide.size() * 95 / 100], wide[-1], steep, worst.slice(0, 6), spent[spent.size() / 2], spent[-1]])
	else: print("TREAD nobody leaves the road")
	for what: String in ["goblin", "sneak", "troll"]:
		for p: Array[Vector2i] in paths:
			if not World.strays(paths[p][1], paths[p][2]): continue
			var f := Foe.new(); g.add_child(f); f.setup(what, p); var miss := []; var was := []; var where_ := []; f.seen = true
			for i in range(1, p.size() - 2):
				if b.on_road(p[i]) or g.w.land.under.has(p[i]) or g.w.h[p[i]] < 0: continue
				for k in 20: f.i = i; f.cell = p[i]; f.s = k / 20.0 + 0.02; f.seen = true; f.place(g, 0.05); var q: Vector3 = f.at + f.aside; var y := b.ground_at(Vector2(q.x, q.z)); miss.append(absf(q.y - y)); was.append(absf(f.at.y - y)); if miss[-1] > 0.08: where_.append([maxi(absi(Tread.step(b, p, i, i - 1)), absi(Tread.step(b, p, i, i + 1))), k, snappedf(miss[-1], 0.01)])
			miss.sort(); was.sort(); if miss: print("FEET %s, %d places: middle %.3f, 95 of 100 under %.3f, worst %.3f (without: %.3f, %.3f)" % [what, miss.size(), miss[miss.size() / 2], miss[miss.size() * 95 / 100], miss[-1], was[was.size() * 95 / 100], was[-1]]); print("     more than 0.08 off [step, twentieth of the hexagon, by]: ", where_.slice(0, 12))
			var t := Time.get_ticks_usec(); for k in 400: f.place(g, 0.0)
			var u := Time.get_ticks_usec(); f.ground = Tread.NONE; for k in 400: f.place(g, 0.0)
			print("     and on flat ground: %.2f us" % ((Time.get_ticks_usec() - u) / 400.0)); t += Time.get_ticks_usec() - u
			print("     one place(): %.2f us" % ((Time.get_ticks_usec() - t) / 400.0)); f.free(); break
	var way_: Array[Vector2i] = g.way(0); var t0 := Time.get_ticks_usec(); for i in way_.size(): Tread.lift(b, way_, i, 0.3, 0.24)
	var t1 := Time.get_ticks_usec(); for k in 20: for i in way_.size(): Tread.lift(b, way_, i, 0.3, 0.24)
	print("LIFT of a soldier or worker: first time over the road %.1f us each, then %.2f us" % [(t1 - t0) / float(way_.size()), (Time.get_ticks_usec() - t1) / (20.0 * way_.size())])
	g.workers = 9; g.rank = 4; for r in Data.RES: g.res[r] = 9000
	for q: Array in [["archer", 0], ["trebuchet", 1], ["raise", 0], ["farm", 0], ["mine", 0]]:
		g.set_process(false); g.hold(q[0]); g.side = q[1]; var at := Vector2i.ZERO
		for v: Vector2i in g.w.h: if g.why_not(q[0], v, q[1]) == "": at = v; break
		g.hover = at; g.at_mouse = Hex.centre(at); g.refresh_marks(); var frames_ := 0; var most := 0; var gp: GridPatch = m.patch
		while frames_ < 60 and (gp.strength < 1.0): await show.frames(1); frames_ += 1
		g.w.age += 1; var t := Time.get_ticks_usec(); var c := Hex.middle(Hex.stand(Data.shape(q[0]), at, q[1])); for k in 40: var u := Time.get_ticks_usec(); gp.look(q[0], m.on, c); most = maxi(most, Time.get_ticks_usec() - u); if gp.open >= gp.near.size(): break
		var u2 := Time.get_ticks_usec(); gp.look(q[0], m.on, c); u2 = Time.get_ticks_usec() - u2
		var wrong := 0; for v: Vector2i in gp.fits: g.why = ""; wrong += int(g.w.misfits(q[0], Hex.stand(Data.shape(q[0]), v, q[1])).is_empty() != gp.fits[v] and not Data.TOWERS[q[0]].has("base"))
		if wrong: print("PATCH FAIL: %d of %d places judged otherwise than the rules do" % [wrong, gp.fits.size()])
		print("PATCH %s at %s says '%s': shown after %d frames (%.2f); fits %d, faint %d, none %d of %d; found out in %d us, most in a frame %d us, then %d us a frame" % [q[0], at, g.why, frames_, gp.strength, gp.room.values().count(1.0), gp.room.values().count(GridPatch.FAINT), gp.room.values().count(0.0), gp.room.size(), Time.get_ticks_usec() - t, most, u2])
	var bl: Blight = g.find_child("Blight", true, false); var kept := b.brows; b.brows = {}; for v: Vector2i in g.w.h: b.brows[v] = 0
	if bl: var t := Time.get_ticks_usec(); bl.grow(); print("BLIGHT on flat land: %d us" % (Time.get_ticks_usec() - t)); b.brows = kept; t = Time.get_ticks_usec(); bl.grow(); print("BLIGHT on this land: %d us, %d triangles" % [Time.get_ticks_usec() - t, bl.sheet.mesh.get_faces().size() / 3 if bl.sheet.mesh else 0]); bl.sheet.mesh = null; bl.there = false
	for k in ["mark", "grid_patch", "ways", "blight"]: print("SHADER ", k, ": ", (load("res://shaders/%s.gdshader" % k) as Shader).get_shader_uniform_list().map(func(x): return x.name))
	var bad := Shader.new(); bad.code = "shader_type spatial;\nvoid fragment(){ ALBEDO = nothing_here; }"; print("SHADER with a mistake: ", bad.get_shader_uniform_list().size())
	g.hold(""); await show.frames(20); print("PATCH empty hand: visible ", m.patch.visible, "; TREAD done")
