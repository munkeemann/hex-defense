class_name Tide
extends RefCounted
## The Tide Admiral's own things: throwing enemies back and soaking them (his towers ask for it here), the mana that brings him, his skills that are more than numbers (Commanders.ALL.admiral), his ray. One for each game (Deeds.tide), beside toll.gd.
## In Foe.woes: throws = how often he has been thrown back tonight, wet = seconds he is still soaked, crab = seconds he is still a crab, paid = he has brought his mana, lands = he is in the air and will feel it.
## No water and no road moves for any of this: soaked is a state of an enemy, not of the ground.
const SHARE := [1.0, 0.75, 0.5, 0.25]          ## how far each throw of the same enemy still goes; after the last he stands firm
const WET := {"far": 1.5, "most": 2.0, "bolt": 1.25, "leap": 1.5}          ## a soaked one flies so much farther, but at most so many hexagons more; lightning hurts him more and leaps farther to him
const CATCH := {"one": 2, "big": 6}          ## mana for the first throw or hold of an enemy
const BEAT := 0.25
const SQUALL := {"near": 7.0, "long": 14.0, "pace": 7.0, "back": 6.0, "wet": 5.0, "some": 5}          ## it comes when the first on foot is so near the gate, runs so far out along the roads, so fast, and blows them so far back; earlier only for a crowd
const RIDE := {"pace": 3.4, "reach": 3.6, "slow": 0.7, "more": 1.2}          ## units a second, units round him
const CRAB := {"every": 10.0, "lasts": 4.5, "slow": 0.55, "more": 1.25}
const SHORE := 2              ## hexagons to the water
var beat := 0.0
var blown := false            ## the squall comes once a night
var gust := -1.0              ## how far out it has come, -1 = not there
var gone := {}                ## whom it has thrown
var crab_in := 0.0
var spot := Vector3.ZERO      ## where he rides
var goal := Vector3.ZERO
var ray: Beast                ## one sees him; null for the bots
func clear(g: Node3D) -> void:
	beat = 0.0; blown = false; gust = -1.0; gone.clear(); crab_in = 3.0; if g.w: spot = g.w.pos(g.w.land.castle); goal = spot

# ------------------------------------------------------------------ throwing and soaking
static func big(f: Foe) -> bool: return "big" in f.traits or f.tag == "boss"
## Can he be thrown just now?
static func loose(f: Foe) -> bool: return not f.dead and f.woes.get("throws", 0) < SHARE.size() and f.woes.get("again", 0.0) <= 0.0
## So many hexagons back along his own road: less each time, half for trolls and kings, farther if he is soaked. How far it really is, 0 if he stands firm.
static func throw_back(g: Node3D, f: Foe, far: float) -> float:
	if far <= 0.0 or not loose(f): return 0.0
	var n: int = f.woes.get("throws", 0); far = (far + Skills.number(g, "seas", 0.0)) * SHARE[n] * (0.5 if big(f) else 1.0)
	if f.woes.has("wet"): far = minf(far * (WET.far + f.woes.get("slick", 0.0)), far + WET.most)
	Blows.shove(f, far); f.woes.throws = n + 1; f.woes.lands = true
	if Skills.number(g, "spray", 0.0) > 0.0: soak(f, Skills.number(g, "spray", 0.0))
	salt(g, f); if not g.quiet: g.fx.dust(f.position, 5, 0.22, Color("cfe9ec")); g.fx.sparks(f.breast(), Color("8fe6ea"), 6, 3.0, 0.18)
	return far
static func soak(f: Foe, secs: float) -> void: f.woes.wet = maxf(f.woes.get("wet", 0.0), secs)
static func salt(g: Node3D, f: Foe) -> void: if Skills.number(g, "salt", 0.0) > 0.0: Deed.crack(f, Skills.number(g, "salt", 0.0))
## What a blow of this tower is worth more on him because he is soaked (Blows.worth).
static func wetter(g: Node3D, t: Tower, n: float) -> float: return n * Skills.number(g, "undertow", 1.0) * (WET.bolt if t and t.d.kind == "bolt" else 1.0)
## Does it stand beside water that is there anyway (Shore Lights)?
static func ashore(g: Node3D, t: Tower) -> bool:
	for v: Vector2i in t.foot: for q: Array in Hex.near(v.x & 1, SHORE): if g.w.h.has(v + q[1]) and g.w.wades(v + q[1]): return true
	return false

# ------------------------------------------------------------------ the night
## Does he lead, or stand beside whoever leads?
static func here(g: Node3D) -> bool: return g.commander == "admiral" or Commanders.allies.any(func(a): return a.who == "admiral")
func step(g: Node3D, dt: float) -> void:
	if gust >= 0.0: blow(g, dt)
	if Skills.number(g, "ride", 0.0) > 0.0: ride(g, dt)
	beat += dt; if beat < BEAT: return
	beat -= BEAT; var boots := Skills.number(g, "boots", 1.0); var wind := Skills.number(g, "headwind", 1.0); var hurt := Skills.number(g, "landing", 0.0)
	for f: Foe in g.foes.duplicate():
		if f.dead: continue
		catch_(g, f); if wind < 1.0 and f.air: Deed.slow(f, wind, BEAT * 2.0)
		var w := f.woes; if w.is_empty(): continue
		if boots < 1.0 and w.has("wet"): Deed.slow(f, boots, BEAT * 2.0)
		if w.has("lands") and not w.has("push"): w.erase("lands"); if hurt > 0.0: g.strike(f, f.full * hurt * (0.5 if big(f) else 1.0), null, true)
	if Skills.number(g, "squall", 0.0) > 0.0 and not blown: brew(g)
	if Skills.number(g, "crab", 0.0) > 0.0: crab_in -= BEAT; if crab_in <= 0.0: change(g)
## The first time an enemy is thrown or held it brings mana. Those who fall before anybody has looked are counted when they fall.
static func catch_(g: Node3D, f: Foe) -> void:
	var w := f.woes; if w.has("paid") or not (w.has("throws") or w.has("times") or w.has("went")): return
	w.paid = true; if w.has("times"): salt(g, f)
	if f.kind != "skeleton": g.give("mana", CATCH.big if big(f) else CATCH.one, f.breast() + Vector3(0, 0.6, 0))
static func fell(g: Node3D, f: Foe) -> void: if here(g): catch_(g, f)
## What the morning brings him: asked twice, so it only reckons.
static func dawn(g: Node3D) -> Dictionary: var n := int(Skills.number(g, "pearls", 0.0)); return {"mana": n} if n and here(g) else {}

## The Great Squall waits until the first on foot are near the gate and a crowd stands behind them, or nobody else is to come.
func brew(g: Node3D) -> void:
	var first := INF; var n := 0; for f: Foe in g.foes: if not f.dead and not f.air and not f.at_gate: first = minf(first, f.progress()); n += int(f.progress() < SQUALL.long)
	if first < SQUALL.near and (n >= SQUALL.some or g.queue.is_empty() or first < 2.0): blown = true; gust = 0.0; gone.clear(); if not g.quiet: g.hud.announce("The Great Squall", "Back with them!", Color("9fe8ee")); g.sfx.play("breath", -5, 0.7); g.fx.shake = maxf(g.fx.shake, 0.06)
func blow(g: Node3D, dt: float) -> void:
	gust += dt * SQUALL.pace
	for f: Foe in g.foes:
		if f.dead or f.air or gone.has(f) or f.progress() > gust: continue
		gone[f] = true; f.woes.erase("again"); Blows.shove(f, SQUALL.back * (0.5 if big(f) else 1.0)); soak(f, SQUALL.wet); f.woes.lands = true; salt(g, f)          # not one of the four throws
	if not g.quiet: for p: Array in ways(g): var i := p.size() - 1 - int(gust); if i >= 0: var at: Vector3 = g.board.over(p[i]); g.fx.dust(at + Vector3(0, 0.4, 0), 3, 0.42, Color("dff3f6")); g.fx.sparks(at + Vector3(0, 0.9, 0), Color("a6ecf2"), 4, 4.0, 0.16)
	if gust > SQUALL.long: gust = -1.0
static func ways(g: Node3D) -> Array: return range(g.w.land.spawn.size()).map(func(i): return g.way(i))
## The Admiral Rides: his ray glides to wherever they stand thickest, and under it everybody walks slower and is easier to hit. He strikes nobody.
func ride(g: Node3D, dt: float) -> void:
	spot = spot.move_toward(goal, dt * RIDE.pace); if is_instance_valid(ray): ray.glide(spot, dt)
	if fmod(beat + dt, BEAT) > dt: return
	var best := 0.0; var on := {}; for f: Foe in g.foes: if not f.dead and not f.hidden: on[f.cell] = on.get(f.cell, 0.0) + f.hp; if flat(f.at, spot) <= RIDE.reach: Deed.slow(f, RIDE.slow, BEAT * 2.0); Deed.mark(f, RIDE.more, BEAT * 2.0)
	for v: Vector2i in on:
		if not g.w.h.has(v): continue          # flyers come from beyond the land: no ground there to glide to
		var sum := 0.0; for u: Vector2i in on: if Hex.dist(u, v) <= 2: sum += on[u]
		if sum > best + 0.01: best = sum; goal = g.w.pos(v)
static func flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()
## Sea Change: the strongest on foot whom one sees is a crab for a while: small, slow, without armor, without spells.
func change(g: Node3D) -> void:
	var f := Deed.strongest(g.foes.filter(func(q: Foe) -> bool: return not q.dead and not q.hidden and not q.air and not q.woes.has("crabbed"))); if f == null: crab_in = 0.5; return
	crab_in = CRAB.every; var secs: float = CRAB.lasts * (0.5 if f.tag == "boss" else 1.0); f.woes.crab = secs; f.woes.crabbed = true; f.chant = -secs
	f.bare_for = maxf(f.bare_for, secs); Deed.mark(f, CRAB.more, secs); Deed.slow(f, CRAB.slow, secs)
	if not g.quiet: Shell.put(g, f); g.fx.flash(f.breast(), Color("9ff0e6"), 1.8 * f.size, 0.25); g.sfx.play("spit", -8, 0.7)

# ------------------------------------------------------------------ what one sees
static var _teal := {}
## Blue roofs, flags and banners become the sea green of his house, as Toll.darken does it for hers. all = everything a little, for a figure or a beast that only stands in.
static func dye(n: Node3D, all := false) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var key := [m.mesh, all]
		if not _teal.has(key):
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var a := m.mesh.surface_get_arrays(i); var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
				for j in c.size():
					var q := c[j]; var k := q.get_luminance()
					if q.b > q.r * 1.5 and q.b > q.g * 1.25: c[j] = Color(q.b * 0.16, q.b * 0.62, q.b * 0.66, q.a)
					elif all: c[j] = q.lerp(Color(k * 0.45, k * 1.15, k * 1.20, q.a), 0.6)
				if c: a[Mesh.ARRAY_COLOR] = c
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(i, m.mesh.surface_get_material(i))
			_teal[key] = out
		m.mesh = _teal[key]
static func castle() -> Node3D:
	if Toll.is_there("towers", "castle_admiral"): return Models.make("towers", "castle_admiral")
	var o := Models.make("towers", "castle"); dye(o); return o
static func stage(g: Node3D, d: Deeds) -> void:
	var on := Skills.number(g, "ride", 0.0) > 0.0
	if on and not is_instance_valid(d.tide.ray): d.tide.ray = Beast.new(); d.tide.ray.g = g; g.add_child(d.tide.ray)
	elif not on and is_instance_valid(d.tide.ray): d.tide.ray.queue_free(); d.tide.ray = null
	if is_instance_valid(d.tide.ray): d.tide.ray.visible = false
## His ray over the crowd, he on it: the figure of the hill, which stays away for the night while he leads.
class Beast extends Node3D:
	var g: Node3D
	var t := 0.0
	func _ready() -> void:
		var own := "ray" if Toll.is_there("units", "ray") else "admiral" if Toll.is_there("units", "admiral") else "wyvern"; var b := Models.make("units", own); if own == "wyvern": Tide.dye(b, true); b.scale = Vector3.ONE * 0.7
		add_child(b); var ap: AnimationPlayer = Models.anim(b); if ap: for n in ["fly", "idle"]: if ap.has_animation(n): ap.play(n); break
		visible = false
	func glide(to: Vector3, dt: float) -> void:
		var a := to - global_position; a.y = 0.0; if a.length() > 0.02 and visible: rotation.y = lerp_angle(rotation.y, Hex.yaw(Vector2(a.x, a.z)), minf(1.0, dt * 3.0))
		t += dt; visible = true; global_position = Vector3(to.x, Flight.ground(g, Hex.at(to.x, to.z)) + 3.1 + 0.18 * sin(t * 1.6), to.z)
	func _process(_dt: float) -> void: if g.state != g.NIGHT: visible = false
## A crab in his place: he himself is hidden as long as it lasts.
class Shell extends Node3D:
	var f: Foe
	static func put(game: Node3D, f_: Foe) -> void:
		if not f_.model: return
		var n := Shell.new(); n.f = f_; f_.add_child(n); var m: Node3D
		if Toll.is_there("units", "crab"): m = Models.make("units", "crab"); var ap := Models.anim(m); if ap and ap.has_animation("walk"): ap.play("walk")
		else: var b := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = 0.42; s.height = 0.5; b.mesh = s; b.material_override = game.fx.matte(Color("e8603c")); b.position.y = 0.28; m = Node3D.new(); m.add_child(b)
		n.add_child(m); m.scale = Vector3.ONE * (0.75 + 0.25 * f_.size); m.rotation.y = f_.face + PI / 2.0; f_.model.visible = false
	func _process(_dt: float) -> void:
		if is_instance_valid(f) and not f.dead and f.woes.has("crab"): return
		if is_instance_valid(f) and f.model: f.model.visible = true
		queue_free()
## The arm of the Kraken Cradle under him whom it holds: up out of the ground, round his middle, and down again when he is let go. A flyer is fetched higher up. Only to be seen.
class Grip extends Node3D:
	var f: Foe
	var wide := 1.0
	var secs := 0.0
	var t := 0.0
	var m: Node3D
	static func put(game: Node3D, f_: Foe, secs_: float) -> void:
		if not Toll.is_there("units", "kraken_arm"): return
		var n := Grip.new(); n.f = f_; n.secs = secs_; game.add_child(n); n.m = Models.make("units", "kraken_arm"); n.add_child(n.m); n.global_position = f_.global_position; n.rotation.y = f_.face
		var tall := maxf(1.0, (f_.breast().y - f_.global_position.y) / 0.62); n.wide = 0.8 + 0.3 * f_.size; n.m.scale = Vector3(n.wide, tall, n.wide); n._process(0.0)
	func _process(dt: float) -> void:
		t += dt; if not is_instance_valid(f) or f.dead: secs = minf(secs, t)
		else: global_position = f.global_position + f.aside
		var up := minf(ease(minf(t / 0.25, 1.0), 0.4), 1.0 - clampf((t - secs) / 0.35, 0.0, 1.0)); m.position.y = -1.5 * m.scale.y * (1.0 - up); var hug := 1.0 - 0.16 * exp(-5.0 * fmod(t, 1.0)) * float(t >= 1.0 and t < secs); m.scale.x = wide * hug; m.scale.z = wide * hug          # it squeezes once a second
		if t > secs + 0.35: queue_free()
