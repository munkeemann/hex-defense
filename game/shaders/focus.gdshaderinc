// Where the eye shall rest (focus.gd): x = how near the road or the castle is, y = how near a building stands. Without such a picture (the title, the first valley) nothing is singled out: the middle.
global uniform sampler2D focus_map : filter_linear, repeat_disable;
global uniform vec4 focus_area;          // corner x, z, 1 / width, 1 / height
vec3 focus_way(vec2 p){ if (focus_area.z <= 0.0) return vec3(0.5, 0.0, 0.0); vec2 f = textureLod(focus_map, (p - focus_area.xy) * focus_area.zw, 0.0).rg; return vec3(smoothstep(0.10, 0.80, f.x), f.y, smoothstep(0.72, 0.90, f.x) * smoothstep(0.75, 0.45, f.y)); }          // z: the road itself and one hexagon beside it, but not what is built there
vec2 focus_at(vec2 p){ return focus_way(p).xy; }
float outland(vec2 here){ return focus_area.z <= 0.0 ? 0.0 : 1.0 - max(here.x, smoothstep(0.0, 0.6, here.y)); }          // 1 = far from road and buildings
