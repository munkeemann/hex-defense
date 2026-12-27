shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, shadows_disabled, cull_disabled;
// Sun and moon in the river while one plays (shine.gd): the moon as a disc with tonight's phase, torn into strips by the waves, with a path of flecks; by day only the path, warm and sparkling.
// It lies on the water, so the banks hide it. It keeps to deep open water: fords, shallows and stepping stones stay as they are, for there the enemies walk.
#include "water_look.gdshaderinc"
#include "air.gdshaderinc"
#include "moon.gdshaderinc"
uniform vec3 light_at = vec3(0.0, 0.7, -0.7);        // toward the light, as it seems to stand
uniform float power = 1.0;
uniform float night = 0.0;
uniform float gold = 0.0;                             // 1 = the last hour of the day
uniform float lit = 1.0;                              // a sickle has a fainter path than the full moon
const float WIDE = 0.0542;                            // tan of Shine.WIDE
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){
	vec3 v = normalize(wp - CAMERA_POSITION_WORLD), r = vec3(v.x, -v.y, v.z), across = normalize(vec3(-light_at.z, 0.0, light_at.x)), above = cross(across, light_at); vec2 q = vec2(dot(r, across), dot(r, above)) / (max(dot(r, light_at), 0.1) * WIDE);       // where in the mirrored disc: -1..1, up is up in the sky, down in the picture
	float path = exp(-q.x * q.x / mix(1.3, 0.95, night) - q.y * q.y / mix(11.0, 5.0, night)); vec3 c = vec3(0.0); float over = 0.0;          // light that is added, and how much of the water it covers: gold only added to green water would be white
	if (path > 0.012) {
		vec2 p = wp.xz, g = vec2(dot(p, across.xz), dot(p, vec2(-across.z, across.x)));
		float open = smoothstep(0.16, 0.62, river_depth(land_at(p))) * smoothstep(0.06, 0.32, stone_far(stones_at(p).r)) * (1.0 - stones_at(p).b);
		float swell = texture(surface, g * vec2(0.050, 0.17) + TIME * vec2(0.006, 0.020)).r - 0.5, chop = texture(surface, g * vec2(0.13, 0.52) - TIME * vec2(0.010, 0.045)).r - 0.5, fine = texture(surface, g * vec2(0.42, 1.55) + TIME * vec2(0.03, 0.10)).r;
		float strip = texture(surface, g * vec2(0.075, 0.62) + TIME * vec2(-0.012, 0.060)).r;          // long flat waves across the view
		if (night > 0.5) {
			float near = smoothstep(-0.35, 0.85, q.y); vec2 m = q + vec2(swell * 0.36 + chop * 0.24, chop * 0.18); float d = length(m), disc = smoothstep(1.04 + 0.16 * near, 0.90 - 0.42 * near, d),          // the edge nearer to us dissolves
				 sea = d < 1.1 ? moon_seas(m) : 0.0, sunny = moon_lit(m) * disc;
			float torn = mix(0.25, 1.0, smoothstep(0.20, 0.46, strip + 0.06 * smoothstep(0.9, 0.0, abs(q.y))));          // the troughs of the waves mirror the dark sky
			c = mix(vec3(0.66, 0.70, 0.66), vec3(0.24, 0.36, 0.52), sea * 0.85) * sunny * torn * 0.62 + vec3(0.05, 0.09, 0.15) * disc * (1.0 - sunny) * torn; over = sunny * torn * 0.25;
			float fleck = smoothstep(0.60, 0.74, fine * 0.55 + strip * 0.45 + 0.14 * path) * path * (1.0 - disc); c += vec3(0.42, 0.55, 0.72) * lit * (fleck * 0.62 + path * (1.0 - disc) * 0.045);
		} else {
			float field = path * smoothstep(0.30, 0.62, strip + chop * 0.4), fleck = smoothstep(0.66, 0.78, fine * 0.60 + strip * 0.40 + 0.16 * path);
			over = min(fleck * path * 0.95 + field * path * 0.34, 0.9); c = mix(vec3(1.22, 0.86, 0.30), vec3(1.20, 0.56, 0.17), gold) * over;
		}
		vec3 seen = far_air(vec3(0.0), wp, CAMERA_POSITION_WORLD); float clear = open * (far_air(vec3(1.0), wp, CAMERA_POSITION_WORLD) - seen).g; c *= clear; over *= clear;
	}
	ALBEDO = c * power; ALPHA = over * power; PREMUL_ALPHA_FACTOR = 1.0;
}
