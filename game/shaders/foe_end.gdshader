shader_type spatial;
render_mode cull_disabled;
// Whoever of the crowd has fallen (Antics.fell). How he ends: 0 he is knocked over; 1 a skeleton comes apart into its bones; 2 the plates fly off an ironclad; 3 who dies in the frost breaks like glass; 4 who dies by fire turns black and sinks into ash; 5 a raft breaks up. Then he burns away from his edges (violet embers) and is gone.
#include "res://shaders/foe_pose.gdshaderinc"
global uniform float night_amount;
instance uniform vec4 last : instance_index(5) = vec4(0.0, 0.0, 0.0, 0.5);          // when he fell, how he ends, how hard he was struck, after so many seconds he burns
varying vec3 at; varying flat float metal; varying flat float glow; varying float cold;
float dice(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float cloud(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(dice(i), dice(i + vec3(1, 0, 0)), f.x), mix(dice(i + vec3(0, 1, 0)), dice(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(dice(i + vec3(0, 0, 1)), dice(i + vec3(1, 0, 1)), f.x), mix(dice(i + vec3(0, 1, 1)), dice(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void vertex(){
	int bits = int(UV.x + 0.5), how = int(last.y + 0.5); metal = float(bits & 1); glow = UV.y; at = VERTEX * 1.3 + vec3(UV2.x * 3.7, metal * 1.9, 0.0); cold = 0.0;
	float tall = fract(UV2.y) * 16.0, t = max(clock - last.x, 0.0); mat4 m = joint(UV2, IN_SHADOW_PASS); limb(VERTEX, NORMAL, bits); vec3 v = (m * vec4(VERTEX, 1.0)).xyz, n = mat3(m) * NORMAL;
	bool loose = how == 1 || how == 3 || how == 5 || how == 2 && metal > 0.5; if (!loose) carried(v, n, tall);
	if (loose) {          // each part for itself: up, away, down, one small hop, and there it lies
		vec3 key = vec3(floor(UV2.x + 0.5), metal * 5.0, floor(own.z * 97.0)); float a = dice(key) * 6.2832, b = dice(key + 3.1), c = dice(key + 7.7); vec3 mid = m[3].xyz;
		float wait = how == 3 ? 0.10 : how == 1 ? 0.05 + 0.22 * b : 0.04, force = how == 3 ? 0.88 : how == 1 ? 0.75 : how == 5 ? 0.9 : 1.15; force *= sqrt(tall) * (0.8 + 0.5 * last.z);
		vec3 go = vec3(cos(a) * (0.35 + 0.95 * c), 1.5 + 1.5 * b, sin(a) * (0.35 + 0.95 * c)) * force; go.xz += blow.xz * 0.6; float g = 9.0, high = max(mid.y - 0.05 * tall, 0.0), down = (go.y + sqrt(go.y * go.y + 2.0 * g * high)) / g;
		float x = max(t - wait, 0.0), y = min(x, down), hop = clamp((x - down) / 0.22, 0.0, 1.0); vec3 axis = normalize(vec3(sin(a * 3.0), 0.4 * (c - 0.5), cos(a * 3.0))); float turn = (4.0 + 7.0 * c) * y + 0.8 * hop;
		v = mid + spun(v - mid, axis, turn) + vec3(go.x * y, go.y * y - 0.5 * g * y * y, go.z * y) + vec3(go.x * 0.05, 0.28 * tall * hop * (1.0 - hop), go.z * 0.05) * step(0.001, hop); n = spun(n, axis, turn);
	}
	if (how == 4) { float k = smoothstep(last.w - 0.05, last.w + 0.45, t); v.y *= 1.0 - 0.80 * k; v.xz *= 1.0 + 0.22 * k; }
	VERTEX = (bits & HULL) != 0 ? vec3(0.0) : v; NORMAL = n;
}
void fragment(){
	if (!(dot(NORMAL, NORMAL) > 0.5)) NORMAL = vec3(0.0, 0.0, 1.0);
	int how = int(last.y + 0.5); float t = clock - last.x, k = smoothstep(0.0, 0.53, t - last.w), n = cloud(at * 7.0), left = n - k * 1.12 + 0.06; if (left < 0.0) discard;
	vec3 c = COLOR.rgb * (0.80 + 0.50 * own.z) * mix(vec3(1.10, 1.0, 0.84), vec3(0.88, 1.0, 1.14), fract(own.z * 7.31)) * (1.0 - 0.45 * smoothstep(0.1, 0.5, t)); vec3 inner = vec3(1.0, 0.55, 0.9), outer = vec3(0.55, 0.20, 1.0); float shine = 0.0; vec3 ice = vec3(0.0);
	if (how == 3) { float rim = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.0); c = mix(c, vec3(0.30, 0.62, 0.90), 0.62); ice = mix(vec3(0.06, 0.20, 0.36), vec3(0.55, 0.85, 1.0), rim) * mix(0.35, 0.8, night_amount); inner = vec3(0.8, 0.97, 1.0); outer = vec3(0.20, 0.60, 1.0); }
	if (how == 4) { float soot = smoothstep(0.0, 0.32, t + 0.25 * n); c = mix(c, vec3(0.018, 0.015, 0.014), soot); inner = vec3(1.0, 0.75, 0.25); outer = vec3(1.0, 0.25, 0.04); shine = smoothstep(0.72, 0.80, cloud(at * 5.0 + 3.0)) * soot * (1.0 - k) * 0.8; }
	ALBEDO = c; ROUGHNESS = how == 3 ? 0.25 : mix(0.82, 0.4, metal); METALLIC = metal * 0.3;
	EMISSION = c * night_amount * 0.25 + ice + outer * shine + mix(outer, inner, smoothstep(0.06, 0.0, left)) * smoothstep(0.16, 0.0, left) * step(0.01, k) * 1.8;
}
