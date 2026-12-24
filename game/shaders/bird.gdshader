shader_type spatial;
render_mode world_vertex_coords, unshaded, cull_disabled, shadows_disabled;
// A small flock that circles over the castle by day and is gone when the sun has sunk (life.gd). Way, heading, leaning and the beat of the wings are made here, by the game's own clock: they stay calm at three times the speed. Solid, so their edges are crisp; they come and go by their size. (Their shadows would fall twelve units away, the sun is low: nobody would know whose they are.)
// INSTANCE_CUSTOM: x = so far behind the first one (radians), y = further out, z = how high, w = dice
global uniform float day_clock;
global uniform float night_amount;
instance uniform float on = 1.0;
const float WIDE = 7.0, SECS = 40.0, WING = 0.72, BIG = 1.3;
varying float out_; varying float up_;
void vertex(){
	vec3 home = MODEL_MATRIX[3].xyz, q = VERTEX - home; vec4 k = INSTANCE_CUSTOM; float t = day_clock, a = t * TAU / SECS - k.x, r = WIDE + k.y + 0.5 * sin(t * 0.23 + k.w * 9.0);
	vec3 from = vec3(cos(a), 0.0, sin(a)), ahead = vec3(-sin(a), 0.0, cos(a)), side = from * 0.94 + vec3(0.0, 0.34, 0.0), top = cross(ahead, side);          // it leans into its bend
	float beats = smoothstep(-0.35, 0.35, sin(t * 0.8 + k.w * 11.0)), beat = t * TAU * 4.0 + k.w * 20.0, arm = min(abs(q.x), 0.30), hand = max(abs(q.x) - 0.30, 0.0);
	float lift = arm * mix(0.42, 0.10 + 0.95 * sin(beat), beats) + hand * mix(-0.22, 0.05 + 1.05 * sin(beat - 0.9), beats);          // some strokes, the hand a little after the arm; then it glides on bent wings
	out_ = abs(q.x) / WING; up_ = lift * sign(q.x) * 2.0;
	vec3 at = home + from * r + vec3(0.0, k.z + 0.3 * sin(t * 0.31 + k.w * 7.0), 0.0);
	float size = BIG * step(0.001, on) * (1.0 - smoothstep(0.42, 0.50, night_amount)) * smoothstep(5.0, 11.0, distance(at, CAMERA_POSITION_WORLD));          // gone when the sun has sunk, and never large before the eye when one looks from close by
	VERTEX = at + (side * q.x * (1.0 - 0.5 * abs(lift)) + ahead * q.z + top * lift) * size;
}
void fragment(){
	vec3 light = mix(vec3(1.0), vec3(1.12, 0.86, 0.74), smoothstep(0.15, 0.42, night_amount));
	ALBEDO = mix(vec3(0.97, 0.96, 0.92), vec3(0.13, 0.14, 0.19), smoothstep(0.62, 0.70, out_)) * light * (1.0 - 0.16 * smoothstep(-0.2, 0.6, up_));
}
