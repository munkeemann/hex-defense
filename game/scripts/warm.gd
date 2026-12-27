class_name Warm
extends Node3D
## Behind the title window: loads every creature, tower, sound and effect once and draws each one very small,
## so nothing has to be loaded in the middle of a fight (that showed as little freezes).
var g: Node
var jobs: Array[Callable] = []

func setup(game: Node) -> void:
	g = game
	for pair in [["units", Data.FOES.keys() + ["worker"] + ([g.commander] + Commanders.allies.map(func(a): return a.who)).map(func(who): return Alliance.creature(who))], ["towers", Data.TOWERS.keys().filter(func(k): return not Alliance.is_seat(k) or Castle.is_there(k)) + ["base_3", "proj_arrow", "archer_man"] + (["drill_soldier"] if "drill_ring" in Commanders.towers() and ResourceLoader.exists("res://assets/towers/drill_soldier.glb") else []) + ["bolt", "spear", "stone", "boulder", "pig", "cow", "goat"].filter(func(k): return ResourceLoader.exists("res://assets/towers/proj_%s.glb" % k)).map(func(k): return "proj_" + k)], ["terrain", Data.WORKS.keys() + ["scaffold"]]]:
		for n in pair[1]: jobs.append(show_one.bind(pair[0], n))
	for f in DirAccess.get_files_at("res://assets/audio"):
		var n := f.trim_suffix(".import").trim_suffix(".remap")
		if n.ends_with(".wav") and f != n or n.ends_with(".wav") and not FileAccess.file_exists("res://assets/audio/" + n + ".import"): jobs.append(func(): Sfx.sound(n.get_basename()))
	for d in range(2, 11): jobs.append(World.rehearse.bind(d))
	jobs.append(func(): effects())
	jobs.append(func(): var t := Torches.rehearse(); add_child(t); t.global_position = spot())          # the torches on towers and their flames
	jobs.append(func(): for m: MeshInstance3D in [g.ways.rehearse(), g.light.get_node("Shine").rehearse()]: add_child(m); m.global_position = spot())          # the signs of the ways, and sun and moon in the river
	jobs.append(func(): for m: Node3D in g.marks.rehearse(): add_child(m); m.global_position = spot(); m.scale = Vector3.ONE * 0.002)          # the hexagons under the hand and round it
	jobs.append(func(): words())
	jobs.append(func(): Woes.of(g))
	if g.life: jobs.append(func(): g.life.rehearse(g.board.over(Hex.at(spot().x, spot().z)) - Vector3(0, 1.3, 0)))          # smoke, birds and fireflies
	for n in ["key", "hang_night", "ribbon", "ribbon_night", "hint_red", "window_red", "fast", "fast_off", "tick", "rule"] + Data.FOES.keys().map(func(k): return "foe_" + k): jobs.append(func(): Nine.pic(n))
	for l in ["big", "big_sub"]: jobs.append(func(): var t: Label = (g.hud.get(l) as Label).duplicate(); t.text = "Night 123 Dawn Defend the castle"; t.visible = true; t.modulate.a = 0.004; g.hud.root.add_child(t); get_tree().create_timer(0.5).timeout.connect(t.queue_free))          # the large letters are drawn once now
func spot() -> Vector3: return g.look
func show_one(folder: String, n: String) -> void:
	if folder == "units" and Horde.whole(n): sewn(Horde.whole(n)); return
	var m := Models.make(folder, n); add_child(m); if n == "angel": Heavens.kindle(m)
	elif folder == "units" and not n in ["worker", "wyrm"]: Foe.dress(m)
	m.global_position = spot(); m.scale = Vector3.ONE * 0.002
	if folder == "units":      # the white blink of a hit and the blue of frost are drawn on top
		for o in [Foe.tint(1), Foe.tint(2)] + ([Foe.ghost] if n != "worker" else []): var k := m.duplicate(); add_child(k); k.global_position = spot(); k.scale = m.scale; Models.overlay(k, o)
	if folder != "units": var k := Models.make(folder, n); add_child(k); k.global_position = spot(); k.scale = m.scale; g.marks.dress(k, true, false)
## One of the crowd in one piece, in all he may wear: his own paint, behind land, unseen, and fallen.
func sewn(w: Horde.Sewn) -> void:
	for k in 4:
		var b := MeshInstance3D.new(); b.mesh = w.mesh; add_child(b); b.global_position = spot(); b.scale = Vector3.ONE * 0.002; var c: Array = w.clips.walk; b.set_instance_shader_parameter(&"clip", Vector4(c[0], c[1], 0.0, c[2])); if k == 3: b.set_instance_shader_parameter(&"last", Vector4(Horde.clock, k, 0.0, 9.0))
		match k:
			1: b.material_overlay = Foe.ghost
			2: b.material_override = Foe.unseen
			3: b.set_surface_override_material(0, Horde.end)
## The floating numbers keep their size on screen, so they are drawn all but see-through and out of the way.
func words() -> void:
	g.fx.label(spot(), "0123456789+-", Color(1, 1, 1, 0.004), 44, Models.icon("gold"))
	var l: Label3D = g.fx.get_children().filter(func(x): return x is Label3D).back()
	if l: l.outline_modulate.a = 0.004; for s in l.get_children(): s.modulate.a = 0.004
func effects() -> void:
	var f: Fx = g.fx; var keep := f.shake; var p: Vector3 = g.board.over(Hex.at(spot().x, spot().z)) - Vector3(0, 1.3, 0)          # inside the ground: the camera draws them there, but nobody sees them. Outside its view they would not be drawn, and the first blow of the night would stop the picture
	f.boom(p, 0.02); f.dust(p, 2, 0.01); f.chips(p, Color.WHITE, 2); f.sparks(p, Color.WHITE, 2); f.flash(p, Color.WHITE, 0.01); f.ring(p, Color.WHITE, 0.01); f.bolt([p, p + Vector3(0.05, 0, 0)]); f.light(p, Color.WHITE, 0.01, 0.1); f.rehearse(p); f.shake = keep
	f.additive(Color.WHITE, false).get_rid()          # rings and bolts wear copies of this one. While it holds the shader itself, the last ring that fades does not take it away: without this every single blow built it again, 15 ms each
func _process(_dt: float) -> void:
	var t := Time.get_ticks_usec()
	while jobs and Time.get_ticks_usec() - t < 12000: jobs.pop_front().call()      # a little each frame, so the title stays smooth
	if not jobs: set_process(false); get_tree().create_timer(0.6).timeout.connect(queue_free)
