shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// A few small stars that come and go about a thing that lies there. Nothing shines on the ground, nothing stands in the way of the eye.
uniform vec3 c1 : source_color = vec3(1.0, 0.95, 0.8);
uniform float t = 0.0;
uniform float fade = 1.0;
uniform float k = 1.0;
uniform vec3 box = vec3(0.35, 0.5, 0.35);   // half its width, its height, half its depth
uniform float big = 0.055;
varying float lit;
float h(float n) { return fract(sin(n) * 43758.5453); }
void vertex() {
	float s = UV2.x; float turn = t / (1.9 + 0.9 * h(s * 7.1)) + h(s * 3.7); float n = floor(turn); float x = fract(turn);
	vec3 p = vec3((h(s + n * 1.31) * 2.0 - 1.0) * box.x, h(s * 2.3 + n * 2.17) * box.y + 0.06 + 0.05 * x, (h(s * 4.9 + n * 3.73) * 2.0 - 1.0) * box.z);
	lit = smoothstep(0.0, 0.18, x) * (1.0 - smoothstep(0.24, 0.55, x)) * fade * k; vec2 q = (UV - 0.5) * 2.0 * big * (0.55 + 0.45 * lit) * (0.7 + 0.6 * h(s * 9.7));
	vec4 v = MODELVIEW_MATRIX * vec4(p, 1.0); v.xy += q * step(0.004, lit); POSITION = PROJECTION_MATRIX * v;
}
void fragment() {
	vec2 q = abs(UV - 0.5) * 2.0; float ray = max(0.0, 1.0 - length(q)); float star = pow(ray, 2.0) * clamp(0.035 / (q.x * q.y + 0.018), 0.0, 1.0); float heart = smoothstep(0.26, 0.0, length(q));
	ALBEDO = mix(c1, vec3(1.0), heart * 0.8); ALPHA = clamp((star + heart) * lit * 0.85, 0.0, 1.0);
}
