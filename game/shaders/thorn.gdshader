shader_type spatial;
render_mode cull_back, shadows_disabled;
// Black thorns that grow out of the dead ground (blight.gd). UV.y = how far along the vine, INSTANCE_CUSTOM.x = how far from the gate, .y = luck
uniform float grown = 0.0;
global uniform float night_amount;
varying float along;
void vertex(){
	float up = smoothstep(0.0, 1.0, (grown - 1.2 - INSTANCE_CUSTOM.x) * 0.9); along = UV.y; float sway = sin(TIME * 0.9 + INSTANCE_CUSTOM.y * 30.0 + along * 2.0) * 0.045 * along;
	VERTEX *= vec3(mix(0.5, 1.0, up), up, mix(0.5, 1.0, up)); VERTEX.x += sway; if (up <= 0.0) VERTEX = vec3(0.0);
}
void fragment(){
	if (!(dot(NORMAL, NORMAL) > 0.5)) NORMAL = vec3(0.0, 0.0, 1.0);          // no direction, no light: one such dot would shine as a white ball
	// at the root `along` can come out a hair below 0, and a power of that is no number
	float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), rim = pow(1.0 - n, 2.2); ALBEDO = mix(vec3(0.075, 0.035, 0.10), vec3(0.22, 0.08, 0.27), along); ROUGHNESS = 0.6; SPECULAR = 0.3;
	EMISSION = vec3(0.50, 0.13, 0.95) * (rim * 0.20 + pow(max(along, 0.0), 5.0) * 0.30 + 0.004) * night_amount;
}
