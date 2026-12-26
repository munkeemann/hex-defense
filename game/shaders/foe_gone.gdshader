shader_type spatial;
render_mode cull_disabled;
// Whoever has fallen: he burns away from his edges in violet embers and is gone, a moment after he has hit the ground (Foe.fall). gone = the hour he fell, by the clock of the effects.
global uniform float night_amount;
uniform float metal = 0.0;
uniform float now = 0.0;
instance uniform float gone = 0.0;
varying vec3 at;
void vertex(){ at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float dice(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float cloud(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(dice(i), dice(i + vec3(1, 0, 0)), f.x), mix(dice(i + vec3(0, 1, 0)), dice(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(dice(i + vec3(0, 0, 1)), dice(i + vec3(1, 0, 1)), f.x), mix(dice(i + vec3(0, 1, 1)), dice(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void fragment(){
	float k = smoothstep(0.42, 0.95, now - gone), n = cloud(at * 7.0), left = n - k * 1.12 + 0.06; if (left < 0.0) discard;
	vec3 c = COLOR.rgb * (1.0 - 0.55 * smoothstep(0.1, 0.5, now - gone)); ALBEDO = c; ROUGHNESS = mix(0.82, 0.4, metal);
	EMISSION = c * night_amount * 0.25 + mix(vec3(0.55, 0.20, 1.0), vec3(1.0, 0.55, 0.9), smoothstep(0.06, 0.0, left)) * smoothstep(0.16, 0.0, left) * step(0.01, k) * 1.8;
}
