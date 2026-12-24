shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Drifting mist at the foot of a fall: soft quads that turn to the camera, rise and thin out. INSTANCE_CUSTOM: phase, size, rise, how strong
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform float night_amount;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
varying flat vec4 k; varying flat float thick; varying float life;
void vertex(){
	k = INSTANCE_CUSTOM; life = fract(TIME * (0.075 + 0.03 * k.x) + k.x); float z = length(MODEL_MATRIX[0].xyz), s = k.y * (0.55 + 0.75 * life) * z;          // z: on the small blocks of the choice it is small too
	vec3 at = MODEL_MATRIX[3].xyz + vec3(sin(k.x * 40.0) * life * 0.5, k.z * life, cos(k.x * 31.0) * life * 0.5) * z; thick = 0.8 * z;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2], vec4(at, 1.0));
}
void fragment(){
	vec2 q = UV * 2.0 - 1.0; float n = texture(surface, UV * 0.28 + k.x * 7.0 + TIME * 0.006).r, a = smoothstep(1.0, 0.15, length(q) + (n - 0.5) * 0.9) * sin(PI * life);
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_tex, SCREEN_UV).r, 1.0); a *= smoothstep(0.0, thick, VERTEX.z - v.z / v.w);
	ALBEDO = mix(mix(mist_color.rgb * mist_light, vec3(0.86, 0.95, 1.0), 0.45), vec3(0.42, 0.60, 0.86), night_amount); ALPHA = a * k.w * mix(1.0, 0.7, night_amount);
}
