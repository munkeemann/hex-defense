// Paint on the round land (brow.gdshaderinc): rings, reaches and the grid under the hand go down with a brow, and draw in before the grass turns so steep that one no longer sees it from above.
#include "res://shaders/brow.gdshaderinc"
const float LAND_LAST = -0.16;          // so deep down the brow paint still goes
// How far paint on the rim at e has to go along dir to come back to there.
float land_pull(int code, vec2 e, vec2 dir, vec2 mid){
	if (brow_dip(code, e, mid) >= LAND_LAST) return 0.0;
	float lo = 0.0, hi = 0.45; for (int i = 0; i < 6; i++) { float m = (lo + hi) * 0.5; if (brow_dip(code, e + dir * m, mid) < LAND_LAST) lo = m; else hi = m; }
	return hi; }
// p: from the middle of a hexagon (x, z), as on flat ground. Where it lies instead: x and z, and between them how much higher than the plain top. drawn = 0: it stays where it is and only goes down.
vec3 land_lay(int code, vec2 p, vec2 mid, float drawn){
	if (code == 0) return vec3(p.x, 0.0, p.y);
	vec2 q = abs(p); float r = max(q.y, q.x * BROW_IN + q.y * 0.5) / BROW_IN;
	if (drawn > 0.0 && r > 0.3) { vec2 d = normalize(p); p -= d * land_pull(code, p / r * 0.97, -d, mid) * smoothstep(0.3, 0.95, r); }
	return vec3(p.x, brow_dip(code, p, mid), p.y); }
