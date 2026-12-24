class_name Life
extends Node3D
## The valley lives: smoke over the workplaces, a few birds by day, fireflies by night. And the castle feels what is done to it: it gives under every blow, smokes when it is badly hurt, and falls when all is lost.
## No script runs every frame. All motion lies in the shaders (smoke, bird, firefly), by the game's own clock, so it stays calm at three times the speed. Every paint is made here, with the scene, and drawn once behind the title (rehearse, called by Warm): a night has nothing left to prepare.
const COLUMNS := 10          ## so many workplaces smoke at most, those nearest to the castle
const PUFFS := 3             ## for each of them
const ROOFS := {"farm": Vector3(0.45, 0.95, 0.42), "lumber_camp": Vector3(0.42, 0.55, 0.62), "mine": Vector3(0.12, 1.25, 0.55)}          ## where it comes out of the model
const HURT := 50.0           ## below this health the castle smokes
const ROLL := 1.7            ## seconds the dust of the fall rolls out from under the walls
const NEAR := 30.0           ## so close the eye comes to see the castle fall. Not closer: from 29 on the PC's picture has soft shade in the corners (game.gd, ssao), and all of that would be prepared in this very moment
const PALE := Color("efeae0")
const DUST := Color("cfc4ae")
var g: Node3D
var stands: Transform3D      ## the castle as it was built
var smoke: MultiMeshInstance3D
var fire: MultiMeshInstance3D          ## the dark smoke over the castle
var cloud: MultiMeshInstance3D         ## the dust it falls in
var birds: MultiMeshInstance3D
var flies: MultiMeshInstance3D
var sites := {}              ## [cell, which workplace] -> since when it smokes (day_clock)
var blow: Tween              ## the castle under a blow, or falling
var veil: Tween              ## its smoke coming or going
var fallen := false

func setup(game: Node3D) -> void:
	g = game; name = "Life"; stands = g.castle.transform; var quad := QuadMesh.new(); quad.size = Vector2(2, 2); var all := AABB(Vector3(-900, -10, -900), Vector3(1800, 60, 1800)); var r := RandomNumberGenerator.new(); r.seed = 7
	smoke = many(quad, paint("smoke"), COLUMNS * PUFFS, all); smoke.multimesh.visible_instance_count = 0
	fire = many(quad, paint("smoke", {"tint": Color("4b4552"), "high": 5.4, "secs": 6.0, "wide": Vector2(0.32, 1.25), "strong": 0.90, "uneven": 0.28, "moonlit": 1.45, "round_": 0.70, "drift": 0.085}), 8, AABB(Vector3(-4, -1, -4), Vector3(8, 9, 8))); fire.position = stands.origin + Vector3(0.9, 2.7, -0.9); fire.visible = false; fire.set_instance_shader_parameter("on", 0.0)
	for i in 8: lay(fire, i, Vector3(r.randf_range(-0.25, 0.25), 0, r.randf_range(-0.25, 0.25)), Color(i / 8.0, -1e6, r.randf_range(0.8, 1.15), r.randf()))
	cloud = many(quad, paint("smoke", {"tint": Color("a28d70"), "high": 0.9, "secs": ROLL, "wide": Vector2(0.75, 1.45), "strong": 0.80, "uneven": 0.12, "moonlit": 0.95, "round_": 0.45, "drift": 0.9, "once": 1.0}), 30, AABB(Vector3(-7, -1, -7), Vector3(14, 6, 14))); cloud.position = stands.origin; cloud.visible = false
	birds = many(gull(), paint("bird"), Deck.look("birds"), AABB(Vector3(-11, 0, -11), Vector3(22, 14, 22))); birds.position = stands.origin
	for i in birds.multimesh.instance_count: lay(birds, i, Vector3.ZERO, Color([0.0, 0.17, 0.21, 0.36, 0.44][i], [0.0, 0.9, -0.8, 1.6, -1.4][i], [8.6, 8.2, 8.9, 7.8, 9.2][i], r.randf()))          # one before, the others behind it to both sides
	flies = many(quad, paint("firefly"), Deck.look("fireflies"), all); flies.multimesh.visible_instance_count = 0
	for c in [PALE, DUST]: g.fx.matte(c)
	var t := Timer.new(); t.wait_time = 0.6; t.autostart = true; t.timeout.connect(look_round); add_child(t)
## Seen from above: a slim body, two bent wings.
static func gull() -> Mesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for x in [-1.0, 1.0]:
		var root := Vector3(0, 0, 0.11); var back := Vector3(0, 0, -0.09); var bend := Vector3(0.30 * x, 0, 0.16); var under := Vector3(0.30 * x, 0, 0.0); var tip := Vector3(0.72 * x, 0, -0.14)
		for p in [root, bend, under, root, under, back, bend, tip, under, Vector3(0, 0, 0.27), Vector3(0.05 * x, 0, 0.08), back, back, Vector3(0.07 * x, 0, -0.27), Vector3(0, 0, -0.23)]: st.add_vertex(p)
	return st.commit()
static func paint(n: String, what := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n); for k: String in what: m.set_shader_parameter(k, what[k])
	return m
func many(mesh: Mesh, m: Material, n: int, box: AABB) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh; mm.instance_count = n
	var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.material_override = m; o.custom_aabb = box; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(o); return o
static func lay(o: MultiMeshInstance3D, i: int, at: Vector3, four: Color) -> void: o.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, at)); o.multimesh.set_instance_custom_data(i, four)
## Behind the title: each paint is drawn once with the settings this machine really draws with, all but its size. What a new game does not show yet (no workplace stands, the castle is whole, it is no night) would otherwise be prepared in the middle of a fight.
func rehearse(p: Vector3) -> void:
	for o: MultiMeshInstance3D in [smoke, fire, cloud, birds, flies]:
		var n := many(o.multimesh.mesh, o.material_override, 1, AABB(Vector3.ONE * -2, Vector3.ONE * 4)); n.position = p; lay(n, 0, Vector3.ZERO, Color(0.3, 1.0, 1.0, 0.5)); n.set_instance_shader_parameter("on", 0.0); var t := n.create_tween(); t.tween_interval(0.5); t.tween_callback(n.queue_free)

# ------------------------------------------------------------------ the valley
## Twice a second or so: does a new workplace stand, is one gone, is night falling? at_once: smoke that has long been there (a day that is taken up again).
func look_round(at_once := false) -> void:
	var l := []; for v: Vector2i in g.works: var x: Dictionary = g.works[v]; if ROOFS.has(x.id) and x.node.visible: l.append([x.node.position.distance_squared_to(stands.origin), v])
	l.sort(); var now := {}; for q in l.slice(0, COLUMNS): var k := [q[1], g.works[q[1]].id]; now[k] = sites.get(k, -1e6 if at_once else g.light.clock)
	if now.hash() != sites.hash(): sites = now; draw_smoke()
	if g.state in [g.DUSK, g.NIGHT] and lit != g.day: lit = g.day; swarm()
func draw_smoke() -> void:
	var i := 0
	for k in sites:
		var n: Node3D = g.works[k[0]].node; var at := n.position + Basis(Vector3.UP, n.rotation.y) * (ROOFS[k[1]] as Vector3); var dice := absf(sin(k[0].x * 12.9 + k[0].y * 78.2))
		for j in PUFFS: lay(smoke, i, at, Color(fposmod(j / float(PUFFS) + dice, 1.0), sites[k], 0.85 + 0.3 * fposmod(dice * (j + 3) * 7.0, 1.0), fposmod(dice * (j + 1) * 13.0, 1.0))); i += 1
	smoke.multimesh.visible_instance_count = i
var lit := -1                ## the night the fireflies have found their places for: at dusk, when all that the day built stands
## Three by three over woods and banks, mostly not far from the castle; never over a road or a building, where a fight has to be read.
func swarm() -> void:
	var l := []; var w: World = g.w; var home := Vector2(stands.origin.x, stands.origin.z); var r := RandomNumberGenerator.new(); r.seed = 11 + g.day
	for v: Vector2i in w.h:
		if (v.x * 7 + v.y * 13) % 3 or w.occ.has(v) or g.board.on_road(v): continue
		var wood: bool = w.feat.get(v, "") == "forest"; if not wood and (w.feat.has(v) or w.h[v] < 0 or w.h[v] > 1 or range(6).all(func(d): return w.h.get(Hex.next(v, d), 0) >= 0)): continue
		l.append([Hex.centre(v).distance_to(home) * r.randf_range(0.5, 1.5), v, wood])
	l.sort(); var spots := []; var most: int = flies.multimesh.instance_count
	for q in l:
		if spots.size() * 3 >= most: break
		if spots.all(func(s): return Hex.dist(s[0], q[1]) > 3): spots.append([q[1], q[2]])
	var i := 0
	for s in spots: for j in 3:
		var a := r.randf() * TAU; lay(flies, i, g.board.over(s[0]) + Vector3(cos(a) * r.randf_range(0.2, 1.2), r.randf_range(1.3, 2.1) if s[1] else r.randf_range(0.45, 1.0), sin(a) * r.randf_range(0.2, 1.2)), Color(r.randf(), r.randf_range(2.0, 4.0), r.randf(), r.randf())); i += 1
	flies.multimesh.visible_instance_count = i

# ------------------------------------------------------------------ the castle
## Upright and whole again, and it smokes only if it is still badly hurt: a new valley, one that is taken up again, the same day once more, and every morning.
func fresh() -> void:
	if blow: blow.kill()
	if fallen: g.want_zoom = eye
	cloud.hide()
	fallen = false; g.castle.transform = stands; smoulder(g.hp < HURT); lit = -1; look_round(true)
func smoulder(on: bool) -> void:
	if on == (fire.get_meta("on", false) as bool): return
	fire.set_meta("on", on); fire.visible = true; if veil: veil.kill()
	var from: float = fire.get_instance_shader_parameter("on"); veil = create_tween(); veil.tween_method(func(x: float): fire.set_instance_shader_parameter("on", x), from, float(on), 0.6); if not on: veil.tween_callback(fire.hide)
## Somebody has struck at the gate. However many do so at once, the walls start each time from where they stand, or they would stay bent.
var struck_at := 0
func struck() -> void:
	if fallen: return
	if blow: blow.kill()
	var c: Node3D = g.castle; c.transform = stands; blow = create_tween(); blow.tween_property(c, "scale", Vector3(1.03, 0.95, 1.03), 0.08).set_ease(Tween.EASE_OUT); blow.tween_property(c, "scale", Vector3.ONE, 0.17).set_trans(Tween.TRANS_SINE); smoulder(g.hp < HURT)
	if Time.get_ticks_msec() - struck_at < 90: return          # ten blows in one moment throw up one cloud
	struck_at = Time.get_ticks_msec(); var way := Hex.centre(g.w.land.door) - Hex.centre(g.w.land.castle); var at := stands.origin + Vector3(way.x, 0, way.y) * 1.4; g.fx.chips(at + Vector3(0, 0.9, 0), PALE, 8); g.fx.dust(at + Vector3(0, 0.2, 0), 7, 0.36, DUST)
## All is lost: the eye flies home and comes close, three blows tear at the walls, and the castle sinks and leans over in its own dust. It takes the second the end card waits.
func fall() -> void:
	if blow: blow.kill()
	fallen = true; var c: Node3D = g.castle; c.transform = stands; var p := stands.origin; var turn := Basis(Vector3.UP, g.yaw); var right := turn * Vector3(2.5, 0, 0.6); var near := turn * Vector3(0, 0, 1.6)
	eye = g.want_zoom; g.fly_to(p + turn * Vector3(0, 0, -1.5)); g.want_zoom = minf(g.want_zoom, NEAR); smoulder(true); billow(); tear(p + near + Vector3(0, 2.6, 0), 2.6, "boom", -3.0); blow = create_tween().set_parallel()
	blow.tween_method(func(k: float): c.transform = Transform3D(Basis(turn * Vector3(0, 0, 1), -deg_to_rad(8.0) * k) * stands.basis, p - Vector3(0, 1.2 * k, 0)), 0.0, 1.0, 1.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	blow.tween_callback(tear.bind(p + right + Vector3(0, 1.0, 0), 1.7, "crumble", -3.0)).set_delay(0.3); blow.tween_callback(tear.bind(p - right + near + Vector3(0, 1.0, 0), 1.7, "crumble", -4.0)).set_delay(0.6)
var eye := 0.0               ## how far away the player was before it: he is again when the day begins once more
## Low dust that rolls out from under the walls on all sides, a third of it with each blow, and lies down again by itself.
func billow() -> void:
	var n := cloud.multimesh.instance_count; cloud.show()
	for i in n:
		var a := i * TAU * 0.382; var out := 2.0 + 0.8 * fposmod(i * 0.755, 1.0); var from: float = g.light.clock + 0.02 + 0.3 * (i % 3); var x := from / ROLL; var began := ceilf(x)          # smoke.gdshader makes the way it drifts out of the number of its round: chosen here so that it rolls outwards
		lay(cloud, i, Vector3(sin(a) * out, 0.35, cos(a) * out), Color(began - x, from - 0.01, 0.8 + 0.35 * fposmod(i * 0.618, 1.0), fposmod(a - began * 2.4, TAU) / 40.0))
func tear(at: Vector3, r: float, sound: String, db: float) -> void:
	g.fx.boom(at, r); g.fx.chips(at + Vector3(0, 0.4, 0), PALE, 12); g.sfx.play(sound, db); g.fx.shake = maxf(g.fx.shake, 0.3)
