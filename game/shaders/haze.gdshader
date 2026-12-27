shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The air of the valley, one sheet over everything solid: far ridges sink into it, it glows around the sun (or the moon) in the notch. The sky brings its own.
// It is also where the light of lanterns, windows and fires falls on the land (glow.gd): every solid thing is drawn already, so one sheet lights them all.
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest, repeat_disable;
#include "glow.gdshaderinc"
#include "air.gdshaderinc"
#include "focus.gdshaderinc"
uniform vec3 sun_at = vec3(0.0, 0.0, -1.0);      // toward the disc as it is DRAWN, not the lamp
uniform vec3 far_tint = vec3(0.7);
uniform vec3 glow_tint = vec3(1.0, 0.7, 0.4);
uniform vec3 veil_tint = vec3(0.85, 0.34, 0.22);  // what the walls beside the disc fade into: rose, the gold is only the light itself
uniform float eve = 0.0;                        // 1 = sunset: the valley floor stays clear and turns gold, not rose
uniform float thick = 0.004;
uniform float begin = 30.0;                      // clear air up to here
uniform float corners = 0.12;                    // the lower corners sink a little, as in the picture
uniform float bloom = 0.0;                       // light spilling over what stands before the disc
uniform float moon = 0.0;                        // 1 = full night: the low land lies in teal shade, what is high stands in the moon
uniform float depths = 0.0;                      // by day: low ground a step deeper and cooler than what is high
void vertex(){ POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
void fragment(){
	float d = texture(depth_tex, SCREEN_UV).r; vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, max(d, 1e-5), 1.0); vec3 p = q.xyz / q.w; float far = length(p);
	vec3 way = normalize(mat3(INV_VIEW_MATRIX) * p); float solid = step(1e-5, d), y = CAMERA_POSITION_WORLD.y + way.y * far, k = 1.0 - dot(way, sun_at); vec3 wp = CAMERA_POSITION_WORLD + way * far;
	vec3 c = textureLod(screen_tex, SCREEN_UV, 0.0).rgb; if (!(c.r + c.g + c.b < 10000.0)) c = vec3(0.0);          // an invalid number from some solid thing's shader: one dark dot, or the bloom makes a white ball of it (see-through things are drawn later and pass by here)
	float clear_ = 1.0;          // over the road the night air is clear
	if (solid > 0.5) {
		float high = smoothstep(-0.4, 7.0, y), flame = moon * smoothstep(0.95, 1.7, c.r); vec3 here = focus_way(wp.xz); vec3 day = c;          // by night only what burns is so bright: lamps, windows, torches keep their fire
		c *= mix(vec3(1.0), mix(vec3(0.95, 0.97, 1.0), vec3(1.05, 1.03, 1.0), high), depths) * mix(vec3(1.0), vec3(1.24, 1.06, 0.80), eve * 0.8);          // the last hour before the horn is golden
		if (depths > 0.0) {          // by day the light lies on the road, the castle and what is built; away from them the land is calmer, cooler and a step darker, and what is pale there (snow, bare rock) steps back
			float busy = max(here.x, 0.7 * here.y), lit = dot(c, vec3(0.3, 0.5, 0.2)); vec3 quiet = mix(vec3(lit), c, 0.88) * vec3(0.72, 0.81, 0.90) / (1.0 + 2.4 * max(lit - 0.36, 0.0));
			c = mix(c, vec3(lit) * vec3(0.86, 0.99, 1.24), 0.80 * (1.0 - busy) * smoothstep(0.24, 0.48, lit) * smoothstep(0.80, 0.42, (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / lit));          // snow is cool and white, not the colour of sand
			quiet = mix(vec3(lit), c, 0.88) * vec3(0.72, 0.81, 0.90) / (1.0 + 2.0 * max(lit - 0.40, 0.0));
			c = mix(c, mix(quiet, c * vec3(1.22, 1.13, 0.98) / (1.0 + 0.35 * max(lit - 0.75, 0.0)), busy), depths);
		}
		if (moon > 0.0) {          // deep teal shade low down, moonlight on what is high; grass gives up its green, pale snow and ice step back
			vec3 m = c * mix(vec3(0.28, 0.43, 0.60), vec3(0.50, 0.68, 0.84), high); m.b += 0.42 * max(m.g - m.b, 0.0); float cold = smoothstep(0.05, 0.45, (c.b - c.r) / max(c.b, 1e-3));
			m *= mix(1.16, 1.44, here.x);          // the moon stands over the road: there the middle tones are clear on a small picture too
			m *= 1.0 + 0.95 * smoothstep(0.045, 0.0, dot(m, vec3(0.3, 0.5, 0.2)));          // the deepest shade keeps its hexagons, on a Deck in daylight too
			m *= 1.0 - mix(0.60, 0.52, here.x) * cold; m /= 1.0 + 12.0 * cold * max(dot(m, vec3(0.3, 0.5, 0.2)) - 0.07, 0.0); m = mix(m, vec3(m.r * 0.90, mix(m.g, m.b, 0.16), m.b * 0.76), cold);          // rock and ice stand in teal, not in cobalt
			float off = outland(here.xy);          // what is far from road and towers sinks back, nearly all in one tone, so that these are islands of light in it
			m = mix(m, vec3(0.30, 0.95, 1.15) * mix(0.078, dot(m, vec3(0.3, 0.5, 0.2)), 0.60), 0.72 * off);
			c = mix(c, m, moon * (1.0 - flame));
		}
		vec3 dx = dFdx(wp), dy = dFdy(wp), n = normalize(cross(dy, dx) + 1e-6); if (dot(n, way) > 0.0) n = -n;
		vec3 warm_ = glow_at(wp, n); warm_ /= 1.0 + 0.55 * dot(warm_, vec3(0.6, 0.6, 0.0)) * (1.0 + 2.5 * dot(day, vec3(0.3, 0.5, 0.2))); float pale_ = moon * here.z; warm_ = mix(warm_, dot(warm_, vec3(0.5, 0.4, 0.1)) * vec3(1.0, 0.72, 0.42), 0.75 * pale_) * (1.0 - 0.38 * pale_);          // over the road the light of the flames is paler and a step lower: there the enemies keep their own colours, and the road stays bright without being gold
		float grey = dot(day, vec3(0.35, 0.45, 0.2)), blue = moon * smoothstep(0.15, 0.50, (day.b - day.r) / max(day.b, 1e-3));          // blue roofs keep their colour beside a flame
		warm_ *= 1.0 - flame; clear_ -= moon * (0.35 + 0.35 * here.x); c *= 1.0 - 0.55 * (moon - 0.7 * blue) * smoothstep(0.02, 0.55, dot(warm_, vec3(0.6, 0.6, 0.0)));          // where a flame is, the eye no longer sees the moon: amber, not olive
		c += min(mix(day, vec3(grey), moon * 0.42 * (1.0 - blue)), vec3(0.36)) * (1.0 - 0.6 * blue) * warm_ * mix(vec3(0.7), mix(vec3(4.7, 6.4, 7.5), vec3(6.2, 5.0, 2.2), smoothstep(0.0, 0.30, (day.g - max(day.r, day.b)) / max(day.g, 1e-3))), moon);          // a flame gives the land its own colours back: grass turns amber, pale stone cream, so that the red rings of the enemies stay red on the road
	}
	float near = exp(-k * 160.0), wide = exp(-k * 45.0);          // gold only right round the disc, or it would lie as a veil over the heart of the valley; the valley floor stays clear, the far walls stand in rose
	float a = (1.0 - exp(-max(far - begin, 0.0) * thick * mix(mix(0.55, 0.34, eve), 1.0, smoothstep(0.0, 6.0, y)) * mix(1.0, 0.45, smoothstep(11.0, 17.0, y)) * mix(0.22, 1.0, exp(-k * 12.0)) * (1.0 + 0.6 * wide))) * solid * clear_;
	vec2 u = (SCREEN_UV - vec2(0.5, 0.30)) * vec2(1.0, 0.92); c *= 1.0 - corners * smoothstep(0.42, 0.80, length(u)) * step(0.30, SCREEN_UV.y);
	c = mix(c, mix(far_tint, veil_tint * mix(vec3(1.0), vec3(1.22, 1.75, 0.95), eve * smoothstep(5.0, 0.0, y)), clamp(wide * 1.15, 0.0, 1.0)), a);
	c = mix(c, air_fog.rgb, fog_at(wp, CAMERA_POSITION_WORLD) * solid * clear_);
	if (moon > 0.0) {          // the shadows of the night are blue violet and all colours a little stronger, but nothing gets lighter for it
		vec3 Y = vec3(0.2126, 0.7152, 0.0722), v = vec3(0.60, 0.40, 1.90); float l_ = dot(c, Y); float shade = smoothstep(0.17, 0.03, l_) * smoothstep(0.9, 0.0, (c.r - c.b) / max(c.r, 1e-3)); c = mix(c, v / dot(v, Y) * l_, 0.42 * shade * moon);
		c.rg *= mix(vec2(1.0), vec2(1.10, 0.93), moon * smoothstep(0.3, 0.8, (c.g - c.b) / max(c.g, 1e-3)));          // lit grass is amber, not olive
		c = max(mix(vec3(l_), c, 1.0 + 0.10 * moon), vec3(0.0)); c *= l_ / max(dot(c, Y), 1e-4);
	}
	ALBEDO = c + glow_tint * bloom * (0.20 * near + 0.10 * wide * wide) * mix(0.35, 1.0, smoothstep(24.0, 80.0, far)); ALPHA = 1.0;
}
