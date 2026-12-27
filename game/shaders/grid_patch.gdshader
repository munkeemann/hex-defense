shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
#include "res://shaders/onland.gdshaderinc"
// The hexagons round the hand while something is to be placed (grid_patch.gd): thin pale lines that fade out with the distance from it. INSTANCE_CUSTOM: x = how good the ground is (1: it can stand there, less: free, but not for this, 0: no line), y = the number of the hexagon, z = 1: snow and ice, there the lines are dark
uniform vec2 focus = vec2(0.0);          // where the hand is: glides, while the hexagons are laid anew only when it comes to another one
uniform float strength = 0.0;
uniform float night = 0.0;
uniform float wide_ = 5.0;               // there the last of it is gone
varying vec2 at; varying vec2 place; varying flat float good; varying flat float snow;
void vertex(){
	good = INSTANCE_CUSTOM.x; snow = INSTANCE_CUSTOM.z; at = VERTEX.xz; vec2 mid = MODEL_MATRIX[3].xz; vec3 l = land_lay(brow_code(INSTANCE_CUSTOM.y), at, mid, 1.0); VERTEX = l; place = mid + l.xz;
	if (good <= 0.0) VERTEX = vec3(0.0, -500.0, 0.0);
}
float hexagon(vec2 p, float r){ p = abs(p); p -= 2.0 * min(dot(vec2(-BROW_IN, 0.5), p), 0.0) * vec2(-BROW_IN, 0.5); p -= vec2(clamp(p.x, -0.57735 * r, 0.57735 * r), r); return length(p) * sign(p.y); }
void fragment(){
	float d = max(-hexagon(at, BROW_IN), 0.0), px = 0.5 * (fwidth(at.x) + fwidth(at.y));          // each hexagon paints its own half of a line
	float w = max(0.016, 0.42 * px), line = 1.0 - smoothstep(w - 0.35 * px, w + 0.65 * px, d), soft_ = 1.0 - smoothstep(w, 0.085 + px, d), glow = 1.0 - smoothstep(0.0, 0.40, d);
	float fade = 1.0 - smoothstep(0.18, 1.0, length(place - focus) / wide_); fade *= mix(0.40, 1.0, fade);
	vec3 pale = mix(vec3(0.90, 0.97, 0.84), vec3(0.60, 0.78, 1.0), night), ink = mix(vec3(0.05, 0.08, 0.03), vec3(0.01, 0.02, 0.07), night);
	pale = mix(pale, vec3(0.09, 0.15, 0.32), snow); ink = mix(ink, vec3(0.45, 0.60, 0.85), snow);
	float a = glow * 0.03; vec3 c = pale * a; float over = soft_ * 0.18; c = mix(c, ink, over); a = mix(a, 1.0, over); over = line * 0.40; c = mix(c, pale, over); a = mix(a, 1.0, over);          // a breath of light, a soft dark seam that holds the line on pale ground, the line
	ALBEDO = c / max(a, 0.001); ALPHA = a * fade * strength * good;
}
