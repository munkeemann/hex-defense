shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The air of the valley, one sheet over everything solid: far ridges sink into it, it glows around the sun (or the moon) in the notch. The sky brings its own.
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec3 sun_at = vec3(0.0, 0.0, -1.0);      // toward the disc as it is DRAWN, not the lamp
uniform vec3 far_tint = vec3(0.7);
uniform vec3 glow_tint = vec3(1.0, 0.7, 0.4);
uniform vec3 veil_tint = vec3(0.85, 0.34, 0.22);  // what the walls beside the disc fade into: rose, the gold is only the light itself
uniform float eve = 0.0;                        // 1 = sunset: the valley floor stays clear and turns gold, not rose
uniform float thick = 0.004;
uniform float begin = 30.0;                      // clear air up to here
uniform float corners = 0.12;                    // the lower corners sink a little, as in the picture
uniform float bloom = 0.0;                       // light spilling over what stands before the disc
void vertex(){ POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
void fragment(){
	float d = texture(depth_tex, SCREEN_UV).r; vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, max(d, 1e-5), 1.0); vec3 p = q.xyz / q.w; float far = length(p);
	vec3 way = normalize(mat3(INV_VIEW_MATRIX) * p); float solid = step(1e-5, d), y = CAMERA_POSITION_WORLD.y + way.y * far, k = 1.0 - dot(way, sun_at);
	float near = exp(-k * 160.0), wide = exp(-k * 45.0);          // gold only right round the disc, or it would lie as a veil over the heart of the valley; the valley floor stays clear, the far walls stand in rose
	float a = (1.0 - exp(-max(far - begin, 0.0) * thick * mix(mix(0.55, 0.34, eve), 1.0, smoothstep(0.0, 6.0, y)) * mix(1.0, 0.45, smoothstep(11.0, 17.0, y)) * mix(0.22, 1.0, exp(-k * 12.0)) * (1.0 + 0.6 * wide))) * solid;
	ALBEDO = mix(far_tint, veil_tint * mix(vec3(1.0), vec3(1.22, 1.75, 0.95), eve * smoothstep(5.0, 0.0, y)), clamp(wide * 1.15, 0.0, 1.0)) * a + glow_tint * bloom * (0.20 * near + 0.10 * wide * wide) * mix(0.35, 1.0, smoothstep(24.0, 80.0, far));
	vec2 u = (SCREEN_UV - vec2(0.5, 0.30)) * vec2(1.0, 0.92); ALPHA = max(a, 1.0 - (1.0 - a) * (1.0 - corners * smoothstep(0.42, 0.80, length(u)) * step(0.30, SCREEN_UV.y)));
}
