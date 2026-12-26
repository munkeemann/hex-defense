shader_type spatial;
// Everything that is built, in the colours of its house (house.gd). The models are painted once, blue for cloth, grey for stone, brown for wood, yellow for gold: here each of these becomes what its commander uses.
// Then light tops and dark cool feet, so a tower stands off its ground; and by night the glow of its own lamps up its walls.
// COLOR.a comes from art/finish.py: 1 = at its foot, 0 = 4 units up.
#include "res://shaders/house.gdshaderinc"
global uniform float night_amount;
global uniform vec3 sun_dir;
uniform float metal = 0.0;
uniform float wave = 0.0;                                             // flags that fly: they ripple
uniform float hang = 0.0;                                             // cloth that hangs from a yard: it sways, more the lower
uniform vec3 lamp : source_color = vec3(1.0, 0.62, 0.26);
uniform float field = 0.0;                                            // farms: ripe wheat leans in the wind
uniform vec4 dusk = vec4(1.0, 1.0, 1.0, 1.6);                                     // what the moon would turn into another house's blue is pushed back by so much (the Admiral's teal, the Toll Keeper's violet, the Thane's black iron)
uniform float rim_k = 0.22;
uniform float rim_t = 0.6;
// The torches of this building (torches.gd): where the three nearest flames burn, w = how bright; their colour, w = the hour they are lit
instance uniform vec4 fire_a = vec4(0.0); instance uniform vec4 fire_b = vec4(0.0); instance uniform vec4 fire_c = vec4(0.0); instance uniform vec4 fire_hue = vec4(1.0, 0.4, 0.1, 9.0);
varying vec3 spot;
vec3 by_fire(vec3 n){          // light on the walls, strongest beside the flame, from below and from the side: it shows the shape
	float on = smoothstep(fire_hue.a, fire_hue.a + 0.03, night_amount), sum = 0.0; if (on <= 0.0) return vec3(0.0); vec4 f[3] = {fire_a, fire_b, fire_c};
	for (int i = 0; i < 3; i++) { vec3 to = f[i].xyz - spot; float d = dot(to, to), t = TIME + f[i].x * 7.0 + f[i].z * 3.0; sum += f[i].w * (0.22 + 0.78 * clamp(dot(n, to) / sqrt(d + 0.01) + 0.15, 0.0, 1.0)) / (0.55 + 2.6 * d) * (0.95 + 0.05 * sin(t * 7.0) * sin(t * 4.3)); }
	return fire_hue.rgb * sum / (1.0 + 0.70 * sum) * (1.0 - 0.72 * smoothstep(0.25, 0.85, n.y)) * on; }          // roofs stay in the moon and keep the colour of the house
varying vec3 paint;
varying float up;
varying float low;
varying float cloth_k;
varying float gold_k;
void vertex(){
	if (wave > 0.0){ float l = length(VERTEX.xz); float a = TIME * 6.5 + NODE_POSITION_WORLD.x * 1.7 + NODE_POSITION_WORLD.z; VERTEX.y += sin(l * 9.0 - a) * 0.10 * wave * min(l, 0.5); VERTEX.xz *= 1.0 + 0.05 * wave * sin(l * 7.0 - a * 0.8); }
	if (hang > 0.0){ float l = max(-VERTEX.y, 0.0); float a = TIME * 2.6 + NODE_POSITION_WORLD.x * 1.3 + NODE_POSITION_WORLD.z * 0.7; VERTEX.z += (sin(l * 5.5 - a) * 0.10 + 0.07 * sin(a * 0.37) + 0.05) * l; VERTEX.x += sin(l * 4.0 - a * 0.8) * 0.045 * l; }
	vec3 c = COLOR.rgb; Made m = made_of(c); m.crown = smoothstep(0.95, 0.80, COLOR.a);
	if (field > 0.0){ float ear = m.ear * smoothstep(0.90, 0.95, COLOR.a) * field; m.gold *= 1.0 - ear; m.wood *= 1.0 - ear; c = mix(c, vec3(1.05, 0.62, 0.07) * (0.45 + m.g), ear * 0.8); vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float gust = sin(at.x * 2.4 + at.z * 1.3 - TIME * 2.1) + 0.5 * sin(at.x * 5.0 - TIME * 3.7); VERTEX.x += ear * (1.0 - COLOR.a) * 0.75 * gust; }
	c = dressed(c, m, metal); spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = normalize(MODEL_NORMAL_MATRIX * NORMAL).y; low = COLOR.a; float h = (1.0 - low) * 4.0;
	c = mix(c, moss.rgb * (0.55 + 0.6 * m.g), moss.a * (m.stone + 0.5 * m.wood) * smoothstep(0.55, 0.95, up));
	// one light for all: a little more colour, warm above, cool and dark at the foot
	c = max(mix(vec3(dot(c, GREY)), c, 1.16), 0.0);
	c *= mix(vec3(0.80, 0.83, 0.93), vec3(1.17, 1.13, 1.04), smoothstep(-0.35, 0.95, up));
	c *= mix(vec3(0.60, 0.62, 0.74), vec3(1.0), smoothstep(-0.05, 0.75, h + 0.25 * max(up, 0.0)));
	paint = c * (1.0 + 0.35 * hang); cloth_k = max(m.cloth, m.sand); gold_k = m.gold;
}
void fragment(){
	vec3 seen = paint * mix(vec3(1.0), dusk.rgb, night_amount * clamp(dusk.w - 1.6 * paint.r / max(paint.b, 0.001), 0.0, 1.0));
	ALBEDO = seen; ROUGHNESS = mix(0.80, 0.34, metal); METALLIC = 0.60 * metal; SPECULAR = mix(0.35, 0.60, metal);
	RIM = rim_k; RIM_TINT = rim_t;
	// by night: lamplight on the lower walls, the banners stay to be seen and gold stays gold under a blue moon
	float glow = night_amount * smoothstep(0.42, 0.95, low) * (0.55 + 0.45 * (1.0 - abs(up)));
	EMISSION = seen * (lamp * glow * 0.14 + night_amount * (cloth_k * 0.22 + gold_k * vec3(0.42, 0.24, 0.10)) + by_fire((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * vec3(2.5, 1.8, 1.25) / (0.75 + 1.1 * dot(seen, GREY)));
	EMISSION += (1.0 - night_amount) * seen * vec3(1.0, 0.94, 0.84) * 0.22;          // by day a step lighter than the ground, too
	EMISSION += night_amount * (seen * 0.24 + vec3(0.40, 0.52, 0.56) * 0.09 * smoothstep(0.30, 0.95, up) * smoothstep(0.95, 0.60, low));
	if (night_amount > 0.45) { float n_ = clamp(dot(NORMAL, VIEW), 0.0, 1.0); vec3 w_ = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz; EMISSION += smoothstep(0.45, 0.80, night_amount) * smoothstep(12.0, 34.0, -VERTEX.z) * vec3(0.74, 0.74, 0.72) * 0.55 * smoothstep(0.62, 0.22, n_) * smoothstep(-0.35, 0.45, dot(w_, sun_dir)); }          // its roofs and upper edges stand in the moon, lighter than any ground
}
