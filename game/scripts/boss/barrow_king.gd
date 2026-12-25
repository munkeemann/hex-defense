extends RefCounted
## The Barrow King (trick: mist, Kings.mist). What one sees of it: the cold lantern on the prow of his ship, and mist that wells out under it and stays behind on the road.
const Rim := preload("res://scripts/boss/rim.gd")
const KEEL := 1.22          ## how far the ship comes down to lie in the water
const COLD := Color("7fd4ff")
static func begin(g: Node3D, f: Foe) -> void:
	f.gait = 0.48; if g.quiet or f.bare: return
	Rim.give(f, Color(0.22, 0.52, 0.80))
	var l: OmniLight3D = null; for n in f.get_children(): if n is OmniLight3D: l = n          # the Lich's own light, he has none of it
	if not l: l = OmniLight3D.new(); f.add_child(l)
	l.light_color = COLD; l.light_energy = 3.0; l.omni_range = 6.5; l.reparent(f.model, false); l.position = Vector3(0, 2.3, -1.25); f.court.lamp = l          # where the lantern hangs
static func fell(g: Node3D, f: Foe) -> void: if not g.quiet and f.court.has("lamp"): f.create_tween().tween_property(f.court.lamp, "light_energy", 0.5, 0.9)          # the lantern goes down
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if g.quiet or not f.court.has("lamp"): return
	var deep: bool = g.w.h.get(f.cell, 0) <= -2; var down: float = f.court.get("down", 0.0)          # like the Lich he crosses deep water: there his bearers go under and the ship swims
	if deep or down > 0.0:
		down = move_toward(down, float(deep), dt * 1.4); f.court.down = down; f.model.position.y = -KEEL * smoothstep(0.0, 1.0, down)
		for n in f.model.find_children("Mourn*", "", true, false) + f.model.find_children("Feet*", "", true, false): if n is Node3D: n.visible = down < 0.85
	f.court.t = f.court.get("t", 0.0) + dt; f.court.lamp.light_energy = 3.0 + 0.8 * sin(f.court.t * 2.1); f.court.fog = f.court.get("fog", 0.0) - dt; if f.court.fog > 0.0: return
	f.court.fog = 0.30; g.fx.burst(f.position + Vector3(0, 0.25, 0), g.fx.quad, g.fx.additive(Color(0.42, 0.62, 0.80, 0.16)), 3, 0.7, 2.4, 1.9, 1.0, 0.05, 90.0, 0.8)
