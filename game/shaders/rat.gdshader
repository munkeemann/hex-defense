shader_type spatial;
// The rats of the Rat King, all in one MultiMesh (scripts/boss/rat_king.gd). Nothing on the processor moves a leg: they gallop here.
// INSTANCE_CUSTOM: how many bounds he has run (only the fraction counts), 1 = running to 0 = lying or in the air, his own fur 0 to 1, 1 = the white blink of a hit, -1 = the blue of frost.
global uniform float night_amount;
varying vec3 up; varying vec3 own; varying float sign_;
void vertex(){
	float p = INSTANCE_CUSTOM.x * TAU, run = INSTANCE_CUSTOM.y, hind = step(0.0, VERTEX.z); vec3 v = VERTEX;
	float leg = pow(clamp((0.105 - v.y) / 0.105, 0.0, 1.0), 1.4), a = p + hind * 2.6 + step(0.0, v.x) * 0.55;          // fore legs together, hind legs together: a bounding rat
	v.z += leg * 0.13 * sin(a) * run; v.y += leg * 0.06 * max(0.0, cos(a)) * run;
	v.y += run * (0.045 * (1.0 + sin(p + 0.7)) + 0.24 * v.z * sin(p + 2.0) * step(-0.5, v.z) * (1.0 - smoothstep(0.24, 0.5, v.z)));          // the back rocks,
	float tail = smoothstep(0.23, 0.50, v.z); v.x += tail * 0.09 * sin(p * 1.0 + v.z * 7.0) * run; v.y += tail * 0.05 * sin(p + 1.0) * run;          // the tail whips
	VERTEX = v; up = normalize(mat3(MODEL_MATRIX) * NORMAL); own = mix(vec3(0.70, 0.68, 0.74), vec3(1.40, 1.16, 0.95), INSTANCE_CUSTOM.z); sign_ = INSTANCE_CUSTOM.w;
}
void fragment(){
	vec3 c = COLOR.rgb; float eye = smoothstep(0.25, 0.45, c.r - c.b) * smoothstep(0.20, 0.36, c.g - c.b); if (eye < 0.5) c *= own;
	float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), far = smoothstep(14.0, 44.0, -VERTEX.z), edge = pow(1.0 - n, mix(2.6, 1.4, far)) * smoothstep(-0.35, 0.55, up.y);
	c = mix(c, vec3(1.0), max(sign_, 0.0) * 0.7); c = mix(c, vec3(0.35, 0.70, 1.0), max(-sign_, 0.0) * 0.45);
	ALBEDO = c; ROUGHNESS = 0.85; SPECULAR = 0.3;
	EMISSION = c * night_amount * mix(0.25, 0.50, far) + vec3(0.62, 0.42, 0.20) * edge * night_amount * mix(0.55, 1.0, far) + vec3(1.0, 0.72, 0.10) * eye * mix(0.35, 3.2, night_amount) + vec3(0.2, 0.5, 0.9) * max(-sign_, 0.0) * 0.25;
}
