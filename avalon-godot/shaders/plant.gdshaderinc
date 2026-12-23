// Layers 2 and 5: everything that grows. Colour alpha = how loose the point is: 0 at the root, 1 at the tip. The foot never moves.
#include "common.gdshaderinc"
uniform float grassy = 0.0;   // 1: takes its colours from the land
uniform float sway = 0.35;    // metres at the tip in a strong gust
uniform float push = 1.0;     // bends away from the hero
uniform float lucent = 0.45;
varying vec3 wp; varying vec3 root; varying float up; varying float shade; varying flat float tint; varying flat vec3 low; varying flat vec3 top;   // the colours of a tuft are the same all over it: reckoned once, not for every dot
void vertex() {
	up = NORMAL.y; root = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float loose = COLOR.a, lean = loose * loose;
	vec2 w = wind_at(mix(root.xz, VERTEX.xz, 0.5), g_time) * sway; VERTEX.xz += w * lean; VERTEX.y -= dot(w, w) * 0.45 * lean;
	vec2 away = root.xz - hero_pos.xz; float near = (1.0 - smoothstep(0.15, 0.85, length(away))) * push * step(abs(root.y - hero_pos.y), 0.8);
	VERTEX.xz += normalize(away + 0.0001) * near * 0.42 * loose; VERTEX.y -= near * 0.28 * loose; wp = VERTEX; shade = cloud_shade(wp.xz, g_time);
	tint = hash2(floor(root.xz * 37.0)); if (grassy > 0.5) { low = grass_low(root.xz) * 0.72; top = grass_top(root.xz) * (0.8 + 0.45 * tint); }
}
void fragment() {
#ifdef WINDOW
	if (before_hero(wp, CAMERA_POSITION_WORLD) * 1.08 > bayer(FRAGCOORD.xy)) discard;
#endif
	vec3 col = srgb(COLOR.rgb);
	if (grassy > 0.5) col = mix(low, top, smoothstep(0.0, 1.0, COLOR.a)) * mix(vec3(1.0), COLOR.rgb * 2.0, 0.6);
	else col *= 0.86 + 0.28 * tint;
	if (g_snow > 0.0) { float s = g_snow * (grassy > 0.5 ? smoothstep(0.35 + 0.4 * (1.0 - g_snow), 1.0, COLOR.a) * 0.75 : smoothstep(0.15, 0.75, abs(up) + (hash2(floor(wp.xz * 9.0)) - 0.5) * 0.5) * 0.82); col = mix(col, vec3(0.70, 0.77, 0.86), s); }
	col *= shade * (1.0 - 0.14 * g_wet); if (g_aurora > 0.01) EMISSION = col * aurora_at(wp.xz, g_time) * 0.5;
	ALBEDO = col; ROUGHNESS = mix(0.85, 0.48, g_wet); SPECULAR = mix(0.2, 0.42, g_wet); BACKLIGHT = col * lucent;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
