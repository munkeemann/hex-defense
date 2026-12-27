extends RefCounted
## Pictures of sun and moon, many from one start: MORE="--views=a:x=0.7:moon=0.12|b:lean=40|c:fight=40:zoom=34" tools/shot.sh run1_heaven9     -> out/hex_run1_heaven9_a.png ...
##   x = how far the night has fallen (0..1), the head lifted as in the game (back=1: at dawn; low=1: the head stays down) | day = how much of the day is spent | moon = its turn (0 new, 0.5 full), night = as in that night | lean, zoom, yaw (degrees), at=x_z (castle, foe, water) | hud=0 | signs=1 = the little signs of a whole month over it | fight = so many seconds into the night, from then on it stays night
static func play(show: Node, g: Node3D, s: String) -> void:
	var views := "a:x=0.7"; for a in OS.get_cmdline_user_args(): if a.begins_with("--views="): views = a.trim_prefix("--views=")
	for line: String in views.split("|"):
		var name: String = line.get_slice(":", 0); var o := {}; for q in line.split(":").slice(1): o[q.get_slice("=", 0)] = q.get_slice("=", 1)
		var l: Daylight = g.light; Moon.told = float(o.moon) if o.has("moon") else Moon.of(g, int(o.night)) if o.has("night") else -1.0
		if o.has("fight"):
			g.start_night(); g.light_tw.kill(); g.set_night(1.0); l.turning = false; l.tilt = 0.0; l.lift = 0.0; g.state = g.NIGHT; for q in 20 * int(o.fight): g.step(0.05)
		elif g.state != g.NIGHT:
			g.workers = 0 if o.has("x") or float(o.get("day", 0)) > 0.9 else 3; l.turning = false; l.tilt = 0.0; l.lift = 0.0; l.day_part = float(o.get("day", 1.0 if o.has("x") else 0.0)); l.day_want = l.day_part; l.vista = 0.0; g.set_night(0.0)
			if o.has("x"): g.want_yaw = 0.0; l.turn(o.has("back")); g.set_night(float(o.x)); if o.has("low"): l.tilt = 0.0; l.lift = 0.0
		g.want_lean = float(o.get("lean", 52)); g.want_zoom = float(o.get("zoom", 32)); g.want_yaw = deg_to_rad(float(o.get("yaw", 0)))
		var at: String = o.get("at", "castle"); var p: Vector3 = g.home_view()
		if at == "foe": p = g.foes[g.foes.size() / 2].position
		elif at == "swim": var wet: Array = g.foes.filter(func(f): return f.wet); p = wet[0].position if wet else p; print("SWIMMERS ", wet.size())
		elif "_" in at: p = Vector3(float(at.get_slice("_", 0)), 0, float(at.get_slice("_", 1)))
		g.want = Vector3(p.x, 0, p.z); l.from = [g.want, g.want_zoom, g.want_yaw, g.want_lean]; l.keep = 1.0; g.hud.root.visible = o.get("hud", "1") != "0"; g.marks.visible = g.hud.root.visible; g.hud.big.visible = false; g.hud.big_sub.visible = false
		var state: int = g.state; var dusk: bool = o.has("x") or state == g.NIGHT; if o.has("x"): g.state = g.DUSK          # the cloth of the night, with this moon on its sign
		for q: Control in g.hud.pips: q.visible = not dusk
		g.hud.dye("hang_night" if dusk else "hang_day", dusk); g.state = state
		g.aim_camera(1.0); await show.frames(8); await show.sleep(0.4); g.aim_camera(1.0); await show.frames(4)
		var sh: Shine = l.get_node("Shine"); var c: Camera3D = g.cam; print("%s: moon %.2f, hour %.2f, eye %s, looks down %.1f, shine across %.1f up %.1f, wide water %d" % [name, sh.turn, l.hour, c.position.round(), rad_to_deg(asin(c.global_basis.z.y)), sh.at.x, sh.at.y, sh.open_water(Hex.at(sh.position.x, sh.position.z))])
		var page := signs(g) if o.has("signs") else null; if page: await show.frames(3)
		await show.snap(s + "_" + name); if page: page.free()
	Moon.told = -1.0
## Every sign from new to full and back at 24, 32, 48 and 96 points, by night and by day, on the dark blue of the interface.
static func signs(g: Node3D) -> Control:
	var p := ColorRect.new(); p.color = Color("141d3c"); p.position = Vector2(190, 130); p.size = Vector2(1180, 560); g.hud.root.add_child(p)
	for i in 11: for k in 4: for day in 2:
		var high: float = [24.0, 32.0, 48.0, 96.0][k]; var q := Moon.Sign.new(high); q.position = Vector2(20 + i * 105, [14.0, 52.0, 100.0, 164.0][k] + day * 280.0); p.add_child(q); q.tell(day == 0, i / 10.0 if i < 10 else 0.95)
	return p
## How far must one lift one's head until the sky and the moon come into the picture? Reckoned from the shape of the land, no picture is drawn: tools/moon.sh horizon
static func horizon(show: Node, g: Node3D) -> void:
	var l: Daylight = g.light; var c: Camera3D = g.cam; var b: Board = g.board; g.hud.root.visible = false; g.start_night(); g.light_tw.kill(); g.set_night(1.0); l.turning = false; l.tilt = 0.0; l.lift = 0.0; g.state = g.NIGHT; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); await show.frames(5); var stand: Vector4 = g.w.land.stand; var h_ := Vector2(stand.x, stand.z + stand.w * cos(deg_to_rad(Daylight.LOW))); var mark := l.notch + (l.notch - h_) * 1.6
	var hills: Array = b.hills.values() if "hills" in b else g.scenery.hills.values() if "hills" in g.scenery else []; var home: Vector3 = g.home_view(); var far_: Vector3 = g.gates[0].position
	for what: Array in [["castle, usual distance", home, 32.0], ["half way to the gate", home.lerp(far_, 0.5), 32.0], ["at the gate", far_, 32.0], ["castle, near", home, 18.0], ["castle, all the way out", home, g.farthest()], ["half way, all the way out", home.lerp(far_, 0.5), g.farthest()]]:
		var out := []; var first := {}
		for lean in range(56, 21, -1):
			g.want = Vector3(what[1].x, 0, what[1].z); g.want_zoom = what[2]; g.want_yaw = 0.0; g.want_lean = float(lean); g.aim_camera(1.0); g.aim_camera(1.0); l.stand_discs(); var eye := c.global_position
			var size := c.get_viewport().get_visible_rect().size; var sky := 0; var moon := 0; var north := rad_to_deg(atan2(mark.x - eye.x, eye.z - mark.y))
			for iy in 18: for ix in 24:
				var d := c.project_ray_normal(Vector2((ix + 0.5) / 24.0, (iy + 0.5) / 36.0) * size); if land(b, hills, eye, d): continue
				sky += 1; var up := rad_to_deg(asin(d.y)) + Daylight.DIP; var across := wrapf(rad_to_deg(atan2(d.x, -d.z)) - north, -180, 180); moon += int(Vector2(across, up - l.disc[1].y).length() < 5.4)
			if sky and not first.has("sky"): first.sky = lean
			if moon and not first.has("moon"): first.moon = lean
			out.append("%d:%d/%.1f" % [lean, roundi(sky / 8.64), snappedf(moon / 8.64, 0.1)])
		print("HORIZON %s (%.0f), the moon stands %.1f up: the sky from %s degrees on, the moon from %s | lean:sky/moon in hundredths of the picture %s" % [what[0], what[2], l.disc[1].y - Daylight.DIP, first.get("sky", "never"), first.get("moon", "never"), " ".join(out)])
static func land(b: Board, hills: Array, eye: Vector3, d: Vector3) -> bool:
	var t := 8.0
	while t < 400.0:
		var p := eye + d * t; if p.y > 40.0 and d.y > -0.01: return false
		var v := Hex.at(p.x, p.z); if b.known(v) and p.y < b.level(v) * Hex.LEVEL: return true
		if p.y < -14.0: return true
		for q: Array in hills: var r := Vector2(p.x - q[1], p.z - q[2]).length() / maxf(q[3], 0.1); if r < 1.0 and p.y < q[4] * pow(1.0 - r, 1.4): return true
		t *= 1.03
	return false
