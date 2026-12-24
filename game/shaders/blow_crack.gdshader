shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The ground of the hexagons a tower strikes cracks open, glows, and closes again (the mesh is Fx.sheet)
instance uniform vec3 from = vec3(0.0);
instance uniform float front = 0.0;          // so far the cracks have come
instance uniform float cool = 0.0;           // 0 = open, 1 = closed again
varying vec3 at;
void vertex(){ at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
vec2 dice(vec2 p){ p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3))); return fract(sin(p) * 43758.5453); }
float seam(vec2 x){          // how far to the nearest edge between two stones
	vec2 n = floor(x), f = fract(x), mg = vec2(0.0), mr = vec2(0.0); float md = 8.0;
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)), r = g + dice(n + g) - f; float d = dot(r, r); if (d < md) { md = d; mr = r; mg = g; } }
	md = 8.0;
	for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { vec2 g = mg + vec2(float(i), float(j)), r = g + dice(n + g) - f; if (dot(mr - r, mr - r) > 0.00001) md = min(md, dot(0.5 * (mr + r), normalize(r - mr))); }
	return md;
}
void fragment(){
	float d = distance(at.xz, from.xz), open = smoothstep(0.0, 1.1, front - d) * (1.0 - cool); vec2 x = at.xz * 0.95 + 0.10 * vec2(sin(at.z * 5.0), cos(at.x * 5.3));
	float s = seam(x), w = 0.105 * open + 0.0001, crack = 1.0 - smoothstep(w * 0.55, w, s), core = 1.0 - smoothstep(0.0, w * 0.75, s), glow = (1.0 - smoothstep(0.0, 0.30, s)) * open;
	vec3 c = mix(vec3(0.75, 0.08, 0.01), vec3(1.25, 0.27, 0.02), smoothstep(0.1, 0.6, core)); c = mix(c, vec3(1.6, 0.85, 0.20), smoothstep(0.70, 1.0, core) * open);
	ALBEDO = mix(vec3(0.60, 0.06, 0.01), c, crack); ALPHA = max(crack * smoothstep(0.02, 0.25, open), glow * 0.34);
}
