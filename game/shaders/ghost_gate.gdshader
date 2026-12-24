shader_type spatial;
render_mode cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;
// The new enemy gate, drawn over the misty land like the ghost it stands on.
uniform float shown = 1.0;          // 0..1: how far the land is with putting itself together
float back(float k, float over){ k -= 1.0; return 1.0 + k * k * ((over + 1.0) * k + over); }          // a little too far, then it settles
const float GATE = 0.86;            // when the gate comes: all hexagons lie (ghost_land.gdshader)
uniform float pull = 19.0; uniform float there = 1.0;
uniform vec4 tint : source_color = vec4(1.0); uniform sampler2D skin : source_color, hint_default_white; uniform vec3 glow : source_color = vec3(0.0); uniform float lit = 0.0; uniform bool dots = false;
varying float rise;
void vertex(){
	float g = clamp((shown - GATE) / (1.0 - GATE), 0.0, 1.0); rise = smoothstep(0.0, 0.4, g); vec4 v = MODELVIEW_MATRIX * vec4(VERTEX * mix(0.25, 1.0, back(g, 2.4)), 1.0); VERTEX = v.xyz; NORMAL = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec4 c = PROJECTION_MATRIX * v; vec4 near = PROJECTION_MATRIX * vec4(v.xyz * max(1.0 - pull / length(v.xyz), 0.1), 1.0); POSITION = vec4(c.xy, near.z / near.w * c.w, c.w);
}
void fragment(){ vec4 t = texture(skin, UV); ALBEDO = t.rgb * tint.rgb * (dots ? COLOR.rgb : vec3(1.0)) * 1.2; EMISSION = glow * lit; ROUGHNESS = 0.8; ALPHA = rise * there; }
