shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, depth_draw_always, blend_mix;
// Drawn before preview.gdshader: only how near each part is, no colour. So one sees the outside of the building and not its insides through its walls.
void fragment(){ ALBEDO = vec3(0.0); ALPHA = 0.0; }
