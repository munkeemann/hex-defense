shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// The two war banners that stand up beside the gate when the king of the night steps out of it (omen.gd). COLOR.r: 0 = pole, 1 = cloth, UV = on the cloth, from the top
uniform float up = 0.0;          // 0 = under the ground, 1 = they stand
uniform float tall = 5.0;
varying float cloth;
void vertex(){ cloth = COLOR.r; float w = cloth * UV.y; VERTEX.y += (up - 1.0) * tall; VERTEX.z += sin(TIME * 3.4 + UV.y * 5.0 + VERTEX.x) * 0.16 * w; VERTEX.x += sin(TIME * 2.3 + UV.y * 3.0) * 0.05 * w; }
void fragment(){
	vec2 q = vec2(UV.x * 2.0 - 1.0, UV.y); float hem = 0.90 + 0.10 * abs(fract(UV.x * 2.5) - 0.5) * 2.0; if (cloth > 0.5 && q.y > hem) discard;
	vec2 e = vec2(q.x * 0.95, (q.y - 0.40) * 1.9); float lid = 0.42 * (1.0 - e.x * e.x * 1.9), eye = smoothstep(lid, lid - 0.07, abs(e.y)) * step(0.0, lid), slit = smoothstep(0.10, 0.04, abs(e.x)) * eye, edge = smoothstep(0.80, 0.90, abs(q.x)) + smoothstep(hem - 0.09, hem - 0.04, q.y);
	vec3 red = vec3(0.34, 0.020, 0.030), gold = vec3(0.95, 0.42, 0.08); float mark = clamp(eye - slit + edge * 0.7, 0.0, 1.0);
	ALBEDO = cloth > 0.5 ? mix(red, gold, mark) : vec3(0.07, 0.05, 0.05); ROUGHNESS = 0.85; EMISSION = cloth > 0.5 ? red * 0.55 + gold * mark * 0.9 : vec3(0.0);
}
