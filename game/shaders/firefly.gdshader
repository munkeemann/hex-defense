shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Fireflies over woods and banks, only by night (life.gd): a small core in a soft halo that bobs, wanders a little and glows up every few seconds. By the game's own clock: calm at any speed.
// INSTANCE_CUSTOM: x = when it glows, 0..1, y = seconds from one glow to the next, z, w = dice
global uniform float day_clock;
global uniform float night_amount;
uniform vec3 tint : source_color = vec3(1.0, 0.878, 0.541);
instance uniform float on = 1.0;
varying float a;
void vertex(){
	vec4 k = INSTANCE_CUSTOM; float t = day_clock, p = fract(t / k.y + k.x); a = on * smoothstep(0.58, 0.74, night_amount) * smoothstep(0.0, 0.25, p) * smoothstep(0.95, 0.55, p);
	vec3 at = MODEL_MATRIX[3].xyz + vec3(0.45 * sin(t * 0.37 + k.z * 40.0), 0.3 * sin(t * (0.7 + 0.5 * k.w) + k.z * 23.0), 0.45 * cos(t * 0.29 + k.w * 31.0));
	float s = max(0.36, -(VIEW_MATRIX * vec4(at, 1.0)).z * 0.026 / PROJECTION_MATRIX[1][1]) * step(0.001, a);          // from afar it stays some dots large, or it would flicker
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2], vec4(at, 1.0));
}
void fragment(){ float r = length(UV * 2.0 - 1.0); ALBEDO = tint * a * (2.4 * smoothstep(0.27, 0.13, r) + 0.75 * pow(max(1.0 - r, 0.0), 2.0)); }
