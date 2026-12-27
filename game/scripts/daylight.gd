class_name Daylight
extends Node3D
## Everything about light. By day the SUN wanders from the left over to the notch at the end of the valley: every order the player gives sinks it a little (pass_day), and the last
## order is given in the light of the picture. At the horn its last sliver sinks, the full MOON rises in the same notch. set_night(n) runs that change (0 = day, 1 = full night).
## All light follows one number, `hour`: 0 = morning, EVE = the picture, 0.5 = the last sliver, 1 = full night. It also paints the sky, lays the haze and drives the lamps.
## Other shaders can read: sun_dir (toward the lamp that is up), sun_color, moon_amount (0..1 moonlight), night_amount (the hour), mist_color, mist_light, day_clock (seconds).
const LOW := 27.0             ## the picture's camera, also the title's and nightfall's: this many degrees up,
const UP := 4.6               ## looking this far above the valley floor
const WIDE := 40.0
const STAND := Valley.STAND      ## what it looks at then, and from how far
const PLAY := 24.6            ## how far away the game is played,
const FLY := 32.0             ## how near a flight brings somebody who has drawn back himself; who is nearer stays there,
const HORN := 28.0            ## and how near the eye goes when the horn has sounded
const REAL := 8               ## real lamps at a time
const EVE := 0.42             ## the hour of the picture
const MOON_FROM := 0.57
const DIP := 12.5             ## the horizon is drawn this many degrees low: the valley stands high above the mist (the same number as in sky.gdshader)
## hour, light, strength | shade from above, from the side, from below, strength | mist, sky, high sky, ridges, clouds | exposure, contrast, saturation, glow
const DUSK := [
	[0.00, "ffd088", 2.50, "7a9cde", "6a84bc", "6c645c", 0.28, "8fbce4", "8fc4f0", "3f7ccc", "6f90ba", "fff6e6", 1.00, 1.07, 1.10, 0.45],
	[0.20, "ffc974", 2.55, "7690d8", "6a7cba", "72625c", 0.28, "bfb2b0", "a4c2e0", "3f7ccc", "7484b8", "fff2dc", 1.00, 1.05, 1.08, 0.50],
	[0.32, "ffb964", 2.45, "7688dc", "7a74c0", "66566a", 0.38, "d6a07c", "f4c294", "a89cc8", "80709c", "f8c49c", 1.00, 1.05, 1.10, 0.55],
	[0.42, "ffb060", 2.35, "6a7cd0", "7c76b0", "5c5064", 0.37, "cc868c", "eea8a0", "f0b2b0", "8a628e", "dc7f92", 1.00, 1.05, 1.09, 0.60],
	[0.50, "ff9a68", 1.40, "6e7ccc", "7a70b4", "584c68", 0.42, "9c6684", "cc7878", "54529c", "71528a", "e88a90", 1.00, 1.05, 1.00, 0.65],
	[0.57, "ff6040", 0.00, "5270c4", "5a68ac", "3e4a70", 0.48, "66689c", "6a5c9c", "2a3278", "3c3a72", "9a78a8", 1.00, 1.05, 1.08, 0.60],
	[0.72, "a4c4ff", 1.1, "3c6aa4", "3a5a88", "2c4260", 0.45, "2a4170", "294379", "0f1f4a", "223a66", "4e68a0", 1.00, 1.05, 1.08, 0.60],
	[1.00, "a0ccff", 1.05, "2a6690", "285474", "26465a", 0.36, "12244a", "17315f", "081737", "12264a", "344c7c", 1.00, 1.05, 1.06, 0.70]]
## the same hours seen in the morning: rose and gold instead of red
const DAWN := {0.32: ["ffc480", 2.0, "8ca8e8", "a498c4", "8a7460", 0.46, "e0b094", "f4c8a0", "8296d4", "9890ba", "ffe4cc"], 0.20: ["ffd08c", 1.8, "8cb0ee", "a8a4c8", "8c7c60", 0.46, "ccb8b0", "b4c8e0", "4a86d0", "9498bc", "fff0dc"], 0.42: ["ffb878", 2.2, "8c9cde", "a08cb8", "806458", 0.46, "f4c49c", "f7c2a0", "a08cc0", "9a80a8", "ffd2b8"], 0.50: ["ff9070", 1.3, "7886d0", "a884ac", "6c5a68", 0.48, "d69aa4", "d6869c", "5e68b0", "745f98", "f0a8b0"]}
## hour, across (0 = in the notch), up. The disc in the sky, and the lamp that lights the land: it always stands higher, so the shadows stay short enough to play in.
const SUN_WAY := [[0.0, -58.0, 46.0], [0.20, -36.0, 26.0], [0.42, 0.0, 2.8], [0.50, 0.0, -0.6], [0.57, 0.0, -5.0]]
const SUN_LAMP := [[0.0, -52.0, 36.0], [0.20, -34.0, 30.0], [0.42, 8.0, 22.0], [0.50, 6.0, 14.0], [0.57, 5.0, 11.0]]
const MOON_WAY := [[0.50, 0.0, -8.0], [0.58, 0.0, -2.0], [0.74, 0.0, 3.4], [1.0, 0.0, 5.6]]          # its foot stays behind the ridge: a great disc far away, the first thing one sees when one looks up
const MOON_LAMP := [[0.57, 4.0, 18.0], [0.74, 12.0, 30.0], [1.0, 22.0, 44.0]]
## what shines beside a workplace of its own: colour, power, reach, height. For a tower: "lamp" in its row (Data.TOWERS). All others have torches (torches.gd)
const HEARTHS := {"mana_well": ["3a8cff", 0.35, 2.8, 0.9]}

var g: Node3D
var sky := ShaderMaterial.new()
var n := 0.0
var hour := 0.0
var day_part := 0.0           ## how much of the day is spent, 0..1; it glides after
var day_want := 0.0           ## what the game says (pass_day)
var morning := false          ## coming from night to day
var turning := false          ## a real change was called (not a picture), and
var under_way := false        ## its light has begun to move
var notch := Vector2(33.0, -4.0)      ## the gap at the end of the valley (x, z): sun and moon stand in it. Valley.NOTCH says so if it is there
var tilt := 0.0               ## 0 = looking down at the board, 1 = looking out to the horizon
var vista := 1.0              ## the title's look over the land
var keep := 1.0               ## falls to 0 when the player takes the camera during the change
var from := []
var clock := 0.0
var clouds: Array[Decal] = []
var torches: Torches
var hall: Glow.Spot
var glint := MultiMeshInstance3D.new()
var haze := MeshInstance3D.new()       ## the air between us and the ridges: one sheet over the whole picture (haze.gdshader)
var disc := [Vector2.ZERO, Vector2.ZERO]      ## where sun and moon are drawn (across from the notch, up)
var lift := 0.0
var glow := Glow.new()          ## the light of lanterns, windows and fires on the land
var fog := 0.0                ## 1 = tonight there is fog (Run.weather)
var still := false            ## taking pictures: nothing drifts, nothing eases

func setup(game: Node3D) -> void:
	g = game; still = Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--shot=") and not a.contains("hitch"))
	var sun: DirectionalLight3D = g.sun; var env: Environment = g.env
	sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_max_distance = 96; sun.directional_shadow_split_1 = 0.45; sun.directional_shadow_blend_splits = false; sun.directional_shadow_fade_start = 0.92; sun.shadow_bias = 0.05; sun.shadow_normal_bias = 1.4; sun.light_angular_distance = 0.0; sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child(sun)
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var sk := Sky.new(); sky.shader = load("res://shaders/sky.gdshader"); sk.sky_material = sky; sk.radiance_size = Sky.RADIANCE_SIZE_32; sk.process_mode = Sky.PROCESS_MODE_QUALITY
	env.background_mode = Environment.BG_SKY; env.sky = sk; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_white = 2.6
	env.ssao_enabled = true; env.ssao_radius = 0.9; env.ssao_intensity = 1.8; env.ssao_power = 1.4
	env.glow_enabled = true; env.glow_bloom = 0.0; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; env.set_glow_level(1, 0.6); env.set_glow_level(2, 1.0); env.set_glow_level(4, 0.6)
	env.adjustment_enabled = true
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/glint.gdshader"); m.render_priority = 2; glint.material_override = m; glint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(glint); find_water()
	var q := QuadMesh.new(); q.size = Vector2(2, 2); haze.mesh = q; var hm := ShaderMaterial.new(); hm.shader = load("res://shaders/haze.gdshader"); hm.render_priority = -8; haze.material_override = hm; haze.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; haze.custom_aabb = AABB(Vector3(-500, -500, -500), Vector3(1000, 1000, 1000)); add_child(haze)
	notch = g.w.land.notch; sky.set_shader_parameter("front", 0.0)
	if g.quiet: return
	add_child(glow); glow.setup(self); torches = Torches.new(); add_child(torches); torches.setup(g); add_child(Shine.new(self))          # both of them in the river, and the phase of the moon (shine.gd, moon.gd)
	var t := cloud_picture()
	for i in 2: var d := Decal.new(); d.texture_albedo = t; d.size = Vector3(46, 24, 34); d.modulate = Color(0.05, 0.08, 0.20); d.upper_fade = 0.01; d.lower_fade = 0.01; d.rotation.y = 0.5 + i * 2.6; add_child(d); clouds.append(d)
	drift(0.0)
## The glitter lies on the board's own water hexagons, so it follows every change of the land.
func find_water() -> void:
	var w: MultiMeshInstance3D = g.board.layers.get("water") if "layers" in g.board else null
	if not w and "water_mi" in g.board: w = g.board.water_mi
	if w: glint.multimesh = w.multimesh; g.board.land.know(glint.material_override)      # it fades over shallows and beside stepping stones
## A few soft round clouds, seen from below.
static func cloud_picture() -> ImageTexture:
	var im := Image.create(96, 96, true, Image.FORMAT_RGBA8); var puffs := [[0.36, 0.42, 0.20], [0.52, 0.36, 0.17], [0.62, 0.50, 0.22], [0.46, 0.60, 0.15], [0.26, 0.55, 0.11], [0.76, 0.62, 0.10]]
	for y in 96:
		for x in 96:
			var s := 0.0
			for q in puffs: s += exp(-pow(Vector2(x / 96.0 - q[0], (y / 96.0 - q[1]) * 1.15).length() / q[2], 2.0) * 1.7)
			im.set_pixel(x, y, Color(1, 1, 1, smoothstep(0.35, 0.95, s)))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)

## ------------------------------------------------------------------ the change
## The game says how much of the day is spent (0 = morning, 1 = one order left: the picture). The sun glides there.
func pass_day(part: float) -> void:
	day_want = clampf(part, 0, 1)
	if still or vista > 0.0:
		day_part = day_want
		if not turning: tend_hearths(); set_night(n)
## Called at the horn and at dawn: from here to the end of set_night's run the camera lifts its head to the notch and comes back.
func turn(to_day: bool) -> void:
	morning = to_day; turning = true; under_way = false; keep = 1.0; from = [g.want, g.want_zoom, g.want_yaw, g.want_lean]; tend_hearths()
	if to_day: day_part = 0.0; day_want = 0.0
static func along(way: Array, x: float) -> Vector2:
	for i in way.size():
		if x <= way[i][0]:
			if i == 0: return Vector2(way[0][1], way[0][2])
			var a: Array = way[i - 1]; var b: Array = way[i]; return Vector2(a[1], a[2]).lerp(Vector2(b[1], b[2]), (x - a[0]) / (b[0] - a[0]))
	return Vector2(way[-1][1], way[-1][2])
static func toward(at: Vector2) -> Vector3:
	var a := deg_to_rad(at.x); var e := deg_to_rad(at.y); return Vector3(sin(a) * cos(e), sin(e), -cos(a) * cos(e))
static func lin(c: Color, e := 1.0) -> Vector3: var l := c.srgb_to_linear(); return Vector3(l.r, l.g, l.b) * e
func row(i: int, k: int) -> Variant:
	if morning and k > 0 and k < 12 and DAWN.has(DUSK[i][0]): return DAWN[DUSK[i][0]][k - 1]
	return DUSK[i][k]
func set_night(x: float) -> void:
	n = x; var h0 := EVE * lerpf(day_part, 1.0, smoothstep(0.0, 1.0, vista)); hour = lerpf(h0, 0.53, x / 0.42) if x < 0.42 else lerpf(0.53, 1.0, (x - 0.42) / 0.58); var r := hour      # the title shows the picture itself
	var i := 1
	while i < DUSK.size() - 1 and r > DUSK[i][0]: i += 1
	var f := clampf((r - DUSK[i - 1][0]) / (DUSK[i][0] - DUSK[i - 1][0]), 0, 1)
	var c := func(k: int) -> Color: return Color(row(i - 1, k)).lerp(Color(row(i, k)), f)
	var v := func(k: int) -> float: return lerpf(row(i - 1, k), row(i, k), f)
	var sun: DirectionalLight3D = g.sun; var env: Environment = g.env; var night := r >= MOON_FROM
	var low := smoothstep(0.12, EVE, r) * smoothstep(MOON_FROM, 0.50, r)          # 1 = the sun stands in the notch
	disc = [along(SUN_WAY, r), along(MOON_WAY, r)]; var dir := stand(along(MOON_LAMP if night else SUN_LAMP, r))
	sun.light_color = c.call(1); sun.light_energy = v.call(2); sun.visible = sun.light_energy > 0.01
	sun.shadow_blur = lerpf(1.5, 1.2, float(night)); sun.shadow_bias = lerpf(0.05, 0.10, low); sun.shadow_normal_bias = lerpf(1.4, 3.0, low); sun.light_specular = lerpf(0.6, 0.02, float(night))
	# shade: violet-blue from the sky, a little of the ground's own colour from below
	var e: float = v.call(6); var key := lin(c.call(1), v.call(2) * lerpf(0.10, 0.05, low))
	for k in [["amb_top", 3], ["amb_side", 4], ["amb_low", 5]]: sky.set_shader_parameter(k[0], lin(c.call(k[1]), e * 2.0))
	sky.set_shader_parameter("amb_key", key); sky.set_shader_parameter("key_dir", dir)
	env.tonemap_exposure = v.call(12); env.adjustment_contrast = v.call(13); env.adjustment_saturation = v.call(14); env.glow_intensity = v.call(15)
	# the sky, and the air before it
	for k in [["sky_mid", 8], ["sky_top", 9], ["ridge", 10], ["cloud", 11]]: sky.set_shader_parameter(k[0], lin(c.call(k[1])))
	var tint := lin(Color("ffe2a8").lerp(Color("ffb050"), smoothstep(0.1, EVE, r)).lerp(Color("ff8450"), smoothstep(EVE, 0.52, r)))
	sky.set_shader_parameter("sun_tint", tint); sky.set_shader_parameter("low", low); sky.set_shader_parameter("sun_size", lerpf(2.8, 3.0, low)); sky.set_shader_parameter("sun_on", smoothstep(0.60, 0.50, r))
	sky.set_shader_parameter("moon_on", smoothstep(0.48, 0.60, r)); sky.set_shader_parameter("stars", smoothstep(0.55, 0.85, r))
	var hm := haze.material_override as ShaderMaterial; var full := smoothstep(0.56, 0.8, r)
	hm.set_shader_parameter("far_tint", lin(c.call(7)).lerp(lin(Color("c67e80")), low * 0.9)); hm.set_shader_parameter("glow_tint", (tint * Vector3(1.02, 0.70, 0.74)).lerp(Vector3(0.30, 0.44, 0.78), smoothstep(0.52, 0.62, r))); hm.set_shader_parameter("veil_tint", (tint * Vector3(1.12, 0.77, 0.81)).lerp(Vector3(0.78, 0.31, 0.22), low).lerp(Vector3(0.33, 0.48, 0.86), smoothstep(0.52, 0.62, r)))
	hm.set_shader_parameter("thick", lerpf(lerpf(0.0034, 0.0085, low), 0.0060, full)); hm.set_shader_parameter("begin", lerpf(30.0, 52.0, low)); hm.set_shader_parameter("eve", low); hm.set_shader_parameter("moon", smoothstep(0.52, 0.72, r)); hm.set_shader_parameter("depths", smoothstep(0.55, 0.45, r)); hm.set_shader_parameter("bloom", lerpf(low * 0.30, 0.12, full))
	stand_discs()
	var fc: Color = (c.call(7) as Color).lerp(Color("9fb4c8"), 0.55 * (1.0 - full)); fc.a = fog; RenderingServer.global_shader_parameter_set("air_fog", fc); var fa: Color = (c.call(7) as Color).lerp(Color("c67e80"), low * 0.9); fa.a = lerpf(lerpf(0.0034, 0.0085, low), 0.0060, full); RenderingServer.global_shader_parameter_set("air_far", fa)
	var R := RenderingServer; R.global_shader_parameter_set("mist_color", c.call(7)); R.global_shader_parameter_set("mist_light", 1.0)
	var k: float = sun.light_energy; R.global_shader_parameter_set("sun_color", Color(sun.light_color.r * k, sun.light_color.g * k, sun.light_color.b * k)); R.global_shader_parameter_set("moon_amount", smoothstep(0.50, 0.62, r)); R.global_shader_parameter_set("night_amount", r)
	var gm := glint.material_override as ShaderMaterial; gm.set_shader_parameter("power", lerpf(0.30, 0.75, low) * smoothstep(0.0, 0.25, absf(r - MOON_FROM))); gm.set_shader_parameter("low", low); gm.set_shader_parameter("sky_shine", lin(c.call(8)))
	Models.set_night(r, low); lamps(1.0)
	# the camera lifts its head while the light turns
	lift = smoothstep(0.0, 0.27, x) * smoothstep(1.0, 0.74, x) if turning else 0.0
	if turning and x > 0.02 and x < 0.98: under_way = true
	if under_way and (x <= 0.0 or x >= 1.0): under_way = false; turning = false; morning = false
	tilt = maxf(lift * keep, smoothstep(0.0, 1.0, vista))
## Sun and moon belong into the notch, wherever the camera stands: they hang far behind it, on the line from the eye through a point deep beyond the land.
func stand_discs() -> void:
	if not g.cam.is_inside_tree(): return
	var eye: Vector3 = g.cam.global_position; var near: float = 1.0 - g.podium.out if is_instance_valid(g.podium) else 0.0; var now := [eye, disc[0], disc[1], hour, notch, g.w.land.stand, near]; if now == stood: return
	stood = now; var s: Vector4 = g.w.land.stand; var home := Vector2(s.x, s.z + s.w * cos(deg_to_rad(LOW))); var far := notch + (notch - home) * 1.6; var way := rad_to_deg(atan2(far.x - eye.x, eye.z - far.y)); if near > 0.0: way = lerpf(way, g.podium.sun_way(eye), near)          # the title looks from another side: there it stands between the kings, a little higher
	var hm := haze.material_override as ShaderMaterial; RenderingServer.global_shader_parameter_set("sky_sun", disc[0] + Vector2(way, 3.4 * near)); RenderingServer.global_shader_parameter_set("sky_moon", disc[1] + Vector2(way, 0))          # never through the sky's own values: each change of those paints its whole cube again
	var d: Vector2 = disc[0] if hour < 0.55 else disc[1]; hm.set_shader_parameter("sun_at", toward(Vector2(d.x + way, d.y - DIP)))
	(glint.material_override as ShaderMaterial).set_shader_parameter("shine_at", toward(Vector2(d.x + way, maxf(d.y, 0.0) + 5.0)))
var stood := []          ## for which eye and hour they stand now
## Turns the one lamp of the world.
func stand(at: Vector2) -> Vector3:
	var s: Vector4 = g.w.land.stand; var dir := toward(at + Vector2(rad_to_deg(atan2(notch.x - s.x, s.z + s.w * cos(deg_to_rad(LOW)) - notch.y)), 0)); g.sun.look_at_from_position(Vector3.ZERO, -dir); RenderingServer.global_shader_parameter_set("sun_dir", dir); return dir
## The camera wants to be in its place now: end the title's look over the land.
func settle() -> void:
	if vista == 0.0 or g.state == g.TITLE: return
	vista = 0.0; set_night(n)

## ------------------------------------------------------------------ lamps
func lamp(at: Vector3, c: Color, power: float, r: float, owner_: Node3D = null) -> OmniLight3D:
	var l := OmniLight3D.new(); l.light_color = c; l.omni_range = r; l.omni_attenuation = 1.3; l.light_specular = 0.3; l.light_cull_mask = 0xFFFFF & ~2; l.set_meta("p", power); l.set_meta("o", owner_ if owner_ else self); l.visible = false
	add_child(l); l.position = at; g.glow_lights.append(l); if g.quiet: return l
	var s := Glow.spot(at, c, r * 1.35, clampf(power * 0.6, 0.3, 1.5), l); s.shy = false; l.set_meta("spot", s); return l
## A wide warm pool before the castle; every building has its own from its torches.
func tend_hearths() -> void:
	if g.quiet: return
	var home: Vector3 = g.w.pos(g.w.land.castle) if "castle" in g.w.land else Vector3.ZERO
	if not hall: hall = Glow.spot(home, Color("ffb35e"), 8.0, 0.55); hall.from = 0.24
	hall.at = home + Vector3(0, 1.6, 1.2)
## They come on one after another, the castle's own first, each with a small flare.
func lamps(_dt: float) -> void:
	var home: Vector3 = g.w.pos(g.w.land.castle); var near := {}
	if g.glow_lights.size() > REAL: var by: Array = g.glow_lights.duplicate(); var eye: Vector3 = g.look if "look" in g else home; by.sort_custom(func(a, b): return a.position.distance_squared_to(eye) < b.position.distance_squared_to(eye)); for l in by.slice(0, REAL): near[l] = true
	for l: OmniLight3D in g.glow_lights:
		var o: Node3D = l.get_meta("o"); var at := 0.24 + 0.12 * clampf(l.position.distance_to(home) / 40.0, 0, 1) + 0.03 * sin(l.position.x * 9.0)
		var on := smoothstep(at, at + 0.06, hour) if l.get_meta("on", true) and (o == null or not is_instance_valid(o) or o.visible) else 0.0
		var s: Glow.Spot = l.get_meta("spot") if l.has_meta("spot") else null; if s: s.on = on > 0.0; s.at = l.position; s.from = at
		l.visible = on > 0.0 and (near.is_empty() or near.has(l))          # real lamps only where the player looks; the pool on the ground (Glow) is everywhere
		if l.visible: l.light_energy = l.get_meta("p") * lerpf(l.get_meta("eve", 0.30 if l.light_color.b > l.light_color.r else 0.75), 1.0, smoothstep(0.46, 0.64, hour)) * on * (1.0 + 0.4 * smoothstep(at + 0.2, at + 0.06, hour) * smoothstep(0.44, 0.52, hour)) * (1.0 + 0.05 * sin(clock * 7.0 + l.position.x * 5.0) + 0.04 * sin(clock * 12.7 + l.position.z * 3.0))

## ------------------------------------------------------------------ every frame
func drift(dt: float) -> void:
	clock += dt; RenderingServer.global_shader_parameter_set("day_clock", clock)
	for i in clouds.size():
		var t := fposmod(clock / 150.0 + 0.36 + i * 0.5, 1.0); clouds[i].position = Vector3(lerpf(-32, 56, t), 6, 6.0 + i * 7.0 + 3.0 * sin(t * 5.0)); clouds[i].albedo_mix = 0.34 * smoothstep(0.0, 0.12, t) * smoothstep(1.0, 0.88, t) * lerpf(1.0, 0.0, smoothstep(0.1, 0.4, hour)) + 0.2 * smoothstep(0.9, 1.0, n)
var poll := 0.0
func _process(dt: float) -> void:
	if g.quiet: return
	var real := minf(dt / maxf(Engine.time_scale, 0.001), 0.1)
	if not still: drift(real)
	glow.paint(g.cam.global_position, g.look if "look" in g else Vector3.ZERO, dt)
	if not glint.multimesh: find_water()
	if vista > 0.0 and g.state != g.TITLE:
		if still: settle()
		else: vista = maxf(0.0, vista - real / (1.3 if g.tool == "" else 0.3)); set_night(n)
	if turning and keep > 0.0 and from and (absf(g.want_zoom - from[1]) > 0.5 or absf(g.want_yaw - from[2]) > 0.05 or absf(g.want_lean - from[3]) > 1.0 or (g.want - from[0]).length() > 0.6): keep = maxf(0.0, keep - real * 3.0); tilt = lift * keep
	if not turning and vista == 0.0 and day_part != day_want: day_part = move_toward(lerpf(day_part, day_want, 1.0 - exp(-real * 1.6)), day_want, real * 0.02); set_night(n)
	else: stand_discs()
	if hour > 0.15:
		poll -= real
		if poll < 0.0: poll = 0.6; tend_hearths()
		if not turning: lamps(real)
