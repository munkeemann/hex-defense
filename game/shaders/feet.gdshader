shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// Under every foe at night: a dark red glow on the ground with a brighter ring, so that one finds them all in one look. INSTANCE_CUSTOM.x = strength, y = 1: green, under those who heal and raise.
varying float k; varying float green;
void vertex(){ k = INSTANCE_CUSTOM.x; green = INSTANCE_CUSTOM.y; }
void fragment(){
	float d = length(UV - 0.5) * 2.0; float ring = smoothstep(0.24, 0.0, abs(d - 0.70)), pool = 1.0 - smoothstep(0.15, 0.80, d);
	ALBEDO = mix(mix(vec3(0.30, 0.012, 0.004), vec3(1.0, 0.13, 0.03), ring), mix(vec3(0.0, 0.20, 0.06), vec3(0.16, 1.0, 0.36), ring), green); ALPHA = clamp(ring * 0.80 + pool * 0.55, 0.0, 1.0) * k * (1.0 - smoothstep(0.90, 1.0, d));
}
