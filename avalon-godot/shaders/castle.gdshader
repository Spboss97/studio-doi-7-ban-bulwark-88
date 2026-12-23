// The stuff of the dark castle (scripts/castle.gd). UV: metres along the wall and up. UV2.x: 0 squared blocks, 1 slates, 2 carved stone, 3 gold, 4 window with light behind it, 5 cliff, 6 floor of the court, 7 black iron.
shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
uniform vec2 heart = vec2(0.0, 2.5);   // the middle of the court: the rings of the floor lie round it
uniform float pulse = 0.0;             // 0..1: the inlay of the floor lights up (when the king gathers himself)
varying vec3 wp; varying vec3 wn; varying float stuff; varying float shade;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); stuff = UV2.x; shade = cloud_shade(wp.xz, g_time); }

vec3 bumped(vec3 n, vec3 p, float h) { vec3 px = dFdx(p), py = dFdy(p), r1 = cross(py, n), r2 = cross(n, px); float d = dot(px, r1); vec3 g = sign(d) * (dFdx(h) * r1 + dFdy(h) * r2); return normalize(abs(d) * n - g); }
// blocks in courses: x joint (0 in it, 1 on the stone), y own number, z how near the edge
vec3 courses(vec2 p, float tall, float wide, float joint) {
	float row = floor(p.y / tall); float w = wide * (0.8 + 0.5 * hash2(vec2(row, 3.0))); float x = p.x / w + hash2(vec2(row, 7.0)) * 9.0; vec2 f = vec2(fract(x) * w, fract(p.y / tall) * tall);
	float e = min(min(f.x, w - f.x), min(f.y, tall - f.y)); return vec3(smoothstep(joint * 0.4, joint * 1.5, e), hash2(vec2(floor(x), row)), e); }

void fragment() {
	int s = int(stuff + 0.5); vec3 col = srgb(COLOR.rgb); float rough = 0.85, metal = 0.0, spec = 0.35, h = 0.0; vec3 glow = vec3(0.0);
	float far_ = smoothstep(0.12, 0.45, length(fwidth(UV)));      // so far away that joints would only flicker
	vec2 fw = fwidth(UV);
	if (s == 0) {
		vec3 q = courses(UV, 0.46, 0.95, 0.022); float fine = fbm(UV * 9.0), big = fbm(UV * vec2(0.55, 0.35) + 3.0), run = fbm(vec2(UV.x * 2.6, UV.y * 0.16) + 40.0);
		vec3 st = col * (0.60 + 0.55 * q.y) * (0.72 + 0.55 * fine); st = mix(st, st * vec3(0.80, 0.84, 1.12), step(0.62, fract(q.y * 7.3)));
		st *= 1.0 + 0.5 * smoothstep(0.10, 0.02, q.z) * smoothstep(0.55, 0.75, fine);      // worn edges are lighter
		vec3 b = mix(col * 0.22, st, q.x); col = mix(b, col * 0.80, far_); h = (q.x * 0.030 + fine * 0.018 + q.y * 0.012) * (1.0 - far_);
		col *= 1.0 - 0.62 * smoothstep(0.50, 0.72, run); col *= 0.74 + 0.5 * big; rough = 0.78 + 0.15 * fine - 0.22 * smoothstep(0.50, 0.70, run);
	} else if (s == 1) {
		vec3 q = courses(UV, 0.30, 0.34, 0.012); float lift = fract(UV.y / 0.30), fine = fbm(UV * 6.0); vec3 st = col * (0.55 + 0.75 * q.y) * (0.75 + 0.5 * fine); st *= 0.62 + 0.55 * smoothstep(0.0, 0.35, lift);
		col = mix(mix(col * 0.2, st, q.x), col * 0.75, far_); h = ((1.0 - lift) * 0.05 + q.y * 0.02) * (1.0 - far_); rough = 0.42 + 0.25 * q.y; spec = 0.5;
	} else if (s == 2) {
		float a = fbm(wp.xy * 1.9 + wp.zx * 1.3), b = fbm(wp.xz * 8.0 + wp.y * 6.0); col *= 0.58 + 0.5 * a + 0.35 * b; col *= 1.0 - 0.40 * smoothstep(0.55, 0.75, fbm(vec2((wp.x + wp.z) * 2.2, wp.y * 0.2))); h = b * 0.02; rough = 0.75;
	} else if (s == 3) {
		float a = fbm(wp.xy * 6.0 + wp.z * 5.0); col *= 0.55 + 0.7 * a; metal = 0.9; rough = 0.26 + 0.35 * a; spec = 0.6; glow = col * 0.10;
	} else if (s == 4) {   // small panes in lead; the light behind them breathes
		vec2 g = abs(fract(UV * vec2(3.2, 2.4) + vec2(UV.y * 1.2, UV.x * 1.6)) - 0.5); float lead = mix(smoothstep(0.03, 0.08, min(g.x, g.y)), 0.8, far_); float tone = 0.65 + 0.7 * vnoise(UV * 2.1 + floor(wp.xz)); float breath = 0.88 + 0.12 * sin(g_time * 0.9 + floor(wp.x * 0.5) * 2.1 + floor(wp.y * 0.3));
		glow = col * lead * tone * breath * 3.4; col *= 0.12; rough = 0.2; spec = 0.6;
	} else if (s == 5) {
		float bed = fbm(vec2((wp.x + wp.z) * 0.35, wp.y * 1.7)), fine = fbm(UV * 5.0), crack = fbm(vec2(UV.x * 2.4, UV.y * 0.55) + 20.0), big = fbm(UV * 0.5 + 7.0);
		col *= 0.42 + 0.55 * bed + 0.45 * fine; col *= 1.0 - 0.6 * smoothstep(0.56, 0.68, crack); col *= 0.7 + 0.55 * big; h = fine * 0.09 + bed * 0.12 - 0.10 * smoothstep(0.56, 0.68, crack);
		float wet = smoothstep(-9.0, -14.5, wp.y + fine * 2.0); col *= 1.0 - 0.5 * wet; rough = mix(0.92, 0.28, wet); col = mix(col, vec3(0.42, 0.48, 0.55), smoothstep(0.55, 0.85, wn.y + fine * 0.4 - 0.25) * 0.20 * (1.0 - wet));
	} else if (s == 6) {
		vec2 p = wp.xz - heart; float r = length(p), a = atan(p.y, p.x); float ring = floor(r / 0.86); float n = max(6.0, floor(6.2832 * (ring + 0.5) * 0.86 / 1.15)); float u = (a / 6.2832 + 0.5 + hash2(vec2(ring, 5.0))) * n;
		float round_ = 1.0 - smoothstep(9.55, 9.6, r); vec2 f = vec2(fract(u) * 6.2832 * max(r, 0.4) / n, fract(r / 0.86) * 0.86); float w = 6.2832 * max(r, 0.4) / n; float e = min(min(f.x, w - f.x), min(f.y, 0.86 - f.y)); float id = hash2(vec2(mod(floor(u), n), ring));
		vec3 sq = courses(wp.xz + 50.0, 1.05, 1.30, 0.03); float joint = mix(sq.x, smoothstep(0.012, 0.045, e), round_); id = mix(sq.y, id, round_);
		float fine = fbm(wp.xz * 7.0), big = fbm(wp.xz * 0.6 + 3.0), crack = fbm(wp.xz * 1.6 + 60.0); crack = (1.0 - smoothstep(0.003, 0.014, abs(crack - 0.5))) * smoothstep(0.50, 0.66, fbm(wp.xz * 0.35 + 9.0));
		vec3 st = col * (0.66 + 0.55 * id) * (0.72 + 0.5 * fine) * (0.75 + 0.5 * big); st = mix(st, st * 0.45, step(0.72, id) * round_); col = mix(col * 0.20, st, joint); col *= 1.0 - 0.75 * crack; h = joint * 0.030 + fine * 0.014 - crack * 0.03; rough = 0.42 + 0.35 * fine; spec = 0.5;
		// the sign of the crown: rings and ten points, inlaid in gold
		float line = 0.0; for (int i = 0; i < 3; i++) { float R = i == 0 ? 9.35 : i == 1 ? 8.55 : 3.6; line = max(line, 1.0 - smoothstep(0.045, 0.075, abs(r - R))); }
		float k = abs(fract(a / 6.2832 * 10.0) - 0.5) * 2.0; float tip = mix(3.6, 8.55, pow(k, 1.6)); if (r > 3.6 && r < 8.6) line = max(line, 1.0 - smoothstep(0.03, 0.075, abs(r - tip) * (0.32 + 0.4 * (1.0 - k))));
		line *= smoothstep(0.30, 0.46, fbm(wp.xz * 2.2 + 31.0)); vec3 gold = srgb(vec3(0.70, 0.52, 0.22)) * (0.6 + 0.7 * fine); col = mix(col, gold, line); metal = 0.85 * line; rough = mix(rough, 0.32, line); glow = line * mix(gold * 0.10, vec3(3.4, 0.25, 0.12), pulse);
	} else { float a = fbm(wp.xy * 5.0 + wp.z * 4.0); col *= 0.6 + 0.6 * a; metal = 0.65; rough = 0.34 + 0.3 * a; spec = 0.5; h = a * 0.015; }
	if (g_wet > 0.0) { float k = g_wet * (0.4 + 0.6 * smoothstep(-0.2, 0.7, wn.y)); col *= 1.0 - 0.28 * k; rough = mix(rough, 0.24, k * 0.75); }
	NORMAL = bumped(NORMAL, VERTEX, h); ALBEDO = col * shade; ROUGHNESS = rough; METALLIC = metal; SPECULAR = spec; EMISSION = glow;
}
