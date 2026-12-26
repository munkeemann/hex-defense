shader_type spatial;
render_mode cull_back, depth_draw_always;
// The river. You look through it at the real bed, and everything on it is placed by the land map, never by hexagon.
#include "water_look.gdshaderinc"
uniform float sparks = 1.0;            // the small glitter; 0 if the light brings its own
uniform sampler2D screen_tex : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
#include "rise.gdshaderinc"
#include "glow.gdshaderinc"
#include "air.gdshaderinc"
global uniform float moon_amount;
varying flat float num; varying vec3 wp; varying vec3 net; varying float spark; varying float drifts; varying float plain; varying float clear;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; num = INSTANCE_CUSTOM.y; }
vec3 bed_at(vec2 uv, mat4 ip, mat4 iv){ vec4 v = ip * vec4(uv * 2.0 - 1.0, texture(depth_tex, uv).r, 1.0); return (iv * vec4(v.xyz / v.w, 1.0)).xyz; }
void fragment(){
	vec2 p = wp.xz; float run_in = 9.0; if (num > 0.5 && abs(num - rise.w) < 0.4) { run_in = (rise.z - 0.70) * RISE_PACE * 0.92 - length(p - rise.xy) + (texture(surface, p * 0.13).r - 0.5) * 5.0; if (run_in < 0.0) discard; }          // the river runs into new land
	vec4 l = land_at(p), s = stones_at(p); float sd = l.r - sand, sn = stone_far(s.r), mist = s.b, d = river_depth(l); vec2 fl = l.ba; float speed = length(fl);
	// the surface rides on the current: two copies, each fading out before it is stretched
	float fa = fract(TIME * 0.35), fb = fract(TIME * 0.35 + 0.5), m = abs(fa * 2.0 - 1.0); vec2 pa = p - fl * (fa - 0.5) * 0.9, pb = p - fl * (fb - 0.5) * 0.9 + vec2(3.7, 1.9);
	vec2 wave = mix(vec2(texture(surface, pa * 0.21).r, texture(surface, pa * 0.21 + 0.5).r), vec2(texture(surface, pb * 0.21).r, texture(surface, pb * 0.21 + 0.5).r), m) - 0.5;
	vec2 fine = mix(vec2(texture(surface, pa * 0.83).r, texture(surface, pa * 0.83 + 0.5).r), vec2(texture(surface, pb * 0.83).r, texture(surface, pb * 0.83 + 0.5).r), m) - 0.5;
	vec2 dir = fl / max(speed, 0.08) * 0.17;
	float streak = mix(texture(surface, pa * 0.5 + dir * 0.5).r + texture(surface, pa * 0.5).r + texture(surface, pa * 0.5 - dir * 0.5).r, texture(surface, pb * 0.5 + dir * 0.5).r + texture(surface, pb * 0.5).r + texture(surface, pb * 0.5 - dir * 0.5).r, m) / 3.0;
	// the bed, a little bent by the surface
	vec3 bed = bed_at(SCREEN_UV, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX); float thick = max(wp.y - bed.y, 0.0), own = thick;
	vec2 uv = SCREEN_UV + wave * min(thick * 2.0, 1.0) * 0.11 * vec2(PROJECTION_MATRIX[0][0], PROJECTION_MATRIX[1][1]) * 0.5 / -VERTEX.z;
	bed = bed_at(uv, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX); if (bed.y > wp.y - 0.01) uv = SCREEN_UV; else thick = wp.y - bed.y;
	vec3 through = textureLod(screen_tex, uv, 0.0).rgb; through = mix(through, dot(through, vec3(0.3, 0.5, 0.2)) * vec3(0.42, 1.22, 1.28), 0.10 * smoothstep(0.0, 0.12, thick)) * mix(vec3(1.0), vec3(0.80, 1.07, 1.12), smoothstep(0.0, 0.12, thick)) * 1.16 * exp(-vec3(0.50, 0.20, 0.18) * (d * 1.0 + min(thick, 0.45) * 0.6));       // sand seen through water turns cool, never olive
	float body = (0.20 + 0.32 * smoothstep(18.0, 38.0, -VERTEX.z) + 0.22 * eve()) * smoothstep(0.0, 0.10, thick) + 0.28 * smoothstep(0.02, 0.17, d) + 0.54 * smoothstep(0.14, 0.62, d); body = min(body, 0.97);          // seen from near the gravel shows, from afar the shallows are one calm blue
	vec3 c = river_colour(d) * (1.0 + (streak - 0.5) * 0.5 * min(speed, 1.0)) + vec3(0.02, 0.10, 0.13) * smoothstep(0.58, 0.80, streak) * min(speed, 1.0) * smoothstep(0.2, 0.5, d);
	// sunlight gathered into a net on the bed
	vec3 ray = normalize(wp - CAMERA_POSITION_WORLD); vec2 q = p + ray.xz / -ray.y * mix(0.20, 0.60, d);
	vec2 wob = vec2(texture(surface, q * 0.11 + TIME * vec2(0.012, 0.007)).r, texture(surface, q * 0.11 + 0.5 - TIME * vec2(0.008, 0.013)).r) - 0.5;
	float a = texture(surface, q * 0.18 + wob * 0.10).a, some = texture(surface, q * 0.06 + 0.3 - TIME * 0.004).r;
	net = mix(vec3(0.80, 1.0, 0.86), vec3(0.10, 0.62, 0.90), smoothstep(0.10, 0.55, d)) * (exp(-a * 11.0) + 0.10 * exp(-a * 3.5)) * smoothstep(0.02, 0.16, d) * mix(1.0, 0.30, smoothstep(0.35, 0.95, d)) * mix(0.25, 1.1, some) * 0.34;
	// foam: one clean, softly scalloped line that laps in and out along the bank, now wider, now thinner; a few round beads before it; collars round stones
	float px = length(vec2(dFdx(sd), dFdy(sd))) + 0.004, lobe = texture(surface, p * 0.27 + wave * 0.03).b, lap = 0.5 + 0.5 * sin(TIME * 0.85 + texture(surface, p * 0.06).r * 15.0);
	float gap = texture(surface, p * 0.17 + 0.21).r, near = sand > 0.0 ? own * 0.9 + max(sd, 0.0) * 1.4 : min(sd, own * 1.5 + step(0.7, sd)) + (1.0 - smoothstep(0.12, 0.28, sn)) * step(0.10, sd), edge = 0.045 + 0.055 * smoothstep(0.30, 0.70, gap) + 0.030 * lap;      // reeds stand further out than this: no white patch round them
	float slope = length(vec2(dFdx(own) / max(length(dFdx(p)), 1e-4), dFdy(own) / max(length(dFdy(p)), 1e-4))); near += 0.15 * (1.0 - smoothstep(0.03, 0.15, slope));       // a flat top coming up under the water gets loose flecks, not a white plate
	float foam = (1.0 - smoothstep(edge - px, edge + px, near + (0.5 - lobe) * 0.06)) * mix(0.62, 1.0, smoothstep(0.0, edge * 0.8, near));
	foam = max(foam, smoothstep(0.62, 0.72, texture(surface, p * 0.80 + vec2(0.0, lap * 0.02)).b) * smoothstep(0.56, 0.60, texture(surface, p * 0.37 + 0.6).r) * smoothstep(edge + 0.015, edge + 0.03, near) * (1.0 - smoothstep(edge + 0.08, edge + 0.12, near)));
	float ring = 0.022 + 0.010 * sin(TIME * 1.1 + p.x * 3.0 + p.y * 2.0); foam = max(foam, 1.0 - smoothstep(ring - px, ring + px, sn + (0.5 - lobe) * 0.034));
	float gone = fract(TIME * 0.22 + gap); foam = max(foam, (1.0 - smoothstep(0.012, 0.012 + px, abs(sn - 0.07 - gone * 0.20 + wave.x * 0.06))) * (1.0 - gone) * smoothstep(0.40, 0.55, texture(surface, p * 0.4).r) * 0.8);
	foam = max(foam, smoothstep(0.10, 0.80, s.g) * (0.26 + 0.24 * smoothstep(0.40, 0.66, streak)));
	float beach = grown * smoothstep(0.24, 0.32, own) * (1.0 - smoothstep(-0.02, 0.02, sd));          // on far land there is no carved shore: its sand is painted
	if (beach > 0.0 || grown * own > 0.24 && sd < 0.16) foam = max(foam, (1.0 - smoothstep(0.05, 0.05 + px, abs(sd - 0.03))) * 0.045 / (0.045 + px));
	foam *= smoothstep(0.0, 0.03, own + 0.02); foam = max(foam, smoothstep(1.7, 0.2, run_in + (streak - 0.5) * 1.6) * 0.9);
	plain = (1.0 - foam) * (1.0 - mist); net *= plain * (1.0 - 0.55 * eve());
	ALBEDO = mix(c * body, vec3(0.90, 0.96, 1.0), foam) * (1.0 - mist);
	ALBEDO = mix(ALBEDO, vec3(0.40, 0.29, 0.17) * mix(vec3(1.0), vec3(0.72, 0.64, 0.80), eve()) * (1.0 - mist), beach * (1.0 - foam)); plain *= 1.0 - beach;
	vec3 warm_ = glow_at(wp + vec3(wave.x, 0.0, wave.y) * 1.2, vec3(0.0, 1.0, 0.0)); float moony = moon_amount * smoothstep(0.55, 0.75, night_amount);
	EMISSION = through * (1.0 - body) * plain * mix(vec3(1.0), vec3(0.50, 0.68, 0.74), moony) + mist_color.rgb * mist_light * mist;
	EMISSION += warm_ * (mix(c, vec3(0.5), foam * 0.7) * mix(0.35, 1.2, moony) + vec3(0.10) * smoothstep(0.55, 0.75, streak + fine.x * 0.4)) * (1.0 - mist);          // lanterns on the bank: a warm shimmer
	{ vec3 seen_ = far_air(vec3(0.0), wp, CAMERA_POSITION_WORLD), left = far_air(vec3(1.0), wp, CAMERA_POSITION_WORLD) - seen_; clear = left.g; ALBEDO *= clear; EMISSION = EMISSION * clear + seen_; plain *= clear; }
	vec2 across = normalize(INV_VIEW_MATRIX[0].xz), away = vec2(across.y, -across.x); mat2 seen = mat2(vec2(across.x * 0.42, away.x * 1.25), vec2(across.y * 0.42, away.y * 1.25));          // sparks lie flat across the view
	spark = (1.0 - 0.7 * eve() * smoothstep(40.0, 70.0, -VERTEX.z)) * mix(texture(surface, seen * pa).b, texture(surface, seen * pb).b, m) * 0.55 + (0.5 + fine.x) * 0.45;
	drifts = smoothstep(0.38, 0.62, texture(surface, p * 0.052 + TIME * vec2(0.004, 0.003)).r);
	float calm = 1.0 - 0.75 * smoothstep(46.0, 82.0, -VERTEX.z); wave *= calm; fine *= calm;
	NORMAL = normalize((VIEW_MATRIX * vec4(-(wave.x * 0.30 + fine.x * 0.10) * (1.0 - foam), 1.0, -(wave.y * 0.30 + fine.y * 0.10) * (1.0 - foam), 0.0)).xyz);
	ROUGHNESS = mix(0.12, 0.8, foam); SPECULAR = 0.5 * plain;
}
void light(){
	vec3 lit = LIGHT_COLOR / PI * (LIGHT_IS_DIRECTIONAL ? mix(0.40, 1.0, ATTENUATION) : ATTENUATION);
	DIFFUSE_LIGHT += lit * clamp(dot(NORMAL, LIGHT) * 0.65 + 0.35, 0.0, 1.0);
	// glitter: a few sparks anywhere, and a broken path where flat water would mirror the light at the eye
	vec3 h = normalize((INV_VIEW_MATRIX * vec4(normalize(LIGHT + VIEW), 0.0)).xyz); vec2 across = normalize(INV_VIEW_MATRIX[0].xz), tilt = h.xz / max(h.y, 0.05); float tx = dot(tilt, across), ty = dot(tilt, vec2(-across.y, across.x));
	float moony = moon_amount * smoothstep(0.55, 0.75, night_amount), path = mix(exp(-tx * tx / 0.012 - ty * ty / 0.10), exp(-tx * tx / 0.10 - ty * ty / 0.34), moony);          // by night the moon breaks into a broad field of sparks
	SPECULAR_LIGHT += LIGHT_COLOR * min(SPECULAR_AMOUNT * 1.6, 1.0) / PI * ATTENUATION * sparks * smoothstep(0.0, 0.05, spark - 0.90 + 0.27 * path) * plain * (0.45 + 0.75 * path) * mix(1.0, 1.0 + 3.0 * path, moony) * (LIGHT_IS_DIRECTIONAL ? 1.0 : 0.35);
	if (LIGHT_IS_DIRECTIONAL && moony > 0.0) { float field = smoothstep(0.70, 0.80, spark + 0.16 * path - 0.13 * (1.0 - drifts)); SPECULAR_LIGHT += vec3(0.62, 0.86, 1.0) * moony * ATTENUATION * plain * path * (field * mix(0.45, 0.85, drifts) + 0.05); }          // the moon's broad path, broken into flecks that gather in drifts
	if (LIGHT_IS_DIRECTIONAL) SPECULAR_LIGHT += mix(LIGHT_COLOR, vec3(dot(LIGHT_COLOR, vec3(0.3, 0.5, 0.2))), 0.6) / PI * ATTENUATION * net;
}
