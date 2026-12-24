shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The road under the wyrm's fire: it glows where the breath has just been, cools to a black crust with red cracks, and the crust fades (heavens.gd). UV.x = 1 in the middle of a hexagon, 0 at its rim; UV.y = the how-many-eth of the road.
instance uniform float head = -9.0;
instance uniform float fade = 1.0;
varying vec3 at;
void vertex(){ at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float grain(vec2 p){ return 0.5 + 0.5 * sin(p.x * 3.1 + 1.7 * sin(p.y * 2.3)) * sin(p.y * 3.7 + 1.9 * sin(p.x * 1.9)); }
void fragment(){
	float since = head - UV.y, on = smoothstep(-0.3, 0.5, since), hot = on * (1.0 - smoothstep(1.0, 9.0, since)), crack = smoothstep(0.16, 0.0, abs(grain(at.xz * 1.6) - 0.5)) * (0.75 + 0.25 * sin(TIME * 5.0 + at.x));
	vec3 c = vec3(0.045, 0.03, 0.03) + vec3(1.5, 0.36, 0.05) * (hot * 0.75 + crack * 0.55);
	ALBEDO = c; ALPHA = on * fade * smoothstep(0.0, 0.42, UV.x + 0.12 * grain(at.zx * 2.3)) * 0.62;
}
