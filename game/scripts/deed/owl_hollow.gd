extends Deed
## Owl Hollow: one of the two owls leaves the hollow and dives. The stealthed first, they take most; else whoever is nearest to the gate.
var out := []                 ## [enemy, seconds until she is there]
func dusk() -> void: out.clear()
func aims() -> Foe: return Grove.first_(all_in_reach(true).filter(func(f): return f.sneaks), Grove.first_(all_in_reach(true)))
func worth(f: Foe, n: float) -> float: return n * (num("sneaks") if f.sneaks else 1.0)
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f == null: return
	out.append([f, 0.28]); if seen(): Grove.Dive.send(self, f, 0.28)
func step(dt: float) -> void:
	for x: Array in out.duplicate():
		x[1] -= dt; if x[1] > 0.0: continue
		out.erase(x); if not is_instance_valid(x[0]) or x[0].dead: continue
		strike(x[0]); if seen(): g.fx.burst(x[0].chest(), g.fx.sphere, g.fx.matte(Color("8a6238")), 5, 2.2, 0.7, 0.10, 1.0, -1.2); g.fx.flash(x[0].chest(), Color(1.0, 0.9, 0.7), 0.9, 0.12); g.sfx.play("hit", -12, 0.8)
