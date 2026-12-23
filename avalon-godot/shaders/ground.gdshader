// Layer 1: the land. Vertex colour: r = how much grass, g = trodden path, b = wet.
shader_type spatial;
#include "common.gdshaderinc"
varying vec3 wp;
uniform float grass_on = 1.0;
uniform vec3 earth1 = vec3(0.22, 0.18, 0.14); uniform vec3 earth2 = vec3(0.37, 0.30, 0.22); uniform vec3 trod1 = vec3(0.36, 0.29, 0.22); uniform vec3 trod2 = vec3(0.53, 0.44, 0.33); uniform vec3 rock1 = vec3(0.30, 0.28, 0.26); uniform vec3 rock2 = vec3(0.50, 0.46, 0.40);
uniform float paved = 0.0;   // flagstones on the roads
uniform float strata = 0.0;  // the rock of the cliffs lies in beds with joints
uniform float cinder = 0.0;  // cracks with fire under them
varying float steep;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; steep = 1.0 - NORMAL.y; }
vec4 slabs(vec2 p) { // flagstones in uneven courses: shade, joint, own number, lift
	p *= 1.65; p += (vec2(vnoise(p * 1.7), vnoise(p * 1.7 + 9.0)) - 0.5) * 0.20; float row = floor(p.y); float wide = 1.0 + 0.7 * hash2(vec2(row, 3.0)); float x = p.x / wide + hash2(vec2(row, 7.0)) * 5.0; vec2 f = vec2(fract(x) * wide, fract(p.y)); float n = hash2(vec2(floor(x), row));
	float e = min(min(f.x, wide - f.x), min(f.y, 1.0 - f.y)); return vec4(0.72 + 0.5 * n, smoothstep(0.02, 0.085, e), n, e); }
vec3 cells(vec2 p) { // nearest pebble: distance, shade, size
	vec2 i = floor(p); vec3 best = vec3(9.0, 0.0, 0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)); float r = hash2(c + 3.7); vec2 o = c + 0.25 + 0.5 * vec2(hash2(c), hash2(c + 19.1)); vec2 q = p - o; q.x *= 0.7 + 0.6 * hash2(c + 5.0); float d = length(q) / (0.10 + 0.26 * r * r); if (d < best.x) best = vec3(d, hash2(c + 8.8), r); }
	return best;
}
float relief(vec2 p, float path) { return fbm(p * 1.3) * 0.5 + fbm(p * 5.0) * 0.18 - path * 0.12 * smoothstep(0.45, 0.6, vnoise(vec2(p.x * 0.8, p.y * 5.0))); }
void fragment() {
	vec2 p = wp.xz; float n = fbm(p * 1.1), fine = fbm(p * 7.0);
	float grass = COLOR.r * grass_on, path = COLOR.g, wet = COLOR.b;
	vec3 earth = mix(srgb(earth1), srgb(earth2), n * 0.75 + fine * 0.35);
	vec3 trod = mix(srgb(trod1), srgb(trod2), n * 0.6 + fine * 0.45);
	vec3 col = mix(earth, trod, smoothstep(0.25, 0.75, path + (n - 0.5) * 0.7));
	vec2 pq = p * 4.2 + (vec2(vnoise(p * 9.0), vnoise(p * 9.0 + 31.0)) - 0.5) * 0.42; float lie = smoothstep(0.42, 0.62, fbm(p * 0.7 + 11.0)); vec3 peb = lie > 0.0 && grass < 1.0 ? cells(pq) : vec3(9.0, 0.0, 0.0); float has = step(0.80, peb.y) * lie; float stone = (1.0 - smoothstep(0.72, 1.0, peb.x)) * has * (1.0 - grass * 0.8);
	col = mix(col, mix(srgb(rock1), srgb(rock2), fract(peb.y * 37.0)) * (0.75 + 0.5 * fine), stone);
	col *= 1.0 - 0.35 * (1.0 - smoothstep(1.0, 1.35, peb.x)) * has * (1.0 - stone) * (1.0 - grass);
	float slab = 0.0;
	if (paved > 0.0) { vec4 q = slabs(p); slab = paved * smoothstep(0.42, 0.62, path + (fbm(p * 1.9 + 60.0) - 0.5) * 0.55) * step(0.10, q.z + (path - 0.6)); vec3 sc = mix(srgb(trod1), srgb(trod2), q.z) * (0.72 + 0.5 * fine) * q.x; col = mix(col, mix(srgb(earth1) * 0.8, sc, q.y), slab); }
	float g = smoothstep(0.42, 0.58, grass + (fbm(p * 2.3) - 0.5) * 0.75 + (fine - 0.5) * 0.25);
	vec3 turf = mix(grass_low(p), grass_top(p), 0.10 + 0.26 * fine); col = mix(col, turf, g);
	float cliffy = smoothstep(0.20, 0.42, steep + (fine - 0.5) * 0.10);
	vec2 cq = vec2(wp.x * 0.9 + wp.z * 0.7, wp.y); float bed = fbm(vec2(cq.x * 0.55, cq.y * 3.2)), crack = fbm(vec2(cq.x * 3.0, cq.y * 0.9) + 20.0); vec4 ledge = slabs(vec2(cq.x * 0.46 + bed * 0.5, wp.y * 0.95 + cq.x * 0.10 + (fbm(cq * 0.6) - 0.5) * 0.9));   // looked up outside the branch, or the picture would not know how fine to be
	if (cliffy > 0.0) { vec3 rc = mix(srgb(rock1), srgb(rock2), smoothstep(0.25, 0.8, bed * 0.75 + fine * 0.4)); rc *= 1.0 - 0.5 * smoothstep(0.58, 0.70, crack); rc *= 0.7 + 0.35 * smoothstep(0.0, 1.6, wp.y);
		if (strata > 0.0) { vec3 sc = mix(srgb(rock1), srgb(rock2), clamp(0.15 + ledge.z * 0.55 + fine * 0.5, 0.0, 1.0)) * mix(0.42, 1.0, ledge.y) * (0.85 + 0.3 * fine); sc *= 1.0 - 0.35 * smoothstep(0.35, 0.05, wp.y); rc = mix(rc, sc, strata); }
		col = mix(col, rc, cliffy); g *= 1.0 - cliffy; }
	float white = 0.0; vec3 mirror = vec3(0.0); if (g_snow > 0.0) { float s = g_snow * smoothstep(0.30, 0.55, 0.92 - steep * 1.6 - path * 0.62 + (n - 0.5) * 0.7 - (1.0 - g_snow) * 0.35); white = s; vec3 sc = mix(vec3(0.52, 0.63, 0.77), vec3(0.76, 0.81, 0.88), smoothstep(0.3, 0.7, fbm(p * 0.9 + 3.0))) * (0.92 + 0.12 * fine); col = mix(col, sc, s); }
	float w = smoothstep(0.15, 0.85, wet + (n - 0.5) * 0.25); col *= mix(1.0, 0.50, w);
	float e = 0.06; float h0 = relief(p, path); vec3 nn = normalize(NORMAL);
	vec3 world_n = normalize((INV_VIEW_MATRIX * vec4(nn, 0.0)).xyz + vec3(h0 - relief(p + vec2(e, 0.0), path), 0.0, h0 - relief(p + vec2(0.0, e), path)) / e * 0.16);
	float pool = 0.0; if (g_wet > 0.0) { // rain darkens the ground and stands in its hollows
		pool = smoothstep(0.60, 0.655, fbm(p * 0.62 + 17.0) + path * 0.07 - g * 0.30 - (1.0 - g_wet) * 0.20) * (1.0 - smoothstep(0.01, 0.06, steep)) * (1.0 - white) * (1.0 - w) * (1.0 - 0.5 * slab); col *= mix(1.0, 0.70, g_wet * (1.0 - g * 0.5) * (1.0 - white)); col = mix(col, col * 0.34, pool);
		vec2 dr = g_rain > 0.01 ? drops_slope(p, g_time) * 1.4 : vec2(0.0); world_n = normalize(mix(world_n, vec3(dr.x, 1.0, dr.y), pool)); mirror = srgb(g_sky) * pool * (0.14 + 0.42 * smoothstep(0.34, 0.70, fbm(p * 0.42 + vec2(g_time * 0.03, 0.0) + dr * 0.25))) * (1.0 + (dr.x + dr.y) * 0.35); }
	NORMAL = normalize((VIEW_MATRIX * vec4(world_n, 0.0)).xyz);
	if (cinder > 0.0) { float cr = abs(fbm(p * 0.75 + 30.0) - 0.5), patch_ = smoothstep(0.52, 0.66, fbm(p * 0.21 + 80.0) + 0.22 * cinder - 0.075); float hot = (1.0 - smoothstep(0.004, 0.020, cr)) * patch_ * (1.0 - g) * (1.0 - slab) * (1.0 - 0.8 * smoothstep(0.2, 0.7, path)) * (0.55 + 0.45 * sin(g_time * 0.9 + p.x * 0.7 + p.y)); EMISSION = (vec3(1.0, 0.20, 0.03) * hot + vec3(1.0, 0.6, 0.2) * hot * hot * 0.6) * (0.35 + 0.65 * cinder) * 2.4; col *= 1.0 - 0.55 * (1.0 - smoothstep(0.01, 0.05, cr)) * patch_; }
	EMISSION += max(mirror, vec3(0.0));
	if (g_aurora > 0.01) EMISSION += (col * 0.8 + 0.03) * aurora_at(p, g_time) * 0.55;
	ALBEDO = col * cloud_shade(p, g_time); ROUGHNESS = mix(mix(mix(0.95, 0.62, w * (1.0 - g * 0.6)), 0.55, g_wet * (1.0 - g) * (1.0 - white)), 0.07, pool); SPECULAR = mix(mix(0.25, 0.32, w), 0.5, max(pool, g_wet * slab * 0.8));
}
