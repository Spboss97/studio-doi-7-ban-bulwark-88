// Layers 4 to 6: made things and the hero. UV2.x says the stuff: 0 wood 1 stone 2 cloth 3 metal 4 bark 5 skin 6 straw 7 leather 8 cut stone 9 old timber (mason.gd) 10 rock (UV.x: how much of an edge it is) 11 the cap of a mushroom (UV.x once round it; its own light only comes with the dark). Colour alpha = 1 - its own light.
#include "common.gdshaderinc"
uniform float grounded = 1.0;  // darker towards the foot, where little light comes in
uniform float mossy = 0.0;
uniform float flicker = 0.12;
varying vec3 lp; varying vec3 wp; varying float stuff; varying vec3 wn; varying float shade;
vec3 bumped(vec3 v, vec3 nn, float high) { vec3 px = dFdx(v), py = dFdy(v), r1 = cross(py, nn), r2 = cross(nn, px); float det = dot(px, r1); vec3 g = sign(det) * (dFdx(high) * r1 + dFdy(high) * r2); float l = length(g); g *= min(1.0, abs(det) * 1.1 / max(l, 1e-9)); return normalize(abs(det) * nn - g); }   // high: how far the skin stands out here, in metres
void vertex() { lp = VERTEX; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; stuff = UV2.x; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); shade = cloud_shade(wp.xz, g_time); }
// A slope given along UV (metres per metre) turned into a normal: marks of the chisel, cracks along the grain.
vec3 leaned(vec3 n, vec3 p, vec2 uv, vec2 slope) {
	vec3 a = dFdx(p), b = dFdy(p); vec2 u = dFdx(uv), w = dFdy(uv); vec3 bp = cross(b, n), ap = cross(n, a), t = bp * u.x + ap * w.x, q = bp * u.y + ap * w.y;
	float k = inversesqrt(max(max(dot(t, t), dot(q, q)), 1e-20)) * sign(dot(cross(a, b), n)); return normalize(n - t * k * slope.x - q * k * slope.y); }
void fragment() {
#ifdef WINDOW
	if (before_hero(wp, CAMERA_POSITION_WORLD) * 1.08 > bayer(FRAGCOORD.xy)) discard;
#endif
	vec3 col = srgb(max(COLOR.rgb, vec3(0.0))); int s = int(stuff + 0.5); float rough = 0.85, metal = 0.0, spec = 0.3, moss = 0.0;
	if (s == 0) { float g = fbm(vec2(UV.x * 1.6, UV.y * 26.0)), k = fbm(vec2(UV.x * 0.9 + 9.0, UV.y * 60.0)); col *= 0.62 + 0.62 * g; col *= 1.0 - 0.45 * smoothstep(0.62, 0.74, k); rough = 0.8; moss = 0.25; }
	else if (s == 1) { float a = fbm(lp.xy * 2.3 + lp.zx * 1.7), b = fbm(lp.xz * 9.0 + lp.y * 7.0); col *= 0.66 + 0.45 * a + 0.28 * b; col *= 1.0 - 0.3 * smoothstep(0.66, 0.72, fbm(lp.xy * 4.0 + lp.z * 3.0)); moss = 0.7; }
	else if (s == 2) { float a = fbm(UV * 1.4), weave = 0.5 + 0.5 * sin(UV.x * 170.0) * sin(UV.y * 170.0); col *= 0.72 + 0.42 * a + 0.05 * weave; col = mix(col, col * vec3(0.62, 0.56, 0.44), smoothstep(0.55, 0.8, fbm(UV * 2.6 + 5.0)) * 0.55); BACKLIGHT = col * 0.25; rough = 0.95; spec = 0.12; }
	else if (s == 3) { float a = fbm(lp.xy * 7.0 + lp.z * 5.0); col *= 0.75 + 0.4 * a; metal = 0.75; rough = 0.38 + 0.3 * a; spec = 0.5; }
	else if (s == 4) { float r = fbm(vec2(UV.x * 1.3, UV.y * 7.0)), k = fbm(vec2(UV.x * 2.6 + 3.0, UV.y * 17.0)); col *= 0.45 + 0.75 * r; float gap = smoothstep(0.50, 0.66, k), split = 1.0 - smoothstep(0.02, 0.09, abs(fbm(vec2(UV.x * 1.9 + 20.0, UV.y * 9.0)) - 0.5)), across = 1.0 - smoothstep(0.0, 0.05, abs(fbm(vec2(UV.x * 9.0, UV.y * 5.0 + 40.0)) - 0.52)); col *= (1.0 - 0.5 * gap) * (1.0 - 0.55 * split) * (1.0 - 0.22 * across); col = mix(col, col * vec3(1.12, 1.04, 0.92) + 0.012, smoothstep(0.55, 0.75, r)); NORMAL = bumped(VERTEX, NORMAL, 0.022 * r - 0.010 * gap - 0.016 * split - 0.004 * across); rough = 0.95; moss = 0.8; }
	else if (s == 5) { rough = 0.65; spec = 0.2; EMISSION = col * vec3(0.20, 0.14, 0.11); }
	else if (s == 6) { float g = fbm(vec2(UV.x * 1.6, UV.y * 75.0)); col *= 0.35 + 1.1 * g; rough = 1.0; }
	else if (s == 8) {      // cut stone: pits, strokes of the chisel, run of the rain, lichen
		float near = 1.0 - smoothstep(0.02, 0.10, length(fwidth(UV))), e = 0.012, a = fbm(UV * 13.0), c = fbm(vec2(UV.x * 5.0 + UV.y * 9.0, UV.y * 30.0 - UV.x * 12.0)); vec2 sl = vec2(fbm((UV + vec2(e, 0.0)) * 13.0) - a, fbm((UV + vec2(0.0, e)) * 13.0) - a) / e * 0.020 + vec2(0.0, (c - 0.5) * 0.38);
		float big = fbm(wp.xy * 0.9 + wp.zx * 0.7), run = fbm(vec2((wp.x + wp.z) * 2.2, wp.y * 0.20) + 7.0), li = smoothstep(0.64, 0.72, fbm(UV * 5.0 + 21.0)); col *= 0.55 + 0.42 * a + 0.22 * c + 0.38 * big; col *= 1.0 - 0.42 * smoothstep(0.52, 0.72, run) * (1.0 - 0.6 * max(wn.y, 0.0)); col = mix(col, col * vec3(1.25, 1.22, 0.95) + 0.015, li * 0.55);
		NORMAL = leaned(NORMAL, VERTEX, UV, clamp(sl, vec2(-0.7), vec2(0.7)) * near); rough = 0.88 - 0.12 * a; moss = 0.75; }
	else if (s == 9) {      // old timber: deep cracks along the grain, the ridges between them silver
		float near = 1.0 - smoothstep(0.02, 0.10, length(fwidth(UV))), e = 0.006, g = fbm(vec2(UV.x * 1.5, UV.y * 38.0)), g1 = fbm(vec2(UV.x * 1.5, (UV.y + e) * 38.0)), k = smoothstep(0.60, 0.70, fbm(vec2(UV.x * 0.8 + 9.0, UV.y * 21.0))); col *= 0.55 + 0.75 * g; col = mix(col, vec3(dot(col, vec3(0.34))) * 1.25, 0.30 * smoothstep(0.45, 0.70, g)); col *= 1.0 - 0.62 * k;
		NORMAL = leaned(NORMAL, VERTEX, UV, vec2(0.0, clamp((g1 - g) / e * 0.030, -0.7, 0.7)) * near); rough = 0.86; moss = 0.3; }
	else if (s == 10) { // living rock: grain, veins, cracks and lichen; each face is looked up from the side it shows
		vec3 an = abs(wn); vec2 q = an.y > max(an.x, an.z) ? lp.xz : an.x > an.z ? lp.zy + 5.0 : lp.xy + 11.0; float a = fbm(q * 1.7), b = fbm(q * 9.0), c = fbm(q * 24.0), vein = abs(fbm(q * 1.25 + 30.0) - 0.5), fork = abs(fbm(q * 2.9 + 12.0) - 0.5);
		float crack = (1.0 - smoothstep(0.004, 0.022, vein)) * smoothstep(0.44, 0.56, fbm(q * 0.9 + 3.0)) + 0.55 * (1.0 - smoothstep(0.003, 0.016, fork)) * smoothstep(0.5, 0.6, a), pit = smoothstep(0.62, 0.74, b); col *= 0.52 + 0.50 * a + 0.32 * b + 0.18 * c; col = mix(col, col * vec3(1.16, 1.02, 0.84), smoothstep(0.45, 0.7, fbm(q * 0.8 + 50.0))); col *= (1.0 - 0.62 * min(crack, 1.0)) * (1.0 - 0.28 * pit); col *= 1.0 + 0.22 * UV.x * c;
		float spot = fbm(q * 3.4 + 77.0) + 0.16 * (c - 0.5), lich = smoothstep(0.585, 0.615, spot) * smoothstep(-0.1, 0.5, wn.y + 0.2) * smoothstep(0.42, 0.52, fbm(q * 0.7 + 21.0)); vec3 pale = mix(vec3(0.36, 0.40, 0.31), vec3(0.48, 0.36, 0.12), smoothstep(0.52, 0.60, fbm(q * 1.3 + 90.0))); col = mix(col, pale * (0.6 + 0.7 * c), lich * 0.75 * (1.0 - 0.6 * smoothstep(0.605, 0.66, spot)));
		float high = 0.020 * a + 0.014 * b + 0.006 * c - 0.012 * min(crack, 1.0) - 0.008 * pit + 0.004 * lich; NORMAL = bumped(VERTEX, NORMAL, high); moss = 0.62; rough = 0.92; spec = 0.22; }
	else if (s == 11) {     // a mushroom: fibres from the middle to the rim, darker where it turns under, damp on top
		float round_ = 1.0 - clamp(wn.y, 0.0, 1.0), thread = fbm(vec2(UV.x * 46.0, UV.y * 1.3)), blot = fbm(lp.xz * 8.0 + lp.y * 5.0), top = smoothstep(0.35, 0.0, round_); col *= 0.50 + 0.42 * thread + 0.42 * blot; col = mix(col, col * vec3(1.22, 1.10, 0.92), top * 0.6); col *= mix(1.10, 0.50, smoothstep(0.30, 1.0, round_));
		NORMAL = bumped(VERTEX, NORMAL, 0.012 * thread + 0.014 * blot); rough = 0.40 + 0.35 * blot; spec = 0.45; }
	else { float a = fbm(lp.xy * 11.0 + lp.z * 9.0); col *= 0.75 + 0.45 * a; rough = 0.6; }
	float m = smoothstep(0.25, 0.75, wn.y + (fbm(wp.xz * 2.4 + wp.y) - 0.5) * 1.5 - 0.25) * moss * mossy; col = mix(col, srgb(g_moss) * (0.6 + 0.7 * fbm(wp.xz * 12.0)), m); rough = mix(rough, 1.0, m); metal *= 1.0 - m;
	if (g_snow > 0.0 && COLOR.a > 0.9) { float sn = g_snow * smoothstep(0.30, 0.72, wn.y + (fbm(wp.xz * 3.1 + wp.y) - 0.5) * 0.7) * (s == 5 ? 0.0 : 1.0) * (moss > 0.0 || s == 2 || s == 6 ? 1.0 : 0.6); col = mix(col, vec3(0.70, 0.77, 0.86), sn); rough = mix(rough, 0.8, sn); metal *= 1.0 - sn; }
	float foot = grounded * (1.0 - smoothstep(-0.05, 0.55, lp.y)); col *= 1.0 - 0.45 * foot; AO = 1.0 - 0.4 * foot; AO_LIGHT_AFFECT = 0.25;
	float own = clamp(1.0 - COLOR.a, 0.0, 1.0); if (s == 11) own *= 1.0 - smoothstep(0.24, 0.42, dot(g_sky, vec3(0.33))); if (own > 0.01) EMISSION += srgb(max(COLOR.rgb, vec3(0.0))) * own * 7.0 * (1.0 - flicker + flicker * sin(g_time * 7.0 + wp.x * 3.0) * sin(g_time * 11.3 + wp.z));
	if (g_wet > 0.0) { float k = g_wet * (s == 5 ? 0.25 : 1.0) * (0.45 + 0.55 * smoothstep(-0.2, 0.7, wn.y)); col *= 1.0 - 0.26 * k; rough = mix(rough, 0.30, k * 0.75); spec = mix(spec, 0.5, k); }
	if (g_aurora > 0.01) EMISSION += col * aurora_at(wp.xz, g_time) * 0.4 * smoothstep(0.0, 0.8, wn.y);
	ALBEDO = col * shade; ROUGHNESS = rough; METALLIC = metal; SPECULAR = spec;
}
