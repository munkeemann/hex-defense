extends RefCounted
## The Ash Wyrm. He flies straight over the land like every wyvern, and only what strikes the air can reach him. A third of his health gone, or not quite half of the way behind him, he comes down on the road and walks: now everybody can. At his last third he takes wing once more, for a few hexagons, and comes down again well before the castle.
## On the wing he is weak against all that strikes the air. On the road his scales are armor, and what breaks it is his bane. At last he burns, and the fire eats most of every blow: that act is about the cold. So long in frost or in water, or struck by what comes from the water, and he is quenched, and everything finds him; without it he burns out by himself, only later.
## His fire: the towers it is meant for are ringed first, then he stands and breathes, and they are silent for three seconds. Never the same tower twice running, never more than three.
const C := Color(1.0, 0.52, 0.18)
const FAR := 0.45             ## so much of his flight at the most: whoever has nothing against flyers on this side still has the road
const WALK := [0.62, 1.3]    ## how fast he walks, at least and at the most:
const ROAD := 60.0            ## so many seconds he takes for the rest of his road if that lies between them
const HOP := 13               ## the second flight, in steps of the road
const LAST := 9               ## and so many steps before the castle he is on the ground at the latest
const BURN := {"secs": 24.0, "cold": 2.0, "feels": 0.45, "drop": 0.12}          ## he burns so long, or until so many seconds of cold; so much of a blow gets through; a blow from the water or a flash counts as so much cold
const FIRE := {"near": 3, "many": 3, "secs": 3.0, "every": [6.5, 6.0, 4.8], "warn": 0.9, "takes": 2.0, "bites": 1.2}
static func begin(g: Node3D, f: Foe) -> void:
	Great.begin(f, 1.0, Color(0.72, 0.20, 0.03)); f.court.mode = "fly"; f.court.next = 3.0; f.high = 2.6; pace(f, 1.25)
	f.court.road = g.way(f.from, 1); if f.bare: return
	# two gaits: the clip "walk" is his flight; on the ground "crawl" takes its place, in a library of his own
	var lib: AnimationLibrary = f.ap.get_animation_library(""); f.court.lib = lib; var own := AnimationLibrary.new(); for k in lib.get_animation_list(): own.add_animation(k, lib.get_animation({"walk": "crawl", "crawl": "walk"}.get(k, k)))
	for k: String in ["walk", "crawl"]: own.get_animation(k).loop_mode = Animation.LOOP_LINEAR
	f.court.legs = own
static func gait(f: Foe, on_foot: bool) -> void:
	f.gait = 0.47 if on_foot else 1.0; f.pace = -1.0; if f.bare: return
	f.ap.stop(); f.ap.remove_animation_library(""); f.ap.add_animation_library("", f.court.legs if on_foot else f.court.lib); f.now = ""
static func step(g: Node3D, f: Foe, dt: float) -> void:
	var m: Dictionary = f.court
	if m.t == 0.0: Great.enter(g, f, "The Ash Wyrm!", C, "wyrm_roar")
	m.t += dt; Great.wane(f, dt); glide(f, dt); smoke(g, dt); if not g.quiet: look(f, dt); stream(g, f, dt)
	var part := Great.stage(f)
	match m.mode:
		"fly": if f.frozen <= 0.0 and (part > 0 or f.i >= int(f.path.size() * FAR)): land(g, f, nearest(g, f), "He lands, his scales are armor")
		"hop": if f.i >= f.path.size() - 1: land(g, f, m.to, "")
		"walk": if part == 2 and not m.has("hopped") and Great.able(f): m.hopped = true; m.burn = BURN.secs; m.cold = 0.0; m.hint = "He burns: frost and water quench him"; f.traits = ["big"]; f.armored = false; Great.turn(g, f, "The Wyrm rages!", C, "wyrm_roar"); m.rise = true
	if m.has("rise") and f.frozen <= 0.0: m.erase("rise"); if f.i + LAST + 4 < f.path.size() and not f.at_gate: rise(g, f)
	burn(g, f, dt); fire(g, f, dt)
static func burn(g: Node3D, f: Foe, dt: float) -> void:
	var m := f.court; if not m.has("burn"): return
	m.burn -= dt; if f.slow > 0.0 or not f.air and g.w.h.get(f.cell, 0) < 0: m.cold += dt
	var out: bool = m.cold >= BURN.cold; if not out and m.burn > 0.0:
		if not g.quiet: m.lick = m.get("lick", 0.0) - dt; if m.lick <= 0.0: m.lick = 0.12; g.fx.burst(f.breast() + Vector3(0, 0.3, 0), g.fx.sphere, flame(1 + randi() % 2), 7, 2.0, 0.6, 0.6, 1.0, 2.0, 50.0, 1.3)
		return
	m.erase("burn"); m.quenched = out; m.hint = "Quenched: every blow +75%" if out else "His fire is spent"; if g.quiet: return
	g.hud.shout("The Wyrm is quenched!" if out else "His fire is spent", Color("ffd865") if out else C); g.sfx.play("wyrm_fire", -6, 1.6); g.fx.burst(f.breast(), g.fx.sphere, g.fx.matte(Color("dfe6ee")), 26, 3.4, 1.4, 0.8, 1.0, 1.4, 70.0, 1.4)
static func want(_g: Node3D, f: Foe) -> String: return "" if f.court.has("quenched") else "water" if f.court.has("hopped") else "air" if f.air else "armor"
static func weak(g: Node3D, f: Foe, t: Tower) -> bool: return f.court.get("quenched", false) or not f.court.has("burn") and Great.good(g, f, t, want(g, f))
static func felt(g: Node3D, f: Foe, t: Tower, n: float) -> float:
	var m := f.court; if m.has("burn"): m.cold += BURN.drop if t != null and Kings.suits(g, "water", t, f) else 0.0; return n * BURN.feels
	if m.has("hopped"): return n * Kings.MORE if m.get("quenched", false) else n
	return Great.feel(g, f, t, n, want(g, f), 1.0 / 3.0 if m.stage > 0 or not f.air else 2.0 / 3.0)
## The hexagon of the road where he comes down: the one next to him, but neither at its beginning nor near the castle.
static func nearest(_g: Node3D, f: Foe) -> int:
	var road: Array[Vector2i] = f.court.road; var a := mini(int(road.size() * 0.3), maxi(road.size() - LAST - 1, 0)); var b := clampi(int(road.size() * 0.65), a + 1, maxi(road.size() - LAST, a + 1)); var at := a; var least := INF
	for i in range(a, mini(b, road.size())): var d := Hex.centre(road[i]).distance_squared_to(Vector2(f.at.x, f.at.z)); if d < least: least = d; at = i
	return at
static func onto(f: Foe, path: Array[Vector2i], i: int, air: bool) -> void:
	f.path = path; f.i = i; f.s = 0.5; f.cell = path[i]; f.air = air; f.plain = not air; f.traits = ["air", "big"] if air else ["big"]; f.haste = PackedFloat32Array(); f.road = null; f.on = -1; f.mids = PackedVector2Array(); f.pulled = false; f.sunk = 0.0; f.woes.erase("low"); f.woes.erase("push"); f.told = Vector2i(-999, -999); f.swing = -1.0; f.at_gate = false; Foe.moved += 1; if f.shade: f.shade.visible = air
static func pace(f: Foe, k: float) -> void: f.speed = k; f.d = f.d.duplicate(); f.d.speed = k
static func land(g: Node3D, f: Foe, to: int, words: String) -> void:
	var was := f.at; var road: Array[Vector2i] = f.court.road; onto(f, road, to, false); f.court.mode = "walk"; var hard: bool = not f.court.has("hopped"); if hard: f.traits = ["armor", "big"]
	f.armored = hard; f.opened = false; var left := (road.size() - to) * 1.732; if not f.court.has("walks"): f.court.walks = clampf(left / ROAD, WALK[0], WALK[1])
	pace(f, f.court.walks * (1.2 if f.court.has("hopped") else 1.0)); f.court.next = maxf(f.court.next, 2.5); f.court.erase("due"); f.place(g); from(f, was); gait(f, true); Great.act(f, "land", 1.1); if g.quiet: return
	if words: g.hud.shout(words, C)
	f.court.lands = 0.85
static func rise(g: Node3D, f: Foe) -> void:
	var was := f.at; var road := f.path; var to := mini(f.i + HOP, road.size() - LAST); f.court.to = to; f.court.mode = "hop"; f.armored = false; onto(f, line(road[f.i], road[to]), 0, true); pace(f, 1.25); f.court.erase("due"); f.place(g); from(f, was); gait(f, false); Great.act(f, "rise", 1.1); if g.quiet: return
	g.sfx.play("wyrm_fire", -8, 0.6); g.fx.dust(was, 16, 0.8, Color("9a8f82")); g.fx.ring(was, Color(C, 0.7), 4.5, 0.7)
## A straight line over the land from here to there, as Flight.way draws it.
static func line(a: Vector2i, b: Vector2i) -> Array[Vector2i]:
	var o: Array[Vector2i] = []; var n := maxi(Hex.dist(a, b), 2); for i in n + 1: var p := Hex.centre(a).lerp(Hex.centre(b), float(i) / n) + Vector2(0.0013, 0.0021); o.append(a if i == 0 else b if i == n else Hex.at(p.x, p.y))
	return o
## He is on the road at once, for all who aim; what one sees glides there from where he was.
static func from(f: Foe, was: Vector3) -> void: if not f.bare: f.court.off = was - f.at; f.court.off_t = 0.0; f.model.position = f.court.off
static func glide(f: Foe, dt: float) -> void:
	if f.bare or not f.court.has("off"): return
	f.court.off_t += dt; var k := clampf(f.court.off_t / 1.0, 0.0, 1.0); f.model.position = f.court.off * (1.0 - k * k * (3.0 - 2.0 * k)); if k >= 1.0: f.court.erase("off")
## First the rings, then the breath, then three seconds of silence.
static func fire(g: Node3D, f: Foe, dt: float) -> void:
	var m := f.court; if m.has("due"):
		m.due -= dt
		if m.has("burns") and m.due <= -FIRE.bites: strike(g, f)
		elif not m.has("burns") and m.due <= 0.0:
			if f.at_gate: m.erase("due"); return
			m.burns = true; Great.act(f, "breathe" if f.air else "spew", FIRE.takes); if not g.quiet: m.blows = 1.65; g.sfx.play("wyrm_fire", -3)
		return
	m.next -= dt; if m.next > 0.0 or not Great.able(f) or m.has("rise"): return
	var l := Great.reach(g, f, FIRE.near, FIRE.many); if l.is_empty(): m.next = 0.5; m.erase("had"); return
	m.next = FIRE.every[m.stage]; m.due = FIRE.warn; m.aims = l; for t: Tower in l: Great.warn(g, t, C, FIRE.warn + FIRE.bites)
	if not g.quiet and not m.has("said"): m.said = true; g.hud.shout("His fire silences towers for 3 s", C)
static func strike(g: Node3D, f: Foe) -> void:
	var m := f.court; m.erase("due"); m.erase("burns")
	for t: Variant in m.aims:
		if not is_instance_valid(t): continue
		Great.lay(f, t, 0.0, FIRE.secs); if g.quiet: continue
		var p: Vector3 = t.position + Vector3(0, t.tall * 0.6, 0); g.fx.burst(p, g.fx.sphere, Models.mat("glow_fire"), 9, 3.0, 0.5, 0.42, 1.0, 1.4, 85.0, 0.5); g.fx.ring(t.position, C, 1.5 * t.wide(), 0.5); g.fx.shake = maxf(g.fx.shake, 0.08)
## The stream from his maw to the towers: round lumps of fire, white hot in his mouth, red and wide where they arrive. At most forty at once.
static func stream(g: Node3D, f: Foe, dt: float) -> void:
	if not f.court.has("blows"): return
	f.court.blows -= dt; if f.court.blows <= 0.0 or f.dead: f.court.erase("blows"); return
	if f.court.blows > 0.95: return
	var maw := Great.part(f, "Maw"); if maw == null: return
	f.court.puff = f.court.get("puff", 0.0) - dt; var a := maw.global_position
	while f.court.puff <= 0.0:
		f.court.puff += 0.022; f.court.shot = f.court.get("shot", 0) + 1; var t: Variant = f.court.aims[f.court.shot % f.court.aims.size()]; if not is_instance_valid(t): continue
		var b: Vector3 = t.position + Vector3(randf_range(-0.5, 0.5), t.tall * 0.6 + randf_range(-0.3, 0.4), randf_range(-0.5, 0.5)); var n: MeshInstance3D = g.fx.one(g.fx.sphere, flame(0), a); n.scale = Vector3.ONE * 0.2; var big := randf_range(0.8, 1.25)
		var w := n.create_tween(); w.tween_method(func(k: float): n.global_position = a.lerp(b, k) + Vector3(0, 0.9 * k * k * k, 0); n.scale = Vector3.ONE * big * (0.22 + 1.25 * k) * (1.0 - maxf(k - 0.82, 0.0) * 4.0); n.material_override = flame(0 if k < 0.35 else 1 if k < 0.7 else 2), 0.0, 1.0, 0.42); w.tween_callback(n.queue_free)
		if f.court.shot % 9 == 0: g.fx.light(a.lerp(b, 0.5), C, 5.0, 8.0, 0.3); g.fx.sparks(a, Color(1, 0.7, 0.3), 5, 3.0, 0.2)
static var hot := []
static func flame(i: int) -> StandardMaterial3D:
	if hot.is_empty(): for c: String in ["ffe9a0", "ffa62b", "f0541c"]: var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(c); hot.append(m)
	return hot[i]
## While he breathes he turns to the towers it is meant for, and back afterwards.
static func look(f: Foe, dt: float) -> void:
	if f.bare or not (f.court.has("aims") or f.court.has("bend")): return
	var want := 0.0
	if f.court.has("due") or f.court.has("blows"):
		var p := Vector3.ZERO; var n := 0; for t: Variant in f.court.aims: if is_instance_valid(t): p += t.position; n += 1
		if n: p = p / n - f.position; want = clampf(angle_difference(f.face, Hex.yaw(Vector2(p.x, p.z))), -1.9, 1.9)
	f.court.bend = lerpf(f.court.get("bend", 0.0), want, clampf(dt * 5.0, 0.0, 1.0)); f.model.rotation.y = f.face + f.court.bend
	if want == 0.0 and absf(f.court.bend) < 0.01: f.court.erase("bend"); f.court.erase("aims"); f.model.rotation.y = f.face
## Whoever is silent smokes, so one sees which and until when.
static func smoke(g: Node3D, dt: float) -> void:
	if g.quiet: return
	for f: Foe in g.foes:
		if f.trick != "ash_wyrm": continue
		if f.court.has("lands"): f.court.lands -= dt; if f.court.lands <= 0.0: f.court.erase("lands"); g.sfx.play("quake", -2, 0.85); g.fx.shake = maxf(g.fx.shake, 0.34); g.fx.dust(f.position, 18, 0.85, Color("9a8f82")); g.fx.ring(f.position, Color(C, 0.8), 5.5, 0.8); g.fx.chips(f.position, Color("6b5240"), 12)
		f.court.fume = f.court.get("fume", 0.0) - dt; if f.court.fume > 0.0: continue
		f.court.fume = 0.35
		for id: int in f.court.hands: var t: Variant = instance_from_id(id); if t is Tower: g.fx.burst(t.position + Vector3(0, t.tall * 0.75, 0), g.fx.sphere, g.fx.matte(Color("3d3742")), 4, 1.1, 0.9, 0.42, 1.0, 1.6, 30.0, 0.35); g.fx.burst(t.position + Vector3(0, t.tall * 0.95, 0), g.fx.sphere, flame(1), 7, 1.5, 0.65, 0.5, 1.0, 1.6, 35.0, 0.45 * t.wide()); g.fx.burst(t.position + Vector3(0, t.tall * 0.85, 0), g.fx.sphere, flame(2), 7, 1.0, 0.6, 0.6, 1.0, 1.4, 40.0, 0.5 * t.wide())
static func fell(g: Node3D, f: Foe) -> void: Great.fall(g, f, "ash_wyrm", C, "wyrm_roar", [[1.0, 0.45], [2.3, 0.25]])
static func over(g: Node3D) -> void: Great.loose(g)
