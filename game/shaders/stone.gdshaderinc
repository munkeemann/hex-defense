// Rock as one surface: tops and walls take their painting from sheets laid over the whole land (art/stone.py), so nothing in it knows of hexagons. One read each. Used by tile.gdshader and, for land far away, far.gdshaderinc.
uniform sampler2D sandstone : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D granite : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cliff : filter_linear_mipmap_anisotropic, repeat_enable;
vec3 painted(vec3 s){ s *= 2.0; return s * mix(vec3(1.0), s, 0.45); }          // a little more contrast than on the sheet
// c = its plain colour, p = place (x, z), layered: 1 = sandstone and brown earth, 0 = granite, edge = 0 to 1 how near the grass is
vec3 stone_top(vec3 c, vec2 p, float layered, float soft, float edge){
	vec4 s; if (layered > 0.5) s = texture(sandstone, mat2(vec2(0.891, 0.454), vec2(-0.454, 0.891)) * p / 20.0); else s = texture(granite, p / 20.0);
	c *= painted(s.rgb) * (layered > 0.5 ? mix(vec3(1.0), vec3(1.05, 0.98, 0.90), soft) : mix(vec3(0.95, 0.98, 1.04), vec3(1.05, 1.01, 0.96), soft));
	if (layered > 0.5) c = mix(c, vec3(dot(c, vec3(0.35, 0.55, 0.10))) * vec3(1.18, 1.0, 0.66), 0.34);          // a soft ochre
	float wild = texture(surface, p * 0.047 + 0.43).r * 0.72 + texture(surface, p.yx * 0.13 + 0.11).r * 0.28 + (s.a - 0.5) * 0.12 + edge * 0.30;          // grass and moss come in from the rims in broad tongues, over a third of it or more
	float thick = smoothstep(0.56, 0.70, wild), grown_ = smoothstep(0.525, 0.605, wild + (s.a - 0.5) * 0.10); vec3 green = layered > 0.5 ? mix(vec3(0.230, 0.200, 0.050), vec3(0.215, 0.265, 0.052), thick) : mix(vec3(0.130, 0.145, 0.060), vec3(0.150, 0.215, 0.066), thick);
	return mix(c, green * mix(vec3(1.0), painted(s.rgb), 0.45), grown_ * 0.92);
}
// Grey rock seen from the side: large calm shapes. Its colour goes by height, so one sees how high it stands: warm brown at the foot, tan in the middle, cool and pale under the snow.
// One soft line at every level, now strong, now hardly there; many pillars side by side read as one mass.
float swells(vec2 p, float k){ return 0.5 + 0.5 * sin(p.x * 0.62 + k * 2.1 + 0.9 * sin(p.y * 0.37)) * sin(p.y * 0.55 + k * 1.3 + 0.8 * sin(p.x * 0.41 + k)); }          // 0 to 1, in long waves: how far a course of rock stands out there
vec3 crag_colour(float y, float big){
	vec3 low = vec3(0.335, 0.195, 0.120), mid = vec3(0.415, 0.290, 0.198), high = vec3(0.415, 0.350, 0.335);
	return mix(mix(low, mid, smoothstep(0.2, 2.6, y + (big - 0.5) * 1.6)), high, smoothstep(4.6, 8.4, y + (big - 0.5) * 2.4)); }
vec3 crag_wall(vec3 tint, vec3 p, float up, float big){          // up: how far the face looks up
	float q = p.x + 0.5, k = floor(q / 1.5), t = q - k * 1.5; vec4 s = texture(cliff, vec2(2.0 * k + t + max(t - 1.0, 0.0) + 0.25 * p.z, 0.30 * sin(p.z * 0.35 + p.x * 0.21) - p.y) / 12.0);
	float at = p.y / 0.7, course = floor(at), f = at - course, soft = clamp(fwidth(at) * 1.2, 0.0, 1.0), much = swells(p.xz, course), below = swells(p.xz, course - 1.0);
	vec3 c = crag_colour(p.y, big) * tint * painted(mix(vec3(0.5), s.rgb, 0.50)) * mix(0.93, 1.07, much);
	c *= 1.0 - (0.04 + 0.44 * smoothstep(0.45, 0.95, below)) * (1.0 - smoothstep(0.0, 0.10 + soft, f)) * (1.0 - 0.5 * soft);          // the shade under a course
	c *= 1.0 + (0.02 + 0.30 * smoothstep(0.45, 0.95, much)) * smoothstep(0.80, 0.93, f) * (1.0 - 0.6 * soft);                     // and its lit upper edge
	c = mix(c, vec3(0.70, 0.75, 0.86), smoothstep(5.8, 8.0, p.y) * smoothstep(0.30, 0.62, up) * 0.85);     // snow lies on the high ledges
	return mix(c, vec3(0.135, 0.170, 0.050) * s.rgb * 2.0, max(smoothstep(0.42, 0.66, s.a + 0.30 - 0.22 * max(p.y, 0.0)), smoothstep(0.30, 0.55, up) * smoothstep(3.6, 1.6, p.y) * smoothstep(0.35, 0.6, big)) * 0.70); }          // moss low down and on low ledges
// A wall runs on round every corner: along the border of hexagons each side is one unit long, whichever way it looks.
vec3 cliff_wall(vec3 c, vec3 p, float grey){
	float q = p.x + 0.5, k = floor(q / 1.5), t = q - k * 1.5; vec4 s = texture(cliff, vec2(2.0 * k + t + max(t - 1.0, 0.0) + 0.25 * p.z, 0.30 * sin(p.z * 0.35 + p.x * 0.21) - p.y) / 12.0);
	c *= painted(s.rgb); c *= mix(vec3(1.0), vec3(0.70, 0.73, 0.80), grey * smoothstep(0.58, 0.80, s.a) * smoothstep(0.5, 3.5, p.y) * 0.75);          // where water runs down
	return mix(c, vec3(0.120, 0.145, 0.055) * s.rgb * 2.0, smoothstep(0.50, 0.72, s.a + 0.22 - 0.28 * max(p.y, 0.0)) * 0.55);          // moss low down
}
// Meadows change their green over many hexagons: sunny and yellow here, deep there, damp and cool beside the water. near = the land map's depth of the water, which fades out one hexagon inland (its distance to the shore is no use here: the map leaves out blocks of land far from water).
vec3 meadow(vec3 g, vec2 p, float near){
	float m = texture(surface, p * 0.0135 + 0.21).r, n = texture(surface, p.yx * 0.034 + 0.6).r; m = m * 0.68 + n * 0.32;
	g *= mix(vec3(0.58, 0.80, 0.80), vec3(1.0), smoothstep(0.34, 0.49, m)) * mix(vec3(1.0), vec3(1.20, 1.09, 0.78), smoothstep(0.50, 0.64, m));
	return g * mix(vec3(0.82, 0.945, 0.99), vec3(0.62, 0.885, 1.00), smoothstep(0.005, 0.16, near)); }
