class_name Great
extends RefCounted
## What the three great foes of night fifty share (hollow_king.gd, ash_wyrm.gd, night_mother.gd): how they come, how one sees which act of the fight it is, how they lay a hand on towers, and the long fall at the end.
## Fair: a tower is never lost or silent for more than a few seconds, and always told so before (WARN). Road and water stay as they are.
## Rules are the same with and without a picture; everything one only sees or hears stands behind "if g.quiet: return".
const ENTER := 2.6            ## seconds of his entrance: he stands before his gate
const TURN := 1.7             ## and of a change of act: he reels, and every blow finds him

# ------------------------------------------------------------------ the course of the fight
## He does something that takes his whole body: so long he stands still. now = "shake" tells Foe that this clip runs at its own pace and that he walks on afterwards.
static func act(f: Foe, clip: String, secs: float) -> void:
	f.frozen = maxf(f.frozen, secs); f.reels = true; f.swing = -1.0; f.now = "shake"
	if f.ap and f.ap.has_animation(clip): f.ap.stop(); f.ap.play(clip, 0.12); f.ap.speed_scale = 1.0; f.pace = 1.0
## The third of his health he is in: 0, 1, 2. Never back again, also if somebody heals him.
static func stage(f: Foe, parts := 3) -> int: f.court.stage = maxi(f.court.get("stage", 0), clampi(int((1.0 - f.hp / f.full) * parts + 0.0001), 0, parts - 1)); return f.court.stage
## May he do something now? Not while he comes, reels, strikes the castle or a soldier holds him.
static func able(f: Foe) -> bool: return f.frozen <= 0.0 and not f.at_gate and f.duel == null and not f.woes.has("push")
static func begin(f: Foe, gait: float, rim: Color) -> void:
	f.gait = gait; f.court.stage = 0; f.court.t = 0.0; f.court.hands = {}; f.steady = true; if f.bare: return
	# the light on his edges is his own, not the warm one of the horde: so nobody takes him for one of them
	for mi: MeshInstance3D in f.model.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(i) as ShaderMaterial; if m == null: continue
			var key := [m, rim]; if not skins.has(key): skins[key] = m.duplicate(); skins[key].set_shader_parameter("warm", rim)
			mi.set_surface_override_material(i, skins[key])
static var skins := {}
static func enter(g: Node3D, f: Foe, words: String, c: Color, sound: String) -> void:
	act(f, "enter", ENTER); if g.quiet: return
	Growth.Painting.foe = ""; var l := OmniLight3D.new(); l.name = "Glow"; l.light_color = c; l.light_energy = 1.6; l.omni_range = 11.0; l.position = Vector3(0, f.size + 1.6, 0); f.add_child(l)
	Bar.hang(g, f, c); g.hud.shout(words, c); g.sfx.play(sound, -1); g.fx.light(f.position + Vector3(0, 3, 0), c, 9.0, 15.0, 2.2); g.fx.ring(f.position, Color(c, 0.9), 8.0, 1.6); g.fx.dust(f.position, 16, 0.75, Color("5a5266")); g.fx.shake = maxf(g.fx.shake, 0.40)
## The next act begins.
static func turn(g: Node3D, f: Foe, words: String, c: Color, sound: String) -> void:
	act(f, "shake", TURN); f.court.erase("due"); if g.quiet: return
	var b: Node = g.hud.root.get_node_or_null("GreatBar"); if b: b.blink = 1.0
	g.hud.shout(words, c); g.sfx.play(sound, -2); g.fx.ring(f.position, Color(c, 0.9), 6.0, 1.1); g.fx.burst(f.breast(), g.fx.quad, g.fx.additive(c), 30, 5.0, 1.2, 0.34, 1.0, 1.0, 70.0, 1.4); g.fx.light(f.breast(), c, 6.0, 11.0, 0.9); g.fx.shake = maxf(g.fx.shake, 0.26)
static func part(f: Foe, name_: String) -> Node3D: return f.model.find_child(name_, true, false) as Node3D
## A piece of him comes off and falls beside him. out = which way, in his own directions.
static func drop(g: Node3D, f: Foe, name_: String, out: Vector3) -> void:
	var n := part(f, name_); if n == null or not n.visible: return
	var o := n.global_transform; n.visible = false; var q: Node3D = n.duplicate(0); q.visible = true; keep(g).add_child(q); q.global_transform = o; var to := f.position + Basis(Vector3.UP, f.face) * out + Vector3(0, 0.25, 0); var from := o.origin; var spin := q.rotation
	for m: MeshInstance3D in q.find_children("*", "MeshInstance3D", true, false) + ([q] if q is MeshInstance3D else []): m.material_overlay = null
	var t := q.create_tween(); t.tween_method(func(k: float): q.global_position = from.lerp(to, k) + Vector3(0, 2.2 * k * (1.0 - k) * 2.0, 0); q.rotation = spin + Vector3(3.6 * k, 1.4 * k, 1.1 * k), 0.0, 1.0, 0.75)
	t.tween_callback(func(): g.fx.dust(q.global_position, 7, 0.32, Color("8d8478")); g.fx.chips(q.global_position, Color("c9d2de"), 6); g.sfx.play("clank", -7, 0.55))
	t.tween_interval(5.0); t.tween_property(q, "position:y", to.y - 1.4, 1.2); t.tween_callback(q.queue_free)

# ------------------------------------------------------------------ what he is weak against
## Each act has another weakness: want(g, f) in his script, a key of Kings.WEAK, in gold under his bar; court.hint if there is more to say. Nobody is ever without any harm.
static func good(g: Node3D, f: Foe, t: Tower, want: String) -> bool: return t != null and want != "" and Kings.suits(g, want, t, f)
## How much he feels: more of what he is weak to, and never past the end of the act he is in: low = that share of his health. So every act is played, however great the blow.
static func feel(g: Node3D, f: Foe, t: Tower, n: float, want: String, low: float) -> float:
	if good(g, f, t, want): n *= Kings.MORE / (Data.ARMOR if want == "armor" and f.armored and not t.knows.has("armor") and f.bare_for <= 0.0 else 1.0)
	return n if n >= 1e8 or low <= 0.0 else minf(n, maxf(f.hp - f.full * low, 0.0) + f.full * 0.0005)
## He sends others and waits, so long at the most.
static func wait(f: Foe, clip: String, secs: float) -> void:
	act(f, clip, secs); f.court.waits = secs; if f.ap and f.ap.has_animation(clip): f.ap.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
static func go(f: Foe) -> void: f.court.erase("waits"); f.frozen = 0.0; f.now = ""
## Those he has sent: [who, how much of his health their fall costs him, how far they have come]. Who got through costs him nothing. false: all of them are gone.
static func sent(g: Node3D, f: Foe, l: Array) -> bool:
	for x: Array in l.duplicate():
		if is_instance_valid(x[0]) and not x[0].dead: x[2] = x[0].i >= x[0].path.size() - 1 and x[0].at_gate; continue
		l.erase(x); if x[2]: continue
		f.hp = maxf(f.hp - f.full * x[1], 1.0); if g.quiet: continue
		f.court.pain = f.court.get("pain", 0) + 1; if f.court.pain % 3 == 1: g.fx.sparks(f.breast(), Color("ffd865"), 9, 4.0, 0.26); g.fx.label(f.breast() + Vector3(0, f.size * 0.4, 0), "It wounds him!" if f.court.key == "hollow_king" else "It wounds her!", Color("ffd865"), 34)
	return not l.is_empty()

# ------------------------------------------------------------------ his hand on the towers
## The nearest towers he can reach from where he is: no castles, none that he holds already, none of those he held the last time. many = at most so many.
static func reach(g: Node3D, f: Foe, near: int, many: int) -> Array:
	var l := []; var had: Array = f.court.get("had", [])
	for t: Tower in g.towers.values():
		if t.d.has("seat") or t.d.has("base") or t.murk < 1.0 or t.get_instance_id() in had or t.d.kind == "summon": continue
		var far: int = t.foot.map(func(v): return Hex.dist(v, f.cell)).min(); if far <= near: l.append([far, t.cell.x, t.cell.y, t])
	l.sort(); var out := l.slice(0, many).map(func(x): return x[3]); if out: f.court.had = out.map(func(t): return t.get_instance_id())
	return out
## So long this tower keeps only so much of its pace. Longer is never added to it.
static func lay(f: Foe, t: Tower, pace: float, secs: float) -> void: t.murk = pace; f.court.hands[t.get_instance_id()] = secs
static func wane(f: Foe, dt: float) -> void:
	for id: int in f.court.hands.keys():
		f.court.hands[id] -= dt; if f.court.hands[id] > 0.0: continue
		f.court.hands.erase(id); var t: Variant = instance_from_id(id); if t is Tower: t.murk = 1.0
static func loose(g: Node3D) -> void:
	for t: Tower in g.towers.values(): t.murk = 1.0
	if g.quiet: return
	var k := g.get_node_or_null("GreatThings"); if k: k.name = "Gone"; k.queue_free()
	var b: Node = g.hud.root.get_node_or_null("GreatBar"); if b: b.name = "Gone"; b.queue_free()
## Where all that he leaves lying about hangs, so that a new day finds none of it.
static func keep(g: Node3D) -> Node3D:
	var k := g.get_node_or_null("GreatThings") as Node3D; if k == null: k = Node3D.new(); k.name = "GreatThings"; g.add_child(k)
	return k
## The ring that says to a tower: you are next. It closes in as long as there is still time.
static func warn(g: Node3D, t: Tower, c: Color, secs: float) -> void:
	if g.quiet: return
	var m: StandardMaterial3D = g.fx.additive(c, false).duplicate(); m.no_depth_test = true; var n := MeshInstance3D.new(); n.mesh = g.fx.ring_mesh; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; keep(g).add_child(n); n.global_position = t.position + Vector3(0, 0.16, 0)
	var r := 1.25 * t.wide(); var w := n.create_tween(); w.tween_method(func(k: float): n.scale = Vector3.ONE * lerpf(r * 2.2, r, k); m.albedo_color = Color(c, 0.35 + 0.65 * k), 0.0, 1.0, secs).set_ease(Tween.EASE_OUT); w.tween_property(m, "albedo_color", Color(c, 0.0), 0.35); w.tween_callback(n.queue_free)

## Somebody of his on the road where another stands: as strong as the night, no gold.
static func one(g: Node3D, f: Foe, kind: String) -> Foe:
	var o := Foe.new(); g.add_child(o); o.setup(kind, f.path, g.tough()); o.d = o.d.duplicate(); o.d.gold = 0; o.from = f.from; g.run.arm(o, [0.0, kind, f.from, 1.0, "", ""]); o.haste = PackedFloat32Array(); o.i = f.i; o.s = f.s; o.cell = f.path[f.i]; o.place(g); g.foes.append(o); g.total += 1; return o

# ------------------------------------------------------------------ the end
## He falls for a long time, and the night waits for it. hits = [seconds, how hard] when the ground feels it.
static func fall(g: Node3D, f: Foe, key: String, c: Color, sound: String, hits: Array) -> void:
	for id: int in f.court.hands.keys(): var t: Variant = instance_from_id(id); if t is Tower: t.murk = 1.0
	f.court.hands.clear(); if g.quiet: return
	if f.hidden: f.hidden = false; f.cloak(false)
	f.wear(null); var n := Fall.new(); n.g = g; n.hits = hits.duplicate(); n.c = c; g.add_child(n); n.position = f.position; n.low = Flight.ground(g, f.cell) if f.air else f.position.y; n.top = f.position.y
	var l := f.get_node_or_null("Glow"); if l: l.reparent(n); n.glow = l
	var m := f.model; f.remove_child(m); n.add_child(m); n.body = m; f.model = Node3D.new(); f.add_child(f.model); f.skin.clear()
	if f.ap: f.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE; f.ap.speed_scale = 1.0; f.ap.play("death", 0.15)
	f.ap = null; f.by_hand = false; g.away.append([n, 999.0, 0]); g.sfx.play(sound, 0, 0.82); g.fx.light(f.breast(), c, 8.0, 13.0, 1.2); g.fx.shake = maxf(g.fx.shake, 0.3); Growth.Painting.foe = key
	var b: Node = g.hud.root.get_node_or_null("GreatBar"); if b: b.gone = 1.0
class Fall extends Node3D:
	const LONG := 4.3          ## so long the night waits
	var g: Node3D; var hits := []; var c: Color; var low := 0.0; var top := 0.0; var age := 0.0; var body: Node3D; var glow: OmniLight3D; var ash := 0.0
	func _process(dt: float) -> void:
		var was := age; age += dt; position.y = lerpf(top, low, clampf(age / 1.0, 0.0, 1.0) ** 2); if glow: glow.light_energy = 1.6 * clampf(1.0 - age / LONG, 0.0, 1.0)
		for h: Array in hits: if was < h[0] and age >= h[0]: g.fx.shake = maxf(g.fx.shake, h[1]); g.sfx.play("quake", -3, 0.8); g.fx.dust(position, 16, 0.8, Color("8d8478")); g.fx.ring(position, Color(c, 0.8), 5.0, 0.8)
		ash -= dt; if ash <= 0.0 and age > 0.8 and age < LONG + 0.6: ash = 0.22; g.fx.burst(position + Vector3(randf_range(-1.4, 1.4), 0.7, randf_range(-1.4, 1.4)), g.fx.quad, g.fx.additive(c), 6, 1.6, 1.5, 0.22, 1.0, 1.4, 40.0, 0.7)
		if was < LONG and age >= LONG: g.away = g.away.filter(func(x): return not is_same(x[0], self))
		if age > LONG: body.position.y -= dt * 1.1
		if age > LONG + 3.0: queue_free()

# ------------------------------------------------------------------ his bar
## His name and all his health in one broad bar under the banner, cut at the places where another act begins.
class Bar extends Control:
	const W := 520.0
	var g: Node3D; var f: Foe; var c: Color; var cuts := [1.0 / 3.0, 2.0 / 3.0]; var shown := 1.0; var ghost := 1.0; var blink := 0.0; var gone := 0.0; var age := 0.0; var title := ""
	static func hang(g_: Node3D, f_: Foe, c_: Color) -> void:
		var old: Node = g_.hud.root.get_node_or_null("GreatBar"); if old: old.name = "Gone"; old.queue_free()
		var b := Bar.new(); b.g = g_; b.f = f_; b.c = c_; b.name = "GreatBar"; b.title = f_.d.name; b.shown = f_.hp / f_.full; b.ghost = b.shown; if f_.trick == "crowns": b.cuts = [0.2, 0.4, 0.6, 0.8]
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE; g_.hud.root.add_child(b); g_.hud.root.move_child(b, 0)
	func _process(dt: float) -> void:
		age += dt; blink = maxf(blink - dt * 1.2, 0.0); if is_instance_valid(f) and not f.dead: shown = clampf(f.hp / f.full, 0.0, 1.0)
		elif gone == 0.0: gone = 1.0
		if gone > 0.0: shown = 0.0 if not is_instance_valid(f) or f.hp <= 0.0 else shown; gone -= dt * 0.4; if gone <= 0.0: queue_free()
		ghost = move_toward(ghost, shown, dt * maxf(0.06, (ghost - shown) * 1.6)); modulate.a = minf(clampf(age * 1.5, 0.0, 1.0), 1.0 if gone == 0.0 else clampf(gone * 3.0, 0.0, 1.0)); position = Vector2((get_parent_control().size.x - W) / 2.0, 118.0); queue_redraw()
	func _draw() -> void:
		var font: Font = g.hud.serif; var tw := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x; var at := Vector2((W - tw) / 2.0, 0)
		draw_string_outline(font, at, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 8, Color(0.05, 0.03, 0.09, 0.85)); draw_string(font, at, title, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, c.lightened(0.45))
		draw_rect(Rect2(-5, 7, W + 10, 24), Color("1b1428")); draw_rect(Rect2(-3, 9, W + 6, 20), Color("8a7440"), false, 2.0); draw_rect(Rect2(0, 12, W, 14), Color("33263f"))
		draw_rect(Rect2(0, 12, W * ghost, 14), Color("ffe9b0", 0.75)); var low := c.darkened(0.25).lerp(Color.WHITE, blink); draw_rect(Rect2(0, 12, W * shown, 14), low); draw_rect(Rect2(0, 12, W * shown, 5), low.lightened(0.3))
		var say: String = "" if not is_instance_valid(f) or f.dead else f.court.hint if f.court.get("hint", "") else Kings.WEAK.get(Kings.file(f.court.key).call("want", g, f), "")
		if say: var sw := font.get_string_size(say, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x; var sp := Vector2((W - sw) / 2.0, 56); draw_string_outline(font, sp, say, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, Color(0.05, 0.03, 0.09, 0.9)); draw_string(font, sp, say, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("ffd865"))
		for k: float in cuts: var x := W * k; var done := shown <= k + 0.001; draw_colored_polygon(PackedVector2Array([Vector2(x, 5), Vector2(x + 6, 19), Vector2(x, 33), Vector2(x - 6, 19)]), Color("1b1428")); draw_colored_polygon(PackedVector2Array([Vector2(x, 9), Vector2(x + 3.6, 19), Vector2(x, 29), Vector2(x - 3.6, 19)]), Color("6a5c78") if done else Color("ffd865"))
