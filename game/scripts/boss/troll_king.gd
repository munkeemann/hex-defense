extends RefCounted
## The Troll King (trick: heal, Kings.heal). What one sees of it: the runes on the standing stones of his back are dark as long as he is hit, and burn green while he heals.
const Rim := preload("res://scripts/boss/rim.gd")
static func begin(g: Node3D, f: Foe) -> void:
	f.gait = 0.67; if g.quiet or f.bare: return
	Rim.give(f, Color(0.42, 0.62, 0.22))
	var r := f.model.find_child("Runes", true, false) as MeshInstance3D; if not r: return
	var m := StandardMaterial3D.new(); m.albedo_color = DARK; m.emission_enabled = true; m.emission = Color("4dff7a"); m.emission_energy_multiplier = 0.0; f.court.runes = m; f.court.lit = 0.0
	for i in r.mesh.get_surface_count(): r.set_surface_override_material(i, m)
const DARK := Color("33473c")
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if g.quiet or not f.court.has("runes"): return
	var on: bool = f.court.calm >= Kings.TRICKS.heal.wait and f.hp < f.full and not f.at_gate; f.court.lit = move_toward(f.court.lit, float(on), dt * (1.6 if on else 5.0)); var k: float = f.court.lit; var m: StandardMaterial3D = f.court.runes
	m.albedo_color = DARK.lerp(Color("8dffa6"), k); m.emission_energy_multiplier = k * (3.4 + 1.2 * sin(f.court.calm * 5.0))
