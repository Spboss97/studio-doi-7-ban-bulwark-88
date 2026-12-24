// Layer 3: water. It knows how deep it is from the height of the land, so the shore, the waves and the colour follow the real bank.
shader_type spatial;
render_mode cull_back, depth_draw_opaque;
#include "common.gdshaderinc"
uniform sampler2D land : filter_linear, repeat_disable;
uniform vec4 area; // x0, z0, width, depth
uniform float level;
uniform vec3 shallow = vec3(0.42, 0.47, 0.36); uniform vec3 deepc = vec3(0.08, 0.21, 0.23); uniform vec3 middle = vec3(0.16, 0.35, 0.33); uniform vec3 foamc = vec3(0.66, 0.74, 0.70);
uniform float lava = 0.0; uniform float ice = 0.0; uniform float surf = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float waves(vec2 p, float t) { return fbm(p * 1.5 + vec2(-t * 0.10, t * 0.22)) * 0.6 + fbm(p * 3.4 + vec2(t * 0.16, t * 0.24)) * 0.4; }
void fragment() {
	vec2 p = wp.xz; float t = TIME, deep = level - texture(land, (p - area.xy) / area.zw).r;
	if (deep < -0.02) discard;
	float e = 0.07, h = waves(p, t); vec2 slope = vec2(h - waves(p + vec2(e, 0.0), t), h - waves(p + vec2(0.0, e), t)) / e;
	float hd = distance(p, hero_pos.xz), inwater = step(hero_pos.y, level + 0.04); // rings round the hero's legs
	float ring = sin(hd * 17.0 - t * 9.0) * exp(-hd * 1.7) * inwater; slope += normalize(p - hero_pos.xz + 0.001) * ring * 0.9;
	if (g_rain > 0.01) slope += drops_slope(p, t) * 3.0;
	float d = smoothstep(0.0, 0.95, deep);
	vec3 col = mix(srgb(shallow), srgb(deepc), d); col = mix(col, srgb(middle), smoothstep(0.5, 0.75, fbm(p * 0.35 + t * 0.02)) * 0.45 * d);
	float edge = deep + (fbm(p * 2.2) - 0.5) * 0.12; float roll = fract(edge * 2.4 + t * 0.16);
	float foam = (smoothstep(0.80, 0.94, roll) * (1.0 - smoothstep(0.94, 1.0, roll))) * (1.0 - smoothstep(0.10, 0.75, deep)) * smoothstep(0.42, 0.62, fbm(p * 1.9 + t * 0.1));
	foam = max(foam, (1.0 - smoothstep(0.0, 0.04, edge)) * 0.30); foam = max(foam, smoothstep(0.35, 0.8, ring) * 0.5);
	if (surf > 0.0) { // the sea: long waves come in one after another, break, and run out on the sand
		float away = deep + (fbm(p * vec2(0.22, 0.10) + 5.0) - 0.5) * 0.55, near = 1.0 - smoothstep(0.55, 1.45, deep); float w = fract(away * 1.25 + t * 0.11), crest = smoothstep(0.62, 0.93, w) * (1.0 - smoothstep(0.955, 1.0, w)); float lace = smoothstep(0.30, 0.62, fbm(p * 2.6 + vec2(0.0, t * 0.25)) + crest * 0.30);
		foam = max(foam, surf * near * crest * lace * 1.5); foam = max(foam, surf * (1.0 - smoothstep(0.02, 0.16, deep + (fbm(p * 1.6 + t * 0.07) - 0.5) * 0.16)) * 0.9); slope.y += surf * near * (crest - 0.3) * 1.1; col = mix(col, srgb(shallow), surf * near * smoothstep(0.35, 0.85, w) * 0.45); }
	foam *= 0.55 + 0.4 * surf; ALBEDO = mix(col, srgb(foamc), foam * 0.8);
	ALPHA = clamp(mix(0.22, 0.92, smoothstep(0.0, 0.85, deep)) + foam * 0.5, 0.0, 1.0) * smoothstep(-0.02, 0.03, deep);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(slope.x * 0.22, 1.0, slope.y * 0.22)), 0.0)).xyz);
	if (ice > 0.0) { // a shelf of ice along the banks and floes further out
		vec2 q = p * 0.75 + vec2(t * 0.012, 0.0); float floe = fbm(q) + 0.34 * (1.0 - smoothstep(0.15, 0.75, deep)); float s = smoothstep(0.60, 0.63, floe), rim = s * (1.0 - smoothstep(0.63, 0.68, floe)), crk = 1.0 - smoothstep(0.0, 0.03, abs(fbm(p * 1.3 + 9.0) - 0.5));
		vec3 ic = mix(vec3(0.42, 0.62, 0.74), vec3(0.80, 0.89, 0.95), smoothstep(0.3, 0.75, fbm(p * 2.0))) * (1.0 - 0.25 * crk) + rim * 0.12; ALBEDO = mix(ALBEDO, ic, s); ALPHA = mix(ALPHA, 0.97 * smoothstep(-0.02, 0.03, deep), s); foam = max(foam, s * 0.4); }
	if (lava > 0.0) { // slow crust with fire in its cracks
		vec2 q = p * 0.8 + vec2(t * 0.03, t * 0.05); q += (vec2(fbm(p * 0.7 + t * 0.03), fbm(p * 0.7 + 40.0 - t * 0.02)) - 0.5) * 1.6; float c1 = abs(fbm(q) - 0.5), c2 = abs(fbm(q * 2.3 + 7.0) - 0.5); float hot = max(1.0 - smoothstep(0.0, 0.10, c1), 0.7 * (1.0 - smoothstep(0.0, 0.06, c2))); hot = max(hot, 0.85 * (1.0 - smoothstep(0.02, 0.16, deep))); hot *= 0.8 + 0.2 * sin(t * 1.3 + p.x);
		ALBEDO = mix(srgb(foamc), srgb(middle), hot); EMISSION = mix(srgb(deepc) * 0.35, mix(srgb(middle), srgb(shallow), hot * hot), hot) * mix(0.25, 2.6, hot); ALPHA = smoothstep(-0.02, 0.03, deep); foam = 1.0; }
	if (lava < 0.5) { ALBEDO *= cloud_shade(p, t); vec3 up = normalize(vec3(slope.x * 0.22, 1.0, slope.y * 0.22)); float graze = pow(1.0 - clamp(dot(normalize(CAMERA_POSITION_WORLD - wp), up), 0.0, 1.0), 3.0); EMISSION += srgb(g_sky) * (0.02 + 1.3 * graze) * (0.40 + 0.70 * smoothstep(0.38, 0.70, fbm(p * vec2(0.55, 1.5) + slope * 0.35 + t * 0.03))) * smoothstep(0.0, 0.30, deep) * (1.0 - foam) * 0.8;   // the sky lies on it in broken bands
		if (g_stars > 0.01) { vec2 q = p * 1.7, c = floor(q); float h = hash2(c + 5.0); vec2 o = fract(q) - 0.5 - (vec2(hash2(c + 2.0), hash2(c + 8.0)) - 0.5) * 0.7 + slope * 0.05; float st = step(0.62, h) * (1.0 - smoothstep(0.015, 0.05, length(o))) * (0.45 + 0.55 * sin(t * (1.0 + h * 2.0) + h * 40.0)); EMISSION += vec3(0.75, 0.85, 1.0) * max(st, 0.0) * g_stars * smoothstep(0.15, 0.4, deep) * (1.0 - foam) * 0.9; }   // stars in the still water
		if (g_aurora > 0.01) EMISSION += aurora_at(p * 1.3 + slope * 0.6, t) * 0.22; }
	ROUGHNESS = mix(0.09, 0.6, foam); SPECULAR = 0.55; METALLIC = 0.0;
}
