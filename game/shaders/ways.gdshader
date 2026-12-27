shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// How they come tonight, as the land itself shows it (ways.gd): dust that runs along the road, footprints beside it, wakes on the river, wind in the air. One mesh, a narrow ribbon along every way; the ribbon stands still, only what is painted on it runs.
// CUSTOM0: how far along its way this hexagon begins | whose way it is, one bit each | what one sees there, and in which lane | 1: it begins here, 2: it ends here. UV: how far over the hexagon, and which side of the ribbon. NORMAL = to the side, leaning as the ground does there.
uniform int only = 0;               // while somebody is pointed at: his ways alone
uniform float strong = 0.0;         // and those stronger
uniform float eye = 1.0;            // seen from afar everything on it is larger
uniform float night = 0.0;           // by night they glow less, and bluer
uniform float through = 1.0;        // the second pass: what a hill hides
varying flat int what; varying flat int ends; varying float s; varying float x; varying float over; varying flat float grown; varying float thin; varying vec3 place;
const float LONG = 1.7320508;
float dice(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float cloud(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y); }
// a boot, toes ahead: a broad sole, bent a little inwards, and a heel of its own
float boot(vec2 p, float side){
	vec2 q = abs(vec2(p.x + side * 0.10 * (p.y - 0.06), p.y - 0.085)) / vec2(0.092 + 0.10 * clamp(p.y - 0.03, -0.05, 0.08), 0.140), h = abs(vec2(p.x, p.y + 0.135)) / vec2(0.074, 0.062);
	return min((pow(pow(q.x, 2.5) + pow(q.y, 2.5), 0.4) - 1.0) * 0.095, (pow(pow(h.x, 3.2) + pow(h.y, 3.2), 0.3125) - 1.0) * 0.066);
}
void vertex(){
	int code = int(CUSTOM0.z + 0.5), lane = code / 10; what = code - lane * 10; ends = int(CUSTOM0.w + 0.5); over = UV.x; thin = UV2.x; s = CUSTOM0.x + UV.x;
	grown = what == 0 || what == 2 ? mix(1.0, eye, 0.75) : what == 3 ? mix(1.0, eye, 0.7) : eye; float big = grown * (1.0 + 0.15 * strong), wide = what == 4 ? 0.95 * big : what == 3 ? 0.80 * big : what == 1 ? min(0.72 * big, 1.05) : min(0.62 * big, 0.84); x = UV.y * wide / big;          // so wide in the measure of what is painted on it
	vec3 p = VERTEX + NORMAL / max(length(NORMAL.xz), 0.2) * (UV.y * wide + (lane == 1 ? -0.30 : lane == 2 ? 0.30 : 0.0));
	if (what == 4) p.y += 0.16 * sin(s * 0.75 - TIME * 1.1) + 0.10 * UV.y * sin(s * 0.5 + TIME * 0.7);
	if (only != 0 && (int(CUSTOM0.y + 0.5) & only) == 0) p = vec3(0.0, -500.0, 0.0);
	place = p; VERTEX = p;
}
// a soft front that runs with the way: how far behind it one is, in the measure of the picture
float behind(float at, float gap, float pace, float shift){ return mod(TIME * pace + shift - at, gap); }
void fragment(){
	float u = s / grown, px = fwidth(x) + 0.0001; vec3 c = vec3(1.0); float a = 0.0;
	if (what == 0 || what == 2) {          // dust along the road: three or four puffs that melt into one another, the first the thickest with a soft round front, the others ever smaller behind it, so that a drift comes to a point where it came from. They follow each other so closely that one sees at every place which way they run
		bool cold = what == 2; float gap = 2.05, t = TIME * 1.35 - u, d = mod(t, gap), id = floor(t / gap), thick = 0.0, ground = 0.0;
		for (int i = 0; i < 4; i++) {
			float f = float(i), r = 0.36 - 0.078 * f; vec2 q = vec2(x - 0.055 * sin(f * 2.1 + id * 1.7 + TIME * 2.0) * min(f, 1.0), d - 0.40 - f * (0.50 - 0.045 * f)); q.y *= q.y < 0.0 ? 1.10 : 0.80; float k = dot(q, q) / (r * r);          // blunt in front, drawn out behind
			thick += exp(-2.1 * k) * (1.0 - 0.10 * f); ground = max(ground, smoothstep(2.0, 0.6, k) * (1.0 - 0.22 * f));
		}
		vec2 roll = vec2(x * 7.0 + id * 5.0, d * 5.5 - TIME * 0.9); float lump = 0.65 * cloud(roll) + 0.35 * cloud(roll * 2.3 + 7.0); thick *= 0.55 + 0.90 * lump;
		vec3 dark = cold ? vec3(0.030, 0.020, 0.13) : vec3(0.13, 0.050, 0.014), low = cold ? vec3(0.34, 0.32, 0.82) : vec3(0.52, 0.27, 0.095), lit = cold ? vec3(0.86, 0.86, 1.0) : vec3(0.95, 0.80, 0.55);
		float body = smoothstep(0.16, 0.62, thick); c = mix(dark, mix(low, lit, smoothstep(0.26, 0.88, thick - 0.22 * x)), body); a = max(body * 0.94, ground * 0.50);
	} else if (what == 1) {          // prints of boots, one after the other, pressed into the grass; the freshest are the darkest. Nothing else marks the way: no trodden ground
		float afar = smoothstep(1.15, 1.6, eye), larger = 1.0 + 0.33 * afar, step_ = 0.72 * larger, k = floor(u / step_), side = mod(k, 2.0) * 2.0 - 1.0; vec2 p = vec2(x - side * 0.23 * (1.0 + 0.12 * afar), (u - (k + 0.5) * step_)); p = mat2(vec2(cos(side * 0.14), sin(side * 0.14)), vec2(-sin(side * 0.14), cos(side * 0.14))) * p / (1.45 * larger);
		float d = behind((k + 0.5) * step_, 6.0, 1.5, 0.0), age = smoothstep(0.0, 0.12, d) * mix(1.0, mix(0.74, 0.90, afar), smoothstep(0.8, 5.4, d)), foot = boot(p, side), in_ = smoothstep(px, -px, foot), lit = smoothstep(px, -px, boot(p + vec2(0.016, 0.018), side)) * (1.0 - in_), soft_ = smoothstep(0.045, 0.0, foot);
		float tread = smoothstep(0.30, 0.42, abs(fract(p.y / 0.054 + 0.5 * abs(p.x) / 0.054) - 0.5)) * smoothstep(-0.012, -0.024, foot) * (1.0 - afar);          // the nails and ribs under it, where one is near enough
		c = mix(vec3(0.62, 0.66, 0.20), mix(vec3(0.022, 0.016, 0.005), vec3(0.085, 0.070, 0.022), tread), max(in_, soft_ * (1.0 - lit))); a = max(in_ * 0.90, max(lit * 0.55, soft_ * 0.30)) * age;
		a *= smoothstep(0.24, 0.40, abs(normalize(cross(dFdx(place), dFdy(place))).y));          // they go over the brow and up a bank, but nobody leaves a print on a cliff
	} else if (what == 3) {          // the river shows it: threads of current that run their way, thick in front and thin behind, and here and there a small soft wake of something that swims
		float light = 0.0, shade = 0.0;
		for (int i = 0; i < 5; i++) {
			float f = float(i), lap = 2.9, t = TIME * (1.25 + 0.10 * mod(f, 2.0)) - u + f * 1.17, d = mod(t, lap), id = floor(t / lap), y = (f - 2.0) * 0.24 + 0.10 * (dice(vec2(id, f)) - 0.5) + 0.035 * sin(u * 2.6 + f * 2.0), go = smoothstep(0.0, 0.16, d) * (1.0 - smoothstep(0.9, 2.1 - 0.5 * dice(vec2(f, id)), d)), w = mix(0.045, 0.010, smoothstep(0.1, 1.7, d)), at = abs(x - y);
			light = max(light, smoothstep(w + px, w - px * 0.5, at) * go); shade = max(shade, smoothstep(w + 0.075, w, at) * go);
		}
		float gap = 5.8, d = behind(u, gap, 1.25, 0.0), arm = abs(abs(x) - 0.03 - d * 0.34 - 0.02 * sin(d * 9.0 - TIME * 5.0)), w = 0.030 + 0.020 * d, go = smoothstep(0.0, 0.10, d) * (1.0 - smoothstep(0.5, 1.45, d)), wake = smoothstep(w + px + 0.02, w - px - 0.01, arm) * go, under = smoothstep(w + 0.08, w, arm) * go;
		light = max(light * 0.80, wake * 0.75); c = mix(vec3(0.004, 0.050, 0.16), mix(vec3(0.45, 0.88, 1.0), vec3(0.95, 1.0, 1.0), light), light); a = max(light * 0.92, max(shade, under) * 0.42);
	} else {          // the wind they ride on: long gusts in two bands that swing about each other, now and then a leaf. Over a tower they are thin threads
		float light = 0.0, shade = 0.0, gap = 7.4;
		for (int i = 0; i < 2; i++) {
			float f = float(i), d = behind(u, gap, 2.6, f * 3.4), y = (f - 0.5) * 0.56 + 0.18 * sin(u * 0.85 + f * 2.4 - TIME * 0.6), w = mix(0.072, 0.012, smoothstep(0.0, 6.0, d)) * smoothstep(0.0, 0.5, d) * mix(0.42, 1.0, thin), go = smoothstep(0.0, 0.35, d) * (1.0 - smoothstep(2.5, 6.4, d)) * mix(0.60, 1.0, thin);
			float at = abs(x - y); light = max(light, smoothstep(w + px, w - px, at) * go); shade = max(shade, smoothstep(w + 0.09, w * 0.5, at) * go * thin);
		}
		float lap = 11.0, d = behind(u, lap, 2.2, 0.0), t = TIME * 5.0; vec2 q = vec2(x - 0.32 * sin(TIME * 0.9 + u * 0.1), d - 0.3); float turn = 0.7 * sin(t * 0.5); q = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * q; q.x /= 0.35 + 0.65 * abs(cos(t * 0.37));
		q /= 1.5; float leaf = abs(q.y) < 0.20 ? smoothstep(px, -px, abs(q.x) - 0.085 * (1.0 - q.y * q.y / 0.04)) : 0.0;
		c = mix(vec3(0.10, 0.20, 0.42), vec3(0.93, 0.98, 1.0), light); a = max(light * 0.88, shade * 0.30); c = mix(c, vec3(0.80, 0.30, 0.03) * (0.7 + 0.5 * step(0.0, q.x)), leaf); a = max(a, leaf);
	}
	if ((ends & 1) == 1) a *= smoothstep(0.0, 0.75, over);
	if ((ends & 2) == 2) a *= 1.0 - smoothstep(LONG - 0.75, LONG, over);
	a *= through < 1.0 ? mix(through, 0.55, strong) : 1.0; ALBEDO = c * mix(vec3(1.0), vec3(0.42, 0.50, 0.68), night); ALPHA = clamp(a * (1.0 + 0.15 * strong), 0.0, 1.0);
}
