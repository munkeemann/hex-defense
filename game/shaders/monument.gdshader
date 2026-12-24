shader_type spatial;
render_mode cull_back, depth_draw_always, fog_disabled;
// Drawn after the evening haze (ALPHA), so that it stands dark against the sun.
// Colossal old stone: weather streaks, joints of the great blocks, moss on what lies flat near the ground. It softens a little in the haze.
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform vec4 sun_color : source_color;
global uniform float moon_amount;
uniform vec3 spot = vec3(28.5, 9.0, -45.0);
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform float haze = 0.0;
uniform float foot_air = 1.0;            // the day's haze round the feet
uniform float in_run = 0.0;              // 1 = the player walks past them: the violet stone of the cliffs, moss only on what lies flat, a dark line where they stand on the ground
uniform float foot_haze = 0.62;          // moonlit mist round the feet: only where they stand in mist
varying vec3 op; varying vec3 on; varying vec3 wp; varying flat vec3 mid;
void vertex(){ op = VERTEX; on = NORMAL; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; mid = MODEL_MATRIX[3].xyz; }
float tri(vec3 p, vec3 w){ return texture(surface, p.zy).r * w.x + texture(surface, p.xz).r * w.y + texture(surface, p.xy).r * w.z; }
void fragment(){
	vec3 w = pow(abs(normalize(on)), vec3(3.0)); w /= w.x + w.y + w.z; float a = tri(op * 0.13, w), f = tri(op * 0.55 + 0.3, w), s = tri(op * vec3(0.75, 0.06, 0.75) + 0.7, w);
	vec3 c = COLOR.rgb * vec3(0.66, 0.64, 0.68) * (0.78 + 0.44 * a) * (0.86 + 0.28 * f) * mix(1.0, 0.70 + 0.6 * s, (1.0 - w.y) * 0.75);
	float course = op.y / 1.62 + (a - 0.5) * 0.16, joint = abs(fract(course) - 0.5) * 2.0, jw = fwidth(course) * 1.2 + 0.018; c *= mix(0.58, 1.0, smoothstep(0.0, jw, 1.0 - joint)); c *= 1.0 + 0.16 * smoothstep(jw * 3.5, jw * 1.4, 1.0 - joint) * step(jw, 1.0 - joint);          // the joints, with a light lower edge
	float up = normalize(on).y, moss = smoothstep(0.36, 0.60, a * 0.55 + f * 0.45 + (up - 0.35) * 0.45 - op.y * 0.055 + 0.10); c = mix(c, mix(vec3(0.10, 0.16, 0.04), vec3(0.24, 0.33, 0.08), f), moss * mix(0.88, 0.35 * smoothstep(0.55, 0.85, up), in_run));
	float ground = mix(1.0, mix(0.42, 1.0, smoothstep(0.0, 0.55, op.y)), in_run); c = mix(c, dot(c, vec3(0.3, 0.5, 0.2)) * vec3(0.98, 0.96, 1.22), 0.88 * in_run) * ground;
	float bird = smoothstep(0.62, 0.72, f) * smoothstep(0.55, 0.9, up) * smoothstep(7.0, 9.0, op.y); c = mix(c, vec3(0.62, 0.60, 0.58), bird * 0.5);
	float low_sun = smoothstep(0.66, 0.40, sun_dir.y) * (1.0 - moon_amount) * smoothstep(0.8, 1.7, sun_color.r), s_ = sign(spot.x - mid.x); vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	low_sun = mix(low_sun, smoothstep(0.30, 0.95, low_sun), in_run);          // by day no red of the evening in it
	float air = haze + foot_air * (0.08 * low_sun * smoothstep(9.0, 0.0, op.y) + 0.10 * (1.0 - low_sun) * smoothstep(8.0, 0.0, op.y)) + foot_haze * moon_amount * smoothstep(8.0, 1.0, op.y);
	vec3 breath = mix(mix(mist_color.rgb * mist_light, vec3(0.36, 0.20, 0.24), low_sun), vec3(0.17, 0.27, 0.50), moon_amount * smoothstep(9.0, 2.0, op.y));
	// in the evening they stand before the sun as solid warm stone: a painted light from high on the sun's side models cloak, arms and sword, and only the outer edge toward the sun burns
	float form = clamp(dot(n, normalize(vec3(0.55 * s_, 0.62, 0.56))), 0.0, 1.0), hollow = clamp(dot(n, normalize(vec3(-0.75 * s_, -0.25, 0.6))), 0.0, 1.0), tone = dot(c, vec3(0.3, 0.5, 0.2)) * 4.6;
	vec3 stone = mix(vec3(0.150, 0.048, 0.046), vec3(0.54, 0.165, 0.092), smoothstep(0.05, 0.92, form)) * mix(1.0, 0.62, hollow * hollow) * mix(0.55, 1.12, clamp(tone, 0.0, 1.4) / 1.4) * mix(1.12, 0.94, smoothstep(0.0, 13.0, op.y));
	float outer = smoothstep(0.35, 1.5, (wp.x - mid.x) * s_), thin = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5) * smoothstep(0.45, 0.85, n.x * s_ + 0.25 * n.y) * outer;
	stone = stone * mix(0.80, 1.0, smoothstep(-1.6, 0.8, (wp.x - mid.x) * s_)) + vec3(0.40, 0.20, 0.05) * smoothstep(0.2, 1.9, (wp.x - mid.x) * s_) * smoothstep(-0.15, 0.75, n.x * s_);          // the sun behind them spills over their inner side
	stone *= ground; ALPHA = 1.0; ALBEDO = c * (1.0 - air) * mix(1.0, 0.35, low_sun); EMISSION = breath * air + (stone * (1.0 - air) + vec3(1.05, 0.52, 0.16) * thin * 0.9) * low_sun; ROUGHNESS = 0.92; SPECULAR = 0.2 * (1.0 - low_sun); RIM = 0.35 * (1.0 - low_sun); RIM_TINT = 0.6;
}
