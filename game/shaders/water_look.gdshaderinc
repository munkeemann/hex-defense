// What water and waves share: the land map (landmap.gd), the hand-made sheet (art/surface.py) and the colour of the river.
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform float night_amount;
uniform sampler2D land_map : filter_linear, repeat_disable;
uniform vec4 land_area;
uniform float sand = 0.0;             // how far the beach reaches out from the hexagon edge before the water starts
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;       // r soft patches, g strokes, b round lobes, a distance to a net of lines
const float WATER = -0.28;
vec4 land_at(vec2 p){ vec2 u = (p - land_area.xy) / land_area.zw; return textureLod(land_map, vec2(u.x, clamp(u.y, 0.002, 0.998) * 0.5), 0.0); }          // shore distance, depth, current
vec4 stones_at(vec2 p){ vec2 u = (p - land_area.xy) / land_area.zw; return textureLod(land_map, vec2(u.x, 0.5 + clamp(u.y, 0.002, 0.998) * 0.5), 0.0); }   // stones, wakes, mist
float stone_far(float s){ return -log(max(s, 1e-7)) / 48.0; }
/// 0 at the water's edge .. 1 in the deep channel. The LEVEL decides (navy = cannot be crossed on foot), the shore only softens it.
float river_depth(vec4 l){ float r = l.r - sand; return smoothstep(0.385, 0.56, l.g) * smoothstep(0.02, 0.36, r) * 0.82 + smoothstep(0.02, 0.70, r) * 0.18; }
float eve(){ return smoothstep(0.24, 0.42, night_amount) * smoothstep(0.60, 0.50, night_amount); }          // 1 = the light of the picture
vec3 river_colour(float d){
	vec3 c = mix(vec3(0.13, 0.62, 0.60), vec3(0.040, 0.42, 0.48), smoothstep(0.0, 0.32, d));
	c = mix(c, vec3(0.014, 0.205, 0.31), smoothstep(0.24, 0.66, d)); c = mix(c, vec3(0.006, 0.090, 0.185), smoothstep(0.55, 1.0, d));
	vec3 e = mix(vec3(0.180, 0.470, 0.56), vec3(0.075, 0.270, 0.42), smoothstep(0.0, 0.34, d)); e = mix(e, vec3(0.026, 0.115, 0.255), smoothstep(0.30, 0.95, d));
	c = mix(c, c * vec3(0.74, 0.72, 0.60), smoothstep(0.52, 0.72, night_amount)); return mix(c, e, eve());          // in the evening it turns violet blue, also over the shallows
}
