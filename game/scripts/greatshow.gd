extends RefCounted
## Pictures of the great foes (runshow.gd, great<n>): MORE="--fifty --boss=ash_wyrm --acts=1.4,hp0.62,9,12.5 --zoom=26" tools/shot.sh run1_great9
## acts, one after the other: 9 = a picture when he has been there for so many seconds; hp0.6 = he has so much health left; at0.5 = he stands so far along his way; kill = he is slain; +1.2 = a picture so many seconds later; zoom20, turn40, south3 = from now on; untilburns = it runs on until f.court has that word.
static func play(show: Node, g: Node3D, s: String) -> void:
	g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.hud.announce("", ""); g.hud.big.visible = false; g.hud.big_sub.visible = true; var all: Array = g.queue.filter(func(q): return q[5] == "boss"); var row_: Dictionary = Kings.ALL[Kings.forced]; var boss: Array = all[0] if all else [0.0, row_.kind, 0, 30.0, row_.name, "boss", 0]; g.queue.clear(); g.queue.append([9999.0, "goblin", 0])
	await show.sleep(1.5); g.hud.announce("", ""); g.spawn([0.0] + boss.slice(1)); var f: Foe = g.foes[-1]; g.castle_cd = 1e9; g.hp = 100.0; var c := {"zoom": 26.0, "turn": 0.0, "south": 0.0}; var z: String = show.arg("zoom", ""); if z: c.zoom = float(z)
	var t := 0.0; var place := f.position; var tree := show.get_tree()
	if show.arg("court", "1") == "1": for k in [["champion", 2, 0.3], ["orc", 3, -0.25], ["orc", 3, 0.25], ["goblin", 4, 0.0]]:
		var o := Foe.new(); g.add_child(o); o.setup(k[0], g.way(boss[2], 1), 99.0); o.from = boss[2]; o.i = k[1]; o.cell = o.path[o.i]; o.lane = k[2]; o.place(g); g.foes.append(o)
	for a: String in show.arg("acts", "1.5,5").split(","):
		if not is_instance_valid(f) and a != "won" and not a[0] in "+0123456789": continue
		if a.begins_with("hp"): f.hp = f.full * float(a.substr(2)); continue
		if a.begins_with("at"):
			f.i = int(f.path.size() * float(a.substr(2))); f.cell = f.path[f.i]; f.on = -1
			for o: Foe in g.foes: if o != f: o.i = clampi(f.i + 2 + g.foes.find(o), 0, o.path.size() - 3); o.cell = o.path[o.i]; o.on = -1
			continue
		if a == "won": g.finish(true); g.set_night(0.0); await show.sleep(3.0); await show.snap(s + "_won"); return          # the picture of the victory over him
		if a == "kill": f.hurt(1e9, g); continue
		if a.begins_with("until"):          # run on until he has begun something: untilburns, untilaims
			var left := 40.0; while left > 0.0 and is_instance_valid(f) and not f.court.has(a.substr(5)): await tree.process_frame; var step := show.get_process_delta_time(); left -= step; t += step; place = f.position
			print("  %s after %.1f s" % [a, 40.0 - left]); continue
		var word := false; for k: String in c: if a.begins_with(k): c[k] = float(a.substr(k.length())); word = true
		if word: continue
		var to := t + float(a) if a[0] == "+" else float(a)
		while t < to: await tree.process_frame; t += show.get_process_delta_time(); if is_instance_valid(f): place = f.position; g.fly_to(place + Vector3(0, 0, c.south)); g.want_zoom = c.zoom; g.want_yaw = deg_to_rad(c.turn); g.aim_camera(1.0)
		Engine.time_scale = 0.0; g.aim_camera(1.0); await show.frames(2); await show.snap(s + "_" + a.trim_prefix("+").replace(".", "")); print("  %.1f s: health %.0f%%, step %d of %d" % [t, 100.0 * f.hp / f.full if is_instance_valid(f) else 0.0, f.i if is_instance_valid(f) else 0, f.path.size() if is_instance_valid(f) else 0]); Engine.time_scale = 1.0
