shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A strip of light along a line: the wake of a bolt, the thrust of a pike. The mesh holds the line twice (UV.x = 0 and 1), NORMAL = which way it runs, UV.y = how far along (0..1).
instance uniform vec4 tint : source_color = vec4(1.0);
instance uniform float width = 0.1;
instance uniform float head = 1.0;          // so far along it has come
instance uniform float tail = 0.5;          // and so much of the line behind it is still seen
void vertex(){
	vec3 side = cross(NORMAL, CAMERA_POSITION_WORLD - VERTEX); VERTEX += normalize(side + vec3(0.00001)) * (UV.x * 2.0 - 1.0) * width; NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment(){
	float a = clamp((UV.y - head + tail) / tail, 0.0, 1.0) * (1.0 - smoothstep(head - 0.01, head + 0.02, UV.y)), x = min(abs(UV.x * 2.0 - 1.0), 1.0);
	ALBEDO = tint.rgb * (pow(max(1.0 - x, 0.0), 1.6) + 1.0 - smoothstep(0.0, 0.35, x)); ALPHA = tint.a * a * a;
}
