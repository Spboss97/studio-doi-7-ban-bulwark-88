// The sea at the foot of the dark castle: long swells, small waves, foam where it breaks on the cliff (UV2.x of the plane is not needed: the cliff's outline comes as a picture of distances).
shader_type spatial;
render_mode cull_disabled;
#include "common.gdshaderinc"
uniform sampler2D shore : filter_linear, repeat_disable;   // r: metres to the cliff / 16
uniform vec4 area = vec4(-48.0, -48.0, 96.0, 96.0);
uniform vec3 sun_way = vec3(0.0, 0.42, -0.9);
uniform vec3 deepc = vec3(0.008, 0.016, 0.034); uniform vec3 lit = vec3(0.030, 0.062, 0.085);
varying vec3 wp;
float swell(vec2 p, float t) { return sin(p.x * 0.11 + p.y * 0.20 + t * 0.8) * 0.36 + sin(p.x * -0.17 + p.y * 0.13 + t * 0.63) * 0.28 + sin(p.y * 0.46 + p.x * 0.08 + t * 1.25) * 0.12; }
float ripple(vec2 p, float t) { return fbm(p * 0.9 + vec2(t * 0.42, t * 0.30)) * 0.55 + fbm(p * 2.3 - vec2(t * 0.55, t * 0.22)) * 0.30 + fbm(p * 5.7 + vec2(t * 0.8, -t * 0.6)) * 0.12; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += swell(wp.xz, g_time); }
void fragment() {
	vec2 p = wp.xz; float t = g_time, e = 0.30; float away = length(CAMERA_POSITION_WORLD - wp); float calm = 1.0 / (1.0 + away * 0.012);
	float h0 = swell(p, t) + ripple(p, t), hx = swell(p + vec2(e, 0.0), t) + ripple(p + vec2(e, 0.0), t), hz = swell(p + vec2(0.0, e), t) + ripple(p + vec2(0.0, e), t); vec3 n = normalize(vec3((h0 - hx) / e * calm, 1.0, (h0 - hz) / e * calm));
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp), s = normalize(sun_way); float fr = 0.03 + 0.97 * pow(1.0 - max(dot(n, v), 0.0), 5.0); vec3 r = reflect(-v, n); r.y = abs(r.y);
	vec3 sky = mix(vec3(0.30, 0.085, 0.085), vec3(0.018, 0.018, 0.045), smoothstep(0.0, 0.5, r.y)); sky += vec3(1.8, 0.72, 0.42) * pow(max(dot(r, s), 0.0), 70.0) + vec3(0.5, 0.16, 0.10) * pow(max(dot(r, s), 0.0), 9.0);
	vec3 col = mix(deepc, lit, smoothstep(0.2, 1.3, h0)); col = mix(col, sky, clamp(fr, 0.0, 0.85));
	vec2 uv = (p - area.xy) / area.zw; float d = 16.0; if (uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) d = texture(shore, uv).r * 16.0;
	float lace = fbm(p * 1.9 + vec2(t * 0.15, -t * 0.1)), wave = 0.5 + 0.5 * sin(d * 1.6 - t * 1.1 + lace * 5.0); float foam = smoothstep(3.2, 0.2, d) * smoothstep(0.34, 0.62, lace + 0.25 * wave) + smoothstep(6.5, 1.5, d) * smoothstep(0.80, 1.0, wave) * smoothstep(0.42, 0.62, lace) * 0.7; foam += smoothstep(0.66, 0.80, fbm(p * 0.35 + vec2(t * 0.05)) * 0.4 + lace * 0.5 + h0 * 0.10) * 0.35;
	col = mix(col, vec3(0.42, 0.47, 0.56), clamp(foam, 0.0, 1.0) * 0.8); ALBEDO = vec3(0.0); EMISSION = col; ROUGHNESS = 1.0; SPECULAR = 0.0; NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
