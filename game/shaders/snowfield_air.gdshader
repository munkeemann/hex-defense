shader_type spatial;
render_mode cull_back, diffuse_lambert, depth_draw_always;
// The same snow where the mist takes it: see-through.
#define AIRY
#include "snowfield.gdshaderinc"
