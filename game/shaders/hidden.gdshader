shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled, cull_back;
stencil_mode read, compare_not_equal, write, 7;
// A foe behind a table or a ridge shows through it as one flat warm shape. The stencil lets every dot of the screen take the colour once, however many parts lie there.
uniform sampler2D deep : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 hue : source_color = vec4(1.0, 0.27, 0.09, 0.62);
void fragment(){
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(deep, SCREEN_UV).r, 1.0); float land = -p.z / p.w;
	if (-VERTEX.z - land < 1.1) discard;          // only what land hides, not one arm behind the other
	ALBEDO = hue.rgb; ALPHA = hue.a;
}
