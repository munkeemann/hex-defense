shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
// Frost on somebody who marches (a run): ice lies on head and shoulders and along the outline, the rest of the body keeps its own colours. It takes no light, so ten of them beside three lamps are still ten and not one bright cloud.
varying vec3 up;
void vertex(){ up = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment(){
	float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), crust = smoothstep(0.62, 0.92, up.y), rim = smoothstep(0.52, 0.12, n);
	ALBEDO = mix(vec3(0.16, 0.42, 0.78), vec3(0.58, 0.80, 0.95), crust); ALPHA = max(0.10, max(rim * 0.62, crust * 0.52));
}
