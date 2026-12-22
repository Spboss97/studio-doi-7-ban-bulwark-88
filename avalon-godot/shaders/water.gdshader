// Layer 3: water. It knows how deep it is from the height of the land, so the shore, the waves and the colour follow the real bank.
shader_type spatial;
render_mode cull_back, depth_draw_opaque;
#include "common.gdshaderinc"
uniform sampler2D land : filter_linear, repeat_disable;
uniform vec4 area; // x0, z0, width, depth
uniform float level;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float waves(vec2 p, float t) { return fbm(p * 1.5 + vec2(-t * 0.10, t * 0.22)) * 0.6 + fbm(p * 3.4 + vec2(t * 0.16, t * 0.24)) * 0.4; }
void fragment() {
	vec2 p = wp.xz; float t = TIME, deep = level - texture(land, (p - area.xy) / area.zw).r;
	if (deep < -0.02) discard;
	float e = 0.07, h = waves(p, t); vec2 slope = vec2(h - waves(p + vec2(e, 0.0), t), h - waves(p + vec2(0.0, e), t)) / e;
	float hd = distance(p, hero_pos.xz), inwater = step(hero_pos.y, level + 0.04); // rings round the hero's legs
	float ring = sin(hd * 17.0 - t * 9.0) * exp(-hd * 1.7) * inwater; slope += normalize(p - hero_pos.xz + 0.001) * ring * 0.9;
	float d = smoothstep(0.0, 0.95, deep);
	vec3 col = mix(srgb(vec3(0.42, 0.47, 0.36)), srgb(vec3(0.08, 0.21, 0.23)), d); col = mix(col, srgb(vec3(0.16, 0.35, 0.33)), smoothstep(0.5, 0.75, fbm(p * 0.35 + t * 0.02)) * 0.45 * d);
	float edge = deep + (fbm(p * 2.2) - 0.5) * 0.12; float roll = fract(edge * 2.4 + t * 0.16);
	float foam = (smoothstep(0.80, 0.94, roll) * (1.0 - smoothstep(0.94, 1.0, roll))) * (1.0 - smoothstep(0.10, 0.75, deep)) * smoothstep(0.42, 0.62, fbm(p * 1.9 + t * 0.1));
	foam = max(foam, (1.0 - smoothstep(0.0, 0.04, edge)) * 0.30); foam = max(foam, smoothstep(0.35, 0.8, ring) * 0.5);
	foam *= 0.55; ALBEDO = mix(col, srgb(vec3(0.66, 0.74, 0.70)), foam * 0.8);
	ALPHA = clamp(mix(0.30, 0.93, smoothstep(0.0, 0.7, deep)) + foam * 0.5, 0.0, 1.0) * smoothstep(-0.02, 0.03, deep);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(slope.x * 0.22, 1.0, slope.y * 0.22)), 0.0)).xyz);
	ROUGHNESS = mix(0.09, 0.6, foam); SPECULAR = 0.55; METALLIC = 0.0;
}
