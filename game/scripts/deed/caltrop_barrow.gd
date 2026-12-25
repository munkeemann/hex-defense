extends Deed
## Caltrop Barrow: tips iron spikes on a few hexagons of road, before the feet of whoever has the longest way through its reach. There they lie for a while, and whoever walks over them is hurt again with every step. Who is slowed takes longer over them; who stands stunned takes no step.
const STEP := 0.5             ## seconds from one step to the next
var lies := {}                ## hexagon -> seconds its spikes still lie there
var looks := {}               ## hexagon -> what one sees of them
var beat := 0.0
var giant := 0                ## loads with a Giant Caltrop nobody big has stepped on yet
func dusk() -> void: sweep()
func dawn() -> void:
	for v: Vector2i in looks.keys(): lift_(v)          # the last ones are trodden down, not gone at once
	sweep()
func gone() -> void: sweep()
func sweep() -> void:
	for n: Variant in looks.values(): if is_instance_valid(n): n.queue_free()
	looks.clear(); lies.clear(); beat = 0.0; giant = 0
## Who still has the longest way: his spikes hurt all who come behind him, too.
func aims() -> Foe:
	var o: Foe = null; for f: Foe in all_in_reach(true): if o == null or f.progress() > o.progress(): o = f
	return o
func ready() -> bool: t.target = aims(); return t.target != null and not spots(t.target).is_empty()
## The next hexagons of his way in reach, without those where enough spikes lie.
func spots(f: Foe) -> Array:
	var l := []; var n := int(num("patch"))
	for k in range(f.i, mini(f.i + 8, f.path.size() - 1)):
		var v: Vector2i = f.path[k]; if t.cells.has(v) and lies.get(v, 0.0) < 1.0 and not v in l: l.append(v); if l.size() == n: break
	return l
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f == null: return
	var l := spots(f); if l.is_empty(): return
	for v: Vector2i in l: lies[v] = num("lies"); lay(v)
	if num("stun") > 0.0: giant = 1
	if seen(): g.sfx.play("clank", -11, 1.25); g.sfx.play("crumble", -17, 1.5)
func step(dt: float) -> void:
	if lies.is_empty(): return
	for v: Vector2i in lies.keys(): lies[v] -= dt; if lies[v] <= 0.0: lies.erase(v); lift_(v)
	beat += dt; if beat < STEP: return
	beat -= STEP; var some := false
	for f: Foe in g.foes.duplicate():
		if f.dead or f.frozen > 0.0 or not lies.has(f.cell) or not Traits.meets(t, f): continue
		strike(f); some = true
		if seen(): g.fx.sparks(f.position + Vector3(0, 0.12, 0), Color(0.92, 0.95, 1.0), 3, 2.0, 0.13)
		if giant > 0 and f.size >= 1.5 and not f.dead and Deed.hold(f, num("stun")): giant = 0; if seen(): g.fx.jolt(f, Vector2(f.at.x - t.position.x, f.at.z - t.position.z), 0.3, 0.5, 0.4); g.fx.label(f.chest() + Vector3(0, 0.6, 0), "Ouch!", Color("ffe9a8"), 34); g.sfx.play("clank", -8, 0.8)
	if some and seen(): g.sfx.play("poke", -19, 1.4)
## What one sees: a scatter of black iron that falls on the road and is trodden into the ground at the end.
func lay(v: Vector2i) -> void:
	if not seen(): return
	if looks.has(v) and is_instance_valid(looks[v]): looks[v].queue_free()
	var n := Node3D.new(); t.add_child(n); n.top_level = true; n.global_position = g.board.over(v) + Vector3(0, 0.03, 0); n.rotation.y = (v.x * 5 + v.y * 3) % 6 * PI / 3.0; looks[v] = n
	if ResourceLoader.exists("res://assets/towers/proj_caltrops.glb"): n.add_child(Models.make("towers", "proj_caltrops"))
	else:
		for i in 11: var m := MeshInstance3D.new(); m.mesh = spike(); var a := i * 2.4; m.position = Vector3(cos(a), 0, sin(a)) * 0.24 * sqrt(i) + Vector3(0, 0.07, 0); m.rotation = Vector3(0.25 * sin(a), a, 0.25); n.add_child(m)
	n.scale = Vector3(0.3, 0.3, 0.3); var w := n.create_tween(); w.tween_property(n, "scale", Vector3.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); g.fx.dust(n.global_position, 5, 0.2); g.fx.ring(n.global_position, Color(0.85, 0.92, 1.0, 0.55), 0.85, 0.5); g.fx.sparks(n.global_position + Vector3(0, 0.15, 0), Color(0.85, 0.92, 1.0), 6, 2.2, 0.14)
func lift_(v: Vector2i) -> void:
	var n: Variant = looks.get(v); looks.erase(v); if not is_instance_valid(n): return
	var w: Tween = n.create_tween(); w.tween_property(n, "scale", Vector3(1, 0.05, 1), 0.4); w.tween_callback(n.queue_free)
static var _spike: Mesh
static func spike() -> Mesh:
	if not _spike: var c := CylinderMesh.new(); c.top_radius = 0.0; c.bottom_radius = 0.09; c.height = 0.24; c.radial_segments = 4; c.rings = 1; var m := StandardMaterial3D.new(); m.albedo_color = Color("4b4d57"); m.metallic = 0.5; m.roughness = 0.45; c.material = m; _spike = c
	return _spike
