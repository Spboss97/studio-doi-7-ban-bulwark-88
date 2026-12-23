// Lays down the depth of a see-through body first, so that only its nearest side is seen.
shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_always, shadows_disabled;
uniform float gone = 0.0;
varying flat float kind;
void vertex() { float slot = floor(UV2.x / 32.0 + 0.01); kind = UV2.x - slot * 32.0; }
void fragment() { if (kind > 11.5 || gone > 0.0) discard; ALBEDO = vec3(0.0); ALPHA = 0.0; }
