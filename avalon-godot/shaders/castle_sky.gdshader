// The sky behind the dark castle: torn clouds, stars, and the sun with the moon before it. A great ball seen from inside. The camera of the game looks down and never sees it; the films do.
shader_type spatial;
render_mode unshaded, cull_front, fog_disabled, shadows_disabled, depth_draw_never;
#include "common.gdshaderinc"
uniform vec3 sun_way = vec3(0.0, 0.62, -0.78);   // from the castle towards the sun
uniform float hidden = 1.0;                     // how much of the sun the moon covers
varying vec3 d;
void vertex() { d = VERTEX; }
void fragment() {
	vec3 v = normalize(d), s = normalize(sun_way); float up = v.y; float near = max(dot(v, s), 0.0); float ang = acos(clamp(dot(v, s), -1.0, 1.0));
	vec3 col = mix(vec3(0.115, 0.050, 0.085), vec3(0.012, 0.012, 0.035), smoothstep(-0.02, 0.62, up)); col += vec3(0.42, 0.10, 0.07) * exp(-abs(up) * 9.0) * (0.35 + 0.65 * pow(near, 2.0));
	vec2 p = v.xz / (abs(up) + 0.16); vec2 st = vec2(atan(v.x, -v.z) * 95.0 * sqrt(max(1.0 - up * up, 0.05)), asin(up) * 95.0); float star = hash2(floor(st)); star = step(0.975, star) * smoothstep(0.17, 0.02, length(fract(st) - 0.5)) * (0.35 + 0.65 * hash2(floor(st) + 7.0)); col += star * vec3(0.75, 0.8, 1.0) * smoothstep(0.1, 0.5, up);
	vec2 wq = p * 1.5 + vec2(g_time * 0.012, g_time * 0.004); float c = vnoise(wq) * 0.5 + vnoise(wq * 2.1 + 7.0) * 0.27 + vnoise(wq * 4.7 + 3.0) * 0.15 + vnoise(wq * 10.0 + 1.0) * 0.08; float cl = smoothstep(0.40, 0.72, c) * smoothstep(0.0, 0.14, up);
	float edge = smoothstep(0.38, 0.52, c) * (1.0 - smoothstep(0.52, 0.72, c)); vec3 cc = mix(vec3(0.030, 0.022, 0.045), vec3(0.10, 0.045, 0.065), c); cc += vec3(1.25, 0.34, 0.17) * edge * exp(-ang * 3.2); cc += vec3(0.40, 0.07, 0.06) * exp(-ang * 2.4) * 0.5;
	float R = 0.165; float a = atan(v.x - s.x, v.y - s.y); float ray = fbm(vec2(a * 5.0 + 3.0, ang * 3.0)) * 0.7 + fbm(vec2(a * 13.0, 9.0)) * 0.3; float out_ = max(ang - R, 0.0);
	float corona = exp(-out_ * 34.0) * 2.2 + exp(-out_ * (7.0 + 5.0 * ray)) * smoothstep(0.36, 0.72, ray) * 0.85; vec3 fire = mix(vec3(0.95, 0.20, 0.09), vec3(1.0, 0.74, 0.52), exp(-out_ * 45.0));
	col = mix(col, cc, cl * 0.92); col += fire * corona * (1.0 - 0.72 * cl) * step(R, ang);
	float disc = 1.0 - smoothstep(R - 0.003, R, ang); vec2 off = vec2(a, 0.0); float moon = disc; col = mix(col, vec3(0.004, 0.003, 0.008), moon * hidden); col = mix(col, vec3(4.0, 3.2, 2.2), disc * (1.0 - hidden));
	float pearl = exp(-pow((ang - R - 0.002) * 260.0, 2.0)) * exp(-pow((a - 0.85) * 7.0, 2.0)); col += vec3(4.0, 3.0, 2.2) * pearl;      // the last drop of light at the rim
	ALBEDO = col;
}
