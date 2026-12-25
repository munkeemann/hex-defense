extends Deed
## Whirlpool Ring: the water inside it spins, and whoever walks near is dragged back along his road to the last of them: a crowd becomes one knot, right for everything with a splash. A lone one is dragged back one hexagon. Its water never leaves its stone rim.
var swirl: Node3D
var pace := 0.7
func walks(f: Foe) -> bool: return not f.air or f.pulled
func prey() -> Array: return all_in_reach().filter(func(f): return walks(f) and Tide.loose(f))
func aims() -> Foe: var l := prey(); return l[0] if l else null
func fires(_f: Foe) -> void:
	var last := 0.0; for f: Foe in prey(): last = maxf(last, f.progress())
	var l := all_in_reach().filter(walks)
	for f: Foe in l:
		strike(f); if f.dead: continue
		if num("wet") > 0.0: Tide.soak(f, num("wet"))
		Tide.throw_back(g, f, clampf(last - f.progress(), 1.0, num("pull"))); Blows.hold(f, t.stagger(), true)
	if not seen(): return
	pace = 7.0; g.sfx.play("whirl", -9, 0.55); g.fx.ring(t.position + Vector3(0, 0.3, 0), Color(0.45, 0.92, 0.95, 0.8), 1.75 * (t.base_range() + 0.4), 0.5)
	for f: Foe in l.slice(0, 12): var a := f.position + Vector3(0, 0.25, 0); g.fx.streak([a, a.lerp(t.position, 0.12) + Vector3(0, 0.2, 0), a.lerp(t.position, 0.26) + Vector3(0, 0.1, 0)], Color(0.6, 0.95, 1.0, 0.8), 0.09, 0.2, 0.25)
func step(dt: float) -> void:
	if not seen(): return
	if not is_instance_valid(swirl): swirl = t.model.find_child("Swirl", true, false) as Node3D if t.model else null
	pace = move_toward(pace, 0.7, dt * 5.0); if swirl: swirl.rotation.y -= pace * dt
