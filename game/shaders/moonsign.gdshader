shader_type canvas_item;
// The sign beside the day (Moon.Sign): the sun, or tonight's moon with its phase. Sharp at every size, bold enough for twenty-four dots.
#include "moon.gdshaderinc"
uniform float night = 0.0;
uniform float both = 1.0;              // by day the moon that comes tonight stands small at the foot of the sun
vec4 over(vec4 a, vec4 b){ float o = b.a + a.a * (1.0 - b.a); return vec4((b.rgb * b.a + a.rgb * a.a * (1.0 - b.a)) / max(o, 1e-4), o); }
vec4 moon(vec2 q, float px){
	float d = length(q), up = sqrt(max(1.0 - d * d, 0.0)), on = smoothstep(-px, px, dot(vec3(q, up), moon_from)); float sea = max(max(moon_blot(q, vec2(-0.30, 0.30), vec2(1.0), 0.36), moon_blot(q, vec2(0.36, 0.06), vec2(1.0), 0.24)), moon_blot(q, vec2(-0.08, -0.44), vec2(1.0), 0.19));          // three soft round patches: the painted seas would look like a map here
	vec3 c = mix(vec3(0.14, 0.18, 0.33) - 0.02 * sea, mix(vec3(1.0, 0.96, 0.83), vec3(0.82, 0.84, 0.86), sea * 0.70), on); c = mix(c, vec3(0.27, 0.34, 0.55), (1.0 - on) * smoothstep(0.90 - px, 0.90, d));          // the dark part keeps a thin pale rim, so that one always sees a round moon
	return vec4(c, smoothstep(1.0 + px * 0.5, 1.0 - px * 0.5, d)); }
void fragment(){
	vec2 q = (UV - 0.5) * vec2(2.0, -2.0); float px = fwidth(UV.y) * 2.0; vec4 c = vec4(0.0);
	if (night > 0.5) { float d = length(q) / 0.92; c = vec4(0.03, 0.05, 0.12, 0.85 * smoothstep(1.08 + px, 1.08, d)); c = over(c, moon(q / 0.92, px / 0.92)); }
	else {
		vec2 s = both > 0.5 ? (q - vec2(-0.12, 0.12)) / 0.88 : q; float a = atan(s.y, s.x), d = length(s), p = px * 1.2, tooth = abs(fract(a / 6.2831853 * 10.0) - 0.5) * 2.0;          // ten short flames round a golden disc
		float reach = mix(0.66, 0.98, smoothstep(0.25, 0.95, tooth)); c = vec4(mix(vec3(1.0, 0.64, 0.20), vec3(1.0, 0.76, 0.30), tooth), smoothstep(reach + p, reach - p, d));
		c = over(c, vec4(0.72, 0.36, 0.08, smoothstep(0.66 + p, 0.66 - p, d))); c = over(c, vec4(mix(vec3(1.0, 0.80, 0.34), vec3(1.0, 0.95, 0.70), smoothstep(0.55, -0.45, length(s - vec2(-0.18, 0.20)))), smoothstep(0.58 + p, 0.58 - p, d)));
		if (both > 0.5) { vec2 m = (q - vec2(0.54, -0.54)) / 0.38; float e = length(m); c = over(c, vec4(0.04, 0.06, 0.14, smoothstep(1.20 + px, 1.20 - px, e))); c = over(c, moon(m, px / 0.38)); }
	}
	COLOR = c;
}
