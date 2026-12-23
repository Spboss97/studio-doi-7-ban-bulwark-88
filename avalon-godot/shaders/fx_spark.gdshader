shader_type spatial;
// Sparks, smoke, leaves, feathers, snow. Each one's road is worked out here from its four random numbers and the age of the whole.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled;
#include "fx.gdshaderinc"
uniform int what = 0;                            // 0 dot, 1 streak, 2 smoke, 3 leaf, 4 feather, 5 shard, 6 star, 7 bubble, 8 flame, 9 snow, 10 drop, 11 petal, 12 clod
uniform int road = 0;                            // 0 burst, 1 whirl, 2 drawn in, 3 rain, 4 along a line, 5 along the ground, 6 rising from a disc
uniform float life = 0.8;
uniform float late = 0.0;                        // how long new ones keep coming
uniform float speed = 3.0;
uniform float cone = 3.1416;                     // how far from the axis (+y of the node) they fly
uniform float grav = 4.0;
uniform float drag = 1.6;
uniform float radius = 0.1;                      // where they begin
uniform float rise = 0.0;
uniform float turn = 0.0;
uniform vec2 grow = vec2(0.10, 0.02);            // size at first and at last
uniform float stretch = 0.0;
uniform vec3 to = vec3(0.0);                     // the end of the line
varying vec4 rnd; varying float age; varying float spin;

vec3 at(vec4 r, float a, float s) {
	float an = r.y * PI2, e = drag > 0.01 ? (1.0 - exp(-drag * a)) / drag : a; vec3 o = vec3(sin(an), 0.0, cos(an)); vec3 g = vec3(0.0, -0.5 * grav * a * a + rise * a, 0.0); float v = speed * (0.35 + 0.65 * r.z); float th = cone * sqrt(r.w); vec3 d = vec3(sin(an) * sin(th), cos(th), cos(an) * sin(th));
	if (road == 0) return d * (radius * r.x + v * e) + g;
	if (road == 1) { float R = radius * (0.35 + 0.65 * r.z) + v * a * 0.25; float b = an + turn * a * (1.4 - 0.6 * r.z); return vec3(sin(b) * R, 0.0, cos(b) * R) + vec3(0.0, rise * a * (0.5 + r.w), 0.0) + vec3(0.0, -0.5 * grav * a * a, 0.0); }
	if (road == 2) { float x = a / life; float R = radius * (0.7 + 0.3 * r.z) * (1.0 - x * x); float b = an + turn * a; return vec3(sin(b) * R * sin(acos(1.0 - 2.0 * r.w)), R * (1.0 - 2.0 * r.w) * 0.8 + rise * x, cos(b) * R * sin(acos(1.0 - 2.0 * r.w))); }
	if (road == 3) { float R = radius * sqrt(r.z); return o * R + vec3(0.0, rise * (1.0 - a / life), 0.0) + vec3(0.35 * sin(a * 3.0 + r.w * 9.0), 0.0, 0.35 * cos(a * 2.6 + r.x * 9.0)) * drag; }
	if (road == 4) return to * s + d * (radius * r.x + v * e) + g;
	if (road == 5) return o * (radius + v * e) + vec3(0.0, (0.05 + r.w * 0.35) * rise * a, 0.0) + vec3(0.0, -0.5 * grav * a * a, 0.0);
	return o * radius * sqrt(r.z) + vec3(sin(a * 4.0 + r.w * 20.0) * 0.08 * turn, rise * a * (0.5 + r.x), cos(a * 3.4 + r.x * 20.0) * 0.08 * turn) + vec3(0.0, -0.5 * grav * a * a, 0.0);
}

void vertex() {
	rnd = INSTANCE_CUSTOM; float s = fract(rnd.x * 7.31 + rnd.w * 3.7); float own = life * (0.55 + 0.45 * fract(rnd.y * 5.3 + rnd.z)); float a = t - s * late; age = a / own; if (road == 3) { age = a / life; own = life; }
	if (age <= 0.0 || age >= 1.0) { VERTEX = vec3(uintBitsToFloat(0x7fc00000u)); }
	else {
		vec3 q = at(rnd, a, s); vec4 e = MODELVIEW_MATRIX * vec4(q, 1.0); float z = mix(grow.x, grow.y, age) * (0.6 + 0.8 * rnd.z) * length(MODEL_MATRIX[0].xyz); vec2 c = UV * 2.0 - 1.0; spin = (rnd.y * PI2 + (rnd.w - 0.5) * 9.0 * a) * (what == 2 ? 0.25 : 1.0);
		if (what == 1 || what == 10) { vec4 b = MODELVIEW_MATRIX * vec4(at(rnd, a + 0.02, s + (late > 0.0 && road == 4 ? 0.0 : 0.0)), 1.0); vec2 d = b.xy - e.xy; if (what == 1 && road == 4) d = (MODELVIEW_MATRIX * vec4(to, 0.0)).xy * 0.02; float l = length(d); d = l > 1e-5 ? d / l : vec2(0.0, 1.0); e.xy += d * c.y * (z + min(l * 50.0 * stretch, z * (what == 1 ? 7.0 : 1.4))) + vec2(-d.y, d.x) * c.x * z * (what == 1 ? 0.30 : 0.45); }
		else if (what == 8) e.xy += vec2(c.x * z * 0.7, c.y * z * 1.2);
		else { float cs = cos(spin), sn = sin(spin); float fl = what == 3 || what == 4 || what == 11 ? 0.35 + 0.65 * abs(cos(a * 5.0 + rnd.x * 9.0)) : 1.0; vec2 k2 = vec2(c.x * fl, c.y); e.xy += vec2(k2.x * cs - k2.y * sn, k2.x * sn + k2.y * cs) * z; }
		VERTEX = (inverse(MODELVIEW_MATRIX) * e).xyz;
	}
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q); vec3 glow = vec3(0.0), ink = vec3(0.0); float cover = 0.0; float a = age; float out_ = 1.0 - smoothstep(0.55, 1.0, a); vec3 hot = mix(mix(vec3(1.0), c1, sat(a * 3.0 + 0.55)), c2, sat(a * 1.5 - 0.4));
	if (what == 0) { float b = pow(sat(1.0 - r), 2.0); glow = hot * b * 1.9 * out_; }
	else if (what == 1) { float b = sat(1.0 - abs(q.x)) * sat(1.0 - abs(q.y)); glow = hot * b * b * 3.6 * out_; }
	else if (what == 2) { float n = fbm(q * 1.5 + rnd.xy * 17.0 + vec2(0.0, -t * 0.5)); float b = smoothstep(1.0, 0.15, r + (n - 0.5) * 0.9); cover = b * smoothstep(0.0, 0.12, a) * (1.0 - smoothstep(0.35, 1.0, a)) * 0.62; ink = mix(c2, c1, n * 0.9 + 0.15 * q.y); }
	else if (what == 3 || what == 11) { float w = what == 3 ? 0.42 * (1.0 - q.y * q.y) : 0.62 * sqrt(sat(1.0 - q.y * q.y)); float b = step(abs(q.x), w); if (b < 0.5) discard; ink = mix(c2, c1, 0.35 + 0.5 * rnd.z + 0.2 * q.x) * (1.0 - 0.35 * step(abs(q.x), 0.05)); cover = b * out_; glow = c1 * 0.10 * out_; }
	else if (what == 4) { float w = 0.30 * pow(sat(1.0 - abs(q.y)), 0.5); float cut = step(0.18, fract(q.y * 5.0 + abs(q.x) * 3.0 + rnd.x)); if (abs(q.x) > w * mix(0.75, 1.0, cut)) discard; ink = mix(c2, c1, 0.3 + 0.7 * step(abs(q.x), 0.035)); cover = out_; glow = c1 * 0.07 * out_; }
	else if (what == 5) { float b = 1.0 - smoothstep(0.90, 1.0, abs(q.x) * 1.9 + abs(q.y)); if (b < 0.02) discard; float f = q.x > 0.0 ? 1.0 : 0.55; ink = mix(c2, c1, f) * 0.8; cover = b * 0.85 * out_; glow = c1 * b * f * 0.7 * out_; }
	else if (what == 6) { float s = 0.05 / (abs(q.x) + 0.05) * sat(1.0 - abs(q.y)) + 0.05 / (abs(q.y) + 0.05) * sat(1.0 - abs(q.x)); float tw = 0.6 + 0.4 * sin(t * 18.0 + rnd.x * 40.0); glow = hot * s * s * 1.5 * tw * out_ * step(r, 1.0); }
	else if (what == 7) { float b = line_(r - 0.80, 0.07) + 0.6 * (1.0 - smoothstep(0.10, 0.20, length(q - vec2(-0.35, -0.35)))); glow = c1 * b * 0.9 * out_; cover = (1.0 - smoothstep(0.78, 0.86, r)) * 0.18 * out_; ink = c2 * 0.6; }
	else if (what == 8) { float y = 0.5 + 0.5 * q.y; float n = fbm(vec2(q.x * 1.7, q.y * 1.2 - t * 2.4) + rnd.xy * 13.0) - 0.5; float x = q.x + n * 1.1 * y + 0.18 * sin(t * 7.0 + rnd.x * 30.0 + y * 4.0) * y; float w = 0.62 * sqrt(sat(y * 5.0)) * pow(sat(1.0 - y), 0.75) * (1.0 + n * 0.8); float b = 1.0 - smoothstep(w * 0.15, w + 0.02, abs(x)); b *= 1.0 - smoothstep(0.30, 1.0, a + 0.35 * y + n * 0.3); glow = mix(c2, c1, b * 0.9) * b * 1.15 + mix(c1, vec3(1.0, 0.93, 0.75), 0.6) * pow(b, 3.0) * 0.75 * (1.0 - y); cover = b * 0.35; ink = c2 * 0.25; }
	else if (what == 9) { float an = atan(q.x, q.y); float arm = abs(sin(an * 3.0)) * r; float b = max(1.0 - smoothstep(0.03, 0.10, arm), 1.0 - smoothstep(0.05, 0.16, abs(r - 0.5) + 0.3 * abs(sin(an * 3.0)))) * step(r, 0.95); glow = mix(c1, vec3(1.0), 0.5) * b * 1.1 * out_; cover = b * 0.4 * out_; ink = vec3(0.7, 0.85, 1.0); }
	else if (what == 10) { float b = 1.0 - smoothstep(0.55, 1.0, length(q * vec2(1.0, 1.0))); ink = mix(c2, c1, 0.6 + 0.4 * q.x); cover = b * 0.8 * out_; glow = c1 * b * 0.35 * out_ + vec3(0.6) * (1.0 - smoothstep(0.0, 0.25, length(q - vec2(0.2, 0.2)))) * out_; }
	else { float n = vnoise(q * 2.0 + rnd.xy * 9.0); float b = 1.0 - smoothstep(0.75, 0.85, r + n * 0.4); if (b < 0.1) discard; ink = mix(c2, c1, 0.3 + 0.7 * n) * (0.75 + 0.35 * q.y * -1.0); cover = b * (1.0 - smoothstep(0.8, 1.0, a)); }
	ALBEDO = (ink * cover + glow * power) * fade; ALPHA = sat(cover * fade); if (ALPHA < 0.002 && dot(ALBEDO, vec3(1.0)) < 0.003) discard;
}
