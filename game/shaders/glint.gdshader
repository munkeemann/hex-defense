shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_back;
// The sun and the moon on the river: a broken bright disc and a path of flecks running toward the player. It lies on the same hexagons as the water.
// It belongs to deep, open water: over shallows, beside stepping stones and close to the camera it fades, so the ford and the foes on it stay readable.
uniform vec3 shine_at = vec3(0.0, 0.1, -1.0);        // toward sun or moon as they are drawn, a little higher
uniform vec3 sky_shine = vec3(0.0);
uniform float low = 0.0;
global uniform vec4 sun_color : source_color;
global uniform float moon_amount;
#include "water_look.gdshaderinc"
uniform float power = 1.0;
varying vec3 wp; varying float mist;
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
void vertex(){ VERTEX.y += 0.04; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; mist = INSTANCE_CUSTOM.x; }
void fragment(){
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp), h = normalize(shine_at + v); vec2 slope = h.xz / h.y;       // 0 = this spot mirrors the light straight at the eye
	vec2 way = normalize(INV_VIEW_MATRIX[2].xz + 0.0001), side = vec2(-way.y, way.x), s = vec2(dot(slope, side), dot(slope, way)); vec3 c = vec3(0.0);
	float off = acos(clamp(dot(normalize(v.xz), -normalize(shine_at.xz)), -1.0, 1.0));       // how far (radians) this water lies beside the line to the light
	float path = max(exp(-s.x * s.x / 0.0030 - s.y * s.y / 0.09), low * exp(-off * off / 0.030) * smoothstep(0.52, 0.24, v.y)), sheen = low * smoothstep(0.50, 0.22, v.y) * exp(-off * off / 0.10);
	if (max(path, sheen) > 0.01) {       // most of the river, most of the time, has nothing to do here
		float far = length(CAMERA_POSITION_WORLD - wp), open = mix(0.15, 1.0, smoothstep(0.10, 0.70, river_depth(land_at(wp.xz)))) * mix(0.35, 1.0, smoothstep(0.05, 0.30, stone_far(stones_at(wp.xz).r))) * mix(0.30, 1.0, smoothstep(11.0, 24.0, far));
		vec2 g = vec2(dot(wp.xz, side), dot(wp.xz, way)) * mix(1.7, 1.0, smoothstep(11.0, 24.0, far));       // flecks lie across the line of sight, finer as you come closer
		float a = n2(vec2(g.x * 3.0, g.y * 11.0) + vec2(TIME * 0.22, -TIME * 0.5)), b = n2(vec2(g.x * 7.0, g.y * 23.0) - vec2(TIME * 0.35, TIME * 0.7) + 7.0), w = a * 0.65 + b * 0.35;
		float disc = smoothstep(0.070, 0.045, length(s * vec2(1.0, 0.72) + (vec2(a, b) - 0.5) * vec2(0.10, 0.04))), fleck = smoothstep(1.06 - 0.44 * path, 1.14 - 0.44 * path, w + 0.12);
		c = sun_color.rgb * power * (1.0 - mist) * open * (fleck * path * mix(0.26, 0.16, low) + disc * smoothstep(0.40, 0.54, w) * mix(0.15, 0.20, low) + path * mix(0.06, 0.10, low));
		if (sheen > 0.01) { float long_ = n2(vec2(g.x * 0.55 + 3.0, g.y * 2.1 - TIME * 0.12)) * 0.65 + n2(vec2(g.x * 1.3, g.y * 4.3 - TIME * 0.20)) * 0.35, wave = mix(0.78, 1.10, smoothstep(0.25, 0.70, long_)), to = smoothstep(0.42, 0.24, v.y); c += mix(sky_shine, vec3(1.0, 0.66, 0.36), to * 0.75) * sheen * wave * mix(0.42, 1.05, to) * (1.0 - mist); }
	}
	ALBEDO = c;
}
