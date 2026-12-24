shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// Marks painted over the ground. Colour and strength come with the mesh. arrow = 1: the quad carries one thick chevron with a dark edge and a lit front.
uniform float pulse = 0.0;
uniform float arrow = 0.0;
varying vec3 paint; varying float wild;          // wild = away from the road: a full dark edge
void vertex(){ paint = pow(COLOR.rgb, vec3(2.2)); wild = INSTANCE_CUSTOM.x; }
void fragment(){
	vec3 c = paint; float a = COLOR.a * (1.0 - pulse * (0.5 + 0.5 * sin(TIME * 4.0)) * 0.25);
	if (arrow > 0.5){
		vec2 p = (UV - 0.5) * vec2(0.62, 0.56); float x = abs(p.x); float along = p.y + 0.07 - 0.80 * x;      // y runs back from the tip
		float d = max(abs(along) * 0.781 - 0.060, x + p.y * 0.30 - 0.215); float w = fwidth(d) * 0.75 + 0.0005;
		float body = smoothstep(w, -w, d); float edge = smoothstep(0.052 + w, 0.022, d);
		c = mix(vec3(0.030, 0.012, 0.022), c * mix(0.72, 1.0, smoothstep(0.055, -0.01, along)) + vec3(0.42, 0.36, 0.26) * smoothstep(-0.030, -0.058, along * 0.781), body);
		a *= max(body, edge * mix(0.86, 1.0, wild));
	}
	ALBEDO = c; ALPHA = a;
}
