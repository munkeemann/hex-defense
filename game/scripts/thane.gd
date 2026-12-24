class_name Thane
## The Red Thane's two powers, the rules and what one sees of them: the Powder Keg on their road (keg) and the War Drums among the towers (frenzy).
## What lies on the land stands in Game.kegs (cell -> {t, age, node}) and Game.drums ([{cell, t, beat, node}]); forge.gd calls in here.
const FUSE := 8.0             ## it goes off by itself after so many seconds
const LEAST := 0.5            ## and never before this, or nobody would have seen it stand there
const FIRE := Color(1.0, 0.56, 0.18)
const RED := Color(1.0, 0.26, 0.10)

# ------------------------------------------------------------------ the rules
static func why_not(g: Node3D, id: String, v: Vector2i) -> String:
	if id != "keg": return ""
	if v == g.w.land.gate or g.w.feat.get(v, "") == "portal": return "Not at a gate"
	if g.kegs.has(v): return "A keg stands here"
	if not g.their_way().has(v): return "Nobody left on this road" if g.roads_tonight().has(v) else "Only on their road"
	return ""
## Grows with the nights just as the star does (Game.star_dmg), from the damage in its own row.
static func keg_dmg(g: Node3D) -> float:
	var n: float = Data.POWERS.keg.dmg; return (n * 0.5 * (1.0 + g.tough()) if g.run else n) * Skills.number(g, "keg_dmg", 1.0)
static func keg_wide(g: Node3D) -> int: return 1 + int(Skills.number(g, "keg_wide", 0.0))
static func near() -> int: return Data.POWERS.frenzy.near
## Do these drums reach that tower? One hexagon of its ground is enough.
static func hears(t: Tower, v: Vector2i) -> bool: return t.foot.any(func(u): return Hex.dist(u, v) <= near())
static func cast(g: Node3D, id: String, v: Vector2i) -> void:
	var n := Models.make("towers", id); g.add_child(n); n.position = g.w.pos(v if id == "keg" else beside(g, v))
	n.rotation.y = g.yaw + PI + (0.3 if id == "frenzy" else 0.0)          # it turns its face to the player
	if not g.quiet: var lamp := OmniLight3D.new(); lamp.light_color = Color(1, 0.62, 0.34); lamp.light_energy = 2.2 if id == "keg" else 3.0; lamp.omni_range = 2.6; lamp.shadow_enabled = false; lamp.position = Vector3(0, 1.5, 0.9); n.add_child(lamp)          # by night the red would be black
	if id == "keg":
		g.kegs[v] = {"t": FUSE, "age": 0.0, "node": n}
		if not g.quiet: n.scale = Vector3.ONE * 0.05; g.create_tween().tween_property(n, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); g.fx.dust(n.position, 6, 0.26); g.sfx.play("build", -10, 0.8); g.sfx.play("fuse", -9)
		return
	g.drums.append({"cell": v, "t": float(Data.POWERS.frenzy.time), "beat": 0.0, "right": false, "node": n}); heed(g)
	if g.quiet: return
	n.scale = Vector3(1, 0.05, 1); g.create_tween().tween_property(n, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); g.fx.dust(n.position, 8, 0.3)
	for t: Tower in g.towers.values(): if t.beat < 1.0: glow(n, t.position + Vector3(0, 0.12, 0), (Data.size(t.id) - 1) * 0.4 + 1.5)
	glow(n, n.position + Vector3(0, 0.12, 0), 1.5)
## Drums called to a tower, a rock or into the woods would stand inside of it, unseen: they are set up on the free ground beside it, before it if there is some. For the towers the hexagon that was named counts all the same.
static func beside(g: Node3D, v: Vector2i) -> Vector2i:
	var full := func(u: Vector2i) -> bool: return g.w.occ.has(u) or g.w.feat.get(u, "") != ""
	if g.quiet or not full.call(v): return v
	var to := Basis(Vector3.UP, g.yaw) * Vector3(0, 0, 1); var best_ := v; var most := -INF; var at: Vector3 = g.w.pos(v)
	for s: Array in Hex.near(v.x & 1, near()):
		var u: Vector2i = v + s[1]; if g.w.h.get(u, -1) < 0 or full.call(u): continue
		var q: Vector3 = g.w.pos(u) - at; var good := (q.x * to.x + q.z * to.z) * 0.6 - Vector2(q.x, q.z).length() * 1.2 - absf(q.y) * 0.5
		if good > most: most = good; best_ = u
	return best_
## Whoever hears a drum strikes at twice the pace. What a tower was already waiting for goes by as fast.
static func heed(g: Node3D) -> void:
	for t: Tower in g.towers.values():
		var b: float = Data.POWERS.frenzy.wait if g.drums.any(func(q): return hears(t, q.cell)) else 1.0
		if b != t.beat: t.cool = maxf(t.cool, 0.0) * b / t.beat; t.beat = b
static func step(g: Node3D, dt: float) -> void:
	if g.kegs: for v: Vector2i in g.kegs.keys():
		var k: Dictionary = g.kegs[v]; k.t -= dt; k.age += dt
		if not g.quiet and int(k.age * 12.0) != int((k.age - dt) * 12.0): var tip: Vector3 = k.node.position + Vector3(0.10, 1.02, 0.0); g.fx.sparks(tip, FIRE, 4, 1.8, 0.16); g.fx.flash(tip, FIRE, 0.75, 0.16)
		if k.t <= 0.0 or k.age >= LEAST and g.foes.any(func(f): return not f.dead and not f.air and Hex.dist(f.cell, v) <= 1): blow_up(g, v)
	if g.drums: for q: Dictionary in g.drums.duplicate():
		q.t -= dt; q.beat -= dt
		if q.t <= 0.0: g.drums.erase(q); leave(g, q.node); heed(g); continue
		if q.beat <= 0.0: q.beat += 0.5; q.right = not q.right; if not g.quiet: beat(g, q)
## Where the drums are worth most: [cell, how much], by the damage a second of every tower near by that has somebody before it. A tower that hears drums already counts for nothing.
static func worth(g: Node3D) -> Dictionary:
	var n := {}; var on := {}; for f: Foe in g.foes: if not f.dead: on[f.cell] = f
	for t: Tower in g.towers.values():
		if t.beat < 1.0 or not on.keys().any(func(u): return t.cells.has(u) and Traits.may(t, on[u])): continue
		var a := t.dmg() / t.wait(); var seen := {}
		for u in t.foot: for s: Array in Hex.near(u.x & 1, near()): var v: Vector2i = u + s[1]; if not seen.has(v) and g.w.h.get(v, -1) >= 0 and hears(t, v): seen[v] = true; n[v] = n.get(v, 0.0) + a
	return n
## For the pad: those hexagons (dry ones), the best first.
static func best(g: Node3D) -> Array: var n := worth(g); var out := n.keys(); out.sort_custom(func(a, b): return n[a] > n[b]); return out.slice(0, 12)
## As well as the Marshal's bot does: the keg under a crowd or a big one, the drums when a good part of the towers near one place has work.
static func bot(g: Node3D, fire: Dictionary) -> void:
	if g.power.keg <= 0.0:
		var n := keg_dmg(g); var wide := keg_wide(g); var on := {}; var at := NONE; var most := 0.0
		for f: Foe in g.foes: if not f.dead and not f.air: on[f.cell] = on.get(f.cell, 0.0) + minf(f.hp, n)
		var tried := {}
		for f: Foe in g.foes:
			if f.dead or f.air or f.i + 1 >= f.path.size() - 1 or tried.has(f.path[f.i + 1]): continue
			var v: Vector2i = f.path[f.i + 1]; tried[v] = true; var much := 0.0; for u: Vector2i in on: if Hex.dist(u, v) <= wide: much += on[u]
			if much > most and g.why_not_power("keg", v) == "": most = much; at = v
		if at != NONE and most >= (1.67 if g.queue else 0.67) * n: g.cast("keg", at)
	if g.power.frenzy <= 0.0 and g.foes.filter(func(f): return not f.dead and fire.get(f.cell, 0) > 0).size() >= 3:
		var l := best(g); if l: g.cast("frenzy", l[0])
const NONE := Vector2i(-999, -999)
static func blow_up(g: Node3D, v: Vector2i) -> void:
	var k: Dictionary = g.kegs[v]; g.kegs.erase(v); k.node.queue_free(); var wide := keg_wide(g); var n := keg_dmg(g); var p: Vector3 = g.w.pos(v)
	for f: Foe in g.foes.duplicate():
		if f.dead or f.air or Hex.dist(f.cell, v) > wide: continue
		if f.frozen <= 0.0: f.reels = true          # the blast has shaken him, that is no ice
		f.frozen = maxf(f.frozen, 0.5); var away := Vector2(f.at.x - p.x, f.at.z - p.z); g.fx.jolt(f, away if away.length() > 0.1 else Vector2(sin(f.face), cos(f.face)) * -1.0, 0.95, 0.9, 0.55); g.strike(f, n, null, true)
	if not g.quiet: show_blast(g, v, p, wide)
## Nothing is left of it: a night begins or is over, a day is taken up again.
static func clear(g: Node3D) -> void:
	for v in g.kegs: if is_instance_valid(g.kegs[v].node): g.kegs[v].node.queue_free()
	for q in g.drums: if is_instance_valid(q.node): q.node.queue_free()
	g.kegs.clear(); g.drums.clear(); for t: Tower in g.towers.values(): t.beat = 1.0

# ------------------------------------------------------------------ what one sees
## The power in the hand, over hexagon v: where it is of use, how far it goes, and by the drums every tower that would hear them. Gives back the line round it.
static func paint(g: Node3D, v: Vector2i, on: Dictionary, rings: Dictionary) -> Color:
	if not g.w.h.has(v): return Color.WHITE
	g.why = g.why_not_power(g.tool, v); var ok: bool = g.why == ""; var line := Color(1, 0.72, 0.42, 1) if ok else Color(1, 0.4, 0.3, 1); var far := keg_wide(g) if g.tool == "keg" else near()
	if g.tool == "keg": for c in g.their_way(): on[c] = Color(1, 0.62, 0.30, 0.22)
	for c: Vector2i in g.w.h: if Hex.dist(c, v) <= far: on[c] = Color(1, 0.40, 0.12, 0.34)
	if g.tool == "frenzy": for t: Tower in g.towers.values(): if hears(t, v): for u in t.foot: on[u] = Color(1, 0.74, 0.28, 0.62); rings[u] = Color(1, 0.86, 0.5, 1)
	on[v] = Color(1, 0.46, 0.12, 0.6) if ok else Color(1, 0.25, 0.2, 0.4); rings[v] = line; return line
## On the card of a power that is ready, and in its help. How far and how long the drums are heard its text says already.
static func says(g: Node3D, id: String) -> String: return "%d damage" % roundi(keg_dmg(g)) if id == "keg" else "Twice as fast"
static func stats(g: Node3D, id: String) -> Array:
	return ([["Damage", "%d" % roundi(keg_dmg(g))], ["Blast", "%d hexagon%s" % [keg_wide(g), "s" if keg_wide(g) > 1 else ""]], ["Fuse", "%d s" % FUSE]] if id == "keg" else []) + [["Recharge", "%d s" % Data.POWERS[id].cd]]
static func show_blast(g: Node3D, v: Vector2i, p: Vector3, wide: int) -> void:
	var fx: Fx = g.fx; var far := 1.7 * wide + 0.9; fx.boom(p, 1.3 + 0.5 * wide); fx.flash(p + Vector3(0, 0.9, 0), Color(1, 0.86, 0.55), 5.0 + 1.5 * wide, 0.30); fx.ring(p, FIRE, far, 0.5); fx.ring(p, Color(1, 0.9, 0.6), far * 0.6, 0.35)
	fx.burst(p + Vector3(0, 0.3, 0), fx.sphere, Models.mat("glow_ember"), 14, 7.0, 0.7, 0.24, 1.0, -9.0, 70.0, 0.4); fx.burst(p + Vector3(0, 0.4, 0), fx.sphere, fx.matte(Color("3a3238")), 12, 2.6, 1.5, 0.75, 1.0, 1.6, 70.0, 0.6); fx.chips(p, Color("7a4a26"), 14)
	fx.light(p + Vector3(0, 1.5, 0), Color(1, 0.5, 0.18), 10.0, 8.0, 0.7); fx.shake = maxf(fx.shake, 0.3); g.sfx.play("boom", -2, 0.95)
	for u: Vector2i in g.w.h: if Hex.dist(u, v) <= wide and g.w.h[u] >= 0: scorch(g, g.board.over(u), Hex.dist(u, v) == 0)
static var _spot: GradientTexture2D
static func spot() -> GradientTexture2D:
	if _spot == null:
		_spot = GradientTexture2D.new(); _spot.width = 64; _spot.height = 64; _spot.fill = GradientTexture2D.FILL_RADIAL; _spot.fill_from = Vector2(0.5, 0.5); _spot.fill_to = Vector2(0.5, 0.0); var r := Gradient.new(); r.offsets = PackedFloat32Array([0.0, 0.55, 1.0]); r.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.75), Color(1, 1, 1, 0)]); _spot.gradient = r
	return _spot
static func flat(c: Color, size_: float, add: bool) -> MeshInstance3D:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = spot(); m.albedo_color = c; m.disable_fog = add; m.render_priority = 1
	if add: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var q := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * size_; q.mesh = pm; q.material_override = m; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return q
## Black earth with a last glow in it, for a few seconds.
static func scorch(g: Node3D, at: Vector3, middle: bool) -> void:
	for add in [false, true]:
		var c := Color(1.0, 0.30, 0.06, 0.8 if middle else 0.4) if add else Color(0.05, 0.035, 0.04, 0.85 if middle else 0.6); var q := flat(c, 1.4 if add else 2.1, add); g.fx.add_child(q); q.global_position = at + Vector3(0, 0.14 if add else 0.12, 0); q.rotation.y = randf() * TAU
		var t: Tween = q.create_tween(); t.tween_interval(0.2 if add else 3.0); t.tween_property(q.material_override, "albedo_color", Color(c, 0.0), 1.1 if add else 2.0); t.tween_callback(q.queue_free)
static func glow(par: Node3D, at: Vector3, size_: float) -> void:
	var q := flat(Color(RED, 0.75), size_ * 2.0, true); q.add_to_group("drumglow"); q.top_level = true; par.add_child(q); q.global_position = at
## One stroke: left, right, left, right. The skin gives, a red ring runs out as far as they are heard, and the ground under the towers glows.
static func beat(g: Node3D, q: Dictionary) -> void:
	var n: Node3D = q.node; var p := n.position; g.fx.ring(g.w.pos(q.cell), RED, 1.73 * near() + 0.9, 0.45); g.fx.flash(p + Vector3(0.45 if q.right else -0.45, 1.0, 0).rotated(Vector3.UP, n.rotation.y), Color(1, 0.55, 0.25), 1.3, 0.18)
	var now := Time.get_ticks_msec(); if now - int(n.get_meta("heard", 0)) >= 230: n.set_meta("heard", now); g.sfx.play("drum", -5 if q.right else -7, 1.0 if q.right else 0.84)          # at three times the pace every other stroke is heard
	var arm := n.find_child("ArmR" if q.right else "ArmL", true, false) as Node3D; if arm: var s := arm.create_tween(); arm.rotation.x = 0.0; s.tween_property(arm, "rotation:x", -1.05, 0.12).set_ease(Tween.EASE_OUT); s.tween_property(arm, "rotation:x", 0.0, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)          # down it has come, up it goes again for the next one
	for m: Node in n.get_children(): if m.is_in_group("drumglow"): var t := m.create_tween(); m.material_override.albedo_color = Color(RED, 1.0); t.tween_property(m.material_override, "albedo_color", Color(RED, 0.35), 0.45)
static func leave(g: Node3D, n: Node3D) -> void:
	if g.quiet: n.queue_free(); return
	for m: Node in n.get_children(): if m.is_in_group("drumglow"): m.queue_free()
	g.fx.dust(n.position, 8, 0.3); var t := n.create_tween(); t.tween_property(n, "scale", Vector3(1, 0.05, 1), 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_BACK); t.tween_callback(n.queue_free)

static var _red := {}
## Blue roofs, flags and banners of a building become the red of his house: the colours of its points are changed once, everything else stays.
static func redden(n: Node3D) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if not _red.has(m.mesh):
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var a := m.mesh.surface_get_arrays(i); var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
				for j in c.size(): var q := c[j]; if q.b > q.r * 1.5 and q.b > q.g * 1.25: c[j] = Color(q.b * 0.72, q.g * 0.26, q.r * 0.55, q.a)
				if c: a[Mesh.ARRAY_COLOR] = c
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(i, m.mesh.surface_get_material(i))
			_red[m.mesh] = out
		m.mesh = _red[m.mesh]
