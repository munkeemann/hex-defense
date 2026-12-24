shader_type spatial;
render_mode world_vertex_coords, unshaded, cull_back, shadows_disabled, fog_disabled;
// Lava that bursts out of the ground, each spout as soon as the cracks reach it. INSTANCE_CUSTOM: x = how high, y = how long in the air, z = its size, w = chance
instance uniform vec3 from = vec3(0.0);
instance uniform float age = 0.0;
instance uniform float pace = 8.5;
varying float k; varying float luck;
void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz, q = VERTEX - o; luck = INSTANCE_CUSTOM.w; k = clamp((age - distance(o.xz, from.xz) / pace - 0.05 * luck) / INSTANCE_CUSTOM.y, 0.0, 1.0); float a = luck * 251.0;
	vec3 out_ = vec3(cos(a), 0.0, sin(a)) * 0.42 * fract(luck * 17.0), v = normalize(out_ + vec3(0.001, 4.0 * INSTANCE_CUSTOM.x * (1.0 - 2.0 * k), 0.0)), side = normalize(cross(vec3(0.31, 0.17, 0.93), v)), up = cross(v, side);
	float size = INSTANCE_CUSTOM.z * step(0.001, k) * (1.0 - smoothstep(0.80, 1.0, k)); NORMAL = normalize(q); 
	VERTEX = o + out_ * k + vec3(0.0, 4.0 * INSTANCE_CUSTOM.x * k * (1.0 - k), 0.0) + (side * q.x * 0.8 + up * q.y * 0.8 + v * q.z * mix(2.2, 1.0, smoothstep(0.0, 0.5, k))) * size; NORMAL = normalize(side * q.x + up * q.y + v * q.z);
}
void fragment(){
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0), hot = clamp(1.06 - k * (0.75 + 0.45 * luck) - (1.0 - face) * 0.45, 0.0, 1.0);
	vec3 c = mix(vec3(0.07, 0.02, 0.02), vec3(0.90, 0.12, 0.02), smoothstep(0.05, 0.32, hot)); c = mix(c, vec3(1.25, 0.30, 0.03), smoothstep(0.30, 0.60, hot)); ALBEDO = mix(c, vec3(1.6, 0.85, 0.20), smoothstep(0.74, 1.0, hot));
}
