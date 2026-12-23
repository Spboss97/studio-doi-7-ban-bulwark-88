// Shared by every shader: noise, colours, the wind, and the window that opens in tall things standing before the hero.
global uniform vec3 hero_pos;
global uniform vec3 cam_pos;
global uniform vec3 g_dark; global uniform vec3 g_mid; global uniform vec3 g_cool; global uniform vec3 g_dry; global uniform vec3 g_moss;   // the colours of the land (biome.gd)
global uniform float g_snow; global uniform float g_wind;

vec3 srgb(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = mat2(vec2(1.6, 1.2), vec2(-1.2, 1.6)) * p + 7.3; a *= 0.5; } return s / 0.9375; }

// Which way and how hard the wind leans things at a place: long gusts that travel over the land, with a small tremble.
vec2 wind_at(vec2 p, float t) { float gust = vnoise(p * 0.16 - vec2(t * 0.55, t * 0.12)); float small = sin(t * 2.6 + p.x * 1.7 + p.y * 2.3) * 0.5 + sin(t * 4.3 + p.x * 3.1) * 0.25; return g_wind * vec2(0.92, 0.38) * (gust * gust * 1.25 + small * 0.16 * (0.4 + gust)); }

// 1 where a thing stands between the camera and the hero. The shadow pass looks from the lamp, so shadows stay whole.
float before_hero(vec3 wp, vec3 eye) {
	if (distance(eye, cam_pos) > 0.6) return 0.0;
	vec3 aim = hero_pos + vec3(0.0, 0.95, 0.0), ab = aim - cam_pos; float l = length(ab), t = dot(wp - cam_pos, ab) / l;
	float d = length(wp - cam_pos - ab / l * t);
	return (1.0 - smoothstep(0.75, 1.7, d)) * smoothstep(0.7, 1.3, l - t);
}
float bayer(vec2 p) { ivec2 q = ivec2(p) % 4; int m[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 }; return (float(m[q.x + q.y * 4]) + 0.5) / 16.0; }

// The colours of the grass, the same for the ground under it and for every blade, so the two never part.
vec3 grass_low(vec2 p) { return mix(srgb(g_dark), srgb(mix(g_dark, g_dry, 0.12)), smoothstep(0.35, 0.7, fbm(p * 0.22))); }
vec3 grass_top(vec2 p) { float dry = smoothstep(0.45, 0.72, fbm(p * 0.22)); float cool = smoothstep(0.4, 0.75, fbm(p * 0.17 + 40.0)); return mix(mix(srgb(g_mid), srgb(g_cool), cool), srgb(g_dry), dry * 0.65); }
