// How one of the crowd stands and what moves him, for every paint he may wear (Horde.sew, Antics).
// All of his parts are one mesh, each point with the place it has in its own part. Where a part is in every thirtieth of a second of every clip stands in the sheet "poses", three dots for each. So nobody has to move his arms and legs one by one: he is one thing to place, to sort and to draw.
// Whatever happens to him (a blow, his step out of the gate, his fall) is told once, with the hour it began; the rest is reckoned here. At the end of a blow every term is nought again: he stands exactly where the rules have him.
// Kings are still made of parts (UV2.y = 0): for them all of this does nothing.
uniform sampler2D poses : filter_nearest, repeat_disable;
uniform float clock = 0.0;
instance uniform vec4 clip : instance_index(0) = vec4(0.0);          // first dot of the clip, its frames (less than nought: it ends and stays), the frame at the hour nought, frames a second
instance uniform vec4 fade : instance_index(1) = vec4(0.0, -9.0, 0.0, -9.0);          // the frame he comes from, since when; how far his head turns, since when
instance uniform vec4 blow : instance_index(2) = vec4(0.0);          // where it drives him, how high, when (0 = never)
instance uniform vec4 reel : instance_index(3) = vec4(0.0);          // how far he leans, how often he turns over, one by the seconds it takes, which way of moving
instance uniform vec4 own : instance_index(4) = vec4(0.0, 0.0, 0.5, 0.0);          // what makes him one of his own: stoop, how much taller, luck, how he holds his weapon
const int SHEET = 1024;
const int HEAD = 2;
const int WEAPON = 4;
const int HULL = 8;          // the skin round him that makes his light edge (Horde.hull): only foe_whole draws it
const int CLOTH = 16;          // the banner of the captain (Horde.bear): UV.y = half of how freely it hangs
mat4 dots(int k) { vec4 a = texelFetch(poses, ivec2(k % SHEET, k / SHEET), 0), b = texelFetch(poses, ivec2((k + 1) % SHEET, (k + 1) / SHEET), 0), c = texelFetch(poses, ivec2((k + 2) % SHEET, (k + 2) / SHEET), 0); return mat4(vec4(a.x, b.x, c.x, 0.0), vec4(a.y, b.y, c.y, 0.0), vec4(a.z, b.z, c.z, 0.0), vec4(a.w, b.w, c.w, 1.0)); }
vec3 spun(vec3 v, vec3 axis, float a) { float c = cos(a), s = sin(a); return v * c + cross(axis, v) * s + axis * dot(axis, v) * (1.0 - c); }
float ease(float k) { return 1.0 - (1.0 - k) * (1.0 - k); }
// Where this part is now: between two frames of his clip, and for an eighth of a second still on the way from the last one. rough: for a shadow the nearest frame will do.
mat4 joint(vec2 uv2, bool rough) {
	int part = int(uv2.x + 0.5) * 3, stride = int(uv2.y); float many = abs(clip.y), f = clock * clip.w + clip.z; bool round_ = clip.y > 0.0; f = round_ ? mod(f, many) : clamp(f, 0.0, many - 1.0);
	int i = min(int(f), int(many) - 1), j = i + 1; if (j >= int(many)) j = round_ ? 0 : i;
	mat4 m = dots(int(clip.x + 0.5) + i * stride + part); float k = f - float(i); if (!rough && j != i && k > 0.01) { mat4 q = dots(int(clip.x + 0.5) + j * stride + part); m = m * (1.0 - k) + q * k; }
	float b = (clock - fade.y) * 8.0; if (!rough && b < 1.0) { mat4 q = dots(int(fade.x + 0.5) + part); b = smoothstep(0.0, 1.0, b); m = q * (1.0 - b) + m * b; }
	return m;
}
// His head looks after something, his weapon hangs as he likes it: turned in the joint itself, before the part is put in its place.
void limb(inout vec3 v, inout vec3 n, int bits) {
	if ((bits & HEAD) != 0) { float t = clock - fade.w; if (t < 1.7) { float a = fade.z * smoothstep(0.0, 0.18, t) * (1.0 - smoothstep(1.2, 1.7, t)); v = spun(v, vec3(0.0, 1.0, 0.0), a); n = spun(n, vec3(0.0, 1.0, 0.0), a); } }
	if ((bits & WEAPON) != 0) { v = spun(v, vec3(1.0, 0.0, 0.0), own.w); n = spun(n, vec3(1.0, 0.0, 0.0), own.w); }
}
// All of him: his own way of walking, then whatever drives him. tall = his height in the units of the model.
void carried(inout vec3 v, inout vec3 n, float tall) {
	v.y *= 1.0 + own.y; v = spun(v, vec3(1.0, 0.0, 0.0), -own.x);
	if (clip.y > 0.0) { float light = 1.0 - smoothstep(1.2, 2.2, tall), go = clamp(clip.w * 0.2, 0.0, 1.0); v.x += tall * (0.045 + 0.045 * light) * sin(clock * 1.9 + own.z * 47.0); v.y += tall * 0.20 * light * go * max(own.z * 1.8 - 0.8, 0.0) * abs(sin(clock * (6.0 + 2.0 * own.z) + own.z * 31.0)); }          // small ones reel along, and some of them hop more than they walk
	float t = (clock - blow.w) * reel.z; int way_ = int(reel.w + 0.5); if (blow.w <= 0.0 || t < 0.0 || (way_ < 2 || way_ == 3) && t >= 1.0) return;
	float far = length(blow.xz); vec2 way = far > 0.0001 ? blow.xz / far : vec2(0.0, 1.0); vec3 axis = vec3(way.y, 0.0, -way.x), mid = vec3(0.0, tall * 0.5, 0.0);
	if (way_ == 3) { v += blow.xyz * (1.0 - ease(min(t, 1.0))); return; }          // up out of the ground, or down out of the sky
	if (way_ == 4) {          // a flyer comes down: round and round, his nose first
		float q = min(t, 1.0), a = 6.2832 * reel.y * q, dive = reel.x * smoothstep(0.0, 0.25, q) * (1.0 - smoothstep(0.86, 1.0, q)); v = spun(v - mid, vec3(1.0, 0.0, 0.0), -dive) + mid; n = spun(n, vec3(1.0, 0.0, 0.0), -dive);
		v = spun(v, vec3(0.0, 1.0, 0.0), a); n = spun(n, vec3(0.0, 1.0, 0.0), a); v.xz += vec2(1.0 - cos(a), sin(a)) * blow.x * (0.35 + 0.65 * q); return;
	}
	float air = way_ == 0 ? 0.6 : way_ == 1 ? 0.75 : 1.0, q = min(t / air, 1.0), s, lean, lift = 4.0 * q * (1.0 - q);
	if (way_ == 0) { s = t < 0.2 ? ease(t / 0.2) : 1.0 - smoothstep(0.2, 1.0, t); lean = s; }          // a blow: away and back again
	else if (way_ == 1) { s = 1.0 - ease(q); lean = sin(3.1416 * min(t * 1.05, 1.0)); }          // out of the gate
	else { s = q; lean = 0.0; float r = clamp((t - 1.0) / 0.45, 0.0, 1.0); lift += 0.5 * r * (1.0 - r); }          // thrown for good: he bounces once and lies there
	float turn = 6.2832 * reel.y * q; if (reel.y != 0.0) { v = spun(v - mid, axis, turn) + mid; n = spun(n, axis, turn); }
	if (lean != 0.0) { v = spun(v, axis, reel.x * lean); n = spun(n, axis, reel.x * lean); }
	float down = clamp((t - air) / 0.35, 0.0, 1.0), squash = sin(3.1416 * down) * min(blow.y / tall, 1.0) * 0.22; v.y *= 1.0 - squash; v.xz *= 1.0 + 0.5 * squash;          // he lands on his feet and gives way for a moment
	v.xz += blow.xz * s; v.y += blow.y * lift;
}
void settle(inout vec3 v, inout vec3 n, vec2 uv, vec2 uv2, bool rough) {
	if (uv2.y < 0.5) return;
	int bits = int(uv.x + 0.5); if ((bits & HULL) != 0) { v = vec3(0.0); return; }
	if (bits >= CLOTH) { float far = fract(uv.y) * 2.2, w = clock * 3.1 + own.z * 40.0; v.z += far * (0.10 * sin(w + v.x * 5.0) + 0.05 * sin(w * 1.9 + v.y * 9.0) + 0.07) * fract(uv2.y) * 16.0 * 0.6; v.x += far * 0.03 * sin(w * 0.7) * fract(uv2.y) * 16.0; }          // the banner of the captain in the wind
	mat4 m = joint(uv2, rough); limb(v, n, bits); v = (m * vec4(v, 1.0)).xyz; n = mat3(m) * n; carried(v, n, fract(uv2.y) * 16.0);
}
