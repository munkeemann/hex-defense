extends Deed
## Wild Hives: a swarm flies to one enemy and stays on him until he drops, also where the hives do not reach. Then it takes the next, from where it is: one in reach of the hives, or whoever is close by (Long Hunt).
class Swarm:
	var f: Foe
	var at := Vector2.ZERO
	var next := 0.0
	var on := 0.0          ## seconds on this one
	var show: Node3D
var out: Array[Swarm] = []
func home() -> Vector2: return Vector2(t.position.x, t.position.z)
func dusk() -> void:
	for x in out: if is_instance_valid(x.show): x.show.queue_free()
	out.clear()
func dawn() -> void:
	for x in out: if is_instance_valid(x.show): x.show.home(t)
	out.clear()
func ready() -> bool: return false          # it needs no order: the swarms fly by themselves
## The nearest to the gate whom no other swarm of these hives hunts; if there is nobody else, the same one.
func prey(x: Swarm, from: Variant = null) -> Foe:
	var l := all_in_reach(true)
	if from != null and num("hunt") > 0.0: var near: Array = g.foes.filter(func(f: Foe) -> bool: return not f.dead and Traits.may(t, f) and Hex.dist(f.cell, from) <= int(num("hunt"))); if near: l = near
	var free := l.filter(func(f): return not out.any(func(q): return q != x and q.f == f)); return Grove.first_(free, Grove.first_(l))
func step(dt: float) -> void:
	if g.state != g.NIGHT: return
	while out.size() < t.many(): var n := Swarm.new(); n.at = home(); out.append(n)
	for x in out: fly(x, dt)
func fly(x: Swarm, dt: float) -> void:
	if x.f and (not is_instance_valid(x.f) or x.f.dead or not x.f in g.foes): var last: Variant = x.f.cell if is_instance_valid(x.f) else null; x.f = prey(x, last); x.on = 0.0
	elif x.f == null: x.next -= dt; if x.next > 0.0: return
	if x.f == null: x.f = prey(x); x.on = 0.0
	if x.f == null: x.next = 0.05; if x.at != home(): x.at = home(); if is_instance_valid(x.show): x.show.home(t)
	if x.f == null: return
	if seen() and not is_instance_valid(x.show): x.show = Grove.Bees.new(); x.show.g = g; g.add_child(x.show); x.show.global_position = t.eye()
	var to := Vector2(x.f.at.x, x.f.at.z); x.at = x.at.move_toward(to, num("fly") * dt); if is_instance_valid(x.show): x.show.to(x.f, x.at)
	x.next -= dt; if x.at.distance_to(to) > 0.35: x.next = maxf(x.next, 0.0); return
	x.on += dt; if x.next > 0.0: return
	x.next += t.wait(); strike(x.f, t.dmg() * (1.0 + minf(num("grudge"), 0.1 * floorf(x.on)) if num("grudge") > 0.0 else 1.0))
