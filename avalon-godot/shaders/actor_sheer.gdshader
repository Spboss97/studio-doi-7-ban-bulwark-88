// The same skin, for bodies one can see through.
shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
#define SHEER
#define BURNS
#include "actor.gdshaderinc"
