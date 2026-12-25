extends Deed
## Sky Whale: it lifts off its berth, glides over the thickest crowd in reach and lets itself fall. Everybody under it is hurt, stunned and pushed back a hexagon. Then it swims home through the air.
var calves := []              ## [where, seconds]: the calf drops a moment after its mother
var whale: Node3D
var tw: Tween
func dusk() -> void: calves.clear()
func aims() -> Foe: return t.thickest(g, t.splash())
func ready() -> bool:
	t.target = aims(); if t.target and seen(): dive.call_deferred(t.target)
	return t.target != null
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f == null: return
	drop(f.at, 1.0); if num("calf") > 0.0: calves.append([f.at, 0.5])
func drop(at: Vector3, share: float) -> void:
	for q: Foe in g.foes.duplicate():
		if q.dead or Tide.flat(q.at, at) > t.splash() or not Traits.meets(t, q): continue
		strike(q, t.dmg() * share); if q.dead or share < 1.0: continue
		Tide.throw_back(g, q, num("push")); Blows.hold(q, t.stagger() * (0.5 if Tide.big(q) else 1.0), true)
	if not seen(): return
	var p := Vector3(at.x, Flight.ground(g, Hex.at(at.x, at.z)), at.z); g.fx.dust(p, 22, 0.5, Color("d9e6e6")); g.fx.ring(p, Color(0.7, 0.95, 1.0, 0.9), t.splash(), 0.45); g.fx.chips(p, Color("9fd8e0"), 14); g.fx.shake = maxf(g.fx.shake, 0.14 * share); g.sfx.play("quake", -5, 0.8 if share == 1.0 else 1.3)
func step(dt: float) -> void: for x: Array in calves.duplicate(): x[1] -= dt; if x[1] <= 0.0: calves.erase(x); drop(x[0], num("calf"))
## What one sees: the part Whale of its model leaves the berth, hangs over them, falls at the moment of the blow and comes home. With no such part yet nothing flies.
func dive(f: Foe) -> void:
	if not is_instance_valid(whale): whale = t.model.find_child("Whale", true, false) as Node3D if t.model else null
	if whale == null or not is_instance_valid(f): return
	if not whale.has_meta("rest"): whale.set_meta("rest", whale.position)
	if tw: tw.kill()
	var wind: float = t.d.wind; var rest: Vector3 = whale.get_meta("rest"); var up: Node3D = whale.get_parent(); var to := up.to_local(f.at); var over := to + Vector3(0, 4.6, 0); var a := over - rest; var yaw := Hex.yaw(Vector2(a.x, a.z)) - Hex.yaw(Vector2(-0.866, -0.5))          # at rest its snout looks along its berth, north of west
	tw = t.create_tween(); tw.tween_property(whale, "position", over, wind * 0.72).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); tw.parallel().tween_property(whale, "rotation:y", yaw, wind * 0.4)
	tw.tween_property(whale, "position", to + Vector3(0, 0.1, 0), wind * 0.28).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); tw.tween_interval(0.35)
	tw.tween_property(whale, "position", rest + Vector3(0, 2.4, 0), 1.5).set_trans(Tween.TRANS_SINE); tw.parallel().tween_property(whale, "rotation:y", 0.0, 1.5); tw.tween_property(whale, "position", rest, 0.6).set_trans(Tween.TRANS_SINE)
func dawn() -> void: calves.clear()
