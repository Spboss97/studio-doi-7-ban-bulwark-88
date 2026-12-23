// Shared by every shader: noise, colours, the wind, and the window that opens in tall things standing before the hero.
global uniform vec3 hero_pos;
global uniform vec3 cam_pos;
global uniform vec3 g_dark; global uniform vec3 g_mid; global uniform vec3 g_cool; global uniform vec3 g_dry; global uniform vec3 g_moss;   // the colours of the land (biome.gd)
global uniform float g_snow; global uniform float g_wind; global uniform float g_see;   // g_see: how wide he looks through the leaves, wider in a fight

global uniform float g_time;   // not TIME: whatever uses TIME counts as moving, and every lamp near it would draw its shadows anew in every frame
global uniform vec3 g_sky; global uniform float g_wet; global uniform float g_rain; global uniform float g_cloud; global uniform float g_stars; global uniform float g_aurora;   // the weather (heaven.gd)

vec3 srgb(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
// Noise is reckoned once (tuyen/nhieu.gd) and only looked up here: g_grain holds one grain per unit (r: this layer, g: the layer above it), g_noise the sum of four octaves, 64 units wide.
global uniform sampler2D g_grain : repeat_enable, filter_nearest; global uniform sampler2D g_noise : repeat_enable, filter_linear_mipmap;
float vnoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); vec4 q = textureGather(g_grain, (i + 1.0) / 256.0, 0); return mix(mix(q.w, q.z, f.x), mix(q.x, q.y, f.x), f.y); }
float fbm(vec2 p) { return texture(g_noise, p * 0.015625).r; }

// Shadows of clouds that drift over the land: 1 in the sun, less under a cloud.
float cloud_shade(vec2 p, float t) { if (g_cloud < 0.01) return 1.0; vec2 q = p * 0.062 - vec2(t * 0.045, t * 0.012) * (0.6 + 0.4 * g_wind); float c = vnoise(q) * 0.62 + vnoise(q * 2.3 + 5.0) * 0.38; return 1.0 - g_cloud * smoothstep(0.44, 0.66, c); }
// Rings where drops of rain fall on water.
float drops(vec2 p, float t) { float s = 0.0; for (int i = 0; i < 2; i++) { vec2 q = p * (3.1 + float(i) * 1.4) + float(i) * 11.0, c = floor(q); float h = hash2(c + 1.7), age = fract(t * 1.15 + h * 9.0); vec2 o = fract(q) - 0.5 - (vec2(hash2(c + 3.0), hash2(c + 9.0)) - 0.5) * 0.4; float r = length(o) - age * 0.42; s += sin(r * 46.0) * (1.0 - smoothstep(0.0, 0.09, abs(r))) * (1.0 - age); } return s; }
vec2 drops_slope(vec2 p, float t) { float e = 0.02, a = drops(p, t); return vec2(a - drops(p + vec2(e, 0.0), t), a - drops(p + vec2(0.0, e), t)) * g_rain; }
vec3 aurora_at(vec2 p, float t) { float b = fbm(vec2(p.x * 0.075 + t * 0.020, p.y * 0.13 - t * 0.055)); return mix(vec3(0.10, 0.95, 0.55), vec3(0.52, 0.22, 1.0), smoothstep(0.38, 0.66, vnoise(p * 0.06 + t * 0.05))) * smoothstep(0.44, 0.72, b) * g_aurora; }

// Which way and how hard the wind leans things at a place: long gusts that travel over the land, with a small tremble.
vec2 wind_at(vec2 p, float t) { float gust = vnoise(p * 0.16 - vec2(t * 0.55, t * 0.12)); float small = sin(t * 2.6 + p.x * 1.7 + p.y * 2.3) * 0.5 + sin(t * 4.3 + p.x * 3.1) * 0.25; return g_wind * vec2(0.92, 0.38) * (gust * gust * 1.25 + small * 0.16 * (0.4 + gust)); }

// 1 where a thing stands between the camera and the hero. The shadow pass looks from the lamp, so shadows stay whole.
float before_hero(vec3 wp, vec3 eye) {
	if (distance(eye, cam_pos) > 0.6) return 0.0;
	vec3 aim = hero_pos + vec3(0.0, 0.95, 0.0), ab = aim - cam_pos; float l = length(ab), t = dot(wp - cam_pos, ab) / l;
	float d = length(wp - cam_pos - ab / l * t);
	return (1.0 - smoothstep(0.75 * g_see, 1.7 * g_see, d)) * smoothstep(0.7, 1.3, l - t);
}
float bayer(vec2 p) { ivec2 q = ivec2(p) % 4; int m[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 }; return (float(m[q.x + q.y * 4]) + 0.5) / 16.0; }

// The colours of the grass, the same for the ground under it and for every blade, so the two never part.
vec3 grass_low(vec2 p) { return mix(srgb(g_dark), srgb(mix(g_dark, g_dry, 0.12)), smoothstep(0.35, 0.7, fbm(p * 0.22))); }
vec3 grass_top(vec2 p) { float dry = smoothstep(0.45, 0.72, fbm(p * 0.22)); float cool = smoothstep(0.4, 0.75, fbm(p * 0.17 + 40.0)); return mix(mix(srgb(g_mid), srgb(g_cool), cool), srgb(g_dry), dry * 0.65); }
