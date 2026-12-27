class_name Toll
extends RefCounted
## The Toll Keeper's own things: her skills that are more than numbers (Commanders.ALL.tollkeeper), her colours, her gargoyle. One for each game (Deeds.toll), beside the skills of the others in deeds.gd.
const KEEPS := 6              ## grave silver she takes every dawn, whatever happens
const EVERY := 10             ## Handling Fee: so many fallen for one silver
const NOTICE := {"every": 10.0, "times": 1.4, "lasts": 9.0, "pays": 5}
const RAVENS := {"every": 4.0, "low": 3.0}
const GARGOYLE := {"every": 3.0, "reach": 5, "dmg": 3.0, "holds": 0.7}          ## dmg = so many times Game.might, as the Angel's
var slain := 0                ## tonight
var notice_in := 0.0
var ravens_in := 0.0
var stone_in := 0.0
var beast: Beast              ## one sees him; null for the bots
func clear(_g: Node3D) -> void: slain = 0; notice_in = 2.0; ravens_in = 1.0; stone_in = 1.0
func step(g: Node3D, dt: float) -> void:
	if Skills.number(g, "notice", 0.0) > 0.0: notice_in -= dt; if notice_in <= 0.0: serve(g)
	if Skills.number(g, "ravens", 0.0) > 0.0: ravens_in -= dt; if ravens_in <= 0.0: peck(g)
	if Skills.number(g, "gargoyle", 0.0) > 0.0: stone_in -= dt; if stone_in <= 0.0: pounce(g)
## The Final Notice: the strongest who has none yet. All towers hit him harder, and he pays when he falls.
func serve(g: Node3D) -> void:
	var f := Deed.strongest(g.foes.filter(func(q: Foe) -> bool: return not q.dead and not q.hidden and not q.woes.has("notice"))); if f == null: return
	notice_in = NOTICE.every; Deed.mark(f, NOTICE.times, NOTICE.lasts); f.woes.notice = true
	if not g.quiet: g.fx.label(f.breast() + Vector3(0, 0.8, 0), "Final notice", Color("d8c4ff"), 34); g.sfx.play("rune", -9, 0.6)
## A Murder of Ravens: the flyer nearest to the castle is pecked down.
func peck(g: Node3D) -> void:
	var o: Foe = null
	for f: Foe in g.foes: if f.air and not f.dead and not f.pulled and (o == null or f.progress() < o.progress()): o = f
	if o == null: return
	ravens_in = RAVENS.every; Deed.pull_down(o, RAVENS.low); if not g.quiet: g.fx.sparks(o.breast(), Color("2c2740"), 14, 2.6, 0.24); g.sfx.play("volley", -14, 1.3)
## The Gate Gargoyle: whoever is nearest to the gate, on foot or in the air.
func pounce(g: Node3D) -> void:
	var o: Foe = null; var home: Vector2i = g.w.land.castle
	for f: Foe in g.foes: if not f.dead and not f.hidden and Hex.dist(f.cell, home) <= GARGOYLE.reach and (o == null or f.progress() < o.progress()): o = f
	if o == null: return
	stone_in = GARGOYLE.every; Deed.hold(o, GARGOYLE.holds); if is_instance_valid(beast): beast.strike(o)
	g.strike(o, GARGOYLE.dmg * g.might(), null, true)
## Does she lead, or stand beside whoever leads?
static func here(g: Node3D) -> bool: return g.commander == "tollkeeper" or Commanders.allies.any(func(a): return a.who == "tollkeeper")
static func fell(g: Node3D, f: Foe) -> void:
	if not here(g): return
	var me: Toll = g.deeds.toll; me.slain += 1; var n := 0
	if Skills.number(g, "fee", 0.0) > 0.0 and me.slain % EVERY == 0: n += int(Skills.number(g, "fee", 0.0))
	if "big" in Data.traits(f.kind) or f.tag == "boss": n += int(Skills.number(g, "grave", 0.0))
	if f.woes.has("notice"): n += NOTICE.pays
	if n > 0: g.give("silver", n, f.breast() + Vector3(0, 0.6, 0))
## What the morning brings her: asked twice, so it only reckons.
static func dawn(g: Node3D) -> Dictionary:
	if not here(g): return {}
	return {"silver": KEEPS + (mini(10, floori(g.res.get("silver", 0) / 10.0)) if Skills.number(g, "interest", 0.0) > 0.0 else 0)}
## Her share in every blow (Deeds.fervor): the open vault, the arrears of tonight.
static func fervor(g: Node3D) -> float:
	return (1.0 + minf(0.3, Skills.number(g, "vault", 0.0) * floori(g.res.get("silver", 0) / 5.0))) * (1.0 + minf(0.25, Skills.number(g, "arrears", 0.0) * g.bled))

# ------------------------------------------------------------------ what one sees
static var _dark := {}
## Blue roofs, flags and banners become the slate violet of her house, as Thane.redden does it for his. Her own castle model needs none of it.
static func darken(n: Node3D, all := false) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var key := [m.mesh, all]
		if not _dark.has(key):
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var a := m.mesh.surface_get_arrays(i); var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
				for j in c.size():
					var q := c[j]; var k := q.get_luminance()
					if q.b > q.r * 1.5 and q.b > q.g * 1.25: c[j] = Color(q.b * 0.42, q.b * 0.36, q.b * 0.60, q.a)
					elif all: c[j] = Color(k * 0.62, k * 0.62, k * 0.70, q.a)
				if c: a[Mesh.ARRAY_COLOR] = c
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(i, m.mesh.surface_get_material(i))
			_dark[key] = out
		m.mesh = _dark[key]
static func is_there(folder: String, n: String) -> bool: return ResourceLoader.exists("res://assets/%s/%s.glb" % [folder, n])
static func castle() -> Node3D:
	if is_there("towers", "castle_tollkeeper"): return Models.make("towers", "castle_tollkeeper")
	var o := Models.make("towers", "castle"); darken(o); return o
static func stage(g: Node3D, d: Deeds) -> void:
	var on := Skills.number(g, "gargoyle", 0.0) > 0.0
	if on and not is_instance_valid(d.toll.beast): d.toll.beast = Beast.new(); d.toll.beast.g = g; g.add_child(d.toll.beast)
	elif not on and is_instance_valid(d.toll.beast): d.toll.beast.queue_free(); d.toll.beast = null
## He crouches at her left side, flies at whom he strikes and comes back.
class Beast extends Node3D:
	var g: Node3D
	var ap: AnimationPlayer
	var tw: Tween
	func _ready() -> void:
		var own := Toll.is_there("units", "gargoyle"); var b := Models.make("units", "gargoyle" if own else "wyvern"); if not own: Toll.darken(b, true); b.scale = Vector3.ONE * 0.6
		add_child(b); ap = Models.anim(b); home(); act("idle")
	func act(n: String, next := "") -> void: if ap and ap.has_animation(n): ap.play(n); if next != "" and ap.has_animation(next): ap.queue(next)
	func perch() -> Vector3: return Alliance.whereabouts(g, "tollkeeper").to_global(Vector3(-0.62, 0.0, -0.10))
	func home() -> void: global_position = perch(); rotation.y = Alliance.whereabouts(g, "tollkeeper").global_rotation.y + deg_to_rad(12)
	func strike(f: Foe) -> void:
		if tw: tw.kill()
		var to := f.position; var a := to - global_position; rotation.y = Hex.yaw(Vector2(a.x, a.z)); act("takeoff", "fly"); tw = create_tween()
		tw.tween_property(self, "global_position", to + Vector3(0, 0.2, 0), 0.32).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(func(): act("strike", "fly"); g.fx.flash(to + Vector3(0, 0.6, 0), Color(0.8, 0.78, 0.95), 1.4, 0.2); g.fx.chips(to + Vector3(0, 0.5, 0), Color("8f8ca6"), 6); g.sfx.play("clank", -9, 0.6)); tw.tween_interval(0.5)
		tw.tween_callback(func(): var b := perch() - global_position; rotation.y = Hex.yaw(Vector2(b.x, b.z))); tw.tween_property(self, "global_position", perch() + Vector3(0, 0.3, 0), 0.6); tw.tween_callback(func(): home(); act("land", "idle"))
