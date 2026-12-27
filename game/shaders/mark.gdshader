shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
#include "res://shaders/onland.gdshaderinc"
// Marks painted over the ground. Colour and strength come with the mesh. arrow = 1: the quad carries one thick chevron with a dark edge and a lit front.
// They lie on the round land. lies = 1: one of many, INSTANCE_CUSTOM.y knows its hexagon (Marks.lie); 2: a line round many hexagons, UV: the middle of its hexagon, UV2: number and size of it, NORMAL: which way it gives; 3: one hexagon alone, "ground" is its number.
uniform float pulse = 0.0;
uniform float arrow = 0.0;
uniform int lies = 0;
uniform float hold = 1.0;          // 0: it goes over the brow, 1: it draws in before it
instance uniform float ground = 0.0;
varying vec3 paint; varying float wild;          // wild = away from the road: a full dark edge
void vertex(){
	paint = pow(COLOR.rgb, vec3(2.2)); wild = INSTANCE_CUSTOM.x;
	if (lies == 1) {
		int code = brow_code(INSTANCE_CUSTOM.y);
		if (code != 0) { mat3 turn = mat3(MODEL_MATRIX); vec3 q = turn * VERTEX, l = land_lay(code, q.xz, MODEL_MATRIX[3].xz, hold); l.y += q.y; VERTEX = transpose(turn) * l; }
	} else if (lies == 2) {
		int code = int(UV2.x + 0.5);
		if (code != 0) { vec2 p = VERTEX.xz - UV; float far_ = length(NORMAL.xz); if (far_ > 0.01) { vec2 dir = NORMAL.xz / far_; p += dir * land_pull(code, p / UV2.y * 0.97, dir, UV); } VERTEX = vec3(p.x + UV.x, VERTEX.y + brow_dip(code, p, UV), p.y + UV.y); }
	} else if (lies == 3 && ground > 0.5) { vec3 l = land_lay(int(ground + 0.5), VERTEX.xz, MODEL_MATRIX[3].xz, 1.0); VERTEX = vec3(l.x, VERTEX.y + l.y, l.z); }
}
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
