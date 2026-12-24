shader_type canvas_item;
// The map of a land, drawn like ink on parchment from the heights and the roads themselves (scripts/chart.gd). Sharp at every size.
uniform sampler2D hs : filter_linear, repeat_disable;      // heights
uniform sampler2D road : filter_linear, repeat_disable;    // how trodden
uniform sampler2D room : filter_linear, repeat_disable;    // how far the nearest thing is that stops him
uniform vec4 land;        // corner and size of the land in metres
uniform vec4 room_at;     // the same of the room
uniform vec4 view;        // corner and size of what is shown, in metres
uniform vec4 edge;        // the part he may use: corner and size
uniform vec3 tint = vec3(0.60, 0.62, 0.40);
uniform vec3 wet = vec3(0.30, 0.44, 0.50);
uniform bool round_ = false;
float dot2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
float wave(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dot2(i), dot2(i + vec2(1, 0)), f.x), mix(dot2(i + vec2(0, 1)), dot2(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = view.xy + UV * view.zw; float px = max(fwidth(p.x), 0.001); vec2 u = (p - land.xy) / land.zw; float h = texture(hs, u).r;
	float e = 0.35; float slope = (texture(hs, u + vec2(e, e) / land.zw).r - texture(hs, u - vec2(e, e) / land.zw).r);
	float grain = wave(p * 1.1) * 0.6 + wave(p * 4.7) * 0.4; vec3 paper = vec3(0.80, 0.70, 0.52) * (0.86 + 0.20 * grain); vec3 c = mix(paper, tint * (0.80 + 0.34 * grain), 0.62);
	c = mix(c, vec3(0.86, 0.75, 0.54), smoothstep(0.25, 0.65, texture(road, u).r) * 0.85);
	c *= 1.0 + clamp(-slope * 0.55, -0.35, 0.30);
	float rock = smoothstep(0.60, 0.80, h); float lines = smoothstep(0.35, 0.65, abs(fract((p.x + p.y) * 1.6 + grain * 0.6) - 0.5) * 2.0); c = mix(c, mix(vec3(0.42, 0.36, 0.30), vec3(0.52, 0.45, 0.37), lines), rock * 0.85);
	float shore = -0.35; float w = smoothstep(shore + 0.03, shore - 0.05, h); float deep = smoothstep(shore, shore - 0.7, h); float ring = smoothstep(0.6, 1.0, sin((h - shore) * 26.0)) * (1.0 - deep); c = mix(c, wet * (1.12 - 0.38 * deep) + 0.10 * ring, w); c = mix(c, vec3(0.16, 0.17, 0.17), (1.0 - smoothstep(0.0, 0.07, abs(h - shore))) * 0.55);
	float r = texture(room, (p - room_at.xy) / room_at.zw).r; float thing = (1.0 - smoothstep(0.05, 0.05 + max(px, 0.14), r)) * (1.0 - w) * (1.0 - rock); c = mix(c, vec3(0.30, 0.24, 0.18), thing * 0.80);
	vec2 q = abs(p - edge.xy - edge.zw * 0.5) - edge.zw * 0.5; float out_ = length(max(q, 0.0)); c = mix(c, paper * 0.62, smoothstep(0.0, 1.6, out_) * 0.88);
	float a = 1.0; if (round_) { float d = length(UV - 0.5) * 2.0; float f = fwidth(d); a = 1.0 - smoothstep(1.0 - f, 1.0, d); c *= 1.0 - 0.45 * smoothstep(0.78, 1.0, d); c = mix(c, vec3(0.70, 0.54, 0.30), smoothstep(0.945 - f, 0.95, d)); c = mix(c, vec3(0.10, 0.08, 0.06), smoothstep(0.985 - f, 0.985, d)); }
	COLOR = vec4(c, a);
}
