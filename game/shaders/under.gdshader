shader_type spatial;
render_mode unshaded, shadows_disabled;
// The dark ground under grown land: without it the sky shines through the hair-thin gaps between columns (grown.gd).
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
uniform sampler2D land_map : filter_linear, repeat_disable; uniform vec4 land_area;
#include "rise.gdshaderinc"
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec2 u = (wp.xz - land_area.xy) / land_area.zw; vec2 in_ = step(vec2(0.0), u) * step(u, vec2(1.0));
	float mist = mix(1.0, textureLod(land_map, vec2(u.x, 0.5 + clamp(u.y, 0.002, 0.998) * 0.5), 0.0).b, in_.x * in_.y);
	if (rise.z < 50.0) mist = max(mist, smoothstep(-18.0, -9.0, length(wp.xz - rise.xy) - max(rise.z, 0.0) * RISE_PACE));          // not before the land above it has come
	if (mist > 0.7) discard;          // under the mist there is only light
	ALBEDO = mix(vec3(0.030, 0.018, 0.022) * mist_light, mist_color.rgb * mist_light, smoothstep(0.1, 0.9, mist));
}
