class_name Glow
extends SubViewport
## Warm pools of light without lamps. Every spot is painted as a soft round patch into one small picture that lies over the land round the eye (glow_spot.gdshader); the sheet of air (haze.gdshader)
## then brightens whatever solid thing stands there, ground, cliffs, towers, enemies, and the water reads the same picture. Two hundred spots cost one draw and no real lamp.
##     Glow.spot(position, colour, reach, strength [, owner])      a lasting light, comes on at dusk. Gives a Spot: move it with s.at = ..., change s.strength, end it with s.end().
##                                                                 With an owner (a Node) it follows whether he is seen, and ends when he is freed. position: where the flame is, in the world.
##                                                                 strength 1 = a lantern, 2 = a big fire; reach in units (a hexagon is 1.7 wide), 3 to 4 for a lantern
##     Glow.flash(position, colour, reach, strength, seconds)      a blow, a burst: there at once, day or night, then dies away
const DOTS := 384                        ## the picture's side
const MOST := 260                        ## the nearest so many are drawn
class Spot extends RefCounted:
	var at: Vector3
	var colour: Color
	var reach: float
	var strength: float
	var from := 0.30                 ## the hour it comes on (Daylight.hour: 0.42 = the last order, 0.57 = the moon rises)
	var flicker := 0.06
	var lives := -1.0                ## seconds left; below 0: lasting
	var span := 1.0
	var owner_: WeakRef = null
	var shy := true                  ## not seen while its owner is not
	var gone := false
	var on := true
	var late := 0.0                  ## where there are too many, a spot this much further back in the row is left out first: the road before the towers
	func end() -> void: gone = true
static var _all: Array[Spot] = []
static var _new := true
static func spot(at: Vector3, colour: Color, reach: float, strength: float, owner_: Node = null) -> Spot:
	var s := Spot.new(); s.at = at; s.colour = colour; s.reach = reach; s.strength = strength; s.owner_ = weakref(owner_) if owner_ else null; _all.append(s); return s
static func flash(at: Vector3, colour: Color, reach: float, strength: float, seconds := 0.4) -> Spot:
	var s := spot(at, colour, reach, strength); s.lives = seconds; s.span = maxf(seconds, 0.01); return s

var light: Daylight
var _mm := MultiMesh.new()
var _buf := PackedFloat32Array()
var _shown := -1                         ## how many were drawn last
func setup(l: Daylight) -> void:
	light = l; name = "Glow"; disable_3d = true; use_hdr_2d = true; transparent_bg = true; gui_disable_input = true; size = Vector2i(DOTS, DOTS); render_target_update_mode = SubViewport.UPDATE_DISABLED
	var q := QuadMesh.new(); q.size = Vector2(2, 2); _mm.transform_format = MultiMesh.TRANSFORM_2D; _mm.use_colors = true; _mm.use_custom_data = true; _mm.mesh = q; _mm.instance_count = MOST; _mm.visible_instance_count = 0; _buf.resize(MOST * 16)
	var mi := MultiMeshInstance2D.new(); mi.multimesh = _mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/glow_spot.gdshader"); mi.material = m; add_child(mi)
func _ready() -> void: RenderingServer.global_shader_parameter_set("glow_map", get_texture())
func _exit_tree() -> void: _all.clear(); RenderingServer.global_shader_parameter_set("glow_on", 0.0)
## Every frame: which spots burn, how bright, and where the picture lies.
func paint(eye: Vector3, look: Vector3, dt: float) -> void:
	var wide := clampf(eye.distance_to(look) * 2.6, 40.0, 240.0); wide = 40.0 * pow(1.25, ceilf(log(wide / 40.0) / log(1.25))); var dot := wide / DOTS          # wide in steps, laid on whole dots: nothing swims while the eye moves
	var mid := (Vector2(look.x, look.z) + (Vector2(look.x, look.z) - Vector2(eye.x, eye.z)) * 0.25).snapped(Vector2(dot, dot)); var near := []; var hour := light.hour; var clock := light.clock; var full := smoothstep(0.50, 0.70, hour);          # in full night the pools of lasting lights are half as wide again
	var i := _all.size() - 1
	while i >= 0:
		var s := _all[i]; i -= 1; var o: Node = s.owner_.get_ref() if s.owner_ else null
		if s.lives >= 0.0: s.lives = maxf(s.lives - dt, -0.5)          # never down to -1, that means lasting: one long frame at triple speed, and a flash would burn for ever
		if s.gone or s.owner_ and not o or s.span > 0.0 and s.lives < 0.0 and s.lives > -1.0: _all.remove_at(i + 1); continue
		var away := Vector2(s.at.x, s.at.z) - mid; if maxf(absf(away.x), absf(away.y)) > wide * 0.5 + s.reach * 1.5: continue
		if not s.on or s.shy and o is Node3D and not (o as Node3D).is_visible_in_tree(): continue
		var b := s.strength
		if s.lives >= 0.0: b *= pow(s.lives / s.span, 1.5)
		else: b *= smoothstep(s.from, s.from + 0.06, hour) * (1.0 + 0.5 * smoothstep(s.from + 0.16, s.from + 0.05, hour) * smoothstep(0.44, 0.50, hour)) * lerpf(0.45, 1.0, smoothstep(0.46, 0.62, hour)) * (1.0 + s.flicker * sin(clock * 7.0 + s.at.x * 5.0) + s.flicker * 0.7 * sin(clock * 12.7 + s.at.z * 3.0))          # a small flare when it is lit; under the red sky it is still weak
		if b > 0.004: near.append([away.length_squared() * (1.0 + s.late), s, b])
	if near.size() > MOST: near.sort_custom(func(a, c): return a[0] < c[0]); near.resize(MOST)
	var n := near.size(); if n == 0 and _shown == 0: return
	_shown = n; var k := DOTS / wide; var corner := mid - Vector2.ONE * wide * 0.5
	for j in n:
		var s: Spot = near[j][1]; var c := s.colour.srgb_to_linear(); var b: float = near[j][2]; var o := j * 16; var r := s.reach * k; if s.lives < 0.0: r *= 1.0 + 0.5 * full; b *= 1.0 + 0.12 * full
		_buf[o] = r; _buf[o + 1] = 0.0; _buf[o + 3] = (s.at.x - corner.x) * k; _buf[o + 4] = 0.0; _buf[o + 5] = r; _buf[o + 7] = (s.at.z - corner.y) * k
		_buf[o + 8] = 1.0; _buf[o + 9] = 1.0; _buf[o + 10] = 1.0; _buf[o + 11] = 1.0
		_buf[o + 12] = c.r * b; _buf[o + 13] = c.g * b; _buf[o + 14] = c.b * b; _buf[o + 15] = s.at.y + 8.0
	_mm.buffer = _buf; _mm.visible_instance_count = n; render_target_update_mode = SubViewport.UPDATE_ONCE
	RenderingServer.global_shader_parameter_set("glow_area", Vector4(corner.x, corner.y, wide, 1.0 / wide)); RenderingServer.global_shader_parameter_set("glow_on", float(n > 0))
