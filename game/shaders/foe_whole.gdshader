shader_type spatial;
// One of the crowd in one piece (Horde.sew): skin, steel and eyes in one paint. The light is that of foe.gdshader, which the kings still wear; what lay over him as a second skin before (the blink of a hit, the crust of frost) is part of it here and costs nothing.
#include "res://shaders/foe_pose.gdshaderinc"
#include "res://shaders/glow.gdshaderinc"
global uniform float night_amount;
global uniform vec3 sun_dir;
uniform vec3 warm : source_color = vec3(1.0, 0.11, 0.05);
uniform vec4 glows[8];          // how his eyes and his magic shine: colour, and how strongly
instance uniform float coat : instance_index(6) = 0.0;          // 1 = the blink of a hit, 2 = the blue of frost, 3 = the crust it is in a run (Foe.tint)
varying vec3 up; varying flat float metal; varying flat float glow; varying flat float hull; varying flat float bright;
void vertex(){
	metal = float(int(UV.x + 0.5) & 1); glow = UV.y; hull = float((int(UV.x + 0.5) & HULL) != 0); float shine = smoothstep(0.45, 0.80, night_amount); bright = 0.0; if (hull > 0.5 && shine > 0.0) bright = smoothstep(0.05, 0.32, dot(glow_at(MODEL_MATRIX[3].xyz + vec3(0.0, 0.1, 0.0), vec3(0.0, 1.0, 0.0)), vec3(0.6, 0.4, 0.0)));          // how much light lies on his ground
	settle(VERTEX, NORMAL, hull > 0.5 && shine > 0.0 && !IN_SHADOW_PASS ? UV - vec2(8.0, 0.0) : UV, UV2, IN_SHADOW_PASS);
	if (hull > 0.5 && shine > 0.0) { float far_ = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z; VERTEX += normalize(NORMAL) * far_ * 0.00110 * shine * smoothstep(8.0, 30.0, far_) / length(MODEL_MATRIX[1].xyz); vec3 eye = transpose(mat3(MODEL_MATRIX)) * (CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz) / dot(MODEL_MATRIX[1].xyz, MODEL_MATRIX[1].xyz); VERTEX = eye + (VERTEX - eye) * (1.0 + 0.55 / max(far_, 1.0)); }          // the edge is as wide in the picture whether he is near or far; close by there is none. It lies a little further back than he: so it shows round him, not between his arms and legs
	 up = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment(){
	if (!(dot(NORMAL, NORMAL) > 0.5)) NORMAL = vec3(0.0, 0.0, 1.0);          // no direction, no light: one such dot would shine as a white ball
	float n = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	if (hull > 0.5) { ALBEDO = vec3(0.0); EMISSION = mix(vec3(0.62, 0.60, 0.57), vec3(0.012, 0.014, 0.022), bright) * night_amount; ROUGHNESS = 1.0; SPECULAR = 0.0; }          // a thin dim line, painted, not drawn: neutral here, the air makes it moon blue, and on ground that is lit it turns dark, so that he stands off there, too
	else if (glow > 0.5) { vec4 g = glows[int(glow + 0.5)]; ALBEDO = g.rgb; EMISSION = g.rgb * g.a; ROUGHNESS = 1.0; }
	else {
		vec3 c = COLOR.rgb; float grey = dot(c, vec3(0.30, 0.55, 0.15)); c = max(mix(vec3(grey), c, 1.35), vec3(0.0)); float far = smoothstep(14.0, 44.0, -VERTEX.z);
		c *= 0.80 + 0.50 * own.z; c *= mix(vec3(1.10, 1.0, 0.84), vec3(0.88, 1.0, 1.14), fract(own.z * 7.31));          // no two of them are quite the same colour
		vec3 seen = normalize(NORMAL); float edge = pow(1.0 - n, mix(3.6, 2.3, far)) * smoothstep(-0.25, 0.55, seen.y + 0.35 * seen.x), low = pow(1.0 - n, 2.0) * smoothstep(0.1, 0.8, -seen.y), top = smoothstep(0.35, 0.95, up.y) * far, pale = smoothstep(0.16, 0.60, grey);
		float hide = smoothstep(0.02, 0.18, c.r - c.g) * smoothstep(0.0, 0.10, c.g - c.b) * night_amount; c *= 1.0 - 0.38 * hide;          // leather and fur stay brown: with a light of their own they were as orange as the lit road
		ALBEDO = c * mix(1.12, 1.25, night_amount); ROUGHNESS = mix(0.82, 0.36, metal); METALLIC = 0.65 * metal * (1.0 - 0.6 * night_amount); SPECULAR = mix(0.35, 0.55, metal);
		EMISSION = c * (0.06 * far + night_amount * mix(0.12, 0.50, far)) + warm * (edge * mix(0.30, mix(1.1, 1.4, far), night_amount) * mix(0.45, 1.0, smoothstep(-0.6, 0.5, up.y)) + top * 0.03 * night_amount) * mix(1.0, 0.42, pale) + c * vec3(1.0, 0.55, 0.20) * low * 0.8 * night_amount;          // pale stone and steel take less of it, or trolls turn pink
		// he stands out from his ground beside a lantern and far from one: the moon on all that looks up, his whole body a step lighter (the same line as in foe.gdshader)
		float seen_ = night_amount * smoothstep(8.0, 30.0, -VERTEX.z); EMISSION += seen_ * (c * vec3(0.52, 0.50, 0.36) * 1.90 + vec3(0.52, 0.62, 0.60) * (0.09 * smoothstep(0.25, 0.95, up.y) + 0.30 * edge * smoothstep(-0.2, 0.6, up.y))); EMISSION += smoothstep(0.45, 0.80, night_amount) * smoothstep(10.0, 34.0, -VERTEX.z) * vec3(0.80, 0.80, 0.78) * 0.30 * smoothstep(0.70, 0.25, n) * smoothstep(-0.35, 0.45, dot(normalize(up), sun_dir));
	}
	if (coat > 0.5) {          // laid over him as a skin that takes no light: so much of what is below stays
		vec3 over; float a;
		if (coat < 1.5) { over = vec3(1.0, 0.571, 0.196); a = 0.28; }
		else { float crust = smoothstep(0.62, 0.92, up.y), rim = smoothstep(0.52, 0.12, n); bool run = coat > 2.5; over = run ? mix(vec3(0.16, 0.42, 0.78), vec3(0.58, 0.80, 0.95), crust) : vec3(0.12, 0.52, 1.0); a = run ? max(0.05, max(rim * 0.46, crust * 0.36)) : 0.26 + 0.25 * rim; }
		ALBEDO *= 1.0 - a; EMISSION = EMISSION * (1.0 - a) + over * a; METALLIC *= 1.0 - a; SPECULAR *= 1.0 - a;
	}
}
