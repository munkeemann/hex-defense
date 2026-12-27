class_name Foe
extends Node3D
var kind: String
var traits: Array = []        ## Data.FOES, traits; and the same as plain words, for all who ask in every step (Traits)
var plain := true
var air := false:
	set(v): air = v; said_for = -1
var armored := false:
	set(v): armored = v; said_for = -1
var sneaks := false
var hidden := false           ## stealthed, and nobody sees him now
var bare_for := 0.0           ## seconds without his armor (sunder)
var wet := false:             ## he swims (swim.gd): until step "shore" of his path he is in the water,
	set(v): wet = v; said_for = -1
var under := false           ## dived: nobody sees him (then he is hidden, too)
var shore := 0
var sink := 0.0
var trail: MeshInstance3D
var woes := {}                ## what the towers' picks have done to him: fire, marks and so on (Blows)
var opened := false           ## and that one has seen it fly open
var pulled := false           ## a flyer held low: every tower can strike him (Deed.pull_down)
var sunk := 0.0               ## how far down he is by now, 0 to 1
var casts := false:            ## he heals or raises (Data.FOES): kill him first
	set(v): casts = v; said_for = -1
var chant := 0.0              ## seconds since he last did it,
var raised := 0               ## and how many he has raised
var rang := 0                 ## when his armor last rang (Traits.clang)
func bear(l: Array) -> void: traits = l; air = "air" in l; armored = "armor" in l; sneaks = "stealth" in l; hidden = sneaks; plain = not air and not sneaks
var d: Dictionary
var hp: float
var full: float:
	set(v): full = v; said_for = -1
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
static var movers := []       ## and who that was, as long as they are few: whoever writes down where everybody stands moves only those (Game.note)
var place_nr := -1            ## his place in Game.foes when that was written down last
var cell: Vector2i:
	set(v): cell = v; moved += 1; if movers.size() < 60: movers.append(self)
var told := Vector2i(-999, -999)          ## the hexagon the towers know of (Game.entered)
var at := Vector3.ZERO        ## the same as position, which costs a call each time: for all who look at the whole crowd
var road: World.Road          ## its path, laid ready
var size := 1.0:               ## d.size, d.speed and what its walk was animated for, as numbers
	set(v): size = v; said_for = -1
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
var drawn := 1.0:              ## the smallest are drawn a little larger than the rules know them (Horde.DRAWN)
	set(v): drawn = v; said_for = -1
var leads := false            ## the captain of this night (Horde.heads)
var file := 0.0               ## how far beside the middle of the road he is drawn (Horde.file),
var filed := 0.0              ## where he is going to,
var fore := 0.0               ## the same along the road: how far before his place he is drawn,
var fored := 0.0
var room := Vector2.ZERO      ## how far beside the middle there is road here, left and right,
var broad := 0.0              ## how much room he wants beside him,
var level := false            ## whether it is level all round him,
var half := false             ## whether he has looked round a second time on this hexagon,
var stood := Vector2i(-999, -999)          ## and on which hexagon the others know him
func _exit_tree() -> void: Horde.leave(self)
var torch := 0.0:              ## 1: he has one on his back,
	set(v): torch = v; said_for = -1
var eyes := 0.0:               ## and what colour his eyes glow in (Horde.eyes)
	set(v): eyes = v; said_for = -1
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
	kind = k; d = Data.FOES[k]; hp = d.hp * hp_scale; full = hp; path = p; cell = p[0]; lane = randf_range(-0.27, 0.27) if d.size < 1.5 else 0.0; filed = lane * Horde.SPREAD; file = filed; stop = randf_range(0.18, 0.55); size = d.size; speed = d.speed; gait = GAIT.get(kind, speed); bear(d.get("traits", [])); casts = d.has("heals") or d.has("raises"); if casts: chant = randf() * 1.0
	if air: high = d.get("fly", 1.7); if d.size < 1.5: lane *= 3.0          # up there is room
	if bare or none: model = Node3D.new(); add_child(model); return
	drawn = Horde.DRAWN.get(k, 1.0); gait *= drawn; torch = Horde.torch(k); eyes = Horde.eyes(self); whole = Horde.whole(k); model = one_piece() if whole else Models.make("units", k); add_child(model); model.scale = Vector3.ONE * drawn
	if not whole: dress(model); ap = Models.anim(model)
	play("walk")
	if ap or whole: var luck := randf() * 0.6; if ap: ap.seek(luck, true)          # (these dice are thrown for everybody: they are those of the match)
	if (ap or whole) and Deck.look("limbs") > 1:
		var odd := randi() % 2; if ap: ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; by_hand = true; owed = 0.0; beat = Engine.get_process_frames() + odd
	if air: shade = Flight.shade(d.size * drawn); add_child(shade)
	if hidden: cloak(true)
	if kind == "lich":
		var l := OmniLight3D.new(); l.light_color = Color("40ff9a"); l.light_energy = 2.2; l.omni_range = 4.5; l.position = Vector3(0, 1.3, -0.4); add_child(l)
# ------------------------------------------------------------------ one of the crowd: a single mesh whose paint moves his limbs (Horde.sew)
var whole: Horde.Sewn         ## what his kind is made of; null: he is made of parts, a king
var body: MeshInstance3D      ## then his model is this one mesh
var clip := []                ## which clip it shows (Horde.Sewn.clips),
var shown := ""
var fps := 0.0                ## how many of its frames a second,
var off := 0.0                ## and which one stood at the hour nought
var fades := Vector4(0, -9, 0, -9)
var step_ := 1.0              ## his own way of stepping
var reel_end := 0.0           ## until then he is still staggering from the last blow,
var strays := 0.0             ## until then his body may be elsewhere than the rules have him (a blow, an entrance, a strike, a small moment): eyes, torch, ring and bar go with it (Antics.bears)
var push := Vector4.ZERO      ## what drives him: "blow" and
var sway := Vector4.ZERO      ## "reel" of his paint
var stoop := 0.0:              ## 0.5 + how far he bends forward by nature (0: nothing of his own),
	set(v): stoop = v; said_for = -1
var brow := 0.83:              ## and how high his eyes sit
	set(v): brow = v; said_for = -1
var reel_p := 0.0             ## and how hard that was (Antics.blow)
var struck := 0.0             ## the largest share of his health that one blow took from him since Antics looked last,
var struck_by := Vector3.ZERO ## and where that came from
func one_piece() -> MeshInstance3D:
	body = MeshInstance3D.new(); body.mesh = whole.mesh; body.lod_bias = Horde.COARSE; var l := Horde.luck; var big := 0.45 if size > 1.5 else 1.0; step_ = l.randf_range(0.93, 1.08)
	var own := Vector4(l.randf_range(-0.08, 0.26 if kind in ["goblin", "sneak", "spiderling"] else 0.14) * big, l.randf_range(-0.12, 0.13) * big, l.randf(), l.randf_range(-0.55, 0.45) * big); body.set_instance_shader_parameter(&"own", own); stoop = 0.5 + own.x; brow = 0.83 * (1.0 + own.y); return body
## Something throws, shakes or lifts him: told once, his paint reckons the rest (foe_pose.gdshaderinc).
func driven(to: Vector4, how: Vector4) -> void: push = to; sway = how; strays = maxf(strays, to.w + 1.0 / how.z); body.set_instance_shader_parameter(&"blow", to); body.set_instance_shader_parameter(&"reel", how)
## The frame he is in now.
func frame() -> float: var x := Horde.clock * fps + off; return fposmod(x, clip[1]) if clip[1] > 0 else clampf(x, 0.0, -clip[1] - 1.0)
## From now on he shows this clip, from that frame on; soft: he comes over to it from the pose he is in.
func shows(n: String, first := 0.0, soft := true) -> void:
	if soft and clip: fades.x = clip[0] + int(frame()) * whole.stride; fades.y = Horde.clock; body.set_instance_shader_parameter(&"fade", fades)
	clip = whole.clips[n]; shown = n; runs(first); strays = INF if whole.bends.has(n) else push.w + 1.0 / sway.z if sway.z > 0.0 else 0.0
## His pace has changed: he goes on from where he is.
func runs(first := -1.0) -> void:
	if first < 0.0: first = frame()
	fps = clip[2] * maxf(pace, 0.0) * (step_ if now == "walk" else 1.0); off = first - Horde.clock * fps; body.set_instance_shader_parameter(&"clip", Vector4(clip[0], clip[1], off, fps))
## For pictures: he stands in this pose.
func still(n: String, secs: float) -> void:
	if ap: ap.play(n); ap.seek(secs, true); ap.pause()
	elif whole: now = ""; pace = 0.0; shows(n, secs * whole.clips[n][2], false)
## Out of one piece into parts again: he will wear a crown.
func apart() -> void:
	model.queue_free(); remove_child(model); skin.clear(); whole = null; body = null; strays = 0.0; stoop = 0.0; brow = 0.83; model = Models.make("units", kind); add_child(model); dress(model); ap = Models.anim(model); now = ""; play("walk"); if hidden: cloak(true)
	if ap and Deck.look("limbs") > 1: ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; by_hand = true; owed = 0.0; beat = Engine.get_process_frames()
func knows(n: String) -> bool: return whole.clips.has(n) if whole else ap != null and ap.has_animation(n)
static func paints() -> void:
	if ghost: return
	for k in ["unit_vc", "unit_metal"]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/foe.gdshader"); m.set_shader_parameter("metal", float(k == "unit_metal")); skins[Models.mat(k)] = m
	ghost = ShaderMaterial.new(); ghost.shader = load("res://shaders/hidden.gdshader"); ghost.render_priority = 4; unseen = ShaderMaterial.new(); unseen.shader = load("res://shaders/unseen.gdshader")
static func dress(n: Node3D) -> void:
	paints()
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count(): var s: Variant = skins.get(mi.mesh.surface_get_material(i)); if s: mi.set_surface_override_material(i, s)
## behind: land stands between this one and the eye (Game.watch)
var behind := false:
	set(v): behind = v; said_for = -1
func hide_behind(on_: bool) -> void:
	if on_ != behind and not steady: behind = on_; if not hidden: wear(ghost if on_ else tint(_tint))
static var unseen: ShaderMaterial
var step_at := 0.0            ## footprints of one whom nobody sees
## Nobody sees him: air that trembles, no shadow. Then somebody does.
func cloak(on_: bool) -> void:
	paints(); wear(null if on_ else ghost if behind else tint(_tint)); var g := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if on_ else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for n in skin: n.material_override = unseen if on_ else null; if on_: n.set_meta("shadow", n.cast_shadow); n.cast_shadow = g
	else: n.cast_shadow = n.get_meta("shadow", g)
	if not on_: flash_t = 0.12
## 1 = the white blink of a hit, 2 = the blue of frost
static func tint(n: int) -> Material:
	if not white:
		white = StandardMaterial3D.new(); white.albedo_color = Color(1.0, 0.78, 0.48, 0.28); white.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; white.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		cold = StandardMaterial3D.new(); cold.albedo_color = Color(0.35, 0.75, 1, 0.22); cold.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; cold.rim_enabled = true; cold.rim = 1.0; cold.emission_enabled = true; cold.emission = Color(0.2, 0.5, 0.9); cold.emission_energy_multiplier = 0.16; rime = ShaderMaterial.new(); rime.shader = load("res://shaders/rime.gdshader")
	return [null, white, rime if in_run else cold][n]
func play(n: String) -> void:
	if now == n or not knows(n): return
	now = n
	if whole: shows(n)
	else: ap.play(n, 0.12)
## One who flies: how high above the land, where the ground is below him, and the dark spot he throws on it.
var high := 0.0
var low_at := 0.0
var lows := 0.0               ## how high he flies while he is held low: over the ground under him, not over the ridge beside him
var shade: MeshInstance3D
func place_air(g: Node, dt := 0.0, r := -1.0) -> void:
	var p := Flight.at(g, path, i, s, lane); var up := p.y + high
	if pulled or sunk > 0.0: var l := maxf(Flight.low(g, path[mini(i, path.size() - 1)]), Flight.low(g, path[mini(i + 1, path.size() - 1)])) + 0.35; lows = move_toward(lows, l, dt * 4.0) if sunk > 0.0 else l
	turns = true; sunk = move_toward(sunk, float(pulled), dt * 2.5); at = Vector3(p.x, lerpf(up, lows, sunk) + 0.10 * sin((i + s) * 2.3 + phase), p.z); position = at; if bare or not shade: return
	var over := Flight.lift(g, path, i, s) * (1.0 - sunk); if over != aside.y: aside.y = over; model.position.y = over
	low_at = Flight.ground(g, Hex.at(p.x, p.z)); shade.position.y = low_at + 0.10 - at.y; if dt <= 0.0 or at_gate: face = Flight.yaw(path); model.rotation.y = face
	if ap or whole: var k := maxf(r if r >= 0.0 else rate(), 0.35) * (speed / gait if now == "walk" else 1.0); if k != pace: beats(k)          # his wings beat on in the frost, or he would hang there like a picture
	if tint_changed() and not behind: wear(tint(_tint))
func beats(k: float) -> void:
	if whole: var f := frame(); pace = k; runs(f)
	else: pace = k; ap.speed_scale = k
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
	var over := false
	for c: Array in colds: c[1] -= dt; if c[1] <= 0.0: over = true
	if over: colds = colds.filter(func(c): return c[1] > 0.0)
	if slow > dt or colds.is_empty(): return
	var next: Array = colds[0]
	for c: Array in colds: if c[0] < next[0]: next = c
	colds.erase(next); chill = next[0]; slow = next[1] + dt
var haste := PackedFloat32Array()          ## a run: for each step of the road how much faster than its own pace it goes there (Run.muster)
var bulk := 1.0
static var hush := {}         ## the King's Peace: hexagon -> the share of his pace anybody keeps there (Deeds.peace)
static var grass := 1.0       ## the Druid's tall grass: the share of his pace whoever walks keeps everywhere (Grove.reckon)
static var bare := false      ## only the rules, no models: for many runs of the bots
## A run: k > 1 makes it the boss of the night, with so much more health and a name; loot = how many times its gold.
func crown(k: float, name_: String, loot: int) -> void:
	var great := k > 1.0 or name_ != ""; if not great and loot == 1: return          # (a boss of an early night may have less health than others of his kind)
	d = d.duplicate(); d.gold *= loot; if not great: return
	d.name = name_; d.gold *= 3; bulk = 1.3; d.size *= bulk; size = d.size; hp *= k; full = hp; eyes = Horde.eyes(self); model.scale = Vector3.ONE * bulk * drawn

static var where_on := false   ## a bot wants to know on which hexagons the damage falls
static var where := {}
var trick := ""               ## the king of a long run: what he can (Kings),
var court := {}               ## and what he remembers of this night
var lent := false             ## hidden only because the Shadow King walks beside him
var grown := 1.0              ## a night of giants: so much larger than his kind
## A boss (Kings.arm): a model of his own in its true size, or his kind ("") made as tall as he is.
func become(own: String, tall: float) -> void:
	d = d.duplicate(); grown = 1.0 / bulk if own else tall / Data.FOES[kind].size / bulk; d.size = tall; size = tall; if bare: return
	gait /= drawn; drawn = 1.0; eyes = 1.0; torch = 0.0
	if whole and not own: apart()
	if own: whole = null; body = null; model.queue_free(); remove_child(model); skin.clear(); model = Models.make("units", own); add_child(model); dress(model); ap = Models.anim(model); by_hand = false; now = ""; play("walk"); if hidden: cloak(true)
	if own and ap and Deck.look("limbs") > 1: ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; by_hand = true; owed = 0.0; beat = Engine.get_process_frames()
	model.scale = Vector3.ONE * bulk * grown * drawn
func grow_by(k: float) -> void: if k != 1.0: grown = k; d = d.duplicate(); d.size *= k; size = d.size; if model: model.scale = Vector3.ONE * bulk * grown * drawn
var drop := 0                 ## over a waterfall, so many levels (Swim.look):
var plunge := 0.0            ## how high he is in the air
var out := 0.0               ## how far out over the edge he shoots, clear of the falling sheet
var fell := 0.0              ## and how fast he falls
func step(dt: float, g: Node) -> void:
	if dead: return
	if colds: thaw(dt)
	slow -= dt; frozen -= dt; flash_t -= dt; bare_for -= dt; seat -= dt
	if armored and (bare_for > 0.0) != opened: opened = bare_for > 0.0; if opened: g.fx.chips(breast(), Color("c9d2de"), 8)          # plates fly off
	var r := 0.0; if frozen <= 0.0: reels = false; r = rate() if on != i else quick if slow <= 0.0 else quick * (chill if bulk == 1.0 else (1.0 + chill) / 2)          # (the next one who freezes him makes ice again)
	var last := path.size() - 1; var stands := false
	if i == last or duel != null or now != "walk" or g.walls:          # (most of them just walk most of the time: none of this is asked then)
		var gate: bool = i == last and s >= stop and (g.state == g.OVER or not woes.has("push"))          # (thrown back he strikes nobody; once it is over nobody carries him back any more, Blows.step)
		var met := duel != null and held(); if met: gate = false; r = minf(r, 1.0)
		var wall: Deed.Wall = Deed.stops(g, self) if g.walls and not met else null; if wall: gate = false; r = minf(r, 1.0)          # a gate or a beam across his road
		stands = gate or met or wall != null
		if stands:
			at_gate = gate; hit_t -= dt * r
			if hit_t <= 0 and frozen <= 0.0: hit_t = 1.3; swing = 0.4; now = ""; play("attack"); if model and seen: Voices.say(g, self, "strike")
			if swing > 0:
				swing -= dt * r
				if swing <= 0 and met: Drill.struck(g, self)
				elif swing <= 0 and wall: Deed.batter(g, self, wall)
				elif swing <= 0: g.foe_hits(self)
		elif now != "walk" and (swing <= -0.99 or hit_t < 0.5) and (not now in ["thrown", "shake"] or frozen <= 0.0): play("walk")
	if not stands:
		at_gate = false; hit_t -= dt; s += dt * speed * r / 1.732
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
var even := false             ## it goes straight on there: then the way he goes and how far beside the middle he walks are the same all over it
var way: Vector2
var side: Vector2
func step_on(g: Node) -> void:
	if not road: road = g.w.road_of(path)
	on = i; come = road.come[i]; mid = road.mid[i]; go = road.go[i]; turn_in = mid - come; turn_out = go - mid; low = road.y[i]; back = road.back[i]; ahead = road.ahead[i]; even = turn_in == turn_out; turns = true; if even: way = turn_in.normalized() if turn_in.length_squared() > 0.0001 else Vector2(0, 1); side = Vector2(-way.y, way.x) * lane
	quick = haste[mini(i, haste.size() - 1)] if haste else 1.0
	if hush: quick *= hush.get(path[i], 1.0)
	if grass != 1.0 and not air and not wet: quick *= grass
	half = false; if not trail: Horde.file(self, g.w)
	if trail or court.has("down"): ground = Tread.NONE          # (who swims or digs has a height of his own)
	else:
		if not road.feet.has(i): road.feet[i] = Tread.feet(g.board, path, i)
		ground = road.feet[i]
var ground := Tread.NONE      ## how much higher than his place the round land is on this hexagon (Tread.feet); empty: nowhere
var late := 0.0               ## time his turning has not had yet
var turns := true             ## he is still turning, or was told something new: look closer,
var looked := Vector2.ZERO    ## and the way he was to look then,
var kept := 0.0               ## and his side of the road
## r: how fast he is just now (rate), if whoever asks knows it already.
func place(g: Node, dt := 0.0, r := -1.0) -> void:
	if air: place_air(g, dt, r); return
	if bare: place_bare(g); return
	if on != i: step_on(g)
	var q := come.lerp(mid, s).lerp(mid.lerp(go, s), s); var h := low; var up := back
	if s >= 0.5:
		up = ahead; if not half: half = true; turns = true; if not trail: Horde.file(self, g.w)
	if up > 0.01: var z0 := 0.23 if up < 0.75 else 0.66; h += up * clampf((absf(0.5 - s) * 2.0 - z0) / (0.97 - z0), 0, 1)
	if not even: way = turn_in.lerp(turn_out, s); way = way.normalized() if way.length_squared() > 0.0001 else Vector2(0, 1); side = Vector2(-way.y, way.x) * lane          # as World.along() does it
	elif lane != kept: side = Vector2(-way.y, way.x) * lane
	var p := Vector3(q.x + side.x, h, q.y + side.y); if p != at: at = p; position = p
	if ap or whole: var k := maxf(r if r >= 0.0 else rate(), 0.001) * (speed / gait) if now == "walk" else 1.0 if now == "thrown" or now == "shake" else maxf(r if r >= 0.0 else rate(), 0.001); if k != pace: beats(k)
	if not seen and dt > 0.0 and not trail: return          # far outside the picture nobody asks which way he looks
	if ground:          # his feet go over the brow and up the bank: only for the eye, as all of aside
		var up_ := Tread.at(ground, s, file); if up_ != aside.y: aside.y = up_; model.position.y = up_
	elif aside.y != 0.0 and not trail: aside.y = 0.0; model.position.y = 0.0
	var fights := at_gate or duel != null; var dir := way
	if at_gate: dir = (Hex.centre(g.w.land.castle) - Vector2(p.x, p.z)).normalized()
	elif fights and is_instance_valid(duel): dir = Vector2(duel.at.x - p.x, duel.at.z - p.z)          # he looks at the soldier who holds him, even one he has already run past
	if turns or lane != kept or dt <= 0.0 or not even and absf(dir.x - looked.x) + absf(dir.y - looked.y) > 0.0004:          # on a straight stretch all of this is as it was
		if dt <= 0.0: file = filed; fore = fored
		if even and late <= 0.0 and dt > 0.0 and lane == kept and not fights and not trail: late = dt          # he only goes over to his file, or turns a little: every second frame is enough for that
		else:
			looked = dir; kept = lane; turns = fights or trail != null; var span := dt + late; late = 0.0
			if duel != null: filed = lane; fored = 0.0          # who fights stands where the other one strikes
			if file != filed:          # he goes over to it, his face a little that way
				var to := move_toward(file, filed, span * (0.8 if duel != null else 0.5 * speed * (r if r >= 0.0 else rate()))); turns = true
				if to != file and not fights: dir += Vector2(-way.y, way.x) * (0.36 * signf(to - file) * minf(absf(filed - to) * 8.0, 1.0))
				file = to
			if fore != fored: fore = move_toward(fore, fored, span * (0.6 if duel != null else 0.3 * speed * (r if r >= 0.0 else rate()))); turns = true
			if not trail: var by := Vector2(-way.y, way.x) * (file - lane) + way * fore; if absf(by.x - aside.x) + absf(by.y - aside.z) > 0.012: aside = Vector3(by.x, aside.y, by.y); model.position = Vector3(by.x, model.position.y, by.y)
			var y := atan2(-dir.x, -dir.y)          # Hex.yaw
			if dt <= 0.0: face = y; model.rotation.y = y
			elif absf(angle_difference(face, y)) > 0.002: turns = true; face = lerp_angle(face, y, clampf(span * 9.0, 0, 1)); model.rotation.y = face          # on a straight stretch it looks ahead already
	var t := 1 if flash_t > 0.0 and not steady else 2 if slow > 0.0 and not woes.has("tar") or frozen > 0.0 and not reels else 0; if t != _tint: _tint = t; if not behind: wear(tint(t))          # (tint_changed)
	if trail: Swim.look(self, dt); return
	if hidden and dt > 0.0 and absf(i + s - step_at) > 0.35: step_at = i + s; var fx: Fx = g.fx; fx.dust(position + Vector3(0, 0.05, 0), 3, 0.20, Color("cfc6b2"))
var skin: Array[MeshInstance3D] = []          ## all he is made of
func wear(m: Material) -> void:
	if skin.is_empty(): skin.assign(model.find_children("*", "MeshInstance3D", true, false)); if body: skin.push_front(body)
	for n in skin: if n != body: n.material_overlay = m
	if body: body.material_overlay = m if m == ghost else null; body.set_instance_shader_parameter(&"coat", 0.0 if m == null or m == ghost else 1.0 if m == white else 3.0 if m == rime else 2.0)          # the blink and the frost are part of his own paint: nothing is drawn a second time
var _tint := 0
var steady := false          ## a great foe is so large and so often struck that he would be a white blot all night (Great.begin)
func tint_changed() -> bool:
	var t := 1 if flash_t > 0 and not steady else (2 if slow > 0 and not woes.has("tar") or frozen > 0 and not reels else 0)
	if t == _tint: return false
	_tint = t; return true
# ------------------------------------------------------------------ what is drawn beside him. He reckons it himself: a script reads what is its own several times as fast as what belongs to another, and this is asked of everybody in every frame
const EDGE := 4.0            ## whoever is so far outside the picture still throws his shadow into it
var feet := PackedFloat32Array()          ## his numbers as he handed them over last: his feet (FOOT of them, feet.gdshader)
var bar := PackedFloat32Array()           ## and his bar (BAR of them, bar.gdshader). To hand over a whole row costs no more than to write one of its numbers: so each frame only what has changed is written
var said_for := -1            ## for which Game.bar_told he wrote all of them. -1: something about himself is new
var strayed := false          ## in these his body was elsewhere than the rules have him
var said_hp := INF            ## and for which health, colour, bite and way to look they are
var said_look := -1
var said_gone := -1.0
var faced := INF
var face_cos := 1.0
var face_sin := 0.0
var bar_up := 0.0             ## how high over him his bar hangs
var dotted := false           ## unhurt: a dot
static var mode := [1.0, 1.0, 0.0, 0.17, false]          ## (Game.draw_bars)
## His numbers for this frame, behind those of the others (Game.draw_bars).
func numbers(eye: Transform3D, wide: float, up: float, soon: float, news: int, g: PackedFloat32Array, b: PackedFloat32Array) -> void:
	if trick and Kings.crowd(court.key): seen = true; return          # one bar for all of them: his script draws it
	var q := eye * at; seen = absf(q.x) < EDGE - q.z * wide and absf(q.y) < EDGE - q.z * up; if not seen or hidden: return
	if said_for != news: said_for = news; tell()
	var r := feet; q = at + aside; var x := q.x; var y := q.y; var z := q.z
	if face != faced: faced = face; face_cos = cos(face); face_sin = sin(face); r[1] = face_cos; r[5] = face_sin
	if soon < strays and borne(soon):          # his body is not where the rules have him just now: all this goes with it
		strayed = true; r[3] = x + feet_by.x; r[4] = size * drawn * squeezed; r[6] = feet_by.y; r[7] = y + 0.13 + feet_by.y; r[10] = tips; r[11] = z + feet_by.z; x += mid_by.x; z += mid_by.z
		if turns_by != 0.0: r[1] = cos(face + turns_by); r[5] = sin(face + turns_by); faced = INF
	else:
		if strayed: strayed = false; r[4] = size * drawn; r[6] = 0.0; r[10] = 0.0
		r[3] = x; r[7] = y + 0.13; r[11] = z
	g.append_array(r); r = bar
	if hp != said_hp: health()
	var look := 2 if slow > 0.0 else 1
	if dotted:
		if look == 1: look = 0
		if mode[4] and not armored and not air: return
	if look != said_look: said_look = look; var c: Color = LOOKS[look]; r[12] = c.r; r[13] = c.g; r[14] = c.b
	if gone != said_gone: said_gone = gone; r[19] = gone
	if armored and not air: r[18] = 3.0 if bare_for > 0.0 else 1.0
	r[3] = x; r[7] = y + bar_up; r[11] = z; b.append_array(r)
const LOOKS := [Color(0.93, 0.13, 0.15), Color(0.95, 0.25, 0.2), Color(0.4, 0.75, 1)]          ## the red dot of an unhurt one, the bar of a hurt one, either of them in frost
## All that seldom changes.
func tell() -> void:
	if feet.is_empty(): feet.resize(16); feet.fill(0.0); bar.resize(20); bar.fill(0.0); bar[10] = 1.0; bar[15] = 1.0
	var tall := size * drawn; faced = INF; strayed = true; said_hp = INF; said_gone = -1.0; bar[18] = 2.0 if air else 0.0
	feet[0] = 0.0 if air else (0.62 + 0.30 * lerpf(size, tall, 0.6)) * (mode[1] if size >= 1.5 else mode[0])          # small ones march close together: broader rings would run into one band. In the air none: his shadow is on the ground already
	feet[2] = eyes + stoop; feet[8] = 0.0 if wet else torch; feet[9] = 0.0 if air or behind else brow; feet[12] = mode[2]; feet[13] = float(casts); feet[14] = phase * 0.159; feet[15] = float(tag == "boss")
## Hurt or healed. From afar a red dot over each unhurt head: so they can be counted.
func health() -> void:
	said_hp = hp; var big := size >= 1.5; var tall := size * drawn; dotted = hp >= full and not big
	if dotted: bar[0] = mode[3] if size < 0.9 else mode[3] * 1.25; bar[5] = bar[0]; bar_up = tall + 0.24; bar[16] = 1.0; bar[17] = 1.0
	else: bar[0] = clampf(lerpf(size, tall, 0.4) * 0.85, 0.6, 1.5); bar[5] = 0.19 if big else 0.13; bar_up = tall + 0.32 + (0.55 if kind == "champion" else 0.0); bar[16] = clampf(hp / full, 0.0, 1.0); bar[17] = 0.0
## Where his body is in the picture that comes next, seen from the place the rules have him: the same curve as "carried" in foe_pose.gdshaderinc. false: just there.
var feet_by := Vector3.ZERO   ## so far his feet, in the world,
var mid_by := Vector3.ZERO    ## and so far his middle, over the ground
var tips := 0.0               ## 8 * which way (of 256) + how far he is turned over that way
var turns_by := 0.0           ## how far he has turned round himself
var squeezed := 1.0           ## he lands and gives way
func borne(soon: float) -> bool:
	var b := push; var r := sway; var t := (soon - b.w) * r.z; var mid := whole.tall * 0.5; var to: Vector3; var wx := 0.0; var wy := 1.0; var lean := 0.0; turns_by = 0.0; squeezed = 1.0
	if r.z > 0.0 and t >= 0.0 and t < 1.0:
		if r.w > 2.5: t = (1.0 - t) * (1.0 - t); to = Vector3(b.x, b.y, b.z) * t
		else:
			var gate := r.w > 0.5; var up := 0.75 if gate else 0.6; var q := minf(t / up, 1.0); var s_: float; var far := sqrt(b.x * b.x + b.z * b.z); if far > 0.0001: wx = b.x / far; wy = b.z / far
			if gate: s_ = (1.0 - q) * (1.0 - q); lean = r.x * sin(PI * minf(t * 1.05, 1.0))
			else: s_ = 1.0 - (1.0 - t / 0.2) * (1.0 - t / 0.2) if t < 0.2 else 1.0 - smoothstep(0.2, 1.0, t); lean = r.x * s_
			to = Vector3(b.x * s_, b.y * 4.0 * q * (1.0 - q), b.z * s_)
			if r.y != 0.0: var bow := lean; lean += TAU * r.y * q; var x := mid * (sin(bow) - sin(lean)); to += Vector3(wx * x, mid * (cos(bow) - cos(lean)), wy * x)          # he turns over in the air
			if t > up: squeezed = 1.0 - sin(PI * minf((t - up) / 0.35, 1.0)) * minf(b.y / (mid * 2.0), 1.0) * 0.22
	else:
		if not whole.bends.has(shown): return false
		var l: PackedVector3Array = whole.bends[shown]; var n := l.size() / 2; var j := soon * fps + off; j = fposmod(j, n) if clip[1] > 0 else clampf(j, 0.0, n - 1.0); var k := int(j) * 2; var m := mini(k + 2, l.size() - 2); j -= int(j); if l[k + 1].distance_squared_to(l[m + 1]) > 4.0: j = roundf(j)          # (upside down there are two ways to say the same)
		to = l[k].lerp(l[m], j); var x := l[k + 1].lerp(l[m + 1], j); lean = sqrt(x.x * x.x + x.y * x.y); if lean > 0.0001: wx = x.x / lean; wy = x.y / lean
		turns_by = x.z          # between two frames, as the paint does it: a strike comes down in three of them
	var c := cos(face); var z := sin(face); var size_ := model.scale.x; feet_by = Vector3(to.x * c + to.z * z, to.y, to.z * c - to.x * z) * size_; var way := Vector2(wx * c + wy * z, wy * c - wx * z)
	var out_ := mid * size_ * sin(lean); mid_by = Vector3(feet_by.x + way.x * out_, 0.0, feet_by.z + way.y * out_); lean = fposmod(lean, TAU); tips = 0.0 if lean < 0.001 else float(posmod(roundi(way.angle() * 256.0 / TAU), 256)) * 8.0 + lean; return true

func chest() -> Vector3: return position + Vector3(0, size * 0.55, 0)
## And that place of a body as large as others of his kind, half a step to his side of the road: for effects that throw the dice of the match. It knows nothing of files and captains, or a match would hang on looks (FxForge, the breath of a flame tower).
func known() -> Vector3: return position + (aside if air else Vector3.ZERO if trail else Vector3(side.x, 0.0, side.y) * (Horde.SPREAD - 1.0)) + Vector3(0, size * (kin if kin > 0.0 else drawn) * 0.55, 0)
var kin := 0.0                ## how large he would be drawn if he did not lead (Horde.heads)
## The same on the body one sees: chest() is for whatever counts, this for what only has to look right.
func breast() -> Vector3: return position + aside + Vector3(0, size * drawn * 0.55, 0)
var aside := Vector3.ZERO     ## how far beside his place he is drawn (Horde.SPREAD), and how much higher over a roof (Flight.lift)
var shield := 0              ## so many more hits it stops, weak or strong (Data.TWISTS)
var tag := "":                ## "boss" or "purse": it has a face of its own at the top right
	set(v): tag = v; said_for = -1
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
		shield -= 1; g.fx.sparks(breast(), Color(1, 0.85, 0.5), 5, 2.6, 0.16)
		if shield == 0 and board_: g.fx.chips(breast(), Color("8a5a2c"), 9); model.remove_child(board_); board_.queue_free(); board_ = null; skin.clear()
		return
	hp -= n; flash_t = 0.07; if whole and not g.quiet and n / full > struck: struck = n / full; struck_by = g.by.position if g.by else at + Vector3(0, 0, 1); Antics.hits.append(self)
	if hp <= 0 and rises > 0 and not woes.has("shut"): rises -= 1; hp = full * Data.TWISTS.rise.health; frozen = 0.7; reels = true; g.fx.flash(breast(), Color(0.3, 1, 0.6), 1.8, 0.5); g.fx.ring(position + aside, Color(0.35, 1, 0.65), 1.1, 0.6); return
	if hp <= 0:
		dead = true; if wet: Swim.count(kind, 1)
		g.foe_dies(self)
## Out of the air: one sees where he comes down.
func hits_ground() -> void: if shade: shade.visible = false; var fx: Fx = get_parent().fx; fx.dust(position, 7, 0.22 * size + 0.12)
## It has struck the gate and is gone, up in dark smoke.
func leave() -> void:
	var t := create_tween(); t.tween_interval(0.20 if whole else 0.10); t.tween_property(model, "scale", Vector3.ONE * 0.06, 0.28).set_ease(Tween.EASE_IN); t.tween_callback(queue_free)
## His two paints give way to those of the dying: they know by themselves when he is gone.
static var ashes := {}
static func burn(l: Array, fx: Fx) -> void:
	if ashes.is_empty(): for k in ["unit_vc", "unit_metal"]: var m := ShaderMaterial.new(); m.shader = load("res://shaders/foe_gone.gdshader"); m.set_shader_parameter("metal", float(k == "unit_metal")); ashes[skins[Models.mat(k)]] = m
	fx.dying(ashes.values())
	for n: MeshInstance3D in l:
		for i in n.mesh.get_surface_count():
			var a: Variant = ashes.get(n.get_surface_override_material(i)); if a: n.set_surface_override_material(i, a)
			else: n.set_surface_override_material(i, ashes.values()[0])          # his eyes go out
		n.set_instance_shader_parameter("gone", fx.clock)
func fall() -> void:
	if hidden and not under: hidden = false; cloak(false)          # who dies unseen is seen to fall
	flash_t = 0; tint_changed(); wear(null)
	if whole: Antics.of(get_parent()).fell(self); return
	if ap: ap.speed_scale = 1.0; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
	now = ""; play("death"); if wet: Swim.sinks(get_parent(), self); return
	var t := create_tween()
	if air and aside.y > 0.0: create_tween().tween_property(model, "position:y", 0.0, 0.42).set_ease(Tween.EASE_IN)
	if air: t.set_parallel(); t.tween_property(self, "position:y", low_at + 0.05, 0.42).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); if not ap: t.tween_property(model, "rotation:z", 2.4 if lane > 0.0 else -2.4, 0.42)
	if air: t.tween_property(shade, "scale", shade.scale * 0.6, 0.42); t.chain().tween_callback(hits_ground); t.set_parallel(false)
	if not ap and not air: t.tween_property(model, "scale", Vector3(1, 0.05, 1), 0.3)
	if size < 3.0: wear(null); burn(skin, get_parent().fx); create_tween().tween_callback(func(): for n in skin: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF).set_delay(0.45); t.tween_interval(0.58 if air else 1.0); t.tween_callback(queue_free); return          # knocked over, then he burns away: no bodies on the road
	t.tween_interval(1.5); t.tween_property(self, "position:y", (low_at if air else position.y) - 0.7, 0.7).set_ease(Tween.EASE_IN); t.tween_callback(queue_free)
