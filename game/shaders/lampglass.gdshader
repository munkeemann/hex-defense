shader_type spatial;
// The glass of a road lantern: dull amber by day, lit at its own hour (INSTANCE_CUSTOM.x, lanterns.gd) with a small flare.
global uniform float night_amount;
varying flat float at;
void vertex(){ at = INSTANCE_CUSTOM.x; }
void fragment(){
	float on = smoothstep(at, at + 0.03, night_amount); vec3 c = vec3(1.0, 0.44, 0.09);
	ALBEDO = c * 0.7; ROUGHNESS = 0.4; EMISSION = c * on * (2.1 + 4.0 * smoothstep(at + 0.10, at + 0.03, night_amount)) + c * 0.12;
}
