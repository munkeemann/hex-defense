shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, shadows_disabled, fog_disabled;
// Health over an enemy: a small dark plate with the hexagon's pointed ends, a pale edge, and a fill with a lit upper side.
// INSTANCE_CUSTOM: share of health, 1 = no bar but a round dot, sign: 1 = a shield (armored), 2 = a wing (flies), 3 = the shield broken open, share that has just been bitten off (Blows.bite): it shines right of the fill. The sign stands left of the bar, or in the place of the dot.
varying float f; varying float gone; varying vec3 tint; varying float wide; varying float dot_; varying float mark; varying vec2 at_;          // at_: from the middle, in heights of the plate; of a dot: in its own size
void vertex(){
	f = INSTANCE_CUSTOM.x; dot_ = INSTANCE_CUSTOM.y; mark = INSTANCE_CUSTOM.z; gone = INSTANCE_CUSTOM.w; tint = pow(COLOR.rgb, vec3(2.2));
	float sx = length(MODEL_MATRIX[0].xyz); float sy = length(MODEL_MATRIX[1].xyz); wide = sx * 1.12 / (sy * 1.5); vec2 v = VERTEX.xy;
	if (dot_ > 0.5) { v *= mark > 0.5 ? vec2(1.7) : vec2(1.12, 1.5); at_ = v; }
	else {
		at_ = vec2(v.x * wide, v.y); if (mark > 0.5) { at_.y *= 2.1; if (v.x < 0.0) at_.x -= 1.9; }          // room for the sign
		v = at_ * 1.5 * sy / vec2(sx, sy);
	}
	VERTEX.xy = v;
	mat4 mv = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = mv * mat4(vec4(sx,0,0,0), vec4(0,sy,0,0), vec4(0,0,1,0), vec4(0,0,0,1));
}
float feather(vec2 p, vec2 b, float r){ vec2 a = vec2(-0.55, -0.50); vec2 d = b - a; return length(p - a - d * clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0)) - r; }
// how far outside the sign a point lies (inside: below 0); the sign is about 2 high
float sign_(vec2 p){
	if (mark > 1.5 && mark < 2.5) return min(feather(p, vec2(0.72, 0.68), 0.27), min(feather(p, vec2(0.66, 0.16), 0.22), feather(p, vec2(0.36, -0.36), 0.20)));
	float y = clamp((p.y + 1.0) / 1.25, 0.0, 1.0); return max((abs(p.x) - 0.80 * sqrt(y)) * 0.8, abs(p.y) - 0.86);
}
void fragment(){
	vec2 p = at_; vec3 c; float d; float w;
	if (dot_ > 0.5 && mark < 0.5) { float r = length(p) * 1.65; w = fwidth(r) * 0.7; d = r - 0.84; c = mix(vec3(0.03, 0.004, 0.006), tint * 1.25, smoothstep(0.58 + w, 0.58 - w, r)); }
	else {
		float y = abs(p.y); d = max(y - 0.5, (abs(p.x) + y * 0.577 - wide * 0.5) * 0.866); w = fwidth(p.y) * 0.7;     // 0 = the plate's edge, -0.5 = its middle line
		float inner = smoothstep(-0.235 + w, -0.235 - w, d); float edge = smoothstep(-0.13 + w, -0.13 - w, d);
		float left = -wide * 0.5 + 0.20; float at = left + (wide - 0.40) * f; float on = smoothstep(w, -w, p.x - at) * step(0.001, f);
		vec3 full = tint * mix(0.80, 1.15, smoothstep(-0.2, 0.2, p.y)) + vec3(0.30, 0.24, 0.20) * smoothstep(0.05, 0.12, p.y);
		full = mix(full, vec3(1.0, 0.90, 0.75), smoothstep(0.10, 0.04, at - p.x) * step(f, 0.985) * 0.8);
		float bit = smoothstep(w, -w, p.x - at - (wide - 0.40) * gone) * step(0.002, gone); vec3 empty = mix(vec3(0.020, 0.018, 0.045), vec3(1.0, 0.42, 0.90) * mix(0.95, 1.25, smoothstep(-0.2, 0.2, p.y)), bit);
		c = mix(vec3(0.008, 0.012, 0.035), vec3(0.50, 0.50, 0.56), edge); c = mix(c, mix(empty, full, on), inner);
		if (mark > 0.5) {
			vec2 q = dot_ > 0.5 ? p * 1.55 : (p - vec2(-wide * 0.5 - 0.78, 0.0)) * 1.28; float e = fwidth(q.y) * 0.7; float g = sign_(q); float own = dot_ > 0.5 ? 1.0 : step(p.x, -wide * 0.5 - 0.02);
			vec3 body = mark > 1.5 && mark < 2.5 ? vec3(0.76, 0.42, 1.0) : mark > 2.5 ? vec3(0.34, 0.37, 0.44) : mix(vec3(0.46, 0.55, 0.68), vec3(0.86, 0.92, 1.0), step(q.x, 0.0));          // half in the light: a plate of steel
			if (mark > 2.5) body *= smoothstep(0.10, 0.10 + e * 2.0, abs(q.x - 0.22 * sin(q.y * 5.0)));          // cracked from top to bottom
			c = mix(c, mix(vec3(0.012, 0.010, 0.035), body, smoothstep(-0.02 + e, -0.02 - e, g)), own); d = mix(d, g - 0.20, own); w = mix(w, e, own);
		}
	}
	ALBEDO = c; ALPHA = smoothstep(w, -w, d);
}
