shader_type spatial;
render_mode skip_vertex_transform, unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Low violet mist over the dead ground (blight.gd): a few large soft cards that drift. INSTANCE_CUSTOM = (how far from the gate, luck, size)
uniform float grown = 0.0;
varying float luck; varying float on;
void vertex(){
	luck = INSTANCE_CUSTOM.y; float t = TIME * 0.12 + luck * 6.28, s = INSTANCE_CUSTOM.z; on = smoothstep(0.0, 2.5, grown - INSTANCE_CUSTOM.x) * (0.75 + 0.25 * sin(t * 3.0));
	vec3 at = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz + vec3(cos(t), 0.0, sin(t)) * 0.7, 1.0)).xyz; at.xy += VERTEX.xy * s * vec2(1.0, 0.62); at *= 1.0 - 0.9 / max(-at.z, 1.0); VERTEX = at; NORMAL = vec3(0.0, 0.0, 1.0);
}
float dice(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float cloud(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
void fragment(){
	vec2 q = UV * 2.0 - 1.0; float r = length(q), n = cloud(q * 2.2 + luck * 50.0 + vec2(TIME * 0.10, 0.0)) * 0.6 + cloud(q * 5.0 - luck * 30.0 - vec2(TIME * 0.16, 0.0)) * 0.4;
	ALBEDO = mix(vec3(0.04, 0.025, 0.08), vec3(0.16, 0.09, 0.27), n); ALPHA = smoothstep(1.0, 0.15, r) * smoothstep(0.28, 0.85, n) * 0.46 * on;
}
