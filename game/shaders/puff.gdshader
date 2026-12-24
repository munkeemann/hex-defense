shader_type spatial;
render_mode cull_back;
// Lumps of foam that swell and sink where water strikes. INSTANCE_CUSTOM.x = phase
varying float h;
void vertex(){ float p = INSTANCE_CUSTOM.x * TAU, s = 0.78 + 0.22 * sin(TIME * 3.1 + p) + 0.10 * sin(TIME * 5.3 + p * 2.0); h = VERTEX.y; VERTEX *= vec3(1.0, 0.75 + 0.35 * sin(TIME * 3.7 + p * 1.7), 1.0) * s; }
void fragment(){ ALBEDO = mix(vec3(0.42, 0.74, 0.88), vec3(0.97, 0.99, 1.0), smoothstep(-0.1, 0.35, h)); EMISSION = ALBEDO * 0.08; ROUGHNESS = 0.8; SPECULAR = 0.2; }
void light(){ DIFFUSE_LIGHT += LIGHT_COLOR / PI * mix(0.4, 1.0, ATTENUATION) * clamp(dot(NORMAL, LIGHT) * 0.55 + 0.45, 0.0, 1.0); }
