// The rock of every wall in the land: weathered boulders and thick slabs lying on each other. One sheet (art/boulders.py) laid along the walls by their place in the world, so it knows nothing of hexagons and runs on round every corner.
// Every p here is the place on the PLAIN wall, before the rock was pushed out: hand it from vertex() to fragment() in a varying, or stones and bulges drift apart.
uniform sampler2D boulder : filter_linear_mipmap_anisotropic, repeat_enable;          // RGB * 2 = gaps, worn edges, warm and cool stones; A = where moss grows first
uniform sampler2D boulder_form : filter_linear_mipmap, repeat_enable;          // R, G = which way the surface looks (along the wall, up), B = how far it stands out
const float BOULDER_DEEP = 0.28;          // units, the same as DEEP in art/boulders.py
// Along the border of hexagons each side is one unit long, whichever way it looks. The rows wander slowly up and down, so that the sheet (20 x 10 units) never comes back at the same height.
vec2 boulder_at(vec3 p){
	float q = p.x + 0.5, k = floor(q / 1.5), t = q - k * 1.5;
	return vec2((2.0 * k + t + max(t - 1.0, 0.0) + 0.25 * p.z) / 20.0, (1.25 * sin(p.x * 0.150 + p.z * 0.090) - p.y) / 10.0); }
// For vertex(): how far the rock stands out from the plain wall at p, 0 to BOULDER_DEEP. The same place gives the same answer whichever wall asks.
float boulder_out(vec3 p){ return textureLod(boulder_form, boulder_at(p), 3.4).b * BOULDER_DEEP; }
// For vertex(): pushes a point of Crag.boulder_mesh out by much. At the ends (x = +-0.5) it goes the middle way between this wall and the next, so both meet. nook: 1 = the next wall comes toward us there (an inner corner), 0 = it turns away.
void boulder_push(inout vec3 v, inout vec3 n, float much, float nook){
	float s = v.x < 0.0 ? -1.0 : 1.0, end = smoothstep(0.12, 0.5, abs(v.x)), way = s * end * (1.0 - 2.0 * nook);
	v += vec3(way * 0.5, 0.0, -mix(1.0, 0.8660254, end)) * much; n = normalize(n + vec3(way * 0.5773503, 0.0, 0.0)); }
// The plain colour of the rock: warm grey low down, cooler and paler on the ridges, so that colour tells height. y = height in the world, big = slow noise, 0 to 1.
vec3 boulder_colour(float y, float big){
	vec3 low = vec3(0.500, 0.418, 0.305), mid = vec3(0.480, 0.420, 0.355), high = vec3(0.510, 0.495, 0.505); y += (big - 0.5) * 1.8;
	return mix(mix(low, mid, smoothstep(0.4, 3.4, y)), high, smoothstep(4.0, 7.6, y)); }
// For fragment(): the colour (linear, before light) of the wall.
// p: place on the plain wall | n: its plain outward normal in the world (may be bent round at the corners) | along: the level way the wall runs, in the world, either of the two directions (MODEL_MATRIX[0]) | px: how large one pixel is there, in units | below: units under the brow | above: units over the foot | big: slow noise, 0 to 1
// normal_world: goes in as anything, comes out as the normal of the stones.
vec3 boulder_look(vec3 p, vec3 n, vec3 along, float px, float below, float above, float big, inout vec3 normal_world){
	vec2 at = boulder_at(p); vec4 s = texture(boulder, at); vec3 f = texture(boulder_form, at).rgb; float afar = smoothstep(0.025, 0.110, px);
	vec2 lean = (f.rg * 2.0 - 1.0) * mix(1.12, 0.90, afar); along *= along.x < 0.0 ? -1.0 : 1.0;
	normal_world = normalize(n * sqrt(max(1.0 - dot(lean, lean), 0.05)) + along * lean.x + vec3(0.0, lean.y, 0.0));
	vec3 c = boulder_colour(p.y, big) * s.rgb * 2.0;
	c *= mix(vec3(0.62, 0.67, 0.76), vec3(1.0), smoothstep(-0.05, 1.0, (above + (f.b - 0.5) * 0.35) / clamp((above + below) * 0.55, 0.30, 0.85)));          // darker and cooler toward the foot
	c *= mix(0.72, 1.0, smoothstep(0.02, 0.30, below));          // the shade of the turf that hangs over
	float low = smoothstep(5.6, 1.4, p.y), moss = smoothstep(0.54, 0.86, s.a + 0.24 * low - 0.03 + 0.18 * smoothstep(0.55, 0.0, above) + 0.16 * smoothstep(0.45, 0.05, below) + (big - 0.5) * 0.35);
	c = mix(c, mix(vec3(0.120, 0.145, 0.035), vec3(0.235, 0.235, 0.055), smoothstep(0.0, 0.6, normal_world.y)) * (0.35 + 1.3 * s.g), moss * mix(0.45, 0.88, low));
	return mix(c, vec3(0.70, 0.75, 0.86), smoothstep(5.8, 8.0, p.y) * smoothstep(0.25, 0.55, normal_world.y) * 0.85); }          // snow lies on the high ledges
// For EMISSION: the light that sunny grass and water throw back at a wall. Without it a wall in the shade is violet, not warm grey; and by night, when the moon stands behind it, black. c = the colour from boulder_look, night = night_amount.
vec3 boulder_bounce(vec3 c, float night){ return c * (vec3(0.150, 0.118, 0.030) * (1.0 - smoothstep(0.10, 0.60, night)) + vec3(0.075, 0.115, 0.200) * smoothstep(0.45, 0.80, night)); }
