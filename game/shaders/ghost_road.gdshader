shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The new road on land that is not there yet: red arrows that run from the new enemy gate toward the castle. UV.x = steps from the gate, UV.y = across, UV2.x as in ghost_land.gdshader.
// through = 1: the same road once more, thin, in front of all rocks of the shape but behind the floating blocks (they hang less than 34 away).
uniform float shown = 1.0;          // 0..1: how far the land is with putting itself together
const float FLY = 0.25;             // how long one hexagon is on its way: the same three lines in ghost_land and ghost_road
float leaves(float d, float whim){ return d * 0.50 + whim * 0.12; }          // d = how far from the mouth, 0..1; whim = its own, 0..1
float after(float d, float whim, float dur){ return clamp((shown - leaves(d, whim) - FLY) / dur, 0.0, 1.0); }          // 0 when it has just landed, 1 some time later
uniform float pull = 18.6; uniform float there = 1.0; uniform float through = 0.0;
uniform vec3 tint : source_color = vec3(1.0, 0.22, 0.10);
varying float rise; varying float idle;          // idle = 1: a road that is led into the new one, vertex colour black: a golden band, nothing runs on it
void vertex(){
	idle = 1.0 - COLOR.r;
	rise = after(UV2.x, 1.0, 0.05); vec4 v = VIEW_MATRIX * MODEL_MATRIX * vec4(VERTEX, 1.0); vec4 c = PROJECTION_MATRIX * v; float far = length(v.xyz), k = mix(max(1.0 - pull / far, 0.1), min(35.0 / far, 1.0), through); vec4 near = PROJECTION_MATRIX * vec4(v.xyz * k, 1.0); POSITION = vec4(c.xy, near.z / near.w * c.w, c.w);
}
void fragment(){
	float y = abs(UV.y * 2.0 - 1.0), s = fract((UV.x - TIME * 0.9 + y * 0.42) / 1.35), a = fwidth(UV.x) * 1.2, w = 0.42, on = smoothstep(0.0, a, s) * smoothstep(w + a, w, s) * smoothstep(1.0, 0.86, y);
	float bed = smoothstep(1.0, 0.75, y) * 0.60; vec3 c = mix(vec3(0.20, 0.025, 0.02), tint * 1.15, on);
	vec3 gold = mix(vec3(0.30, 0.17, 0.03), vec3(1.0, 0.74, 0.26), smoothstep(0.95, 0.70, y)); float flat_ = smoothstep(1.0, 0.86, y);
	ALBEDO = mix(mix(c, tint, through), gold, idle); ALPHA = mix(mix(max(bed, on), on * 0.62, through), flat_ * mix(0.92, 0.35, through), idle) * rise * there;
}
