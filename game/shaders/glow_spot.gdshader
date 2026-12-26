shader_type canvas_item;
render_mode blend_add, unshaded;
// One spot of light in the picture of all of them (glow.gd). Its colour simply adds up; alpha carries how high the flame hangs, weighed with its light: the reader divides by r + g + b.
varying vec4 lit;
void vertex(){ lit = INSTANCE_CUSTOM; }
void fragment(){
	float d = length(UV * 2.0 - 1.0), k = max(1.0 - d * d, 0.0); k = k * k * (0.10 + 1.15 / (1.0 + 15.0 * d * d));          // a hot heart, then quickly dim
	vec3 c = lit.rgb * k;
	float a = sqrt(max((c.r + c.g + c.b) * lit.a, 1e-8)); COLOR = vec4(c / a, a);          // added up: rgb * a, and a * a
}
