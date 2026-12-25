extends Deed
## Locked Mausoleum: whoever falls in its reach stays down, and nobody in its reach is healed. Every few seconds something knocks inside, all locks snap shut and the chains in the ground jump taut: whoever walks there is held for a moment and bruised.
const IRON := Color("a3aec8")
var beat := 0.0
var cold := 0                 ## quarters of a second since the last bite of the candles
func dusk() -> void: beat = 0.0; cold = 0; laid = 0.0          # the ground may have been dug by day: the chains are laid anew
func walks(f: Foe) -> bool: return not f.air or f.pulled
func ready() -> bool:
	t.target = null; for f: Foe in all_in_reach(): if walks(f): t.target = f; break
	return t.target != null
func fires(_f: Foe) -> void:
	var l := all_in_reach().filter(walks)
	for f: Foe in l: strike(f); if not f.dead: Deed.hold(f, num("holds"))
	if not seen(): return
	var m := t.position + Vector3(0, 0.15, 0); var far := 1.75 * (t.base_range() + 0.5); g.fx.ring(t.position, Color(0.66, 0.76, 0.95, 0.9), far, 0.4); g.fx.shake = maxf(g.fx.shake, 0.04); g.sfx.play("chain", -8, 0.8); g.sfx.play("anvil", -18, 0.6)
	taut(m, far)
	for f: Foe in l.slice(0, 12): g.fx.chips(f.position + Vector3(0, 0.15, 0), IRON, 4)
func step(dt: float) -> void:
	beat -= dt; if beat > 0.0: return
	beat = 0.25; cold += 1; var l := all_in_reach(); if l.is_empty(): return
	if g.foes.any(func(f): return f.casts or f.rises > 0): for f: Foe in l: Deed.seal(f, 0.6); if num("mute") > 0.0 and f.casts: f.chant = 0.0          # the sign over their heads only on nights when it matters
	if num("drag") > 0.0: for f: Foe in l: if walks(f): Deed.slow(f, 1.0 - num("drag"), 0.5)
	if num("chill") > 0.0 and cold % 4 == 0:
		for f: Foe in l: if walks(f): strike(f, num("chill") * t.dmg() / t.d.dmg)
		if seen(): for f: Foe in l.slice(0, 8): g.fx.sparks(f.position + Vector3(0, 0.3, 0), Color("9fd0ff"), 3, 1.2, 0.16)
func fell(f: Foe, _by: Tower) -> void:
	if num("wreath") <= 0.0: return
	var n := int(num("wreath")); g.res.gold += n; g.stats.gold += n; if seen(): g.fx.coin(f.position + Vector3(0, 0.6, 0) + g.cam.global_basis.x * 1.1, n, false, g.zoom > 28)
## Six chains from the tomb to the edge of its reach jump out of the grass, hang taut for a moment and sink back. They lie on the ground as it is, over steps and cliffs.
static var link: TorusMesh
var chains: MultiMeshInstance3D
var laid := 0.0
func taut(m: Vector3, far: float) -> void:
	if link == null: link = TorusMesh.new(); link.inner_radius = 0.075; link.outer_radius = 0.155; link.rings = 8; link.ring_segments = 5
	if chains == null or laid != far:
		if chains: chains.queue_free()
		chains = MultiMeshInstance3D.new(); chains.top_level = true; t.add_child(chains); laid = far; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = link; var l := []
		for i in 6:
			var a := i * TAU / 6.0 + 0.3; var d := Vector3(cos(a), 0, sin(a)); var x := 1.3; var n := 0
			while x < far: var p := m + d * x; p.y = Flight.ground(g, Hex.at(p.x, p.z)) + 0.17; l.append(Transform3D(Basis(Vector3.UP, -a) * Basis(Vector3.RIGHT, PI / 2.0 * (n % 2)).scaled(Vector3(1.45, 1.0, 1.0)), p)); x += 0.31; n += 1
		mm.instance_count = l.size(); for i in l.size(): mm.set_instance_transform(i, l[i])
		chains.multimesh = mm; chains.material_override = g.fx.matte(IRON); chains.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	chains.visible = true; var w := chains.create_tween(); w.tween_property(chains, "position:y", 0.22, 0.07).from(-0.3).set_ease(Tween.EASE_OUT); w.tween_property(chains, "position:y", 0.02, 0.10); w.tween_interval(0.55); w.tween_property(chains, "position:y", -0.45, 0.35).set_ease(Tween.EASE_IN); w.tween_callback(chains.hide)
