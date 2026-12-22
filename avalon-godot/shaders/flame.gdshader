shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
#include "common.gdshaderinc"
uniform float seed = 0.0; uniform float power = 3.2;
void vertex() { vec3 side = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z)); mat4 m = mat4(vec4(side, 0.0), vec4(0.0, 1.0, 0.0, 0.0), vec4(cross(side, vec3(0.0, 1.0, 0.0)), 0.0), MODEL_MATRIX[3]); MODELVIEW_MATRIX = VIEW_MATRIX * m; }
void fragment() {
	vec2 u = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y); float t = TIME * 1.7 + seed;
	u.x += (fbm(vec2(u.x * 1.5 + seed, u.y * 2.0 - t)) - 0.5) * 0.9 * u.y; float body = 1.0 - abs(u.x) / (0.62 * (1.0 - u.y * 0.85) * smoothstep(-0.05, 0.22, u.y) + 0.001);
	float n = fbm(vec2(u.x * 2.6 + seed, u.y * 2.6 - t * 1.6)); float f = smoothstep(0.0, 0.75, body * 0.9 + (n - 0.5) * 1.1 - u.y * 0.35);
	vec3 c = mix(vec3(0.9, 0.13, 0.02), vec3(1.0, 0.52, 0.10), smoothstep(0.1, 0.55, f)); c = mix(c, vec3(1.0, 0.88, 0.5), smoothstep(0.55, 1.0, f));
	ALBEDO = c * power * f; ALPHA = smoothstep(0.0, 0.3, f);
}
