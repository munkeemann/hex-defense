shader_type spatial;
render_mode skip_vertex_transform, unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Sparks, embers and the stars of a rocket, all in one batch (FxForge.Motes). Each one knows its whole flight from the start, so nobody moves it:
// the instance's own matrix holds x = how it starts, y = (when, how long it lives, its size), z = (how it falls, how the air holds it, how long it is drawn out), origin = from where
uniform float now = 0.0;
varying float k; varying vec3 tint;
void vertex(){
	vec3 v = MODEL_MATRIX[0].xyz, b = MODEL_MATRIX[1].xyz, c = MODEL_MATRIX[2].xyz; float a = now - b.x; k = a / max(b.y, 0.001); tint = COLOR.rgb;
	float d = max(c.y, 0.01), held = exp(-d * a); vec3 p = MODEL_MATRIX[3].xyz + v * (1.0 - held) / d - vec3(0.0, 0.5 * c.x * a * a, 0.0), s = v * held - vec3(0.0, c.x * a, 0.0);
	vec3 at = (VIEW_MATRIX * vec4(p, 1.0)).xyz; vec2 dir = (VIEW_MATRIX * vec4(s, 0.0)).xy; float fast = length(dir); dir = fast > 0.01 ? dir / fast : vec2(1.0, 0.0);
	float size = b.z * (1.0 - smoothstep(0.45, 1.0, k)) * step(0.0, a) * step(k, 1.0);
	at.xy += dir * VERTEX.x * size * (1.0 + c.z * fast) + vec2(-dir.y, dir.x) * VERTEX.y * size; VERTEX = at; NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment(){
	float r = length(UV * 2.0 - 1.0), glow = max(1.0 - r, 0.0); ALBEDO = mix(tint, vec3(1.0), 0.45 * smoothstep(0.70, 1.0, glow) * (1.0 - k)) * 1.25; ALPHA = clamp(glow * glow * 0.7 + 0.85 * smoothstep(0.40, 0.75, glow), 0.0, 1.0);
}
