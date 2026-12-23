shader_type spatial;
// Light that has a body: the crescent of a blow, domes, pillars, whirlwinds, balls of fire, roars, a dead sun. One grid is bent into all of them.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled;
#include "fx.gdshaderinc"
uniform int form = 0;                            // 0 arc, 1 tube, 2 ball, 3 sheet that faces the eye, 4 cone ahead
uniform int what = 0;
uniform vec4 dim = vec4(1.0);                    // arc: inner, outer, from, to. tube, cone: radius below, above, height, bend. ball, sheet: radius
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
varying vec3 vn; varying vec3 lp;
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); vec2 o = vec2(37.0, 17.0); vec2 a = i.xy + o * i.z, b = a + o; return mix(mix(mix(hash2(a), hash2(a + vec2(1, 0)), f.x), mix(hash2(a + vec2(0, 1)), hash2(a + vec2(1, 1)), f.x), f.y), mix(mix(hash2(b), hash2(b + vec2(1, 0)), f.x), mix(hash2(b + vec2(0, 1)), hash2(b + vec2(1, 1)), f.x), f.y), f.z); }
float f3(vec3 p) { return n3(p) * 0.55 + n3(p * 2.03 + 11.0) * 0.28 + n3(p * 4.1 + 5.0) * 0.17; }

void vertex() {
	float u = UV.x, v = UV.y; vec3 q; vec3 n = vec3(0.0, 1.0, 0.0);
	if (form == 0) { float a = mix(dim.z, dim.w, u); float th = pow(max(sin(3.14159 * u), 0.0), 0.55); float r = mix(dim.y - (dim.y - dim.x) * th, dim.y, v); q = vec3(sin(a) * r, 0.0, cos(a) * r); }
	else if (form == 1) { float r = mix(dim.x, dim.y, pow(v, dim.w)); if (what == 3) r *= 1.0 + 0.10 * sin(v * 9.0 - t * 7.0 + u * PI2); q = vec3(sin(PI2 * u) * r, v * dim.z, cos(PI2 * u) * r); n = vec3(sin(PI2 * u), 0.0, cos(PI2 * u)); if (what == 3) q.xz += vec2(sin(v * 4.0 - t * 4.0), cos(v * 3.4 - t * 3.6)) * 0.16 * v * dim.y; }
	else if (form == 2) { float a = PI2 * u, b = 3.14159 * v; n = vec3(sin(a) * sin(b), cos(b), cos(a) * sin(b)); q = n * dim.x; if (what == 4) q *= 1.0 + 0.16 * (n3(n * 2.6 + t * 3.0) - 0.4); }
	else if (form == 4) { float r = mix(dim.x, dim.y, pow(v, dim.w)); q = vec3(sin(PI2 * u) * r, cos(PI2 * u) * r, v * dim.z); n = vec3(sin(PI2 * u), cos(PI2 * u), 0.0); }
	else q = vec3(0.0);
	lp = q; VERTEX = q; vn = normalize((MODELVIEW_MATRIX * vec4(n, 0.0)).xyz + 1e-6);
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(q, 1.0));      // once a shader sets POSITION anywhere it must set it everywhere
	if (form == 3) { vec4 e = MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0); float s = length(MODEL_MATRIX[0].xyz); e.xy += (UV * 2.0 - 1.0) * vec2(1.0, -1.0) * dim.x * s; POSITION = PROJECTION_MATRIX * e; vn = vec3(0.0, 0.0, 1.0); }
}

void fragment() {
	vec2 uv = UV; vec3 glow = vec3(0.0), ink = c2 * 0.1; float cover = 0.0; float face = form == 3 ? 1.0 : abs(dot(normalize(vn), normalize(-VERTEX))); float fr = 1.0 - face;
	if (what == 0) {            // the streak of a blow: the head runs from u = 0 to 1 and the tail burns out behind it
		float head = sat(k * 1.9) * 1.06; float tail = max(head - 0.95 * (1.0 - sat(k * 1.25)) - 0.05, 0.0); float a = smoothstep(tail - 0.02, mix(tail, head, 0.85), uv.x) * (1.0 - smoothstep(head - 0.03, head, uv.x)); float n = fbm(vec2(uv.x * 5.0 - t * 2.0 + seed, uv.y * 9.0)); float v = uv.y; float edge = smoothstep(0.55, 0.97, v) * (1.0 - smoothstep(0.985, 1.0, v)); float body = smoothstep(0.0, 0.9, v + (n - 0.5) * 0.75) * smoothstep(0.0, 0.25, v); glow = (mix(c2, c1, v) * body * 0.95 + c1 * edge * 1.3 + vec3(1.0) * pow(edge, 3.0) * 1.1) * a * pow(1.0 - k, 0.6); cover = body * a * 0.22;
	} else if (what == 1) {     // a dome of six-sided cells
		float ro = floor(uv.y * 11.0 + 0.5); float ny = 1.0 / 11.0; float n = 22.0; vec2 h1 = vec2(uv.x * n, uv.y / ny * 0.5), h2 = h1 + 0.5; vec2 s1 = vec2(fract(h1.x) - 0.5, (fract(h1.y) - 0.5) * 1.732), s2 = vec2(fract(h2.x) - 0.5, (fract(h2.y) - 0.5) * 1.732); bool one = dot(s1, s1) < dot(s2, s2); vec2 h = one ? h1 : h2 + 91.0; vec2 c = abs(one ? s1 : s2); float ed = smoothstep(0.42, 0.485, max(c.x, dot(c, vec2(0.5, 0.866)))); float id = hash2(floor(h) + seed); float up = smoothstep(0.0, 0.10, k * 3.0 - uv.y); float pulse_ = 0.5 + 0.5 * sin(t * 5.0 + id * 40.0); glow = c1 * (pow(fr, 2.6) * 1.5 + ed * 0.28 + pulse_ * 0.10 * id) * up; cover = (0.05 + 0.10 * fr) * up;
	} else if (what == 2) {     // a pillar
		float n = mix(fbm(vec2(uv.x * 9.0 + seed, uv.y * dim.z * 1.1 - t * 3.2)), fbm(vec2(uv.x * 9.0 - 9.0 + seed, uv.y * dim.z * 1.1 - t * 3.2)), smoothstep(0.75, 1.0, uv.x));      // the two ends meet without a seam
		float soft_ = smoothstep(0.02, 0.75, face) * smoothstep(0.0, 0.07, uv.y); float up = 1.0 - smoothstep(0.25, 1.0, uv.y + (n - 0.5) * 0.5); float b = up * smoothstep(0.30, 0.75, n + 0.28 * (1.0 - uv.y)); glow = (mix(c2, c1, n) * b * 1.4 + c1 * up * 0.22 + vec3(1.0) * pow(b, 5.0) * 0.6) * (0.35 + 0.9 * face) * soft_; cover = b * 0.10 * soft_;
	} else if (what == 3) {     // a whirlwind
		float n = mix(fbm(vec2(uv.x * 6.0 + uv.y * 3.4 - t * 2.6 + seed, uv.y * 5.0 - t * 0.7)), fbm(vec2(uv.x * 6.0 - 6.0 + uv.y * 3.4 - t * 2.6 + seed, uv.y * 5.0 - t * 0.7)), smoothstep(0.75, 1.0, uv.x)); float b = smoothstep(0.42, 0.78, n) * smoothstep(0.0, 0.10, uv.y) * (1.0 - smoothstep(0.70, 1.0, uv.y)); glow = mix(c2, c1, n) * b * (0.35 + 0.9 * fr); cover = b * 0.35; ink = c2 * 0.35;
	} else if (what == 4) {     // a ball of it
		float n = f3(vec3(lp / dim.x * 2.4) + vec3(0.0, -t * 2.2, seed)); float core = pow(face, 1.6); glow = mix(c2, c1, core * (0.4 + n)) * (0.35 + 1.3 * n) * (0.5 + core) + mix(c1, vec3(1.0), 0.6) * pow(core, 5.0) * 0.8 * smoothstep(0.3, 0.7, n); cover = core * 0.55 * (1.0 - n * 0.5); ink = c2 * 0.2; float a = smoothstep(0.0, 0.35, face); glow *= a;
	} else if (what == 5) {     // the sun gone black
		vec2 q = uv * 2.0 - 1.0; float r = length(q), an = atan(q.x, q.y); float disc = 1.0 - smoothstep(0.38, 0.39, r); float ray = 0.55 + 0.45 * vnoise(vec2(an * 7.0 + seed, t * 0.7)) + 0.35 * vnoise(vec2(an * 23.0, t * 1.4)); float cor = smoothstep(1.0, 0.39, r) * ray; glow = (c1 * pow(cor, 2.2) * 2.0 + vec3(1.0) * line_(r - 0.395, 0.012) * 1.6) * (1.0 - disc); ink = vec3(0.0); cover = disc;
	} else if (what == 6) {     // a roar: rings along a cone
		float w = fract(uv.y * 4.0 - t * 5.0); float b = smoothstep(0.45, 0.9, w) * (1.0 - smoothstep(0.92, 1.0, w)); glow = mix(c1, c2, uv.y) * (b * 0.9 + 0.05) * (1.0 - uv.y) * (0.10 + 1.0 * pow(face, 0.8)) * step(uv.y, sat(k * 4.0)); cover = 0.0;
	} else if (what == 7) {     // a flash with four rays
		vec2 q = uv * 2.0 - 1.0; float r = length(q); float s = 0.014 / (abs(q.x) + 0.014) * (1.0 - smoothstep(0.1, 1.0, abs(q.y))) + 0.014 / (abs(q.y) + 0.014) * (1.0 - smoothstep(0.1, 1.0, abs(q.x))); float e = 1.0 - k; glow = (vec3(1.0) * pow(sat(1.0 - r * 3.2), 2.0) * 1.3 + c1 * (s * 0.8 + pow(sat(1.0 - r), 3.0) * 0.7)) * e * e * step(r, 1.0);
	} else if (what == 8) {     // the face of a soul, trailing upward
		vec2 q = uv * 2.0 - 1.0; q.y = -q.y; float w = 0.10 * sin(q.y * 6.0 + t * 5.0 + seed) * smoothstep(-0.2, 1.0, q.y); vec2 h = q - vec2(w, -0.28); float sk = length(h * vec2(1.0, 0.86)) - 0.36; float tl = abs(q.x - w) - 0.33 * (1.0 - smoothstep(-0.3, 0.95, q.y)); float b = 1.0 - smoothstep(-0.05, 0.05, min(sk, max(tl, -0.3 - q.y))); float eyes = 1.0 - smoothstep(0.07, 0.10, min(length((h - vec2(0.14, 0.02)) * vec2(1.0, 0.8)), length((h + vec2(0.14, -0.02)) * vec2(1.0, 0.8)))); float mouth = 1.0 - smoothstep(0.05, 0.08, length((h - vec2(0.0, -0.20)) * vec2(1.0, 0.55 ))); float n = fbm(q * 3.0 + vec2(seed, -t * 1.6)); float hole = max(eyes, mouth); glow = mix(c2, c1, n) * b * (0.8 + 0.7 * n) * (1.0 - hole) * (1.0 - 0.75 * smoothstep(0.0, 0.95, q.y)) + c1 * pow(sat(1.0 - length(q)), 2.0) * 0.35; cover = b * (0.35 + 0.5 * hole) * (1.0 - smoothstep(0.2, 0.95, q.y)); ink = vec3(0.003, 0.006, 0.008);
	} else if (what == 9) {     // a bubble, a veil of water
		float n = f3(lp * 2.2 + vec3(0.0, t * 0.9, seed)); glow = c1 * pow(fr, 2.2) * 1.1 + mix(c2, c1, n) * 0.18 + vec3(1.0) * smoothstep(0.72, 0.80, n) * 0.5; cover = 0.16 + 0.3 * fr; ink = c2 * 0.4;
	} else if (what == 10) {    // a wall of water or dust on a ring
		float n = fbm(vec2(uv.x * 26.0 + seed, uv.y * 2.2 - t * 2.4)); float top = 0.55 + 0.45 * fbm(vec2(uv.x * 20.0 + seed, t * 1.6)); float b = 1.0 - smoothstep(top - 0.25, top, uv.y); float foam = smoothstep(top - 0.30, top - 0.05, uv.y) * b; ink = mix(c2 * 0.5, c1 * 0.7, n * 0.8); cover = b * (0.55 + 0.35 * foam); glow = c1 * (foam * 0.75 + smoothstep(0.62, 0.8, n) * 0.35 * b);
	}
	float soft = 1.0; if (form == 1 || form == 2 || form == 4) { float d = textureLod(depth_tex, SCREEN_UV, 0.0).r; vec4 w = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0); soft = smoothstep(0.0, 0.18, VERTEX.z - w.z / w.w); }
	ALBEDO = (ink * cover + glow * power) * fade * soft; ALPHA = sat(cover * fade * soft); if (ALPHA < 0.002 && dot(ALBEDO, vec3(1.0)) < 0.003) discard;
}
