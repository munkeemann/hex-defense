shader_type spatial;
render_mode cull_back, depth_draw_opaque;
// Still water that is not the river: the tarn, the basin under the fall, the stream. UV2.x = distance to its shore (below 0 = water). Rings run out from where water falls in.
global uniform float night_amount;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform vec3 deep : source_color = vec3(0.05, 0.36, 0.24);
uniform vec3 shallow : source_color = vec3(0.30, 0.66, 0.40);
uniform vec4 foot[4];                  // x, z, reach, strength
uniform vec2 run = vec2(0.0);          // where it flows
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 p = wp.xz, go = run * TIME; float d = -UV2.x, n = texture(surface, p * 0.16 - go * 0.16 + TIME * vec2(0.006, 0.004)).r, m = texture(surface, p * 0.43 - go * 0.43 - TIME * vec2(0.008, 0.005)).r, net = texture(surface, p * 0.22 - go * 0.22 + (n - 0.5) * 0.08).a;
	if (d < -0.05) discard;                                                       // beyond the shore there is only the bank
	vec3 c = mix(shallow, deep, smoothstep(0.02, 0.42, d + (n - 0.5) * 0.24)); c *= 0.90 + 0.25 * m; c += shallow * exp(-net * 10.0) * 0.30 * smoothstep(0.05, 0.3, d);
	float lap = 0.05 + 0.02 * sin(TIME * 0.9 + n * 12.0), foam = smoothstep(lap + 0.02, lap, d + (m - 0.5) * 0.06);
	for (int i = 0; i < 4; i++) if (foot[i].w > 0.0) {
		float r = length(p - foot[i].xy) / foot[i].z; float ring = fract(r * 2.6 - TIME * 0.42 + (m - 0.5) * 0.16); float fade = smoothstep(1.0, 0.25, r) * foot[i].w;
		foam = max(foam, smoothstep(0.10, 0.03, abs(ring - 0.5) + (n - 0.5) * 0.10) * fade * 0.75); foam = max(foam, smoothstep(0.52, 0.30, r + (m - 0.5) * 0.35) * foot[i].w);
	}
	float speed = length(run); if (speed > 0.01) { vec2 f = run / speed, x = vec2(-f.y, f.x); float s = texture(surface, vec2(dot(p, x) * 0.55, dot(p, f) * 0.09 - TIME * 0.09)).r; foam = max(foam, smoothstep(0.60, 0.70, s) * 0.55); }
	c *= mix(vec3(1.0), vec3(0.62, 0.86, 0.62), smoothstep(0.24, 0.42, night_amount) * smoothstep(0.60, 0.50, night_amount));
	ALBEDO = mix(c, vec3(0.94, 0.98, 1.0), clamp(foam, 0.0, 1.0)); ROUGHNESS = mix(0.32, 0.8, foam); SPECULAR = 0.22; EMISSION = c * (1.0 - clamp(foam, 0.0, 1.0)) * mix(0.34, 0.12, night_amount);
	NORMAL = normalize((VIEW_MATRIX * vec4((n - 0.5) * 0.18, 1.0, (m - 0.5) * 0.18, 0.0)).xyz);
}
