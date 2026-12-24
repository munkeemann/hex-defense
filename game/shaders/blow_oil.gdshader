shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// A gush of burning oil: heavy drops that leave a spout in a low bow, fall over the hexagons from near to far, and burn on there for a moment. One batch for the whole fan (FxForge.kit).
// INSTANCE_CUSTOM: x = the second it comes down, y = how long it is in the air, z = its size, w = chance
instance uniform vec3 from = vec3(0.0);
instance uniform float age = 9.0;
instance uniform float blue = 0.0;          // mage fire
varying float k; varying float down; varying float luck; varying float tip;
void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz, q = VERTEX - o; luck = INSTANCE_CUSTOM.w; k = clamp((age - INSTANCE_CUSTOM.x + INSTANCE_CUSTOM.y) / INSTANCE_CUSTOM.y, 0.0, 1.0); down = clamp((age - INSTANCE_CUSTOM.x) / (0.55 + 0.35 * luck), 0.0, 1.0);
	float high = (0.35 + 0.16 * distance(o, from)) * (0.8 + 0.4 * luck); vec3 p = mix(from, o, k); p.y += 4.0 * high * k * (1.0 - k);
	vec3 dir = normalize(o - from + vec3(0.0001, 4.0 * high * (1.0 - 2.0 * k), 0.0)), lick = vec3(0.12 * sin(age * 13.0 + luck * 40.0), 1.0, 0.1 * cos(age * 11.0 + luck * 25.0)); float burns = smoothstep(0.0, 0.22, down);
	dir = normalize(mix(dir, lick, burns)); vec3 side = normalize(cross(vec3(0.31, 0.17, 0.93), dir)), up = cross(dir, side);
	float z = q.z * 2.0; tip = z * 0.5 + 0.5; float thin = mix(1.0, 0.12, smoothstep(-0.2, 1.0, z * mix(-1.0, 1.0, burns)));          // a drop in the air has its tail behind, a flame has its point on top
	float size = INSTANCE_CUSTOM.z * step(0.001, k) * mix(0.62 + 0.38 * k, 1.15 + 0.12 * sin(age * 17.0 + luck * 50.0), burns) * (1.0 - smoothstep(0.35, 1.0, down));
	vec3 n = normalize(q); NORMAL = normalize(side * n.x + up * n.y + dir * n.z * 0.6); p.y += burns * size * 0.42;
	VERTEX = p + (side * q.x * thin * mix(0.62, 0.95, burns) + up * q.y * thin * mix(0.62, 0.95, burns) + dir * q.z * mix(2.6, 1.8, burns)) * size;
}
void fragment(){
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0), hot = clamp(0.30 + face * 0.55 - tip * 0.55 + luck * 0.25 - down * 0.35, 0.0, 1.0);
	vec3 oil = mix(vec3(1.25, 0.28, 0.03), vec3(0.42, 0.07, 0.01), smoothstep(0.30, 0.90, face)); oil = mix(oil, vec3(1.5, 0.70, 0.15), smoothstep(0.95, 1.0, face) * luck);          // dark in its heart, burning at its rim
	vec3 fire = mix(vec3(0.55, 0.05, 0.01), vec3(1.20, 0.22, 0.02), smoothstep(0.05, 0.35, hot)); fire = mix(fire, vec3(1.6, 0.80, 0.18), smoothstep(0.42, 0.85, hot));
	vec3 c = mix(oil, fire, smoothstep(0.0, 0.25, down)); ALBEDO = mix(c, vec3(c.b * 0.9 + c.g * 0.25, c.g * 0.9 + c.r * 0.28, c.r * 1.15), blue); ALPHA = mix(1.0, smoothstep(0.05, 0.6, face), step(0.001, down)) * (1.0 - 0.4 * down);
}
