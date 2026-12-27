extends "res://scripts/hitshow.gd"
## What the crowd does, from where one plays: tools/antics.sh antics_blow,antics_dead@mangonel       every kind side by side, one moment below the other (out/hex_antics_<scene>.png).
## antics_blow = a boulder, antics_hit = an arrow, antics_dead@<tower> = felled by it, antics_enter, antics_mood, antics_strike, antics_crowd = forty who march side by side, antics_lead = each kind as the captain of the night, antics_road = a road full of them and what that takes to draw. "+air" behind it: those who fly and swim, "+wet": rafts and swimmers in the water (which is not drawn), "+near": closer, "+large": everybody drawn 1.35 times as large, "+torch": everybody bears one, "+day". --parts --still: as it was before.
const ROW := ["goblin", "goblin", "orc", "wolf_rider", "ironclad", "skeleton", "shaman", "necromancer", "troll", "juggernaut"]
const REST := ["harpy", "harpy", "wyvern", "sneak", "newtling", "spiderling", "shade", "lich", "champion", "river_troll"]
const AT := {"blow": [-0.1, 0.05, 0.12, 0.20, 0.30, 0.42, 0.55, 0.80], "hit": [-0.1, 0.05, 0.10, 0.16, 0.24, 0.34, 0.46, 0.60], "dead": [-0.1, 0.08, 0.20, 0.34, 0.50, 0.70, 0.95, 1.30], "enter": [0.04, 0.15, 0.28, 0.42, 0.56, 0.75, 1.0, 1.4], "mood": [0.1, 0.7, 1.0, 1.3, 1.6, 1.9, 2.3, 3.0], "crowd": [0.1, 0.45, 0.8, 1.15], "lead": [0.1, 0.6], "strike": [0.03, 0.14, 0.26, 0.34, 0.41, 0.50, 0.64, 0.80]}
const TOP := 3.0
var table := Node3D.new()
var large := 1.0
var on := false
## As in the game: placed in the same frame that is drawn, before the clock of the crowd goes on (Antics.tick).
func _process(_dt: float) -> void: if on: g.draw_bars()
func go() -> void:
	g = get_parent(); process_priority = -10; Engine.max_fps = 0; var list := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = Array(a.substr(7).split(","))
		if a.begins_with("--out="): out = a.substr(6)
	RenderingServer.render_loop_enabled = false; await frames(3); g.hud.begin(); g.begin_day(false); g.hud.visible = false; g.marks.visible = false; await frames(20); g.light.turning = false; heart = Hex.at(g.w.land.look.x, g.w.land.look.y)
	for l: Array in [[Vector2(60, 40), 0.0, "7fb347"], [Vector2(60, 3.4), 0.02, "cdb48b"]]:          # a table over the valley: grass and a broad road, so that nothing stands before anybody
		var m := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = l[0]; m.mesh = q; var c := StandardMaterial3D.new(); c.albedo_color = Color(l[2]); c.roughness = 0.9; m.material_override = c; m.position = Vector3(Hex.centre(heart).x, TOP + l[1], Hex.centre(heart).y); table.add_child(m)
	g.add_child(table)
	for s: String in list: seed(7); Horde.luck.seed = 7; Antics.of(g).dice.seed = 7; await scene(s.trim_prefix("antics_"))
	get_tree().quit()
func stand(kind: String, p: Vector3) -> Foe:
	var f := Foe.new(); g.add_child(f); f.setup(kind, [heart, heart + Vector2i(0, 1)] as Array[Vector2i], 1.0); f.lane = 0.0; f.drawn *= large; f.model.scale = Vector3.ONE * f.drawn; f.at = p + Vector3(0, f.high, 0); f.position = f.at; f.low_at = p.y; f.face = PI + 0.75; f.model.rotation.y = f.face; if f.hidden: f.hidden = false; f.cloak(false)
	f.beats(f.speed / f.gait); if f.shade: f.shade.position.y = 0.1 - f.high
	return f
func scene(s: String) -> void:
	var what := s.get_slice("+", 0).get_slice("@", 0); var tower := s.get_slice("+", 0).get_slice("@", 1) if "@" in s else "mangonel"; var by := 0.0 if "+day" in s else 1.0; g.set_night(by); g.light.pass_day(by); large = 1.35 if "+large" in s else 1.0; clear(); await frames(2); for x in g.get_children(): if x is Node3D and x != table: x.visible = true
	table.visible = false; if what == "road": await many(s); return
	var kinds: Array = REST if "+air" in s else ["orc_raft", "orc_raft", "newtling", "river_troll", "newtling"] if "+wet" in s else ROW; if "+near" in s: kinds = kinds.slice(0, 5) if not "+big" in s else kinds.slice(5)
	if what == "crowd": kinds = []; for i in 40: kinds.append(["goblin", "orc", "skeleton", "goblin", "orc", "goblin", "sneak", "goblin", "skeleton", "orc"][(i * 7) % 10])
	if what == "lead": kinds = ["goblin", "orc", "skeleton", "ironclad", "wolf_rider", "shaman", "necromancer", "troll", "juggernaut", "champion"]
	var o := Hex.centre(heart); var top := TOP + 0.03; var t := raise(tower, ground(tower)); for x in g.get_children(): if x is Node3D and not x is Camera3D and x != g.light and x != g.fx and not x is MultiMeshInstance3D: x.visible = x == table
	fight(); g.set_process(false); var l: Array[Foe] = []; var gap := 1.75 if not "+wet" in s and what != "lead" else 3.2
	g.want = Vector3(o.x, top, o.y); g.want_zoom = 13.0 if "+near" in s else 25.0; g.look = g.want; g.zoom = g.want_zoom; g.want_yaw = 0.0; g.yaw = 0.0; g.aim_camera(1.0)
	for i in kinds.size(): l.append(stand(kinds[i], Vector3(o.x + (i - (kinds.size() - 1) * 0.5) * gap, top, o.y + 0.5 * (i % 2)) if what != "crowd" else Vector3(o.x + (i / 4 - 4.5) * 1.15 + 0.3 * (i % 2), top, o.y + (i % 4 - 1.5) * 0.85))); g.foes.append(l[-1]); l[-1].wet = "+wet" in s; l[-1].torch = 1.0 if "+torch" in s else l[-1].torch; l[-1].visible = what != "enter"
	if what == "lead": for f in l: Horde.first = [0.0, f.kind, 0]; Horde.heads(f, Horde.first); print("LEAD %s %.2f high, was %.2f" % [f.kind, f.size * f.drawn, f.size * f.kin])
	on = true; await frames(30); var pics: Array[Image] = []; var drew := []; var when: Array = AT[what]; var gone := 0.0
	for k in when.size():
		if k == 1 or when[0] > 0.0 and k == 0: gone = 0.0; for i in l.size(): start(what, l[i], t)
		if k > 0 or when[0] > 0.0: while gone < when[k]: Antics.of(g).feel(); await frames(1); gone += get_process_delta_time()
		pics.append(await shot()); drew.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var w := pics[0].get_width(); var h := int(pics[0].get_height() * (0.27 if what != "lead" else 0.42)); var y := clampi(int(g.cam.unproject_position(Vector3(o.x, top + 0.7, o.y)).y * pics[0].get_height() / get_viewport().get_visible_rect().size.y) - h / 2, 0, pics[0].get_height() - h); var all := Image.create(w, (h + 3) * pics.size(), false, pics[0].get_format()); all.fill(Color.WHITE)
	for k in pics.size(): all.blit_rect(pics[k], Rect2i(0, y, w, h), Vector2i(0, k * (h + 3)))
	all.save_png("%s/hex_antics_%s%s.png" % [out, s.replace("@", "_").replace("+", "_"), "_before" if "--parts" in OS.get_cmdline_user_args() else ""]); print("SHOT %s, things drawn in each moment: %s" % [s, drew])
	on = false
	for f in l: if is_instance_valid(f): f.queue_free()
	g.foes.clear(); await frames(150)
func start(what: String, f: Foe, t: Tower) -> void:
	var away := Vector2(-1.0, 0.25)
	match what:
		"blow": g.by = t; g.fx.jolt(f, away, 0.52, 0.5, 0.42); f.hurt(f.full * 0.4, g); g.by = null
		"hit": g.by = t; g.fx.jolt(f, away, 0.10, 0.5, 0.3); f.hurt(minf(f.full * 0.8, 14.0), g); g.by = null
		"dead": f.slow = 2.0 if t.d.kind == "frost" else 0.0; g.by = t; g.fx.jolt(f, away, {"ball": 0.4, "quake": 0.5}.get(t.d.kind, 0.10), 0.5, 0.3); f.hurt(1e9, g); g.by = null
		"enter": f.visible = true; Antics.of(g).enters(f); var m := f.model; var big := m.scale; m.scale = Vector3.ONE * 0.2; f.create_tween().tween_property(m, "scale", big, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		"mood": if f.whole and f.knows("taunt"): Antics.of(g).mood(f, "taunt", f.frame())
		"strike": f.now = ""; f.beats(1.0); f.play("attack")
## A road full of them, as late in the match.
func many(s: String) -> void:
	road = g.way(0); fight(); var mid := road.size() / 2; var kinds := ["goblin", "goblin", "orc", "goblin", "skeleton", "orc", "ironclad", "goblin", "wolf_rider", "orc", "troll", "goblin", "shaman", "skeleton"]
	for i in 56: var f := one(kinds[i % kinds.size()], clampi(mid - 5 + (i * 5) % 11, 0, road.size() - 2), fmod(i * 0.37, 1.0), 90.0); f.lane = fmod(i * 0.23, 0.6) - 0.3 if f.size < 1.5 else 0.0
	g.want = g.w.along(road, mid, 0.5)[0]; g.want_zoom = 14.0 if "+near" in s else 26.0; g.look = g.want; g.zoom = g.want_zoom; g.yaw = 0.0; g.want_yaw = 0.0; g.aim_camera(1.0); g.set_process(true); await frames(70); (await shot()).save_png("%s/hex_antics_%s%s.png" % [out, s.replace("+", "_"), "_before" if "--parts" in OS.get_cmdline_user_args() else ""]); print("SHOT %s: %d foes, %d things drawn, %d triangles" % [s, g.foes.size(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); clear()
