shader_type spatial;
// What a skill draws on the land: the warning before it, the ring, cracks, pools and frost after it. One flat sheet that lies over hills.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, shadows_disabled;
#include "fx.gdshaderinc"
uniform int what = 0;
uniform vec2 size = vec2(1.0);                   // half width and half length in metres
uniform float arg = 0.0;
uniform float hole = 0.0;                        // for 18: where the band begins, as a share of its outer edge
uniform vec2 gate = vec2(0.0);                   // and the way out of it: its middle and half its width, in radians
uniform sampler2D land : filter_linear, repeat_disable;
uniform vec4 land_box = vec4(0.0);               // corner and one over the size of the land; w = 0 where the floor is flat
uniform float pull = 0.30;                       // how far it is brought nearer to the eye, in metres, so that the grass does not hide it
varying vec2 p;

float ground(vec2 q, float y0) { return land_box.w == 0.0 ? y0 : max(textureLod(land, (q - land_box.xy) * land_box.zw, 0.0).r, -0.33); }

void vertex() {
	p = (UV * 2.0 - 1.0) * size; vec3 o = MODEL_MATRIX[3].xyz; vec3 w = (MODEL_MATRIX * vec4(p.x, 0.0, p.y, 1.0)).xyz; float g0 = ground(o.xz, o.y), g = ground(w.xz, o.y); w.y = (o.y - g0 > 0.12 ? max(g, o.y) : g) + 0.03; VERTEX = w;
	vec4 e = VIEW_MATRIX * vec4(w, 1.0); vec4 a = PROJECTION_MATRIX * e; float l = length(e.xyz); vec4 b = PROJECTION_MATRIX * vec4(e.xyz * (1.0 - pull / max(l, 1.0)), 1.0); a.z = b.z / b.w * a.w; POSITION = a;      // over the grass, but under whoever stands there
}

float glyph(vec2 q, float id) { float d = 9.0; for (int i = 0; i < 3; i++) { float s = float(i) * 7.1 + id * 91.7; vec2 a = floor(vec2(hash2(vec2(s, 1.0)), hash2(vec2(s, 2.0))) * 3.0) - 1.0; vec2 b = floor(vec2(hash2(vec2(s, 3.0)), hash2(vec2(s, 4.0))) * 3.0) - 1.0; if (a == b) b = -a + vec2(0.0, 1.0); a *= vec2(0.28, 0.36); b *= vec2(0.28, 0.36); vec2 ab = b - a, h = q - a; d = min(d, length(h - ab * sat(dot(h, ab) / max(dot(ab, ab), 0.001)))); } return d; }

void fragment() {
	vec2 q = p / size; float r = length(q), an = atan(q.x, q.y), m = max(size.x, size.y); vec3 ink = c2 * 0.1, glow = vec3(0.0); float cover = 0.0; float in_ = 1.0 - smoothstep(1.0 - fwidth(r), 1.0, r); float px = 0.035 / m;
	if (what == 0) {            // a circle fills up: get out of it
		float beat = 0.75 + 0.25 * sin(t * 14.0); float full = 1.0 - smoothstep(k - 0.01, k + 0.01, r); float ed = line_(r - 0.97, px * 1.3); float tick = line_(r - 0.86, px * 1.6) * step(0.5, fract(an / PI2 * 16.0 + t * 0.35)); glow = c1 * (ed * 1.1 * beat + tick * 0.45) + mix(c2, c1, 0.35) * (in_ * (0.05 + 0.12 * r * r) + full * (0.10 + 0.55 * smoothstep(k - 0.20, k, r) * step(r, k))); cover = in_ * 0.26 + full * 0.14;
	} else if (what == 1) {     // a lane: its arrows say which way
		vec2 a = abs(q); float box = step(a.x, 1.0) * step(a.y, 1.0); float ed = max(line_((a.x - 0.96) * size.x / m, px * 1.2), line_((a.y - 0.99) * size.y / m, px * 1.2)) * box; float y = q.y * 0.5 + 0.5; float full = 1.0 - smoothstep(k - 0.01, k + 0.01, y); float ch = fract((p.y - abs(p.x) * 0.9) * 0.9 - t * 1.6); float arrow = smoothstep(0.70, 0.78, ch) * (1.0 - smoothstep(0.90, 0.97, ch)) * step(a.x, 0.72); glow = c1 * box * (ed * 1.5 + arrow * 0.34 * (0.5 + full) + 0.05 + full * (0.12 + 0.6 * smoothstep(k - 0.10, k, y) * step(y, k))); cover = box * (0.14 + 0.10 * full);
	} else if (what == 2) {     // a wedge before him
		float w = step(abs(an), arg) * in_; float ed = max(line_(r - 0.97, px * 1.3) * step(abs(an), arg), line_((abs(an) - arg) * r, px * 1.2) * in_); float full = 1.0 - smoothstep(k - 0.01, k + 0.01, r); glow = c1 * (ed * 1.4 + w * (0.06 + full * (0.12 + 0.55 * smoothstep(k - 0.2, k, r) * step(r, k)))); cover = w * 0.18;
	} else if (what == 3) {     // a ring that runs outward
		float f = 1.0 - pow(1.0 - k, 2.4); float w = 0.30 * (1.0 - k) + 0.05; float n = 0.45 + 1.1 * vnoise(vec2(an * 9.0 + seed, r * 5.0 - t * 3.0)); float b = smoothstep(f - w, f, r) * (1.0 - smoothstep(f, f + 0.02, r)); float b2 = line_(r - f * 0.82, px * 1.2) * 0.7; glow = (mix(c2, c1, b * b) * b * n * 1.5 + c1 * pow(b, 8.0) * 1.0 + c1 * b2 * 0.7) * (1.0 - k) * step(r, 1.0); cover = b * 0.25 * (1.0 - k);
	} else if (what == 4) {     // a circle of signs
		float a = an / PI2 + t * 0.045; float show = smoothstep(0.0, 0.08, k * 2.6 - fract(an / PI2 + 0.5)); float g = line_(r - 0.97, px) + line_(r - 0.76, px * 0.8) + line_(r - 0.735, px * 0.5) + line_(r - 0.34, px * 0.8); float N = 22.0; float c = a * N; float id = floor(c); vec2 u = vec2(fract(c) - 0.5, (r - 0.865) / 0.19 ); float gl = 1.0 - smoothstep(0.045, 0.085, glyph(u, mod(id, N) + seed)); g += gl * step(abs(u.y), 0.5) * 1.3; float P = max(arg, 3.0); float b = an - t * 0.25; float st = 0.0; for (int i = 0; i < 2; i++) { float s = PI2 / P; float w = mod(b + (i == 1 ? s * 0.5 : 0.0) + s * 0.5, s) - s * 0.5; st = max(st, line_(r * cos(w) - 0.735 * cos(s * 0.5), px * 0.7) * step(r, 0.74)); } g += st; glow = mix(c2, c1, 0.75) * g * 0.95 * show + c2 * in_ * (0.04 + 0.16 * pow(r, 6.0)); cover = in_ * 0.16;
	} else if (what == 5) {     // the ground breaks open
		float f = 1.0 - pow(1.0 - sat(k * 5.0), 3.0); vec3 v = vor(p * 1.7 + seed); vec3 v2 = vor(p * 4.1 + seed); float w = 0.16 * (1.0 - r * 0.75); float cr = 1.0 - smoothstep(w * 0.2, w, v.y - v.x); cr = max(cr, (1.0 - smoothstep(0.02, 0.09, v2.y - v2.x)) * 0.55 * (1.0 - smoothstep(0.3, 0.8, r))); float reach = 1.0 - smoothstep(f - 0.25, f, r + 0.35 * (v.z - 0.5)); cr *= reach; float heat = pow(1.0 - k, 1.6); glow = mix(c2, c1, cr) * pow(cr, 1.5) * 3.2 * heat; cover = max(cr * 0.85, reach * 0.30 * smoothstep(0.62, 0.3, r)) ; ink = vec3(0.012, 0.010, 0.010);
	} else if (what == 6) {     // a pool of something bad
		float f = 1.0 - pow(1.0 - sat(k * 6.0), 2.0); float e = r + (fbm(p * 1.7 + seed) - 0.5) * 0.55; float b = 1.0 - smoothstep(0.80 * f - 0.03, 0.80 * f, e); float n = fbm(p * 2.6 + vec2(t * 0.35, -t * 0.22) + seed); vec3 v = vor(p * 3.6 + seed); float life = fract(v.z * 5.0 + t * 0.8); float bub = line_(v.x - 0.32 * life, 0.035) * (1.0 - life) + (1.0 - smoothstep(0.0, 0.05, v.x)) * step(life, 0.1); ink = mix(c2 * 0.10, c2 * 0.55, smoothstep(0.35, 0.7, n)); float rimv = smoothstep(0.80 * f - 0.14, 0.80 * f, e) * b; glow = c1 * (rimv * 0.55 + bub * 0.8 * b + pow(smoothstep(0.55, 0.80, n), 2.0) * 0.35 * b); cover = b * 0.80;
	} else if (what == 7) {     // frost
		float f = 1.0 - pow(1.0 - sat(k * 4.0), 3.0); vec3 v = vor(p * 2.2 + seed); vec3 v2 = vor(p * 6.0 + seed); float e = r + (v.z - 0.5) * 0.35 + 0.12 * sin(an * 9.0 + seed); float b = 1.0 - smoothstep(f * 0.88 - 0.10, f * 0.88, e); float l = max(1.0 - smoothstep(0.0, 0.10, v.y - v.x), 0.6 * (1.0 - smoothstep(0.0, 0.14, v2.y - v2.x))); ink = mix(c1 * 0.30, vec3(0.75, 0.90, 1.0) * 0.72, l); cover = b * (0.42 + 0.45 * l); glow = c1 * b * l * 0.40 + vec3(1.0) * step(0.985, hash2(floor(p * 34.0))) * b * (0.5 + 0.5 * sin(t * 5.0 + v.z * 40.0)) * 0.7;
	} else if (what == 8) {     // a web
		float f = sat(k * 5.0); float s = PI2 / 11.0; float w = mod(an + 0.12 * sin(r * 5.0), s) - s * 0.5; float ray = line_((abs(w) - s * 0.5) * r, 0.010); float sag = r * (1.0 + 0.16 * (1.0 - pow(abs(w) / s * 2.0, 2.0))); float ring = 1.0 - smoothstep(0.05, 0.11, abs(fract(sag * 6.0) - 0.5)) ; float l = max(ray, ring * 0.9) * step(sag, 1.05 * f); cover = l * 0.85; ink = c1 * 0.62; glow = c1 * l * 0.20 + c2 * in_ * 0.07 * step(r, f);
	} else if (what == 9) {     // burnt earth
		float e = r + (fbm(p * 2.2 + seed) - 0.5) * 0.6; float b = 1.0 - smoothstep(0.35, 0.82, e); float n = fbm(p * 5.0 + seed); float em = smoothstep(0.60, 0.72, n + 0.08 * sin(t * 3.0 + n * 40.0)) * b * (1.0 - k); ink = vec3(0.010, 0.008, 0.007); cover = b * 0.80; glow = mix(c2, c1, n) * em * 2.4;
	} else if (what == 10) { cover = (1.0 - smoothstep(0.25, 1.0, r)) * 0.62 * sat(k * 1.4 + 0.2); ink = vec3(0.004, 0.005, 0.008);      // the shadow of what comes down
	} else if (what == 12) {    // sound
		float w = fract(r * 3.2 - t * 2.4); float b = smoothstep(0.55, 0.92, w) * (1.0 - smoothstep(0.94, 1.0, w)); float j = 0.7 + 0.5 * sin(an * 24.0 + t * 30.0) * 0.5; glow = c1 * b * j * (1.0 - r) * 2.0 * step(r, sat(k * 4.0)); cover = b * 0.10 * in_ * (1.0 - r);
	} else if (what == 13) {    // three claws
		float g = 0.0, dk = 0.0; for (int i = -1; i <= 1; i++) { float x = q.x - float(i) * 0.46 - 0.20 * (1.0 - q.y * q.y) + 0.10; float y = q.y * 0.5 + 0.5; float w = 0.12 * sin(3.1416 * sat(y)) + 0.001; float o = step(y, sat(k * 5.0) * 1.1) * step(abs(q.y), 1.0); g = max(g, (1.0 - smoothstep(w * 0.15, w, abs(x))) * o); dk = max(dk, (1.0 - smoothstep(w, w * 1.6, abs(x))) * o); } glow = (mix(c2, c1, g) * g + vec3(1.0) * pow(g, 5.0) * 0.6) * 2.4 * pow(1.0 - k, 1.5); cover = dk * 0.75; ink = vec3(0.012, 0.009, 0.009);
	} else if (what == 14) {    // the blow that runs along a lane
		float y = q.y * 0.5 + 0.5; float f = sat(k * 4.5) * 1.3; float go = 1.0 - smoothstep(f - 0.30, f, y + 0.12 * abs(q.x)); float n = fbm(vec2(p.x * 3.0, p.y * 1.6 - t * 7.0) + seed); float w = (1.0 - smoothstep(0.15, 0.95, abs(q.x) + (n - 0.5) * 0.7)) * go * step(0.0, y); float core = 1.0 - smoothstep(0.0, 0.26, abs(q.x) + (n - 0.5) * 0.16); float h = pow(1.0 - k, 1.3); glow = (mix(c2, c1, w) * w * 1.5 + mix(c1, vec3(1.0), 0.55) * core * go * 1.6) * h * smoothstep(0.0, 0.07, y) * (1.0 - smoothstep(0.86, 1.0, y)); cover = w * 0.35 * smoothstep(0.0, 0.07, y) * (1.0 - smoothstep(0.86, 1.0, y));
	} else if (what == 15) {    // sucking mud
		float f = sat(k * 4.0); float e = r + (fbm(p * 1.4 + seed) - 0.5) * 0.35; float b = 1.0 - smoothstep(0.86 * f - 0.05, 0.86 * f, e); float sp = sin(an * 3.0 + log(r + 0.05) * 7.0 + t * 2.2 + fbm(p * 2.0) * 3.0); ink = mix(c2 * 0.05, c2 * 0.32, smoothstep(-0.2, 0.9, sp)); cover = b * 0.86; glow = c1 * b * (pow(sat(sp), 6.0) * 0.30 + 0.35 * smoothstep(0.86 * f - 0.10, 0.86 * f, e));
	} else if (what == 18) {    // a band with a hole in it, and perhaps a way out
		float y = (r - hole) / max(1.0 - hole, 0.001); float off = abs(mod(an - gate.x + 3.14159265, PI2) - 3.14159265) - gate.y; float open_ = gate.y > 0.0 ? smoothstep(-0.015, 0.015, off) : 1.0; float band = step(0.0, y) * in_ * open_; float beat = 0.75 + 0.25 * sin(t * 14.0); float full = 1.0 - smoothstep(k - 0.01, k + 0.01, y);
		float ed = (line_(r - 0.985, px * 1.3) + line_(r - hole, px * 1.3)) * open_ + (gate.y > 0.0 ? line_(off * r, px * 1.3) * step(0.0, y) * in_ : 0.0); float tick = line_(fract(an / PI2 * 20.0) - 0.5, 0.05) * smoothstep(0.75, 1.0, y) * band;
		glow = c1 * (ed * 1.2 * beat + tick * 0.35 + band * (0.05 + full * 0.20)); cover = band * (0.10 + 0.14 * full); ink = c2 * 0.25;
	} else if (what == 16) {    // leaves of light: a flower opens
		float f = 1.0 - pow(1.0 - sat(k * 3.0), 3.0); float P = max(arg, 5.0); float a = an + t * 0.2; float pet = pow(abs(cos(a * P * 0.5)), 0.7); float e = r / max(f * (0.45 + 0.52 * pet), 0.001); float b = 1.0 - smoothstep(0.92, 1.0, e); float ed = smoothstep(0.80, 0.97, e) * b; float vein = line_(sin(a * P * 0.5) * r, 0.012) * b; glow = c1 * (ed * 1.3 + vein * 0.5 + b * 0.16); cover = b * 0.14;
	} else if (what == 17) {    // something lies here: a quiet light, and four arcs that turn round it
		float a = fract((an / PI2 + t * 0.05) * 4.0); float arc = smoothstep(0.10, 0.16, a) * (1.0 - smoothstep(0.84, 0.90, a)); float ed = line_(r - 0.90, px * 0.9) * arc; float dot_ = line_(length(vec2((a > 0.5 ? a - 1.0 : a) * 1.4, r - 0.90)) - 0.02, 0.02); glow = c1 * (ed * 1.3 + dot_ * 1.2 + line_(r - 0.70, px * 0.6) * 0.45) + mix(c2, c1, 0.4) * pow(1.0 - sat(r), 1.6) * (0.55 + 0.12 * sin(t * 2.4)); cover = in_ * 0.10;
	}
	ALBEDO = (ink * cover + glow * power) * fade; ALPHA = sat(cover * fade); if (ALPHA < 0.002 && dot(ALBEDO, vec3(1.0)) < 0.003) discard;
}
