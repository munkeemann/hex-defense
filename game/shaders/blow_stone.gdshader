shader_type spatial;
render_mode world_vertex_coords, cull_back, shadows_disabled;
// Loose stones that jump when the ground shakes under them: each one as soon as the wave (front) reaches it. INSTANCE_CUSTOM: x = how high, y = how long in the air, z = its size, w = chance
instance uniform vec3 from = vec3(0.0);
instance uniform float front = 0.0;
instance uniform float pace = 10.0;
varying float tone;
void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz, q = VERTEX - o, n = NORMAL; tone = INSTANCE_CUSTOM.w; float d = distance(o.xz, from.xz), k = clamp((front - d) / (pace * INSTANCE_CUSTOM.y), 0.0, 1.0);
	float a = k * (5.0 + 6.0 * tone), c = cos(a), s = sin(a); mat3 r = mat3(vec3(c, s, 0.0), vec3(-s, c, 0.0), vec3(0.0, 0.0, 1.0)) * mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, c, s), vec3(0.0, -s, c));
	vec2 off = (o.xz - from.xz) / max(d, 0.1) * k * 0.45; q *= vec3(1.0, 0.72, 0.86); NORMAL = r * n;
	VERTEX = o + r * q * INSTANCE_CUSTOM.z * step(0.001, k) * (1.0 - smoothstep(0.86, 1.0, k)) + vec3(off.x, 4.0 * INSTANCE_CUSTOM.x * k * (1.0 - k), off.y);
}
void fragment(){ ALBEDO = mix(vec3(0.30, 0.24, 0.18), vec3(0.55, 0.50, 0.44), tone); ROUGHNESS = 0.95; SPECULAR = 0.2; }
