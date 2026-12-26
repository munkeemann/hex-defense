shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled, cull_back;
stencil_mode read, compare_not_equal, write, 7;
// A foe behind a table or a ridge shows through it as one flat shape in dark red, hatched: nobody takes him for one who stands before it. The stencil lets every dot of the screen take the colour once, however many parts lie there.
#include "res://shaders/foe_pose.gdshaderinc"
uniform sampler2D deep : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 hue : source_color = vec4(0.86, 0.10, 0.09, 0.66);
void vertex(){ settle(VERTEX, NORMAL, UV, UV2, false); }
void fragment(){
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(deep, SCREEN_UV).r, 1.0); float land = -p.z / p.w;
	if (-VERTEX.z - land < 1.1) discard;          // only what land hides, not one arm behind the other
	ALBEDO = hue.rgb; ALPHA = hue.a * mix(0.45, 1.0, smoothstep(0.35, 0.65, abs(fract((FRAGCOORD.x + FRAGCOORD.y) / 6.0) * 2.0 - 1.0)));
}
