shader_type spatial;
// Everything that marches by night. In the moonlight a dark orc on a dark road would vanish, so foes carry a light of their own: a warm red rim on every edge, and their own colours clearer and a good step brighter.
// The further away the camera is, the more of the body the light takes: at play distance an orc is twenty dots tall.
global uniform float night_amount;
global uniform vec3 sun_dir;
uniform float metal = 0.0;
uniform vec3 warm : source_color = vec3(1.0, 0.11, 0.05);
varying vec3 up;
void vertex(){ up = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment(){
	if (!(dot(NORMAL, NORMAL) > 0.5)) NORMAL = vec3(0.0, 0.0, 1.0);          // no direction, no light: one such dot would shine as a white ball
	vec3 c = COLOR.rgb; float grey = dot(c, vec3(0.30, 0.55, 0.15)); c = max(mix(vec3(grey), c, 1.35), vec3(0.0)); float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), far = smoothstep(14.0, 44.0, -VERTEX.z);
	vec3 seen = normalize(NORMAL); float edge = pow(1.0 - n, mix(3.6, 2.3, far)) * smoothstep(-0.25, 0.55, seen.y + 0.35 * seen.x), low = pow(1.0 - n, 2.0) * smoothstep(0.1, 0.8, -seen.y), top = smoothstep(0.35, 0.95, up.y) * far, pale = smoothstep(0.16, 0.60, grey);
	float hide = smoothstep(0.02, 0.18, c.r - c.g) * smoothstep(0.0, 0.10, c.g - c.b) * night_amount; c *= 1.0 - 0.38 * hide;          // leather and fur stay brown: with a light of their own they were as orange as the lit road
	ALBEDO = c * mix(1.12, 1.25, night_amount); ROUGHNESS = mix(0.82, 0.36, metal); METALLIC = 0.65 * metal * (1.0 - 0.6 * night_amount); SPECULAR = mix(0.35, 0.55, metal);
	EMISSION = c * (0.06 * far + night_amount * mix(0.12, 0.50, far)) + warm * (edge * mix(0.30, mix(1.1, 1.4, far), night_amount) * mix(0.45, 1.0, smoothstep(-0.6, 0.5, up.y)) + top * 0.03 * night_amount) * mix(1.0, 0.42, pale) + c * vec3(1.0, 0.55, 0.20) * low * 0.8 * night_amount;          // pale stone and steel take less of it, or trolls turn pink
	// the same light everywhere, so that he stands out from his ground beside a lantern and far from one: the moon on all that looks up, his whole body a step lighter
	float seen_ = night_amount * smoothstep(8.0, 30.0, -VERTEX.z); EMISSION += seen_ * (c * vec3(0.52, 0.50, 0.36) * 1.90 + vec3(0.52, 0.62, 0.60) * (0.09 * smoothstep(0.25, 0.95, up.y) + 0.30 * edge * smoothstep(-0.2, 0.6, up.y))); EMISSION += smoothstep(0.45, 0.80, night_amount) * smoothstep(10.0, 34.0, -VERTEX.z) * vec3(0.80, 0.80, 0.78) * 0.90 * smoothstep(0.60, 0.25, n) * smoothstep(-0.35, 0.45, dot(normalize(up), sun_dir));
}
