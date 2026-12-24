shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// The dragon's breath: a steady stream of fire from his jaws (a) to the one he burns (b) and on along the ground to the end of his reach (e).
// INSTANCE_CUSTOM: x = its place in the stream, y = which way it leans out, z = its size, w = chance
instance uniform vec3 a = vec3(0.0);
instance uniform vec3 b = vec3(0.0);
instance uniform vec3 e = vec3(0.0);
instance uniform float head = 1.0;          // the stream has come so far (0..1)
instance uniform float tail = 0.0;          // and has left the jaws so far behind
instance uniform float flow = 0.0;
varying float u; varying float luck;
void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz, q = VERTEX - o; luck = INSTANCE_CUSTOM.w; float l1 = distance(a, b), l2 = distance(b, e), l = l1 + l2; u = fract(INSTANCE_CUSTOM.x + flow); float go = u * l;
	float past = smoothstep(l1 - 0.5, l1 + 0.5, go); vec3 p = go < l1 ? mix(a, b, go / max(l1, 0.01)) : mix(b, e, (go - l1) / max(l2, 0.01)), dir = normalize(mix(b - a, e - b, past) + vec3(0.0001, 0.0, 0.0));
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), dir)), up = cross(dir, side); float t = INSTANCE_CUSTOM.y * 6.2832 + flow * 9.0, wide = mix(0.03, 0.62, smoothstep(0.0, 0.8, u)) * sqrt(luck);
	p += side * cos(t) * wide + up * sin(t) * wide * 0.7; p.y += 0.35 * smoothstep(0.75, 1.0, u) * luck;
	float size = INSTANCE_CUSTOM.z * mix(0.34, 1.35, smoothstep(0.0, 0.7, u)) * (1.0 - smoothstep(0.80, 1.0, u)) * (1.0 - smoothstep(head - 0.04, head, u)) * smoothstep(tail - 0.001, tail + 0.03, u);
	float thin = mix(1.0, 0.10, smoothstep(-0.3, 1.0, -q.z * 2.0)); vec3 n = normalize(q); NORMAL = normalize(side * n.x + up * n.y + dir * n.z * 0.5);
	VERTEX = p + (side * q.x * thin * 0.8 + up * q.y * thin * 0.8 + dir * q.z * mix(3.0, 1.7, u)) * size;
}
void fragment(){
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0), hot = clamp(0.98 - u * 0.95 + face * 0.30 - 0.38 + luck * 0.40, 0.0, 1.0);
	vec3 c = mix(vec3(0.40, 0.04, 0.01), vec3(1.15, 0.18, 0.02), smoothstep(0.08, 0.36, hot)); c = mix(c, vec3(1.35, 0.42, 0.04), smoothstep(0.34, 0.66, hot)); c = mix(c, vec3(1.8, 1.25, 0.50), smoothstep(0.70, 1.0, hot));
	ALBEDO = c; ALPHA = smoothstep(0.05, 0.7, face) * mix(0.92, 0.62, u);
}
