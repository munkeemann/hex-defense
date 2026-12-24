shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The Cathedral's ray of sunlight: a strip between two points that always turns its broad side to the eye. UV.y = 0 at the tower, 1 at the enemy. Thin and pale at first, thick and golden when it is hot.
instance uniform vec3 begin = vec3(0.0);
instance uniform vec3 end = vec3(0.0, 1.0, 0.0);
instance uniform float heat = 0.0;
instance uniform float on = 1.0;
varying float run;
void vertex(){
	vec3 p = mix(begin, end, UV.y), side = normalize(cross(end - begin, CAMERA_POSITION_WORLD - p) + vec3(0.00001)); run = UV.y * distance(begin, end);
	VERTEX = p + side * (UV.x * 2.0 - 1.0) * mix(0.17, 0.66, heat) * mix(0.62, 1.0, UV.y) * mix(0.3, 1.0, on); NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment(){
	float x = min(abs(UV.x * 2.0 - 1.0), 1.0), core = 1.0 - smoothstep(0.02, mix(0.20, 0.36, heat), x), halo = pow(max(1.0 - x, 0.0), 2.3), flow = 0.92 + 0.08 * sin(run * 2.6 - TIME * 7.0);
	vec3 gold = mix(vec3(1.0, 0.84, 0.50), vec3(1.0, 0.60, 0.13), heat);
	ALBEDO = (gold * halo * mix(0.38, 1.05, heat) + mix(vec3(1.0, 0.95, 0.80), vec3(1.0, 0.90, 0.58), heat) * core * mix(0.55, 1.9, heat)) * flow; ALPHA = on * smoothstep(0.0, 0.05, UV.y);
}
