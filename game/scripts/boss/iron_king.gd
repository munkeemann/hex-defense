extends RefCounted
## The Iron King (trick: harden, Kings.felt). What one sees of it: every seam of his plates and all seven swords take the color of the kind of tower he is hard against.
const Rim := preload("res://scripts/boss/rim.gd")
static func begin(g: Node3D, f: Foe) -> void:
	f.gait = 0.77; if g.quiet or f.bare: return
	Rim.give(f, Color(0.34, 0.46, 0.72))
	var m := StandardMaterial3D.new(); m.emission_enabled = true; f.court.seams = m; f.court.tone = EMBER; f.court.lit = 1.0; paint(m, EMBER, 1.0)
	for n: MeshInstance3D in f.model.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count(): if n.mesh.surface_get_material(i) == Models.mat("glow_ember"): n.set_surface_override_material(i, m)
const EMBER := Color("c81c10")          ## nobody has made him hard yet
## The color of each way of striking: wood and string green, blades white, stones tan, cold pale blue, lightning blue, fire orange, holy light yellow, all else violet.
const TONES := {"arrow": "62e04c", "pierce": "62e04c", "volley": "62e04c", "melee": "eef4ff", "axe": "eef4ff", "summon": "eef4ff", "ball": "d9a468", "quake": "d9a468", "frost": "86dcff", "bolt": "3f6dff", "blast": "ff6f12", "rocket": "ff6f12", "vent": "ff6f12", "lava": "ff6f12", "flame": "ff6f12", "pour": "ff6f12", "spit": "ff6f12", "beam": "ffe34a"}
static func paint(m: StandardMaterial3D, c: Color, k: float) -> void: m.albedo_color = c; m.emission = c; m.emission_energy_multiplier = 1.3 + 3.0 * k
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if g.quiet or not f.court.has("seams"): return
	var want := EMBER; if f.court.hard != "": want = Color(TONES.get(Data.TOWERS[f.court.hard].get("kind", ""), "b06aff"))
	if want != f.court.get("want", EMBER): f.court.want = want; f.court.lit = 1.6
	f.court.lit = move_toward(f.court.lit, 0.35, dt * 0.8); f.court.tone = f.court.tone.lerp(want, minf(1.0, dt * 6.0)); paint(f.court.seams, f.court.tone, f.court.lit)
