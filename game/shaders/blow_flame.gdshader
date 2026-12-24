shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// Tongues of fire that fly from a mouth to the hexagons they burn, lick upwards there and go out. One batch for the whole fan (Fx.kit): each lump knows its own end.
// INSTANCE_CUSTOM: x = leaves so many seconds late, y = how long it lives, z = its size, w = chance
instance uniform vec3 from = vec3(0.0);
instance uniform float age = 9.0;
varying float k; varying float luck;
void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz, q = VERTEX - o; luck = INSTANCE_CUSTOM.w;
	k = clamp((age - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y, 0.0, 1.0);
	vec3 dir = normalize(o - from + vec3(0.0001, 0.0, 0.0)), side = normalize(cross(vec3(0.0, 1.0, 0.0), dir)), up = cross(dir, side);          // side, up, dir in this order: the other way round one looks at the insides, which are not drawn
	float go = min(k / 0.62, 1.0); vec3 p = mix(from, o, go); p.y += 0.75 * smoothstep(0.45, 1.0, k) * (0.6 + luck);
	float up_now = smoothstep(0.55, 0.9, k);                                    // it flies lying down and burns standing up
	dir = normalize(mix(dir, vec3(0.0, 1.0, 0.0), up_now)); side = normalize(cross(vec3(0.31, 0.17, 0.93), dir)); up = cross(dir, side);
	float z = q.z * 2.0, thin = mix(1.0, 0.16, smoothstep(-0.1, 1.0, z * mix(-1.0, 1.0, up_now)));        // pointed: behind while it flies, on top while it burns
	float size = INSTANCE_CUSTOM.z * (0.22 + 0.78 * smoothstep(0.0, 0.5, k)) * (1.0 - smoothstep(0.62, 1.0, k)) * step(0.001, k);
	vec3 n = normalize(q); NORMAL = normalize(side * n.x + up * n.y + dir * n.z * 0.6);
	VERTEX = p + (side * q.x * thin * 0.72 + up * q.y * thin * 0.72 + dir * q.z * 1.75) * size;
}
void fragment(){
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0), hot = clamp((1.0 - k) * 0.80 + face * 0.30 - 0.24 + luck * 0.12, 0.0, 1.0);
	vec3 c = mix(vec3(0.42, 0.05, 0.01), vec3(1.25, 0.30, 0.04), smoothstep(0.08, 0.38, hot)); c = mix(c, vec3(1.7, 0.62, 0.09), smoothstep(0.34, 0.68, hot)); c = mix(c, vec3(1.9, 1.55, 0.85), smoothstep(0.72, 1.0, hot));
	ALBEDO = c; ALPHA = smoothstep(0.05, 0.75, face) * mix(0.90, 0.60, k);
}
