shader_type spatial;
render_mode skip_vertex_transform, unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Everything a blow throws about, in one single batch (blaze.gd): sparks, dust, the star of a hit, rings, scorched ground, rime, cracks, splinters, spikes of ice, wisps, coins, light on the ground, the trail of a shot, lightning, arrows, what shoots out of a mouth, the shadow of a stone, billows and tongues of fire.
// Each one knows its whole flight from the start, so nobody moves it: x = how it starts, y = (when, how long it lives, its size), z = (how it falls, how the air holds it, how long it is drawn out), origin = from where. INSTANCE_CUSTOM = (which of them, luck, two numbers of its own)
// Colour and cover come apart (premultiplied): cover 0 is pure light, cover 1 hides what lies behind.
uniform float now = 0.0;
global uniform float night_amount;
varying flat int what; varying vec4 tint; varying float k; varying float luck; varying vec2 own; varying vec2 long_;
// what is small is drawn larger the further away the eye is, or an arrow is a scratch of one dot from where the game is played
float afar(float away){ return mix(1.0, 1.6, smoothstep(13.0, 36.0, away)); }
void vertex(){
	vec3 v = MODEL_MATRIX[0].xyz, b = MODEL_MATRIX[1].xyz, c = MODEL_MATRIX[2].xyz, o = MODEL_MATRIX[3].xyz; float a = now - b.x; k = a / max(b.y, 0.001);
	what = int(INSTANCE_CUSTOM.x + 0.5); luck = INSTANCE_CUSTOM.y; own = INSTANCE_CUSTOM.zw; tint = COLOR; long_ = vec2(1.0);
	if (a < 0.0 || k > 1.0) { VERTEX = vec3(0.0, 0.0, 9.0); }
	else {
		vec2 q = VERTEX.xy * 2.0; float size = b.z * 0.5, d = max(c.y, 0.01), held = exp(-d * a); vec3 p = o + v * (1.0 - held) / d - vec3(0.0, 0.5 * c.x * a * a, 0.0), at;
		if (what == 0) {          // a spark, drawn out along its flight
			vec3 s = v * held - vec3(0.0, c.x * a, 0.0); at = (VIEW_MATRIX * vec4(p, 1.0)).xyz; vec2 dir = (VIEW_MATRIX * vec4(s, 0.0)).xy; float fast = length(dir); dir = fast > 0.01 ? dir / fast : vec2(1.0, 0.0);
			size *= 1.0 - smoothstep(0.45, 1.0, k); at.xy += dir * q.x * size * (1.0 + c.z * fast) + vec2(-dir.y, dir.x) * q.y * size;
		} else if (what == 3 || what == 4 || what == 5 || what == 6 || what == 11 || what == 16 || what == 19) {          // flat on the ground
			float s = luck * 6.283, grow = what == 11 || what == 19 ? 1.0 : what == 3 ? 1.0 : what == 16 ? mix(0.20, 1.0, k * k) : 0.55 + 0.45 * smoothstep(0.0, min(0.09 / max(b.y, 0.01), 0.5), k); vec2 e = mat2(vec2(cos(s), sin(s)), vec2(-sin(s), cos(s))) * q * size * grow;
			at = (VIEW_MATRIX * vec4(o + vec3(e.x, 0.0, e.y), 1.0)).xyz; at *= 1.0 - 0.10 / max(-at.z, 1.0);          // a hand's breadth nearer to the eye: it never fights with the ground
		} else if (what == 8) {          // a spike of ice: shoots up out of the ground, leaning
			float up = (1.0 - pow(1.0 - min(k / 0.10, 1.0), 3.0)) * (1.0 - smoothstep(0.62, 1.0, k)); vec3 side = normalize(cross(v, CAMERA_POSITION_WORLD - o) + vec3(0.00001));
			at = (VIEW_MATRIX * vec4(o + v * (q.y * 0.5 + 0.5) * up + side * q.x * size * (0.6 + 0.4 * up), 1.0)).xyz;
		} else if (what == 12) {          // the trail of a shot: from where it was a moment ago to where it is. v = the way, c.x = how high the arc, c.y = how long the tail is, in seconds; own.x = seconds it flies. c.z: 1 = one piece of a longer line, even all along; below 0 = so many seconds behind the shot (an arrow drawn by its own card flies in front of it)
			float fly = max(own.x, 0.01), t1 = clamp((a + min(c.z, 0.0)) / fly, 0.0, 1.0), t0 = clamp((a - c.y) / fly, 0.0, 1.0); vec3 p1 = o + v * t1 + vec3(0.0, sin(t1 * PI) * c.x, 0.0), p0 = o + v * t0 + vec3(0.0, sin(t0 * PI) * c.x, 0.0), way = p1 - p0; long_ = vec2(length(way), max(c.z, 0.0)); size *= mix(afar(distance(CAMERA_POSITION_WORLD, o)), 1.0, smoothstep(0.12, 0.28, size));
			vec3 side = normalize(cross(way + vec3(0.0001), CAMERA_POSITION_WORLD - p1)); at = (VIEW_MATRIX * vec4(mix(p0, p1, q.x * 0.5 + 0.5) + side * q.y * size, 1.0)).xyz;
		} else if (what == 14) {          // an arrow or a quarrel: flies the arc of its trail (own.x = seconds on the way, c.x = how high), or stands in the ground and quivers (own.x = 0). v = the way it points, c.z = its length, own.y = which of them
			float big = afar(distance(CAMERA_POSITION_WORLD, o)), l = c.z * big; vec3 tip = o, dir = normalize(v + vec3(0.0001)); if (own.x > 0.0) { float t1 = min(a / own.x, 1.0); tip = o + v * t1 + vec3(0.0, sin(t1 * PI) * c.x, 0.0); dir = normalize(v + vec3(0.0001, cos(t1 * PI) * PI * c.x, 0.0)); }
			vec3 side = normalize(cross(dir, CAMERA_POSITION_WORLD - tip) + vec3(0.00001)); if (own.x <= 0.0) dir = normalize(dir + side * sin(a * 50.0) * 0.22 * exp(-a * 5.0));
			at = (VIEW_MATRIX * vec4(tip - dir * l * (0.5 - q.x * 0.5) + side * q.y * size * big, 1.0)).xyz; at *= 1.0 - 0.12 / max(-at.z, 1.0);
		} else if (what == 15) {          // out of a mouth, or through whom it struck: along v, size = how wide it opens
			float big = afar(distance(CAMERA_POSITION_WORLD, o)); vec3 side = normalize(cross(v, CAMERA_POSITION_WORLD - o) + vec3(0.00001)); at = (VIEW_MATRIX * vec4(o + v * big * (q.x * 0.5 + 0.5) + side * q.y * size * big, 1.0)).xyz; at *= 1.0 - 0.25 / max(-at.z, 1.0);
		} else if (what == 18) {          // a tongue of fire that stands on the ground
			float up = smoothstep(0.0, 0.14, k) * (1.0 - 0.45 * smoothstep(0.55, 1.0, k)); at = (VIEW_MATRIX * vec4(o + vec3(0.0, (q.y * 0.5 + 0.5) * size * 2.0 * up, 0.0), 1.0)).xyz; at.x += q.x * size * 0.62; at *= 1.0 - 0.20 / max(-at.z, 1.0);
		} else if (what == 13) {          // lightning from o along v
			vec3 side = normalize(cross(v, CAMERA_POSITION_WORLD - o) + vec3(0.00001)); at = (VIEW_MATRIX * vec4(o + v * (q.x * 0.5 + 0.5) + side * q.y * size, 1.0)).xyz; long_.x = length(v);
		} else {
			at = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
			if (what == 17) { size *= mix(0.42, 1.0, 1.0 - pow(1.0 - min(k * 1.6, 1.0), 2.0)); at.z += size * 0.5; }
			else if (what == 1) { size *= mix(0.40, 1.0, 1.0 - pow(1.0 - min(k * 1.4, 1.0), 3.0)); at.z += size * 0.6; }
			else if (what == 2) { size *= 0.75 + 0.25 * smoothstep(0.0, 0.25, k); at *= 1.0 - 0.9 / max(-at.z, 1.0); }
			else if (what == 7) { size *= 1.0 - smoothstep(0.75, 1.0, k); float s = luck * 6.283 + a * (luck - 0.5) * 30.0; q = mat2(vec2(cos(s), sin(s)), vec2(-sin(s), cos(s))) * q; q.y *= 0.45 + 0.55 * abs(cos(a * 9.0 + luck * 9.0)); }
			else if (what == 9) { q.y *= 1.9; size *= mix(0.6, 1.0, k); at.x += 0.10 * sin(a * 7.0 + luck * 6.3); }
			else if (what == 10) { float s = cos(a * 13.0 + luck * 6.3); q.x *= max(abs(s), 0.16); long_.x = s; size *= 1.0 - smoothstep(0.8, 1.0, k); }
			at.xy += q * size;
		}
		VERTEX = at;
	}
	NORMAL = vec3(0.0, 0.0, 1.0);
}
float dice(float n){ return fract(sin(n * 12.9898) * 43758.5453); }
float wave(float x, float s){ float i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(dice(i + s), dice(i + 1.0 + s), f) * 2.0 - 1.0; }
float dice2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float cloud(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice2(i), dice2(i + vec2(1.0, 0.0)), f.x), mix(dice2(i + vec2(0.0, 1.0)), dice2(i + vec2(1.0, 1.0)), f.x), f.y); }
// fire of any colour: soot, deep glow, its own colour, bright, white
vec3 burn(float h, vec3 t){ vec3 c = mix(vec3(0.060, 0.045, 0.050), t * t * 0.55, smoothstep(0.02, 0.24, h)); c = mix(c, t * 1.25, smoothstep(0.20, 0.48, h)); c = mix(c, mix(t, vec3(1.0, 0.86, 0.40), 0.48) * 1.40, smoothstep(0.50, 0.76, h)); return mix(c, vec3(1.65, 1.50, 1.10), smoothstep(0.82, 1.0, h)); }
void fragment(){
	float dot_ = fwidth(UV.y) * 2.0;          // one dot of the screen, measured across the card
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0); float r = length(q), a = atan(q.y, q.x), in_ = max(1.0 - r, 0.0); vec3 lit = tint.rgb * mix(vec3(1.0), vec3(0.42, 0.52, 0.66), night_amount), c = vec3(0.0); float cover = 0.0;
	if (what == 0) { float g = clamp(in_ * in_ * 0.7 + 0.85 * smoothstep(0.40, 0.75, in_), 0.0, 1.0); c = mix(tint.rgb, vec3(1.0), 0.45 * smoothstep(0.70, 1.0, in_) * (1.0 - k)) * 1.25 * g * tint.a; cover = smoothstep(0.35, 0.8, in_) * 0.7 * tint.a; }
	else if (what == 1) {          // a lump of dust or smoke: light from above, still glowing if it comes out of a fire (own.x)
		float n = cloud(q * 2.2 + luck * 37.0 - vec2(0.0, k * 0.9)) * 0.65 + cloud(q * 4.7 - luck * 19.0) * 0.35, e = r * 1.04 + (n - 0.5) * 1.05; cover = tint.a * (1.0 - smoothstep(0.36, 0.96, e)) * (1.0 - smoothstep(0.88, 1.0, r)) * (1.0 - smoothstep(0.28, 1.0, k));          // torn at its edge, not a ball
		float up = smoothstep(-0.60, 0.70, q.y * 0.8 - q.x * 0.35 + 0.25 * in_ + (n - 0.5) * 0.9), hot = own.x * (1.0 - smoothstep(0.05, 0.55, k)); c = lit * mix(0.52, 1.12, up) + vec3(1.0, 0.34, 0.06) * hot * (1.1 - up * 0.5); c *= cover;
	} else if (what == 2) {          // the star of a hit: uneven rays round a white heart
		float n = 5.0 + floor(luck * 3.0), ray = pow(max(0.5 + 0.5 * cos(a * n + luck * 20.0), 0.0), 9.0) * (0.72 + 0.28 * sin(a * 2.0 + luck * 33.0)), ray2 = pow(max(0.5 + 0.5 * cos(a * (n + 4.0) - luck * 50.0), 0.0), 12.0) * 0.55, go = 1.0 - k; go *= go;
		float edge = 0.16 + 0.80 * max(ray, ray2) * (0.45 + 0.55 * go), star = smoothstep(edge, edge * 0.45, r), heart = smoothstep(0.42, 0.0, r), halo = in_ * in_ * 0.42; float solid = clamp(max(star, heart), 0.0, 1.0) * smoothstep(0.0, 0.35, go); c = (mix(tint.rgb * 1.15, vec3(1.0, 0.98, 0.92) * 1.25, clamp(heart * 1.2 + star * smoothstep(0.55, 0.0, r) * 0.6, 0.0, 1.0)) * solid + tint.rgb * halo * 0.8 * go) * tint.a; cover = solid * 0.92 * tint.a;
	} else if (what == 3) {          // a ring that runs out; own.x = 1: made of dust, else of light
		float at = 1.0 - pow(max(1.0 - k, 0.0), 3.0), w = mix(0.26, 0.07, at), d = (r - at * (1.0 - 0.10)) / w, line = max(1.0 - abs(d), 0.0) * smoothstep(1.0, 0.94, r) * (0.75 + 0.25 * sin(a * 9.0 + luck * 30.0)), in2 = smoothstep(at, 0.0, r) * step(r, at) * 0.12; c = tint.rgb * (line * 0.75 + line * line * 0.45 + in2 * 0.5) * (1.0 - k) * tint.a; cover = line * 0.65 * (1.0 - k) * tint.a;
	} else if (what == 4) {          // scorched ground: soot, red cracks in it that go out first
		float e = r * (1.0 + 0.13 * sin(a * 5.0 + luck * 30.0) + 0.08 * sin(a * 9.0 - luck * 50.0)), soot = 1.0 - smoothstep(0.45, 0.98, e); cover = soot * 0.72 * tint.a * (1.0 - smoothstep(0.55, 1.0, k)); vec2 g = q * 4.0 + luck * 9.0;
		float vein = smoothstep(0.16, 0.0, abs(sin(g.x + 1.6 * sin(g.y * 1.3)) * sin(g.y * 1.1 + 1.3 * sin(g.x * 0.9)))), hot = (1.0 - smoothstep(0.05, 0.60, k)) * soot; vein *= 0.55 + 0.45 * sin(g.x * 1.7 + g.y * 2.3); vec3 coal = tint.rgb * mix(vec3(1.0), tint.rgb * 0.8, smoothstep(0.0, 0.18, k));          // it cools from yellow to red
		c = vec3(0.020, 0.014, 0.018) * cover + coal * (vein * 1.2 + pow(in_, 1.5) * 0.9 * (1.0 - smoothstep(0.0, 0.22, k))) * hot;
	} else if (what == 5) {          // rime: a thin sheet of ice in broken plates, deep blue so that whoever stands on it stays the brightest thing there, pale at the cracks
		vec2 p = q * 3.1 + luck * 40.0, home = floor(p), mine = vec2(0.0); float d1 = 9.0, d2 = 9.0; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 g = home + vec2(float(x), float(y)); g += vec2(dice(g.x * 7.1 + g.y * 3.7), dice(g.x * 2.3 + g.y * 9.1 + 5.0)) * 0.9; float w = distance(p, g); if (w < d1) { d2 = d1; d1 = w; mine = g; } else if (w < d2) d2 = w; }
		float seam = smoothstep(0.11, 0.02, d2 - d1), away = length(mine - luck * 40.0) / 3.1, plate = step(away, 0.74) * smoothstep(1.0, 0.94, r), shade = dice(mine.x * 5.0 + mine.y * 11.0), out_ = 1.0 - smoothstep(0.55 + 0.3 * shade, 1.0, k); cover = plate * mix(0.50, 0.70, seam) * out_ * tint.a; c = mix(tint.rgb * mix(vec3(0.10, 0.26, 0.56), vec3(0.20, 0.44, 0.76), shade), vec3(0.62, 0.88, 1.0), seam * 0.62) * cover * mix(1.0, 0.72, night_amount);
	} else if (what == 6) {          // the ground has cracked under something heavy: a dent, and rays that grow thinner
		float n = 7.0, s = a / 6.2832 * n + 0.13 * sin(r * 13.0 + luck * 20.0) + 0.07 * sin(r * 29.0) + luck * 7.0, id = mod(floor(s), n), b = abs(fract(s) - 0.5) * r, far = 0.55 + 0.42 * dice(id + luck * 9.0), ray = smoothstep(0.085 * (1.0 - r / far) + 0.006, 0.0, b) * step(r, far) * smoothstep(0.10, 0.2, r), dent = 1.0 - smoothstep(0.16, 0.42, r * (1.0 + 0.1 * sin(a * 6.0 + luck * 9.0)));
		cover = clamp(ray * 0.9 + dent * 0.60, 0.0, 1.0) * tint.a * (1.0 - smoothstep(0.60, 1.0, k)); c = vec3(0.045, 0.035, 0.035) * cover + tint.rgb * (ray + dent * 0.35) * own.x * 0.8 * (1.0 - smoothstep(0.0, 0.35, k));
	} else if (what == 7) {          // a splinter of stone, wood or armour
		float edge = 0.62 + 0.18 * sin(a * 3.0 + luck * 25.0) + 0.10 * sin(a * 5.0 - luck * 40.0); cover = 1.0 - smoothstep(edge - 0.08, edge, r); c = lit * mix(0.62, 1.30, step(0.0, q.y + q.x * 0.6)) * cover; }
	else if (what == 8) { float y = q.y * 0.5 + 0.5, w = (1.0 - y) * 0.85 * (0.75 + 0.25 * smoothstep(0.0, 0.2, y)), in3 = smoothstep(w, w - 0.12, abs(q.x)), side = step(0.12 * sin(y * 9.0 + luck * 9.0), q.x), out_ = 1.0 - smoothstep(0.7, 1.0, k); cover = in3 * 0.86 * out_ * tint.a; c = (mix(tint.rgb * 0.55, mix(tint.rgb, vec3(1.0), 0.55), side) + vec3(0.5, 0.6, 0.6) * smoothstep(0.5, 1.0, y)) * cover * mix(1.0, 0.88, night_amount); }
	else if (what == 9) { vec2 w = vec2(q.x + 0.28 * sin(q.y * 3.0 + k * 9.0 + luck * 9.0) * (0.5 - q.y * 0.5), q.y); float body = smoothstep(0.62, 0.0, length(vec2(w.x * 1.9 * (1.0 + max(-w.y, 0.0) * 0.6), w.y - 0.2))), go = smoothstep(0.0, 0.12, k) * (1.0 - smoothstep(0.35, 1.0, k)); c = tint.rgb * (body + body * body * 0.8) * go * tint.a; cover = body * go * 0.18; }
	else if (what == 10) { cover = 1.0 - smoothstep(0.80, 0.92, r); c = mix(vec3(0.95, 0.60, 0.10), vec3(1.0, 0.88, 0.36), smoothstep(0.1, -0.1, r - 0.62)) * (0.85 + 0.55 * pow(abs(long_.x), 6.0)) * cover; }
	else if (what == 11) { float g = in_ * in_ * (3.0 - 2.0 * in_); float w = g * min(tint.a, 1.0) * 0.30 * smoothstep(0.0, 0.08, k) * (1.0 - smoothstep(0.15, 1.0, k)); c = tint.rgb * 0.85 * w; cover = w; }          // covers as much as it shines, so that no heap of them turns white
	else if (what == 12) { float x = UV.x, y = abs(q.y), after = 1.0 - smoothstep(own.x, max(own.y, own.x + 0.10), k * own.y), w = mix(x * sqrt(max(1.0 - pow(smoothstep(0.70, 1.0, x), 2.0), 0.0)) + 0.001, 1.0, long_.y); float body = smoothstep(w, w * 0.2, y) * w; c = (tint.rgb * body * 1.2 + vec3(1.0) * smoothstep(w * 0.40, 0.0, y) * w * w * 0.8) * tint.a * after; cover = body * 0.65 * tint.a * after; }
	else if (what == 14) {          // steel in front, wood, feathers in the colour of whose tower it is; a dark rim, so that it also reads on the lit road
		bool heavy = own.y > 0.5; float s = UV.x, y = abs(q.y), neck = heavy ? 0.68 : 0.74, thin = heavy ? 0.30 : 0.20, head = step(neck, s) * (1.0 - s) / (1.0 - neck) * (heavy ? 0.78 : 0.70), shaft = step(0.03, s) * step(s, neck + 0.05) * thin, vane = smoothstep(0.0, 0.05, s) * smoothstep(0.34, 0.24, s) * 0.60, w = max(max(head, shaft), vane);
		w *= own.x > 0.0 ? 1.0 : 1.0 - smoothstep(neck + 0.02, neck + 0.06, s); float in4 = smoothstep(w + dot_, w - dot_, y) * step(0.001, w), rim = smoothstep(w + 0.26 + dot_, w + 0.10, y) * step(0.001, w), out_ = own.x > 0.0 ? 1.0 : 1.0 - smoothstep(0.78, 1.0, k), up = 0.78 + 0.44 * step(0.0, q.y);
		vec3 paint = s > neck ? vec3(0.84, 0.90, 1.0) * 1.15 : vane > shaft && y > thin * 0.8 ? tint.rgb * 0.92 : vec3(0.52, 0.32, 0.16); cover = max(in4, rim * 0.70) * out_ * tint.a; c = paint * up * in4 * mix(1.0, own.x > 0.0 ? 0.95 : 0.62, night_amount) * out_ * tint.a;
	} else if (what == 15) {          // a jet: opens, tears into points in front, and leaves the mouth behind
		float s = UV.x, y = abs(q.y), far = 0.80 + 0.20 * wave(q.y * 2.6 + 3.0, floor(luck * 50.0)), w = mix(0.20, 0.95, sqrt(s)), body = smoothstep(w, w * 0.45, y) * smoothstep(far, far * 0.45, s) * smoothstep(k * 1.25 - 0.30, k * 1.25, s + 0.02) * (1.0 - smoothstep(0.55, 1.0, k)), core = smoothstep(w * 0.55, 0.0, y) * smoothstep(0.62, 0.0, s);
		c = (tint.rgb * 1.10 + vec3(1.0, 0.96, 0.88) * core * 0.9) * body * tint.a; cover = body * 0.72 * tint.a;
	} else if (what == 16) { cover = (in_ * in_ * 0.40 + in_ * 0.48) * tint.a * smoothstep(0.0, 0.10, k); c = vec3(0.010, 0.010, 0.022) * cover; }          // a stone is still up there: here it will fall
	else if (what == 17) {          // fire that rolls: white when it is young, then its colour, then soot
		float n = cloud(q * 2.1 + luck * 41.0 + vec2(0.0, -k * 1.6)) * 0.56 + cloud(q * 4.9 - luck * 23.0 - vec2(0.0, k * 2.6)) * 0.44, e = r + (n - 0.5) * 1.55, heat = clamp(own.x * 0.76 - k * 1.10 - max(e, 0.0) * 0.42 + (n - 0.5) * 1.25, 0.0, 1.0);          // torn, never a ball
		cover = (1.0 - smoothstep(0.46, 0.92, e)) * (1.0 - smoothstep(0.80, 1.0, r)) * (1.0 - smoothstep(0.45, 1.0, k)) * mix(0.30, 1.0, smoothstep(0.02, 0.26, heat)) * tint.a;          // (its soot is thin: one sees whoever stands in it)
		c = burn(heat, tint.rgb) * cover;
	} else if (what == 18) {          // a flame that licks upwards
		float y = q.y * 0.5 + 0.5, x = q.x + 0.34 * y * wave(y * 2.4 - now * 3.4 + luck * 20.0, luck * 90.0), n = cloud(vec2(x * 1.7 + luck * 30.0, y * 2.3 - now * 2.9)), body = 0.74 * sqrt(max(1.0 - y, 0.0)) * smoothstep(-0.05, 0.14, y) - abs(x) + (n - 0.5) * 0.95 * (0.22 + y);
		cover = smoothstep(0.0, 0.15, body) * (1.0 - smoothstep(0.65, 1.0, k)) * tint.a * 0.92; c = burn(clamp(body * 1.50 + 0.14 - y * 0.24 - k * 0.25, 0.0, 1.0), tint.rgb) * cover;
	} else if (what == 19) {          // foam that runs round and inwards
		float s = a * 3.0 + 7.0 * sqrt(r) + k * 15.0, arm = pow(0.5 + 0.5 * sin(s), 3.0), thin = pow(0.5 + 0.5 * sin(s * 2.0 + 1.3 + luck * 6.0), 6.0) * 0.5, n = 0.55 + 0.75 * cloud(q * 5.0 + luck * 20.0), body = clamp((arm + thin) * n, 0.0, 1.0) * smoothstep(1.0, 0.80, r) * smoothstep(0.10, 0.34, r) * smoothstep(0.0, 0.12, k) * (1.0 - smoothstep(0.45, 1.0, k));
		cover = body * 0.62 * tint.a; c = mix(tint.rgb, vec3(1.0), 0.35 * arm) * body * 0.80 * tint.a * mix(1.0, 0.72, night_amount);
	} else if (what == 13) {
		float x = UV.x * long_.x, beat = floor(k * 4.0), ends = min(min(UV.x, 1.0 - UV.x) * 5.0, 1.0), s = luck * 90.0 + beat * 17.0, mid = (wave(x * 1.7, s) * 0.55 + wave(x * 5.0, s + 5.0) * 0.25) * ends, d = abs(q.y - mid), twig = abs(q.y - mid - wave(x * 2.6, s + 31.0) * 0.7 * smoothstep(0.1, 0.9, wave(x * 0.8, s + 60.0))), go = (1.0 - k) * (0.65 + 0.35 * step(0.5, fract(k * 4.0)) + 0.35 * step(k, 0.2));
		float core = smoothstep(0.075, 0.02, d), wide = smoothstep(0.17, 0.08, d); c = (tint.rgb * (smoothstep(0.42, 0.0, d) * 0.45 + smoothstep(0.08, 0.0, twig) * 0.8) + mix(tint.rgb, vec3(1.15), core) * wide) * go * tint.a; cover = clamp(wide * go * 0.95, 0.0, 1.0); }
	bool bad = any(isnan(c)) || any(isinf(c)) || isnan(cover); ALBEDO = bad ? vec3(0.0) : min(c, vec3(8.0)); ALPHA = bad ? 0.0 : clamp(cover, 0.0, 1.0);          // one dot without a number, and the shine of bright things makes a white ball of it
}
