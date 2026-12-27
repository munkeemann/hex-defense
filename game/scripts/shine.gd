class_name Shine
extends MeshInstance3D
## SUN AND MOON WHERE ONE SEES THEM WHILE PLAYING: in the water. The view looks down and no sky is in the picture, but the river mirrors it: by night the moon with its phase, broken by the waves, by day a warm path of sparks that wanders with the hour.
## One flat sheet on the water where it mirrors the light into the eye (shine.gdshader); the banks hide it, on land there is nothing. It follows the eye as a real reflection does, and then glides over to where the river is wide: nobody can see from here how high the moon stands.
## It also tells the sky tonight's phase. Only something to look at. Daylight makes it, once.
const REACH := Vector2(17.0, 20.0)    ## so many degrees sideways and up or down it may go to find wide water
const WIDE := 3.1                     ## the moon in the water: half as wide, in degrees
const STAY := 3.0                     ## how much better another place must be before it goes there (squared steps): it does not hop about
var l: Daylight
var g: Node3D
var paint := ShaderMaterial.new()
var at := Vector2(INF, 0.0)           ## where the light seems to stand: degrees across from north, degrees up
var to := Vector2.ZERO
var on := 0.0                         ## 0 = there is no wide water to be seen, 1 = there it lies
var hush := 1.0                       ## it steps back while somebody swims through it
var turn := -1.0                      ## the moon that is drawn, and
var of_day := -1                      ## (the day, state and run it was last reckoned for)
var of_state := -1
var of_run: RefCounted
var due := 0.0
var wide_ := {}                       ## hexagon -> how much open deep water lies round it
var drawn := 0
var fresh := 0                        ## so many hexagons may still be looked at in this frame

func _init(light: Daylight) -> void:
	l = light; g = l.g; name = "Shine"; var q := PlaneMesh.new(); q.size = Vector2.ONE; mesh = q; paint.shader = load("res://shaders/shine.gdshader"); paint.render_priority = -1; material_override = paint          # over the water, under its foam, its wakes, all marks and all who swim
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-0.5, -0.1, -0.5), Vector3(1, 0.2, 1))
func _ready() -> void: g.board.land.know(paint); visible = false
## A speck of it for the title (Warm).
func rehearse() -> MeshInstance3D: var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = paint; m.scale = Vector3.ONE * 0.002; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return m
## In the light of dawn it is still the moon of the night: a new one comes while none can be seen.
func phase() -> void:
	if g.day == of_day and g.state == of_state and g.run == of_run and Moon.told < 0.0: return
	var t := Moon.tonight(g); if t == turn: of_day = g.day; of_state = g.state; of_run = g.run
	if t == turn or (turn >= 0.0 and l.hour > 0.49 and g.state != g.TITLE and Moon.told < 0.0): return
	turn = t; var f := Moon.from(t); var k := Moon.lit(t); l.sky.set_shader_parameter("moon_from", f); l.sky.set_shader_parameter("moon_shine", lerpf(0.42, 1.0, sqrt(k))); paint.set_shader_parameter("moon_from", f); paint.set_shader_parameter("lit", lerpf(0.55, 1.0, k))
## Where the light would stand if the river lay just right: north, as high as the upper half of the picture looks down. By day the sun begins on the left and high, and sinks to the middle.
func rest(down: float, h: float) -> Vector2:
	var north := rad_to_deg(atan2(l.notch.x - g.cam.global_position.x, g.cam.global_position.z - l.notch.y)); var real := Vector2(north, maxf(l.disc[0 if h < 0.55 else 1].y, 0.0) + 5.0)          # as the glitter of the picture's view has it (Daylight.stand_discs)
	var play := Vector2(north + lerpf(-19.0, 0.0, smoothstep(0.0, Daylight.EVE, h)), down + lerpf(1.0, -9.0, smoothstep(0.0, Daylight.EVE, h))) if h < 0.55 else Vector2(north + 5.0, down - 5.0)
	return play.lerp(real, smoothstep(0.35, 1.0, l.tilt))
func open_water(v: Vector2i) -> int:
	if wide_.has(v): return wide_[v]
	if fresh <= 0: return -1
	var n := 0; if Swim.deep(g.w, v) == 2 and Swim.surface(g.w, v) < 0: fresh -= 1; for q: Array in Hex.near(v.x & 1, 2): n += int(Swim.deep(g.w, v + q[1]) == 2)
	wide_[v] = n; return n
func _process(dt: float) -> void:
	phase(); var h: float = l.hour; var real := minf(dt / maxf(Engine.time_scale, 0.001), 0.1); var night := h >= 0.55
	var power := (smoothstep(0.60, 0.74, h) if night else smoothstep(0.53, 0.44, h)) * (1.0 - smoothstep(0.0, 1.0, l.vista)) * (1.0 - 0.8 * l.fog)
	if power <= 0.0 or g.state == g.TITLE: visible = false; at.x = INF; return
	var eye: Vector3 = g.cam.global_position; var b: Basis = g.cam.global_basis; var down := rad_to_deg(asin(clampf(b.z.y, -1.0, 1.0))); due -= real
	if due <= 0.0 or l.still: due = 0.2; fresh = 999 if l.still else 6; seek(eye, rest(down, h), b, down)
	if at.x == INF: on = 0.0; if due <= 0.0: visible = false; return          # it still looks round for the first time
	at = to if at.x == INF or l.still else Vector2(rad_to_deg(lerp_angle(deg_to_rad(at.x), deg_to_rad(to.x), 1.0 - exp(-real * 1.3))), lerpf(at.y, to.y, 1.0 - exp(-real * 1.3)))
	var dir := Daylight.toward(at); var t := (eye.y - Hex.WATER) / maxf(dir.y, 0.05); var p := Vector3(eye.x + dir.x * t, Hex.WATER + 0.045, eye.z + dir.z * t)
	var some := 1.0; for f: Foe in g.foes: if f.wet and Vector2(f.position.x - p.x, f.position.z - p.z).length() < t * 0.13: some = 0.3; break
	on = 1.0 if l.still else move_toward(on, 1.0, real); hush = some if l.still else move_toward(hush, some, real * 1.5); visible = on * hush > 0.01
	var r := t * tan(deg_to_rad(WIDE)); position = p; rotation.y = -deg_to_rad(at.x); scale = Vector3(r * 5.2, 1.0, r * 10.0 / maxf(dir.y, 0.12))
	paint.set_shader_parameter("light_at", dir); paint.set_shader_parameter("power", power * on * hush); paint.set_shader_parameter("night", float(night)); paint.set_shader_parameter("gold", smoothstep(0.12, Daylight.EVE, h))
## Looks for wide water round the place where it should be: sixty looks, five times a second. The flatter the view, the less it may stray: then the sky is near.
func seek(eye: Vector3, want: Vector2, b: Basis, down: float) -> void:
	if drawn != g.board.drawn: drawn = g.board.drawn; wide_.clear()
	var best := INF; var there := want; var tall := REACH.y * clampf((down - 18.0) / 28.0, 0.15, 1.0); var half := tan(deg_to_rad(g.cam.fov * 0.5)); var side: float = half * g.cam.get_viewport().get_visible_rect().size.aspect()
	for i in range(-3, 4): for k in range(-4, 5):
		var q := want + Vector2(i / 3.0 * REACH.x, k / 4.0 * tall); if q.y < 4.0 or q.y > 86.0: continue
		var d := Daylight.toward(q); d.y = -d.y; var s := d * b; if s.z > -0.1 or absf(s.x / -s.z) > side * 0.86 or s.y / -s.z > half * 0.80 or s.y / s.z > half * 0.62: continue          # not under the signs at the edge of the picture
		var far := (Hex.WATER - eye.y) / d.y; var n := open_water(Hex.at(eye.x + d.x * far, eye.z + d.z * far)); if n < 0: due = 0.0
		if n < 5: continue
		var price := i * i * 0.35 + k * k * 0.25 + (19 - n) * 1.0; if at.x != INF: price += Vector2(wrapf(q.x - at.x, -180, 180) / REACH.x, (q.y - at.y) / REACH.y).length_squared() * STAY
		if price < best: best = price; there = q
	to = there
