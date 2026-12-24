shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// What people made or sowed on grown land: wheat, and the pale stone of old walls. It keeps its own warm colour in the shade, so it never sinks into the violet rock around it.
// Vertex alpha as in plant.gdshader: 1 = stands still, less = the wind moves it.
global uniform float night_amount;
uniform float wind = 0.0;
uniform vec3 shade = vec3(0.15, 0.12, 0.08);          // its own light in the shade by day
uniform vec3 shade_eve = vec3(0.20, 0.13, 0.08);      // and in the evening
uniform vec3 through_ = vec3(0.0);                    // what the low sun lets shine through it
uniform vec4 fire = vec4(0.0);                        // a fire that lights the model from within: where (in the model) and how far. Seen in the evening already
varying vec3 vn; varying vec3 lp; varying vec3 ln;
void vertex(){
	float k = 1.0 - COLOR.a; vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float gust = sin(TIME * 0.9 - wp.x * 0.55 + wp.z * 0.30) * 0.5 + 0.5, flutter = sin(TIME * 3.1 + wp.x * 5.0 + wp.z * 4.0);
	vec3 push = vec3(0.86, 0.0, -0.5) * (gust * 0.9 + flutter * (0.12 + 0.16 * gust) - 0.25) * wind * k; push.y = -abs(push.x) * 0.25;
	lp = VERTEX; ln = NORMAL; VERTEX += inverse(mat3(MODEL_MATRIX)) * push; vn = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment(){
	NORMAL = normalize(vn); vec3 c = max(COLOR.rgb, vec3(0.10, 0.08, 0.05) * max(COLOR.r, max(COLOR.g, COLOR.b)));
	float eve = smoothstep(0.20, 0.42, night_amount) * smoothstep(0.62, 0.50, night_amount), night = smoothstep(0.50, 0.75, night_amount);
	ALBEDO = c; EMISSION = c * mix(mix(shade, shade_eve, eve), vec3(0.020, 0.022, 0.034), night);
	if (fire.w > 0.0) { vec3 to = fire.xyz - lp; float d = length(to); EMISSION += c * vec3(1.0, 0.42, 0.10) * (0.12 + 2.1 * eve + 0.35 * night) * smoothstep(-0.15, 0.55, dot(normalize(ln), to / max(d, 0.05))) * pow(max(1.0 - d / fire.w, 0.0), 1.6) * (1.0 + 0.06 * sin(TIME * 7.0) * sin(TIME * 4.3)); }
	ROUGHNESS = 0.85; SPECULAR = 0.2;
}
void light(){
	vec3 l = LIGHT_COLOR / PI * ATTENUATION; float through = pow(clamp(dot(-LIGHT, VIEW), 0.0, 1.0), 2.0) * step(l.b, l.r);
	DIFFUSE_LIGHT += l * (clamp(dot(NORMAL, LIGHT) * 0.86 + 0.14, 0.0, 1.0) + through * through_);
}
