// The round brow of raised land. Everything about it comes from one number for a hexagon (brow.gd: Brow.code): what lies beyond each of its six edges, three bits each. Whoever is drawn on such a
// hexagon reckons with the same few lines, so tops, walls, grass and prints always fit, also across the border of two hexagons: a point on a border gets the same answer from both.
// Edge d looks to 60 * d - 90 degrees, as in Hex.DIRS. THE SAME IN brow.gd: keep them alike.
const int BROW_MARK = 1048576;                       // INSTANCE_CUSTOM.y above this holds such a number
const float BROW_IN = 0.8660254;
int brow_kind(int code, int d){ return code >> (3 * d) & 7; }          // 0 even ground, 1 one level down, 2 further down, 3 down to the water, 4 up, 5 the road goes down there, 6 the road goes up there, 7 one level up
bool brow_falls(int k){ return k == 1 || k == 2 || k == 3 || k == 5; }
const vec2 BROW_DIRS[6] = { vec2(0.0, -1.0), vec2(0.8660254, -0.5), vec2(0.8660254, 0.5), vec2(0.0, 1.0), vec2(-0.8660254, 0.5), vec2(-0.8660254, -0.5) };
const vec2 BROW_ENDS[6] = { vec2(0.5, -0.8660254), vec2(1.0, 0.0), vec2(0.5, 0.8660254), vec2(-0.5, 0.8660254), vec2(-1.0, 0.0), vec2(-0.5, -0.8660254) };          // the corner between the edges d and d + 1
float brow_wave(vec2 w){ return 0.045 + 0.045 * sin(w.x * 1.9 + 1.3 * sin(w.y * 1.1)) * sin(w.y * 2.3 + 0.7); }          // the brow does not run along the edges like a rule
// p: from the middle of the hexagon (x, z), mid: its place in the world. x = how far over the brow, squared (1 = the grass ends there), y = how deep a high brow falls, z = how deep a low bank falls, w = how high the ground swells at the foot of a slope.
// A step of one level is a soft bank: the upper ground falls 0.42 in a curve, the lower one swells up 0.28, and both meet at the same height and lean.
// Only the edge that p looks to (near = brow_side(p)) and the two beside it can reach that far: the others are not asked, and nothing at all is reckoned where all three are even.
int brow_side(vec2 p){ return int(atan(p.y, p.x + 0.00001) * 0.9549297 + 8.0) % 6; }
vec4 brow_at(int code, vec2 p, vec2 mid, int near){
	if (brow_kind(code, (near + 5) % 6) + brow_kind(code, near) + brow_kind(code, (near + 1) % 6) == 0) return vec4(0.0);
	float sum = 0.0, hard = 0.0, soft_ = 0.0, foot = 1.0, bank = 1.0, wave = brow_wave(p + mid); bool built = (code >> 18 & 1) == 1;
	for (int i = 5; i < 8; i++) {
		int d = (near + i) % 6, k = brow_kind(code, d); if (k == 0) continue;
		vec2 n = BROW_DIRS[d]; float s = abs(dot(p, vec2(-n.y, n.x))), away = max(BROW_IN - dot(p, n), 0.0), over = max(s - 0.5, 0.0), far_ = over > 0.0 ? sqrt(away * away + over * over) : away, side = smoothstep(0.28, 0.5, s);
		if (k == 4) { float q = max(1.0 - far_ / 0.42, 0.0); foot *= 1.0 - q * q; continue; }
		if (k == 6 || k == 7) { float q = max(1.0 - far_ / 0.40, 0.0) * (k == 6 ? side : built ? mix(0.35, 1.0, side) : 1.0); bank *= 1.0 - q * q; continue; }
		if (k == 1 || k == 5) { float t = max(1.0 - (far_ + wave * smoothstep(0.0, 0.3, far_)) / (built ? 0.60 * mix(0.42, 1.0, side) : 0.60), 0.0); if (k == 5) t *= side; sum += t * t; soft_ += t * t * 0.42; continue; }
		float wide = k == 3 ? 0.32 : 0.52, h = k == 3 ? 0.10 : 0.46; if (built) wide *= mix(0.42, 1.0, side);
		float t = clamp(1.0 - (far_ + (k == 3 ? 0.0 : wave)) / wide, 0.0, 1.0); sum += t * t; hard += t * t * h;
	}
	return vec4(sum, sum > 0.0 ? hard / sum : 0.0, sum > 0.0 ? soft_ / sum : 0.0, max((1.0 - foot) * 0.15, (1.0 - bank) * 0.28));
}
// The same seen from afar, for land whose top stays flat: where the light should think the ground looks (x, z: how far it leans), and in y how far over the brow one is
vec3 brow_lean(int code, vec2 p){
	vec2 lean = vec2(0.0); float sum = 0.0;
	for (int d = 0; d < 6; d++) { int k = brow_kind(code, d); if (!brow_falls(k)) continue; vec2 n = BROW_DIRS[d]; float s = abs(dot(p, vec2(-n.y, n.x))); float t = clamp(1.0 - (BROW_IN - dot(p, n) + max(s - 0.5, 0.0) + 0.05) / 0.56, 0.0, 1.0); if (k == 5) t *= smoothstep(0.28, 0.5, s); if (k == 3) t *= 0.4; lean += n * t * t; sum += t * t; }
	return vec3(lean.x, sum, lean.y);
}
float brow_y(vec4 b){ float x = min(b.x, 1.0); return b.w - b.y * (1.0 - sqrt(1.0 - x)) - b.z * x; }          // height over the plain top
float brow_dip(int code, vec2 p, vec2 mid){ return code == 0 ? 0.0 : brow_y(brow_at(code, p, mid, brow_side(p))); }
// In a nook between two hexagons the land swells out over the lower one, so that no saw teeth are left
vec2 brow_push(int code, vec2 p, int near){
	vec2 all = vec2(0.0);
	for (int i = 5; i < 7; i++) {          // the corner between the edges c and c + 1: only the two at the ends of the edge p looks to are near enough
		int c = (near + i) % 6, a = brow_kind(code, c), b = brow_kind(code, (c + 1) % 6); bool fa = a == 2, fb = b == 2; if (!((fa && b == 0) || (fb && a == 0))) continue;
		vec2 at = BROW_ENDS[c]; float q = max(1.0 - length(p - at) / 0.5, 0.0); all += (BROW_DIRS[fa ? c : (c + 1) % 6] * 1.7320508 - at) * 0.24 * q * q;
	}
	return all;
}
// Where the grass ends on the way from the middle to this point: outer corners are pulled in till they are round. b = brow_at there. How far over the brow one is grows nearly in a straight line, so two steps along it are enough.
vec2 brow_in(int code, vec2 p, vec2 mid, int near, out vec4 b){
	b = brow_at(code, p, mid, near); if (b.x <= 1.0 || b.y == 0.0) return p;          // low banks run on to the edge
	float m0 = 1.0, f0 = sqrt(b.x) - 1.0, m1 = 1.0 - f0 * 0.45;
	for (int i = 0; i < 2; i++) { b = brow_at(code, p * m1, mid, near); float f1 = sqrt(b.x) - 1.0, m = abs(f0 - f1) < 0.0001 ? m1 : clamp(m1 - f1 * (m0 - m1) / (f0 - f1), 0.5, 1.0); m0 = m1; f0 = f1; m1 = m; }
	b.x = 1.0; return p * m1; }
// How the ground leans at p, where brow_at is b: looks a little inwards, never over the end
vec3 brow_normal(int code, vec2 p, vec2 mid, int near, vec4 b){
	if (b.x + b.w == 0.0) return vec3(0.0, 1.0, 0.0);
	const float e = 0.055; float y = brow_y(b); vec2 s = vec2(p.x < 0.0 ? -e : e, p.y < 0.0 ? -e : e);
	return normalize(vec3((brow_y(brow_at(code, p - vec2(s.x, 0.0), mid, near)) - y) / s.x, 1.0, (brow_y(brow_at(code, p - vec2(0.0, s.y), mid, near)) - y) / s.y)); }
int brow_code(float y){ return y > float(BROW_MARK) - 0.5 ? int(y + 0.5) - BROW_MARK : 0; }          // with the bit for paving in it
vec2 brow_cell(vec2 p){          // the middle of the hexagon a point lies in
	vec3 q = vec3(p.x / 1.5, (p.y - p.x * 0.5773503) / 1.7320508, 0.0); q.z = -q.x - q.y; vec3 r = round(q), d = abs(r - q);
	if (d.x > d.y && d.x > d.z) r.x = -r.y - r.z; else if (d.y > d.z) r.y = -r.x - r.z;
	return vec2(1.5 * r.x, 1.7320508 * (r.y + 0.5 * r.x)); }
bool brow_paved(int code){ return (code >> 19 & 1) == 1; }

