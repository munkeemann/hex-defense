class_name Foe
extends Node3D
var kind: String
var traits: Array = []        ## Data.FOES, traits; and the same as plain words, for all who ask in every step (Traits)
var plain := true
var air := false
var armored := false
var sneaks := false
var hidden := false           ## stealthed, and nobody sees him now
var bare_for := 0.0           ## seconds without his armor (sunder)
var wet := false             ## he swims (swim.gd): until step "shore" of his path he is in the water,
var under := false           ## dived: nobody sees him (then he is hidden, too)
var shore := 0
var sink := 0.0
var trail: MeshInstance3D
var woes := {}                ## what the towers' picks have done to him: fire, marks and so on (Blows)
var opened := false           ## and that one has seen it fly open
var pulled := false           ## a flyer held low: every tower can strike him (Deed.pull_down)
var sunk := 0.0               ## how far down he is by now, 0 to 1
var casts := false            ## he heals or raises (Data.FOES): kill him first
var chant := 0.0              ## seconds since he last did it,
var raised := 0               ## and how many he has raised
var rang := 0                 ## when his armor last rang (Traits.clang)
func bear(l: Array) -> void: traits = l; air = "air" in l; armored = "armor" in l; sneaks = "stealth" in l; hidden = sneaks; plain = not air and not sneaks
var d: Dictionary
var hp: float
var full: float
var path: Array[Vector2i]
var i := 0
var s := 0.5
var lane := 0.0
var stop := 0.4               ## how far into the gate cell it goes before it strikes
var slow := 0.0               ## seconds of frost left,
var chill := 1.0              ## and the share of his pace it leaves him
var frozen := 0.0
var reels := false            ## he cannot walk because he was shaken, not because of ice: no crust
var seat := 0.0               ## seconds until somebody can throw him out of the saddle again
var hit_t := 0.0
var swing := -1.0             ## counts down to the moment a blow lands
var dead := false
var at_gate := false
var duel: Drill.Man           ## a soldier has stopped him: he stands and strikes that one
func held() -> bool:
	if is_instance_valid(duel) and duel.foe == self and duel.hp > 0.0: return true
	duel = null; swing = -1.0; return false
static var moved := 0         ## goes up whenever anybody comes to another hexagon, or back on to the road (Game.near)
var cell: Vector2i:
	set(v): cell = v; moved += 1
var told := Vector2i(-999, -999)          ## the hexagon the towers know of (Game.entered)
var at := Vector3.ZERO        ## the same as position, which costs a call each time: for all who look at the whole crowd
var road: World.Road          ## its path, laid ready
var size := 1.0               ## d.size, d.speed and what its walk was animated for, as numbers
var speed := 1.0
var gait := 1.0
var pace := -1.0              ## how fast arms and legs go now
var gone := 0.0              ## the piece of his bar that a share of health has just bitten off (Blows.bite): it shines for a moment,
var gone_for := 0.0           ## so many seconds, then it shrinks
var lost := 0.0               ## and such shares not told in a number yet,
var lost_at := -9.0           ## since when
var by_hand := false          ## on a Deck they are moved from here (step)
var seen := true              ## he is in the picture or hardly outside it (Game.draw_bars): for nobody else arms, legs and bars are moved
var veil := -1                ## for which place, and since which move of the camera, it is known whether land hides it (Game.watch)
var veil_age := -1
var from := 0                 ## the enemy gate it came out of
var face := 0.0
var model: Node3D
var ap: AnimationPlayer
var now := ""
var flash_t := 0.0
var phase := randf() * TAU
const GAIT := {"goblin": 1.12, "orc": 0.66, "wolf_rider": 2.11, "troll": 0.61, "sneak": 1.25, "ironclad": 0.54, "juggernaut": 0.50, "shaman": 0.58, "necromancer": 0.62, "champion": 0.50, "skeleton": 0.80, "newtling": 1.25, "orc_raft": 0.95, "river_troll": 0.62}   ## ground speed each walk was animated for
static var skins := {}                ## the creatures' own two paints, with a light of their own at night (foe.gdshader)
static var ghost: ShaderMaterial      ## the flat warm shape one sees through land
static var white: StandardMaterial3D
static var cold: StandardMaterial3D
static var rime: ShaderMaterial       ## a run has many lamps by night: there frost is a crust that takes no light, and one sees who wears it (rime.gdshader)
static var in_run := false
static var long := false      ## the run of fifty nights

static var none := false       ## one of a crowd (Kings.crowd): no model of its own
func setup(k: String, p: Array[Vector2i], hp_scale := 1.0) -> void:
	kind = k; d = Data.FOES[k]; hp = d.hp * hp_scale; full = hp; path = p; cell = p[0]; lane = randf_range(-0.27, 0.27) if d.size < 1.5 else 0.0; stop = randf_range(0.18, 0.55); size = d.size; speed = d.speed; gait = GAIT.get(kind, speed); bear(d.get("traits", [])); casts = d.has("heals") or d.has("raises"); if casts: chant = randf() * 1.0
	if air: high = d.get("fly", 1.7); if d.size < 1.5: lane *= 3.0          # up there is room
	if bare or none: model = Node3D.new(); add_child(model); return
	model = Models.make("units", k); add_child(model); dress(model); ap = Models.anim(model); play("walk")
	if ap: ap.seek(randf() * 0.6, true)
	if ap and Deck.look("limbs") > 1: ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; by_hand = true; owed = 0.0; beat = Engine.get_process_frames() + randi() % 2
	if air: shade = Flight.shade(d.size); add_child(shade)
	if hidden: cloak(true)
	if kind == "lich":
		var l := OmniLight3D.new(); l.light_color = Color("40ff9a"); l.light_energy = 2.2; l.omni_range = 4.5; l.position = Vector3(0, 1.3, -0.4); add_child(l)
static func dress(n: Node3D) -> void:
	if skins.is_empty():
		for k in ["unit_vc", "unit_metal"]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/foe.gdshader"); m.set_shader_parameter("metal", float(k == "unit_metal")); skins[Models.mat(k)] = m
		ghost = ShaderMaterial.new(); ghost.shader = load("res://shaders/hidden.gdshader"); ghost.render_priority = 6
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count(): var s: Variant = skins.get(mi.mesh.surface_get_material(i)); if s: mi.set_surface_override_material(i, s)
## behind: land stands between this one and the eye (Game.watch)
var behind := false
func hide_behind(on_: bool) -> void:
	if on_ != behind and not steady: behind = on_; if not hidden: wear(ghost if on_ else tint(_tint))
static var unseen: ShaderMaterial
var step_at := 0.0            ## footprints of one whom nobody sees
## Nobody sees him: air that trembles, no shadow. Then somebody does.
func cloak(on_: bool) -> void:
	if not unseen: unseen = ShaderMaterial.new(); unseen.shader = load("res://shaders/unseen.gdshader")
	wear(null if on_ else ghost if behind else tint(_tint)); var g := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if on_ else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for n in skin: n.material_override = unseen if on_ else null; if on_: n.set_meta("shadow", n.cast_shadow); n.cast_shadow = g
	else: n.cast_shadow = n.get_meta("shadow", g)
	if not on_: flash_t = 0.12
## 1 = the white blink of a hit, 2 = the blue of frost
static func tint(n: int) -> Material:
	if not white:
		white = StandardMaterial3D.new(); white.albedo_color = Color(1, 1, 1, 0.6); white.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		cold = StandardMaterial3D.new(); cold.albedo_color = Color(0.35, 0.75, 1, 0.22); cold.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; cold.rim_enabled = true; cold.rim = 1.0; cold.emission_enabled = true; cold.emission = Color(0.2, 0.5, 0.9); cold.emission_energy_multiplier = 0.16; rime = ShaderMaterial.new(); rime.shader = load("res://shaders/rime.gdshader")
	return [null, white, rime if in_run else cold][n]
func play(n: String) -> void:
	if now == n or not ap or not ap.has_animation(n): return
	now = n; ap.play(n, 0.12)
## One who flies: how high above the land, where the ground is below him, and the dark spot he throws on it.
var high := 0.0
var low_at := 0.0
var lows := 0.0               ## how high he flies while he is held low: over the ground under him, not over the ridge beside him
var shade: MeshInstance3D
func place_air(g: Node, dt := 0.0, r := -1.0) -> void:
	var p := Flight.at(g, path, i, s, lane); var up := p.y + high
	if pulled or sunk > 0.0: var l := maxf(Flight.low(g, path[mini(i, path.size() - 1)]), Flight.low(g, path[mini(i + 1, path.size() - 1)])) + 0.35; lows = move_toward(lows, l, dt * 4.0) if sunk > 0.0 else l
	sunk = move_toward(sunk, float(pulled), dt * 2.5); at = Vector3(p.x, lerpf(up, lows, sunk) + 0.10 * sin((i + s) * 2.3 + phase), p.z); position = at; if bare or not shade: return
	low_at = Flight.ground(g, Hex.at(p.x, p.z)); shade.position.y = low_at + 0.10 - at.y; if dt <= 0.0 or at_gate: face = Flight.yaw(path); model.rotation.y = face
	if ap: var k := maxf(r if r >= 0.0 else rate(), 0.35) * (speed / gait if now == "walk" else 1.0); if k != pace: pace = k; ap.speed_scale = k          # his wings beat on in the frost, or he would hang there like a picture
	if tint_changed() and not behind: wear(tint(_tint))
## The first step of his path to which he can be thrown back: whoever has come ashore stays on land.
func first() -> int: return shore if shore > 0 and not wet else 0
func progress() -> float: return path.size() - i - s
func rate() -> float:
	if frozen > 0.0: return 0.0
	var k := haste[mini(i, haste.size() - 1)] if haste else 1.0
	if hush: k *= hush.get(cell, 1.0)
	if grass != 1.0 and not air and not wet: k *= grass
	return k if slow <= 0.0 else k * (chill if bulk == 1.0 else (1.0 + chill) / 2)
## The cold takes hold of him: k = the share of his pace that is left (a boss feels half of it), for so many seconds. He feels the strongest; a weaker one that holds longer waits beneath it, so that no tower ever sets him free from the cold of another.
func take_cold(k: float, secs: float) -> void:
	if slow > 0.0 and k != chill:
		var weak: float = maxf(k, chill); var holds := secs if k > chill else slow
		if holds > (slow if k > chill else secs): colds = colds.filter(func(c): return c[0] != weak); colds.append([weak, holds])
		if k > chill: return
	chill = k; slow = secs
var colds := []               ## those beneath: [share of his pace, seconds]. Empty unless towers of different cold reach him
## Before the time of this step is taken off the one he feels: does another come up from beneath it?
func thaw(dt: float) -> void:
	for c: Array in colds: c[1] -= dt
	colds = colds.filter(func(c): return c[1] > 0.0); if slow > dt or colds.is_empty(): return
	var next: Array = colds.reduce(func(a, b): return a if a[0] <= b[0] else b); colds.erase(next); chill = next[0]; slow = next[1] + dt
var haste := PackedFloat32Array()          ## a run: for each step of the road how much faster than its own pace it goes there (Run.muster)
var bulk := 1.0
static var hush := {}         ## the King's Peace: hexagon -> the share of his pace anybody keeps there (Deeds.peace)
static var grass := 1.0       ## the Druid's tall grass: the share of his pace whoever walks keeps everywhere (Grove.reckon)
static var bare := false      ## only the rules, no models: for many runs of the bots
## A run: k > 1 makes it the boss of the night, with so much more health and a name; loot = how many times its gold.
func crown(k: float, name_: String, loot: int) -> void:
	var great := k > 1.0 or name_ != ""; if not great and loot == 1: return          # (a boss of an early night may have less health than others of his kind)
	d = d.duplicate(); d.gold *= loot; if not great: return
	d.name = name_; d.gold *= 3; bulk = 1.3; d.size *= bulk; size = d.size; hp *= k; full = hp; model.scale = Vector3.ONE * bulk

static var where_on := false   ## a bot wants to know on which hexagons the damage falls
static var where := {}
var trick := ""               ## the king of a long run: what he can (Kings),
var court := {}               ## and what he remembers of this night
var lent := false             ## hidden only because the Shadow King walks beside him
var grown := 1.0              ## a night of giants: so much larger than his kind
## A boss (Kings.arm): a model of his own in its true size, or his kind ("") made as tall as he is.
func become(own: String, tall: float) -> void:
	d = d.duplicate(); grown = 1.0 / bulk if own else tall / Data.FOES[kind].size / bulk; d.size = tall; size = tall; if bare: return
	if own: model.queue_free(); remove_child(model); skin.clear(); model = Models.make("units", own); add_child(model); dress(model); ap = Models.anim(model); by_hand = false; now = ""; play("walk"); if hidden: cloak(true)
	if own and ap and Deck.look("limbs") > 1: ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; by_hand = true; owed = 0.0; beat = Engine.get_process_frames()
	model.scale = Vector3.ONE * bulk * grown
func grow_by(k: float) -> void: if k != 1.0: grown = k; d = d.duplicate(); d.size *= k; size = d.size; if model: model.scale = Vector3.ONE * bulk * grown
var drop := 0                 ## over a waterfall, so many levels (Swim.look):
var plunge := 0.0            ## how high he is in the air
var out := 0.0               ## how far out over the edge he shoots, clear of the falling sheet
var fell := 0.0              ## and how fast he falls
func step(dt: float, g: Node) -> void:
	if dead: return
	if colds: thaw(dt)
	slow -= dt; frozen -= dt; flash_t -= dt; bare_for -= dt
	if armored and (bare_for > 0.0) != opened: opened = bare_for > 0.0; if opened: g.fx.chips(chest(), Color("c9d2de"), 8)          # plates fly off
	if frozen <= 0.0: reels = false          # the next one who freezes him makes ice again
	seat -= dt
	var r := 0.0 if frozen > 0.0 else quick if slow <= 0.0 and on == i else rate(); var last := path.size() - 1
	var gate: bool = i == last and s >= stop and (g.state == g.OVER or not woes.has("push"))          # (thrown back he strikes nobody; once it is over nobody carries him back any more, Blows.step)
	var met := duel != null and held(); if met: gate = false; r = minf(r, 1.0)
	var wall: Deed.Wall = Deed.stops(g, self) if g.walls and not met else null; if wall: gate = false; r = minf(r, 1.0)          # a gate or a beam across his road
	if gate or met or wall:
		at_gate = gate; hit_t -= dt * r
		if hit_t <= 0 and frozen <= 0.0: hit_t = 1.3; swing = 0.4; now = ""; play("attack")
		if swing > 0:
			swing -= dt * r
			if swing <= 0 and met: Drill.struck(g, self)
			elif swing <= 0 and wall: Deed.batter(g, self, wall)
			elif swing <= 0: g.foe_hits(self)
	else:
		at_gate = false
		if now != "walk" and (swing <= -0.99 or hit_t < 0.5) and (not now in ["thrown", "shake"] or frozen <= 0.0): play("walk")
		hit_t -= dt
		s += dt * speed * r / 1.732
		if s >= 1.0 and i < last: s -= 1.0; i += 1; cell = path[i]; r = rate(); if wet: Swim.moves(g, self); if dead: return          # a raft that has landed is no more
	if cell != told: told = cell; g.entered.append(cell)
	place(g, dt, r)
	if by_hand: owed += dt; beat += 1; if seen and (beat % 2 == 0 or g.zoom < 26.0): ap.advance(owed); owed = 0.0
## Pikes have lifted him out of the saddle (Data.TOWERS, throws): so long he stands still, turns over in the air, lands behind his mount and climbs up again. Not somebody who stands still already, and nobody twice within SEAT seconds.
const SEAT := 3.0
func sits() -> bool: return not air and not dead and seat <= 0.0 and frozen <= 0.0
func unseat(secs: float) -> void:
	seat = SEAT; frozen = secs; reels = true; now = ""; play("thrown")
	if swing > 0.0: swing = -1.0; hit_t = 0.0          # he was striking at the gate or the wall: back in the saddle he draws back anew, or his blow would land while nobody sees one
var owed := 0.0               ## a Deck: from afar arms and legs move in every second frame only, half of the crowd each time. So much of their time has not been played yet
var beat := 0
## The bots see nothing: for them it is enough to know where somebody is, along straight lines from hexagon to hexagon (six times as quick).
static var _mids := {}
var mids: PackedVector2Array
func place_bare(g: Node) -> void:
	if mids.is_empty():
		var k := path.hash()
		if not _mids.has(k): _mids[k] = PackedVector2Array(path.map(Hex.centre))
		mids = _mids[k]
	var c := mids[i].lerp(mids[clampi(i + (1 if s > 0.5 else -1), 0, mids.size() - 1)], absf(s - 0.5)); at = Vector3(c.x + lane, maxf(g.w.h[cell] * Hex.LEVEL, -0.2), c.y); position = at
## What along() needs of the hexagon he is on: his place in it changes in every frame, these only when he comes to the next one.
var on := -1
var come: Vector2
var mid: Vector2
var go: Vector2
var turn_in: Vector2
var turn_out: Vector2
var low := 0.0
var back := 0.0
var ahead := 0.0
var quick := 1.0              ## and how much faster than his own pace he goes there
func step_on(g: Node) -> void:
	if not road: road = g.w.road_of(path)
	on = i; come = road.come[i]; mid = road.mid[i]; go = road.go[i]; turn_in = mid - come; turn_out = go - mid; low = road.y[i]; back = road.back[i]; ahead = road.ahead[i]; quick = haste[mini(i, haste.size() - 1)] if haste else 1.0
	if hush: quick *= hush.get(path[i], 1.0)
	if grass != 1.0 and not air and not wet: quick *= grass
## r: how fast he is just now (rate), if whoever asks knows it already.
func place(g: Node, dt := 0.0, r := -1.0) -> void:
	if air: place_air(g, dt, r); return
	if bare: place_bare(g); return
	if on != i: step_on(g)
	var q := come.lerp(mid, s).lerp(mid.lerp(go, s), s); var dir := turn_in.lerp(turn_out, s); dir = dir.normalized() if dir.length_squared() > 0.0001 else Vector2(0, 1)          # as World.along() does it
	var h := low; var up := back if s < 0.5 else ahead
	if up > 0.01: var z0 := 0.23 if up < 0.75 else 0.66; h += up * clampf((absf(0.5 - s) * 2.0 - z0) / (0.97 - z0), 0, 1)
	var side := Vector2(-dir.y, dir.x) * lane; var p := Vector3(q.x + side.x, h, q.y + side.y)
	if p != at: at = p; position = p
	if at_gate: dir = (Hex.centre(g.w.land.castle) - Vector2(p.x, p.z)).normalized()
	elif duel != null and is_instance_valid(duel): dir = Vector2(duel.at.x - p.x, duel.at.z - p.z)          # he looks at the soldier who holds him, even one he has already run past
	var y := atan2(-dir.x, -dir.y)          # Hex.yaw
	if dt <= 0.0: face = y; model.rotation.y = y
	elif absf(angle_difference(face, y)) > 0.002: face = lerp_angle(face, y, clampf(dt * 9.0, 0, 1)); model.rotation.y = face          # on a straight stretch it looks ahead already
	if ap: var k := 1.0 if now == "thrown" or now == "shake" else maxf(r if r >= 0.0 else rate(), 0.001) * (speed / gait if now == "walk" else 1.0); if k != pace: pace = k; ap.speed_scale = k
	if tint_changed() and not behind: wear(tint(_tint))
	if trail: Swim.look(self, dt); return
	if hidden and dt > 0.0 and absf(i + s - step_at) > 0.35: step_at = i + s; var fx: Fx = g.fx; fx.dust(position + Vector3(0, 0.05, 0), 3, 0.20, Color("cfc6b2"))
var skin: Array[MeshInstance3D] = []          ## all he is made of
func wear(m: Material) -> void:
	if skin.is_empty(): skin.assign(model.find_children("*", "MeshInstance3D", true, false))
	for n in skin: n.material_overlay = m
var _tint := 0
var steady := false          ## a great foe is so large and so often struck that he would be a white blot all night (Great.begin)
func tint_changed() -> bool:
	var t := 1 if flash_t > 0 and not steady else (2 if slow > 0 and not woes.has("tar") or frozen > 0 and not reels else 0)
	if t == _tint: return false
	_tint = t; return true
func chest() -> Vector3: return position + Vector3(0, size * 0.55, 0)
var shield := 0              ## so many more hits it stops, weak or strong (Data.TWISTS)
var tag := ""                ## "boss" or "purse": it has a face of its own at the top right
var rises := 0               ## so many times it stands up again
var board_: MeshInstance3D   ## the shield one sees
## A round shield of wood and iron before the chest.
func carry(n: int) -> void:
	shield = n; if bare: return
	board_ = MeshInstance3D.new(); var m := CylinderMesh.new(); m.top_radius = 0.30; m.bottom_radius = 0.34; m.height = 0.07; m.radial_segments = 14; board_.mesh = m; var wood := StandardMaterial3D.new(); wood.albedo_color = Color("8a5a2c"); wood.roughness = 0.8; board_.material_override = wood
	var rim := MeshInstance3D.new(); var t := TorusMesh.new(); t.inner_radius = 0.29; t.outer_radius = 0.37; t.rings = 16; t.ring_segments = 6; rim.mesh = t; var iron := StandardMaterial3D.new(); iron.albedo_color = Color("c9d2de"); iron.metallic = 0.6; iron.roughness = 0.35; rim.material_override = iron; board_.add_child(rim)
	var knob := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.09; s.height = 0.18; knob.mesh = s; knob.position.y = -0.05; knob.material_override = iron; board_.add_child(knob); var k: float = d.size / 0.95; board_.scale = Vector3.ONE * k; board_.rotation.x = PI / 2; board_.position = Vector3(0, d.size * 0.52, -0.42 * k); model.add_child(board_); skin.clear()
func hurt(n: float, g: Node) -> void:
	if dead: return
	if trick: n = Kings.felt(self, g.by, n, g)
	if where_on: where[cell] = where.get(cell, 0.0) + minf(n, maxf(hp, 0.0))
	if shield > 0:
		shield -= 1; g.fx.sparks(chest(), Color(1, 0.85, 0.5), 5, 2.6, 0.16)
		if shield == 0 and board_: g.fx.chips(chest(), Color("8a5a2c"), 9); model.remove_child(board_); board_.queue_free(); board_ = null; skin.clear()
		return
	hp -= n; flash_t = 0.07
	if hp <= 0 and rises > 0 and not woes.has("shut"): rises -= 1; hp = full * Data.TWISTS.rise.health; frozen = 0.7; reels = true; g.fx.flash(chest(), Color(0.3, 1, 0.6), 1.8, 0.5); g.fx.ring(position, Color(0.35, 1, 0.65), 1.1, 0.6); return
	if hp <= 0:
		dead = true; if wet: Swim.count(kind, 1)
		g.foe_dies(self)
## Out of the air: one sees where he comes down.
func hits_ground() -> void: if shade: shade.visible = false; var fx: Fx = get_parent().fx; fx.dust(position, 7, 0.22 * size + 0.12)
## It has struck the gate and is gone, up in dark smoke.
func leave() -> void:
	var t := create_tween(); t.tween_interval(0.10); t.tween_property(model, "scale", Vector3.ONE * 0.06, 0.28).set_ease(Tween.EASE_IN); t.tween_callback(queue_free)
func fall() -> void:
	if hidden and not under: hidden = false; cloak(false)          # who dies unseen is seen to fall
	flash_t = 0; tint_changed(); wear(null)
	if ap: ap.speed_scale = 1.0; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
	now = ""; play("death"); if wet: Swim.sinks(get_parent(), self); return
	var t := create_tween()
	if air: t.set_parallel(); t.tween_property(self, "position:y", low_at + 0.05, 0.42).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); if not ap: t.tween_property(model, "rotation:z", 2.4 if lane > 0.0 else -2.4, 0.42)
	if air: t.tween_property(shade, "scale", shade.scale * 0.6, 0.42); t.chain().tween_callback(hits_ground); t.set_parallel(false)
	if not ap and not air: t.tween_property(model, "scale", Vector3(1, 0.05, 1), 0.3)
	t.tween_interval(1.5); t.tween_property(self, "position:y", (low_at if air else position.y) - 0.7, 0.7).set_ease(Tween.EASE_IN); t.tween_callback(queue_free)
