extends Deed
## Giant Slingshot: one round stone flies straight at the first enemy in its row and jumps on to whoever is nearest and has not been hit by it, up to four times. Off somebody who lies, stands held, or has only just got up again (Swinging Log, soldiers, ice) it jumps farther.
const HOP := 2.9              ## how far it jumps,
const FAR := 1.75             ## and so much farther off one who lies or stands fast
const PACE := 15.0
var stones := []              ## on their way: Stone
class Stone:
	var from: Vector3; var to: Vector3; var foe: Foe; var k := 0.0; var secs := 0.1; var nr := 0; var hit := {}; var dmg := 0.0; var high := 0.0; var node: Node3D
func dusk() -> void: sweep()
func dawn() -> void:
	for x: Stone in stones: if is_instance_valid(x.node): g.fx.dust(x.node.position, 5, 0.22)
	sweep()
func gone() -> void: sweep()
func sweep() -> void:
	for x: Stone in stones: if is_instance_valid(x.node): x.node.queue_free()
	stones.clear()
func fires(f: Foe) -> void:
	var l := all_in_reach(true); if f == null or not t.cells.has(f.cell): f = aims()
	if f == null: return
	l.erase(f); l.sort_custom(func(a, b): return a.progress() < b.progress()); var on := [f]; if l: on.append(l[0])
	for i in int(num("stones")):
		var x := Stone.new(); x.dmg = t.dmg(); x.from = t.eye(); if i: x.from += Vector3(t.front().y, 0, -t.front().x) * 0.4 * i
		if seen(): x.node = stone(); t.add_child(x.node); x.node.top_level = true; x.node.position = x.from
		aim(x, on[i % on.size()], 0.05); var s: Vector3 = t.start(); x.secs = maxf(0.08, Vector2(x.to.x - s.x, x.to.z - s.z).length() / PACE); stones.append(x)          # as long on its way however the sling hangs
	if seen(): g.sfx.play("whirl", -10, 0.8); g.sfx.play("lob", -11, 1.3); g.fx.dust(t.eye(), 4, 0.2)
func aim(x: Stone, f: Foe, high: float) -> void: x.foe = f; x.to = f.chest(); x.k = 0.0; x.secs = maxf(0.08, Vector2(x.to.x - x.from.x, x.to.z - x.from.z).length() / PACE); x.high = high * x.from.distance_to(x.to); trail(x)
## The way of each jump, drawn behind the stone: one sees whom it takes, one after the other.
func trail(x: Stone) -> void:
	if not seen(): return
	var pts := []; for i in 7: var k := i / 6.0; pts.append(x.from.lerp(x.to, k) + Vector3(0, sin(k * PI) * x.high, 0))
	g.fx.streak(pts, Color(1.0, 0.93, 0.76, 0.75), 0.26, x.secs, 0.45)
func step(dt: float) -> void:
	for x: Stone in stones.duplicate():
		x.k += dt / x.secs; var here: bool = is_instance_valid(x.foe) and not x.foe.dead and x.foe in g.foes; if here: x.to = x.foe.chest()
		if seen() and is_instance_valid(x.node): var k := minf(x.k, 1.0); x.node.position = x.from.lerp(x.to, k) + Vector3(0, sin(k * PI) * x.high, 0); x.node.rotate_object_local(Vector3.RIGHT, -dt * 14.0)
		if x.k >= 1.0: lands(x, here)
func lands(x: Stone, here: bool) -> void:
	var fast := false
	if here:
		var f: Foe = x.foe; fast = f.frozen > 0.0 or f.woes.get("free", 0.0) > 0.0 or is_instance_valid(f.duel) and f.duel.hp > 0.0; x.hit[f.get_instance_id()] = true; strike(f, x.dmg * pow(num("keeps"), x.nr))
		if seen(): g.fx.jolt(f, Vector2(x.to.x - x.from.x, x.to.z - x.from.z), 0.2, 0.55, 0.32); g.fx.sparks(x.to, Color(1, 0.95, 0.8), 5, 3.0, 0.18); g.fx.ring(x.to, Color(1.0, 0.95, 0.8, 0.6), 0.55, 0.22); g.sfx.play("hit", -10, 0.8 + 0.12 * x.nr)
	var next: Foe = null; var least := HOP + (FAR * num("lying") if fast else 0.0)
	if x.nr < int(num("hops")):
		for f: Foe in g.foes:
			if f.dead or x.hit.has(f.get_instance_id()) or not Traits.may(t, f): continue
			var d := Vector2(f.at.x - x.to.x, f.at.z - x.to.z).length(); if d < least: least = d; next = f
	if next: x.nr += 1; x.from = x.to; aim(x, next, 0.42); return
	stones.erase(x); if is_instance_valid(x.node): g.fx.dust(x.to - Vector3(0, 0.3, 0), 5, 0.22); g.fx.chips(x.to, Color("b9b4a8"), 6); x.node.queue_free()
func stone() -> Node3D:
	if ResourceLoader.exists("res://assets/towers/proj_round_stone.glb"): return Models.make("towers", "proj_round_stone")
	var n := Node3D.new(); var m := MeshInstance3D.new(); m.mesh = g.fx.sphere; m.material_override = g.fx.matte(Color("cfc8b8")); m.scale = Vector3.ONE * 0.6; n.add_child(m); return n
