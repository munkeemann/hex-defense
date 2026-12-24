shader_type spatial;
render_mode cull_back, depth_draw_always, shadows_disabled;
// Glassy crests. INSTANCE_CUSTOM: birth, life, own number, how far it travels (in its own size). The mesh carries the rest (art/waves.py).
#include "water_look.gdshaderinc"
uniform float clock;
varying vec3 wp; varying float foam; varying float thin; varying float up; varying float plain; varying float hide;
void vertex(){
	float a = clamp((clock - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y, 0.0, 1.0); foam = COLOR.r; thin = COLOR.g;
	float rise = smoothstep(0.0, 0.34, a) * (1.0 - smoothstep(0.72, 1.0, a)), curl = smoothstep(0.24, 0.58, a), f = smoothstep(0.16, 0.50, a) * (1.0 - smoothstep(0.80, 0.98, a));
	vec3 v = VERTEX - NORMAL * UV2.x * (UV2.y > 0.5 ? 1.0 - smoothstep(0.40, 0.50, a) * (1.0 - smoothstep(0.80, 0.92, a)) : foam * (1.0 - f * 0.66));           // f = how full the foam is; two thirds of the modelled thickness, so the glassy water shows
	v += (1.0 - curl) * vec3(0.0, UV.y, -UV.x);
	if (UV2.y > 0.5) { float h = clamp((a - 0.40 - COLOR.b * 0.10) / 0.42, 0.0, 1.0); v.y += (h - h * h) * (0.55 + 0.5 * COLOR.b) - 0.03; v.z += 0.22 * (1.0 - h) - 0.06 * h; }
	else { v.y = v.y > 0.0 ? v.y * rise : v.y - (1.0 - rise) * 0.02; v.z -= smoothstep(0.55, 1.0, a) * max(v.y, 0.0) * 0.9; }
	v.y -= 0.08 * foam * (1.0 - smoothstep(0.0, 0.12, f)) * step(UV2.y, 0.5);                                       // foam that has not formed yet stays under water
	v.z -= (a - 0.5) * INSTANCE_CUSTOM.w; if (a <= 0.0 || a >= 1.0) v = vec3(0.0, -9.0, 0.0);
	VERTEX = v; wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz; up = (wp.y - WATER) / length(MODEL_MATRIX[1].xyz); hide = rise;
}
void fragment(){
	vec4 l = land_at(wp.xz); float mist = stones_at(wp.xz).b, d = river_depth(l);
	vec3 deep = river_colour(clamp(d, 0.25, 1.0)), c = mix(deep, vec3(0.02, 0.36, 0.62), smoothstep(0.03, 0.20, up)); c = mix(c, vec3(0.06, 0.46, 0.68), 0.9 * smoothstep(0.42, 1.0, thin) * smoothstep(0.08, 0.24, up));
	float net = exp(-texture(surface, wp.xz * 0.22 + vec2(wp.y, 0.0)).a * 9.0); c += vec3(0.05, 0.28, 0.26) * net * (1.0 - foam) * smoothstep(0.04, 0.16, up);
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0); c = mix(c, vec3(0.45, 0.88, 0.92), edge * 0.35 * (1.0 - foam) * smoothstep(0.10, 0.24, up));
	c = mix(c, vec3(0.20, 0.30, 0.66), 0.55 * eve() * smoothstep(0.03, 0.20, up));          // no neon in the evening
	float white = smoothstep(0.4, 0.6, foam); plain = (1.0 - white) * (1.0 - mist);
	ALBEDO = mix(c, mix(vec3(0.16, 0.50, 0.74), vec3(0.62, 0.86, 0.96), smoothstep(0.35, 0.95, thin + (texture(surface, wp.xz * 1.3).r - 0.5) * 0.5)), white) * (1.0 - mist); EMISSION = mist_color.rgb * mist_light * mist;
	ROUGHNESS = mix(0.35, 0.8, white); SPECULAR = 0.25 * plain; ALPHA = max(white * smoothstep(0.0, 0.03, up) * smoothstep(0.05, 0.55, thin), smoothstep(0.03, 0.22, up) * 0.55 * hide * (1.0 - white)) * smoothstep(0.0, 0.10, l.r) * (1.0 - 0.94 * eve() * smoothstep(42.0, 62.0, -VERTEX.z));       // against the low sun far water is one shining sheet; never over land, also while it rises
}
void light(){
	vec3 lit = mix(LIGHT_COLOR, dot(LIGHT_COLOR, vec3(0.3, 0.5, 0.2)) * vec3(0.92, 1.0, 1.12), 0.6) / PI * ATTENUATION;           // glass keeps its own blue in the evening sun
	 float n = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += lit * (clamp(n * 0.7 + 0.3, 0.0, 1.0) + plain * thin * (0.12 + 0.35 * pow(clamp(dot(VIEW, -LIGHT) * 0.5 + 0.5, 0.0, 1.0), 3.0)));      // the thin top lets the light through
	SPECULAR_LIGHT += lit * pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 160.0) * plain * 1.2 * smoothstep(0.08, 0.22, up);      // only the raised part shines, or a low sun leaves a smudge beside the crest
}
