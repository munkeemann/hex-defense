shader_type canvas_item;
// A piece of land with something on it. One picture for every state: grey when it cannot be had, a rim of light that runs behind the tower,
// and while a power recharges the rim fills clockwise.
uniform sampler2D top : filter_linear_mipmap, repeat_disable, hint_default_transparent;
uniform sampler2D rim : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform vec4 light : source_color = vec4(0.0);   // colour of the rim, alpha = how strong
uniform float grey = 0.0;
uniform float lit = 1.0;
uniform float sweep = 1.0;                       // how much of the rim is lit
uniform float track = 0.0;                       // the dark groove the light runs in
uniform vec3 tint = vec3(1.0);
const vec2 MID = vec2(0.5, 2.40 / 4.02);
const vec2 SPAN = vec2(2.44, 4.02 / 0.5592);     // the picture in hexagon units, with the leaning camera taken out
vec4 lay(vec4 under, vec4 over){ float a = over.a + under.a * (1.0 - over.a); return vec4((over.rgb * over.a + under.rgb * under.a * (1.0 - over.a)) / max(a, 0.0001), a); }
vec3 shade(vec3 c){ return mix(c * lit, vec3(dot(c, vec3(0.3, 0.59, 0.11))) * 0.74 + vec3(0.0, 0.008, 0.03), grey * 0.88) * tint; }
void fragment(){
	vec4 c = texture(TEXTURE, UV, -0.5); c.rgb = shade(c.rgb);
	if (light.a > 0.0 || track > 0.0){
		vec2 r = texture(rim, UV, -0.5).rg; vec2 d = (UV - MID) * SPAN; float a = fract(atan(d.x, -d.y) / TAU + 1.0);
		float on = sweep >= 1.0 ? 1.0 : smoothstep(0.004, -0.004, a - sweep);
		c = lay(c, vec4(0.03, 0.05, 0.12, r.r * track * 0.85));
		c = lay(c, vec4(light.rgb, r.g * light.a * on * 0.80));
		c = lay(c, vec4(mix(light.rgb, vec3(1.0), 0.62), r.r * light.a * on));
		vec4 t = texture(top, UV, -0.5); t.rgb = shade(t.rgb); c = lay(c, t);
	}
	COLOR = c;
}
