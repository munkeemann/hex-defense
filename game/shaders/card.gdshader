shader_type canvas_item;
// A piece of land with something on it. One picture for every state: grey when it cannot be had, a rim of light that runs behind the tower.
#include "res://shaders/house.gdshaderinc"
uniform float housed = 0.0;   // a tower: its picture wears the colours of its house, as the model does
uniform sampler2D top : filter_linear_mipmap, repeat_disable, hint_default_transparent;
uniform sampler2D rim : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform vec4 light : source_color = vec4(0.0);   // colour of the rim, alpha = how strong
uniform float grey = 0.0;
uniform float lit = 1.0;
uniform float faint = 1.0;   // how much of it is there: a picture with this shader does not hear modulate
uniform vec3 tint = vec3(1.0);
vec4 lay(vec4 under, vec4 over){ float a = over.a + under.a * (1.0 - over.a); return vec4((over.rgb * over.a + under.rgb * under.a * (1.0 - over.a)) / max(a, 0.0001), a); }
vec3 dress(vec3 c){ if (housed < 0.5) return c; vec3 l = pow(c, vec3(2.2)); l = dressed(l, made_of(l), 0.0); l = max(mix(vec3(dot(l, GREY)), l, 1.12), 0.0); return pow(l, vec3(1.0 / 2.2)); }
vec3 shade(vec3 c){ c = dress(c); return mix(c * lit, vec3(dot(c, vec3(0.3, 0.59, 0.11))) * 0.74 + vec3(0.0, 0.008, 0.03), grey * 0.88) * tint; }
void fragment(){
	vec4 c = texture(TEXTURE, UV, -0.5); c.rgb = shade(c.rgb);
	if (light.a > 0.0){
		vec2 r = texture(rim, UV, -0.5).rg;
		c = lay(c, vec4(light.rgb, r.g * light.a * 0.80));
		c = lay(c, vec4(mix(light.rgb, vec3(1.0), 0.62), r.r * light.a));
		vec4 t = texture(top, UV, -0.5); t.rgb = shade(t.rgb); c = lay(c, t);
	}
	COLOR = vec4(c.rgb, c.a * faint);
}
