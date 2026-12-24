shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// The crown of the Golden Oak: sprigs of three lobed leaves that let the sun through and shimmer in a slow wind; at night they keep a glow of their own. Vertex alpha: 1 = stands still, less = the wind moves it.
// UV: x across, 1 - y along one sprig (0..1); 2 = the dark heart of a cloud, which has no leaves cut out.
global uniform float night_amount;
varying vec3 vn; varying float glint;
float hash(vec3 p){ return fract(sin(dot(floor(p * 9.0), vec3(12.99, 78.23, 37.72))) * 43758.55); }
void vertex(){
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float k = 1.0 - COLOR.a;
	float gust = sin(TIME * 0.7 - wp.x * 0.35 + wp.z * 0.22), flutter = sin(TIME * 2.6 + wp.x * 3.1 + wp.y * 2.3 + wp.z * 2.7);
	vec3 push = vec3(0.86, 0.0, -0.5) * (0.045 * gust * smoothstep(3.0, 8.0, VERTEX.y) + 0.030 * flutter * k); push.y = 0.016 * flutter * k;
	glint = smoothstep(0.965, 1.0, sin(TIME * 0.55 + hash(VERTEX) * 60.0)) * k;          // now and then one tip flashes
	VERTEX += inverse(mat3(MODEL_MATRIX)) * push; vn = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
// One lobed leaf: how far p lies inside its rim (negative: outside), and how near its middle rib.
vec2 leaf(vec2 p, vec2 from, float a, float len){
	p -= from; p = vec2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a)) / len; float t = clamp(p.y, 0.0, 1.0);
	float w = 0.30 * pow(sin(PI * pow(t, 0.80)), 0.75) * (1.0 + 0.26 * cos(t * 20.0 - 1.2)); return vec2(min(w - abs(p.x), min(p.y, 1.0 - p.y) + 0.02), abs(p.x)) * len;
}
void fragment(){
	vec3 c = COLOR.rgb;
	if (UV.x < 1.5) {
		vec2 p = vec2((UV.x - 0.5) * 0.96, 1.0 - UV.y); float px = fwidth(p.y); vec2 a = leaf(p, vec2(0.0, 0.40), 0.0, 0.60), l = leaf(p, vec2(-0.01, 0.10), 0.80, 0.60), r = leaf(p, vec2(0.01, 0.16), -0.85, 0.58);
		float inside = max(max(a.x, max(l.x, r.x)), min(0.014 - abs(p.x), min(p.y, 0.5 - p.y))); if (inside < -0.30 * px) discard;
		float near = 1.0 - smoothstep(0.03, 0.10, px); vec2 on = a.x > 0.0 ? a : l.x > r.x ? l : r; c *= a.x > 0.0 ? 1.06 : l.x > r.x ? 0.90 : 0.97;
		c *= 1.0 - near * (0.20 * smoothstep(0.016, 0.004, on.y) + 0.16 * smoothstep(0.030, 0.0, on.x));          // a rib and a darker rim, only close by
	}
	NORMAL = normalize(vn); float dusk = smoothstep(0.20, 0.42, night_amount) * smoothstep(0.62, 0.50, night_amount), night = smoothstep(0.50, 0.75, night_amount);
	c *= mix(vec3(1.10, 0.96, 0.40), vec3(1.20, 0.82, 0.30), dusk); ALBEDO = min(c, vec3(0.94, 0.80, 0.40));
	EMISSION = c * (vec3(1.0, 0.62, 0.20) * (0.06 + 0.19 * dusk + 0.26 * night)) + vec3(0.9, 0.55, 0.10) * glint * mix(0.12, 0.30, max(dusk, night));
	ROUGHNESS = 0.8; SPECULAR = 0.06;
}
void light(){          // round soft shade over each cloud of leaves, gold where the light shines through, brightest along the rim toward the sun; never so much that a leaf turns pale
	vec3 l = LIGHT_COLOR / PI * ATTENUATION; float behind = clamp(dot(-LIGHT, VIEW), 0.0, 1.0), rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.0) * clamp(dot(NORMAL, LIGHT) + 0.35, 0.0, 1.0);
	DIFFUSE_LIGHT += min(l * (clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) + behind * behind * vec3(0.55, 0.30, 0.05) + rim * vec3(0.55, 0.34, 0.08)), vec3(1.30, 1.06, 0.80));
}
