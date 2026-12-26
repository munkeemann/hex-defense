// Mist of a foggy day (daylight.gd): it lies in the low places and far away, what is near keeps its full colours. The same for solid things (haze.gdshader) and for water.
global uniform vec4 air_fog : source_color;          // its colour; a = how foggy
global uniform vec4 air_far : source_color;          // what far things fade into; a = how fast
float fog_at(vec3 p, vec3 eye){
	if (air_fog.a < 0.01) return 0.0;
	float far = length(p - eye), roll = 0.5 + 0.25 * sin(p.x * 0.17 + TIME * 0.10 + 1.3 * sin(p.z * 0.11)) + 0.25 * sin(p.z * 0.23 - TIME * 0.07 + 1.1 * sin(p.x * 0.13 + 2.0));
	float low = smoothstep(4.2, -0.6, p.y) * smoothstep(16.0, 52.0, far) * mix(0.15, 1.0, roll), away = smoothstep(46.0, 120.0, far);
	return air_fog.a * clamp(low * 0.78 + away * 0.55, 0.0, 0.88);
}
/// The air before something that is drawn after the sheet of air: water
vec3 far_air(vec3 c, vec3 p, vec3 eye){ return mix(mix(c, air_far.rgb, 1.0 - exp(-max(length(p - eye) - 34.0, 0.0) * air_far.a * 0.55)), air_fog.rgb, fog_at(p, eye)); }
