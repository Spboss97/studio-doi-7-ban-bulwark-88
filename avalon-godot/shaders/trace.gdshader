shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// Rings on water and footprints (scripts/traces.gd). INSTANCE_CUSTOM: born (part of 64 seconds), life in seconds, kind: 0 ring, 1 boot in snow, 2 boot in mud, 3 paw in snow, 4 paw in mud.
uniform float now = 0.0;
varying flat float k; varying flat float kind; varying flat float life;
void vertex() { life = INSTANCE_CUSTOM.y; k = clamp(fract(now - INSTANCE_CUSTOM.x) * 64.0 / max(life, 0.01), 0.0, 1.0); kind = INSTANCE_CUSTOM.z; if (kind < 0.5) VERTEX.xz *= 0.25 + 0.75 * sqrt(k); }
void fragment() {
	vec2 d = (UV - 0.5) * 2.0; float a = 0.0; vec3 c = vec3(0.0); float fade = 1.0 - smoothstep(0.55, 1.0, k); float r = length(d);
	if (kind < 0.5) { a = (smoothstep(0.66, 0.82, r) * smoothstep(1.0, 0.86, r) + 0.6 * smoothstep(0.30, 0.44, r) * smoothstep(0.62, 0.48, r)) * 0.85 * (1.0 - k); c = vec3(0.80, 0.90, 0.95); ROUGHNESS = 0.15; }
	else {
		if (kind < 2.5) a = clamp(smoothstep(1.0, 0.72, length(vec2(d.x * 1.55, (d.y - 0.30) * 1.55))) + smoothstep(1.0, 0.7, length(vec2(d.x * 1.9, (d.y + 0.55) * 2.4))), 0.0, 1.0);
		else { a = smoothstep(1.0, 0.7, length(vec2(d.x * 1.7, (d.y + 0.30) * 2.0))); for (int i = 0; i < 4; i++) { float x = (float(i) - 1.5) * 0.42; a = max(a, smoothstep(1.0, 0.6, length(vec2((d.x - x) * 5.0, (d.y - 0.62 + abs(x) * 0.45) * 3.6)))); } }
		bool snow = kind < 1.5 || (kind > 2.5 && kind < 3.5); float lip = smoothstep(0.02, 0.5, a) * smoothstep(1.0, 0.6, a); c = snow ? mix(vec3(0.13, 0.20, 0.34), vec3(0.95, 0.98, 1.0), lip * 0.8) : vec3(0.09, 0.06, 0.04); a *= (snow ? 0.80 : 0.72) * fade; ROUGHNESS = snow ? 0.9 : 0.35;
	}
	ALBEDO = c; ALPHA = a; SPECULAR = 0.3;
}
