shader_type spatial;
render_mode unshaded, shadows_disabled, depth_draw_never, fog_disabled;
// Whom nobody sees (Foe.hidden): hardly more than air that trembles, a thin edge that comes and goes round a breath of dusk: light alone would be lost on the pale stones of the road.
#include "res://shaders/foe_pose.gdshaderinc"
void vertex(){ settle(VERTEX, NORMAL, UV, UV2, false); }
void fragment(){
	float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0); vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float wave = 0.5 + 0.5 * sin(at.y * 11.0 + at.x * 5.0 - TIME * 5.0) * sin(at.z * 6.0 + TIME * 2.3); float rim = pow(1.0 - n, 2.2);
	ALBEDO = mix(vec3(0.05, 0.08, 0.30), vec3(0.62, 0.80, 1.0), smoothstep(0.25, 0.6, rim)); ALPHA = mix(0.30, 0.80, rim) * mix(0.55, 1.0, wave);
}
