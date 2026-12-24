shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// One stone in the river, added onto the land map. UV = place in units, x along the current, plus ten times the half sizes in hundredths (colours are not kept exactly here); COLOR.a = turn, COLOR.r = leaves a wake.
void fragment(){
	vec2 code = round(UV / 10.0), at = UV - code * 10.0, s = max(code * 0.01, vec2(0.02)); float a = COLOR.a * PI; vec2 q = vec2(at.x * cos(a) + at.y * sin(a), -at.x * sin(a) + at.y * cos(a));
	float k = length(q / s), d = k * (k - 1.0) / max(length(q / (s * s)), 1e-3); float r = max(s.x, s.y);
	float line = (abs(at.y) - r * 0.80 - at.x * 0.20) / 0.030;
	COLOR = vec4(exp(-48.0 * max(d, -0.2)), step(0.5, COLOR.r) * exp(-line * line) * smoothstep(0.0, 0.16, at.x) * (1.0 - smoothstep(0.30, 0.95, at.x)), 0.0, 0.0);
}
