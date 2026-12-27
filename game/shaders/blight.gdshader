shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled;
#include "res://shaders/brow.gdshaderinc"
// Dead ground round the gates of the enemy (blight.gd): creeps outwards at dusk, withdraws at dawn. COLOR.r = how far from the gate (tenths), .g = 0 at the rim of the land it can take, .b = a road runs here
uniform float grown = 0.0;          // so far it has come, in units
varying vec3 at;
// UV: the middle of its hexagon, UV2.x: its number (Marks.lie): the sheet goes over the brows of the land
void vertex(){
	int code = int(UV2.x + 0.5);
	if (code != 0) { vec2 p = VERTEX.xz - UV, x = vec2(0.05, 0.0), z = x.yx; VERTEX.y += brow_dip(code, p, UV); NORMAL = normalize(vec3(brow_dip(code, p - x, UV) - brow_dip(code, p + x, UV), 0.10, brow_dip(code, p - z, UV) - brow_dip(code, p + z, UV))); }
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float dice(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float cloud(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }
void fragment(){
	float n = cloud(at.xz * 0.9) * 0.65 + cloud(at.xz * 2.7) * 0.35, far = COLOR.r * 10.0 + n * 2.6, on = smoothstep(grown, grown - 1.3, far) * smoothstep(0.0, 0.55, COLOR.g + (n - 0.5) * 0.5), front = smoothstep(1.6, 0.0, abs(grown - 0.9 - far)) * on;
	float v = abs(cloud(at.xz * 1.35 + 7.0) - 0.5), vein = smoothstep(0.045, 0.0, v) * smoothstep(0.35, 0.65, cloud(at.xz * 0.5 + 3.0)), near = exp(-COLOR.r * 2.2), beat = 0.75 + 0.25 * sin(TIME * 1.7 - COLOR.r * 14.0);
	ALBEDO = mix(vec3(0.050, 0.030, 0.075), vec3(0.115, 0.065, 0.135), n); ROUGHNESS = 1.0; EMISSION = vec3(0.42, 0.09, 0.85) * (vein * 1.15 * beat * (1.0 - 0.7 * COLOR.b) + front * 0.10) + vec3(0.85, 0.10, 0.10) * near * near * 0.16; ALPHA = on * mix(0.86, 0.46, COLOR.b);
}
