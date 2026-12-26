extends Deed
## Roost Tree: all its ravens leave together, each for a flyer of its own, peck once and come home. If the castle has paid at dusk, three more sit in the tree that night. Flyers first; if none is there, they pick at whoever walks by, at a quarter of that.
const FLY := 0.055            ## seconds for each unit of the way
var out := []                 ## on their way: [enemy, seconds left, damage, the bird]
var plucked := 0              ## flyers felled tonight
static var bird := {}
func placed(_new: bool) -> void: dress()
func dusk() -> void: home(); plucked = 0
func dawn() -> void: home(); paid = false; dress()
func gone() -> void: home()
func home() -> void:
	for x: Array in out: if is_instance_valid(x[3]): x[3].queue_free()
	out.clear()
func ravens() -> int: return t.many() + (int(num("dusk")) if paid else 0)
func prey(f: Foe) -> bool: return f.air or num("ground") > 0.0
func aims() -> Foe:
	var l := all_in_reach(true).filter(prey); var up := l.filter(func(f): return f.air); if up: l = up
	var o: Foe = null; for f: Foe in l: if o == null or f.progress() < o.progress(): o = f
	return o
func worth(f: Foe, n: float) -> float: return n if f.air else n * num("ground")
## Flyers first, whoever is nearest to the castle first; no more birds for one than he needs, those left over help.
func fires(_f: Foe) -> void:
	dress(); var l := all_in_reach(true).filter(prey); if l.is_empty(): return
	l.sort_custom(func(a, b): return a.air and not b.air or a.air == b.air and a.progress() < b.progress()); var n := ravens(); var sent := 0
	for f: Foe in l:
		var need: int = ceili(f.hp / maxf(1.0, t.dmg() * (t.law.get("vs", {}).get("air", 1.0) if f.air else num("ground")))); for k in mini(need, n - sent): send(f, sent); sent += 1
		if sent >= n: break
	var i := 0
	while sent < n: send(l[i % l.size()], sent); sent += 1; i += 1
	if seen(): g.sfx.play("arrow", -15, 0.6); g.fx.sparks(t.eye(), Color("3a3350"), 8, 2.4, 0.2)
func send(f: Foe, i: int) -> void:
	var from := t.position + Vector3(0, 2.4, 0); var secs := 0.12 + from.distance_to(f.chest()) * FLY + i * 0.05; var n: Node3D = null
	if seen(): var limb := t.model.find_child("Muzzle%d" % (i % 3 + 1), true, false) as Node3D; n = fledge(limb.global_position + Vector3(0, 0.25 * (i / 3), 0) if limb else from + Vector3(cos(i * 2.1) * 0.9, 0.2 * (i % 3), sin(i * 2.1) * 0.9))
	out.append([f, secs, t.dmg(), n])
func step(dt: float) -> void:
	for x: Array in out.duplicate():
		var f: Variant = x[0]; var left: float = x[1]; x[1] -= dt; var alive: bool = is_instance_valid(f) and not f.dead and f in g.foes
		if is_instance_valid(x[3]) and alive: var n: Node3D = x[3]; face(n, f.chest()); n.position = n.position.lerp(f.chest(), clampf(dt / maxf(left, dt), 0.0, 1.0))
		if x[1] > 0.0: continue
		out.erase(x); if is_instance_valid(x[3]): back_(x[3])
		if not alive: continue
		if num("clip") > 0.0 and f.air and not f.pulled and seen(): g.fx.label(f.chest() + Vector3(0, 0.6, 0), "Clipped!", Color("8ff0ff"), 30)
		if num("clip") > 0.0: Deed.pull_down(f, num("clip"))
		var was: bool = f.air; strike(f, x[2])
		if seen(): g.fx.sparks(f.chest(), Color("b48cff"), 6, 2.8, 0.18)
		if was and f.dead and num("loot") > 0.0: plucked += 1; if plucked % 2 == 0: give("silver", int(num("loot")), f.chest() + Vector3(0, 0.5, 0))
## Home again: only for the eye.
func back_(n: Node3D) -> void:
	var to := t.position + Vector3(0, 2.6, 0); face(n, to)
	var w := n.create_tween(); w.tween_property(n, "position", to, 0.5).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE); w.tween_callback(n.queue_free)
static func face(n: Node3D, to: Vector3) -> void: var d := to - n.position; if Vector2(d.x, d.z).length() > 0.15: n.look_at(to)
func fledge(at: Vector3) -> Node3D:
	if bird.is_empty(): bird.there = ResourceLoader.exists("res://assets/towers/proj_raven.glb")
	var n: Node3D
	if bird.there:
		n = Models.make("towers", "proj_raven"); for a: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false): if a.has_animation("fly"): a.play("fly")
	else: n = Node3D.new(); var m := MeshInstance3D.new(); var q := PrismMesh.new(); q.size = Vector3(0.7, 0.4, 0.1); m.mesh = q; m.rotation.x = -PI / 2.0; m.material_override = g.fx.matte(Color("2b2540")); n.add_child(m)
	n.top_level = true; t.add_child(n); n.position = at; return n          # a child of the tree: they go with it when a save is loaded in the middle of the night
func says() -> Array: return [["Fed tonight", "+%d ravens" % roundi(num("dusk"))]] if paid or pick > 0 else []
## The three that come for the castle's bread are only seen when it has paid.
func dress() -> void:
	if not seen() or not t.model: return
	for i in 3: var n := t.model.find_child("Dusk%d" % (i + 1), true, false) as Node3D; if n: n.visible = paid
