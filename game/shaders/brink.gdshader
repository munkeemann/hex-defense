shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// The river where a piece of land is cut off: it spills over the edge in soft streaks and thins out in the air (land_block.gd). UV.y = 0 at the edge, 1 where it is gone.
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	float u = wp.x * 0.8 + wp.z * 0.6, a = texture(surface, vec2(u * 0.23, wp.y * 0.05 + TIME * 0.13)).r, b = texture(surface, vec2(u * 0.71 + 0.3, wp.y * 0.09 + TIME * 0.21)).r, w = a * 0.55 + b * 0.45;
	vec3 c = mix(vec3(0.030, 0.20, 0.44), vec3(0.12, 0.50, 0.74), smoothstep(0.34, 0.56, w)); c = mix(c, vec3(0.80, 0.94, 1.0), smoothstep(0.56, 0.66, w + 0.12 * smoothstep(0.14, 0.02, UV.y)));
	ALBEDO = c; EMISSION = c * 0.10; ROUGHNESS = 0.35; SPECULAR = 0.3; ALPHA = 0.94 * (1.0 - smoothstep(0.30, 1.0, UV.y + (w - 0.5) * 0.9));
}
