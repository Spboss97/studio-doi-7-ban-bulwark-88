shader_type spatial;
// How much life is left, above a head. It always faces the eye.
render_mode unshaded, depth_test_disabled, cull_disabled, shadows_disabled;
uniform float share = 1.0; uniform float late = 1.0; uniform vec3 col : source_color = vec3(0.85, 0.16, 0.12); uniform float fade = 1.0;
void vertex() { vec4 e = MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0); e.xy += VERTEX.xy; POSITION = PROJECTION_MATRIX * e; }
void fragment() { float rim = step(UV.x, 0.015) + step(0.985, UV.x) + step(UV.y, 0.16) + step(0.84, UV.y); vec3 c = UV.x < share ? col * (1.15 - 0.5 * UV.y) : UV.x < late ? vec3(0.95, 0.80, 0.55) : vec3(0.05, 0.05, 0.06); ALBEDO = rim > 0.0 ? vec3(0.015) : c; ALPHA = fade * 0.92; }
