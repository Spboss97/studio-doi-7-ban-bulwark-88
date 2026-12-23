// plant.gdshaderinc for tall things: a window opens in them when they stand before the hero.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, depth_prepass_alpha;
#define WINDOW
#include "plant.gdshaderinc"
