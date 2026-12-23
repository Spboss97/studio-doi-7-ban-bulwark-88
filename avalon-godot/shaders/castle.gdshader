// The stuff of the dark castle (scripts/castle.gd). UV: metres along the wall and up. UV2.x: 0 squared blocks, 1 slates, 2 carved stone, 3 gold, 4 window with light behind it, 5 cliff, 6 floor of the court, 7 black iron, 8 one dressed stone, 9 a moulding (joints along UV.x), 10 the hall behind the gate, 11 the rose window (UV from its middle), 12 embers, eyes and burning stones.
shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
uniform vec2 heart = vec2(0.0, 2.5);   // the middle of the court: the rings of the floor lie round it
uniform float pulse = 0.0;             // 0..1: the inlay of the floor lights up (when the king gathers himself)
varying vec3 wp; varying vec3 wn; varying float stuff; varying float shade;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); stuff = UV2.x; shade = cloud_shade(wp.xz, g_time); }

vec3 bumped(vec3 n, vec3 p, float h) { vec3 px = dFdx(p), py = dFdy(p), r1 = cross(py, n), r2 = cross(n, px); float d = dot(px, r1); vec3 g = sign(d) * (dFdx(h) * r1 + dFdy(h) * r2); return normalize(abs(d) * n - g); }
// The stone's own frame: which way UV.x and UV.y run on the screen's surface. Slopes given in metres per metre stay sharp however near the eye comes.
vec3 sloped(vec3 n, vec3 p, vec2 uv, vec2 slope) {
	vec3 a = dFdx(p), b = dFdy(p); vec2 u = dFdx(uv), w = dFdy(uv); vec3 bp = cross(b, n), ap = cross(n, a); vec3 t = bp * u.x + ap * w.x, q = bp * u.y + ap * w.y;
	float k = inversesqrt(max(max(dot(t, t), dot(q, q)), 1e-20)) * sign(dot(cross(a, b), n)); return normalize(n - t * k * slope.x - q * k * slope.y); }
// Grain of cut stone: x height, yz slope. Pits, and the strokes of the chisel along dir.
vec3 grain(vec2 p, float dir) {
	mat2 m = mat2(vec2(cos(dir), sin(dir)), vec2(-sin(dir), cos(dir))); vec2 q = m * p; float e = 0.012; vec2 k = vec2(34.0, 5.0);
	float a = fbm(p * 13.0), ax = fbm((p + vec2(e, 0.0)) * 13.0), ay = fbm((p + vec2(0.0, e)) * 13.0); float c = fbm(q * k + 9.0), cx = fbm((q + vec2(e, 0.0)) * k + 9.0);
	vec2 s = vec2(ax - a, ay - a) / e * 0.016 + (vec2(cx - c, 0.0) * m) / e * 0.007; return vec3(a * 0.65 + c * 0.35, clamp(s, vec2(-0.8), vec2(0.8))); }
float edge_slope(float d, float joint, float wide) { return 0.95 * (1.0 - smoothstep(joint + wide * 0.35, joint + wide, d)); }
// Squared stones in courses, no two alike: x joint (0 in it, 1 on the stone), y own number, z how near the edge; slope: broken edges and how each stone leans.
vec3 ashlar(vec2 p, float tall, float wide, float joint, out vec2 slope) {
	float row = floor(p.y / tall); float w = wide * (0.72 + 0.62 * hash2(vec2(row, 3.0))); float x = p.x / w + hash2(vec2(row, 7.0)) * 9.0; float cx = floor(x), id = hash2(vec2(cx, row)); vec2 f = vec2(fract(x) * w, fract(p.y / tall) * tall); float h = tall;
	if (id > 0.80) { float cut = tall * 0.5; float up = step(cut, f.y); f.y -= up * cut; h = cut; id = hash2(vec2(cx + 31.0, row + up * 57.0)); } else if (id < 0.16) { float cut = w * (0.35 + id * 2.0); float r_ = step(cut, f.x); f.x -= r_ * cut; w = mix(cut, w - cut, r_); id = hash2(vec2(cx + 77.0, row + r_ * 13.0)); }
	float wob = (fbm(p * 7.0) - 0.5) * 0.030; float chip = 0.060 * smoothstep(0.60, 0.78, fbm(p * 5.0 + id * 40.0)); vec4 d = vec4(f.x, w - f.x, f.y, h - f.y) + wob - chip; float e = min(min(d.x, d.y), min(d.z, d.w));
	slope = vec2(edge_slope(d.x, joint, 0.05) - edge_slope(d.y, joint, 0.05), edge_slope(d.z, joint, 0.05) - edge_slope(d.w, joint, 0.05)) + (vec2(hash2(vec2(id * 91.0, 1.0)), hash2(vec2(id * 57.0, 2.0))) - 0.5) * 0.20;
	return vec3(smoothstep(joint * 0.55, joint * 1.05, e), id, e); }
vec3 old_stone(vec3 col, float id, float fine, vec2 p, vec3 wp_) {      // the colour of one stone: own depth, cold or rusty, dark where water ran
	vec3 st = col * (0.52 + 0.72 * id) * (0.62 + 0.75 * fine); float k = fract(id * 7.3); st *= k > 0.72 ? vec3(0.78, 0.86, 1.14) : k < 0.20 ? vec3(1.14, 0.95, 0.80) : vec3(1.0); return st; }

// blocks in courses: x joint (0 in it, 1 on the stone), y own number, z how near the edge
vec3 courses(vec2 p, float tall, float wide, float joint) {
	float row = floor(p.y / tall); float w = wide * (0.8 + 0.5 * hash2(vec2(row, 3.0))); float x = p.x / w + hash2(vec2(row, 7.0)) * 9.0; vec2 f = vec2(fract(x) * w, fract(p.y / tall) * tall);
	float e = min(min(f.x, w - f.x), min(f.y, tall - f.y)); return vec3(smoothstep(joint * 0.4, joint * 1.5, e), hash2(vec2(floor(x), row)), e); }

void fragment() {
	int s = int(stuff + 0.5); vec3 col = srgb(COLOR.rgb); float rough = 0.85, metal = 0.0, spec = 0.35, h = 0.0; vec3 glow = vec3(0.0); vec2 wslope = vec2(0.0); float shade_id = COLOR.r * 3.1 + COLOR.g * 7.7 + COLOR.b * 5.3;
	float far_ = smoothstep(0.12, 0.45, length(fwidth(UV)));      // so far away that joints would only flicker
	vec2 fw = fwidth(UV);
	vec2 slope = vec2(0.0); float near = 1.0 - far_;
	if (s == 0) {
		vec3 q = ashlar(UV, 0.46, 0.95, 0.016, slope); vec3 g = grain(UV, 0.5 + q.y * 1.8); float big = fbm(UV * vec2(0.55, 0.35) + 3.0), run = fbm(vec2(UV.x * 2.6, UV.y * 0.16) + 40.0);
		vec3 st = old_stone(col, q.y, g.x, UV, wp); st *= 1.0 + 0.75 * smoothstep(0.075, 0.025, q.z) * smoothstep(0.42, 0.66, g.x);      // worn edges are lighter
		st *= mix(0.62, 1.0, smoothstep(0.0, 0.11, q.z)); col = mix(mix(col * 0.10, st, q.x), col * 0.72, far_);      // it is dark deep between them
		slope = (slope * q.x + g.yz * q.x) * near; float wet = smoothstep(0.50, 0.70, run); col *= 1.0 - 0.66 * wet; col *= 0.66 + 0.62 * big; rough = 0.86 - 0.34 * wet - 0.10 * q.y;
		float moss = smoothstep(0.52, 0.70, fbm(UV * 1.3 + 17.0) + 0.16 * smoothstep(5.0, 0.0, wp.y) - 0.10 * q.x); col = mix(col, srgb(vec3(0.17, 0.20, 0.13)) * (0.5 + g.x), moss * 0.55 * near);
	} else if (s == 8 || s == 9) {
		float id = fract(shade_id * 13.7), joint = 1.0; if (s == 9) { float x = UV.x / 0.62; id = hash2(vec2(floor(x), 5.0)); float d = min(fract(x), 1.0 - fract(x)) * 0.62; joint = smoothstep(0.006, 0.014, d); slope.x = (fract(x) < 0.5 ? 1.0 : -1.0) * edge_slope(d, 0.008, 0.03); }
		vec3 g = grain(UV + id * 7.0, 0.6 + id * 1.6); float run = fbm(vec2((wp.x + wp.z) * 2.4, wp.y * 0.18) + 11.0); col = mix(old_stone(col, 0.25 + 0.6 * id, g.x, UV, wp), col * 0.70, far_ * 0.7); col = mix(col * 0.12, col, mix(joint, 1.0, far_));
		col *= 1.0 - 0.55 * smoothstep(0.50, 0.70, run); col *= 1.0 + 0.35 * smoothstep(0.60, 0.75, g.x); slope = (slope + g.yz) * near; rough = 0.80;
	} else if (s == 1) {
		vec3 q = courses(UV, 0.30, 0.34, 0.012); float lift = fract(UV.y / 0.30), fine = fbm(UV * 6.0); vec3 st = col * (0.45 + 0.95 * q.y) * (0.65 + 0.7 * fine); st *= 0.35 + 0.80 * smoothstep(0.0, 0.40, lift); st *= 1.0 + 0.9 * smoothstep(0.10, 0.03, lift) * smoothstep(0.02, 0.04, lift);
		col = mix(mix(col * 0.12, st, q.x), col * 0.70, far_); slope = vec2((hash2(vec2(q.y * 77.0, 3.0)) - 0.5) * 0.30, -0.22 + 0.9 * smoothstep(0.10, 0.02, lift)) * near; rough = 0.38 + 0.30 * q.y; spec = 0.5; col *= 0.7 + 0.6 * fbm(UV * 0.5 + 5.0);
	} else if (s == 2) {
		vec3 g = grain(UV, 0.3); float a = fbm(wp.xy * 1.9 + wp.zx * 1.3), run = fbm(vec2((wp.x + wp.z) * 2.6, wp.y * 0.22) + 5.0); col *= 0.40 + 0.50 * a + 0.55 * g.x; col *= 1.0 - 0.62 * smoothstep(0.48, 0.70, run); col *= mix(0.55, 1.12, smoothstep(-0.75, 0.35, wn.y)); slope = g.yz * 0.9 * near; rough = 0.80;
	} else if (s == 3) {
		float a = fbm(wp.xy * 6.0 + wp.z * 5.0); col *= 0.55 + 0.7 * a; metal = 0.9; rough = 0.26 + 0.35 * a; spec = 0.6; glow = col * 0.10;
	} else if (s == 4) {   // small panes in lead, each of its own glass; candles stand low behind them and breathe
		vec2 q = vec2(UV.x + UV.y * 0.62, UV.x - UV.y * 0.62) / 0.23, c = floor(q), f = fract(q); float d = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)) * 0.19; float id = hash2(c + floor(COLOR.a * 57.0)), id2 = hash2(c.yx + 9.0 + floor(COLOR.a * 31.0));
		float lead = mix(smoothstep(0.010, 0.017, d), 0.72, far_); vec3 pane = id < 0.52 ? col : id < 0.78 ? col * vec3(0.70, 0.13, 0.08) : id < 0.84 ? srgb(vec3(0.26, 0.10, 0.34)) : id < 0.90 ? col * vec3(1.0, 1.6, 1.0) : vec3(0.012);
		float bubble = fbm(UV * 11.0 + id * 9.0), breath = 0.86 + 0.14 * sin(g_time * 0.9 + COLOR.a * 40.0); float low = 0.62 + 0.9 * fbm(UV * vec2(0.9, 0.45) + COLOR.a * 23.0); pane = mix(pane * (0.35 + 1.15 * id2) * (0.55 + 0.9 * bubble), col * 0.62, far_);
		glow = pane * lead * low * breath * 1.75; col = mix(vec3(0.012), pane * 0.12, lead); slope = (vec2(id, id2) - 0.5) * 0.35 * near; rough = mix(0.55, 0.12, lead); spec = 0.7;
	} else if (s == 12) { float f = max(dot(normalize(NORMAL), normalize(VIEW)), 0.0); glow = col * (0.7 + 2.3 * f * f) * (0.75 + 0.6 * fbm(UV * 7.0 + g_time * 0.05)) * (0.9 + 0.1 * sin(g_time * 1.3 + wp.x)); col *= 0.2; rough = 0.12; spec = 0.8;
	} else if (s == 11) {   // the rose: rays and rings of glass round the black sun
		float r = length(UV), a = atan(UV.x, UV.y) / 6.2832 + 0.5; float ring = r < 1.52 ? floor((r - 0.74) / 0.26) : 3.0 + floor((r - 1.52) / 0.23); float n = r < 1.52 ? 20.0 : 40.0; float x = a * n; float id = hash2(vec2(floor(x), ring)), id2 = hash2(vec2(ring, floor(x) + 3.0));
		float w = 6.2832 * r / n; float d = min(min(fract(x), 1.0 - fract(x)) * w, (r < 1.52 ? min(fract((r - 0.74) / 0.26), 1.0 - fract((r - 0.74) / 0.26)) * 0.26 : min(fract((r - 1.52) / 0.23), 1.0 - fract((r - 1.52) / 0.23)) * 0.23)); float lead = mix(smoothstep(0.009, 0.016, d), 0.75, far_);
		vec3 hot = srgb(vec3(1.0, 0.56, 0.16)), red = srgb(vec3(0.86, 0.10, 0.06)), night = srgb(vec3(0.22, 0.05, 0.24)); vec3 pane = r < 1.52 ? mix(hot, red, step(0.55, id)) : id < 0.50 ? red : id < 0.70 ? hot : id < 0.92 ? night : vec3(0.015); pane *= (0.4 + 1.0 * id2) * (0.6 + 0.8 * fbm(UV * 11.0));
		glow = pane * lead * (1.7 - 0.35 * r) * (0.88 + 0.12 * sin(g_time * 0.7)) * 2.1; col = mix(vec3(0.012), pane * 0.12, lead); slope = (vec2(id, id2) - 0.5) * 0.3 * near; rough = 0.15; spec = 0.7;
	} else if (s == 10) {   // the hall behind the grating: arch after arch into the depth, a red fire at the far end. It is painted, but moves with the eye as depth does
		vec3 look = normalize((inverse(MODEL_MATRIX) * vec4(wp - CAMERA_POSITION_WORLD, 0.0)).xyz); vec2 lean = look.xy / max(-look.z, 0.25); vec3 c = vec3(0.0); float open = 1.0; vec2 p = UV; float hot = 0.0;
		for (int i = 1; i <= 5; i++) { float dz = float(i) * 2.6; vec2 q = UV + lean * dz; float wall = 0.0; float w = 1.75, up = 3.6; vec2 e = vec2(abs(q.x), q.y - up); float inside = q.y < up ? w - e.x : w * 1.9 - length(vec2(e.x + w * 0.9, e.y)); float lit = float(i) / 5.0; float rib = smoothstep(0.0, 0.05, inside);
			float edge = smoothstep(0.34, 0.0, abs(inside + 0.10)); float ground = step(q.y, 0.0); vec3 stone = srgb(vec3(0.20, 0.055, 0.045)) * (0.25 + 1.6 * lit * lit) * (0.6 + 0.8 * fbm(q * 3.0)) + vec3(0.9, 0.12, 0.03) * edge * lit * lit * 0.55; vec3 floor_ = vec3(0.75, 0.09, 0.03) * lit * lit * (0.35 + 0.9 * fbm(vec2(q.x * 1.2, q.y * 5.0 + dz)));
			c += open * (1.0 - rib) * (ground > 0.5 ? floor_ : stone); if (ground > 0.5) c += open * rib * floor_; open *= rib * (1.0 - ground); hot = q.y; p = q; }
		c += open * mix(vec3(1.7, 0.30, 0.06), vec3(0.34, 0.02, 0.015), smoothstep(0.2, 2.6, length(p - vec2(0.0, 0.9)))) * (0.8 + 0.3 * vnoise(vec2(p.x * 1.5, p.y * 1.2 - g_time * 0.8))); glow = c * 1.15; col = vec3(0.0); rough = 1.0; spec = 0.0;
	} else if (s == 5) {
		float bed = fbm(vec2((wp.x + wp.z) * 0.35, wp.y * 1.7)), fine = fbm(UV * 5.0), crack = fbm(vec2(UV.x * 2.4, UV.y * 0.55) + 20.0), big = fbm(UV * 0.5 + 7.0);
		col *= 0.42 + 0.55 * bed + 0.45 * fine; col *= 1.0 - 0.6 * smoothstep(0.56, 0.68, crack); col *= 0.7 + 0.55 * big; h = fine * 0.09 + bed * 0.12 - 0.10 * smoothstep(0.56, 0.68, crack);
		float wet = smoothstep(-9.0, -14.5, wp.y + fine * 2.0); col *= 1.0 - 0.5 * wet; rough = mix(0.92, 0.28, wet); col = mix(col, vec3(0.42, 0.48, 0.55), smoothstep(0.55, 0.85, wn.y + fine * 0.4 - 0.25) * 0.20 * (1.0 - wet));
	} else if (s == 6) {
		vec2 p = wp.xz - heart; float r = length(p), a = atan(p.y, p.x); float ring = floor(r / 0.86); float n = max(6.0, floor(6.2832 * (ring + 0.5) * 0.86 / 1.15)); float u = (a / 6.2832 + 0.5 + hash2(vec2(ring, 5.0))) * n;
		float round_ = 1.0 - smoothstep(9.55, 9.6, r); vec2 f = vec2(fract(u) * 6.2832 * max(r, 0.4) / n, fract(r / 0.86) * 0.86); float w = 6.2832 * max(r, 0.4) / n; float e = min(min(f.x, w - f.x), min(f.y, 0.86 - f.y)); float id = hash2(vec2(mod(floor(u), n), ring));
		vec2 sl; vec3 sq = ashlar(wp.xz + 50.0, 1.05, 1.30, 0.020, sl); float joint = mix(sq.x, smoothstep(0.010, 0.022, e), round_); vec2 out_ = p / max(r, 0.01), side_ = vec2(-out_.y, out_.x); vec2 rs = side_ * (edge_slope(f.x, 0.014, 0.05) - edge_slope(w - f.x, 0.014, 0.05)) + out_ * (edge_slope(f.y, 0.014, 0.05) - edge_slope(0.86 - f.y, 0.014, 0.05)); vec3 gr = grain(wp.xz, 0.4 + sq.y * 2.0); id = mix(sq.y, id, round_);
		float fine = fbm(wp.xz * 7.0), big = fbm(wp.xz * 0.6 + 3.0), crack = fbm(wp.xz * 1.6 + 60.0); crack = (1.0 - smoothstep(0.003, 0.014, abs(crack - 0.5))) * smoothstep(0.50, 0.66, fbm(wp.xz * 0.35 + 9.0));
		vec3 st = col * (0.66 + 0.55 * id) * (0.72 + 0.5 * fine) * (0.75 + 0.5 * big); st = mix(st, st * 0.45, step(0.72, id) * round_); col = mix(col * 0.20, st, joint); col *= 1.0 - 0.75 * crack; h = -crack * 0.03; vec2 tl = (vec2(hash2(vec2(id * 83.0, 4.0)), hash2(vec2(id * 61.0, 8.0))) - 0.5) * 0.10; wslope = (mix(sl, rs + tl, round_) + gr.yz * 0.7) * joint * (1.0 - smoothstep(0.05, 0.2, length(fwidth(wp.xz)))); rough = 0.36 + 0.42 * gr.x; spec = 0.5;
		// the sign of the crown: rings and ten points, inlaid in gold
		float line = 0.0; for (int i = 0; i < 3; i++) { float R = i == 0 ? 9.35 : i == 1 ? 8.55 : 3.6; line = max(line, 1.0 - smoothstep(0.045, 0.075, abs(r - R))); }
		float k = abs(fract(a / 6.2832 * 10.0) - 0.5) * 2.0; float tip = mix(3.6, 8.55, pow(k, 1.6)); if (r > 3.6 && r < 8.6) line = max(line, 1.0 - smoothstep(0.03, 0.075, abs(r - tip) * (0.32 + 0.4 * (1.0 - k))));
		line *= smoothstep(0.30, 0.46, fbm(wp.xz * 2.2 + 31.0)); vec3 gold = srgb(vec3(0.70, 0.52, 0.22)) * (0.6 + 0.7 * fine); col = mix(col, gold, line); metal = 0.85 * line; rough = mix(rough, 0.32, line); glow = line * mix(gold * 0.10, vec3(3.4, 0.25, 0.12), pulse);
	} else { float a = fbm(wp.xy * 5.0 + wp.z * 4.0); col *= 0.6 + 0.6 * a; metal = 0.65; rough = 0.34 + 0.3 * a; spec = 0.5; h = a * 0.015; }
	if (g_wet > 0.0) { float k = g_wet * (0.4 + 0.6 * smoothstep(-0.2, 0.7, wn.y)); col *= 1.0 - 0.28 * k; rough = mix(rough, 0.24, k * 0.75); }
	if (h != 0.0) NORMAL = bumped(NORMAL, VERTEX, h); if (s == 6) NORMAL = sloped(NORMAL, VERTEX, wp.xz, wslope); else if (slope != vec2(0.0)) NORMAL = sloped(NORMAL, VERTEX, UV, slope); ALBEDO = col * shade; ROUGHNESS = rough; METALLIC = metal; SPECULAR = spec; EMISSION = glow;
}
