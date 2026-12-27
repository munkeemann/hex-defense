class_name FxForge
extends Node3D
## What the weapons of the Thane's towers look like (the rules: forge_shots.gd). Nothing is built in the middle of a fight: axes, rockets and bombs lie ready and are used again, all sparks, smoke and drops are three batches whose shaders know every flight from its start (Motes), and what belongs to a tower's own hexagons is made once (kit).
var g: Node3D
var fx: Fx
static var here: FxForge
static func of(game: Node3D) -> FxForge:
	if not is_instance_valid(here) or here.g != game: here = FxForge.new(); here.g = game; here.fx = game.fx; here.name = "FxForge"; game.add_child(here)
	return here
const RED := Color(1.0, 0.16, 0.08)
const GOLD := Color(1.0, 0.60, 0.12)
const FIRE := Color(1.0, 0.45, 0.10)
const BLUE := Color(0.22, 0.52, 1.0)          ## mage fire
const EMBER := Color(1.0, 0.30, 0.06)

## A batch of small things that fly by themselves: told once where, how fast, how long; after that only the clock moves.
class Motes extends MultiMeshInstance3D:
	var next := 0
	var until := 0.0
	var now := 0.0
	var paint: ShaderMaterial
	func _init(m: ShaderMaterial, n: int) -> void:
		paint = m; material_override = m; var q := MultiMesh.new(); q.transform_format = MultiMesh.TRANSFORM_3D; q.use_colors = true; q.mesh = QuadMesh.new(); q.instance_count = n; multimesh = q
		for i in n: q.set_instance_transform(i, Transform3D(Vector3.ZERO, Vector3(-9, 0.001, 0), Vector3.ZERO, Vector3.ZERO))
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-900, -30, -900), Vector3(1800, 90, 1800)); visible = false
	## falls = how it falls, air = how the air holds it, more = see each shader
	func add(at: Vector3, v: Vector3, life: float, size: float, falls: float, air: float, more: float, c: Color, late := 0.0) -> void:
		multimesh.set_instance_transform(next, Transform3D(v, Vector3(now + late, life, size), Vector3(falls, air, more), at)); multimesh.set_instance_color(next, c); next = (next + 1) % multimesh.instance_count; until = maxf(until, now + late + life); visible = true
	func _process(dt: float) -> void:
		if not visible: return
		now += dt; paint.set_shader_parameter("now", now); if now > until: visible = false
var sparks: Motes
var smoke: Motes
var drops: Motes
func _ready() -> void:
	sparks = Motes.new(fx.paint("mote"), 900); smoke = Motes.new(fx.paint("smoke"), 420); drops = Motes.new(fx.paint("drop"), 420); smoke.sorting_offset = -1.0
	for m: Motes in [smoke, drops, sparks]: add_child(m)
static func any(r: float) -> Vector3: return Vector3(randf_range(-r, r), randf_range(-r, r), randf_range(-r, r))
## A handful thrown up out of one place: up = how much more upwards than aside.
func fling(m: Motes, at: Vector3, n: int, speed: float, up: float, life: float, size: float, falls: float, air: float, more: float, c: Color, to := Vector3.ZERO) -> void:
	for i in n:
		var a := randf() * TAU; var v := Vector3(cos(a), 0, sin(a)) * randf_range(0.15, 1.0) + Vector3(0, up * randf_range(0.4, 1.0), 0); m.add(at + v * 0.08, v * speed * randf_range(0.55, 1.0) + to, life * randf_range(0.6, 1.0), size * randf_range(0.6, 1.0), falls, air, more, c.lerp(Color.WHITE, randf() * 0.12) if m != drops else Color(randf(), 0, 0))
func puff(at: Vector3, n: int, size: float, life := 1.1, c := Color(0.17, 0.15, 0.17, 0.85), hot := 0.2) -> void: fling(smoke, at, n, 0.9, 1.3, life, size, -0.5, 1.4, hot, c)

# ------------------------------------------------------------------ what flies
const MODEL := {"axe": "proj_axe", "rocket": "proj_rocket", "lava": "proj_lava"}
const SCALE := {"axe": 1.5, "rocket": 1.5, "lava": 1.5}          ## a little larger than life: one must see from high above what flies there
var pool := {"axe": [], "rocket": [], "lava": [], "splat": []}
func take(kind: String) -> Node3D:
	if not pool.has(kind): var n := Node3D.new(); add_child(n); return n
	while pool[kind]: var n: Variant = pool[kind].pop_back(); if is_instance_valid(n) and not n.is_queued_for_deletion(): return n
	return build(kind)
func back(n: Node3D, kind: String) -> void:
	if not is_instance_valid(n): return
	if not pool.has(kind) or n.get_parent() != self or not n.has_meta("mine"): n.queue_free(); return          # from a moment without effects
	n.visible = false; n.scale = Vector3.ONE; pool[kind].append(n)
func build(kind: String) -> Node3D:
	var all := Node3D.new(); all.set_meta("mine", true); all.visible = false; add_child(all)
	if kind == "splat": all.add_child(spot()); return all
	var m: Node3D; if ResourceLoader.exists("res://assets/towers/%s.glb" % MODEL[kind]): m = Models.make("towers", MODEL[kind])
	else: m = {"axe": stand_axe, "rocket": stand_rocket, "lava": stand_bomb}[kind].call()
	m.name = "Body"; m.scale = Vector3.ONE * SCALE[kind]; all.add_child(m); for q: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if kind != "axe":
		var h := MeshInstance3D.new(); h.name = "Halo"; h.mesh = fx.quad; h.material_override = fx.additive(Color(1.0, 0.36, 0.08) if kind == "lava" else Color(1.0, 0.62, 0.25)); h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.scale = Vector3.ONE * (1.9 if kind == "lava" else 0.85); h.position.z = 0.34 if kind == "rocket" else 0.0; all.add_child(h)
	if kind == "lava": var s := spot(); s.name = "Spot"; s.top_level = true; all.add_child(s)
	return all
static var _flat: PlaneMesh
func spot() -> MeshInstance3D:
	if not _flat: _flat = PlaneMesh.new(); _flat.size = Vector2.ONE * 2.0
	var s := MeshInstance3D.new(); s.mesh = _flat; s.material_override = fx.paint("splat"); s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return s
## Until the models are there (proj_axe, proj_rocket, proj_lava): something simple of the same size, its nose to the north.
func part(to: Node3D, mesh: Mesh, c: Color, at: Vector3, turn_ := Vector3.ZERO, metal := false) -> void:
	var p := MeshInstance3D.new(); p.mesh = mesh; p.position = at; p.rotation = turn_; var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = 0.35 if metal else 0.8; m.metallic = 0.5 if metal else 0.0; m.rim_enabled = true; m.rim = 0.4; p.material_override = m; to.add_child(p)
func stand_axe() -> Node3D:
	var n := Node3D.new(); var haft := CylinderMesh.new(); haft.top_radius = 0.022; haft.bottom_radius = 0.028; haft.height = 0.56; haft.radial_segments = 6; part(n, haft, Color("7a4a24"), Vector3.ZERO)
	var blade := PrismMesh.new(); blade.size = Vector3(0.30, 0.20, 0.045); part(n, blade, Color("cfd6de"), Vector3(0, 0.19, -0.10), Vector3(0, PI / 2, 0) + Vector3(0, 0, PI / 2), true); var back_ := BoxMesh.new(); back_.size = Vector3(0.06, 0.11, 0.09); part(n, back_, Color("6d737c"), Vector3(0, 0.19, 0.04), Vector3.ZERO, true); return n
func stand_rocket() -> Node3D:
	var n := Node3D.new(); var tube := CylinderMesh.new(); tube.top_radius = 0.065; tube.bottom_radius = 0.065; tube.height = 0.30; tube.radial_segments = 8; part(n, tube, Color("c42a1c"), Vector3.ZERO, Vector3(-PI / 2, 0, 0))
	var nose := CylinderMesh.new(); nose.top_radius = 0.0; nose.bottom_radius = 0.095; nose.height = 0.16; nose.radial_segments = 8; part(n, nose, Color("e0a83a"), Vector3(0, 0, -0.23), Vector3(-PI / 2, 0, 0), true); var stick := CylinderMesh.new(); stick.top_radius = 0.014; stick.bottom_radius = 0.014; stick.height = 0.5; stick.radial_segments = 5; part(n, stick, Color("8a5a2c"), Vector3(0.05, 0, 0.22), Vector3(-PI / 2, 0, 0)); return n
func stand_bomb() -> Node3D: var n := Node3D.new(); var k := MeshInstance3D.new(); k.mesh = fx.sphere; k.material_override = fx.paint("bomb"); k.scale = Vector3.ONE * 0.44; n.add_child(k); return n

## It leaves its tower.
func begins(x: Variant) -> void:
	var t: Tower = x.tower; x.node.position = x.from; x.was = x.from; x.way = 0.0
	match x.kind:
		"axe": x.node.visible = true; x.arc = 0.05; g.sfx.play("axe_throw", -21)
		"rocket":
			x.node.visible = true; var to: Vector3 = x.to - x.from; var side := Vector3(-to.z, 0, to.x).normalized(); var k: int = x.nr; x.arc = 1.5 + 0.10 * to.length(); x.axis = side * (0.35 + 0.28 * int((k + 1) / 2.0)) * (1.0 if k % 2 else -1.0) * float(k > 0) + any(0.12)
			fling(sparks, x.from, 7, 2.2, 0.3, 0.35, 0.20, 4.0, 1.5, 0.12, GOLD); puff(x.from, 3, 0.45, 0.9, Color(0.62, 0.58, 0.55, 0.75), 0.25); fx.flash(x.from, Color(1, 0.75, 0.35), 0.8, 0.12); g.sfx.play("rocket", -13)
		"lava":
			x.node.visible = true; x.arc = 0.42; x.axis = any(1.0).normalized(); var s: MeshInstance3D = x.node.get_node("Spot"); s.global_position = Vector3(x.to.x, maxf(x.to.y, Hex.WATER) + 0.10, x.to.z); s.scale = Vector3.ONE * 0.2; Fx.tell(s, {"warn": 0.01, "age": 0.0})
			fling(drops, x.from, 8, 3.0, 1.6, 0.8, 0.22, 9.0, 0.3, 0.05, FIRE); fling(sparks, x.from, 8, 3.2, 1.8, 0.8, 0.16, 5.0, 0.8, 0.10, FIRE); puff(x.from, 4, 0.9, 1.4); fx.flash(x.from, Color(1, 0.5, 0.15), 2.4, 0.2)
			if x.nr == 0: fx.light(x.from + Vector3(0, 0.8, 0), FIRE, 6.0, 7.0, 0.45); fx.shake = maxf(fx.shake, 0.06)
			g.sfx.play("erupt", -8)
		"spit":
			var far: float = x.far; run_kit(t, "oil", x.from, far / ForgeShots.PACE.spit + 0.95); fx.wave(t, x.from, Color(1.0, 0.34, 0.05, 0.62), ForgeShots.PACE.spit, far, 1.5, 0.55, 0.55)
			fling(sparks, x.from, 8, 2.0, 0.8, 0.45, 0.16, 5.0, 1.0, 0.10, FIRE, Vector3(t.front().x, 0, t.front().y) * 2.0); puff(x.from + Vector3(0, 0.2, 0), 3, 0.5, 1.0, Color(0.45, 0.42, 0.42, 0.55), 0.1); fx.light(x.from + Vector3(t.front().x, 0.5, t.front().y), FIRE, 4.0, 5.0, 0.6); g.sfx.play("hot_oil", -10)
		"pour":
			x.node.visible = false; run_kit(t, "oil2" if x.nr else "oil", x.from, ForgeShots.POURS + 1.05)          # the second pot has a gush of its own
			var blue: bool = t.law.has("blue"); var c := BLUE if blue else FIRE; var o := Vector3(t.front().x, 0, t.front().y)
			fling(sparks, x.from, 8, 1.8, 0.7, 0.5, 0.16, 7.0, 0.8, 0.10, c, o * 1.2); puff(x.from + Vector3(0, 0.25, 0), 3, 0.55, 1.1, Color(0.42, 0.40, 0.42, 0.55), 0.0 if blue else 0.1); fx.light(x.from + o * 0.4, c, 3.5, 4.5, 0.6); g.sfx.play("hot_oil", -10, 0.85)
		"vent":
			run_kit(t, "crack", x.from, x.far / ForgeShots.PACE.vent + 0.75); run_kit(t, "spout", x.from, x.far / ForgeShots.PACE.vent + 0.95)
			fling(sparks, x.from + Vector3(0, 0.8, 0), 12, 2.4, 2.0, 0.9, 0.16, 3.0, 0.8, 0.10, FIRE); puff(x.from + Vector3(0, 0.9, 0), 3, 0.8, 1.3); fx.light(x.from + Vector3(0, 1.0, 0), Color(1.0, 0.40, 0.10), 6.0, 7.5, 0.7); fx.shake = maxf(fx.shake, 0.04); g.sfx.play("vent", -10)
		"flame": breathe(t); g.sfx.play("breath", -13)
	launches(x)
## What the batch draws of the launch and the flight, all of it told now.
func launches(x: Variant) -> void:
	var t: Tower = x.tower; var b := fx.blaze; var k := Blaze.grade(t); var c := FIRE
	match x.kind:
		"axe":          # the wheel it draws in the air is one card that knows the way
			var there: Vector3 = g.will_be(x.foe, x.dur) + Vector3(0, x.foe.size * 0.55, 0) if is_instance_valid(x.foe) and not x.foe.dead else x.to; var hue := Blaze.of(t)
			b.trail(x.from, there, x.from.distance_to(there) * x.arc, x.dur, hue, 0.26 * k, 0.17); b.muzzle(x.from, there - x.from, hue, k, false)
		"rocket": b.muzzle(x.from, Vector3((x.from.x - x.to.x) * 0.12, -1.0, (x.from.z - x.to.z) * 0.12), GOLD, k, true)          # it pushes its fire out below it
		"lava":          # the volcano spits: a jet of fire out of the crater, and along the arc fire that rolls off the bomb and hangs in the air
			var way: Vector3 = x.to - x.from; var high: float = 1.2 + way.length() * x.arc; b.add(Blaze.JET, x.from - Vector3(0, 0.2, 0), (way.normalized() * 0.5 + Vector3(0, 1.0, 0)).normalized() * 2.4 * k, Blaze.brief(0.30), 1.0 * k, Color(1.0, 0.40, 0.08)); b.fireball(x.from, 0.75 * k, c, 5)
			b.trail(x.from, x.to, high, x.dur, Color(1.0, 0.30, 0.05, 0.85), 0.34 * k, 0.28); b.shed(x.from, x.to, high, x.dur, 0.62 * k, c, true)
		"spit": catches(x, ForgeShots.PACE.spit, c, 0.62); b.add(Blaze.JET, x.from, Vector3(t.front().x, 0.15, t.front().y) * 1.8 * k, Blaze.brief(0.26), 1.3 * k, Color(1.0, 0.62, 0.22))
		"vent": catches(x, ForgeShots.PACE.vent, c, 0.80); b.fireball(x.from + Vector3(0, 1.0, 0), 0.8 * k, c, 6)
## And where it strikes.
func strikes(x: Variant, lives: bool) -> void:
	var b := fx.blaze; var k := Blaze.grade(x.tower); var at: Vector3 = x.to + x.off
	match x.kind:
		"axe": if lives: b.matter = Blaze.made_of(x.foe); b.prick(at, x.to - x.from, Blaze.of(x.tower), 1.15 * k)
		"rocket": b.fireball(at, 0.55 * k, GOLD if x.nr % 2 else RED, 4)
		"pour": if is_instance_valid(x.tower): for v: Vector2i in x.cells: b.licks(g.board.over(v), 0.5, 2, BLUE if x.tower.law.has("blue") else FIRE, 0.72 * k)
		"lava": if g.w.h.get(Hex.at(at.x, at.z), 0) >= 0: b.add(Blaze.CRACK, at + Vector3(0, 0.08, 0), Vector3.ZERO, 3.2, x.wide * 2.0, FIRE, 0, 0, 0, 1.0); b.fireball(at + Vector3(0, 0.3, 0), x.wide * 0.80 * sqrt(k), FIRE, 8); b.licks(at, x.wide * 0.7, 4 + int(k * 2.0), FIRE, 0.80)
## Fire takes hold on one hexagon after the other as the blow comes by.
func catches(x: Variant, pace: float, c: Color, size: float) -> void:
	var l: Array = x.cells.keys(); var each := maxi(ceili(l.size() / 22.0), 1); var k := Blaze.grade(x.tower)
	for i in range(0, l.size(), each): var p: Vector3 = g.board.over(l[i]); fx.blaze.licks(p, 0.55, 1, c, size * k, Vector2(p.x - x.from.x, p.z - x.from.z).length() / pace)
## One moment of its flight; k = 0..1 of the way.
func carries(x: Variant, k: float, dt: float) -> void:
	var n: Node3D = x.node; if not n.has_meta("mine"): return
	var p: Vector3; var body: Node3D = n.get_node("Body")
	match x.kind:
		"axe":
			var d: Vector3 = x.to + x.off; p = x.from.lerp(d, k) + Vector3(0, sin(k * PI) * x.from.distance_to(d) * x.arc, 0); var to: Vector3 = d - x.from; n.position = p; n.rotation.y = atan2(-to.x, -to.z); body.rotation.x = -x.t * 21.0
			return
		"rocket":          # up, over, and down on him
			var u := lerpf(k, k * k, 0.55); var a: Vector3 = x.from; var b: Vector3 = a + Vector3(0, x.arc, 0) + x.axis; var d: Vector3 = x.to + x.off; var c: Vector3 = d + Vector3(0, x.arc * 1.15, 0) + x.axis * 0.7 + (a - d) * 0.18; var o := 1.0 - u
			p = a * o * o * o + b * 3.0 * o * o * u + c * 3.0 * o * u * u + d * u * u * u; g.face_way(n, p, p + (b - a) * o * o + (c - b) * 2.0 * o * u + (d - c) * u * u)
			trail(x, p, dt, 0.017, func(q: Vector3): smoke.add(q, any(0.12) + Vector3(0, 0.1, 0), 0.70, 0.34, -0.2, 1.0, 0.16, Color(0.60, 0.56, 0.53, 0.62)); sparks.add(q, any(0.9), 0.28, 0.12, 3.0, 1.0, 0.20, FIRE))
		"lava":
			p = x.from.lerp(x.to, k) + Vector3(0, sin(k * PI) * (1.2 + x.from.distance_to(x.to) * x.arc), 0); n.position = p; body.rotate(x.axis, dt * 5.0); var s: MeshInstance3D = n.get_node("Spot"); s.scale = Vector3.ONE * x.wide * lerpf(0.35, 0.80, k); Fx.tell(s, {"warn": k * k * 0.8 + 0.01})
			trail(x, p, dt, 0.035, func(q: Vector3): smoke.add(q, any(0.15) + Vector3(0, 0.25, 0), 0.8, 0.42, -0.4, 1.0, 0.30, Color(0.16, 0.13, 0.14, 0.60)); drops.add(q, any(0.5), 0.45, 0.10, 6.0, 0.5, 0.05, Color(randf(), 0, 0)))
	x.was = p
## Something every so many seconds along the way from where it was, however large the step.
func trail(x: Variant, p: Vector3, dt: float, every: float, drop: Callable) -> void:
	var left: float = x.way
	while left < dt: drop.call(x.was.lerp(p, clampf(left / maxf(dt, 0.0001), 0.0, 1.0))); left += every
	x.way = left - dt
## It is there.
func lands(x: Variant, lives: bool) -> void:
	var at: Vector3 = x.to + x.off; var n: Node3D = x.node; strikes(x, lives)
	match x.kind:
		"pour":
			n.queue_free(); if not is_instance_valid(x.tower): return
			var c := BLUE if x.tower.law.has("blue") else FIRE
			for v: Vector2i in x.cells:
				var p: Vector3 = g.board.over(v); fling(sparks, p + Vector3(0, 0.15, 0), 9, 2.6, 1.8, 0.75, 0.17, 7.0, 0.8, 0.10, c); puff(p + Vector3(0, 0.4, 0), 2, 0.8, 1.3, Color(0.17, 0.15, 0.17, 0.7), 0.0 if c == BLUE else 0.2); fx.flash(p + Vector3(0, 0.35, 0), Color(0.45, 0.7, 1) if c == BLUE else Color(1, 0.55, 0.18), 1.7, 0.22)
			fx.light(at + Vector3(0, 0.9, 0), c, 5.0, 5.5, 0.8); g.sfx.play("vent", -13, 1.25)
		"axe":
			var to: Vector3 = (x.to - x.from).normalized()
			if not n.has_meta("mine"): n.queue_free()
			elif lives: hold(n, x.foe, Vector2(to.x, to.z))
			else: ground(n, at)
			if lives: fling(sparks, at, 6, 3.0, 0.6, 0.25, 0.17, 6.0, 1.0, 0.12, Color(1.0, 0.82, 0.5)); fx.chips(at, Color("8a5a3c"), 5); fx.jolt(x.foe, Vector2(to.x, to.z), 0.10, 0.62, 0.32); g.sfx.play("chop", -12)
		"rocket":
			var c := GOLD if x.nr % 2 else RED; var other := RED if x.nr % 2 else GOLD; back(n, "rocket"); fx.flash(at, c, 1.9, 0.16)
			for i in 20: var v := any(1.0).normalized(); sparks.add(at, v * (6.2 if i % 2 else 3.8) * randf_range(0.85, 1.1), randf_range(0.48, 0.70), 0.30, 2.6, 4.0, 0.22, c if i % 2 else other)          # a round star: red without, gold within, or the other way
			for i in 5: sparks.add(at + any(0.55), Vector3.ZERO, 0.14, 0.24, 0.0, 1.0, 0.0, Color(1, 0.95, 0.8), randf_range(0.18, 0.42))          # it crackles
			puff(at, 2, 0.5, 0.8, Color(0.55, 0.48, 0.46, 0.5), 0.25); g.sfx.play("burst", -12)
		"lava":
			if n.has_meta("mine"): Fx.tell(n.get_node("Spot"), {"warn": 0.0, "age": 1.0})
			back(n, "lava"); var wet: bool = g.w.h.get(Hex.at(at.x, at.z), 0) < 0; var r: float = x.wide
			if wet: at.y = maxf(at.y, Hex.WATER); puff(at + Vector3(0, 0.3, 0), 9, 1.1, 1.6, Color(0.85, 0.87, 0.9, 0.7), 0.05)          # water hisses and steams
			else: splat(at, r * 0.52); fx.blaze.add(Blaze.SCORCH, at + Vector3(0, 0.05, 0), Vector3.ZERO, 4.0, r * 1.7, FIRE)
			fling(drops, at + Vector3(0, 0.15, 0), 16, 2.6 + r * 0.6, 1.5, 0.85, 0.27, 10.0, 0.3, 0.05, FIRE); fling(sparks, at + Vector3(0, 0.2, 0), 14, 2.4 + r * 0.5, 1.7, 1.25, 0.15, 2.0, 1.2, 0.10, FIRE); puff(at + Vector3(0, 0.3, 0), 5, 0.95, 1.3)
			fx.flash(at + Vector3(0, 0.4, 0), Color(1, 0.55, 0.18), r * 1.9, 0.24); fx.ring(at, Color(1, 0.45, 0.12), r, 0.4); fx.light(at + Vector3(0, 0.8, 0), FIRE, 5.0, 5.5, 0.6); fx.shake = maxf(fx.shake, 0.08); g.sfx.play("bomb", -7)
## Somebody is struck by it; away = from where it comes.
func struck(x: Variant, f: Foe, away: Vector2) -> void:
	var at := f.breast()
	match x.kind:
		"pour": fling(sparks, at, 5, 1.8, 1.5, 0.6, 0.17, 1.0, 1.0, 0.08, BLUE if x.tower.law.has("blue") else FIRE); fx.jolt(f, away, 0.05, 0.40, 0.34)
		"spit": fling(sparks, at, 4, 1.6, 1.4, 0.55, 0.17, 1.0, 1.0, 0.08, FIRE); fx.jolt(f, away, 0.04, 0.30, 0.28)
		"vent": fling(drops, f.position + Vector3(0, 0.1, 0), 4, 1.6, 2.4, 0.6, 0.17, 9.0, 0.3, 0.05, FIRE); fx.jolt(f, away, 0.26, 0.35, 0.34)
		"flame": fling(sparks, at, 3, 1.8, 1.2, 0.5, 0.18, 0.5, 1.2, 0.10, FIRE, Vector3(away.x, 0, away.y).normalized() * 2.0); fx.jolt(f, away, 0.02, 0.24, 0.24)
		"rocket": fx.jolt(f, away, 0.08, 0.40, 0.28)
		"lava": fx.jolt(f, away, 0.34 * (1.2 - away.length() / x.wide), 0.5, 0.36)
		"quake": fling(sparks, f.position + Vector3(0, 0.15, 0), 6, 2.4, 1.5, 0.4, 0.17, 8.0, 0.8, 0.14, GOLD)

# ------------------------------------------------------------------ what stays for a moment
var stuck := []          ## axes: [the axe, whose body, where on it (seen from its front), seconds left, which way it looks]
var pools := []          ## lava on the ground: [the spot, seconds gone]
func hold(n: Node3D, f: Foe, to: Vector2) -> void:
	var far: float = f.size * 0.16; var off := Vector3(-to.x * far, f.size * 0.06, -to.y * far).rotated(Vector3.UP, -f.face); n.get_node("Body").rotation.x = -0.9; stuck.append([n, f, off, 0.75, n.rotation.y - f.face]); crowd_out()
func ground(n: Node3D, at: Vector3) -> void:
	var v := Hex.at(at.x, at.z); if g.board.known(v): at.y = g.board.over(v).y + 0.12
	n.position = at; n.get_node("Body").rotation.x = -2.2; stuck.append([n, null, Vector3.ZERO, 0.75, 0.0]); crowd_out()
func crowd_out() -> void: while stuck.size() > 24: back(stuck.pop_front()[0], "axe")
func splat(at: Vector3, r: float) -> void:
	if pools.size() >= 10: back(pools.pop_front()[0], "splat")
	var n := take("splat"); n.visible = true; n.position = at + Vector3(0, 0.09, 0); n.scale = Vector3.ONE * r; Fx.tell(n.get_child(0), {"age": 0.0, "warn": 0.0, "luck": randf()}); pools.append([n, 0.0])
const COOLS := 1.7           ## seconds until lava on the ground is crust
func _process(dt: float) -> void:
	for i in range(stuck.size() - 1, -1, -1):
		var s: Array = stuck[i]; var n: Variant = s[0]; s[3] -= dt; if not is_instance_valid(n): stuck.remove_at(i); continue
		if s[3] <= 0.0 or s[1] != null and not is_instance_valid(s[1]): back(n, "axe"); stuck.remove_at(i); continue
		n.scale = Vector3.ONE * clampf(s[3] / 0.18, 0.02, 1.0); if s[1] != null: var f: Foe = s[1]; n.position = f.breast() + s[2].rotated(Vector3.UP, f.face); n.rotation.y = s[4] + f.face
	for i in range(pools.size() - 1, -1, -1):
		var s: Array = pools[i]; if not is_instance_valid(s[0]): pools.remove_at(i); continue
		s[1] += dt / COOLS; Fx.tell(s[0].get_child(0), {"age": s[1]}); if s[1] >= 1.0: back(s[0], "splat"); pools.remove_at(i)
## Nothing of it is to be seen any more (tools/hits.sh check).
func idle() -> bool: return get_children().all(func(n): return not n.visible)

# ------------------------------------------------------------------ what belongs to one tower
var kits := {}          ## as Fx.kits: a tower's instance id -> its hexagons, and what was made for them
func kit(t: Tower, what: String) -> Node3D:
	var id := t.get_instance_id(); var k: Dictionary = kits.get(id, {})
	if k and not is_same(k.cells, t.cells): drop_kit(k); k.cells = t.cells          # the land has changed, or its reach
	if k.is_empty(): k = {"cells": t.cells, "parts": {}}; kits[id] = k; t.tree_exiting.connect(func(): drop_kit(kits[id]); kits.erase(id), CONNECT_ONE_SHOT)
	if not k.parts.has(what):
		var n: Node3D
		if what == "breath": n = Breath.new(); n.t = t; n.f = self
		elif what == "crack": n = MeshInstance3D.new(); n.mesh = fx.sheet(t); n.material_override = fx.paint("crack")
		else: n = MultiMeshInstance3D.new(); n.multimesh = oil(t) if what.begins_with("oil") else spouts(t); n.material_override = fx.paint(what.trim_suffix("2")); n.custom_aabb = AABB(Vector3(-24, -6, -24), Vector3(48, 20, 48))
		if n is GeometryInstance3D: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visible = false; add_child(n); if what != "breath": n.position = t.position
		k.parts[what] = n
	return k.parts[what]
static func drop_kit(k: Dictionary) -> void:
	for n in k.parts.values(): if is_instance_valid(n): n.queue_free()
	k.parts = {}
func run_kit(t: Tower, what: String, from: Vector3, secs: float) -> void:
	var n := kit(t, what) as GeometryInstance3D; var w := fx.anew(n)
	if what == "crack":
		Fx.tell(n, {"from": from, "front": 0.0, "cool": 0.0}); var goes := secs - 0.75; w.tween_method(func(q: float): n.set_instance_shader_parameter("front", q), 0.6, (goes + 0.25) * ForgeShots.PACE.vent, goes + 0.2); w.tween_method(func(q: float): n.set_instance_shader_parameter("cool", q), 0.0, 1.0, 0.45).set_delay(secs - 0.45)
	else: Fx.tell(n, {"from": from, "age": 0.0, "blue": float(t.law.has("blue"))} if what.begins_with("oil") else {"from": from, "age": 0.0}); w.tween_method(func(q: float): n.set_instance_shader_parameter("age", q), 0.0, secs, secs)
	w.chain().tween_callback(n.hide)
## Every drop comes down when the rule says that whoever stands there is struck.
func oil(t: Tower) -> MultiMesh:
	var r := RandomNumberGenerator.new(); r.seed = t.cell.x * 83 + t.cell.y; var from := t.eye(); var l := []
	if t.d.kind == "pour":          # one heavy gush straight down
		for v: Vector2i in t.cells:
			for i in 26: var p: Vector3 = g.board.over(v) + Vector3(r.randf_range(-0.66, 0.66), 0.05, r.randf_range(-0.66, 0.66)); l.append([p, ForgeShots.POURS + r.randf_range(-0.16, 0.12), r.randf_range(0.26, 0.40), r.randf_range(0.24, 0.52), r.randf()])
		return fx.batch(l, t.position)
	for v: Vector2i in t.cells:
		for i in 11: var p: Vector3 = g.board.over(v) + Vector3(r.randf_range(-0.68, 0.68), 0.05, r.randf_range(-0.68, 0.68)); var at := Vector2(p.x - from.x, p.z - from.z).length() / ForgeShots.PACE.spit; l.append([p, at, minf(at, r.randf_range(0.22, 0.42)), r.randf_range(0.18, 0.46), r.randf()])
	return fx.batch(l.slice(0, 220), t.position)
func spouts(t: Tower) -> MultiMesh:
	var r := RandomNumberGenerator.new(); r.seed = t.cell.x * 71 + t.cell.y; var l := []; var each := 2 if t.cells.size() < 20 else 1
	for v: Vector2i in t.cells:
		for j in each:
			var a := r.randf() * TAU; var p: Vector3 = g.board.over(v) + Vector3(cos(a), 0.0, sin(a)) * r.randf_range(0.1, 0.6)
			for i in 6: l.append([p + Vector3(r.randf_range(-0.07, 0.07), 0.0, r.randf_range(-0.07, 0.07)), r.randf_range(0.35, 1.45) * (1.0 - 0.10 * i), r.randf_range(0.38, 0.62), r.randf_range(0.13, 0.30), r.randf()])
	return fx.batch(l.slice(0, 360), t.position)
func breathe(t: Tower) -> void: kit(t, "breath").burn()

## The smith's blow: sparks fly low over the ground and it glows. Nothing of the colossus: no stones leap, no dust rises.
func anvil(t: Tower, from: Vector3, pace: float, far: float) -> void:
	if g.quiet: return
	var at := from + Vector3(0, 0.45, 0); var look_ := Vector3(t.front().x, 0, t.front().y)
	fx.wave(t, from, Color(1.0, 0.40, 0.06, 0.95), pace, far, 0.8, 0.30, 0.42); fx.ring(from, Color(1.0, 0.52, 0.14), 1.7, 0.30); fx.ring(from, Color(1.0, 0.66, 0.22), 1.0, 0.2); fx.flash(at, Color(1, 0.62, 0.22), 2.4, 0.16)
	fling(sparks, at, 34, 7.4, 0.55, 0.70, 0.28, 7.5, 0.9, 0.17, GOLD, look_ * 1.4); fling(sparks, at + Vector3(0, 0.3, 0), 30, 5.0, 1.7, 0.95, 0.24, 9.0, 0.6, 0.16, Color(1.0, 0.50, 0.10))          # some low over the ground, some high above the heads of those who stand there; fling(drops, at, 5, 2.6, 1.3, 0.6, 0.12, 10.0, 0.3, 0.06, FIRE)
	fx.light(at + Vector3(0, 0.4, 0), Color(1, 0.48, 0.14), 6.0, 5.5, 0.3); fx.shake = maxf(fx.shake, 0.10); g.sfx.play("anvil", -8)

## Behind the title: each of its paints is drawn once, very small, and a few of what flies are made ready.
func rehearse(p: Vector3) -> void:
	for m: Motes in [sparks, smoke, drops]: m.add(p, Vector3.ZERO, 0.5, 0.01, 0.0, 1.0, 0.0, Color(1, 1, 1, 0.01))
	var l := []
	for kind: String in pool: for i in {"axe": 4, "rocket": 6, "lava": 4, "splat": 4}[kind]: var n := build(kind); n.position = p; n.scale = Vector3.ONE * 0.01; n.visible = true; l.append([n, kind]); if n.has_node("Spot"): var s: Node3D = n.get_node("Spot"); s.global_position = p; s.scale = Vector3.ONE * 0.01
	var tmp: Array[Node3D] = []; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); for q in [Vector3.ZERO, Vector3(0.02, 0, 0), Vector3(0, 0, 0.02)]: st.set_uv(Vector2.ZERO); st.add_vertex(q)
	var c := MeshInstance3D.new(); c.mesh = st.commit(); c.material_override = fx.paint("crack"); tmp.append(c)
	for what in ["oil", "spout", "breath"]: var m := MultiMeshInstance3D.new(); m.multimesh = fx.batch([[p, 0.1, 0.5, 0.01, 0.5]], p); m.material_override = fx.paint(what); tmp.append(m)
	for n in tmp: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); n.position = p; Fx.tell(n, {"from": p, "front": 2.0, "age": 0.15, "a": p, "b": p + Vector3(0.02, 0, 0), "e": p + Vector3(0.04, 0, 0)})
	get_tree().create_timer(0.5).timeout.connect(func():
		for n in tmp: if is_instance_valid(n): n.queue_free()
		for q in l: back(q[0], q[1]))

## A steady stream out of the dragon's jaws. It glides to the next one instead of jumping, and runs out when nobody is left.
class Breath extends MultiMeshInstance3D:
	var t: Tower
	var f: FxForge
	var lamp: Glow.Spot          ## painted light, no real lamp
	var to := Vector3.ZERO
	var end := Vector3.ZERO
	var sure := Vector3.ZERO          ## the same two for where the rules have him (Foe.known): its sparks throw the dice of the match, and when they begin must not hang on where he is drawn
	var sure_end := Vector3.ZERO
	var head := 0.0
	var tail := 1.0
	var flow := 0.0
	var pulse := 0.0          ## seconds since the last blow
	var spark := 0.0
	func _ready() -> void:
		var l := []; var r := RandomNumberGenerator.new(); r.seed = 7; for i in 150: l.append([Vector3.ZERO, (i + r.randf()) / 150.0, r.randf(), r.randf_range(0.28, 0.74), r.randf()])
		multimesh = f.fx.batch(l, Vector3.ZERO); material_override = f.fx.paint("breath"); custom_aabb = AABB(Vector3(-900, -30, -900), Vector3(1800, 90, 1800)); lamp = Glow.spot(global_position, Color(1.0, 0.5, 0.18), 5.2, 0.0, self); set_process(false)
	func burn() -> void:
		pulse = 0.0; tail = 0.0; if not visible: head = 0.0; to = t.held.breast() if is_instance_valid(t.held) else t.eye(); end = to; sure = t.held.known() if is_instance_valid(t.held) else to; sure_end = sure; visible = true; set_process(true)
	## On along the ground to the last of his hexagons on this line (its last fifth is thin: whom it burns stands in the thick of it).
	func beyond(from: Vector3, at_: Vector3) -> Vector3:
		var g := f.g; var way := Vector3(at_.x - from.x, 0, at_.z - from.z); var near := way.length(); way = way / maxf(near, 0.01); var far := near
		for i in 24:
			var q := from + way * (near + (i + 1) * 0.5); if not t.cells.has(Hex.at(q.x, q.z)): break
			far = near + (i + 1) * 0.5
		var over := 0.4 + 0.13 * far; if far <= near + 0.01: return at_ + way * (0.2 + over)
		var last := from + way * (far + over); var v := Hex.at(from.x + way.x * far, from.z + way.z * far); last.y = g.board.over(v).y + 0.4 if g.board.known(v) else at_.y; return last
	func _process(dt: float) -> void:
		if not is_instance_valid(t): set_process(false); return
		var g := f.g; pulse += dt; var from := t.eye(); var live: bool = g.state == g.NIGHT and pulse < t.wait() + 0.25          # one of them falls: it burns on where he stood until the next blow finds another, or it would go out with everyone it fells
		if is_instance_valid(t.held) and not t.held.dead and t.cells.has(t.held.cell): var k := 1.0 - exp(-dt * 16.0); to = to.lerp(t.held.breast(), k); sure = sure.lerp(t.held.known(), k)
		var way := Vector3(to.x - from.x, 0, to.z - from.z); way = way / maxf(way.length(), 0.01); var on := 1.0 - exp(-dt * 14.0); var last := beyond(from, to); var sure_ := beyond(from, sure); end = end.lerp(last, on) if head > 0.0 else last; sure_end = sure_end.lerp(sure_, on) if head > 0.0 else sure_
		var step_ := dt * ForgeShots.PACE.flame / maxf(from.distance_to(sure) + sure.distance_to(sure_end), 1.0); flow = fmod(flow + step_, 1.0); head = minf(head + step_, 1.06); if not live: tail += step_
		if tail >= 1.0: visible = false; lamp.strength = 0.0; set_process(false); return
		Fx.tell(self, {"a": from, "b": to, "e": end, "head": head, "tail": tail, "flow": flow}); lamp.at = from.lerp(to, 0.75) + Vector3(0, 0.6, 0); lamp.strength = lerpf(lamp.strength, (1.5 + 0.25 * sin(flow * 40.0)) * (1.0 - tail) * minf(head * 1.5, 1.0), 1.0 - exp(-dt * 10.0))
		if spark - dt <= 0.0 and head > 0.9 and tail <= 0.0: ground_burns(g)
		spark -= dt; if spark <= 0.0 and head > 0.9 and tail <= 0.0: spark = 0.07; f.sparks.add(end + FxForge.any(0.4), way * 1.5 + Vector3(0, randf_range(0.8, 2.2), 0), 0.8, 0.16, 0.5, 1.0, 0.10, FxForge.FIRE); f.smoke.add(end + FxForge.any(0.35) + Vector3(0, 0.4, 0), way * 0.8 + Vector3(0, 0.9, 0), 1.0, 0.7, -0.3, 0.8, 0.3, Color(0.16, 0.13, 0.14, 0.45))
	## The ground along the stream catches fire and stays black, and at the jaws it is white.
	func ground_burns(g: Node3D) -> void:
		var b := f.fx.blaze; var k := Blaze.grade(t); var q := to.lerp(end, b.dice.randf()); var v := Hex.at(q.x, q.z); if not b.again("jaws", t.position, 0.14): b.add(Blaze.STAR, t.eye(), Vector3.ZERO, 0.22, 1.5 * k, Color(1.0, 0.72, 0.34))
		if not g.board.known(v) or g.w.h.get(v, -1) < 0: return
		q.y = g.board.over(v).y; b.licks(q, 0.35, 1, FxForge.FIRE, 0.72 * k); if not b.again("burnt", q, 2.2, 1.1): b.add(Blaze.SCORCH, q + Vector3(0, 0.05, 0), Vector3.ZERO, 3.4, 1.7 * k, FxForge.FIRE)
