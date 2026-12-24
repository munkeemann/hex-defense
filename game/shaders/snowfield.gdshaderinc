// The wide country behind the ridges of grown land: snow in long folds that runs from the last pillars up to the mountains and sinks into the light. COLOR: r = snow (1) or low land (0), g = how much of it the mist has taken, b = lee
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform vec4 sun_color : source_color;
global uniform float moon_amount;
global uniform float day_clock;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
#include "rise.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = NORMAL; }
void fragment(){
	float mist = max(COLOR.g, veiled(wp.xz)); 
	vec2 p = wp.xz; float fold = texture(surface, vec2(p.x * 0.030 + p.y * 0.022, p.y * 0.075 - p.x * 0.02)).r * 0.65 + texture(surface, vec2(p.x * 0.09 + p.y * 0.05, p.y * 0.19)).r * 0.35;
	vec3 c = mix(vec3(0.60, 0.67, 0.84), vec3(0.93, 0.94, 0.98), smoothstep(0.30, 0.62, fold)) * mix(0.84, 1.0, COLOR.b); c = mix(vec3(0.16, 0.20, 0.13), c, smoothstep(0.25, 0.7, COLOR.r));
	float low_sun = smoothstep(0.66, 0.40, sun_dir.y) * (1.0 - moon_amount) * smoothstep(0.8, 1.7, sun_color.r), face = smoothstep(-0.10, 0.45, dot(wn, normalize(vec3(0.0, 0.30, -0.9))));
	c *= mix(vec3(1.0), mix(vec3(0.72, 0.66, 0.98), vec3(1.0, 0.80, 0.74), face), low_sun); vec3 warm = vec3(0.40, 0.11, 0.09) * face * low_sun * length(sun_color.rgb) * 0.42 * COLOR.r;
	ALBEDO = c * (1.0 - mist); float t_ = day_clock, n_ = texture(surface, p * 0.011 + vec2(t_ * 0.0011, 0.0)).r * 0.65 + texture(surface, p * 0.031 + vec2(-t_ * 0.0021, t_ * 0.0012)).r * 0.35;          // the same mist as over the low land (mistsea.gdshader)
	EMISSION = mist_color.rgb * mist_light * (0.93 + 0.26 * (n_ - 0.3)) * mist + warm * (1.0 - mist); ROUGHNESS = 0.95; SPECULAR = 0.1;
#ifdef AIRY
	ALPHA = 1.0 - smoothstep(0.72, 0.94, COLOR.g);          // gone before the mesh ends, or its rim shows
#endif
}
void light(){ vec3 l = LIGHT_COLOR / PI * ATTENUATION; l = mix(l, vec3(dot(l, vec3(0.3, 0.5, 0.2))), clamp((l.b - l.r) / max(l.b, 1e-4), 0.0, 1.0) * 0.35); DIFFUSE_LIGHT += l * clamp(dot(NORMAL, LIGHT) * 0.85 + 0.15, 0.0, 1.0); }
