shader_type spatial;
render_mode skip_vertex_transform, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled;
// Puffs of smoke, painted as round lumps on flat cards. The same batch as blow_mote; z.z = so long (share of its life) it still glows from the fire it came from
uniform float now = 0.0;
varying float k; varying vec4 tint; varying float hot; varying float turn;
void vertex(){
	vec3 v = MODEL_MATRIX[0].xyz, b = MODEL_MATRIX[1].xyz, c = MODEL_MATRIX[2].xyz; float a = now - b.x; k = a / max(b.y, 0.001); tint = COLOR; hot = 1.0 - smoothstep(0.0, max(c.z, 0.001), k); turn = b.x * 37.0 + float(INSTANCE_ID);
	float d = max(c.y, 0.01); vec3 p = MODEL_MATRIX[3].xyz + v * (1.0 - exp(-d * a)) / d - vec3(0.0, 0.5 * c.x * a * a, 0.0);
	float size = b.z * mix(0.45, 1.0, smoothstep(0.0, 0.35, k)) * (1.0 - 0.45 * smoothstep(0.5, 1.0, k)) * step(0.0, a) * step(k, 1.0);
	vec3 at = (VIEW_MATRIX * vec4(p, 1.0)).xyz; at.xy += VERTEX.xy * size; VERTEX = at; NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment(){
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0); float a = atan(q.y, q.x), r = length(q) * (1.0 + 0.07 * sin(a * 3.0 + turn) + 0.03 * sin(a * 5.0 - turn * 1.7)) * 1.08;
	NORMAL = normalize(vec3(q, sqrt(max(1.0 - r * r, 0.02)))); ALBEDO = tint.rgb; ROUGHNESS = 1.0;
	EMISSION = vec3(1.0, 0.36, 0.07) * hot * 1.1; ALPHA = tint.a * (1.0 - smoothstep(0.45, 1.0, r)) * (1.0 - smoothstep(0.45, 1.0, k));
}
