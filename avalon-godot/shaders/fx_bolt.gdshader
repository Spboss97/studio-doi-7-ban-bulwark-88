shader_type spatial;
// A thread between two places: lightning, a ray, a chain of souls, a strand of web; or the streak a weapon leaves (road = 1: its last places are in pa and pb).
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, shadows_disabled;
#include "fx.gdshaderinc"
uniform int what = 0;                            // 0 lightning, 1 ray, 2 pulses that flow back, 3 strand, 4 streak of a weapon
uniform vec3 end_a = vec3(0.0); uniform vec3 end_b = vec3(0.0, 1.0, 0.0);      // (names of uniforms must not be those of locals in the included file)
uniform float wide = 0.12;
uniform float jag = 0.35;
uniform vec3 pa[24]; uniform vec3 pb[24]; uniform float count = 0.0;

vec3 road(float u, float s) {      // the way of the thread
	vec3 d = end_b - end_a; float l = length(d); vec3 n = d / max(l, 0.001); vec3 x = normalize(cross(n, abs(n.y) < 0.9 ? vec3(0, 1, 0) : vec3(1, 0, 0))), y = cross(n, x); float env = max(sin(3.14159 * clamp(u, 0.0, 1.0)), 0.0); vec3 q = end_a + d * u;
	if (what == 0) q += (x * ((vnoise(vec2(u * l * 1.5, s * 7.3)) - 0.5) + 0.35 * (vnoise(vec2(u * l * 5.0, s * 3.1)) - 0.5)) + y * ((vnoise(vec2(u * l * 1.5 + 50.0, s * 5.7)) - 0.5) + 0.35 * (vnoise(vec2(u * l * 5.0 + 9.0, s * 2.3)) - 0.5))) * 2.0 * jag * pow(env + 0.0001, 0.4);
	else if (what == 3) q.y -= env * jag;
	else if (what == 2) q += (x * sin(u * 9.0 - t * 6.0 + seed) + y * cos(u * 7.0 - t * 5.0)) * jag * env * 0.5;
	return q;
}

vec3 smooth4(vec3 a0, vec3 a1, vec3 a2, vec3 a3, float g) { return 0.5 * (2.0 * a1 + (a2 - a0) * g + (2.0 * a0 - 5.0 * a1 + 4.0 * a2 - a3) * g * g + (3.0 * a1 - a0 - 3.0 * a2 + a3) * g * g * g); }

void vertex() {
	float u = UV.x, v = UV.y * 2.0 - 1.0;
	if (what == 4) { float n = max(count - 1.0, 0.0); float f = u * n; int i = int(min(floor(f), 22.0)); float g = f - float(i); int j = min(i + 1, int(n)); int h = max(i - 1, 0), l = min(j + 1, int(n)); vec3 tip = smooth4(pa[h], pa[i], pa[j], pa[l], g), low = smooth4(pb[h], pb[i], pb[j], pb[l], g); VERTEX = mix(low, tip, UV.y); }
	else { float s = floor(t * 22.0) + seed; vec3 q = road(u, s); vec3 way = road(u + 0.012, s) - road(u - 0.012, s); vec3 side = normalize(cross(way, CAMERA_POSITION_WORLD - q) + 1e-6); VERTEX = q + side * v * wide * (what == 0 ? 0.6 + 0.8 * vnoise(vec2(u * 9.0, t * 30.0)) : 1.0); }
}

void fragment() {
	float v = abs(UV.y * 2.0 - 1.0), u = UV.x; vec3 glow = vec3(0.0); float cover = 0.0; vec3 ink = c2;
	if (what == 0) { float on = step(0.12, hash2(vec2(floor(t * 26.0), seed))); glow = (vec3(1.0) * pow(sat(1.0 - v * 3.2), 1.5) * 3.0 + c1 * pow(sat(1.0 - v), 2.0) * 1.5) * (0.35 + 0.65 * on) * smoothstep(0.0, 0.02, u); }
	else if (what == 1) { float tip = sat((min(k * 7.0, 1.0) - u) / 0.22); v = min(v / max(sqrt(tip), 0.02), 1.0); float n = fbm(vec2(u * 14.0 - t * 9.0, v * 2.0 + seed)); glow = vec3(1.0) * pow(sat(1.0 - v * 2.4), 2.0) * 2.2 + mix(c2, c1, n) * pow(sat(1.0 - v), 1.6) * (0.6 + 1.6 * n); glow *= smoothstep(0.0, 0.05, u) * smoothstep(0.0, 0.25, tip); }
	else if (what == 2) { float w = fract(u * 5.0 + t * 2.4); float bead = pow(sin(3.14159 * w), 3.0); glow = c1 * (pow(sat(1.0 - v), 2.0) * 0.5 + bead * pow(sat(1.0 - v * 1.3), 1.5) * 2.2) * step(1.0 - u, sat(k * 4.0)); }
	else if (what == 3) { float l = 1.0 - smoothstep(0.20, 0.5, v); cover = l * 0.85 * step(u, sat(k * 5.0)); glow = c1 * cover * 0.35; ink = c1 * 0.7; }
	else { float n = fbm(vec2(u * 6.0, UV.y * 7.0 + seed)); float w = UV.y; float old = u * u; float edge = smoothstep(0.62, 0.99, w); glow = (mix(c2, c1, w) * smoothstep(0.0, 1.0, w + (n - 0.5) * 0.6) * 0.8 + c1 * edge * 0.9 + vec3(1.0) * pow(edge, 4.0) * 0.8) * old; cover = old * w * 0.14; }
	ALBEDO = (ink * cover + glow * power) * fade; ALPHA = sat(cover * fade); if (ALPHA < 0.002 && dot(ALBEDO, vec3(1.0)) < 0.003) discard;
}
