extends RefCounted
## The Night Mother. She throws webs over the towers beside the road: for six seconds they keep half of their pace. Three acts, three answers:
## her silver shell, for what breaks armor; then she draws in her legs, throws five sacs on the road before her and waits, and out of each run six tiny quick spiders: every one that falls takes a thirtieth of this act from her, a sac that is broken in time all six; at last the shell has burst, she runs, and all her silk burns like tinder.
const C := Color(0.72, 0.62, 1.0)
const WEB := {"near": 3, "many": 4, "pace": 0.5, "secs": 6.0, "every": [8.0, 9.0, 7.0], "warn": 1.0, "takes": 1.4, "flies": 0.66, "lands": 1.0}
const SAC := {"many": 5, "brood": 6, "first": 4.0, "then": 1.6, "apart": 2, "secs": 30.0, "feels": 0.15}          ## the first sac opens after so long, each further one later; she waits so long at the most
const QUICK := 1.4            ## her pace without the shell
static func begin(_g: Node3D, f: Foe) -> void: Great.begin(f, 0.58, Color(0.52, 0.58, 0.85)); f.court.next = 3.5;
static func step(g: Node3D, f: Foe, dt: float) -> void:
	var m := f.court
	if m.t == 0.0: Great.enter(g, f, "The Night Mother!", C, "mother_hiss")
	m.t += dt; Great.wane(f, dt); var was: int = m.stage
	if m.has("sent"): withdraw(g, f, dt)
	elif Great.stage(f) > was and f.frozen < Great.TURN:
		if m.stage == 1 or not m.has("laid"): m.laid = true; m.hint = "Slay her brood: it wounds her"; Great.turn(g, f, "Her brood comes!", C, "mother_hiss"); lay(g, f)
		else: shed(g, f)
	elif m.stage == 2 and f.armored: shed(g, f)
	brood(g, f, dt); if not m.has("sent"): web(g, f, dt)
static func want(_g: Node3D, f: Foe) -> String: return "many" if f.court.has("sent") else "armor" if f.armored else "fire"
static func weak(g: Node3D, f: Foe, t: Tower) -> bool: return Great.good(g, f, t, want(g, f))
static func felt(g: Node3D, f: Foe, t: Tower, n: float) -> float: return Great.feel(g, f, t, n * (SAC.feels if f.court.has("sent") else 1.0), want(g, f), 2.0 / 3.0 if not f.court.has("laid") else 1.0 / 3.0 if f.armored else 0.0)
## Her shell is gone: no armor any more, but she runs.
static func shed(g: Node3D, f: Foe) -> void:
	Great.turn(g, f, "Her shell bursts, she runs!", C, "mother_hiss"); f.traits = ["big"]; f.armored = false; f.opened = false; f.speed *= QUICK; f.d = f.d.duplicate(); f.d.speed = f.speed; if g.quiet: return
	Great.drop(g, f, "Shell", Vector3(0, 0, 2.6)); g.fx.chips(f.breast(), Color("dfe5ee"), 16); g.sfx.play("hollow_crown", -4, 1.2)
# ------------------------------------------------------------------ webs
static func web(g: Node3D, f: Foe, dt: float) -> void:
	var m := f.court; if m.has("due"):
		m.due -= dt
		if not m.has("spins") and m.due <= 0.0:
			if f.at_gate: m.erase("due"); return
			m.spins = true; Great.act(f, "spin", WEB.takes)
		if m.has("spins") and not m.has("flown") and m.due <= -WEB.flies: m.flown = true; throw(g, f)
		if m.due <= -WEB.lands:
			for k in ["due", "spins", "flown"]: m.erase(k)
			for t: Variant in m.aims: if is_instance_valid(t): Great.lay(f, t, WEB.pace, WEB.secs); if not g.quiet: net(g, t)
		return
	m.next -= dt; if m.next > 0.0 or not Great.able(f): return
	var l := Great.reach(g, f, WEB.near, WEB.many); if l.is_empty(): m.next = 0.5; m.erase("had"); return
	m.next = WEB.every[m.stage]; m.due = WEB.warn; m.aims = l; for t: Tower in l: Great.warn(g, t, C, WEB.warn + WEB.lands)
	if not g.quiet and not m.has("said"): m.said = true; g.hud.shout("Webbed towers are half as fast", C)
static func throw(g: Node3D, f: Foe) -> void:
	if g.quiet: return
	g.sfx.play("mother_web", -4); var h := Great.part(f, "Hand"); var a := h.global_position if h else f.breast()
	for t: Variant in f.court.aims: if is_instance_valid(t): var b: Vector3 = t.position + Vector3(0, t.tall, 0); g.fx.streak([a, a.lerp(b, 0.5) + Vector3(0, 1.4, 0), b], Color(0.93, 0.92, 1.0, 0.95), 0.10, 0.34, 0.5)
static var _net: ArrayMesh
static var _silk: StandardMaterial3D
## A web like a tent: eight threads from the top down to a circle, four rounds between them. One mesh for all, 384 triangles.
static func mesh() -> ArrayMesh:
	if _net: return _net
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var at := func(i: int, k: float) -> Vector3: var a := i * TAU / 8.0; return Vector3(cos(a) * k, 1.0 - k * (1.55 - 0.55 * k), sin(a) * k)
	var strip := func(a: Vector3, b: Vector3, wide: float) -> void:
		var side := (b - a).cross(Vector3((a.x + b.x) * 0.5, 0.6, (a.z + b.z) * 0.5)).normalized() * wide; for p: Vector3 in [a - side, a + side, b + side, a - side, b + side, b - side]: st.add_vertex(p)
	for i in 8:
		for k in 4: strip.call(at.call(i, k / 4.0), at.call(i, (k + 1) / 4.0), 0.020)
		for k in [0.3, 0.52, 0.76, 1.0]: var a: Vector3 = at.call(i, k); var b: Vector3 = at.call(i + 1, k); var mid := (a + b) * 0.5 * Vector3(0.9, 1.0, 0.9) - Vector3(0, 0.02, 0); strip.call(a, mid, 0.015); strip.call(mid, b, 0.015)
	_net = st.commit(); _silk = StandardMaterial3D.new(); _silk.albedo_color = Color(0.93, 0.93, 1.0, 0.92); _silk.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _silk.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _silk.cull_mode = BaseMaterial3D.CULL_DISABLED; return _net
static func net(g: Node3D, t: Tower) -> void:
	var n := MeshInstance3D.new(); n.mesh = mesh(); var m: StandardMaterial3D = _silk.duplicate(); n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; Great.keep(g).add_child(n); n.global_position = t.position + Vector3(0, 0.1, 0); var r: float = 1.02 * t.wide(); var h: float = t.tall * 1.06; n.scale = Vector3(r * 1.7, h * 1.3, r * 1.7)
	var w := n.create_tween(); w.tween_property(n, "scale", Vector3(r, h, r), 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); w.tween_interval(WEB.secs - 0.8); w.tween_property(m, "albedo_color:a", 0.0, 0.5); w.tween_callback(n.queue_free)
# ------------------------------------------------------------------ sacs
static func lay(g: Node3D, f: Foe) -> void:
	f.court.sent = []; f.court.hold = SAC.secs
	for k in SAC.many:
		var o := Great.one(g, f, "brood_sac"); o.i = clampi(f.i + 2 + SAC.apart * k, 0, maxi(f.path.size() - 6, mini(f.i, f.path.size() - 2))); o.s = 0.5; o.cell = o.path[o.i]; o.lane = 0.0; o.on = -1; o.place(g); o.court = {"egg": SAC.first + SAC.then * k, "by": f}; f.court.sent.append([o, SAC.brood / 90.0, false]); if g.quiet: continue
		var s := Great.part(f, "Sac%d" % (k + 1)); var a: Vector3 = (s.global_position if s else f.breast()) - o.position; if s: s.visible = false
		o.model.position = a; o.create_tween().tween_method(func(q: float): o.model.position = a * (1.0 - q) + Vector3(0, 5.0 * q * (1.0 - q), 0), 0.0, 1.0, 0.7 + 0.12 * k); g.sfx.play("mother_sac", -6, 0.8 + 0.05 * k)
## She waits, legs drawn in, until her brood is gone, or not longer than she can.
static func withdraw(g: Node3D, f: Foe, dt: float) -> void:
	var m := f.court; m.hold -= dt; Great.stage(f); if not m.has("waits") and not f.at_gate and f.frozen <= 0.0: Great.wait(f, "idle", m.hold)
	if Great.sent(g, f, m.sent) and m.hold > 0.0: return
	m.erase("sent"); m.erase("hint"); Great.go(f)
static func brood(g: Node3D, f: Foe, dt: float) -> void:
	for o: Foe in g.foes.duplicate():
		if o.kind != "brood_sac" or o.dead or not o.court.has("egg"): continue
		o.court.egg -= dt; if o.court.egg > 0.0: continue
		var by: Variant = o.court.by; var l: Array = by.court.get("sent", []) if is_instance_valid(by) else []; for x: Array in l.duplicate(): if is_same(x[0], o): l.erase(x)
		for i in SAC.brood: var k := Great.one(g, o, "spiderling"); if is_instance_valid(by) and by.court.has("sent"): l.append([k, 1.0 / 90.0, false])
		for i in SAC.brood: var k: Foe = g.foes[-1 - i]; k.lane = -0.36 + 0.18 * i; k.s = clampf(o.s + 0.08 * (i % 3) - 0.08, 0.0, 0.95); k.frozen = 0.3 + 0.12 * i; k.reels = true; k.place(g)
		wither(g, o); if not g.quiet: g.fx.burst(o.breast(), g.fx.sphere, g.fx.matte(Color("e6e2f2")), 12, 3.4, 0.7, 0.3, 1.0, -3.0, 80.0, 0.3); g.sfx.play("mother_sac", -4)
## An empty sac, or one whose mother has fallen: it is gone and nobody has killed it.
static func wither(g: Node3D, o: Foe) -> void:
	o.dead = true; g.foes.erase(o); g.total -= 1; if g.quiet: o.queue_free()
	else: o.fall()
static func fell(g: Node3D, f: Foe) -> void:
	for o: Foe in g.foes.duplicate(): if o.kind == "brood_sac" and not o.dead: wither(g, o)
	Great.fall(g, f, "night_mother", C, "mother_hiss", [[1.2, 0.25], [2.2, 0.42]])
static func over(g: Node3D) -> void: Great.loose(g)
