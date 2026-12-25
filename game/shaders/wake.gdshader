shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// What goes along on the water with whoever swims: a wedge of foam behind him and rings round him; over one who dives only rings and bubbles. The front of the sheet is UV.y = 0, he is at y = 0.2.
global uniform float night_amount;
instance uniform float under = 0.0;
instance uniform float collar = 0.0;          // foam close round him: a river troll above water
float hash(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
void fragment(){
	vec2 p = vec2(UV.x * 2.0 - 1.0, UV.y); float back = p.y - 0.2, edge = smoothstep(1.0, 0.72, abs(p.x)) * smoothstep(1.0, 0.65, p.y) * smoothstep(0.0, 0.08, p.y);
	float arm = abs(abs(p.x) - 0.16 - back * 0.75), lace = 0.6 + 0.4 * sin(back * 38.0 - TIME * 9.0 + p.x * 7.0);
	float wedge = back > 0.0 ? smoothstep(0.13, 0.02, arm) * max(1.0 - back * 1.5, 0.0) * 0.8 * lace : 0.0;
	float foam = back > 0.0 ? smoothstep(0.30, 0.0, abs(p.x) + back * 0.35) * 0.35 * lace : 0.0;
	float r = length(vec2(p.x, (p.y - 0.28) * 1.7)), ring = fract(r * 2.2 - TIME * 0.7), rings = smoothstep(0.16, 0.0, abs(ring - 0.5)) * smoothstep(0.95, 0.25, r) * 0.55;
	vec2 c = floor(p * vec2(7.0, 9.0)), q = fract(p * vec2(7.0, 9.0)) - 0.5; float t = fract(TIME * 0.8 + hash(c)), size = 0.12 + 0.26 * hash(c + 3.0);
	float d = length(q), bubble = smoothstep(0.07, 0.0, abs(d - size * t * 1.2)) * (1.0 - t) * smoothstep(0.75, 0.3, r) * step(0.35, hash(c + 9.0));
	float a = max(max(wedge * mix(1.0, 0.55, under), foam), max(rings * mix(0.6, 1.5, under), bubble * under * 2.2)) * edge;
	vec2 o = vec2(p.x, (p.y - 0.27) * 3.1); float turn = atan(o.x, o.y), h = length(o) - 0.44 - 0.035 * sin(turn * 5.0 + TIME * 2.2) - 0.02 * sin(turn * 11.0 - TIME * 3.7);
	float churn = max(smoothstep(0.11, 0.03, abs(h)), 0.5 * smoothstep(0.05, 0.0, abs(h - 0.13))) * (0.8 + 0.2 * sin(turn * 9.0 + TIME * 3.0)) * smoothstep(0.0, 0.05, p.y); a = max(a, churn * collar * (1.0 - under));
	float deep = smoothstep(0.62, 0.30, length(vec2(p.x * 1.25, (p.y - 0.27) * 3.0))) * under * 0.55;          // the dark shape of him down there
	a = clamp(a * mix(0.85, 0.75, night_amount), 0.0, 1.0); ALPHA = max(a, deep); ALBEDO = mix(vec3(0.02, 0.10, 0.16), mix(vec3(0.93, 0.98, 1.0), vec3(0.62, 0.76, 0.95), night_amount), a / max(ALPHA, 0.001));
}
