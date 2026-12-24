shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Single golden leaves on their way down from the oak. INSTANCE_CUSTOM: when it starts, on which side, how far out, how fast.
global uniform float night_amount;
void vertex(){
	vec4 q = INSTANCE_CUSTOM; float t = fract(TIME * q.w + q.x), a = q.y * 6.2832 + 1.4 * sin(TIME * 0.21 + q.x * 9.0), s = TIME * (1.6 + q.w * 9.0) + q.x * 40.0, y = 4.6 * (1.0 - t) + 0.05;
	float size = smoothstep(0.0, 0.08, t) * smoothstep(1.0, 0.96, t); vec3 p = VERTEX * size; float c = cos(s), d = sin(s);
	p.yz = mat2(vec2(c, d), vec2(-d, c)) * p.yz; c = cos(a * 3.0); d = sin(a * 3.0); p.xz = mat2(vec2(c, d), vec2(-d, c)) * p.xz;
	VERTEX = p + vec3(cos(a) * q.z + 0.35 * sin(s * 0.7) + 0.9 * t, y, sin(a) * q.z + 0.30 * cos(s * 0.6) - 0.5 * t); NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment(){ ALBEDO = COLOR.rgb * 1.15; EMISSION = COLOR.rgb * vec3(1.0, 0.62, 0.2) * mix(0.10, 0.45, smoothstep(0.35, 0.7, night_amount)); ROUGHNESS = 0.8; SPECULAR = 0.2; }
