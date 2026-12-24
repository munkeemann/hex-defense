extends Node
## Pictures of the land choice: --shot=three,ghost,mouths,fork,mirror,around,land --out=folder --size=WxH (tools/choose.sh)
var g: Node3D
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func _ready() -> void: run.call_deferred()
func snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false
	get_viewport().get_texture().get_image().save_png("%s/hex_choose_%s.png" % [g.arg.get("out", "."), n]); print("SHOT %s  draws %d, triangles %d" % [n, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
## What it costs on the real graphics card: every frame of the opening, then of the open choice with a card chosen.
func speed(c: Choose) -> void:
	if c: c.shut(); await frames(2)
	g.set_process(true); RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); g.hud.still = false; await frames(60)
	var early: Choose.Larder
	for part in ["the day before", "laying in the night", "opening", "open, nothing chosen", "a card chosen", "turning it"]:
		if part == "opening": g.larder = early; g.begin(); c = g.choice
		if part == "laying in the night": early = Choose.early(g, g.own_land, g.ready_cards)
		if part == "a card chosen": c.choose(0)
		var l := []; var was := Time.get_ticks_usec(); var from := was
		while Time.get_ticks_usec() - from < 2500000:
			await frames(1); var now := Time.get_ticks_usec(); l.append((now - was) / 1000.0); was = now
			if part == "turning it" and l.size() % 60 == 0: c.turn(1)
		var all := l.duplicate(); l.sort(); print("SPEED %-22s %.1f ms a frame on average, 99 of 100 under %.1f, longest %.1f, over 20 ms: %d of %d" % [part, l.reduce(func(a, b): return a + b, 0.0) / l.size(), l[l.size() * 99 / 100], l[-1], l.filter(func(x): return x > 20.0).size(), l.size()])
		if part == "laying in the night": print("      slow frames ", range(all.size()).filter(func(q): return all[q] > 14.0).map(func(q): return [q, snappedf(all[q], 0.1)]), "  bits ", early.ms.map(func(x): return snappedf(x, 0.1)), "  all laid ", early.whole)
		if part == "opening": print("      slow frames ", range(all.size()).filter(func(q): return all[q] > 20.0).map(func(q): return [q, snappedf(all[q], 0.1)]), "  bits of laying ", c.laid_ms.map(func(x): return snappedf(x, 0.1)))
	g.hud.still = true; RenderingServer.render_loop_enabled = false; Engine.max_fps = 30
## What the graphics card's driver has to translate the first time a small block of each kind of land is drawn, thing by thing (the Steam Deck stood still for 7 s when all of it came at once in the night): --shot=pipes [--kinds=glacier_bowl,...]
func pipes() -> void:
	LandBlock.warm(); var from: Node = load("res://scripts/land_faces.gd").new(); var only: String = g.arg.get("kinds", ""); var all: Array = Grow.CARDS.keys().filter(func(k): return only == "" or Choose.slug(k) in only.split(",")); var got_ := []; got_.resize(all.size())
	var job := WorkerThreadPool.add_group_task(func(i: int): got_[i] = from.piece_of(all[i]), all.size()); while not WorkerThreadPool.is_group_task_completed(job): await frames(1)
	WorkerThreadPool.wait_for_group_task_completion(job); from.free(); var now := func() -> Array: return range(6, 11).map(func(k): return RenderingServer.get_rendering_info(k))
	var sub := SubViewport.new(); var cam := Camera3D.new(); var v := g.get_viewport(); sub.size = Vector2i(96, 64); sub.msaa_3d = v.msaa_3d; sub.screen_space_aa = v.screen_space_aa; sub.positional_shadow_atlas_size = 0; sub.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(sub); sub.add_child(cam); cam.far = 200.0; cam.global_position = Vector3(0, -885, 30); cam.look_at(Vector3(0, -900, 0))
	RenderingServer.render_loop_enabled = true; await frames(20)
	for i in all.size():
		if got_[i].is_empty(): print("NO PLACE for ", all[i]); continue
		var a: Array = now.call(); var b := LandBlock.new(); add_child(b); b.plan(got_[i][0], got_[i][1])
		while not b.work(): await frames(1)
		b.carry(Vector3(0, -900, 0), 0.4); var bits: Array = b.find_children("*", "GeometryInstance3D", true, false).filter(func(n): return n.visible); for n in bits: n.visible = false
		await frames(6); var laid: Array = now.call(); var l := []
		for n: GeometryInstance3D in bits:
			var was: Array = now.call(); n.visible = true; var t := Time.get_ticks_usec(); await frames(2); t = Time.get_ticks_usec() - t; await frames(2); var is_: Array = now.call(); var d := range(5).map(func(k): return is_[k] - was[k])
			if d.max() > 0:
				var m: Material = n.material_override; var mesh: Mesh = n.multimesh.mesh if n is MultiMeshInstance3D else n.mesh if n is MeshInstance3D else null; if not m and mesh: m = n.get_surface_override_material(0) if n is MeshInstance3D and n.get_surface_override_material_count() and n.get_surface_override_material(0) else mesh.surface_get_material(0)
				l.append("      %s %s surface %d draw %d special %d  %.0f ms" % [n.name, (m.shader.resource_path.get_file() if m.shader.resource_path else "homed " + str(LandBlock._homed.find_key(m.shader).resource_path.get_file() if LandBlock._homed.find_key(m.shader) is Shader else LandBlock._homed.find_key(m.shader))) if m is ShaderMaterial else str(m).get_slice("#", 0), d[2], d[3], d[4], t / 1000.0])
		var e: Array = now.call(); print("PIPES %-18s laid %s, shown %s  (%d things)" % [all[i], range(1, 5).map(func(k): return laid[k] - a[k]), range(1, 5).map(func(k): return e[k] - laid[k]), bits.size()]); for x in l: print(x)
		b.queue_free(); await frames(2)
	var w0: Array = now.call(); var gh := LandGhost.new(); add_child(gh); gh.still = true; gh.position = Vector3(0, -900, 0); var q: Array = got_[0]; gh.show_piece(q[0], q[1], Vector2.ZERO, Vector3(0, 50, 60), g.w.h); await frames(8); var w1: Array = now.call(); print("PIPES the big shape   ", range(1, 5).map(func(k): return w1[k] - w0[k]))
func run() -> void:
	g = get_parent(); var win := get_window(); win.mode = Window.MODE_WINDOWED; if g.arg.has("size"): win.size = Vector2i(int(g.arg.size.get_slice("x", 0)), int(g.arg.size.get_slice("x", 1)))
	Engine.max_fps = 30; await frames(3)
	if "land" in g.arg.shot: g.want_zoom = 60.0; g.aim_camera(1.0); await frames(3); await snap("land")
	if g.arg.shot == "cold": var k = g.own_land.clone(); var job := WorkerThreadPool.add_task(func(): g.ready_cards = Choose.ready(k)); await get_tree().create_timer(6.0).timeout; WorkerThreadPool.wait_for_task_completion(job); await speed(null); get_tree().quit(); return          # the first opening of a session, nothing loaded before
	if g.arg.shot == "pipes": await pipes(); get_tree().quit(); return
	await g.open(); var c: Choose = g.choice; await frames(4); c.hands(g.arg.has("pad"))
	for n: String in g.arg.shot.split(","):
		var k := n.split(":"); var i := int(k[1]) if k.size() > 1 else 1; if c.around: c.look_round(false)
		c.hot = -1; c.pick = -1; c.say_title()
		match k[0]:
			"land": continue
			"speed": await speed(c); continue
			"fly":          # the block on its way to its place, and the land that is there afterwards
				c.choose(i); c.finish(i); await frames(3); c.still = false; c.set_process(false); c.add_it()
				for q in 2:
					for z in 6: c._process(0.08)
					await frames(2); await snap("fly%d%s" % [q, g.arg.get("tag", "")])
				if c.rises:          # grown.gd lets the land rise by its own clock
					for q in 3: for z in 14 if q else 8: c._process(0.05); g.scenery._process(0.05); await frames(1)
					await snap("rise%s" % g.arg.get("tag", ""))
				for z in 90: if is_instance_valid(c): c._process(0.05); if c.rises: g.scenery._process(0.05)
				await frames(6); await snap("after%s" % g.arg.get("tag", "")); break
			"gather":          # the shape of card i puts itself together: gather:2 = eleven pictures
				c.choose(i); c.finish(i); await frames(3)
				for q in 11: c.ghost.gather(q / 10.0 * 0.9 + 0.1 if q < 10 else 1.0); c._process(0.0); await frames(1); await snap("gather%d_%02d%s" % [i, q, g.arg.get("tag", "")])
				continue
			"isles":          # the arrival by hand: how the three blocks put themselves together. isles:N = only from picture N on
				c.still = false; c.set_process(false); c.glide = 0.0; c.busy = true; c.met = [false, false, false]; for b in c.blocks: if b: b.visible = false
				for q in 3: c.faces[q].position.y = c.card_y(q) + 330.0
				for q in 47:
					c._process(0.05)
					if q >= 11 and (q - 11) % 3 == 0 and (k.size() < 2 or (q - 11) / 3 >= i): await frames(1); await snap("isles%02d%s" % [(q - 11) / 3, g.arg.get("tag", "")])
				continue
			"film":          # film:2 = the arrival, then card 2 is pointed at and turned once: every frame a picture. Start it with --fixed-fps 20, then each frame is a twentieth of a second
				c.still = false; c.ghost.still = false; c.glide = 0.0; c.busy = true; c.met = [false, false, false]; for b in c.blocks: if b: b.visible = false
				for q in 3: c.faces[q].position.y = c.card_y(q) + 330.0
				var first := int(g.arg.get("from", "0")); var last := int(g.arg.get("to", "141"))          # a part of it, so that several can draw it side by side
				for q in last + 1:
					await get_tree().process_frame
					if q == 54: c.choose(i)
					if q == 108: c.turn(1)
					while c.ghost.task >= 0 and not WorkerThreadPool.is_task_completed(c.ghost.task): OS.delay_msec(2)          # or it would take another number of frames each time
					RenderingServer.render_loop_enabled = q >= first - 4
					if q < first - 4: continue
					await RenderingServer.frame_post_draw
					if q >= first: get_viewport().get_texture().get_image().save_png("%s/film_%03d.png" % [g.arg.get("out", "."), q])
				RenderingServer.render_loop_enabled = false; print("SHOT film"); continue
			"three": pass
			"hover": c.hot = i
			"ghost", "fork": c.choose(i)
			"hold": c.choose(i)
			"mirror": c.choose(i); c.flip()
			"turn": c.choose(i); c.turn(1)
			"mouths": if i < c.mouths.size(): c.go_mouth(c.mouths[i])
			"mouthghost": c.go_mouth(c.mouths[posmod(i, c.mouths.size())]); c.choose(1)
			"around": c.choose(i); c.look_round(true)
		c.fill(); c.shown = -2; c.show_card(); for q in 3: c.finish(q)
		await frames(4); if n.begins_with("hold"): c.held = 0.75; c.nag = 2.0          # as if somebody were pressing it
		await snap("%s%s" % [n.replace(":", ""), g.arg.get("tag", "")])
	get_tree().quit()
