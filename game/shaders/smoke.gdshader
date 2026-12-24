shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Smoke over a roof (life.gd): a few round puffs that turn to the camera, rise, grow and thin out. By the game's own clock and not by TIME: at three times the speed it stays as calm.
// INSTANCE_CUSTOM: x = its place in the round, 0..1, y = since when there is smoke here (day_clock), z = size, w = dice
global uniform float day_clock;
global uniform float night_amount;
global uniform vec3 sun_dir;
uniform vec3 tint : source_color = vec3(0.90, 0.90, 0.92);
uniform float high = 1.4;          // so far it rises,
uniform float secs = 3.5;          // in so many seconds
uniform vec2 wide = vec2(0.11, 0.40);          // how large it is below and above
uniform float drift = 0.05;          // how far the puffs leave the line, each to its own side
uniform float uneven = 0.05;          // how much one puff is lighter than the next
uniform float strong = 0.78;
uniform float moonlit = 0.45;          // so bright it still is by night
uniform float round_ = 0.45;          // how soft its edge is: from this part of its width outwards
uniform float once = 0.0;          // 1 = each puff rises a single time and is gone (the dust of the falling castle)
instance uniform float on = 1.0;
varying float a;
varying flat float dice;
void vertex(){
	vec4 k = INSTANCE_CUSTOM; float t = day_clock / secs + k.x, life = fract(t), begun = day_clock - life * secs;          // a puff that would have left before there was a roof does not show
	a = on * smoothstep(0.0, 0.12, life) * (1.0 - smoothstep(0.45, 1.0, life)) * step(k.y, begun) * (1.0 - once * step(k.y + 0.5 * secs, begun));
	float n = floor(t) * 2.4 + k.w * 40.0, s = mix(wide.x, wide.y, sqrt(life)) * k.z * (0.86 + 0.18 * sin(n * 1.7)) * step(0.001, a); dice = n;
	vec3 at = MODEL_MATRIX[3].xyz + vec3(0.26 * life + drift * sin(n) * (0.35 + life), life * (1.35 - 0.35 * life), drift * cos(n) * (0.35 + life)) * high;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2], vec4(at, 1.0));
}
void fragment(){
	vec2 q = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y * 2.0); float r = length(q), turn = atan(q.y, q.x); r *= 1.0 + 0.07 * sin(turn * 3.0 + dice) + 0.05 * sin(turn * 5.0 - dice * 2.0); vec3 n = vec3(q, sqrt(max(1.0 - r * r, 0.0)));
	float lit = dot(n, (VIEW_MATRIX * vec4(sun_dir, 0.0)).xyz) * 0.5 + 0.5, h = night_amount;          // round like everything here: a bright side and a shaded one
	vec3 light = mix(mix(vec3(1.0), vec3(1.10, 0.84, 0.72), smoothstep(0.15, 0.42, h)), vec3(0.66, 0.82, 1.20) * moonlit, smoothstep(0.47, 0.64, h));
	ALBEDO = tint * light * mix(0.62, 1.16, lit) * (0.92 + uneven * sin(dice * 3.1)); ALPHA = a * strong * smoothstep(0.90, round_, r);
}
