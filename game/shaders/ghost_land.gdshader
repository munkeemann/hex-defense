shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always, shadows_disabled, ambient_light_disabled, fog_disabled;
// A piece of land that is not there yet (land_ghost.gd): its true shape in clear light colours, putting itself together: the hexagons come flying out of the mist beyond, one after the other from the open mouth outward, and snap into their places.
// No #include in the four ghost_ shaders: they are first read on a thread the game may be waiting for (LandBlock.warm), and with an include it hung there (tools/runtest.sh --land showed it).
// It is pulled toward the eye by some steps, so misty land and far ridges never cover it, yet the floating blocks do.
// COLOR = the ground, a = less than 1 where it stands before the road; UV = 0 at the middle of a hexagon to 1 at its rim (x), how far down a side (y, in units); UV2.x = how far from the mouth, 0 to 1; UV2.y = on the outer sides 1 + the way that is left to their lower end.
// CUSTOM0 = the middle of its hexagon (x, z), its whim, 0 to 1, + 1: a side that is only seen in the air, + 2: a tree, crystal or king, which grows when the ground lies still; its height.
uniform float shown = 1.0;          // 0..1: how far the land is with putting itself together
const float FLY = 0.25;             // how long one hexagon is on its way: the same three lines in ghost_land and ghost_road
float leaves(float d, float whim){ return d * 0.50 + whim * 0.12; }          // d = how far from the mouth, 0..1; whim = its own, 0..1
float after(float d, float whim, float dur){ return clamp((shown - leaves(d, whim) - FLY) / dur, 0.0, 1.0); }          // 0 when it has just landed, 1 some time later
float back(float k, float over){ k -= 1.0; return 1.0 + k * k * ((over + 1.0) * k + over); }          // a little too far, then it settles
uniform float pull = 18.0;
uniform vec2 mouth = vec2(0.0);     // where it joins the land
uniform float there = 1.0;          // fades as a whole
uniform vec3 rim : source_color = vec3(1.0, 0.80, 0.40);
varying float rise; varying float snap; varying vec3 n_w;
void vertex(){
	float whim = fract(CUSTOM0.z), t = clamp((shown - leaves(UV2.x, whim)) / FLY, 0.0, 1.0), u = 1.0 - t; vec3 mid = vec3(CUSTOM0.x, CUSTOM0.w, CUSTOM0.y), p = VERTEX - mid; n_w = NORMAL; rise = smoothstep(0.0, 0.35, t); snap = 0.0;
	if (CUSTOM0.z >= 2.0) { float g = after(UV2.x, whim, 0.10); p *= max(back(g, 2.2), 0.0); rise = step(0.001, g); }
	else if (u > 0.0) {
		float a = u * u * (whim - 0.5) * 7.0, b = u * u * (fract(whim * 7.3) - 0.5) * 1.3; mat3 spin = mat3(vec3(cos(a), 0.0, -sin(a)), vec3(0.0, 1.0, 0.0), vec3(sin(a), 0.0, cos(a))) * mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cos(b), sin(b)), vec3(0.0, -sin(b), cos(b)));
		p = spin * p * mix(0.35, 1.0, smoothstep(0.0, 0.7, t)); n_w = spin * NORMAL; vec2 out_ = normalize(mid.xz - mouth + vec2(0.001));
		p += vec3(out_.x, 0.0, out_.y) * u * u * (5.0 + 5.0 * whim); p.y += 11.0 * u * u * (0.7 + 0.6 * whim) - 0.55 * sin(PI * smoothstep(0.62, 1.0, t));
	} else if (CUSTOM0.z >= 1.0) p = vec3(0.0);
	if (u <= 0.0 && CUSTOM0.z < 1.0) snap = exp(-(shown - leaves(UV2.x, whim) - FLY) * 26.0) * smoothstep(1.0, 0.93, shown);
	vec4 v = VIEW_MATRIX * MODEL_MATRIX * vec4(p + mid, 1.0); VERTEX = v.xyz; NORMAL = normalize((VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec4 c = PROJECTION_MATRIX * v; vec4 near = PROJECTION_MATRIX * vec4(v.xyz * max(1.0 - pull / length(v.xyz), 0.1), 1.0); POSITION = vec4(c.xy, near.z / near.w * c.w, c.w);
}
void fragment(){
	float lit = 0.46 + 0.42 * clamp(dot(normalize(n_w), normalize(vec3(-0.45, 0.80, 0.42))), 0.0, 1.0), out_ = step(0.5, UV2.y); vec3 c = COLOR.rgb * lit * mix(vec3(1.0), vec3(1.06, 0.94, 0.86), step(0.5, n_w.y));
	float d = fwidth(UV.x) * 1.2, line = smoothstep(0.93 - d, 0.93 + d, UV.x) * step(UV.y, 0.0001); c = mix(c, c * 1.5 + 0.10, line * 0.6);
	c *= mix(1.0, 0.62, clamp(UV.y * 0.3, 0.0, 1.0)); float edge = out_ * smoothstep(0.26, 0.16, UV.y); c = mix(c, rim * 1.3, edge);
	c += rim * snap * (0.16 + 0.95 * smoothstep(0.70, 0.97, UV.x) * step(UV.y, 0.0001));          // it snaps in: its rim lights up
	ALBEDO = c; ALPHA = 0.90 * rise * there * COLOR.a * mix(1.0, smoothstep(0.0, 1.8, UV2.y - 1.0), out_);
}
