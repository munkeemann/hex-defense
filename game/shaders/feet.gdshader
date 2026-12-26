shader_type spatial;
render_mode skip_vertex_transform, unshaded, blend_premul_alpha, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// What goes with every foe, the whole crowd in one call (the mesh: Horde.mesh): a dark soft spot that sets him apart from the lit road, by night a thin crimson ring round it (green under those who heal and raise), his eyes, and for some a torch on his back whose light falls on the road.
// The matrix holds numbers instead of a turn: x = (how wide the ring is, how tall he is, a torch: 0 or 1), y = (cos, sin of the way he looks, how high his eyes sit), z = (which eyes: 0 amber, 1 red, 2 green, and behind the point his stoop + 0.5; how high his body is thrown; how his body lies in the air: 8 * which way (of 256) + how far he is turned over that way). INSTANCE_CUSTOM = (how much night, green, luck, a boss)
// Eyes and torch are thrown, leap and turn over with his body (Antics.bears); the ring and the torch's light on the road only go aside with it.
vec3 spun(vec3 v, vec3 axis, float a) { float c = cos(a), s = sin(a); return v * c + cross(axis, v) * s + axis * dot(axis, v) * (1.0 - c); }
varying flat int part; varying float glow; varying float green; varying float luck; varying float hue; varying float boss; varying float fire;
void vertex(){
	vec3 a = MODEL_MATRIX[0].xyz, b = MODEL_MATRIX[1].xyz, c = MODEL_MATRIX[2].xyz, o = MODEL_MATRIX[3].xyz; part = int(UV2.x + 0.5); glow = INSTANCE_CUSTOM.x; green = INSTANCE_CUSTOM.y; luck = INSTANCE_CUSTOM.z; boss = INSTANCE_CUSTOM.w; hue = floor(c.x + 0.01);
	vec2 q = VERTEX.xy; float tall = a.y, t = TIME; vec3 front = vec3(-b.y, 0.0, -b.x), right = vec3(b.x, 0.0, -b.y), top = vec3(0.0, 1.0, 0.0), foot = o - vec3(0.0, 0.13, 0.0), ring = vec3(o.x, o.y - c.y, o.z), at; fire = a.z * glow; float flick = 0.80 + 0.20 * sin(t * 11.0 + luck * 40.0) * sin(t * 17.0 + luck * 90.0);
	float stoop = fract(c.x + 0.01); if (stoop > 0.02) { stoop -= 0.51; vec3 f = front; front = f * cos(stoop) - top * sin(stoop); top = top * cos(stoop) + f * sin(stoop); }
	if (c.z > 0.0) { float k = floor(c.z / 8.0), over = c.z - k * 8.0, d = k * 0.0245437; vec3 axis = vec3(sin(d), 0.0, -cos(d)); front = spun(front, axis, over); right = spun(right, axis, over); top = spun(top, axis, over); ring.xz += vec2(cos(d), sin(d)) * sin(over) * 0.5 * tall; }          // the ring stays under his middle
	vec3 low = foot + front * -0.16 * tall + right * 0.10 * tall + top * (0.13 + 0.42 * tall), tip = foot + front * -0.24 * tall + right * (0.26 * tall + 0.05) + top * (tall + 0.47);          // it is stuck through his belt behind the shoulder
	bool gone = part > 0 && glow < 0.02;
	if (part == 0) { float r = max(a.x, 0.0) * 0.5; gone = a.x <= 0.0; at = (VIEW_MATRIX * vec4(ring + vec3(q.x, 0.0, q.y) * r * (1.0 + 0.9 * boss), 1.0)).xyz; at *= 1.0 - 0.06 / max(-at.z, 1.0); }
	else if (part == 1) { gone = gone || a.z < 0.5; at = (VIEW_MATRIX * vec4(ring + vec3(q.x, 0.02, q.y) * (1.25 + 0.45 * tall) * (0.96 + 0.04 * flick), 1.0)).xyz; at *= 1.0 - 0.07 / max(-at.z, 1.0); }
	else if (part == 2) { gone = gone || a.z < 0.5; vec3 side = normalize(cross(tip - low, CAMERA_POSITION_WORLD - o)); at = (VIEW_MATRIX * vec4(mix(low, tip, q.y * 0.5 + 0.5) + side * q.x * 0.035, 1.0)).xyz; }
	else if (part == 3) { gone = gone || a.z < 0.5; at = (VIEW_MATRIX * vec4(tip + vec3(0.0, 0.10, 0.0), 1.0)).xyz; at.xy += q * vec2(0.20, 0.29) * (0.92 + 0.16 * flick); at *= 1.0 - 0.10 / max(-at.z, 1.0); }
	else {          // the two eyes: only if he looks this way
		float side = part == 4 ? -1.0 : 1.0; vec3 e = foot + top * (0.13 + b.z * tall) + front * 0.20 * tall + right * side * 0.095 * tall; vec3 to = normalize(CAMERA_POSITION_WORLD - e); gone = gone || b.z <= 0.0 || dot(normalize(front + top * 0.25), to) < 0.12; at = (VIEW_MATRIX * vec4(e, 1.0)).xyz; at.xy += q * (0.045 + 0.055 * tall); at *= 1.0 - 0.16 / max(-at.z, 1.0);
	}
	VERTEX = gone ? vec3(0.0, 0.0, 9.0) : at; NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment(){
	vec2 q = UV * 2.0 - 1.0; float d = length(q), in_ = max(1.0 - d, 0.0); vec3 c = vec3(0.0); float cover = 0.0;
	if (part == 0) {
		float ring = smoothstep(0.15, 0.0, abs(d - 0.82)); cover = mix(0.62 * (1.0 - smoothstep(0.60, 0.92, d)), 0.88 * (1.0 - smoothstep(0.88, 1.0, d)), glow);          // the spot
		vec3 tint = mix(vec3(0.95, 0.07, 0.06), vec3(0.18, 1.0, 0.40), green); c = tint * ring * mix(0.90, 0.95, green) * glow; cover = max(cover, ring * 0.78 * glow);          // no red haze inside it: forty of them in a row would be one band
		if (boss > 0.5) { float a = atan(q.y, q.x) + TIME * 0.35, rune = smoothstep(0.10, 0.0, abs(d - 0.90)) * step(0.35, fract(a / 6.2832 * 9.0)) + smoothstep(0.05, 0.0, abs(d - 0.66)); c += vec3(1.0, 0.10, 0.04) * (rune * 0.9 + in_ * 0.28) * glow; }
	} else if (part == 1) { float g = in_ * in_ * (3.0 - 2.0 * in_); float w = g * fire * (0.90 + 0.10 * sin(TIME * 13.0 + luck * 70.0)); c = vec3(0.66, 0.17, 0.035) * w * 0.28; cover = w * 0.22; }          // it covers as much as it shines: ten torches in a row never add up to white
	else if (part == 2) { cover = 1.0; c = mix(vec3(0.05, 0.03, 0.025), vec3(0.75, 0.32, 0.10), smoothstep(0.55, 1.0, UV.y)); }
	else if (part == 3) {
		float y = 1.0 - UV.y, sway = 0.22 * sin(y * 5.0 - TIME * 12.0 + luck * 50.0) * y, w = 0.62 * sqrt(max(1.0 - y, 0.0)) * smoothstep(-0.02, 0.22, y), x = abs(q.x + sway), body = smoothstep(w, w * 0.35, x), heart = smoothstep(w * 0.55, 0.0, x) * smoothstep(0.75, 0.10, y);
		c = (mix(vec3(1.0, 0.13, 0.02), vec3(1.0, 0.52, 0.12), heart) * 1.15 * body + vec3(1.0, 0.20, 0.03) * in_ * in_ * 0.5) * fire; cover = body * 0.95 * fire;
	} else { float g = smoothstep(0.55, 0.12, d); c = (hue < 0.5 ? vec3(1.0, 0.52, 0.06) : hue < 1.5 ? vec3(1.0, 0.14, 0.06) : vec3(0.25, 1.0, 0.48)) * (g * 1.2 + in_ * in_ * 0.3) * glow; cover = g * 0.9 * glow; }
	bool bad = any(isnan(c)) || any(isinf(c)) || isnan(cover); ALBEDO = bad ? vec3(0.0) : min(c, vec3(8.0)); ALPHA = bad ? 0.0 : clamp(cover, 0.0, 1.0);          // one dot without a number, and the shine of bright things makes a white ball of it
}
