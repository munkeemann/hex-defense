// The moon itself, painted once for the sky, the river and the sign beside the day. Its phase is where the sun stands that lights it (Moon.from): x right, y up, z toward us.
uniform vec3 moon_from = vec3(0.0, 0.0, 1.0);
float moon_h(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float moon_n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(moon_h(i), moon_h(i+vec2(1,0)), f.x), mix(moon_h(i+vec2(0,1)), moon_h(i+vec2(1,1)), f.x), f.y); }
float moon_blot(vec2 s, vec2 at, vec2 k, float r){ return smoothstep(r, r * 0.62, length((s - at) * k)); }
/// The wide dark seas with their ragged shores, 0..1. q = across the disc, -1..1, up is up.
float moon_seas(vec2 q){
	vec2 s = q + (vec2(moon_n(q * 2.3 + 13.5), moon_n(q * 2.3 + 27.0)) - 0.5) * 0.42 + (vec2(moon_n(q * 6.1 + 8.0), moon_n(q * 6.1 + 23.0)) - 0.5) * 0.17;
	float m = max(max(moon_blot(s, vec2(-0.30, 0.36), vec2(1.0, 1.3), 0.45), moon_blot(s, vec2(0.17, 0.40), vec2(1.0, 1.2), 0.29)), max(moon_blot(s, vec2(0.38, 0.10), vec2(1.2, 0.95), 0.30), moon_blot(s, vec2(-0.46, -0.06), vec2(1.1, 0.85), 0.40) * 0.8));
	m = max(m, max(moon_blot(s, vec2(0.72, 0.26), vec2(1.2, 0.9), 0.14) * 0.9, moon_blot(s, vec2(-0.14, -0.30), vec2(1.0, 1.6), 0.24) * 0.55)); return clamp(m * mix(0.72, 1.05, moon_n(q * 5.0 + 7.0)), 0.0, 1.0);
}
/// How much of the sun this spot has, 0..1. Between light and dark runs a ragged line: there the sun stands low over the mountains.
float moon_lit(vec2 q){ float up = sqrt(max(1.0 - dot(q, q), 0.0)); return smoothstep(-0.03, 0.17, dot(vec3(q, up), moon_from) + ((moon_n(q * 9.0 + 3.0) - 0.5) * 0.10 + (moon_n(q * 23.0 + 3.0) - 0.5) * 0.06) * smoothstep(1.0, 0.7, moon_from.z)); }
// one ring mountain: x = its floor, y = the light on its walls: the far wall shines, the near one lies in shade
vec2 moon_ring(vec2 q, vec2 at, float r, vec2 to){ vec2 p = (q - at) / r; float d = length(p); if (d > 1.45) return vec2(0.0); float side = dot(p, to) / max(d, 0.35); return vec2(smoothstep(0.95, 0.55, d), smoothstep(0.35, 0.80, d) * smoothstep(1.0, 0.84, d) * -side + 0.75 * smoothstep(0.86, 1.0, d) * smoothstep(1.45, 1.02, d) * side); }
/// The whole face for the great moon of the sky: seas, ring mountains, one of them with bright rays, soft strokes of the brush.
vec3 moon_face(vec2 q){
	float up = sqrt(max(1.0 - dot(q, q), 0.0)), sea = moon_seas(q), hard = mix(0.40, 1.0, smoothstep(0.80, 0.10, dot(vec3(q, up), moon_from))); vec2 to = normalize(mix(vec2(-0.6, 0.8), normalize(moon_from.xy + 1e-4), smoothstep(0.1, 0.5, length(moon_from.xy))));
	vec2 p = q + (vec2(moon_n(q * 8.0 + 1.0), moon_n(q * 8.0 + 21.0)) - 0.5) * 0.05;          // no ring is quite round
	vec2 k = moon_ring(p, vec2(-0.05, -0.64), 0.10, to) + moon_ring(p, vec2(0.38, -0.46), 0.17, to) + moon_ring(p, vec2(-0.34, -0.50), 0.13, to) + moon_ring(p, vec2(0.13, -0.24), 0.06, to) + moon_ring(p, vec2(0.72, -0.18), 0.10, to) + moon_ring(p, vec2(-0.10, 0.07), 0.075, to)
		+ moon_ring(p, vec2(0.10, 0.78), 0.085, to) + moon_ring(p, vec2(-0.80, 0.22), 0.06, to) + moon_ring(p, vec2(-0.60, -0.58), 0.07, to) + moon_ring(p, vec2(0.22, -0.80), 0.09, to) + moon_ring(p, vec2(0.56, -0.68), 0.055, to);
	vec2 r = q - vec2(-0.05, -0.64); float a = atan(r.y, r.x), far = length(r), rays = smoothstep(0.45, 0.95, moon_n(vec2(a * 3.2 + 9.0, far * 2.0 + 1.5)) * 0.7 + moon_n(vec2(a * 9.0, far * 3.0 + 4.0)) * 0.4) * smoothstep(1.0, 0.10, far) * smoothstep(0.08, 0.13, far);
	vec3 c = mix(vec3(0.90, 0.85, 0.72), vec3(0.27, 0.35, 0.54), sea * 0.90); c = mix(c, vec3(0.50, 0.54, 0.64), k.x * 0.45 * (1.0 - 0.5 * sea)); c += vec3(0.14, 0.14, 0.13) * rays * (1.0 - 0.4 * sea);
	c *= 1.0 + (moon_n(vec2(q.x * 3.0 + q.y * 5.0, q.y * 13.0 - q.x * 9.0)) - 0.5) * 0.16 + (moon_n(q * 4.3 + 31.0) - 0.5) * 0.22 + (moon_n(q * 17.0 + 5.0) - 0.5) * 0.10 + k.y * 0.42 * hard; return c * mix(vec3(0.50, 0.60, 0.86), vec3(1.0), smoothstep(0.0, 0.66, up));          // toward its rim it turns blue: a ball, not a plate
}
