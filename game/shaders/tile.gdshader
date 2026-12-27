shader_type spatial;
render_mode cull_back;
// Vertex colours, given life by place in the world (never by hexagon): turf in two close greens with brush strokes leaning in the wind, warm and cool rock, wet banks.
// INSTANCE_CUSTOM: x = how far it is lost in the mist, y = 1 for road and stairs, z = 1 for the earth inside a column (what shows in the seams), or the heights of a snow or ice hexagon's six corners, four bits each (high.gd), w = 1 for turf of any tint, -0.25 brown rock: tops, and walls of earth, -1 hewn granite, -2 snow, -3 ice (high.gd). A top of rock (Board.slab_mesh) has in z which of its edges run on into a neighbour: 64 + one bit each, + 128 if it is layered.
// Vertex alpha 0 = keeps its own colour (moss) above the water, and is a bed of gravel below it.
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
uniform sampler2D land_map : filter_linear, repeat_disable; uniform vec4 land_area;      // landmap.gd
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;       // art/surface.py
uniform sampler2D snowy : filter_linear_mipmap_anisotropic, repeat_enable;       // art/stone.py: drifts, ripples and tracks in the snow, a = where stone shows through
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;       // the same: round pebbles, a = short painted grass
global uniform float night_amount;
const float WATER = -0.28;
#include "rise.gdshaderinc"
#include "stone.gdshaderinc"
#include "brow.gdshaderinc"
#include "boulder.gdshaderinc"
#include "focus.gdshaderinc"
varying float mist; varying vec3 wp; varying vec3 wn; varying vec3 lp; varying float wet; varying float swell; varying flat vec3 kind; varying vec3 brow; varying float deep_down; varying float foot_up; varying float thaw; varying vec3 plain;          // brow.x = 1 for a top (Board.top_mesh), y = how far over the brow one is there, z = 1 on the bank of a step of one level; deep_down, foot_up: on a wall, how far below the grass and above the foot; plain: the place on it before the stones were pushed out; thaw: on snow, 1 where earth without snow goes on at the same height
float drift(vec2 p){          // the same as High.drift
	 p = vec2(p.x * 0.8 + p.y * 0.6, p.y * 0.8 - p.x * 0.6) * vec2(0.52, 1.05); p += 0.8 * sin(p.yx * 0.61 + vec2(1.3, 4.1)); return 0.5 + 0.27 * sin(p.x + 0.7 * sin(p.y * 0.8)) + 0.23 * sin(p.y * 1.13 + 1.7); }          // snow as the wind left it, 0 to 1
vec2 hash2(vec2 p){ return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
bool slab(vec3 k){ return k.y > 63.5 && k.z > -1.1 && k.z < -0.1; }
bool crag(float w){ return w < -1.1 && w > -1.45; }          // the side of a raised hexagon (Board.side): -1.12 below grass, -1.2 below bare rock, -1.3 below a table top, -1.4 below snow
float edge_of(vec2 p, int on){          // 1 at a side that does not go on into a neighbour of the same rock, 0 from half a hexagon away
	float d = 9.0; for (int k = 0; k < 6; k++) if ((on >> k & 1) == 0) { float a = float(k) * PI / 3.0; vec2 e = vec2(cos(a), sin(a)), f = vec2(cos(a + PI / 3.0), sin(a + PI / 3.0)) - e; d = min(d, length(p - e - f * clamp(dot(p - e, f), 0.0, 1.0))); }
	return smoothstep(0.55, 0.0, d); }
void vertex(){
	int code = brow_code(INSTANCE_CUSTOM.y); bool paved = brow_paved(code); code &= 524287; vec2 mid = MODEL_MATRIX[3].xz; brow = vec3(0.0); plain = vec3(0.0); deep_down = 0.0; foot_up = 9.0; vec3 bent = vec3(0.0);
	bool gone = (INSTANCE_CUSTOM.y < 2.65 || INSTANCE_CUSTOM.y > float(BROW_MARK) - 0.5) && far_off(mid);          // there the plain column stands (far.gdshader); stairs and stepping stones are drawn at every distance
	if (crag(INSTANCE_CUSTOM.w) && int(INSTANCE_CUSTOM.z + 0.5) % 32 > 0) { vec2 n = -normalize(MODEL_MATRIX[2].xz); if (dot(normalize(CAMERA_POSITION_WORLD.xz - mid - n), n) < -0.55) gone = true; }          // the back of a high wall is never seen: nothing is reckoned for it
	if (gone) { code = 0; NORMAL = vec3(0.0, 1.0, 0.0); } else if (crag(INSTANCE_CUSTOM.w)) {          // one side of a raised hexagon (Board.side): hangs from the round brow, and further down what a point does depends on its place in the world alone, so neighbours always meet. Custom z: Board.side_code
		int z = int(INSTANCE_CUSTOM.z + 0.5), part = z & 31; float from = part == 0 ? 0.0 : 2.1 * float(part) - 1.4, r = from - VERTEX.y, top = MODEL_MATRIX[3].y + from; vec2 n = -normalize(MODEL_MATRIX[2].xz), e = normalize(MODEL_MATRIX[0].xz) * VERTEX.x + n * BROW_IN;
		int d = int(floor(mod(atan(n.y, n.x) / 1.0471976 + 8.0, 6.0))); bool next = dot(e, vec2(-n.y, n.x)) > 0.0; float third = float(next ? z >> 15 & 31 : z >> 10 & 31) * 0.7; int here = brow_kind(code, d); bool far_ = here == 2 && brow_kind(code, next ? (d + 1) % 6 : (d + 5) % 6) == 2; float low = here == 1 || here == 5 ? 1.0 : 0.0;
		vec4 b; vec2 inn = brow_in(code, e, mid, d, b), hang = brow_push(code, e, d); float y0 = brow_y(b), y = code > 0 && r < 0.7 ? mix(y0, -0.7, r / 0.7) : -r;
		vec2 way = r < third - 0.02 ? normalize(e) : normalize(n * 1.7320508 - BROW_ENDS[next ? d : (d + 5) % 6]); way = normalize(mix(n, way, smoothstep(0.25, 0.5, abs(VERTEX.x))));          // at its ends it goes the middle way between this wall and the next: outward where the next one turns away, into the nook where that one comes toward us
		plain = vec3(mid.x + e.x, top + y, mid.y + e.y); vec2 q = mix(inn, e, far_ ? smoothstep(0.55, 1.35, -y) : smoothstep(0.20, 0.70, -y)) + hang + way * boulder_out(plain) * smoothstep(0.0, 0.30, y0 - y) * (1.0 - low);
		deep_down = y0 - y; foot_up = float(z >> 5 & 31) * 0.7 + y; brow.z = low; NORMAL = vec3(dot(way, normalize(MODEL_MATRIX[0].xz)), 0.0, dot(way, normalize(MODEL_MATRIX[2].xz)));
		VERTEX = vec3(dot(q, normalize(MODEL_MATRIX[0].xz)), top + y - MODEL_MATRIX[3].y, dot(q, normalize(MODEL_MATRIX[2].xz)));
	} else if (UV2.y > 0.5) {          // a top
		brow.x = 1.0;
		if (code > 0) { int d = brow_side(VERTEX.xz); vec4 b; vec2 q = brow_in(code, VERTEX.xz, mid, d, b); bent = brow_normal(code, q, mid, d, b); brow.y = sqrt(min(b.x, 1.0)) * step(0.0001, b.y); VERTEX.xz = q + brow_push(code, VERTEX.xz, d); VERTEX.y += brow_y(b); if (b.z > 0.0) bent = normalize(bent * vec3(0.62, 1.0, 0.62)); NORMAL = bent; }          // a low bank is grass that swells, no edge: it takes the light more gently than it is steep
	} else if (code > 0) { mid = brow_cell(mid); vec2 q = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz - mid; VERTEX.y += brow_dip(code, q, mid) / length(MODEL_MATRIX[1].xyz); }          // whatever lies on it bends with it
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float num = rise_num(INSTANCE_CUSTOM.x); mist = rise_mist(INSTANCE_CUSTOM.x); if (mist > 0.0) { vec3 side = normalize(MODEL_NORMAL_MATRIX * NORMAL); vec2 u = (wp.xz - side.xz * smoothstep(0.7, 0.3, side.y) * (grown > 0.5 ? 0.0 : 0.8) - land_area.xy) / land_area.zw; mist = textureLod(land_map, vec2(u.x, 0.5 + clamp(u.y, 0.002, 0.998) * 0.5), 0.0).b; }          // the mist thickens smoothly, not hexagon by hexagon; a wall belongs to its own hexagon, or low mist would bleach the ridge behind it
	 kind = vec3(INSTANCE_CUSTOM.y > float(BROW_MARK) - 0.5 ? (paved ? 2.6 : 0.0) : INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.zw);
	 wn = normalize(mat3(MODEL_MATRIX) * NORMAL); lp = VERTEX; swell = 0.0;
	if (mist > 0.0 && grown > 0.5 && NORMAL.y < 0.5) mist = wall_mist(textureLod(land_map, vec2((MODEL_MATRIX[3].x - land_area.x) / land_area.z, 0.5 + clamp((MODEL_MATRIX[3].z - land_area.y) / land_area.w, 0.002, 0.998) * 0.5), 0.0).b, mist, wp.y);
	if (mist > 0.0) mist = max(grown > 0.5 ? low_mist(mist, wp.y) : mist, veiled(wp.xz));
	float up_ = risen(MODEL_MATRIX[3].xz, num, 0.0, 0.52); if (up_ < 1.0) { float low = -3.4, k = rise_back(up_, 0.55); VERTEX.y += (mix(low, wp.y, k) - wp.y) / length(MODEL_MATRIX[1].xyz); wp.y = mix(low, wp.y, k); mist = max(mist, 1.0 - smoothstep(0.0, 0.55, up_)); }
	thaw = 0.0; if (brow.x > 0.5 && kind.z < -1.5 && kind.z > -2.5) {          // snow does not end at the side of a hexagon: toward bare earth it thins out in patches
		int bits = int(kind.y + 0.5), k = int(floor(mod(atan(lp.z, lp.x) / (PI / 3.0) + 6.0, 6.0))); float a = float(k) * PI / 3.0; vec2 e = vec2(cos(a), sin(a)), f = vec2(cos(a + PI / 3.0), sin(a + PI / 3.0)); float u = clamp((lp.x * f.y - lp.z * f.x) / 0.8660254, 0.0, 1.0), v = clamp((e.x * lp.z - e.y * lp.x) / 0.8660254, 0.0, 1.0);
		for (int i = 0; i < 2; i++) { int j = (k + i) % 6, l = (j + 5) % 6, m = (j + 1) % 6; if ((bits >> (4 * j) & 15) == 0 && (brow_kind(code, m) == 0 && (bits >> (4 * l) & 15) == 0 || brow_kind(code, (j + 2) % 6) == 0 && (bits >> (4 * m) & 15) == 0)) thaw += i == 0 ? u : v; }          // the corner k lies between the sides k + 1 and k + 2; no snow lies along the whole of one of them
	}
	if (kind.z < -1.5 && kind.y > 0.5) {                                                                            // snow swells up from the brow, ice is one tilted bowl: neighbours agree at every corner
		int bits = int(kind.y), k = int(floor(mod(atan(VERTEX.z, VERTEX.x) / (PI / 3.0) + 6.0, 6.0))); float a = float(k) * PI / 3.0; vec2 e = vec2(cos(a), sin(a)), f = vec2(cos(a + PI / 3.0), sin(a + PI / 3.0)); float u = (VERTEX.x * f.y - VERTEX.z * f.x) / 0.8660254, v = (e.x * VERTEX.z - e.y * VERTEX.x) / 0.8660254, mean = 0.0;
		for (int i = 0; i < 6; i++) mean += float((bits >> (4 * i)) & 15) / 6.0;
		swell = (mean * (1.0 - u - v) + float((bits >> (4 * k)) & 15) * u + float((bits >> (4 * ((k + 1) % 6))) & 15) * v) / 15.0;
		swell *= 1.0 - brow.y; VERTEX.y += swell * (kind.z < -2.5 ? 2.4 : 0.22 + 0.80 * drift(wp.xz)); wp.y = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	}
	if (gone) VERTEX = vec3(0.0);
}
void fragment(){
	float water_y = WATER + max(-kind.y, 0.0) * 0.7;          // INSTANCE_CUSTOM.z below 0 = bed and shore of water that lies so many levels higher (grown.gd)
	vec3 c = COLOR.rgb; c = max(c, vec3(0.12, 0.10, 0.06) * max(c.r, max(c.g, c.b)));          // on slivers the edge smoothing reads colours from beyond the triangle: never a wrong bright pixel
	vec2 hq = abs(lp.xz); float rim0 = max(hq.y, hq.x * 0.8660254 + hq.y * 0.5) / 0.8660254, px = clamp(fwidth(rim0), 0.0005, 0.2), rim = brow.x > 0.5 ? 0.30 + 0.45 * texture(surface, wp.xz * 0.23 + 0.7).r : rim0, afar = smoothstep(0.012, 0.045, px);          // px: how much of a hexagon one pixel covers; afar: too small for bevels and grooves
	float near = 1.0 - smoothstep(45.0, 85.0, -VERTEX.z), near2 = 1.0 - smoothstep(14.0, 27.0, -VERTEX.z), night = 1.0 - smoothstep(0.04, 0.35, dot(mist_color.rgb, vec3(0.3, 0.5, 0.2)));
	bool wall = crag(kind.z), rock = slab(kind); float runs = rock ? float(int(kind.y) >> int(mod(floor(atan(lp.z, lp.x) / (PI / 3.0) + 6.0), 6.0)) & 1) : 0.0;          // runs: this side of the hexagon goes on in the next one
	float turf = smoothstep(0.74, 0.84, c.g / max(c.r, 0.004)) * (1.0 - smoothstep(0.45, 0.65, c.b / max(c.g, 0.004))) * COLOR.a, green = smoothstep(0.02, 0.10, c.g - max(c.r, c.b)); turf = max(turf, kind.z);
	float crown = step(brow.x, 0.5) * smoothstep(0.55, 0.75, wn.y) * step(-0.115, lp.y) * step(lp.y, 0.06) * (1.0 - step(0.5, kind.x)) * step(-1.5, kind.z) * step(water_y, wp.y);          // the top of a hexagon with its bevels
	if (kind.z < -0.5 && kind.z > -1.5 && rim < 0.93 && lp.y > -0.115 && lp.y < 0.06) crown = max(crown, afar);          // from afar the steep sides of the cracks too
	if (kind.y > 0.5 && kind.z > -0.1) { c = wn.y > 0.5 ? c : mix(c * 0.36, c * 0.9, turf); turf *= step(0.5, wn.y); crown = 0.0; }          // a seam is a darker tone of the ground beside it, never a black gap
	c /= mix(1.0, mix(1.0, 1.30, smoothstep(0.945, 0.958, rim) * smoothstep(1.03, 0.965, rim)), crown * step(0.5, kind.z));          // from afar the light line on the bevel melts into the turf
	if (kind.z < -0.5 && !rock) c = mix(c, c * vec3(1.75, 1.85, 2.0), crown * smoothstep(-0.045, -0.075, lp.y) * max(step(0.5, wn.y), afar));          // cracks: a deeper tone of the slab
	float flat_ = max(smoothstep(0.93, 0.985, wn.y), crown * afar), snow = smoothstep(0.55, 0.75, min(c.r, c.b)), lum = dot(c, vec3(0.3, 0.5, 0.2)), grey = 1.0 - smoothstep(0.06, 0.20, (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / max(lum, 0.02));
	float big = texture(surface, wp.xz * 0.105).r, small = texture(surface, wp.zx * 0.31 + 0.37).r, fine = log2(max(max(length(dFdx(wp)), length(dFdy(wp))), 1e-5) * 1024.0);          // fine: how small the sheet "surface" is drawn here, for whoever reads it inside an if
	float hang = brow.z; if (wall) {          // the turf hangs over the brow in uneven tongues; the bank of a step of one level is all grass
		if (hang < 1.0 && deep_down < 0.55 + 2.0 * px) { float tongue = textureLod(surface, vec2((wp.x + wp.z) * 0.31, 0.3 + (wp.x - wp.z) * 0.31), fine - 1.2).r + 0.30 * (textureLod(gravel, vec2((wp.x + wp.z) * 0.85, 0.2 + (wp.x - wp.z) * 0.85 + wp.y * 0.25), fine + 0.3).a - 0.5) * near; hang = max(hang, 1.0 - smoothstep(0.0, 0.05 + 2.0 * px, deep_down - 0.03 - 0.42 * smoothstep(0.35, 0.75, tongue))); }
		turf = kind.z > -1.15 ? hang : 0.0; }
	float deep_ = smoothstep(0.55, 0.80, night_amount); vec3 g = mix(c, c * vec3(0.80, 0.90, 0.92), green);                                                             // turf: a touch deeper than the models
	if (turf > 0.0) {          // no grass, no reckoning
		g = mix(g * mix(vec3(0.98, 0.95, 0.80), vec3(0.86, 0.93, 0.94), green), g * mix(vec3(1.26, 0.97, 0.78), vec3(1.13, 1.06, 0.88), green), smoothstep(0.36, 0.64, big * 0.72 + small * 0.28));       // dry grass drifts between olive and straw
		g = meadow(g, wp.xz, textureLod(land_map, vec2((wp.x - land_area.x) / land_area.z, (wp.z - land_area.y) / land_area.w * 0.5), 0.0).g, fine);
		float mid = 1.0 - smoothstep(0.25, 0.78, rim); g *= 1.0 + flat_ * (0.07 * mid - 0.10 * smoothstep(0.62, 0.93, rim) * (1.0 - smoothstep(0.94, 0.97, rim)));
		vec2 here = focus_at(wp.xz); float stroke = (textureLod(surface, wp.xz * 0.19, fine - 2.4).g - 0.5) * 2.0, off = deep_ * outland(here); float busy = here.x, loud = mix(0.40, 1.0, busy) * (1.0 - 0.9 * off); g *= 1.0 - 0.30 * here.y;          // a shade round what is built; away from the road the ground is calmer (focus.gd)
		g = mix(g, stroke > 0.0 ? g * vec3(1.42, 1.28, 0.95) : g * vec3(0.66, 0.78, 0.80), abs(stroke) * flat_ * near * loud * mix(0.62, 0.22, mid));
		if (turf * flat_ > 0.5) {                                                                                       // short painted grass, thick toward the rim, the middle stays calm
			float tuft = (textureLod(gravel, wp.xz * 0.3125, fine - 1.68).a - 0.5) * 2.0 * smoothstep(0.30, 0.62, rim + (small - 0.5) * 0.35) * (1.0 - smoothstep(0.93, 0.96, rim)) * near * loud;
			g *= tuft > 0.0 ? mix(vec3(1.0), vec3(1.75, 1.45, 1.15), tuft) : mix(vec3(1.0), vec3(0.42, 0.58, 0.55), -tuft);
		}
	}
	float n = 0.5, m = 0.5; if (!wall && turf < 1.0 || wp.y - water_y < 0.2) { n = textureLod(surface, wp.xz * 0.075 + vec2(wp.y * 0.11, -wp.y * 0.09), fine - 3.5).r; m = textureLod(surface, vec2(wp.x + wp.z, wp.y * 2.6 - wp.x * 0.4) * 0.17 + 0.2, fine - 2.0).r; }    // rock, soil, wood: wide warm and cool drifts, light on the edges
	vec3 r = c * mix(vec3(0.94, 0.975, 1.03), vec3(1.055, 1.01, 0.94), smoothstep(0.15, 0.85, n)) * (0.965 + 0.07 * m);
	r *= 1.0 + near * 0.16 * smoothstep(0.22, 0.45, wn.y) * (1.0 - smoothstep(0.80, 0.93, wn.y));
	r = mix(r, c * mix(vec3(0.93, 0.97, 1.03), vec3(1.0), n), snow);
	if (kind.z < -0.5) {
		r = c * mix(vec3(0.95, 0.975, 1.02), vec3(1.05, 1.01, 0.96), smoothstep(0.2, 0.8, n));
		if (rock || wall) r = c; else if (kind.z > -1.5) {                                                                                         // granite: broad worn patches, no grain
			float patch_ = texture(surface, wp.zx * 0.52 + 0.11).r;
			r *= mix(1.0, mix(0.90, 1.04, smoothstep(0.28, 0.60, patch_ * 0.6 + small * 0.4)), flat_);                      // worn dark patches on the tops
		} else if (kind.z > -2.5) {                                                                                  // snow: long soft drifts, laid by the wind over all hexagons alike
			float h0 = drift(wp.xz), hx = drift(wp.xz + vec2(0.4, 0.0)) - h0, hz = drift(wp.xz + vec2(0.0, 0.4)) - h0, grain = texture(surface, vec2(wp.x * 0.8 + wp.z * 0.6, wp.z * 0.8 - wp.x * 0.6) * vec2(0.03, 0.09)).r;
			vec3 bent = normalize(wn + vec3(hx, 0.0, hz) * -(0.8 + 4.2 * swell) * flat_); NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz); r *= mix(vec3(1.0), mix(vec3(0.76, 0.83, 0.97), vec3(0.98, 0.97, 0.96), smoothstep(0.10, 0.66, h0 + (grain - 0.5) * 0.35)), flat_ * (0.30 + 0.70 * swell));
			// what the wind and the animals wrote into it, one sheet over all hexagons; at the brow the wind lays the stone bare
			vec4 wind = texture(snowy, wp.xz / 32.0); wind.rgb *= 1.25; r *= mix(vec3(1.0), wind.rgb * mix(vec3(1.0), wind.rgb, 0.5), flat_);
			r = mix(r, mix(vec3(0.115, 0.115, 0.150), vec3(0.235, 0.230, 0.270), wind.g * smoothstep(0.695, 0.76, wind.a + 0.16 * smoothstep(0.70, 0.98, rim) - 0.12)) * (0.75 + 0.5 * small), flat_ * smoothstep(0.695, 0.715, wind.a + 0.16 * smoothstep(0.70, 0.98, rim) - 0.12) * smoothstep(0.55, 0.85, rim) * (1.0 - smoothstep(0.02, 0.22, swell)));
			if (grown > 0.5) r = mix(r, snow_top(r, wp.xz), flat_);
			if (thaw > 0.0) { float edge = thaw + (texture(surface, wp.xz * 0.21 + 0.4).r - 0.5) * 1.5 + (small - 0.5) * 0.5; r = mix(r, stone_top(vec3(0.25, 0.13, 0.075), wp.xz, 1.0, smoothstep(0.25, 0.75, big), 0.6), smoothstep(0.50, 0.58, edge)); }
		} else if (flat_ > 0.2) {                                                                                    // ice: a few big facets cut across the hexagons, a pale line where two meet
			vec2 q = wp.xz * vec2(0.27, 0.36) + 0.10 * wp.zx * vec2(1.0, -1.0), id = vec2(0.0); float d1 = 9.0, d2 = 9.0;
			for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) { vec2 g_ = floor(q) + vec2(float(i), float(j)), to = g_ + 0.15 + 0.7 * hash2(g_) - q; float d = dot(to, to); if (d < d1) { d2 = d1; d1 = d; id = g_; } else if (d < d2) d2 = d; }
			vec2 t = hash2(id + 7.3) - 0.5; NORMAL = normalize((VIEW_MATRIX * vec4(normalize(wn + vec3(t.x * 0.60, 0.0, t.y * 0.60 + 0.14)), 0.0)).xyz);
			r = mix(vec3(0.56, 0.75, 0.80), vec3(0.72, 0.87, 0.89), hash2(id).x); r = mix(r, vec3(0.80, 0.92, 0.94), 0.40 * (1.0 - smoothstep(0.0, 0.035, sqrt(d2) - sqrt(d1))));
		}
	}
	float stone = 0.0; if (wall) {
		vec3 look; r = boulder_look(plain, normalize(vec3(wn.x, 0.0, wn.z)), normalize(vec3(-wn.z, 0.0, wn.x)), length(fwidth(plain)) * 0.7, deep_down, max(min(foot_up, plain.y - WATER), 0.0), big, look); NORMAL = normalize((VIEW_MATRIX * vec4(look, 0.0)).xyz);
		vec3 up_ = normalize((VIEW_MATRIX * vec4(wn.x, 0.35, wn.z, 0.0)).xyz);
		if (kind.z < -1.15) r = mix(r, kind.z < -1.35 ? vec3(0.80, 0.84, 0.92) : kind.z < -1.25 ? vec3(0.225, 0.235, 0.052) : vec3(0.150, 0.200, 0.062), hang);
		NORMAL = normalize(mix(NORMAL, up_, hang)); stone = 1.0 - hang;
	}
	// a grey rock that stands alone gets no closed ring of moss and takes on the warmth of the stone round it: cold and ringed with green it looked like a pond in the shade
	if (rock) { float lone = 1.0 - smoothstep(0.5, 3.0, float(bitCount(int(kind.y) & 63))), layered = step(127.5, kind.y); r = stone_top(c, wp.xz, layered, smoothstep(0.25, 0.75, big), edge_of(lp.xz, int(kind.y)) * mix(1.0, 0.15, lone)) * mix(vec3(1.0), vec3(1.16, 0.97, 0.66), lone * (1.0 - layered)) * (1.0 + 0.42 * (1.0 - runs) * (1.0 - afar) * smoothstep(0.945, 0.96, rim) * step(0.5, wn.y)); }
	else if (!wall && kind.z < -0.1 && kind.z > -1.5 && turf < 0.5) r = mix(r, cliff_wall(r, wp, step(kind.z, -0.5)), smoothstep(0.88, 0.62, wn.y));
	float eve = smoothstep(0.24, 0.42, night_amount) * smoothstep(0.62, 0.50, night_amount);
	if (kind.z < -0.5 && kind.z > -1.5) r *= mix(vec3(1.0), mix(vec3(0.90, 0.93, 0.98), vec3(0.92, 1.12, 1.42), smoothstep(0.06, 0.20, c.r - c.b)) * mix(vec3(1.0), mix(vec3(0.78, 1.00, 1.09), vec3(0.94, 1.12, 1.06), flat_), grown > 0.5 ? smoothstep(3.0, 7.5, wp.y) : smoothstep(8.0, 24.0, abs(wp.x - 35.0))), eve * max(flat_, grown > 0.5 ? smoothstep(3.0, 7.5, wp.y) : smoothstep(8.0, 24.0, abs(wp.x - 35.0))));          // rose by the sun, blue shade on the near walls
	if (kind.z > -0.5) r *= mix(vec3(1.0), vec3(0.80, 0.90, 1.02), (1.0 - eve) * flat_ * smoothstep(0.68, 0.58, c.g / max(c.r, 0.001)));          // by day the bare earth stays quiet beside the grass
	if (kind.z > -0.5) r = mix(r, dot(r, vec3(0.3, 0.6, 0.1)) * vec3(0.88, 0.76, 0.72), eve * mix(0.45, 0.94, flat_) * smoothstep(0.68, 0.58, c.g / max(c.r, 0.001)));          // the brown terraces sink into violet shade, only the table tops glow
	if (kind.z < -2.5) r *= mix(mix(vec3(0.74, 0.88, 0.96), vec3(0.58, 0.80, 0.93), flat_), mix(vec3(0.58, 0.92, 0.94), vec3(0.76, 1.08, 0.98), flat_), eve);
	g *= mix(mix(vec3(1.06, 0.88, 0.96), vec3(1.00, 0.91, 1.14), eve), vec3(0.86, 0.60, 1.00), night);          // olive, not lime; under the moon it steps back behind rims, windows and falls
	c = mix(r, g, turf); c *= 1.0 + kind.x * 0.10 * night_amount;
	if (crown > 0.0) {
		 NORMAL = normalize(mix(NORMAL, normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz), crown * 0.95));
	}
	if (!wall && kind.z < -0.5 && kind.z > -1.5 && crown < 0.01) NORMAL = normalize(mix(NORMAL, normalize((VIEW_MATRIX * vec4(wn.x, 0.0, wn.z, 0.0)).xyz + 1e-4), 0.65 * smoothstep(18.0, 46.0, -VERTEX.z) * smoothstep(0.95, 0.75, wn.y)));          // joints between the blocks: from afar no thin glowing lines that flicker
	c *= mix(vec3(1.0), mix(vec3(1.0), vec3(0.95, 1.05, 0.93), grey), night) * mix(vec3(1.0), vec3(1.0, 1.06, 0.86), night * turf);                          // under the moon: grass keeps its green, grey rock does not turn purple
	float up = wp.y - water_y, stones = (1.0 - COLOR.a) * smoothstep(-0.03, -0.12, up + (small - 0.5) * 0.16) * (1.0 - mist);
	if (stones > 0.0) { float open = textureLod(land_map, vec2((wp.x - land_area.x) / land_area.z, (wp.z - land_area.y) / land_area.w * 0.5), 0.0).r; vec3 peb = mix(vec3(0.150, 0.200, 0.175), texture(gravel, wp.xz * 0.3125).rgb, mix(1.0, 0.30, smoothstep(0.32, 0.85, open + (big - 0.5) * 0.5)) * mix(0.62, 1.0, near2)); c = mix(c, peb * mix(vec3(0.86, 0.92, 1.0), vec3(1.12, 1.0, 0.86), big), stones); }       // a closed bed of river gravel
	 c *= mix(mix(0.80, 1.0, smoothstep(-1.4, 0.6, wp.y)), 1.0, flat_ * step(up, 0.0)); wet = 0.0;
	if (eve > 0.0) { float bank = (1.0 - turf) * smoothstep(0.30, 0.22, up) * step(-0.5, kind.z) * step(kind.x, 0.5) * smoothstep(0.30, 0.45, c.b / max(c.r, 0.004) + 0.25); c = mix(c, dot(c, vec3(0.3, 0.6, 0.1)) * vec3(0.72, 0.64, 0.86), bank * eve * 0.85); }          // sand and gravel along the river lose their orange
	if (up < 0.2) {                                                                                                  // a dark wet band where a bank meets the river
		float shore = textureLod(land_map, vec2((wp.x - land_area.x) / land_area.z, (wp.z - land_area.y) / land_area.w * 0.5), 0.0).r;
		wet = (1.0 - smoothstep(0.05, 0.13, up + (m - 0.5) * 0.10)) * (1.0 - flat_ * step(up, 0.02)) * smoothstep(-0.20, -0.08, shore); c *= mix(vec3(1.0), vec3(0.52, 0.54, 0.62), wet);
	}
	if (kind.z < -2.5) wet = max(wet, 0.55);                                                                       // ice shines, and holds a little light
	vec3 fill = c * step(0.5, kind.x) * vec3(1.0, 0.86, 0.62) * 0.42 * deep_;          // by night the road is one bright band
	ALBEDO = c * (1.0 - mist); EMISSION = mist_color.rgb * mist_light * mist + c * vec3(1.06, 1.0, 0.88) * kind.x * night_amount * 0.12 * (1.0 - mist) + c * step(kind.z, -2.5) * mix(vec3(0.06, 0.08, 0.09), vec3(0.16, 0.17, 0.17), eve) * (1.0 - 0.7 * night_amount * (1.0 - eve)) * (1.0 - mist) + (fill + boulder_bounce(c, night_amount) * stone) * (1.0 - mist); wet *= 1.0 - mist;
	ROUGHNESS = mix(0.9, 0.35, wet); SPECULAR = 0.25 * (1.0 - mist);
}
void light(){
	float ice = step(kind.z, -2.5) * float(LIGHT_IS_DIRECTIONAL); vec3 l = LIGHT_COLOR / PI * mix(ATTENUATION, 1.0, max(ice * 0.62, 0.78 * smoothstep(0.62, 0.36, sun_dir.y) * step(LIGHT_COLOR.b, LIGHT_COLOR.r) * float(LIGHT_IS_DIRECTIONAL) * step(0.5, kind.z) * step(grown, 0.5) * smoothstep(19.5, 14.5, abs(wp.x - 36.0)) * smoothstep(27.0, 19.0, wp.z))); if (grown > 0.5) l = mix(l, vec3(dot(l, vec3(0.3, 0.5, 0.2))), clamp((l.b - l.r) / max(l.b, 1e-4), 0.0, 1.0) * 0.45);           // a blue moon tints, it does not repaint; at sunset the meadows before the notch of the first level lie in golden light, whatever stands between them and the sun
	float low = smoothstep(0.62, 0.36, sun_dir.y) * step(l.b, l.r) * float(LIGHT_IS_DIRECTIONAL), soft = mix(0.06, 0.24, low);       // the low sun wraps a little around every edge, so tops stay bright while the rims catch gold
	float beam = low * (grown > 0.5 ? smoothstep(1.2, 5.0, wp.y) : smoothstep(-2.0, 7.0, abs(wp.x - 35.0) - mix(3.0, 9.5, smoothstep(0.0, 40.0, wp.z)) - (wp.x < 35.0 ? 6.0 : 0.0)) * (1.0 - 0.80 * step(0.5, kind.z) * smoothstep(19.5, 14.5, abs(wp.x - 36.0)) * smoothstep(27.0, 19.0, wp.z))); l *= mix(vec3(1.0), grown > 0.5 ? vec3(0.62, 0.58, 0.80) : wp.x < 35.0 ? vec3(0.72, 0.72, 0.98) : vec3(0.26, 0.26, 0.34), beam);          // the evening sun comes through the notch as one broad beam: the sides of the valley sink into violet, the middle shines
	if (kind.z < -0.1 && kind.z > -1.5) l *= mix(vec3(1.0), vec3(1.08, 0.89, 0.66), float(LIGHT_IS_DIRECTIONAL) * step(l.b, l.r));          // rock: tan in the sun, its shade stays cool
	DIFFUSE_LIGHT += l * clamp((dot(NORMAL, LIGHT) + soft) / (1.0 + soft), 0.0, 1.0);
	SPECULAR_LIGHT += l * wet * 0.35 * pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 40.0);
}
