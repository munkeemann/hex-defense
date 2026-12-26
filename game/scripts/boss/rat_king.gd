extends RefCounted
## THE RAT KING: no big body, but MANY tiny quick rats, each a Foe of its own with hardly any health. So every rule of the towers holds by itself: what strikes many at once mows them down, one heavy blow kills one rat.
## When FALLEN of them are slain the rest scatter: he is beaten. One wears the crown; if he falls the next one takes it. What one sees is one MultiMesh (Swarm below), no model for any of them.
const FALLEN := 0.8           ## so many of them must fall
const WIDE := 0.60            ## how far from the middle of the road they run, and where rock, water or a tower stands beside it
const TIGHT := 0.34
const PURSE := 5
static func rehearse(g: Node3D) -> void:
	var s := Swarm.new(); s.g = g; g.add_child(s); s.multimesh.visible_instance_count = 1; s.set_process(false); s.multimesh.set_instance_transform(0, Transform3D(Basis.from_scale(Vector3.ONE * 0.002), g.look)); s.crown.visible = true; s.crown.position = g.look; s.crown.scale = Vector3.ONE * 0.002; g.get_tree().create_timer(0.6).timeout.connect(s.queue_free)
static func begin(g: Node3D, f: Foe) -> void:
	var r := Kings.rng(g, f); f.court.side = r.randf_range(-1.0, 1.0); f.lane = f.court.side * WIDE; f.stop = r.randf_range(0.10, 0.62); f.s += r.randf_range(-0.2, 0.2)
	f.d.gold = PURSE if f.court.nr % PURSE == 0 else 0          # one coin in five, five times as much: ninety coins at once are a jolt
	var m := pack(g); m.seen = maxi(m.seen, f.court.nr + 1); if m.all == 0: m.all = 1 + g.queue.filter(func(q): return q.size() > 5 and q[5] == "boss").size() + f.court.nr
	if g.quiet or f.bare: return
	if f.model: f.remove_child(f.model); f.model.queue_free()
	f.model = Node3D.new(); f.add_child(f.model); f.skin.clear(); f.ap = null; f.by_hand = false
	if not is_instance_valid(m.swarm): m.swarm = Swarm.new(); m.swarm.g = g; g.add_child(m.swarm)
	m.swarm.take(f, r.randf())
## What the whole pack knows of tonight: how many came, how many fell, and who draws them.
static func pack(g: Node3D) -> Dictionary:
	if not g.has_meta("rats"): g.set_meta("rats", {"all": 0, "seen": 0, "fell": 0, "swarm": null, "done": false})
	return g.get_meta("rats")
static func left(g: Node3D) -> float: var m := pack(g); return clampf(1.0 - m.fell / (FALLEN * maxf(m.all, 1.0)), 0.0, 1.0)
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if f.dead: return
	if pack(g).done:          # beaten: a few of them give up in every step, so within half a second all are gone
		if g.night_t != pack(g).get("at", -1.0): g.get_meta("rats").at = g.night_t; g.get_meta("rats").now = 0
		if g.get_meta("rats").now < 2: g.get_meta("rats").now += 1; f.shield = 0; f.rises = 0; f.hurt(f.hp + 1.0, g)
		return
	if f.court.get("on") != f.cell: f.court.on = f.cell; f.court.lane = f.court.side * room(g, f)
	var to: float = f.court.lane; if f.lane != to: f.lane = move_toward(f.lane, to, dt * 0.7)
## Rock, deep water or a tower beside his hexagon: they squeeze.
static func room(g: Node3D, f: Foe) -> float:
	var c: Vector2i = f.cell; var h: int = g.w.h.get(c, 0); var ahead: Vector2i = f.path[mini(f.i + 1, f.path.size() - 1)]; var behind: Vector2i = f.path[maxi(f.i - 1, 0)]
	for d: Vector2 in Hex.DIRS:
		var p := Hex.centre(c) + d * Hex.S3; var v := Hex.at(p.x, p.y); if v == ahead or v == behind: continue
		if absi(g.w.h.get(v, 0) - h) > 1 or g.w.occ.has(v): return TIGHT
	return WIDE
static func fell(g: Node3D, f: Foe) -> void:
	var m := pack(g); m.fell += 1; if is_instance_valid(m.swarm): m.swarm.falls(f, not m.done)
	if m.done or m.fell < ceili(m.all * FALLEN): return
	m.done = true; g.queue = g.queue.filter(func(q): return not (q.size() > 5 and q[5] == "boss")); g.run.boss_past.clear()          # beaten: who slipped through before does not bring him back
	if not g.quiet: g.hud.shout("The rats scatter!", Kings.GOLD)
static func over(g: Node3D) -> void:
	if not g.has_meta("rats"): return
	var m := pack(g); if is_instance_valid(m.swarm): m.swarm.ends = true
	g.remove_meta("rats")

## All of them in one MultiMesh: moved once a frame from where the Foes are. Nothing here is a rule.
class Swarm extends MultiMeshInstance3D:
	const MOST := 220; const TALL := 1.25; const BOUND := 0.95          ## how big a rat is, and how far one bound carries him
	const RUN := 1; const FLUNG := 2; const FLEES := 3; const CLINGS := 4
	var g: Node3D; var ends := false; var rats: Array[Rat] = []; var king: Rat; var crown := MeshInstance3D.new(); var bar := MultiMeshInstance3D.new(); var nums := PackedFloat32Array()
	static var paint: ShaderMaterial
	class Rat:
		var f: Foe; var what := 1; var t := 0.0; var at: Vector3; var was: Vector3; var yaw := 0.0; var tip := 0.0; var fur := 0.0; var run := 0.0; var go: Vector3; var up := 0.0; var tall := 1.0
	func _init() -> void:
		name = "Swarm"; multimesh = MultiMesh.new(); multimesh.transform_format = MultiMesh.TRANSFORM_3D; multimesh.use_custom_data = true; multimesh.mesh = Models.mesh("units", "rat"); multimesh.instance_count = MOST; multimesh.visible_instance_count = 0; nums.resize(MOST * 16)
		if not paint: paint = ShaderMaterial.new(); paint.shader = load("res://shaders/rat.gdshader")
		material_override = paint; custom_aabb = AABB(Vector3(-500, -50, -500), Vector3(1000, 100, 1000)); extra_cull_margin = 0.0
		crown.mesh = Models.mesh("units", "rat_crown"); crown.visible = false; add_child(crown)
	func _ready() -> void:
		Foe.dress(self); var b: MultiMeshInstance3D = g.bars; bar.multimesh = MultiMesh.new(); bar.multimesh.transform_format = MultiMesh.TRANSFORM_3D; bar.multimesh.use_custom_data = true; bar.multimesh.use_colors = true; bar.multimesh.mesh = b.multimesh.mesh; bar.multimesh.instance_count = 1; bar.multimesh.visible_instance_count = 0
		bar.material_override = b.material_override; bar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; bar.custom_aabb = custom_aabb; bar.multimesh.set_instance_color(0, g.TINTS[1]); add_child(bar)
	func take(f: Foe, fur: float) -> void:
		var r := Rat.new(); r.f = f; r.fur = fur; r.run = fur * 7.0; r.at = f.position; r.was = r.at; r.tall = TALL * (0.86 + 0.3 * fposmod(fur * 7.3, 1.0)); rats.append(r)
	## One is struck down: he is flung off the road and gone in a puff. Once they are beaten the others run for it.
	func falls(f: Foe, flung: bool) -> void:
		for r in rats: if r.f == f:
			r.f = null; r.t = 0.0; r.what = FLUNG if flung else FLEES; var a := r.yaw + (1.0 if f.lane > 0.0 else -1.0) * randf_range(0.7, 2.2) * -1.0; r.go = Vector3(-sin(a), 0, -cos(a)) * (randf_range(1.6, 3.2) if flung else randf_range(2.6, 4.2)); r.up = randf_range(2.0, 3.4); if not flung: r.yaw = a
			if r == king: king = null
			return
	func _process(dt: float) -> void:
		var n := 0; var o := 0; var b := nums; var gate: Vector3 = g.castle.position; var keep: Array[Rat] = []
		for r in rats:
			var on := 1.0; var roll := 0.0; var k := r.tall; var sign_ := 0.0; var f: Variant = r.f
			if r.what == RUN and (not is_instance_valid(f) or f.dead): r.f = null; f = null; r.what = CLINGS; r.t = 0.0          # he has struck the gate, or the night is over
			if f != null:
				var p: Vector3 = f.at; var dx := p.x - r.was.x; var dz := p.z - r.was.z; var way := sqrt(dx * dx + dz * dz)
				if way > 0.002: r.tip = lerpf(r.tip, atan2(p.y - r.was.y, way), minf(dt * 14.0, 1.0)); r.run += way / BOUND
				r.was = p; r.at = p; r.yaw = f.face; sign_ = 1.0 if f.flash_t > 0.0 else -1.0 if f.slow > 0.0 or f.frozen > 0.0 and not f.reels else 0.0
				if f.at_gate:          # up the gate they go, one over the other
					var u := clampf(1.0 - maxf(f.swing, 0.0) / 0.4, 0.0, 1.0); var to := gate - p; to.y = 0.0; to = to.normalized(); r.at = p + to * (0.9 * u) + Vector3(0, (0.5 + 1.5 * r.fur) * u * u + 0.35 * sin(u * PI), 0); r.tip = lerpf(0.5, 1.35, u); r.run += dt * 3.0
			else:
				r.t += dt
				match r.what:
					FLUNG: r.at += r.go * dt; r.up -= 9.0 * dt; r.at.y = maxf(r.at.y + r.up * dt, r.was.y); roll = minf(r.t * 9.0, PI); on = 0.0; k *= 1.0 - smoothstep(0.42, 0.70, r.t); if r.t > 0.7: puff(r); continue
					FLEES: r.at += r.go * dt; r.run += r.go.length() * dt / BOUND; r.tip = 0.0; k *= 1.0 - smoothstep(0.7, 1.1, r.t); if r.t > 1.1: puff(r); continue
					CLINGS: k *= 1.0 - smoothstep(0.10, 0.45, r.t); r.run += dt * 3.0; if r.t > 0.45: continue
			keep.append(r); if n >= MOST: continue
			if r == king: k *= 1.8
			var cy := cos(r.yaw) * k; var sy := sin(r.yaw) * k; var X := Vector3(cy, 0, -sy); var Y := Vector3(0, k, 0); var Z := Vector3(sy, 0, cy)          # on the level, as most of them are
			if absf(r.tip) > 0.02 or roll > 0.0:
				var ct := cos(r.tip); var st := sin(r.tip); var cr := cos(roll); var sr := sin(roll)
				X = Vector3(cy * cr + sy * st * sr, ct * k * sr, -sy * cr + cy * st * sr); Y = Vector3(-cy * sr + sy * st * cr, ct * k * cr, sy * sr + cy * st * cr); Z = Vector3(sy * ct, -st * k, cy * ct)
			var y := r.at.y + (0.24 * k * sin(roll * 0.5) if roll > 0.0 else 0.0)
			b[o] = X.x; b[o + 1] = Y.x; b[o + 2] = Z.x; b[o + 3] = r.at.x; b[o + 4] = X.y; b[o + 5] = Y.y; b[o + 6] = Z.y; b[o + 7] = y; b[o + 8] = X.z; b[o + 9] = Y.z; b[o + 10] = Z.z; b[o + 11] = r.at.z
			b[o + 12] = fposmod(r.run, 1.0); b[o + 13] = on; b[o + 14] = r.fur; b[o + 15] = sign_; o += 16; n += 1
			if r == king: crown.transform = Transform3D(Basis(X, Y, Z), Vector3(r.at.x, y + 0.05 * k * (1.0 + sin(r.run * TAU + 0.7)), r.at.z))
		rats = keep; multimesh.buffer = b; multimesh.visible_instance_count = n
		if king == null or not is_instance_valid(king.f): choose()
		crown.visible = king != null; bar.multimesh.visible_instance_count = int(king != null and not ends)
		if king:
			var w: float = 1.5 * lerpf(0.95, 1.45, smoothstep(14.0, 44.0, g.zoom)); bar.multimesh.set_instance_transform(0, Transform3D(Basis.from_scale(Vector3(w, 0.19, 1)), king.at + Vector3(0, 2.6, 0))); bar.multimesh.set_instance_custom_data(0, Color(Kings.file("rat_king").left(g) if not ends else 0.0, 0, 0, 0))
		if ends and rats.is_empty(): queue_free()
	func puff(r: Rat) -> void: g.fx.dust(r.at, 3, 0.16, Color("8d8170"))
	## The crown goes to the one in the middle of the pack.
	func choose() -> void:
		king = null; var m := Vector3.ZERO; var c := 0
		for r in rats: if r.what == RUN: m += r.at; c += 1
		if c == 0: return
		m /= c; var least := INF
		for r in rats: if r.what == RUN and not r.f.at_gate and r.at.distance_squared_to(m) < least: least = r.at.distance_squared_to(m); king = r
