shader_type spatial;
// The torches, bowls and lamps on all that is built (torches.gd). Both models of a house lie in one mesh: UV2.x says which one a point belongs to, UV2.y what it is: 0 wood and stone, 1 metal, 2 what glows.
// INSTANCE_CUSTOM: x = 0 at a wall, 1 on the ground; y = the hour it is lit; z = its colour; w = how bright
global uniform float night_amount;
uniform vec3 hues[6] : source_color;
varying flat vec3 hue; varying flat float on; varying flat float kind; varying float head;
void vertex(){
	hue = hues[int(INSTANCE_CUSTOM.z + 0.5)]; on = smoothstep(INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.y + 0.03, night_amount) * INSTANCE_CUSTOM.w; kind = UV2.y; head = smoothstep(-0.10, 0.22, VERTEX.y - 0.30 * INSTANCE_CUSTOM.x);
	if (abs(UV2.x - INSTANCE_CUSTOM.x) > 0.5) VERTEX = vec3(0.0);
}
void fragment(){
	bool glows = kind > 1.5; vec3 c = glows ? hue * 0.55 + 0.05 : COLOR.rgb; float metal = float(kind > 0.5 && !glows);
	ALBEDO = c; ROUGHNESS = mix(0.8, 0.42, metal); METALLIC = 0.55 * metal; SPECULAR = 0.4;
	EMISSION = glows ? hue * (0.10 + 2.2 * on) : c * hue * on * head * 1.6;          // the wood right under the flame shines with it
}
