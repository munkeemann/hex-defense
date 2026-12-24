shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Round banks of mist that swell where new land comes up, and roll away before it (grown.gd). INSTANCE_CUSTOM: x = its own dice, y = size, z = seconds behind the wave
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform float night_amount;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
#include "rise.gdshaderinc"
varying float k; varying flat float die;
void vertex(){
	vec3 at = MODEL_MATRIX[3].xyz; vec2 d = at.xz - rise.xy; float t = rise.z - length(d) / RISE_PACE - INSTANCE_CUSTOM.z + 0.25; die = INSTANCE_CUSTOM.x;
	float in_ = veil.w, gone = smoothstep(0.0, 1.05, t); k = in_ * (1.0 - gone); float size = INSTANCE_CUSTOM.y * mix(0.7, 1.45, max(gone, in_ * 0.35));
	at.xz += normalize(d + 0.001) * gone * 3.0 + vec2(die - 0.5, fract(die * 7.0) - 0.5) * gone * 3.0; at.y += gone * 1.6;
	VERTEX = (INV_VIEW_MATRIX * vec4(VERTEX.xy * size * step(0.001, k), 0.0, 0.0)).xyz; MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(1, 0, 0, 0), vec4(0, 1, 0, 0), vec4(0, 0, 1, 0), vec4(at, 1.0));
}
void fragment(){
	vec2 q = UV * 2.0 - 1.0; float n = texture(surface, UV * 0.55 + die * 7.0 + TIME * 0.02).r, r = length(q) + (n - 0.5) * 0.5, a = smoothstep(1.0, 0.25, r) * smoothstep(1.0, 0.8, length(q));
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0); a *= smoothstep(0.0, 2.2, VERTEX.z - v.z / v.w);
	ALBEDO = mist_color.rgb * mist_light * (1.0 + 0.16 * (n - 0.4) - 0.10 * q.y * -1.0); ALPHA = a * k * 0.55;
}
