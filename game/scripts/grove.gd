class_name Grove
extends RefCounted
## The Green Druid's own things: what grows with every dawn it stands, the woods beside the road, his brown owl (Commanders.ALL.druid). One for each game (Deeds.grove), beside toll.gd and tide.gd.
## No road and no water moves for any of this: the tall grass only slows whoever walks, the woods strike from where they stand.
const GROWS := 0.24           ## Tree Rings: never more than that, until Hundred Summers
const WOODS := {"some": 8, "near": 2, "every": 3.0, "dmg": 0.8, "slow": 0.7, "lasts": 1.5}          ## so many of them, so near a road of tonight; dmg = so many times Game.might, as the Angel's
const OWL := {"every": 4.0, "again": 1.0, "most": 4, "dmg": 2.0, "shows": 4.0, "falls": 0.3}          ## if he dies she dives again after "again", so many times in a row; falls = seconds from the dive to the blow
var trees := []               ## [the wood, seconds until it strikes again]: those that wake tonight
var owl_in := 0.0
var row := 0                  ## how many she has felled one after the other
var prey: Foe                 ## whom she dives at just now,
var falls := 0.0              ## and the seconds until she is there
var bird: Owl                 ## one sees her; null for the bots
var boughs := {}              ## wood -> its Bough, only to be seen
func clear(g: Node3D) -> void:
	owl_in = 2.0; row = 0; prey = null; falls = 0.0; trees = []; if Skills.number(g, "wakes", 0.0) <= 0.0 or not g.w: return
	var l := wakeful(g); for i in l.size(): trees.append([l[i], 1.0 + 0.35 * i])
static func here(g: Node3D) -> bool: return g.commander == "druid" or Commanders.allies.any(func(a): return a.who == "druid")
## Before the towers are aimed anew (Game.uphold): how old they are counts for their reach, and nobody on foot hurries through tall grass.
static func reckon(g: Node3D) -> void: Tower.today = g.day; Tower.old = int(Skills.number(g, "old", 0.0)); Foe.grass = Skills.number(g, "grass", 1.0)

# ------------------------------------------------------------------ what grows
static func age(g: Node3D, t: Tower) -> int: return maxi(0, g.day - t.day)
## What the dawns it has stood and a wood beside it add to a tower's blows (Tower.aid).
static func aid(g: Node3D, t: Tower) -> float:
	var grow := Skills.number(g, "grow", 0.0); var edge := Skills.number(g, "wooded", 1.0); var o := 1.0
	if grow > 0.0: var twice := Skills.number(g, "summers", 0.0); o += grow * twice * age(g, t) if twice > 0.0 else minf(GROWS, grow * age(g, t))
	return o * (edge if edge != 1.0 and wooded(g, t) else 1.0)
static func wooded(g: Node3D, t: Tower) -> bool: return t.foot.any(func(v): return g.w.near(v, func(u): return g.w.feat.get(u, "") == "forest") > 0)
## Ankle Ivy: every blow of a tower winds a little ivy round his feet.
static func struck(g: Node3D, f: Foe) -> void: if Skills.number(g, "ivy", 0.0) > 0.0: Deed.slow(f, 1.0 - Skills.number(g, "ivy", 0.0), 1.0)
## Is he slowed or held just now? Easy Prey, and the towers beside a Burr Thistle.
static func caught(f: Foe) -> bool: return f.slow > 0.0 or f.frozen > 0.0
## What the morning brings: asked twice, so it only reckons.
static func dawn(g: Node3D) -> Dictionary:
	var n: int = int(Skills.number(g, "windfall", 0.0)) * g.works.values().filter(func(x): return x.id == "lumber_camp").size(); return {"wood": n} if n else {}

# ------------------------------------------------------------------ the night
func step(g: Node3D, dt: float) -> void:
	if trees: for x: Array in trees: x[1] -= dt; if x[1] <= 0.0: lash(g, x)
	if Skills.number(g, "owl", 0.0) > 0.0: hunt(g, dt)
## The woods that wake tonight: the nearest to the gate of those beside a road that somebody walks.
static func wakeful(g: Node3D) -> Array:
	var on := {}; var home: Vector2i = g.w.land.castle; for v: Vector2i in Drill.roads(g): for q: Array in Hex.near(v.x & 1, WOODS.near): if g.w.feat.get(v + q[1], "") == "forest": on[v + q[1]] = true
	var l := on.keys().map(func(v): return [Hex.dist(v, home), v]); l.sort(); return l.slice(0, WOODS.some).map(func(q): return q[1])
## The strongest on foot beside it. Whoever swims or flies is none of its business.
func lash(g: Node3D, x: Array) -> void:
	var f := Deed.strongest(g.foes.filter(func(q: Foe) -> bool: return not q.dead and not q.hidden and not q.air and not q.wet and Hex.dist(q.cell, x[0]) <= WOODS.near)); if f == null: return
	x[1] = maxf(x[1], -0.1) + WOODS.every; Deed.slow(f, WOODS.slow, WOODS.lasts); g.strike(f, WOODS.dmg * g.might(), null, true); if g.quiet: return
	if boughs.has(x[0]) and is_instance_valid(boughs[x[0]]): boughs[x[0]].lash(f)
	g.fx.chips(f.breast(), Color("7fae4a"), 6); g.fx.chips(f.breast(), Color("6b4a2c"), 4); g.fx.jolt(f, Vector2(f.at.x, f.at.z) - Hex.centre(x[0]), 0.10, 0.4, 0.3); g.sfx.play("maul", -15, 1.35)
## The Brown Owl: she looks for whoever no tower has before it, for those who hide and fly as well; else for the strongest flyer; else for whoever is nearest to the gate.
func hunt(g: Node3D, dt: float) -> void:
	if prey != null:
		falls -= dt; if falls > 0.0: return
		var f := prey; prey = null; if not is_instance_valid(f) or f.dead: owl_in = OWL.again; return
		Deed.reveal(f, OWL.shows); g.strike(f, OWL.dmg * g.might(), null, true); row = row + 1 if f.dead else 0; owl_in = OWL.again if f.dead and row < OWL.most else OWL.every - OWL.falls; if row >= OWL.most: row = 0
		if not g.quiet: g.fx.burst(f.breast(), g.fx.sphere, g.fx.matte(Color("8a6238")), 7, 2.4, 0.8, 0.12, 1.0, -1.2); g.fx.flash(f.breast(), Color(1.0, 0.86, 0.6), 1.2, 0.14); Voices.struck(g, f, -10, 0.7)
		return
	owl_in -= dt; if owl_in > 0.0: return
	prey = quarry(g); if prey == null: owl_in = 0.25; return
	falls = OWL.falls; if is_instance_valid(bird): bird.dive(prey)
static func quarry(g: Node3D) -> Foe:
	var free: Foe = null; var high: Foe = null; var first: Foe = null
	for f: Foe in g.foes:
		if f.dead or f.wet or f.at_gate: continue
		if first == null or f.progress() < first.progress(): first = f
		if f.air and (high == null or f.hp > high.hp): high = f
		if (free == null or f.progress() < free.progress()) and not g.towers.values().any(func(t): return t.cells.has(f.cell) and Traits.may(t, f)): free = f
	return free if free else high if high else first

# ------------------------------------------------------------------ what his towers share
## The one of these who is nearest to the gate, else that other one.
static func first_(l: Array, other: Foe = null) -> Foe:
	var o: Foe = null; for f: Foe in l: if o == null or f.progress() < o.progress(): o = f
	return o if o else other
## Elf number i lets an arrow go. It is as long on its way wherever the hand is that one sees.
static func arrow(d: Deed, i: int, f: Foe, n: float) -> void:
	d.g.loose("arrow", d.t.mouth(i), f, n, d.t); d.g.shots[-1].dur = d.g.FLIGHT.arrow[1] * (d.t.position + Vector3(0, 1.8, 0)).distance_to(f.chest()); if d.seen(): d.g.sfx.play("arrow", -14 - 2 * mini(i, 3))
# ------------------------------------------------------------------ what one sees
static var _moss := {}
## Blue roofs, flags and banners become the moss green of his house, as Tide.dye does it for the Admiral. all = everything a little, for a figure that only stands in.
static func dye(n: Node3D, all := false) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var key := [m.mesh, all]
		if not _moss.has(key):
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var a := m.mesh.surface_get_arrays(i); var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
				for j in c.size():
					var q := c[j]; var k := q.get_luminance()
					if q.b > q.r * 1.5 and q.b > q.g * 1.25: c[j] = Color(q.b * 0.34, q.b * 0.60, q.b * 0.20, q.a)
					elif all: c[j] = q.lerp(Color(k * 0.75, k * 1.15, k * 0.55, q.a), 0.6)
				if c: a[Mesh.ARRAY_COLOR] = c
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(i, m.mesh.surface_get_material(i))
			_moss[key] = out
		m.mesh = _moss[key]
static func castle() -> Node3D:
	if Toll.is_there("towers", "castle_druid"): return Models.make("towers", "castle_druid")
	var o := Models.make("towers", "castle"); dye(o); return o
static func stage(g: Node3D, d: Deeds) -> void:
	var me: Grove = d.grove; var on := Skills.number(g, "owl", 0.0) > 0.0
	if on and not is_instance_valid(me.bird): me.bird = Owl.new(); me.bird.g = g; g.add_child(me.bird)
	elif not on and is_instance_valid(me.bird): me.bird.queue_free(); me.bird = null
	if is_instance_valid(me.bird): me.bird.leave()
	for v: Vector2i in me.boughs.keys(): if is_instance_valid(me.boughs[v]): me.boughs[v].queue_free()
	me.boughs.clear(); for x: Array in me.trees: var b := Bough.new(); b.g = g; b.v = x[0]; g.add_child(b); me.boughs[x[0]] = b
## She leaves his shoulder at nightfall, circles over the valley without a sound, dives, and sits there again in the morning.
class Owl extends Node3D:
	var g: Node3D
	var ap: AnimationPlayer
	var tw: Tween
	var t := 0.0
	var out := false
	var spot := Vector3.ZERO
	func _ready() -> void:
		var own := Toll.is_there("units", "owl"); var b := Models.make("units", "owl" if own else "harpy"); if not own: Grove.dye(b, true)
		b.scale = Vector3.ONE * (1.6 if own else 0.7); add_child(b); ap = Models.anim(b); add_child(Flight.shade(0.8)); visible = false
	func act(n: String, next := "") -> void: if ap and ap.has_animation(n): ap.play(n, 0.12); if next != "" and ap.has_animation(next): ap.queue(next)
	func perch() -> Vector3:
		var who := Alliance.whereabouts(g, "druid"); var p := who.find_child("Perch", true, false) as Node3D; return p.global_position if p else who.to_global(Vector3(-0.3, 1.0, 0.0))
	func own_owl(on: bool) -> void: var o := Alliance.whereabouts(g, "druid").find_child("Owl", true, false) as Node3D; if o: o.visible = on          # the one that sits on his shoulder
	func leave() -> void: own_owl(false); out = true; visible = true; global_position = perch(); spot = g.castle.position + Vector3(0, 5.0, 0); act("takeoff", "glide")
	func dive(f: Foe) -> void:
		if tw: tw.kill()
		var to := f.breast(); var a := to - global_position; rotation.y = Hex.yaw(Vector2(a.x, a.z)); act("strike", "glide"); tw = create_tween(); tw.tween_property(self, "global_position", to, OWL.falls).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		spot = Vector3(to.x, to.y + 3.6, to.z)
	func _process(dt: float) -> void:
		if not out or tw and tw.is_running(): return
		t += dt; var night_: bool = g.state in [g.NIGHT, g.DUSK]; var to := spot + Vector3(cos(t * 0.9) * 2.2, 0.25 * sin(t * 2.0), sin(t * 0.9) * 2.2) if night_ else perch(); var a := to - global_position
		if a.length() > 0.05: rotation.y = lerp_angle(rotation.y, Hex.yaw(Vector2(a.x, a.z)), minf(1.0, dt * 4.0))
		global_position = global_position.move_toward(to, dt * (6.5 if a.length() > 1.5 else 3.0)); if not night_ and a.length() < 0.15: out = false; visible = false; own_owl(true)
## A bough that rises behind a wood at dusk, an amber eye in its knothole, and lashes at whoever passes. Without its model yet only the eye glows.
class Bough extends Node3D:
	var g: Node3D
	var v: Vector2i
	var ap: AnimationPlayer
	func _ready() -> void:
		position = g.w.pos(v); var road := position; var near := 99.0
		for u: Vector2i in Drill.roads(g): var p: Vector3 = g.w.pos(u); if p.distance_to(position) < near: near = p.distance_to(position); road = p
		var a := road - position; a.y = 0.0; rotation.y = Hex.yaw(Vector2(a.x, a.z)) if a.length() > 0.1 else 0.0; position += a.normalized() * 0.7          # at the edge of the wood that looks to the road: between the pines nobody would see it
		if Toll.is_there("units", "bough"): var b := Models.make("units", "bough"); b.scale = Vector3.ONE * 1.7; add_child(b); ap = Models.anim(b); act("wake", "idle")
		else: var e := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.12; s.height = 0.24; e.mesh = s; e.material_override = g.fx.additive(Color("ffb347")); e.position = Vector3(0, 1.5, -0.4); add_child(e)
	func act(n: String, next := "") -> void: if ap and ap.has_animation(n): ap.play(n, 0.1); if next != "" and ap.has_animation(next): ap.queue(next)
	func lash(f: Foe) -> void: var a := f.position - position; rotation.y = Hex.yaw(Vector2(a.x, a.z)); act("lash", "idle")
	func _process(_dt: float) -> void: if not g.state in [g.NIGHT, g.DUSK]: act("sleep"); set_process(false); create_tween().tween_callback(queue_free).set_delay(0.8)
## The coils of the Vine Serpent round whom it holds: up out of the ground, tight round his middle, and down again when he is let go.
class Coil extends Node3D:
	var f: Foe
	var secs := 0.0
	var t := 0.0
	var wide := 1.0
	static func put(game: Node3D, f_: Foe, secs_: float) -> void:
		var n := Coil.new(); n.f = f_; n.secs = secs_; n.wide = 0.75 + 0.35 * f_.size; game.add_child(n); n.global_position = f_.global_position; n.rotation.y = f_.face
		if Toll.is_there("units", "vine_coil"): n.add_child(Models.make("units", "vine_coil"))
		else:
			for k in 3: var m := MeshInstance3D.new(); var r := TorusMesh.new(); r.inner_radius = 0.34 - 0.04 * k; r.outer_radius = 0.52 - 0.04 * k; r.rings = 18; r.ring_segments = 7; m.mesh = r; m.material_override = game.fx.matte(Color("5d7a35").lerp(Color("7fae4a"), k * 0.4)); m.position.y = 0.18 + 0.24 * k; m.rotation = Vector3(0.12, k * 2.0, 0.1); n.add_child(m)
		n._process(0.0)
	func _process(dt: float) -> void:
		t += dt; if not is_instance_valid(f) or f.dead: secs = minf(secs, t)
		else: global_position = f.global_position + f.aside
		var up := minf(ease(minf(t / 0.22, 1.0), 0.4), 1.0 - clampf((t - secs) / 0.35, 0.0, 1.0)); var hug := 1.0 - 0.14 * exp(-7.0 * fmod(t, 0.5)) * float(t >= 0.5 and t < secs)          # it squeezes twice a second
		scale = Vector3(wide * hug, maxf(0.02, wide * up), wide * hug); if t > secs + 0.35: queue_free()
## A swarm of bees: a small dark cloud with golden glints that hangs round whom it hunts.
class Bees extends Node3D:
	const MANY := 26
	var g: Node3D
	var t := 0.0
	var spot := Vector3.ZERO
	var wide := 0.34
	var off := false
	var b := MultiMesh.new()
	func _ready() -> void:
		var m := MultiMeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.5; s.height = 1.0; s.radial_segments = 6; s.rings = 3; b.transform_format = MultiMesh.TRANSFORM_3D; b.use_colors = true; b.mesh = s; b.instance_count = MANY
		var q := StandardMaterial3D.new(); q.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; q.vertex_color_use_as_albedo = true; q.disable_fog = true; m.multimesh = b; m.material_override = q; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
		for i in MANY: b.set_instance_color(i, Color("ffc936") if i % 3 else Color("3a2410"))
		spot = global_position
	func to(f: Foe, at: Vector2) -> void: off = false; spot = Vector3(at.x, f.breast().y, at.y); wide = 0.26 + 0.20 * f.size
	func home(tower: Tower) -> void: off = true; spot = tower.eye(); wide = 0.2
	func _process(dt: float) -> void:
		t += dt; global_position = global_position.lerp(spot, 1.0 - exp(-14.0 * dt)) if not off else global_position.move_toward(spot, 7.0 * dt); if off and global_position.distance_to(spot) < 0.1: queue_free(); return
		for i in MANY: var a := t * (3.0 + 0.37 * (i % 7)) + i * 2.4; var h := t * (2.1 + 0.29 * (i % 5)) + i; b.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(0.055, 0.045, 0.075)), Vector3(cos(a), sin(h) * 0.8, sin(a * 0.9)) * wide * (0.6 + 0.4 * sin(i * 1.7))))
## An owl of the Owl Hollow leaves it, strikes and flies home. The one that sits in the tower (part "Owl" or "Owl2") is gone meanwhile.
class Dive extends Node3D:
	static func send(d: Deed, f: Foe, secs: float) -> void:
		var n := Dive.new(); var g: Node3D = d.g; g.add_child(n); var k := d.t.blows % 2; var sits := d.t.model.find_child("Owl" + ("2" if k else ""), true, false) as Node3D; var from: Vector3 = sits.global_position if sits else d.t.eye(); if sits: sits.visible = false
		var own := Toll.is_there("units", "owl"); var b := Models.make("units", "owl" if own else "harpy"); if not own: Grove.dye(b, true)
		b.scale = Vector3.ONE * (1.25 if own else 0.45); n.add_child(b); var ap := Models.anim(b); if ap and ap.has_animation("strike"): ap.play("strike")
		var to := f.breast(); var a := to - from; n.global_position = from; n.rotation.y = Hex.yaw(Vector2(a.x, a.z)); var w := n.create_tween(); w.tween_property(n, "global_position", to, secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		w.tween_callback(func(): n.rotation.y += PI; if ap and ap.has_animation("fly"): ap.play("fly", 0.15))
		w.tween_property(n, "global_position", to.lerp(from, 0.5) + Vector3(0, 1.1, 0), 0.40).set_trans(Tween.TRANS_SINE); w.tween_property(n, "global_position", from, 0.40).set_trans(Tween.TRANS_SINE); w.tween_callback(func(): n.back(sits))
	func back(sits: Variant) -> void:
		if is_instance_valid(sits): sits.visible = true
		queue_free()
