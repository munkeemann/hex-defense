shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Grass, flowers, trees. Vertex colour alpha: 1 = stands still, less = the wind moves it. INSTANCE_CUSTOM.x = how far it is lost in the mist
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
uniform sampler2D land_map : filter_linear, repeat_disable; uniform vec4 land_area;      // landmap.gd
uniform float wind = 0.075;
global uniform float night_amount;
#include "rise.gdshaderinc"
varying vec3 wp; varying float mist; varying vec3 vn; varying float high;
void vertex(){
	float num = rise_num(INSTANCE_CUSTOM.x); mist = rise_mist(INSTANCE_CUSTOM.x); if (mist > 0.0) { vec2 u = (MODEL_MATRIX[3].xz - land_area.xy) / land_area.zw; mist = textureLod(land_map, vec2(u.x, 0.5 + clamp(u.y, 0.002, 0.998) * 0.5), 0.0).b; }
	if (mist > 0.0) mist = max(mist, veiled(MODEL_MATRIX[3].xz));
	float up_ = risen(MODEL_MATRIX[3].xz, num, 0.62, 0.42); if (up_ < 1.0) { VERTEX *= max(rise_back(up_, 1.7), 0.0); mist = max(mist, 1.0 - smoothstep(0.0, 0.7, up_)); }          // plants pop up last, when their ground lies still
	float k = 1.0 - COLOR.a; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; high = k;
	float gust = sin(TIME * 0.9 - wp.x * 0.55 + wp.z * 0.30) * 0.5 + 0.5; float flutter = sin(TIME * 3.1 + wp.x * 5.0 + wp.z * 4.0);     // a slow gust rolls over the valley, blades shiver in it
	vec3 push = vec3(0.86, 0.0, -0.5) * (gust * 0.9 + flutter * (0.12 + 0.16 * gust) - 0.25) * wind * k; push.y = -abs(push.x) * 0.25;
	if (INSTANCE_CUSTOM.y > -1.5 && far_off(MODEL_MATRIX[3].xz) == (INSTANCE_CUSTOM.y > -0.5)) VERTEX = vec3(0.0); else          // y = -1: a plain tree that stands only on far land, -2: at every distance
	VERTEX += inverse(mat3(MODEL_MATRIX)) * push; vn = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment(){
	NORMAL = normalize(vn);           // both sides of a blade shade alike
	vec3 c = max(COLOR.rgb, vec3(0.10, 0.14, 0.08) * max(COLOR.r, max(COLOR.g, COLOR.b)));          // no wrong bright or black pixel on slivers
	c *= mix(vec3(1.0), vec3(0.72, 0.80, 1.10), smoothstep(0.20, 0.42, night_amount) * smoothstep(0.62, 0.50, night_amount));          // in the evening woods and tufts stand deep and cool on the golden grass
	ALBEDO = c * (1.0 - mist); EMISSION = mist_color.rgb * mist_light * mist;
	ROUGHNESS = 0.85; SPECULAR = 0.2 * (1.0 - mist);
}
void light(){       // needles and blades let the low sun through: a warm rim against the light
	vec3 l = LIGHT_COLOR / PI * ATTENUATION; float through = pow(clamp(dot(-LIGHT, VIEW), 0.0, 1.0), 2.0) * step(l.b, l.r);
	float beam = smoothstep(0.62, 0.36, sun_dir.y) * step(l.b, l.r) * float(LIGHT_IS_DIRECTIONAL) * (grown > 0.5 ? smoothstep(1.2, 5.0, wp.y) : smoothstep(-2.0, 7.0, abs(wp.x - 35.0) - mix(3.0, 9.5, smoothstep(0.0, 40.0, wp.z)) - (wp.x < 35.0 ? 6.0 : 0.0)) * (1.0 - 0.80 * smoothstep(19.5, 14.5, abs(wp.x - 36.0)) * smoothstep(27.0, 19.0, wp.z))); l *= mix(vec3(1.0), grown > 0.5 ? vec3(0.62, 0.60, 0.80) : wp.x < 35.0 ? vec3(0.62, 0.62, 0.80) : vec3(0.26, 0.26, 0.34), beam);          // the same beam of evening sun as in tile.gdshader
	DIFFUSE_LIGHT += l * (clamp(dot(NORMAL, LIGHT) * 0.80 + 0.20, 0.0, 1.0) + through * vec3(0.30, 0.34, 0.10));
}
