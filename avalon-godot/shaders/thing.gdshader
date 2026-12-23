// Layers 4 to 6: made things and the hero. UV2.x says the stuff: 0 wood 1 stone 2 cloth 3 metal 4 bark 5 skin 6 straw 7 leather. Colour alpha = 1 - its own light.
shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
uniform float window = 0.0;
uniform float grounded = 1.0;  // darker towards the foot, where little light comes in
uniform float mossy = 0.0;
uniform float flicker = 0.12;
varying vec3 lp; varying vec3 wp; varying float stuff; varying vec3 wn; varying float shade;
void vertex() { lp = VERTEX; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; stuff = UV2.x; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); shade = cloud_shade(wp.xz, g_time); }
void fragment() {
	if (window > 0.0 && before_hero(wp, CAMERA_POSITION_WORLD) * 1.08 > bayer(FRAGCOORD.xy)) discard;
	vec3 col = srgb(COLOR.rgb); int s = int(stuff + 0.5); float rough = 0.85, metal = 0.0, spec = 0.3, moss = 0.0;
	if (s == 0) { float g = fbm(vec2(UV.x * 1.6, UV.y * 26.0)), k = fbm(vec2(UV.x * 0.9 + 9.0, UV.y * 60.0)); col *= 0.62 + 0.62 * g; col *= 1.0 - 0.45 * smoothstep(0.62, 0.74, k); rough = 0.8; moss = 0.25; }
	else if (s == 1) { float a = fbm(lp.xy * 2.3 + lp.zx * 1.7), b = fbm(lp.xz * 9.0 + lp.y * 7.0); col *= 0.66 + 0.45 * a + 0.28 * b; col *= 1.0 - 0.3 * smoothstep(0.66, 0.72, fbm(lp.xy * 4.0 + lp.z * 3.0)); moss = 0.7; }
	else if (s == 2) { float a = fbm(UV * 1.4), weave = 0.5 + 0.5 * sin(UV.x * 170.0) * sin(UV.y * 170.0); col *= 0.72 + 0.42 * a + 0.05 * weave; col = mix(col, col * vec3(0.62, 0.56, 0.44), smoothstep(0.55, 0.8, fbm(UV * 2.6 + 5.0)) * 0.55); BACKLIGHT = col * 0.25; rough = 0.95; spec = 0.12; }
	else if (s == 3) { float a = fbm(lp.xy * 7.0 + lp.z * 5.0); col *= 0.75 + 0.4 * a; metal = 0.75; rough = 0.38 + 0.3 * a; spec = 0.5; }
	else if (s == 4) { float r = fbm(vec2(UV.x * 1.3, UV.y * 7.0)), k = fbm(vec2(UV.x * 2.6 + 3.0, UV.y * 17.0)); col *= 0.45 + 0.75 * r; col *= 1.0 - 0.5 * smoothstep(0.52, 0.66, k); rough = 0.95; moss = 0.8; }
	else if (s == 5) { rough = 0.65; spec = 0.2; EMISSION = col * vec3(0.20, 0.14, 0.11); }
	else if (s == 6) { float g = fbm(vec2(UV.x * 1.6, UV.y * 75.0)); col *= 0.35 + 1.1 * g; rough = 1.0; }
	else { float a = fbm(lp.xy * 11.0 + lp.z * 9.0); col *= 0.75 + 0.45 * a; rough = 0.6; }
	float m = smoothstep(0.25, 0.75, wn.y + (fbm(wp.xz * 2.4 + wp.y) - 0.5) * 1.5 - 0.25) * moss * mossy; col = mix(col, srgb(g_moss) * (0.6 + 0.7 * fbm(wp.xz * 12.0)), m); rough = mix(rough, 1.0, m); metal *= 1.0 - m;
	if (g_snow > 0.0 && COLOR.a > 0.9) { float sn = g_snow * smoothstep(0.30, 0.72, wn.y + (fbm(wp.xz * 3.1 + wp.y) - 0.5) * 0.7) * (s == 5 ? 0.0 : 1.0) * (moss > 0.0 || s == 2 || s == 6 ? 1.0 : 0.6); col = mix(col, vec3(0.70, 0.77, 0.86), sn); rough = mix(rough, 0.8, sn); metal *= 1.0 - sn; }
	float foot = grounded * (1.0 - smoothstep(-0.05, 0.55, lp.y)); col *= 1.0 - 0.45 * foot; AO = 1.0 - 0.4 * foot; AO_LIGHT_AFFECT = 0.25;
	float own = 1.0 - COLOR.a; if (own > 0.01) EMISSION += srgb(COLOR.rgb) * own * 7.0 * (1.0 - flicker + flicker * sin(g_time * 7.0 + wp.x * 3.0) * sin(g_time * 11.3 + wp.z));
	if (g_wet > 0.0) { float k = g_wet * (s == 5 ? 0.25 : 1.0) * (0.45 + 0.55 * smoothstep(-0.2, 0.7, wn.y)); col *= 1.0 - 0.26 * k; rough = mix(rough, 0.30, k * 0.75); spec = mix(spec, 0.5, k); }
	if (g_aurora > 0.01) EMISSION += col * aurora_at(wp.xz, g_time) * 0.4 * smoothstep(0.0, 0.8, wn.y);
	ALBEDO = col * shade; ROUGHNESS = rough; METALLIC = metal; SPECULAR = spec;
}
