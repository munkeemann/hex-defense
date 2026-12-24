shader_type spatial;
// Everything that marches by night. In the moonlight a dark orc on a dark road would vanish, so foes carry a light of their own: warm on every edge that looks up, and their own colours a good step brighter.
// The further away the camera is, the more of the body the warm light takes: at play distance an orc is twelve dots wide.
global uniform float night_amount;
uniform float metal = 0.0;
uniform vec3 warm : source_color = vec3(1.0, 0.45, 0.10);
varying vec3 up;
void vertex(){ up = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment(){
	vec3 c = COLOR.rgb; float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0); float far = smoothstep(14.0, 44.0, -VERTEX.z);
	float edge = pow(1.0 - n, mix(3.0, 1.5, far)) * smoothstep(-0.35, 0.55, up.y), top = smoothstep(0.45, 0.95, up.y) * far;
	ALBEDO = c * (1.0 + 0.30 * night_amount); ROUGHNESS = mix(0.82, 0.36, metal); METALLIC = 0.65 * metal * (1.0 - 0.6 * night_amount); SPECULAR = mix(0.35, 0.55, metal);
	EMISSION = night_amount * (c * mix(0.10, 0.34, far) + warm * (edge * mix(1.1, 2.1, far) + top * 0.32) * mix(1.0, 0.30, smoothstep(0.12, 0.55, dot(c, vec3(0.34)))));          // pale stone and steel take less of it, or trolls turn pink
}
