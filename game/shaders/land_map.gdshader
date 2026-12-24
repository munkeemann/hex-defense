shader_type canvas_item;
render_mode unshaded, blend_disabled;
// The land seen from above, drawn once after each change (landmap.gd).
// Top half: r = distance to the shore (minus = land), g = how deep, 0..1, ba = the current. Bottom half: r, g = stones and their wakes (added by land_stone), b = mist.
uniform sampler2D cells : filter_nearest, repeat_disable;     // one dot per hexagon: height, mist, current
uniform vec4 area; uniform vec2 first; uniform float water;
const float S3 = 1.7320508;
float hexd(vec2 p){ const vec3 k = vec3(-0.8660254, 0.5, 0.5773503); p = abs(p); p -= 2.0 * min(dot(k.xy, p), 0.0) * k.xy; p -= vec2(clamp(p.x, -0.5, 0.5), 0.8660254); return length(p) * sign(p.y); }
void fragment(){
	bool low = UV.y > 0.5; vec2 p = area.xy + vec2(UV.x, low ? UV.y * 2.0 - 1.0 : UV.y * 2.0) * area.zw;
	float q = p.x / 1.5, r = (p.y - p.x * S3 / 3.0) / S3; vec3 c = vec3(q, r, -q - r), o = round(c), e = abs(o - c);
	if (e.x > e.y && e.x > e.z) o.x = -o.y - o.z; else if (e.y > e.z) o.y = -o.x - o.z;
	int cx = int(o.x), cy = int(o.y) + (cx - (cx & 1)) / 2;
	float sum = 0.0, dw = 0.0, ds = 0.0, fw = 0.0, mw = 0.0, ms = 0.0; vec2 fl = vec2(0); ivec2 size = textureSize(cells, 0);
	for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) {
		ivec2 v = ivec2(cx + i, cy + j), at = v - ivec2(first); if (at.x < 0 || at.y < 0 || at.x >= size.x || at.y >= size.y) continue;
		vec4 t = texelFetch(cells, at, 0); if (t.g < 0.0) continue;
		vec2 to = p - vec2(1.5 * float(v.x), S3 * (float(v.y) + 0.5 * float(v.x & 1)));
		float up = smoothstep(water - 0.32, water + 0.02, t.r);          // land that is rising grows out from its middle
		if (up > 0.0) sum += exp(-9.0 * (hexd(to) + (1.0 - up) * 0.95));
		float w = exp(-dot(to, to) * 1.5); dw += w; ds += w * clamp((water - t.r) / 1.12, 0.0, 1.0); mw += w; ms += w * t.g;
		if (t.r < water) { fl += w * t.ba; fw += w; }
	}
	if (low) COLOR = vec4(0.0, 0.0, mw > 0.0 ? ms / mw : 1.0, 1.0);
	else COLOR = vec4(sum > 0.0 ? clamp(-log(sum) / 9.0, -2.0, 3.0) : 3.0, dw > 0.0 ? ds / dw : 0.0, fw > 0.0 ? fl / fw : vec2(0));
}
