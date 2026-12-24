shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled;
// Drops of lava: white-hot at first, then orange, then a black crust. The same batch as blow_mote
uniform float now = 0.0;
varying float k; varying float luck;
void vertex(){
	vec3 v = MODEL_MATRIX[0].xyz, b = MODEL_MATRIX[1].xyz, c = MODEL_MATRIX[2].xyz; float a = now - b.x; k = a / max(b.y, 0.001); luck = COLOR.r;
	float d = max(c.y, 0.01), held = exp(-d * a); vec3 p = MODEL_MATRIX[3].xyz + v * (1.0 - held) / d - vec3(0.0, 0.5 * c.x * a * a, 0.0), s = v * held - vec3(0.0, c.x * a, 0.0);
	vec3 at = (VIEW_MATRIX * vec4(p, 1.0)).xyz; vec2 dir = (VIEW_MATRIX * vec4(s, 0.0)).xy; float fast = length(dir); dir = fast > 0.01 ? dir / fast : vec2(1.0, 0.0);
	float size = b.z * (1.0 - smoothstep(0.7, 1.0, k)) * step(0.0, a) * step(k, 1.0);
	at.xy += dir * VERTEX.x * size * (1.0 + c.z * fast) + vec2(-dir.y, dir.x) * VERTEX.y * size; VERTEX = at; NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment(){
	float r = length(UV * 2.0 - 1.0); if (r > 0.94) discard;
	float hot = clamp(1.12 - k * (0.95 + 0.5 * luck) - r * 0.42, 0.0, 1.0); vec3 c = mix(vec3(0.05, 0.02, 0.02), vec3(0.85, 0.11, 0.02), smoothstep(0.05, 0.32, hot)); c = mix(c, vec3(1.25, 0.30, 0.03), smoothstep(0.30, 0.60, hot)); ALBEDO = mix(c, vec3(1.6, 0.85, 0.20), smoothstep(0.72, 1.0, hot));
}
