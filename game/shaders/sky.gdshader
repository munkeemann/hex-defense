shader_type sky;
// The far country: a mist that the edge of the land melts into, mountains, clouds, the sun and the moon in the notch, the stars.
// Angles are in degrees. The horizon is drawn DIP degrees low, because the valley stands high above the mist (the same number as in daylight.gd).
// For the cube that lights and mirrors the land (AT_CUBEMAP_PASS) it paints a plain soft light instead. No TIME here: it would redraw that cube every frame.
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform float day_clock;
global uniform vec2 sky_sun;                         // the two discs: across, up. Global, because they follow the eye: a value of its own that changes would redraw that cube too
global uniform vec2 sky_moon;
const float DIP = 12.5;
uniform vec3 sky_mid = vec3(0.35, 0.60, 0.90);
uniform vec3 sky_top = vec3(0.10, 0.28, 0.65);
uniform vec3 ridge = vec3(0.30, 0.45, 0.65);
uniform vec3 cloud = vec3(1.0);
uniform float sun_size = 3.0;
uniform float sun_on = 1.0;
uniform vec3 sun_tint = vec3(1.0, 0.8, 0.5);
uniform float low = 0.0;                             // 1 = the sun stands in the notch: gold, rose and violet
uniform float moon_on = 0.0;
const float MOON = 4.0;
uniform float stars = 0.0;
uniform float front = 0.0;                           // the end of the valley; the seam of the clouds and mountains lies opposite
uniform float peaks_on = 1.0;                        // painted snow mountains left and right of the notch; 0 when real ones stand there
uniform vec3 amb_top = vec3(0.5);
uniform vec3 amb_side = vec3(0.4);
uniform vec3 amb_low = vec3(0.3);
uniform vec3 amb_key = vec3(0.0);
uniform vec3 key_dir = vec3(0.0, 1.0, 0.0);
float h1(float x){ x = fract(x * 0.1031); x *= x + 33.33; x *= x + x; return fract(x); }
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n1(float x){ float i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f); return mix(h1(i), h1(i + 1.0), f); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float peaks(float a, float s){ float t = abs(fract(a) - 0.5) * 2.0; return (1.0 - t) * mix(0.55, 1.0, h1(floor(a) + s)); }
float far_peaks(float w){ float a = abs(w); return mix(1.6, 11.5, smoothstep(9.0, 34.0, a)) * (max(peaks(w * 0.060 + 0.31, 2.0), peaks(w * 0.093 + 0.70, 7.0) * 0.86) * 0.92 + n1(w * 0.9) * 0.10 + n1(w * 2.7) * 0.03); }
float crater(vec2 q, vec2 at, float r){ float d = length(q - at) / r; return smoothstep(1.0, 0.72, d) * (0.75 + 0.35 * smoothstep(-0.6, 0.8, dot(q - at, vec2(-0.6, 0.8)) / r)) - 0.5 * smoothstep(1.28, 1.04, d) * smoothstep(0.86, 1.04, d) * smoothstep(0.2, -0.8, dot(q - at, vec2(-0.6, 0.8)) / r); }      // darker toward the light, a bright lip on the far side
// one long bank of evening cloud: x = how thick, y = how near its lit lower edge
vec2 long_bank(vec2 q, vec2 at, vec2 size, float tilt, float salt){ q -= at; q.y += q.x * tilt; float w = (n2(vec2(q.x * 0.16 + salt, q.y * 0.5)) - 0.5) * 1.5 + (n2(vec2(q.x * 0.45 - salt, q.y * 1.4)) - 0.5) * 0.6; q /= size; float d = length(q) + w * 0.62; return vec2(smoothstep(1.0, 0.42, d), smoothstep(0.15, -0.75, q.y + w * 0.35)); }
void sky(){
	if (AT_CUBEMAP_PASS) {
		vec3 c = mix(amb_side, EYEDIR.y > 0.0 ? amb_top : amb_low, smoothstep(0.0, 0.85, abs(EYEDIR.y)));
		COLOR = c + amb_key * pow(max(dot(normalize(EYEDIR + vec3(0.0, 0.001, 0.0)), key_dir), 0.0), 2.0);
	} else {
		float el = degrees(asin(clamp(EYEDIR.y, -1.0, 1.0))) + DIP, az = degrees(atan(EYEDIR.x, -EYEDIR.z));
		vec3 mist = mist_color.rgb * mist_light; float way = mod(az - front + 180.0, 360.0) - 180.0;
		vec2 q = vec2(mod(az - sky_sun.x + 180.0, 360.0) - 180.0, el - sky_sun.y); float d = length(q), off = q.x, aside = smoothstep(8.0, 46.0, abs(q.x));
		vec3 c = mix(mix(mist, sky_mid, smoothstep(0.0, mix(9.0, 4.0, low), el)), sky_top, mix(smoothstep(5.0, 34.0, el), smoothstep(1.0, 17.0, el + aside * 5.0) * (0.75 + 0.25 * aside), low));
		c *= mix(vec3(1.0), vec3(1.34, 1.16, 1.02), low);          // the evening sky is full of light
		// stars: small ones, and a few big four-pointed ones
		if (stars > 0.01 && el > 0.0) for (int k = 0; k < 2; k++) {
			float s = k == 0 ? 1.5 : 7.0; vec2 g = vec2(way, el) / s, id = floor(g), f = fract(g) - 0.5; float h = h2(id + float(k) * 17.0);
			if (h > (k == 0 ? 0.72 : 0.62)) {
				f -= (vec2(h2(id + 3.1), h2(id + 7.7)) - 0.5) * 0.6; f *= s; float tw = 0.65 + 0.35 * sin(day_clock * (1.5 + h * 2.0) + h * 90.0);
				float b = k == 0 ? smoothstep(0.11, 0.03, length(f)) * h : max(smoothstep(0.42, 0.0, abs(f.x) + abs(f.y) * 7.0), smoothstep(0.55, 0.0, abs(f.y) + abs(f.x) * 7.0)) + smoothstep(0.14, 0.05, length(f));
				c += vec3(0.75, 0.86, 1.0) * b * tw * stars * smoothstep(1.0, 12.0, el);
			}
		}
		// the sun: a clear disc in a wide warm glow
		float wide = sun_on * (mix(0.42, 0.60, low) * exp(-d * d / mix(70.0, 130.0, low)) + 0.30 * exp(-length(q * vec2(0.42, 1.2)) / 8.0));
		c = mix(c, sun_tint * mix(vec3(1.12, 1.18, 1.15), vec3(1.46, 1.46, 1.52), low), clamp(wide * 1.25, 0.0, 0.92)) + sun_tint * sun_on * mix(0.55, 0.80, low) * exp(-max(d - sun_size, 0.0) / mix(1.3, 1.7, low));
		c = mix(c, mix(vec3(1.85, 1.55, 0.95), mix(vec3(1.75, 1.22, 0.34), vec3(1.95, 1.75, 1.05), smoothstep(sun_size + 0.3, sun_size - 1.0, d)), low), smoothstep(sun_size + mix(0.55, 0.80, low), sun_size - mix(0.45, 0.75, low), d) * min(sun_on * 2.0, 1.0));          // in the evening its rim is soft and golden
		if (low > 0.0) c = mix(c, mix(vec3(0.71, 0.55, 0.66), vec3(0.90, 0.60, 0.52), smoothstep(1.5, 4.5, el)) * (1.0 - 0.12 * smoothstep(4.0, 9.0, el)), low * smoothstep(15.0, 38.0, abs(off)) * 0.62);          // away from the sun the evening is pale lilac
		// the moon: big, soft craters, a halo and one thin ring
		q = vec2(mod(az - sky_moon.x + 180.0, 360.0) - 180.0, el - sky_moon.y); d = length(q);
		c += vec3(0.42, 0.60, 1.0) * moon_on * (0.34 * exp(-d * d / 90.0) + 0.05 * smoothstep(0.6, 0.0, abs(d - MOON * 1.9)));
		q /= MOON;
		vec2 sway = (vec2(n2(q * 2.3 + 4.0), n2(q * 2.3 + 11.0)) - 0.5) * 0.45;          // two wide faint seas with ragged shores, a few small craters: a calm old face
		float seas = smoothstep(0.62, 0.20, length((q + sway - vec2(-0.26, 0.24)) * vec2(1.0, 1.25))) + 0.8 * smoothstep(0.46, 0.12, length((q + sway - vec2(0.34, -0.22)) * vec2(1.2, 1.0))) + 0.35 * smoothstep(0.45, 0.75, n2(q * 3.1 + vec2(3.3, 8.1)));
		float pits = 0.95 * clamp(seas, 0.0, 1.0) + 0.45 * (crater(q, vec2(0.40, 0.46), 0.12) + crater(q, vec2(-0.50, -0.42), 0.15) + crater(q, vec2(0.02, -0.70), 0.10));
		vec3 face = mix(vec3(0.95, 0.97, 1.0), vec3(0.40, 0.53, 0.82), clamp(pits * 0.95 + smoothstep(0.50, 1.08, length(q - vec2(-0.12, 0.14))) * 0.60, 0.0, 1.0));
		c = mix(c, face * 0.88, smoothstep(1.02, 0.97, length(q)) * min(moon_on * 1.6, 1.0));
		// long thin clouds, bright toward whichever light is up (near the seam behind the player they turn into their own mirror image)
		float seam = smoothstep(150.0, 176.0, abs(way)), bank = 0.0; vec2 grain = mix(vec2(0.055, 0.26), vec2(0.030, 0.30), low);
		for (int k = 0; k < 2; k++) { if (k == 1 && seam <= 0.0) break; vec2 u = vec2((k == 0 ? way : abs(way)) * grain.x + day_clock * 0.004, el * grain.y); bank += (n2(u) * 0.6 + n2(u * 2.3 + 5.0) * 0.28 + n2(u * 5.1 + 9.0) * 0.12) * (k == 0 ? 1.0 - seam : seam); }
		float cl = smoothstep(mix(0.55, 0.44, low), mix(0.76, 0.55, low), bank) * smoothstep(1.0, mix(6.0, 4.0, low), el) * mix(1.0, smoothstep(5.0, 16.0, abs(off)), low) * smoothstep(40.0, 14.0, el);
		float lit = exp(-abs(mod(az - sky_sun.x + 180.0, 360.0) - 180.0) / 24.0) * sun_on, lun = exp(-abs(mod(az - sky_moon.x + 180.0, 360.0) - 180.0) / 20.0) * moon_on;
		vec3 body = mix(cloud * (0.80 + 0.35 * smoothstep(0.52, 0.8, bank)), mix(vec3(1.62, 0.92, 0.48), vec3(0.80, 0.315, 0.385), smoothstep(0.46, 0.55, bank)), low);          // in the evening: rosy bodies with bright golden seams
		c = mix(c, body + sun_tint * low * 0.10 * smoothstep(0.60, 0.50, bank) + sun_tint * lit * mix(0.55, 0.16, low) + vec3(0.30, 0.42, 0.65) * lun * 0.6, cl * mix(0.62, 0.34, low));
		if (low > 0.0) {          // the big rose and orange banks of the picture, gold along their lower edge
			vec2 e = vec2(off, el), k = vec2(0.0); float sway = day_clock * 0.02;
			vec2 b1 = long_bank(e, vec2(-24.0 + sway, 9.7), vec2(15.0, 1.15), 0.05, 1.7), b2 = long_bank(e, vec2(-12.0 + sway, 6.6), vec2(10.0, 1.15), 0.03, 6.1), b3 = long_bank(e, vec2(18.5 + sway, 9.8), vec2(14.0, 1.25), 0.0, 3.4), b4 = long_bank(e, vec2(2.0 + sway, 15.0), vec2(30.0, 1.6), 0.02, 9.3), b5 = long_bank(e, vec2(-54.0 + sway, 11.0), vec2(21.0, 2.0), 0.0, 4.4), b6 = long_bank(e, vec2(56.0 + sway, 10.4), vec2(22.0, 1.9), 0.0, 8.8);
			k = b1; if (b2.x > k.x) k = b2; if (b3.x > k.x) k = b3; if (b4.x > k.x) k = b4; if (b5.x > k.x) k = b5; if (b6.x > k.x) k = b6;
			vec3 rose = mix(vec3(0.95, 0.34, 0.20), vec3(0.76, 0.25, 0.37), smoothstep(8.0, 20.0, abs(off))), gold = vec3(1.25, 0.86, 0.56);
			c = mix(c, mix(rose, gold, k.y * 0.85), k.x * low * 0.72);
		}
		// mountains: one faint blue row along the horizon, before it the high snow mountains that frame the notch
		{
			float w = way * 0.075 + 3.7, top = 3.0 * (peaks(w, 1.0) * 0.55 + peaks(w * 2.3 + 0.4, 4.0) * 0.25 + n1(w * 5.0) * 0.20) * smoothstep(3.0, 12.0, abs(off));
			c = mix(c, mix(mist, ridge, 0.40 * smoothstep(-1.5, top + 1.0, el)) + (sun_tint * lit * 0.20 + vec3(0.35, 0.48, 0.75) * lun * 0.16) * smoothstep(top - 0.55, top, el), smoothstep(top + 0.05, top - 0.05, el));
		}
		if (peaks_on > 0.0) {
			float top = far_peaks(way) * smoothstep(177.0, 165.0, abs(way)), slope = (far_peaks(way + 0.35) - far_peaks(way - 0.35)) * -sign(way), jag = n1(way * 1.9) * 0.5 + n1(way * 5.0) * 0.25;
			float snow = smoothstep(-0.06, 0.06, el / max(top, 0.1) - 0.50 - 0.26 * (jag - 0.35)), sunny = smoothstep(-0.10, 0.25, slope + (jag - 0.35) * 0.35);
			vec3 light = mix(mix(vec3(0.95, 0.97, 1.0), sun_tint * vec3(1.05, 0.90, 0.95), low), vec3(0.42, 0.56, 0.95), moon_on), shade = mix(ridge * 1.05, vec3(0.10, 0.17, 0.40), moon_on);
			vec3 r = mix(mix(shade * 0.55, shade * 0.62 + light * vec3(0.30, 0.17, 0.10), sunny), mix(shade * 1.12, light * 0.92 + 0.04, sunny * 0.85), snow);
			r = mix(mist * mix(1.0, 0.92, low), r, 0.80 * smoothstep(-2.0, 4.5, el) * smoothstep(4.0, 26.0, abs(way)));
			c = mix(c, r, smoothstep(top + 0.06, top - 0.06, el) * peaks_on);
		}
		// below the mountains: a sea of mist in long slow banks
		float sea = n2(vec2(way * 0.10 + day_clock * 0.006, el * 0.55)) * 0.7 + n2(vec2(way * 0.27 - day_clock * 0.01, el * 1.3 + 4.0)) * 0.3, glow = sun_on * low * exp(-abs(mod(az - sky_sun.x + 180.0, 360.0) - 180.0) / 13.0);
		vec3 deep = mix(mist * (1.0 + 0.20 * (sea - 0.45) * smoothstep(-11.0, -3.0, el)), sun_tint * vec3(1.05, 1.0, 0.95), glow * 0.75 * smoothstep(-14.0, 0.0, el)) + (sun_tint * lit * 0.10 * (1.0 - low) + vec3(0.35, 0.48, 0.75) * lun * 0.10) * smoothstep(-7.0, 0.0, el) * sea;
		COLOR = mix(deep, c, smoothstep(-1.2, 0.8, el + (sea - 0.5) * 1.6));
	}
}
