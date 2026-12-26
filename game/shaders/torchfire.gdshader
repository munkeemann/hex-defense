shader_type spatial;
render_mode skip_vertex_transform, unshaded, blend_premul_alpha, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// All flames of the torches on towers in one call (torches.gd), each a card that turns to the eye: a tongue of fire that licks, or only a round shine where a lantern or a flower glows. From afar a little larger, or it would be two dots.
// INSTANCE_CUSTOM: x = 0 to 0.9 a flame, 1 to 1.9 a shine, the rest is its own time; y = the hour it is lit; z = its colour; w = how bright
global uniform float night_amount;
uniform vec3 hues[6] : source_color;
varying flat vec3 hue; varying flat float on; varying flat float luck; varying flat float round_; varying vec2 at;
void vertex(){
	float h = INSTANCE_CUSTOM.y; hue = hues[int(INSTANCE_CUSTOM.z + 0.5)]; round_ = floor(INSTANCE_CUSTOM.x); luck = fract(INSTANCE_CUSTOM.x); on = smoothstep(h, h + 0.02, night_amount) * INSTANCE_CUSTOM.w * (1.0 + 0.6 * smoothstep(h + 0.08, h + 0.02, night_amount)); at = VERTEX.xy;
	vec3 p = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz; float big = length(MODEL_MATRIX[1].xyz) * mix(0.46, 0.80, smoothstep(12.0, 40.0, -p.z)) * mix(0.85, 1.0, clamp(on, 0.0, 1.3) / 1.3);
	p.xy += VERTEX.xy * big; p.y += 0.10 * big * (1.0 - round_); p *= 1.0 - 0.10 / max(-p.z, 1.0); VERTEX = on < 0.01 ? vec3(0.0, 0.0, 9.0) : p; NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment(){
	float t = TIME + luck * 60.0, flick = 0.94 + 0.06 * sin(t * 7.0) * sin(t * 4.3 + 1.3), d = length(at), halo = max(1.0 - d, 0.0); halo *= halo * halo;
	float y = (at.y + 0.34) / 1.02, sway = 0.06 * sin(y * 5.0 - t * 8.0) * y + 0.03 * sin(t * 3.1) * y, w = 0.36 * sqrt(max(1.0 - y, 0.0)) * smoothstep(-0.04, 0.22, y) * (0.92 + 0.08 * sin(t * 17.0)), x = abs(at.x + sway);
	float body = smoothstep(w, w * 0.45, x) * step(0.0, y) * step(y, 1.0) * (1.0 - round_), heart = smoothstep(w * 0.62, 0.0, x) * smoothstep(0.80, 0.08, y);
	vec3 c = mix(hue * 1.7, mix(hue, vec3(1.0, 0.90, 0.62), 0.60) * 2.9, heart) * body + hue * halo * mix(0.62, 1.15, round_) * flick + mix(hue, vec3(1.0), 0.5) * smoothstep(0.22, 0.04, d) * round_ * 1.2;
	ALBEDO = min(c * clamp(on, 0.0, 1.4), vec3(4.0)); ALPHA = clamp(body * 0.92 * min(on, 1.0), 0.0, 1.0);
}
