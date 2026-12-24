shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// Falling water. UV.x = across (-1..1), UV.y = way travelled in units; UV2.x = 0 at the lip, 1 at the foot (below 0 = still on the flat); UV2.y = half the width.
global uniform float night_amount;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform float veil = 0.0;              // 1 = the thin white sheet in front
varying float lit;
void fragment(){
	float u = UV.x * UV2.y, v = UV.y, f = clamp(UV2.x, 0.0, 1.0), t = TIME; vec2 lane = vec2(u * 0.16 + veil * 0.43, 0.0);
	float a = texture(surface, vec2(u * 0.20 + veil * 0.4, v * 0.030 - t * 0.17)).r, b = texture(surface, vec2(u * 0.62 + 0.3, v * 0.042 - t * 0.26)).r, d = texture(surface, vec2(u * 1.25 + 0.1, v * 0.075 - t * 0.38 + 0.4)).r, w = a * 0.40 + b * 0.36 + d * 0.24;
	float white = smoothstep(0.55, 0.63, w + 0.16 * smoothstep(0.10, 0.0, abs(UV2.x - 0.02)) + 0.26 * smoothstep(0.62, 1.0, f) + 0.10 * veil);
	vec3 c = mix(vec3(0.045, 0.27, 0.50), vec3(0.16, 0.60, 0.80), smoothstep(0.30, 0.52, w)); c = mix(c, vec3(0.62, 0.88, 0.97), smoothstep(0.44, 0.52, w)); c = mix(c, vec3(0.97, 0.99, 1.0), white);
	float eve = smoothstep(0.24, 0.42, night_amount) * smoothstep(0.60, 0.50, night_amount); c = mix(c, mix(vec3(0.10, 0.17, 0.52), vec3(0.50, 0.62, 1.05), smoothstep(0.36, 0.66, w)), 0.80 * eve);          // in the evening the wall it falls down lies in shade: blue, not white
	float rag = texture(surface, vec2(v * 0.10 - t * 0.55, 0.5 + 0.23 * sign(UV.x) + veil * 0.2)).r, side = 1.0 - abs(UV.x) - rag * 0.16 * (0.4 + f), e = smoothstep(0.0, 0.05 + fwidth(UV.x), side);
	ALPHA = e * mix(mix(0.90, 0.97, white), white * 0.62 * smoothstep(0.02, 0.2, f), veil) * smoothstep(0.0, 0.6, UV.y - rag * 0.3) * smoothstep(1.03, 0.97, UV2.x);
	ALBEDO = c; EMISSION = c * vec3(0.7, 1.0, 1.25) * mix(0.17, 0.06, night_amount); ROUGHNESS = 0.35; SPECULAR = 0.4;
}
void light(){ DIFFUSE_LIGHT += LIGHT_COLOR / PI * (LIGHT_IS_DIRECTIONAL ? mix(0.45, 1.0, ATTENUATION) : ATTENUATION) * clamp(dot(NORMAL, LIGHT) * 0.35 + 0.65, 0.0, 1.0); }
