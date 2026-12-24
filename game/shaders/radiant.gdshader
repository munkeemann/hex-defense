shader_type spatial;
render_mode diffuse_lambert_wrap;
// The Angel of Dawn: white feathers that carry a warm light of their own, so the blue of the night never takes them (heavens.gd).
uniform float metal = 0.0;
varying vec3 paint;
void vertex(){ paint = COLOR.rgb; }
void fragment(){
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0), lit = clamp((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y * 0.5 + 0.5, 0.0, 1.0);
	ALBEDO = paint * 0.55; ROUGHNESS = mix(0.85, 0.45, metal); METALLIC = metal * 0.2; SPECULAR = 0.3;
	EMISSION = paint * mix(vec3(0.46, 0.44, 0.50), vec3(1.02, 0.93, 0.76), lit) * 0.78 + vec3(1.0, 0.80, 0.45) * rim * 0.45;
}
