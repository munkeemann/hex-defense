// The light of all lanterns, windows and fires (glow.gd), for whoever draws something the sheet of air does not reach (transparent things: water, foam).
global uniform sampler2D glow_map : filter_linear, repeat_disable;
global uniform vec4 glow_area;          // corner x, z, width, 1 / width
global uniform float glow_on;
/// Light that falls on this place in the world; n = which way its surface looks
vec3 glow_at(vec3 p, vec3 n){
	if (glow_on < 0.5) return vec3(0.0);
	vec2 u = (p.xz - glow_area.xy) * glow_area.w; if (max(abs(u.x - 0.5), abs(u.y - 0.5)) > 0.497) return vec3(0.0);
	vec4 g = textureLod(glow_map, u, 0.0); float sum = g.r + g.g + g.b; if (sum < 0.003) return vec3(0.0);
	float s = 0.7 * glow_area.w; vec2 to = vec2(dot(textureLod(glow_map, u + vec2(s, 0.0), 0.0).rgb, vec3(1.0)), dot(textureLod(glow_map, u + vec2(0.0, s), 0.0).rgb, vec3(1.0))) - sum;          // it grows brighter that way: there the flame is
	float up = g.a / sum - 8.0 - p.y; vec3 way = normalize(vec3(to.x / sum * 1.6, clamp(up, -1.2, 1.2) * 0.8 + 0.25, to.y / sum * 1.6) + 1e-4);
	return g.rgb * mix(0.30, 1.0, clamp(dot(n, way) * 0.75 + 0.35, 0.0, 1.0)) * smoothstep(4.5, 1.2, up) * smoothstep(-3.5, -0.8, up);          // a cliff under the lamp is lit only at its brow, a wall over it only at its foot
}
