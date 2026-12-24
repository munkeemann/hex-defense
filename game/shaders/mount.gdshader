shader_type spatial;
render_mode cull_back, diffuse_lambert;
// Mountains and the wide country round the valley: snow that runs down in long tongues, brown flanks with painted strokes, all of it sinking into the mist.
// COLOR.r = how high on its mountain (1 = peak), .g = ridge (1) or gully (0), .b = shade (in the country: 1 = high land, 0 = valley)
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform vec4 sun_color : source_color;
global uniform float moon_amount;
uniform vec3 spot = vec3(28.5, 9.0, -45.0);             // where the evening sun stands: deep in the notch, so the slopes on both sides of it catch gold
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform vec4 land = vec4(-1.0, -0.9, 60.0, 48.0);      // the valley itself: corner and size
uniform float field = 0.0;                             // 1 = the country between the ridges and the mountains
instance uniform float gone = 0.0;                     // 1 = stands in the player's way
instance uniform float dim = 0.0;                      // how far off it is
instance uniform float line = 0.46;                    // where its snow ends
varying vec3 wp; varying vec3 wn; varying vec3 op; varying vec3 from_top; varying float sunny;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); op = VERTEX; from_top = mat3(MODEL_MATRIX) * vec3(VERTEX.x, 0.0, VERTEX.z); }
float soft(vec2 p){ return field > 0.5 ? texture(surface, p).r : textureLod(surface, p, 3.0).r; }          // fixed blur on the mountains: no seam where the angle jumps
float drip(float t, float n, float w){ float i = mod(floor(t), n), f = fract(t); return pow(1.0 - 2.0 * abs(f - 0.5), 1.25) * (0.25 + 0.75 * fract(sin((i + n) * 12.9898) * 43758.5453)) * w + 0.23 * (1.0 - w); }          // one tongue of snow between two gullies, n of them round the mountain; w = 0 where they are thinner than a pixel (seen along the slope)
void fragment(){
	if (gone > 0.001) { float d = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715)))); if (d < gone) discard; }
	float h = COLOR.r, ridge = COLOR.g, shade = mix(COLOR.b, 1.0, field); vec2 p = wp.xz; float a = atan(op.z, op.x) / TAU, r = length(op.xz), thin = length(fwidth(op.xz)) / max(r, 0.02) / TAU;
	float tongue, low;
	if (field > 0.5) { tongue = (soft(p * 0.035) - 0.5) * 0.7 + (soft(p * 0.11) - 0.5) * 0.25; low = 0.0; }
	else { tongue = drip(a * 12.0 + (soft(vec2(a * 3.0, r * 0.3)) - 0.5) * 1.2, 12.0, smoothstep(0.30, 0.10, thin * 12.0)) * 1.15 + drip(a * 29.0 + 0.4, 29.0, smoothstep(0.30, 0.10, thin * 29.0)) * 0.10 - 0.46 + (soft(vec2(a * 4.0, r * 0.4)) - 0.5) * 0.24; low = smoothstep(7.6, 7.3, wp.y + 1.2 - drip(a * 17.0 + (soft(vec2(a * 5.0, r * 0.3)) - 0.5) * 1.5, 17.0, smoothstep(0.30, 0.10, thin * 17.0)) * 1.7 + (soft(vec2(a * 7.0, r * 0.5)) - 0.5) * 2.0) * (1.0 - step(0.3, dim)); }          // snow hangs down in long pointed tongues, and lies again at the foot
	float slant = mix(smoothstep(0.02, 0.34, dot(NORMAL, VIEW)), 1.0, field); if (field < 0.5) tongue *= slant;          // along its outline a mountain has no tongues: they would be thinner than a pixel and stand there as dots
	float edge = h - line + tongue * 0.24 + (ridge - 0.5) * 0.12, px = min(fwidth(edge), 0.05) + 0.004, snow = max(smoothstep(-px, px, edge), low);
	if (field > 0.5) snow = smoothstep(-px, px, edge + (wn.y - 0.86) * 1.6);
	else snow = max(snow, smoothstep(0.17, 0.10, abs(fract(a * 9.0 + (soft(vec2(a * 2.0, r * 0.5)) - 0.5) * 1.4) - 0.5) + abs(h - line + 0.20 - 0.10 * fract(sin(floor(a * 9.0) * 78.233) * 437.5)) * 1.5) * slant * step(0.62, fract(sin(floor(a * 9.0 + (soft(vec2(a * 2.0, r * 0.5)) - 0.5) * 1.4) * 12.9898) * 4375.85)));          // here and there a long field of snow held out in a gully lower down
	if (field > 0.5) { float fold = soft(vec2(p.x * 0.030 + p.y * 0.022, p.y * 0.075 - p.x * 0.02)) * 0.65 + soft(vec2(p.x * 0.09 + p.y * 0.05, p.y * 0.19)) * 0.35; shade *= mix(0.80, 1.06, smoothstep(0.34, 0.62, fold)); }          // the wind has laid the snow in long folds
	// rock: violet brown, broad planes with a few soft strokes, and none at the top, where they would all meet
	float stroke = field > 0.5 ? soft(vec2(p.x + p.y, wp.y * 3.0) * 0.05) : mix(0.5, soft(vec2(a * 6.0 + 0.7, r * 0.22)), 0.55 * smoothstep(0.10, 0.45, r)) * 0.5 + soft(op.xz * 0.9 + op.y * 0.4) * 0.32 + soft(op.xz * 2.3 + 0.4) * 0.18, n = soft(p * 0.05 + wp.y * 0.03);
	vec3 rock = mix(vec3(0.135, 0.085, 0.098), vec3(0.33, 0.210, 0.175), clamp(ridge * 0.45 + 0.16 + (stroke - 0.47) * 1.5, 0.0, 1.0)) * mix(0.85, 1.12, n);
	rock = mix(rock, vec3(0.10, 0.14, 0.05), field * smoothstep(4.5, 1.0, wp.y) * 0.85);
	vec3 ice = mix(vec3(0.62, 0.68, 0.84), vec3(0.93, 0.94, 0.98), clamp(ridge * 0.55 + 0.40 + (stroke - 0.5) * 0.5, 0.0, 1.0));
	ice = mix(ice, vec3(0.55, 0.60, 0.78), smoothstep(0.05, 0.0, abs(edge)) * 0.35 * (1.0 - low));                 // a bluish lip where the snow ends
	vec3 c = mix(rock, ice, snow) * mix(0.62, 1.0, shade);
	vec2 q = abs(p - land.xy - land.zw * 0.5) - land.zw * 0.5; float out_ = length(max(q, 0.0)); if (field < 0.5 && max(q.x, q.y) < -1.2) discard;          // no foot of a mountain between the pillars of the valley
	float mist = max(dim, 1.0 - (1.0 - smoothstep(mix(5.0, 5.5, field), 1.0, wp.y) * smoothstep(3.0, 12.0, out_)) * (1.0 - 0.80 * smoothstep(26.0, 95.0, out_)));
	if (field > 0.5) { mist = max(mist, smoothstep(0.985, 0.70, COLOR.b) * smoothstep(2.0, 7.0, out_)); if (mist > 0.98) discard; }          // where a ridge falls to the valley the mist takes it; under the sea of mist there is nothing to draw
	else if (h < 0.03) discard;                                                   // its flat foot is no plate in the mist
	mist = clamp(mist + dim * 0.35 * smoothstep(12.0, 0.0, wp.y), 0.0, 1.0);
	float low_sun = smoothstep(0.66, 0.40, sun_dir.y) * (1.0 - moon_amount) * smoothstep(0.8, 1.7, sun_color.r); vec2 in_ = vec2(spot.x - wp.x, 0.0); float s = in_.x / max(abs(in_.x), 1.0);
	vec3 cone = field > 0.5 ? wn : normalize(mix(wn, normalize(normalize(from_top + vec3(1e-4)) + vec3(0.0, 0.75, 0.0)), 0.18));          // light falls on the mountain as a whole, the ribs only break its edge, and the rock breaks into long planes
	float turn = dot(cone, normalize(vec3(s, 0.26, -0.34))) + (stroke - 0.47) * mix(0.34, 0.20, snow) * (1.0 - field), face = smoothstep(mix(0.24, 0.02, max(snow, field)), mix(0.56, 0.46, max(snow, field)), turn), full = smoothstep(0.35, 0.80, turn);          // the side toward the notch glows, as one paints it: also what of it faces us
	c *= mix(vec3(1.0), mix(mix(vec3(0.58, 0.56, 0.98), vec3(1.42, 1.32, 1.36), snow), mix(vec3(0.84, 0.78, 0.66), vec3(1.0, 0.80, 0.70), snow), face), low_sun);
	vec3 warm = mix(vec3(0.44, 0.122, 0.040), vec3(0.72, 0.170, 0.100), snow) * face * (0.45 + 0.55 * max(snow, clamp(rock.r * 3.0, 0.0, 1.0))) + vec3(0.42, 0.28, 0.10) * full * mix(0.30, 1.0, snow); warm *= low_sun * length(sun_color.rgb) * mix(0.40, 0.60, snow) * mix(0.7, 1.0, shade) * mix(1.0, 0.42, field);
	mist = max(mist, 0.05 * low_sun * (1.0 - field));
	sunny = mix(1.0, field > 0.5 ? 1.0 : (0.10 + 0.90 * face) * (1.0 - 0.42 * full * snow), low_sun) * mix(0.55 + 0.45 * smoothstep(0.0, 0.28, dot(NORMAL, VIEW)), 1.0, field);          // the side away from the notch gets only the violet of the sky; the last hair of a lit back side would stand as dots along its edge
	ALBEDO = c * (1.0 - mist); EMISSION = mist_color.rgb * mist_light * mist + warm * (1.0 - mist); ROUGHNESS = 0.9; SPECULAR = 0.15 * (1.0 - mist);
}
void light(){
	vec3 l = LIGHT_COLOR / PI * ATTENUATION * sunny; l = mix(l, vec3(dot(l, vec3(0.3, 0.5, 0.2))), clamp((l.b - l.r) / max(l.b, 1e-4), 0.0, 1.0) * 0.35);
	DIFFUSE_LIGHT += l * clamp(dot(NORMAL, LIGHT) * 0.85 + 0.15, 0.0, 1.0);
}
