shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The Sanctuary (heavens.gd): a shield of white and gold light, seen from the front by every eye. age 0..1: it flares up, stands and thins out.
instance uniform float age = 0.0;
float edge(vec2 p){          // under 0 inside: flat on top with rounded shoulders, drawn to a point below
	p.x = abs(p.x); float w = 0.40 * sqrt(clamp((p.y + 0.46) / 0.62, 0.0, 1.0)); return max(p.x - w, p.y - 0.40 + 0.10 * p.x);
}
void vertex(){
	float s = length(MODEL_MATRIX[0].xyz) * mix(0.75, 1.06, smoothstep(0.0, 0.16, age));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}
void fragment(){
	vec2 p = vec2(UV.x - 0.5, 0.5 - UV.y); float e = edge(p), rim = smoothstep(0.045, 0.0, abs(e + 0.03)), in_ = smoothstep(0.0, -0.02, e), halo = smoothstep(0.10, 0.0, e) * (1.0 - in_);
	float r = length(p - vec2(0.0, 0.05)), a = atan(p.y - 0.05, p.x), sun = smoothstep(0.02, 0.0, abs(r - 0.10)) + smoothstep(0.55, 1.0, cos(a * 8.0)) * smoothstep(0.24, 0.13, r) * step(0.12, r);
	float run = smoothstep(0.10, 0.0, abs(p.y + 0.5 - age * 1.7)) * in_;
	vec3 c = vec3(1.0, 0.82, 0.42) * (rim * 1.5 + sun * in_ * 1.0 + halo * 0.35) + vec3(1.0, 0.97, 0.88) * (in_ * 0.20 + run * 0.6 + rim * 0.5);
	ALBEDO = c; ALPHA = smoothstep(0.0, 0.10, age) * (1.0 - smoothstep(0.45, 1.0, age));
}
