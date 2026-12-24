shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Lava that lies where a bomb came down: it runs out, glows, and turns to crust. Before that: the red spot on the ground that shows where it will fall (warn)
instance uniform float age = 0.0;          // 0..1
instance uniform float luck = 0.0;
instance uniform float warn = 0.0;
void fragment(){
	vec2 q = UV * 2.0 - 1.0; float a = atan(q.y, q.x), r = length(q), edge = 0.74 + 0.13 * sin(a * 3.0 + luck * 20.0) + 0.09 * sin(a * 7.0 - luck * 33.0) + 0.05 * sin(a * 11.0 + luck * 50.0), run = edge * smoothstep(-0.12, 0.10, age);
	float veins = abs(sin(q.x * 6.0 + 2.0 * sin(q.y * 4.0 + luck * 9.0)) * sin(q.y * 6.5 + 1.7 * sin(q.x * 5.0))), hot = clamp(1.25 - age * 1.5 - r * 0.35 - veins * (0.12 + age * 0.45), 0.0, 1.0);
	vec3 c = mix(vec3(0.06, 0.025, 0.02), vec3(0.85, 0.11, 0.02), smoothstep(0.05, 0.35, hot)); c = mix(c, vec3(1.25, 0.30, 0.03), smoothstep(0.35, 0.65, hot)); c = mix(c, vec3(1.6, 0.80, 0.18), smoothstep(0.72, 1.0, hot));
	float spot = pow(max(1.0 - r, 0.0), 1.4) * 0.75 * warn + smoothstep(0.10, 0.0, abs(r - 0.86)) * 0.55 * warn;
	ALBEDO = mix(c, vec3(1.3, 0.20, 0.03), step(0.001, warn)); ALPHA = mix((1.0 - smoothstep(run - 0.10, run, r)) * (1.0 - smoothstep(0.62, 1.0, age)), clamp(spot, 0.0, 1.0), step(0.001, warn));
}
