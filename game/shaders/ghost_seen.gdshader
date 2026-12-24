shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
// The red outline of the new enemy gate, in front of the shape's own rocks but behind the floating blocks (they hang less than 34 away): so it is never lost (land_ghost.gd).
uniform float shown = 1.0;          // 0..1: how far the land is with putting itself together
float back(float k, float over){ k -= 1.0; return 1.0 + k * k * ((over + 1.0) * k + over); }          // a little too far, then it settles
const float GATE = 0.86;            // when the gate comes: all hexagons lie (ghost_land.gdshader)
uniform float there = 1.0;
varying float rise;
void vertex(){
	float g = clamp((shown - GATE) / (1.0 - GATE), 0.0, 1.0); rise = smoothstep(0.0, 0.4, g); vec4 v = MODELVIEW_MATRIX * vec4(VERTEX * mix(0.25, 1.0, back(g, 2.4)), 1.0); VERTEX = v.xyz; NORMAL = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec4 c = PROJECTION_MATRIX * v, near = PROJECTION_MATRIX * vec4(v.xyz * min(35.5 / length(v.xyz), 1.0), 1.0); POSITION = vec4(c.xy, near.z / near.w * c.w, c.w);
}
void fragment(){ float edge = 1.0 - abs(NORMAL.z); ALBEDO = mix(vec3(0.75, 0.05, 0.02), vec3(1.0, 0.34, 0.14), edge); ALPHA = rise * there * mix(0.40, 0.75, edge); }
