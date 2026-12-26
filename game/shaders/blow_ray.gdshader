shader_type spatial;
render_mode world_vertex_coords, unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The Cathedral's ray of sunlight: a strip between two points that always turns its broad side to the eye. UV.y = 0 at the tower, 1 at the enemy. Thin and pale at first, thick and golden when it is hot.
instance uniform vec3 begin = vec3(0.0);
instance uniform vec3 end = vec3(0.0, 1.0, 0.0);
instance uniform float heat = 0.0;
instance uniform float on = 1.0;
instance uniform float grand = 1.0;          // 1 on level I, half as thick again on level IV
varying float run;
void vertex(){
	vec3 p = mix(begin, end, UV.y), side = normalize(cross(end - begin, CAMERA_POSITION_WORLD - p) + vec3(0.00001)); run = UV.y * distance(begin, end);
	VERTEX = p + side * (UV.x * 2.0 - 1.0) * mix(0.24, 0.78, heat) * grand * mix(0.62, 1.0, UV.y) * mix(0.3, 1.0, on); NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment(){
	float side_ = UV.x * 2.0 - 1.0, x = min(abs(side_), 1.0), core = 1.0 - smoothstep(0.02, mix(0.20, 0.32, heat), x), halo = pow(max(1.0 - x, 0.0), 2.3);
	float beat = fract(run * 0.16 - TIME * 1.7), pulse = smoothstep(0.55, 0.96, beat) * smoothstep(1.0, 0.97, beat), wind = run * 1.25 - TIME * 9.0;          // light runs down it in beats, and two threads wind about it
	float thread = max(smoothstep(0.16, 0.0, abs(side_ - 0.46 * sin(wind))), smoothstep(0.16, 0.0, abs(side_ + 0.46 * sin(wind)))) * mix(0.18, 0.60, heat);
	vec3 gold = mix(vec3(1.0, 0.84, 0.50), vec3(1.0, 0.60, 0.13), heat);
	ALBEDO = gold * halo * mix(0.42, 1.05, heat) * (1.0 + 0.9 * pulse) + mix(vec3(1.0, 0.95, 0.80), vec3(1.0, 0.90, 0.58), heat) * core * mix(0.70, 1.8, heat) * (1.0 + 0.35 * pulse) + gold * thread; ALPHA = on * smoothstep(0.0, 0.05, UV.y);
}
