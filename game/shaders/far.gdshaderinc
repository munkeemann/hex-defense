// Land far from the eye: one plain column for each hexagon, in the colours of the carved ones (grown.gd). COLOR = its top; INSTANCE_CUSTOM: x mist and rise (rise.gdshaderinc), y what it is: 0 turf, 1 brown rock, 2 grey rock, 3 snow, 4 table top, 5 ice, 6 river bed; z = its brow (Brow.code), w 1 = an old one that sinks when the new land comes, 2 and more = road: 2 + 4 for each edge it crosses, 4 times 1, 2, 4 ..
global uniform vec4 mist_color : source_color;
global uniform float mist_light;
global uniform vec3 sun_dir;
global uniform float night_amount;
uniform sampler2D land_map : filter_linear, repeat_disable; uniform vec4 land_area;
uniform sampler2D surface : filter_linear_mipmap, repeat_enable;
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 sides[7];
uniform float alone = 0.0;          // 1 = single columns in the snow behind the ridges: their mist is their own, the map does not reach there, and none is carved
#include "rise.gdshaderinc"
#include "stone.gdshaderinc"
#include "brow.gdshaderinc"
#include "boulder.gdshaderinc"
varying float mist; varying vec3 wp; varying vec3 wn; varying vec3 lp; varying flat vec3 what; varying float top_y;
void vertex(){
	float going = step(0.5, INSTANCE_CUSTOM.w) * step(INSTANCE_CUSTOM.w, 1.5), thin = alone < 0.5 && going < 0.5 && rise_mist(INSTANCE_CUSTOM.x) < CARVED && !far_off(MODEL_MATRIX[3].xz) ? 0.06 : 0.0;          // near the eye it stands hidden inside the carved column: it throws the shadow, and while land rises nobody looks into open walls
	if (going > 0.5 && rise.z > 50.0) thin = 1.0;
	VERTEX.xz *= 1.0 - thin; VERTEX.y -= VERTEX.y * thin * 2.0 / length(MODEL_MATRIX[1].xyz);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; lp = VERTEX; wn = NORMAL; what = INSTANCE_CUSTOM.yzw; top_y = MODEL_MATRIX[3].y + length(MODEL_MATRIX[1].xyz);
	float num = rise_num(INSTANCE_CUSTOM.x); mist = rise_mist(INSTANCE_CUSTOM.x); if (thin > 0.0 && thin < 0.5) { VERTEX.y -= 0.10 / length(MODEL_MATRIX[1].xyz); wp.y -= 0.10; } if (mist > 0.0 && alone < 0.5) { vec2 u = (wp.xz - land_area.xy) / land_area.zw; mist = textureLod(land_map, vec2(u.x, 0.5 + clamp(u.y, 0.002, 0.998) * 0.5), 0.0).b; if (NORMAL.y < 0.5) mist = wall_mist(textureLod(land_map, vec2((MODEL_MATRIX[3].x - land_area.x) / land_area.z, 0.5 + clamp((MODEL_MATRIX[3].z - land_area.y) / land_area.w, 0.002, 0.998) * 0.5), 0.0).b, mist, wp.y); mist = max(low_mist(mist, wp.y), veiled(wp.xz)); }
	if (going > 0.5) { float gone = risen(MODEL_MATRIX[3].xz, rise.w, 0.0, 0.50); gone *= gone; VERTEX.y -= gone * (wp.y + 4.0) / length(MODEL_MATRIX[1].xyz); wp.y -= gone * (wp.y + 4.0); mist = max(mist, gone); }
	float up_ = going > 0.5 ? 1.0 : risen(MODEL_MATRIX[3].xz, num, 0.0, 0.52); if (up_ < 1.0) { float low = -3.4, k = rise_back(up_, 0.55); VERTEX.y += (mix(low, wp.y, k) - wp.y) / length(MODEL_MATRIX[1].xyz); wp.y = mix(low, wp.y, k); mist = max(mist, 1.0 - smoothstep(0.0, 0.55, up_)); }
}
void fragment(){
	float air = smoothstep(0.66, 0.97, mist + 0.14 * smoothstep(1.5, -1.0, wp.y));
	bool top = wn.y > 0.5; vec3 c = top ? COLOR.rgb : sides[int(what.x + 0.5)]; float eve = smoothstep(0.24, 0.42, night_amount) * smoothstep(0.62, 0.50, night_amount), night = 1.0 - smoothstep(0.04, 0.35, dot(mist_color.rgb, vec3(0.3, 0.5, 0.2)));
	float big = texture(surface, wp.xz * 0.105).r, small = texture(surface, wp.zx * 0.31 + 0.37).r, deep = top_y - wp.y; bool turf = what.x < 0.5, rock = what.x > 1.5 && what.x < 4.5;
	vec2 hq = abs(lp.xz); float rim = max(hq.y, hq.x * 0.8660254 + hq.y * 0.5) / 0.8660254, px = clamp(fwidth(rim), 0.0005, 0.3);
	vec3 stone = vec3(0.0); if (top) {
		rim = 0.30 + 0.45 * texture(surface, wp.xz * 0.23 + 0.7).r;          // no hexagon is to be seen; where land drops the light rounds it off
		int code = alone > 0.5 ? 0 : int(max(what.y, 0.0) + 0.5); if (code > 0) { vec3 b = brow_lean(code, lp.xz); NORMAL = normalize((VIEW_MATRIX * vec4(b.x * 1.1, 1.0, b.z * 1.1, 0.0)).xyz); }
		if (turf) c *= mix(vec3(0.78, 0.86, 0.88), vec3(0.98, 0.98, 0.82), smoothstep(0.36, 0.64, big)) * mix(mix(vec3(1.06, 0.88, 0.96), vec3(1.00, 0.91, 1.14), eve), vec3(0.86, 0.60, 1.00), night);
		if (turf) c = meadow(c, wp.xz, alone > 0.5 ? 0.0 : textureLod(land_map, vec2((wp.x - land_area.x) / land_area.z, (wp.z - land_area.y) / land_area.w * 0.5), 0.0).g, log2(max(max(length(dFdx(wp.xz)), length(dFdy(wp.xz))), 1e-5) * 1024.0));
		if (turf) { float tuft = (texture(gravel, wp.xz * 0.3125).a - 0.5) * 2.0 * smoothstep(0.30, 0.62, rim + (small - 0.5) * 0.35) * (1.0 - smoothstep(0.93, 0.96, rim)) * (1.0 - smoothstep(60.0, 110.0, -VERTEX.z)); c *= tuft > 0.0 ? mix(vec3(1.0), vec3(1.55, 1.35, 1.12), tuft) : mix(vec3(1.0), vec3(0.52, 0.66, 0.62), -tuft); }
		else if (what.x < 2.5 || what.x > 3.5 && what.x < 4.5) c = stone_top(c, wp.xz, what.x > 1.5 && what.x < 2.5 ? 0.0 : 1.0, smoothstep(0.25, 0.75, big), 0.0);          // the same sheet as near by
		else if (what.x < 3.5) c = snow_top(c, wp.xz);
		if (what.z > 1.5) {          // the road: a pale band from the middle to each edge it crosses
			int ways = int(what.z + 0.5) >> 2; float off = length(lp.xz); for (int k = 0; k < 6; k++) if ((ways >> k & 1) == 1) { float a = (float(k) - 1.5) * PI / 3.0; vec2 to = vec2(cos(a), sin(a)); float t = clamp(dot(lp.xz, to), 0.0, 0.87); off = min(off, length(lp.xz - to * t)); }
			float pw = clamp(fwidth(off), 0.001, 0.4); c = mix(c, vec3(0.150, 0.100, 0.050), smoothstep(0.42 + pw, 0.40 - pw, off) * 0.7); c = mix(c, vec3(0.50, 0.375, 0.245) * (0.86 + 0.28 * small), smoothstep(0.335 + pw, 0.335 - pw, off));
		}
	} else {
		if (what.x < 4.5) {          // boulders as near by, and what hangs over them: grass, moss or snow
			bool snowy = what.x > 2.5 && what.x < 3.5; float hang = 0.10 + 0.40 * smoothstep(0.35, 0.75, texture(surface, vec2((wp.x + wp.z) * 0.31, 0.3 + (wp.x - wp.z) * 0.31)).r);
			if (deep < hang) c = turf ? COLOR.rgb * 0.8 : snowy ? vec3(0.72, 0.76, 0.86) : what.x > 1.5 && what.x < 2.5 ? vec3(0.150, 0.200, 0.062) : vec3(0.225, 0.235, 0.052);
			else { vec3 look; c = boulder_look(wp, wn, normalize(vec3(-wn.z, 0.0, wn.x)), length(fwidth(wp)) * 0.7, deep, 2.0, big, look); NORMAL = normalize((VIEW_MATRIX * vec4(look, 0.0)).xyz); stone = boulder_bounce(c, night_amount); }
		}
		c *= mix(0.80, 1.0, smoothstep(-1.4, 0.6, wp.y));
	}
	if (what.x > 1.5 && what.x < 5.5) c *= mix(vec3(1.0), mix(vec3(0.90, 0.93, 0.98), vec3(0.92, 1.12, 1.42), smoothstep(0.06, 0.20, c.r - c.b)) * mix(vec3(0.78, 1.00, 1.09), vec3(0.94, 1.12, 1.06), float(top)), eve * smoothstep(3.0, 7.5, wp.y));
	else if (!turf || !top) c = mix(c, dot(c, vec3(0.3, 0.6, 0.1)) * vec3(0.88, 0.76, 0.72), eve * 0.5);
	ALBEDO = c * (1.0 - mist); EMISSION = mist_color.rgb * mist_light * mist + stone * (1.0 - mist); ROUGHNESS = 0.9; SPECULAR = 0.2 * (1.0 - mist);
#ifdef AIRY
	ALPHA = 1.0 - air;          // what lies deep in the mist melts into whatever is behind it
#endif
}
void light(){
	vec3 l = LIGHT_COLOR / PI * ATTENUATION; l = mix(l, vec3(dot(l, vec3(0.3, 0.5, 0.2))), clamp((l.b - l.r) / max(l.b, 1e-4), 0.0, 1.0) * 0.45);
	float low = smoothstep(0.62, 0.36, sun_dir.y) * step(l.b, l.r) * float(LIGHT_IS_DIRECTIONAL), soft = mix(0.06, 0.24, low); l *= mix(vec3(1.0), vec3(0.62, 0.58, 0.80), low * smoothstep(1.2, 5.0, wp.y));
	if (what.x > 0.5 && what.x < 4.5) l *= mix(vec3(1.0), vec3(1.08, 0.89, 0.66), float(LIGHT_IS_DIRECTIONAL) * step(l.b, l.r));
	DIFFUSE_LIGHT += l * clamp((dot(NORMAL, LIGHT) + soft) / (1.0 + soft), 0.0, 1.0);
}
