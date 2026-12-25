extends Deed
## Barrel Ramp: a barrel rolls straight ahead over the ground, runs down one after the other and bursts on the last one it finds in its way, or at the end of its way.
const PACE := 7.0             ## how far it rolls in a second
const THICK := 0.3            ## its radius
var rolls := []               ## the barrels on their way: Roll
class Roll:
	var gone := 0.0; var way := []; var far := 0.0; var hit := {}; var cells := {}; var dmg := 0.0; var node: Node3D
func dusk() -> void: sweep()
func dawn() -> void:
	for x: Roll in rolls: if is_instance_valid(x.node): g.fx.chips(x.node.position, Color("a97b46"), 12); g.fx.dust(x.node.position, 6, 0.3)          # nobody is left: it breaks where it is
	sweep()
func gone() -> void: sweep()
func sweep() -> void:
	for x: Roll in rolls: if is_instance_valid(x.node): x.node.queue_free()
	rolls.clear()
func lip() -> Vector2: return Hex.centre(t.foot[0])
func fires(_f: Foe) -> void:
	var from := lip(); var l: Array = t.cells.keys(); if l.is_empty(): return
	l.sort_custom(func(a, b): return Hex.centre(a).distance_squared_to(from) < Hex.centre(b).distance_squared_to(from))
	var x := Roll.new(); x.cells = t.cells; x.dmg = t.dmg(); x.far = Hex.centre(l[-1]).distance_to(from) + 0.7; rolls.append(x)
	if not seen(): return
	x.way = [Vector3(from.x, t.eye().y if t.muzzle else t.position.y + 0.6, from.y)] + l.map(func(v): return g.board.over(v) + Vector3(0, THICK, 0)); x.node = barrel(); t.add_child(x.node); x.node.top_level = true; place(x); g.sfx.play("lob", -9, 0.7); g.sfx.play("crumble", -15, 0.8)
func along(f: Foe) -> float: return (Vector2(f.at.x, f.at.z) - lip()).dot(t.front())
func step(dt: float) -> void:
	for x: Roll in rolls.duplicate():
		x.gone += PACE * dt; var ahead := false; var last: Foe = null; var l := []
		for f: Foe in g.foes:
			if f.dead or x.hit.has(f.get_instance_id()) or not x.cells.has(f.cell) or not Traits.meets(t, f): continue
			var s := along(f); if s > x.gone + 0.3: ahead = true
			elif s > x.gone - 1.2: l.append([s, f])
		l.sort_custom(func(a, b): return a[0] < b[0])
		for q: Array in l:
			var f: Foe = q[1]; x.hit[f.get_instance_id()] = true; if f.dead: continue
			last = f; strike(f, x.dmg); if not f.dead: Blows.hold(f, num("down"), true)
			if seen(): g.fx.jolt(f, t.front(), 0.45, 0.75, 0.42); g.fx.chips(f.chest(), Color("a97b46"), 5); g.sfx.play("hit", -10, 0.65)
		if seen() and is_instance_valid(x.node): place(x)          # (one that set off while nobody looked has no picture)
		if last and not ahead: burst(x, last.at)
		elif x.gone >= x.far: var e: Vector2 = lip() + t.front() * x.far; burst(x, Vector3(e.x, x.way[-1].y if x.way else 0.0, e.y))
## Staves and hoops fly, whoever stands there gets it. round = how far, in hexagons.
func burst(x: Roll, at: Vector3) -> void:
	rolls.erase(x); var r := 0.95 * Hex.S3 * (num("round") - 0.35); var v := Hex.at(at.x, at.z)
	for f: Foe in g.foes.duplicate(): if not f.dead and Vector2(f.at.x - at.x, f.at.z - at.z).length() <= r and Traits.meets(t, f): strike(f, x.dmg * num("burst"))
	if num("pitch") > 0.0: Blows.pools.get_or_add(v, {})[t.get_instance_id()] = [x.dmg * num("pitch"), 8, t]
	if not seen(): return
	if is_instance_valid(x.node): at = x.node.position; x.node.queue_free()
	g.fx.chips(at, Color("a97b46"), 16); g.fx.chips(at, Color("55585f"), 6); g.fx.dust(at, 9, 0.34); g.fx.ring(at - Vector3(0, THICK - 0.05, 0), Color(1.0, 0.86, 0.6, 0.6), r, 0.35); g.fx.shake = maxf(g.fx.shake, 0.05); g.sfx.play("burst", -9, 0.8)
	if num("pitch") > 0.0: g.fx.flash(at, Color(1.0, 0.55, 0.2), 1.6, 0.25); g.sfx.play("fire", -13)
## It turns about its own axis by just as much as it has rolled.
func place(x: Roll) -> void:
	var a := lip(); var i := 0; while i < x.way.size() - 2 and Vector2(x.way[i + 1].x, x.way[i + 1].z).distance_to(a) < x.gone: i += 1
	var p: Vector3 = x.way[i]; var q: Vector3 = x.way[mini(i + 1, x.way.size() - 1)]; var s := Vector2(p.x, p.z).distance_to(a); var e := Vector2(q.x, q.z).distance_to(a); var h := lerpf(p.y, q.y, clampf((x.gone - s) / maxf(e - s, 0.01), 0.0, 1.0)); var c := a + t.front() * x.gone
	x.node.position = Vector3(c.x, h, c.y); x.node.basis = Basis(Vector3.UP, Hex.yaw(t.front())) * Basis(Vector3.RIGHT, -x.gone / THICK)
func barrel() -> Node3D:
	if ResourceLoader.exists("res://assets/towers/proj_barrel.glb"): return Models.make("towers", "proj_barrel")
	var n := Node3D.new()
	for q: Array in [[0.0, 0.30, 0.62, "8a5a32"], [-0.2, 0.31, 0.06, "4b4d57"], [0.2, 0.31, 0.06, "4b4d57"]]: var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = q[1]; c.bottom_radius = q[1]; c.height = q[2]; c.radial_segments = 10; c.rings = 1; m.mesh = c; m.material_override = g.fx.matte(Color(q[3])); m.rotation.z = PI / 2.0; m.position.x = q[0]; n.add_child(m)
	return n
