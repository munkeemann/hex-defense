shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The light mist over all land nobody owns yet (grown.gd): it follows the land itself, not a box round it. Soft where it meets the ground, golden toward the sun, always slowly moving; it draws back before land that rises.
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform vec4 sun_color : source_color;
global uniform float day_clock;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D land_map : filter_linear, repeat_disable; uniform vec4 land_area;
uniform float sheet = 0.0;             // 0 = the lowest
#include "rise.gdshaderinc"
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = wp.xz, u = (p - land_area.xy) / land_area.zw, away = max(abs(u - 0.5) - 0.497, 0.0) * land_area.zw; float out_ = textureLod(land_map, vec2(clamp(u.x, 0.003, 0.997), 0.5 + clamp(u.y, 0.003, 0.997) * 0.5), 0.0).b; out_ = max(out_, step(0.001, away.x + away.y));
	float t = day_clock, n = texture(surface, p * 0.011 + vec2(t * 0.0011, sheet * 0.37)).r * 0.65 + texture(surface, p * 0.031 + vec2(-t * 0.0021, t * 0.0012 + sheet * 0.21)).r * 0.35;
	float from = 0.10 + sheet * 0.20 + (n - 0.5) * 0.55, a = smoothstep(from, from + 0.62, out_) * mix(smoothstep(0.12, 0.62, n), 1.0, smoothstep(0.55, 1.0, out_));
	float behind = smoothstep(-3.0, 5.0, length(p - rise.xy) + (n - 0.5) * 14.0 - max(rise.z, 0.0) * RISE_PACE * 0.95); a = max(a, veiled(p) * behind * smoothstep(0.10, 0.50, n + 0.2));
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0); a *= smoothstep(0.0, 4.0, VERTEX.z - v.z / v.w);
	vec3 look = normalize(wp - CAMERA_POSITION_WORLD); a *= smoothstep(-0.208, -0.242, look.y);          // it ends at the painted horizon (DIP in daylight.gd), there the sky goes on with it
	float to = max(dot(normalize(look.xz + 1e-4), normalize(sun_dir.xz + 1e-4)), 0.0), low = 1.0 - clamp(sun_dir.y * 1.4, 0.0, 1.0);
	vec3 c = mist_color.rgb * mist_light; c *= 0.93 + 0.26 * (n - 0.3); c += sun_color.rgb * low * (pow(to, 8.0) * 0.10 + pow(to, 60.0) * 0.16) * (0.6 + 0.8 * n);
	ALBEDO = c; ALPHA = clamp(a, 0.0, 1.0) * (0.92 - sheet * 0.16);
}
