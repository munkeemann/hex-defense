shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// A bomb of lava in the air: black crust over a white-hot heart
varying vec3 at;
void vertex(){ at = normalize(VERTEX); VERTEX *= 1.0 + 0.10 * sin(at.x * 7.0) * sin(at.y * 6.0 + 1.0) * sin(at.z * 8.0); }
void fragment(){
	vec3 q = at * 4.2; float n = abs(sin(q.x + 1.3 * sin(q.y * 1.1)) * 0.5 + sin(q.z * 1.2 + 1.4 * sin(q.x * 0.9)) * 0.5), crack = 1.0 - smoothstep(0.04, 0.24, n), face = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 crust = mix(vec3(0.55, 0.09, 0.02), vec3(0.13, 0.04, 0.03), face); ALBEDO = mix(crust, mix(vec3(1.15, 0.22, 0.02), vec3(1.6, 0.80, 0.18), crack), smoothstep(0.05, 0.75, crack));
}
