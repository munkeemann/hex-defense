shader_type spatial;
render_mode cull_back, depth_draw_always;
// The same columns where they lie deep in the mist: see-through.
#define AIRY
#include "far.gdshaderinc"
