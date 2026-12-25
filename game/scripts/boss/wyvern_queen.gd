extends RefCounted
## The Wyvern Queen (trick: drop, Kings.drop). What one sees of it: the cage under her claws is full of orcs until she lets them down; then it swings empty and has no floor.
const Rim := preload("res://scripts/boss/rim.gd")
static func begin(g: Node3D, f: Foe) -> void:
	f.high = 1.7          # her cage hangs far below her
	if not g.quiet and not f.bare: Rim.give(f, Color(0.62, 0.20, 0.34))
static func step(g: Node3D, f: Foe, _dt: float) -> void:
	if g.quiet or f.bare or not f.court.dropped or f.court.has("empty"): return
	f.court.empty = true; for n in ["Orcs", "Shut"]: var o := f.model.find_child(n, true, false) as Node3D; if o: o.visible = false
