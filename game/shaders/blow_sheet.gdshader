shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A thin sheet on exactly the hexagons a tower strikes (Fx.kit): a wave of light runs over it from the blow outwards. UV.x = 1 in the middle of a hexagon, 0 at its rim.
instance uniform vec3 from = vec3(0.0);                 // where it begins, in the world
instance uniform vec4 tint : source_color = vec4(1.0);  // its colour; a = how strong
instance uniform float front = 0.0;                     // how far it has come
instance uniform float band = 1.0;                      // how broad it is
instance uniform float tail = 0.0;                      // how much of the ground behind it goes on glowing
varying vec3 at;
void vertex(){ at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 r = at.xz - from.xz; float d = length(r) + 0.10 * sin(atan(r.y, r.x) * 9.0 + from.x * 5.0);
	float crest = (1.0 - smoothstep(front - 0.12, front + 0.10, d)) * mix(smoothstep(front - band, front, d), 1.0, tail);
	ALBEDO = tint.rgb; ALPHA = tint.a * crest * mix(0.62, 1.0, UV.x);
}
