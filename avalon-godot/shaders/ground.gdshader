// Layer 1: the land. Vertex colour: r = how much grass, g = trodden path, b = wet.
shader_type spatial;
#include "common.gdshaderinc"
varying vec3 wp;
uniform float grass_on = 1.0;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
vec3 cells(vec2 p) { // nearest pebble: distance, shade, size
	vec2 i = floor(p); vec3 best = vec3(9.0, 0.0, 0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)); float r = hash2(c + 3.7); vec2 o = c + 0.25 + 0.5 * vec2(hash2(c), hash2(c + 19.1)); vec2 q = p - o; q.x *= 0.7 + 0.6 * hash2(c + 5.0); float d = length(q) / (0.10 + 0.26 * r * r); if (d < best.x) best = vec3(d, hash2(c + 8.8), r); }
	return best;
}
float relief(vec2 p, float path) { return fbm(p * 1.3) * 0.5 + fbm(p * 5.0) * 0.18 - path * 0.12 * smoothstep(0.45, 0.6, vnoise(vec2(p.x * 0.8, p.y * 5.0))); }
void fragment() {
	vec2 p = wp.xz; float n = fbm(p * 1.1), fine = fbm(p * 7.0);
	float grass = COLOR.r * grass_on, path = COLOR.g, wet = COLOR.b;
	vec3 earth = mix(srgb(vec3(0.27, 0.20, 0.14)), srgb(vec3(0.42, 0.32, 0.22)), n * 0.75 + fine * 0.35);
	vec3 trod = mix(srgb(vec3(0.43, 0.33, 0.23)), srgb(vec3(0.60, 0.48, 0.34)), n * 0.6 + fine * 0.45);
	vec3 col = mix(earth, trod, smoothstep(0.25, 0.75, path + (n - 0.5) * 0.7));
	vec3 peb = cells(p * 2.6); float stone = (1.0 - smoothstep(0.75, 1.0, peb.x)) * step(0.62, peb.y) * (1.0 - grass * 0.8);
	col = mix(col, mix(srgb(vec3(0.33, 0.33, 0.32)), srgb(vec3(0.60, 0.57, 0.51)), peb.z) * (0.8 + 0.4 * fine), stone);
	col *= 1.0 - 0.35 * (1.0 - smoothstep(1.0, 1.35, peb.x)) * step(0.62, peb.y) * (1.0 - stone) * (1.0 - grass);
	float g = smoothstep(0.42, 0.58, grass + (fbm(p * 2.3) - 0.5) * 0.75 + (fine - 0.5) * 0.25);
	vec3 turf = mix(grass_low(p), grass_top(p), 0.22 + 0.32 * fine); col = mix(col, turf, g);
	float w = smoothstep(0.15, 0.85, wet + (n - 0.5) * 0.25); col *= mix(1.0, 0.50, w);
	float e = 0.06; float h0 = relief(p, path); vec3 nn = normalize(NORMAL);
	vec3 world_n = normalize((INV_VIEW_MATRIX * vec4(nn, 0.0)).xyz + vec3(h0 - relief(p + vec2(e, 0.0), path), 0.0, h0 - relief(p + vec2(0.0, e), path)) / e * 0.16);
	NORMAL = normalize((VIEW_MATRIX * vec4(world_n, 0.0)).xyz);
	ALBEDO = col; ROUGHNESS = mix(0.95, 0.38, w * (1.0 - g * 0.6)); SPECULAR = mix(0.25, 0.5, w);
}
