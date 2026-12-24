shader_type spatial;
render_mode cull_back;
// The road of a small block as one pale band (LandBlock.strip). UV.x = 0 where it joins the valley, 1 at the enemy's gate; drawn = how much of it lies there already.
uniform vec3 pale : source_color; uniform float drawn = 1.0;
void fragment(){ if (UV.x > drawn) discard; ALBEDO = pale; ROUGHNESS = 1.0; SPECULAR = 0.0; }
