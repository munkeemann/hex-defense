shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, ambient_light_disabled;
// The evening air between the valley and the three floating blocks (choose.gd). Above: the light of the low sun behind the new land, gold in its middle, rose at the sides. Below: a thin dusk that sets the blocks apart.
uniform float lifted = 0.0;          // 1 = the land rises: only the sky above it is gold
uniform float thick = 1.0; uniform float sun_x = 0.5;
uniform vec3 gold : source_color = vec3(1.0, 0.74, 0.32); uniform vec3 rose : source_color = vec3(0.80, 0.44, 0.44); uniform vec3 dusk : source_color = vec3(0.36, 0.24, 0.36);
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void fragment(){
	float wide = VIEWPORT_SIZE.x / VIEWPORT_SIZE.y; vec2 u = SCREEN_UV * vec2(wide, 1.0); float n = noise(u * vec2(2.2, 4.0) + vec2(TIME * 0.02, 0.0)) * 0.6 + noise(u * vec2(5.0, 9.0) - vec2(TIME * 0.03, 0.0)) * 0.4;
	float y = SCREEN_UV.y + (n - 0.5) * 0.12; vec2 s = (SCREEN_UV - vec2(sun_x, -0.02)) * vec2(wide, 1.35); float r = length(s), core = exp(-r * r * 9.0), sun = exp(-r * r * 2.6);
	float up = smoothstep(mix(0.46, 0.38, lifted), mix(0.10, -0.02, lifted), y), low = smoothstep(0.40, 0.66, y) * (1.0 - lifted); vec3 air = mix(rose, gold, sun) + vec3(0.55, 0.40, 0.14) * core;
	float a = up * mix(0.42, 0.80, sun), b = low * 0.34 * mix(0.86, 1.0, n); ALBEDO = mix(air, dusk, b / max(a + b, 0.001)); ALPHA = thick * min(a + b, 1.0);
}
