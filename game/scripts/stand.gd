extends Node3D
## What the title adds to the land: a rock in the foreground, the commanders on it, and the eye that wanders between the pages (front.gd). It goes when the day begins.
## The rock is laid out of the same pillars as the high land (High), but beside the board: nothing of it counts in the game.
const FOOT := Vector2i(12, 39)          ## the left end of the rock, a hexagon south of the map
## [columns, rows from FOOT, height]: for the commanders, from left to right
const ROCK := [[0, 1, 5.9], [1, 0, 6.0], [2, 1, 6.1], [3, 0, 6.0], [4, 1, 5.6]]
const UP := 1.5                   ## all of it stands so much higher: the horizon lies in the middle of the picture and the name in the sky
const PLACE := {"druid": 0, "marshal": 1, "thane": 2, "tollkeeper": 3, "admiral": 4}
## Where the eye stands, where it looks, how wide: one for each page.
static var EYES := {"title": [Vector3(17.8, 12.0, 82.0), Vector3(19.1, 9.25, 60.0), 38.0], "people": [Vector3(18.7, 10.1, 78.2), Vector3(22.5, 7.5, 60.0), 36.0], "levels": [Vector3(17.0, 21.0, 84.0), Vector3(18.6, 23.0, 40.0), 40.0]}
var g: Node3D
var men := {}                     ## commander -> his figure
var eye := []                     ## as it stands now
var from := []
var to := "title"
var way := 1.0                    ## 0..1 of the flight to it
var out := 0.0                    ## 1 = it has handed over to the camera of the game
var clock := 0.0
var still := false
var chosen := ""                  ## whose name is spoken on the page "people": he stands in the light, half a step before the others
var lamp: OmniLight3D             ## on all of them
var beam: OmniLight3D             ## on the chosen one
var mists: Array[MeshInstance3D] = []
func setup(game: Node3D, page: String) -> void:
	g = game; still = Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--shot")); to = page; eye = EYES[page].duplicate(); lay()
	stand(g.commander); g.marshal.visible = false
	lamp = OmniLight3D.new(); lamp.light_color = Color(1.0, 0.86, 0.66); lamp.light_energy = 2.6; lamp.omni_range = 11.0; lamp.omni_attenuation = 0.8; lamp.position = spot(2) + Vector3(-1.5, 3.2, 6.5); add_child(lamp)          # the sun stands behind them: this one shows their faces
	beam = OmniLight3D.new(); beam.light_color = Color(1.0, 0.80, 0.52); beam.light_energy = 0.0; beam.omni_range = 3.4; beam.omni_attenuation = 0.7; beam.position = spot(2) + Vector3(0, 2.6, 2.4); add_child(beam); mist()
	var rest: Array = Commanders.led().filter(func(id): return id != g.commander)          # the others come one by one, in frames of their own: the title is not to begin later for them
	if still or DisplayServer.get_name() == "headless": for id: String in rest: stand(id)
	else: late(rest)
func late(l: Array) -> void:
	for id: String in l:
		var path := "res://assets/units/%s.glb" % Commanders.ALL[id].unit          # read beside the picture: at once it stops for a third of a second
		if ResourceLoader.exists(path): ResourceLoader.load_threaded_request(path); while ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: await get_tree().process_frame
		if is_queued_for_deletion() or g.state != g.TITLE: return
		stand(id); for i in 4: await get_tree().process_frame
static func spot(i: int) -> Vector3: return top(ROCK[i])
static func top(q: Array) -> Vector3: var c := Hex.centre(FOOT + Vector2i(q[0], q[1])); return Vector3(c.x, q[2] + UP, c.y)
## The rest of the crag round them: low behind them, so that the castle stays in sight, a shoulder at the right, broken steps to the left, where the list stands over the mist.
static func crag() -> Array:
	var o := ROCK.duplicate(); var rng := RandomNumberGenerator.new(); rng.seed = 11
	for x in range(-9, 9):
		for y in range(-1, 4):
			if ROCK.any(func(q): return q[0] == x and q[1] == y) or y < 0 and x > -2: continue
			var y_ := y + (0.5 if x % 2 else 0.0); var tall := 4.9 - 0.45 * absf(y_ - 1.5) + rng.randf() * 0.5
			if x < 0: tall = 4.6 + 0.10 * -x - 0.5 * maxf(0.0, y_ - 1.0) + rng.randf() * 0.9
			elif x > 4: tall = 5.2 + 0.55 * (x - 4) + rng.randf() * 0.8
			elif y == 0: tall = 4.3 + rng.randf() * 0.4
			o.append([x, y, tall])
	return o
func stand(id: String) -> void:
	if men.has(id): return
	var f: Node3D = Commanders.figure(id); add_child(f); f.position = spot(PLACE.get(id, 0)); f.scale = Vector3.ONE * 1.32; var e: Vector3 = EYES.people[0]; f.rotation.y = Hex.yaw(Vector2(e.x - f.position.x, e.z - f.position.z)); g.pose(f, "idle"); men[id] = f
	var p := Models.anim(f); if p and p.has_animation("idle"): p.seek(men.size() * 0.7, true)          # not all of them breathe as one
## Morning mist over the rocks at the left: calm ground for the list, soft where it meets the stone. Sheets one behind the other, which drift.
func mist() -> void:
	var gt := GradientTexture2D.new(); gt.width = 128; gt.height = 128; gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.0, 0.5); var gr := Gradient.new(); gr.offsets = [0.0, 0.35, 0.7, 1.0]; gr.colors = [Color(1, 1, 1, 1), Color(1, 1, 1, 0.82), Color(1, 1, 1, 0.28), Color(1, 1, 1, 0)]; gt.gradient = gr
	for q: Array in [[Vector3(6.6, 7.4, 55.0), Vector2(27, 9.0), 0.62], [Vector3(9.3, 7.3, 62.0), Vector2(20, 8.0), 0.66], [Vector3(11.4, 8.0, 69.0), Vector2(13, 6.2), 0.60], [Vector3(12.8, 9.0, 74.0), Vector2(7.5, 4.0), 0.45]]:
		var m := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = q[1]; m.mesh = qm; var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.albedo_texture = gt; s.albedo_color = Color(0.36, 0.29, 0.47, q[2]); s.disable_fog = true; s.proximity_fade_enabled = true; s.proximity_fade_distance = 2.2; m.material_override = s
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.position = q[0]; m.set_meta("at", q[0]); add_child(m); mists.append(m)
func lay() -> void:
	var lists := {}; var rng := RandomNumberGenerator.new(); rng.seed = 4
	var put := func(k: String, at: Vector3, yaw: float, tint: Color, extra := 0.0, tall := 1.0, brow := 0.0, wide := 1.0) -> void: lists.get_or_add(k, []).append([Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(wide, tall, wide)), at), tint, extra, brow])
	var all := crag(); var highs := {}; for q: Array in all: highs[FOOT + Vector2i(q[0], q[1])] = q[2]
	for i in all.size():
		var c := top(all[i]); var cell := FOOT + Vector2i(all[i][0], all[i][1]); var t := 0.93 + rng.randf() * 0.13; var tint := Color(t, t, t * 1.01); var code := 0
		for d in 6: code |= (Brow.UP if highs.get(Hex.next(cell, d), -99.0) > all[i][2] else Brow.DEEP) << (3 * d)          # no two of these rocks are equally high: every side falls or rises
		var round_ := float(Brow.MARK + code); var drop := func(d: int) -> int: return clampi(roundi((all[i][2] - highs.get(Hex.next(cell, posmod(d, 6)), -99.0)) / Hex.LEVEL), 0, 31)
		put.call("core", Vector3(c.x, -2.7, c.z), 0.0, High.SEAM[1] * Color(0.30, 0.30, 0.38), 1.0, c.y + 2.7 - 0.15, round_, 0.84); put.call("slab_h", c, 0.0, High.GRANITE.srgb_to_linear() * tint, 64.0, 1.0, round_)
		for d in 6:
			if code >> (3 * d) & 7 != Brow.DEEP: continue
			var yaw := Hex.dir_yaw(d); var at := Hex.LEVEL; var z := float(9 << 5 | drop.call(d - 1) << 10 | drop.call(d + 1) << 15); put.call("cliffrock_1", c, yaw, tint, z, 1.0, round_)
			while at < c.y + 2.0: put.call("cliffrock_3", c - Vector3(0, at, 0), yaw, tint, z + roundi((at + 1.4) / 2.1), 1.0, round_); at += 2.1
		if i > 4 and rng.randf() < 0.5: put.call("moss_" + "abcd"[rng.randi() % 4], c, rng.randf() * TAU, Color.WHITE)
	for k: String in lists:
		var l: Array = lists[k]; var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = Board.form(k); mm.instance_count = l.size()
		for i in l.size(): mm.set_instance_transform(i, l[i][0]); mm.set_instance_color(i, l[i][1]); mm.set_instance_custom_data(i, Color(0, l[i][3], l[i][2], High.KIND.get(k.get_slice("_", 0), 0.0)))
		mi.multimesh = mm; mi.material_override = g.board.tile_mat; add_child(mi)
## The others stand in the shadow meanwhile.
var dimmed: Node3D = null
var shade: StandardMaterial3D
func dim(who: Node3D) -> void:
	if who == dimmed and (who == null or men.size() == get_meta("dims", 0)): return
	dimmed = who; set_meta("dims", men.size()); if shade == null: shade = StandardMaterial3D.new(); shade.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; shade.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; shade.albedo_color = Color(0.13, 0.08, 0.22, 0.52)
	for id: String in men: Models.overlay(men[id], shade if who and men[id] != who else null)
## The mouse or the keys came to him: he raises his weapon.
func choose(id: String) -> void:
	if id == chosen: return
	var first := chosen == ""; chosen = id; if first or still or not men.has(id): return
	g.pose(men[id], "cast"); var p := Models.anim(men[id]); if p and p.has_animation("idle"): p.clear_queue(); p.queue("idle")
func fly(page: String) -> void:
	if page == to: return
	if not still: g.sfx.play("breath", -19.0, 0.55)          # air passes by
	from = eye.duplicate(); to = page; way = 1.0 if still else 0.0
func _process(dt: float) -> void:
	var real := minf(dt / maxf(Engine.time_scale, 0.001), 0.05); clock += real
	if way < 1.0: way = minf(1.0, way + real / 1.5)
	var k := 1.0 if still else 1.0 - exp(-real * 7.0); var who: Node3D = men.get(chosen) if to == "people" else null
	for id: String in men: var home := spot(PLACE.get(id, 0)); var e: Vector3 = EYES.people[0] - home; e.y = 0.0; men[id].position = men[id].position.lerp(home + (e.normalized() * 0.75 if men[id] == who else Vector3.ZERO), k)
	dim(who)
	lamp.light_energy = lerpf(lamp.light_energy, 0.9 if who else 2.6, k); beam.light_energy = lerpf(beam.light_energy, {"tollkeeper": 5.0, "admiral": 1.3}.get(chosen, 2.8) if who else 0.0, k)          # the Toll Keeper is all dark cloth, the Admiral pale skin
	if who: beam.position = beam.position.lerp(who.position + Vector3(-0.5, 2.5, 2.0), k)
	if not still: for i in mists.size(): mists[i].position.x = mists[i].get_meta("at").x + sin(clock * 0.11 + i * 1.9) * 0.7
	if g.state != g.TITLE:
		out = 1.0 if still else minf(1.0, out + real / 1.5)
		if out >= 1.0: queue_free()
## The game has set its own camera: here it is taken over, or handed back while the first day begins.
func aim(cam: Camera3D) -> void:
	var k := smoothstep(0.0, 1.0, way); var a: Array = EYES[to]; eye = a.duplicate()
	if way < 1.0: for i in 3: eye[i] = lerp(from[i], a[i], k)
	var sway := Vector3(sin(clock * 0.13) * 0.55, sin(clock * 0.17) * 0.18, 0) if not still else Vector3.ZERO; var mine := Transform3D(Basis.IDENTITY, eye[0] + sway).looking_at(eye[1] + sway * 0.4)
	var h := smoothstep(0.0, 1.0, out); cam.transform = mine if h == 0.0 else mine.interpolate_with(cam.transform, h); cam.fov = lerpf(eye[2], cam.fov, h)
## The sun belongs between the two kings, also seen from here (Daylight.stand_discs).
func sun_way(e: Vector3) -> float:
	var k: Array = g.scenery.kings; if k.size() < 2: return 0.0          # another land without them
	var m: Vector3 = (k[0].global_position + k[1].global_position) / 2.0; return rad_to_deg(atan2(m.x - e.x, e.z - m.z))
