shader_type spatial;
render_mode cull_back, shadows_disabled, depth_draw_never, blend_mix;
// A building that is not there yet: its own colours with a third of blue-white in them, a little see-through, a bright edge. Where it may not stand it is pale, grey-red and fainter.
uniform vec4 own : source_color = vec4(1.0, 1.0, 1.0, 0.0);      // the colour of a glowing part; alpha 0 = the model's own painted colours
uniform float ok = 1.0;
uniform float faint = 1.0;
uniform float idle = 0.0;      // 1 = no road in reach: pale gold
varying vec3 paint;
void vertex(){ paint = pow(max(mix(COLOR.rgb, own.rgb, own.a), vec3(0.0)), vec3(1.0 / 2.2)); }      // mixed as the eye sees it, else the blue swallows every dark colour
void fragment(){
	vec3 paint_ = max(paint, vec3(0.0)); float grey = dot(paint_, vec3(0.30, 0.59, 0.11)); float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	vec3 good = mix(paint_, vec3(0.52, 0.78, 1.0) * (0.25 + 0.75 * grey), 0.30); vec3 bad = mix(vec3(0.22 + 0.55 * grey), vec3(1.0, 0.34, 0.44) * (0.45 + 0.55 * grey), 0.62);
	good = mix(good, mix(paint_, vec3(1.0, 0.86, 0.42) * (0.35 + 0.75 * grey), 0.62), idle);
	ALBEDO = pow(mix(bad, good, ok), vec3(2.2)) * (1.0 + 0.16 * ok * sin(TIME * 3.0)); ROUGHNESS = 1.0; SPECULAR = 0.1;
	EMISSION = mix(vec3(0.72, 0.18, 0.22), mix(vec3(0.34, 0.68, 1.0), vec3(1.0, 0.76, 0.22), idle), ok) * mix(0.55, 0.70, ok) * rim;
	ALPHA = min(mix(0.90, 0.93, ok) * faint + 0.10 * rim, 1.0);
}
