class_name Models
## Loads the Blender models and gives them the game's shared materials (by the names the modelling kit uses).
static var _scenes := {}
static var _mats := {}
static var _flags := {}              ## scene path -> the first piece of each of its flags: they fly larger than they were made (House.FLY)
static var _light := {}              ## scene path -> its parts too small or too bright to throw a shadow anybody would see
const GLOWS := {"window": [Color("ffb84d"), 1.0], "fire": [Color("ff7a1f"), 3.2], "ember": [Color("ff3c14"), 3.0], "magic": [Color("3fa9ff"), 3.4], "frost": [Color("86dcff"), 1.5], "lich": [Color("36ff92"), 3.4], "eye": [Color("ffc82e"), 2.2], "eye_red": [Color("ff2f20"), 2.6], "mana": [Color("3a9cff"), 2.6], "white": [Color("fff4e0"), 2.0]}

static func mat(n: String) -> Material:
	n = n.get_slice(".", 0)
	if _mats.has(n): return _mats[n]
	if n == "glow_window": var wm := ShaderMaterial.new(); wm.shader = load("res://shaders/window.gdshader"); wm.set_shader_parameter("glow", GLOWS.window[0]); _mats[n] = wm; return wm
	var m := StandardMaterial3D.new()
	if n.begins_with("glow_"):
		var g: Array = GLOWS.get(n.substr(5), GLOWS.magic)
		m.albedo_color = g[0]; m.emission_enabled = true; m.emission = g[0]; m.emission_energy_multiplier = g[1]
	else:
		m.vertex_color_use_as_albedo = true
		var metal := n.ends_with("metal")
		m.roughness = 0.36 if metal else 0.82
		m.metallic = 0.65 if metal else 0.0
		m.metallic_specular = 0.55 if metal else 0.35
		m.rim_enabled = true; m.rim = 0.22; m.rim_tint = 0.6
	_mats[n] = m
	return m
## Magic, ice and embers burn brighter at night (windows light themselves: window.gdshader); the low sun puts a golden rim on everything built or walking, the moon a silver one.
static func set_night(n: float, low := 0.0) -> void:
	var moon := maxf(smoothstep(0.55, 1.0, n), low)
	for k: String in ["vc", "metal", "unit_vc", "unit_metal"]: var m := mat(k) as StandardMaterial3D; var live := k.begins_with("unit_"); m.rim = lerpf(0.22, (1.0 if live else 0.6) * lerpf(1.0, 0.6, low), moon); m.rim_tint = lerpf(0.6, 0.25 if live else 0.5, moon)
	House.night(lerpf(0.22, 0.6 * lerpf(1.0, 0.6, low), moon), lerpf(0.6, 0.5, moon))
	for k in ["magic", "frost", "mana", "fire", "ember", "lich"]:
		(mat("glow_" + k) as StandardMaterial3D).emission_energy_multiplier = GLOWS[k][1] * lerpf(0.8, 1.35, n) * lerpf(1.0, 0.15 if k in ["mana", "frost", "magic"] else 0.7, low)

static func scene(folder: String, n: String) -> PackedScene:
	var path := "res://assets/%s/%s.glb" % [folder, n]
	if not _scenes.has(path):
		var s: PackedScene = load(path) if ResourceLoader.exists(path) else null
		_scenes[path] = s
		if s:
			var t := s.instantiate(); _light[path] = []; _flags[path] = []; var built := (folder in ["towers", "upgrades"] and not n.begins_with("proj_") or folder == "terrain" and Data.WORKS.has(n)) and not "--oldlook" in OS.get_cmdline_user_args()          # the colours of its house
			for mi: MeshInstance3D in t.find_children("*", "MeshInstance3D", true, false):
				var box := mi.mesh.get_aabb().size; var first := mi.mesh.surface_get_material(0)
				if folder != "terrain" and (box.length() < 0.5 or first and first.resource_name.begins_with("glow")): _light[path].append(t.get_path_to(mi))
				if built and House.flag(mi.name) and not House.flag(mi.get_parent().name): _flags[path].append(t.get_path_to(mi))
				for i in mi.mesh.get_surface_count():
					var old := mi.mesh.surface_get_material(i)
					var k := (old.resource_name if old else "vc").get_slice(".", 0); mi.mesh.surface_set_material(i, House.mat(k, n, mi.name) if built and k in ["vc", "metal"] else mat("unit_" + k if folder == "units" and k in ["vc", "metal"] else k))      # creatures get their own, for a stronger moon rim
			for p: AnimationPlayer in t.find_children("*", "AnimationPlayer", true, false):
				for a in p.get_animation_list():
					if a in ["idle", "walk", "work"]: p.get_animation(a).loop_mode = Animation.LOOP_LINEAR
			t.free()
	return _scenes[path]
static func make(folder: String, n: String) -> Node3D:
	var s := scene(folder, n)
	if s:
		var t := s.instantiate()
		for p in _light.get(s.resource_path, []): t.get_node(p).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for p in _flags.get(s.resource_path, []): t.get_node(p).scale = Vector3.ONE * House.FLY
		return t
	var r := Node3D.new(); var m := MeshInstance3D.new(); var b := CylinderMesh.new()   # stand-in until the model exists
	b.top_radius = 0.2; b.bottom_radius = 0.4; b.height = 1.0; m.mesh = b; m.position.y = 0.5; r.add_child(m); return r
static func mesh(folder: String, n: String) -> Mesh:
	var s := scene(folder, n)
	if s:
		var t := s.instantiate(); var l := t.find_children("*", "MeshInstance3D", true, false); var m: Mesh = l[0].mesh if l else null
		t.free(); return m
	var c := CylinderMesh.new(); c.top_radius = 0.98; c.bottom_radius = 0.98; c.height = 0.04; c.radial_segments = 6
	return c
static func anim(n: Node) -> AnimationPlayer:
	var l := n.find_children("*", "AnimationPlayer", true, false)
	return l[0] if l else null
static func overlay(n: Node, m: Material) -> void:
	for g: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): g.material_overlay = m
static func icon(n: String) -> Texture2D:
	var p := "res://assets/icons/icon_%s.png" % n
	return load(p) if ResourceLoader.exists(p) else null
