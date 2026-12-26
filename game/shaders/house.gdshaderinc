// What a thing is made of and what its house makes of it (scripts/house.gd). Every model and every card was painted once: blue for cloth, grey for stone, brown for wood, yellow for gold, sand and straw on what belongs to all.
// Used by built.gdshader for the models and by card.gdshader for their pictures, so both always agree.
uniform vec3 cloth : source_color = vec3(0.18, 0.38, 0.78);
uniform vec4 stone : source_color = vec4(1.0, 1.0, 1.0, 0.0);         // a = how much of it
uniform vec4 wood : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform vec4 gold : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform vec4 moss : source_color = vec4(0.36, 0.55, 0.16, 0.0);       // on whatever stone looks up
uniform float shared = 0.0;                                           // built by everybody: its sand-coloured cloth takes the colour of whoever leads
uniform float thatch = 0.0;                                           // only its straw is dyed: the farm, whose roofs show whose land this is
uniform float dyed = 1.0;                                             // 0: its blue is its own (a whale, a peacock)
uniform float flag = 0.0;                                             // all of it is cloth
uniform vec4 leaf : source_color = vec4(0.10, 0.40, 0.20, 0.0);       // green leaves: another green than the meadow's
uniform vec4 tip : source_color = vec4(0.95, 0.60, 0.10, 0.0);        // and what the brightest of them turn to: the Druid's amber
const vec3 GREY = vec3(0.26, 0.62, 0.12);
struct Made { float cloth; float sand; float stone; float wood; float gold; float ear; float g; float crown; };          // crown = 0: at the foot, where leaves are moss and stay green
Made made_of(vec3 c){          // linear colours
	Made m; m.crown = 1.0; float r = max(c.r, 0.001), most = max(c.r, max(c.g, c.b)), least = min(c.r, min(c.g, c.b)), sat = (most - least) / max(most, 0.001), gr = c.g / r, br = c.b / r; m.g = dot(c, GREY);
	m.cloth = smoothstep(1.9, 2.5, c.b / max(c.g, 0.001)) * smoothstep(2.2, 3.2, br) * smoothstep(1.25, 1.02, c.r / max(c.g, 0.001));
	m.cloth *= dyed;
	float sand = step(c.g, c.r) * smoothstep(0.76, 0.82, gr) * smoothstep(0.42, 0.50, br) * smoothstep(0.630, 0.605, br);
	float straw = smoothstep(0.55, 0.585, gr) * smoothstep(0.76, 0.72, gr) * smoothstep(0.08, 0.12, br) * smoothstep(0.38, 0.33, br) * smoothstep(0.10, 0.18, c.r) * 0.92;
	float both = max(max(shared * max(sand, straw), thatch * straw), flag * smoothstep(0.02, 0.06, m.g) * smoothstep(0.92, 0.80, sat));
	m.stone = (1.0 - smoothstep(0.24, 0.40, sat)) * smoothstep(0.03, 0.09, m.g) * (1.0 - both);
	float brown = step(c.g, c.r) * step(c.b, c.g) * (1.0 - m.stone) * (1.0 - both);
	m.gold = brown * smoothstep(0.86, 0.91, sat) * smoothstep(0.30, 0.42, gr) * smoothstep(0.10, 0.18, c.r);
	m.wood = brown * (1.0 - m.gold) * smoothstep(0.42, 0.55, sat) * smoothstep(0.72, 0.60, c.r) * smoothstep(0.24, 0.32, gr);
	m.ear = brown * smoothstep(0.52, 0.56, gr) * smoothstep(0.13, 0.09, br) * smoothstep(0.12, 0.25, c.r);
	m.sand = both;
	return m;
}
vec3 dressed(vec3 c, Made m, float metal){
	c = mix(c, cloth * (c.b / 0.56), m.cloth); c = mix(c, cloth * (0.18 + m.g / 0.60), m.sand);
	float green = smoothstep(1.0, 1.25, c.g / max(max(c.r, c.b), 0.001)); c = mix(c, leaf.rgb * (0.30 + m.g / 0.24), leaf.a * green);
	c = mix(c, tip.rgb * (0.40 + m.g / 0.42), tip.a * green * m.crown * smoothstep(0.15, 0.27, m.g));
	c = mix(c, stone.rgb * (m.g / 0.44), m.stone * stone.a * (1.0 - 0.7 * metal));
	c = mix(c, wood.rgb * (m.g / 0.155), m.wood * wood.a);
	return mix(c, gold.rgb * (m.g / 0.50), m.gold * gold.a);
}
