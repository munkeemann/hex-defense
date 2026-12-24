shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The sea of mist round the land: a few wide sheets above each other. Soft where they meet the ground, golden toward the sun, always slowly moving.
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform vec4 sun_color : source_color;
global uniform float day_clock;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 land = vec4(-1.0, -0.9, 60.0, 48.0);
uniform vec4 vista = vec4(0.0);        // the clear air in the notch: middle x, half its width, how far back (z), softness
uniform float sheet = 0.0;             // 0 = the lowest
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = wp.xz, q = abs(p - land.xy - land.zw * 0.5) - land.zw * 0.5; float out_ = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
	if (vista.y > 0.0) out_ = min(out_, max(max(abs(p.x - vista.x) - vista.y, vista.z - p.y), 0.0));
	float t = day_clock, n = texture(surface, p * 0.011 + vec2(t * 0.0011, sheet * 0.37)).r * 0.65 + texture(surface, p * 0.031 + vec2(-t * 0.0021, t * 0.0012 + sheet * 0.21)).r * 0.35;
	float from = 0.5 + sheet * 2.2 + (n - 0.5) * 7.0, a = smoothstep(from, from + 7.0, out_) * mix(smoothstep(0.18, 0.70, n), 1.0, smoothstep(18.0, 44.0, out_) * (1.0 - sheet * 0.28));
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0); float thick = (VERTEX.z - v.z / v.w); a *= smoothstep(0.0, 5.0, thick);
	vec3 look = normalize(wp - CAMERA_POSITION_WORLD); a *= smoothstep(-0.208, -0.242, look.y);          // it ends at the painted horizon (DIP in daylight.gd), there the sky goes on with it
	float to = max(dot(normalize(look.xz + 1e-4), normalize(sun_dir.xz + 1e-4)), 0.0), low = 1.0 - clamp(sun_dir.y * 1.4, 0.0, 1.0);
	vec3 c = mist_color.rgb * mist_light; c *= 0.90 + 0.22 * (n - 0.3); c += sun_color.rgb * low * (pow(to, 8.0) * 0.10 + pow(to, 60.0) * 0.16) * (0.6 + 0.8 * n);
	ALBEDO = c; ALPHA = clamp(a, 0.0, 1.0) * (0.92 - sheet * 0.16);
}
