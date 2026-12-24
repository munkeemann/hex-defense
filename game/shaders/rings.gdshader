shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// Where a fall meets the river: rings that run out and break up, laid on the water. UV2.x of the plate is not used; the plate is 2 x 2.
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
varying vec2 at;
void vertex(){ at = VERTEX.xz; }
void fragment(){
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; float n = texture(surface, w.xz * 0.20).r, m = texture(surface, w.xz * 0.6 + TIME * 0.01).r, r = length(at) + (n - 0.5) * 0.12;
	float ring = fract(r * 2.8 - TIME * 0.45), a = smoothstep(0.11, 0.03, abs(ring - 0.5) + (m - 0.5) * 0.16) * 0.7; a = max(a, smoothstep(0.50, 0.30, r + (m - 0.5) * 0.4)) * smoothstep(1.0, 0.4, r);
	ALBEDO = vec3(0.94, 0.98, 1.0); ALPHA = clamp(a, 0.0, 1.0); ROUGHNESS = 0.8;
}
