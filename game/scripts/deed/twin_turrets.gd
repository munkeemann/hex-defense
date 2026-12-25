extends Deed
## Twin Turrets: two archers who listen. As soon as a tower near them strikes somebody in their reach, both shoot at the same one, on the road or in the sky. If nobody calls for a while they shoot by themselves, only slower.
var cry: Foe
var idle := 0.0
func dusk() -> void: cry = null; idle = 0.0
func dawn() -> void: cry = null
func can_hit(f: Foe) -> bool: return not f.dead and t.cells.has(f.cell) and Traits.may(t, f)
func called(_by: Tower, f: Foe) -> void:
	if can_hit(f) and (not is_instance_valid(cry) or not can_hit(cry) or f.progress() < cry.progress()): cry = f
func ready() -> bool:
	t.target = cry if is_instance_valid(cry) and can_hit(cry) else null
	if t.target == null and idle >= num("alone") * t.wait() / t.d.cd: t.target = t.nearest(g)
	return t.target != null
func fires(f: Foe) -> void:
	cry = null; if f == null: f = t.nearest(g)
	if f == null: return
	idle = 0.0; t.aims = []; for i in t.many():
		t.aims.append(f); g.loose("arrow", t.mouth(i), f, t.dmg(), t); g.shots[-1].dur = g.FLIGHT.arrow[1] * (t.position + Vector3(0, 1.8, 0)).distance_to(f.chest())          # as long on its way wherever the hand is that lets it go
	if seen(): g.sfx.play("arrow", -13)
func struck(f: Foe, _n: float) -> void: if num("low") > 0.0 and not f.dead: Deed.pull_down(f, num("low"))
func step(dt: float) -> void: idle += dt
