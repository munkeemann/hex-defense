shader_type canvas_item;
render_mode blend_add;
// A soft light that runs over a button from left to right, once in a while (skill_tree.gd).
void fragment(){
	float t = fract(TIME / 5.0) * 5.0, x = UV.x + (UV.y - 0.5) * 0.12, at = mix(-0.3, 1.3, smoothstep(0.0, 1.5, t));
	float band = exp(-pow((x - at) / 0.10, 2.0)), breath = 0.5 + 0.5 * cos(t * 1.2566);
	COLOR = vec4(1.0, 0.82, 0.42, band * 0.42 + 0.05 + 0.05 * breath);
}
