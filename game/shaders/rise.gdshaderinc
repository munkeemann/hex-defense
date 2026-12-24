// New land rises out of the mist (grown.gd), and the evening light of a valley that has no fixed middle.
// INSTANCE_CUSTOM.x: 0 = stands clear, up to 0.99 = lies in the mist; on a new piece of land minus its number, or its number plus the mist.
uniform vec4 rise = vec4(0.0, 0.0, 99.0, 0.0);      // the old mouth (x, z), seconds since it began, number of the piece
uniform vec4 veil = vec4(0.0);                       // where the mist gathers first: x, z, how far, how thick
uniform float grown = 0.0;                           // 1 = grown land, 0 = the first valley with its one notch
const float CARVED = 0.70;                           // hexagons that lie deeper in the mist than this are never carved (also in grown.gd)
const float RISE_PACE = 25.0;                        // the wave runs so many units a second (also in grown.gd)
uniform vec4 edge_at = vec4(0.0);                    // where carved land ends and plain columns begin: the eye (x, z), its height, how far (0 = everything is carved)
float rise_num(float x){ return x < 0.0 ? floor(0.5 - x) : floor(x); }
float rise_mist(float x){ return x < 0.0 ? 0.0 : fract(x); }
float rise_roll(vec2 p){ return fract(sin(dot(floor(p * 2.0 + 0.5), vec2(12.9898, 78.233))) * 43758.5453); }
// 0 = not there yet, 1 = in its place. lag: seconds behind the wave, dur: how long it takes
float risen(vec2 cell, float num, float lag, float dur){
	if (num < 0.5 || abs(num - rise.w) > 0.4) return 1.0;
	return clamp((rise.z - length(cell - rise.xy) / RISE_PACE - lag - 0.24 * rise_roll(cell)) / dur, 0.0, 1.0); }
bool far_off(vec2 cell){ return edge_at.w > 0.5 && length(vec3(cell - edge_at.xy, edge_at.z)) > edge_at.w + (rise_roll(cell + 3.7) - 0.5) * 9.0; }          // ragged, hexagon by hexagon: no line is seen
float rise_back(float k, float over){ k -= 1.0; return 1.0 + k * k * ((over + 1.0) * k + over); }          // it comes up a little too far and settles
// mist lies low: what stands tall in thin mist keeps its colour above and loses its foot
float low_mist(float m, float y){ return m * (1.0 - 0.50 * smoothstep(0.5, 6.0, y) * (1.0 - smoothstep(0.62, 0.95, m))); }
float wall_mist(float own, float here, float y){ return mix(own, max(own, here), smoothstep(4.5, -0.5, y)); }          // a wall is as clear as the land it belongs to, only its foot sinks into the mist below
float veiled(vec2 p){ return veil.w * (1.0 - smoothstep(veil.z, veil.z + 7.0, length(p - veil.xy))); }
