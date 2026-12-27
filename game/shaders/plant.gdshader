shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Grass, flowers, trees. Vertex colour alpha: 1 = stands still, less = the wind moves it. INSTANCE_CUSTOM.x = how far it is lost in the mist
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
uniform sampler2D land_map : filter_linear, repeat_disable; uniform vec4 land_area;      // landmap.gd
uniform float wind = 0.075;
uniform float wood_reach = 58.0;          // wild trees further from the eye than this are plain ones (fill.gd)
global uniform float night_amount;
#include "rise.gdshaderinc"
#include "brow.gdshaderinc"
varying vec3 wp; varying float mist; varying vec3 vn; varying float high; varying float tree; varying flat int accent;
// The accent colours of the regions (regions.gd), as light in the sun: buttercup, bellflower, poppy, heather, apple blossom, daisy, foxglove, rowan, gold leaf, pale blossom for whole trees
const vec3 ACCENT[10] = vec3[10](vec3(0.95, 0.66, 0.08), vec3(0.36, 0.36, 0.74), vec3(0.88, 0.13, 0.05), vec3(0.42, 0.14, 0.62), vec3(0.92, 0.40, 0.52), vec3(0.92, 0.90, 0.80), vec3(0.78, 0.16, 0.38), vec3(0.88, 0.28, 0.05), vec3(0.72, 0.42, 0.07), vec3(0.74, 0.50, 0.46));
void vertex(){
	accent = int(INSTANCE_CUSTOM.z + 0.5) - 1;
	float num = rise_num(INSTANCE_CUSTOM.x); mist = rise_mist(INSTANCE_CUSTOM.x); if (mist > 0.0) { vec2 u = (MODEL_MATRIX[3].xz - land_area.xy) / land_area.zw; mist = textureLod(land_map, vec2(u.x, 0.5 + clamp(u.y, 0.002, 0.998) * 0.5), 0.0).b; }
	if (mist > 0.0) mist = max(mist, veiled(MODEL_MATRIX[3].xz));
	float up_ = risen(MODEL_MATRIX[3].xz, num, 0.62, 0.42); if (up_ < 1.0) { VERTEX *= max(rise_back(up_, 1.7), 0.0); mist = max(mist, 1.0 - smoothstep(0.0, 0.7, up_)); }          // plants pop up last, when their ground lies still
	tree = smoothstep(0.35, 1.0, VERTEX.y);          // grass is none
	int code = brow_code(max(INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.w)) & 524287; if (code > 0) { vec2 mid = brow_cell(MODEL_MATRIX[3].xz), q = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz - mid; VERTEX.y += brow_dip(code, q, mid) / length(MODEL_MATRIX[1].xyz); }          // stands on the round ground
	float k = 1.0 - COLOR.a; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; high = k;
	float gust = sin(TIME * 0.9 - wp.x * 0.55 + wp.z * 0.30) * 0.5 + 0.5; float flutter = sin(TIME * 3.1 + wp.x * 5.0 + wp.z * 4.0);     // a slow gust rolls over the valley, blades shiver in it
	vec3 push = vec3(0.86, 0.0, -0.5) * (gust * 0.9 + flutter * (0.12 + 0.16 * gust) - 0.25) * wind * k; push.y = -abs(push.x) * 0.25;
	if (INSTANCE_CUSTOM.y < -2.5 && (edge_at.w > 0.5 && length(vec3(MODEL_MATRIX[3].xz - edge_at.xy, edge_at.z)) > wood_reach + (rise_roll(MODEL_MATRIX[3].xz + 3.7) - 0.5) * 7.0) == (INSTANCE_CUSTOM.y > -3.5)) VERTEX = vec3(0.0); else          // -3: the full tree, near the eye, -4: the plain one, further off
	if (INSTANCE_CUSTOM.y > -1.5 && far_off(MODEL_MATRIX[3].xz) == (INSTANCE_CUSTOM.y > -0.5)) VERTEX = vec3(0.0); else          // y = -1: a plain tree that stands only on far land, -2: at every distance
	VERTEX += inverse(mat3(MODEL_MATRIX)) * push; vn = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment(){
	NORMAL = normalize(vn);           // both sides of a blade shade alike
	vec3 raw = COLOR.rgb; float coded = accent < 0 ? 0.0 : smoothstep(0.55, 0.80, 1.0 - raw.g / max(min(raw.r, raw.b), 0.002)) * step(0.004, raw.r); if (coded > 0.0) raw = mix(raw, mix(ACCENT[clamp(accent, 0, 9)], vec3(0.95, 0.90, 0.84), high > 0.0 ? smoothstep(0.60, 0.80, raw.r) * 0.50 : 0.0) * mix(vec3(0.62, 0.50, 0.62), vec3(1.0), clamp(raw.r * 1.4, 0.0, 1.0)) * (0.30 + 0.75 * raw.r), coded); raw = mix(raw, vec3(dot(raw, vec3(0.35, 0.50, 0.15))) * vec3(0.34, 0.42, 0.40), coded * 0.80 * smoothstep(0.55, 0.95, night_amount));          // by night they close and grow dull, for the enemies must stand out. Petals and leaves painted in magenta
	vec3 c = max(raw, vec3(0.10, 0.14, 0.08) * max(raw.r, max(raw.g, raw.b)));          // no wrong bright or black pixel on slivers
	float most = max(c.r, max(c.g, c.b)), stone = step(0.99, COLOR.a) * smoothstep(0.30, 0.18, (most - min(c.r, min(c.g, c.b))) / max(most, 0.01)) * smoothstep(0.55, 0.35, most); c *= mix(vec3(1.0), vec3(2.45, 2.20, 1.62), stone);          // loose rocks have the warm grey of the walls (boulder.gdshaderinc)
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y; if (accent > 18) c = mix(c, vec3(0.62, 0.68, 0.80), (accent == 19 ? 0.80 : 0.40) * smoothstep(accent == 19 ? 0.32 : 0.10, accent == 19 ? 0.74 : 0.50, up));          // snow lies on the boughs
	c *= mix(vec3(1.0), vec3(0.72, 0.80, 1.10), smoothstep(0.20, 0.42, night_amount) * smoothstep(0.62, 0.50, night_amount));          // in the evening woods and tufts stand deep and cool on the golden grass
	ALBEDO = c * (1.0 - mist); EMISSION = mist_color.rgb * mist_light * mist + c * vec3(0.150, 0.118, 0.030) * stone * (1.0 - smoothstep(0.10, 0.60, night_amount)) * (1.0 - mist);
	float moonlit = smoothstep(0.55, 0.80, night_amount) * tree * (1.0 - mist);          // by night the woods are no black mass: the crowns have a cool edge, and a little moon lies on their boughs
	if (moonlit > 0.0) { float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0); EMISSION += moonlit * vec3(0.060, 0.105, 0.190) * (0.10 + 0.42 * smoothstep(0.0, 0.8, up) + 1.30 * edge * smoothstep(-0.3, 0.5, up)); }
	ROUGHNESS = 0.85; SPECULAR = 0.2 * (1.0 - mist);
}
void light(){       // needles and blades let the low sun through: a warm rim against the light
	vec3 l = LIGHT_COLOR / PI * ATTENUATION; float through = pow(clamp(dot(-LIGHT, VIEW), 0.0, 1.0), 2.0) * step(l.b, l.r);
	float beam = smoothstep(0.62, 0.36, sun_dir.y) * step(l.b, l.r) * float(LIGHT_IS_DIRECTIONAL) * (grown > 0.5 ? smoothstep(1.2, 5.0, wp.y) : smoothstep(-2.0, 7.0, abs(wp.x - 35.0) - mix(3.0, 9.5, smoothstep(0.0, 40.0, wp.z)) - (wp.x < 35.0 ? 6.0 : 0.0)) * (1.0 - 0.80 * smoothstep(19.5, 14.5, abs(wp.x - 36.0)) * smoothstep(27.0, 19.0, wp.z))); l *= mix(vec3(1.0), grown > 0.5 ? vec3(0.62, 0.60, 0.80) : wp.x < 35.0 ? vec3(0.62, 0.62, 0.80) : vec3(0.26, 0.26, 0.34), beam);          // the same beam of evening sun as in tile.gdshader
	DIFFUSE_LIGHT += l * (clamp(dot(NORMAL, LIGHT) * 0.80 + 0.20, 0.0, 1.0) + through * vec3(0.30, 0.34, 0.10));
}
