shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// The fire of the Old Wyrm (heavens.gd), one batch for his whole road. Tongues fly from his jaws to the ground and burn up there; low flames stay behind and flicker until they go out.
// INSTANCE_CUSTOM: x = second it begins, y = how long it lives, z = its size, w = chance (1 and more: a flame that stays). COLOR = the way back to his jaws
instance uniform float age = 0.0;
varying float k; varying float luck; varying float stays;
void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz, q = VERTEX - o, back = COLOR.rgb; stays = step(1.0, INSTANCE_CUSTOM.w); luck = fract(INSTANCE_CUSTOM.w);
	k = clamp((age - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y, 0.0, 1.0); float live = step(0.0001, k) * step(k, 0.9999);
	vec3 dir = normalize(-back + vec3(0.0, 0.0001, 0.0)), rise = vec3(0.0, 1.0, 0.0); float land = mix(smoothstep(0.30, 0.55, k), 1.0, stays);
	vec3 p = o + back * (1.0 - min(k / 0.38, 1.0)) * (1.0 - stays); p.y += (1.0 - stays) * 1.1 * smoothstep(0.38, 1.0, k) * (0.5 + luck);
	dir = normalize(mix(dir, rise, land)); vec3 side = normalize(cross(vec3(0.31, 0.17, 0.93), dir)), up = cross(dir, side);
	float z = q.z * 2.0, thin = mix(1.0, 0.14, smoothstep(-0.2, 1.0, z * mix(-1.0, 1.0, land)));
	float lick = 1.0 + stays * (0.28 * sin(age * 9.0 + luck * 40.0) + 0.16 * sin(age * 17.0 + luck * 90.0));
	float size = INSTANCE_CUSTOM.z * live * mix((0.25 + 0.75 * smoothstep(0.0, 0.42, k)) * (1.0 - smoothstep(0.60, 1.0, k)), smoothstep(0.0, 0.08, k) * (1.0 - smoothstep(0.55, 1.0, k)), stays);
	vec3 n = normalize(q); NORMAL = normalize(side * n.x + up * n.y + dir * n.z * 0.6);
	VERTEX = p + (side * q.x * thin * 0.8 + up * q.y * thin * 0.8 + dir * (q.z + 0.35 * stays) * 1.8 * lick) * size;
}
void fragment(){
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0), hot = clamp(mix((1.0 - k) * 0.85, 0.52, stays) + face * 0.32 - 0.24 + luck * 0.12, 0.0, 1.0);
	vec3 c = mix(vec3(0.42, 0.05, 0.01), vec3(1.25, 0.30, 0.04), smoothstep(0.08, 0.38, hot)); c = mix(c, vec3(1.7, 0.62, 0.09), smoothstep(0.34, 0.68, hot)); c = mix(c, vec3(1.9, 1.55, 0.85), smoothstep(0.72, 1.0, hot));
	ALBEDO = c; ALPHA = smoothstep(0.05, 0.75, face) * mix(0.92, 0.55, k * (1.0 - stays));
}
