shader_type spatial;
// Windows and lanterns: pale amber by day; in the evening they light up one after another, house by house, from the ground up.
global uniform float night_amount;
uniform vec4 glow : source_color = vec4(1.0, 0.72, 0.30, 1);
uniform float by_day = 0.55;
uniform float by_night = 4.2;
varying float at;
void vertex(){ vec3 o = NODE_POSITION_WORLD; at = 0.26 + 0.12 * fract(sin(dot(floor(o.xz * 2.0), vec2(12.99, 78.23))) * 43758.5) + 0.015 * ((MODEL_MATRIX * vec4(VERTEX, 1.0)).y - o.y); }
void fragment(){
	float on = smoothstep(at, at + 0.05, night_amount);
	ALBEDO = glow.rgb; ROUGHNESS = 0.6;
	EMISSION = glow.rgb * mix(by_day, by_night * (1.0 + 0.5 * smoothstep(at + 0.16, at + 0.05, night_amount)), on);
}
