// Rock as one surface: tops and walls take their painting from sheets laid over the whole land (art/stone.py), so nothing in it knows of hexagons. One read each. Used by tile.gdshader and, for land far away, far.gdshaderinc.
uniform sampler2D sandstone : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D granite : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cliff : filter_linear_mipmap_anisotropic, repeat_enable;
vec3 painted(vec3 s){ s *= 2.0; return s * mix(vec3(1.0), s, 0.45); }          // a little more contrast than on the sheet
// c = its plain colour, p = place (x, z), layered: 1 = sandstone and brown earth, 0 = granite, edge = 0 to 1 how near the grass is
vec3 stone_top(vec3 c, vec2 p, float layered, float soft, float edge){
	vec4 s; if (layered > 0.5) s = texture(sandstone, mat2(vec2(0.891, 0.454), vec2(-0.454, 0.891)) * p / 20.0); else s = texture(granite, p / 20.0);
	c *= painted(s.rgb) * (layered > 0.5 ? mix(vec3(1.0), vec3(1.05, 0.98, 0.90), soft) : mix(vec3(0.95, 0.98, 1.04), vec3(1.05, 1.01, 0.96), soft));
	edge *= layered > 0.5 ? 0.64 : 0.52; float grown_ = smoothstep(0.0, 0.10, s.a - 1.0 + edge); return mix(c, mix(vec3(0.115, 0.135, 0.048), layered > 0.5 ? vec3(0.300, 0.255, 0.085) : vec3(0.200, 0.235, 0.105), smoothstep(0.02, 0.24, s.a - 1.0 + edge)), grown_ * 0.85);          // moss and dry grass creep in from there
}
// A wall runs on round every corner: along the border of hexagons each side is one unit long, whichever way it looks.
vec3 cliff_wall(vec3 c, vec3 p, float grey){
	float q = p.x + 0.5, k = floor(q / 1.5), t = q - k * 1.5; vec4 s = texture(cliff, vec2(2.0 * k + t + max(t - 1.0, 0.0) + 0.25 * p.z, 0.30 * sin(p.z * 0.35 + p.x * 0.21) - p.y) / 12.0);
	c *= painted(s.rgb); c *= mix(vec3(1.0), vec3(0.70, 0.73, 0.80), grey * smoothstep(0.58, 0.80, s.a) * smoothstep(0.5, 3.5, p.y) * 0.75);          // where water runs down
	return mix(c, vec3(0.120, 0.145, 0.055) * s.rgb * 2.0, smoothstep(0.50, 0.72, s.a + 0.22 - 0.28 * max(p.y, 0.0)) * 0.55);          // moss low down
}
