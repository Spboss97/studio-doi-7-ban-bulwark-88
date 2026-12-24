shader_type spatial;
// The shell of a creature's egg (egg.gd): one look for each of the six small kinds, in the colours of its clan. Cracks run along the borders of the same pieces into which it will break.
#include "common.gdshaderinc"
uniform int kind = 0;                 // 0 wolf 1 crow 2 toad 3 bat 4 wisp 5 spider
uniform vec3 deep : source_color = vec3(0.2); uniform vec3 pale : source_color = vec3(0.6); uniform vec3 tint : source_color = vec3(0.5, 0.8, 1.0);
uniform vec3 seeds[14];               // where the middle of every piece lies
uniform float crack = 0.0;            // 0 whole, 1 it bursts
uniform float warm = 0.0;             // how far it is hatched: the life in it shines through
uniform vec3 half_ = vec3(0.2);       // half its size, to find the direction again
varying vec3 dir; varying vec3 wp;
void vertex() { dir = normalize(VERTEX / half_); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float tri(vec3 d, float s) { vec3 a = abs(d); a /= a.x + a.y + a.z; return fbm(d.yz * s + 3.0) * a.x + fbm(d.xz * s + 11.0) * a.y + fbm(d.xy * s + 23.0) * a.z; }
void fragment() {
	vec3 d = normalize(dir); float n1 = tri(d, 2.2), n2 = tri(d, 7.0), n3 = tri(d, 19.0), beat = 0.5 + 0.5 * sin(g_time * (2.2 + 5.0 * crack)), rough = 0.6, spec = 0.4; vec3 col = mix(deep, pale, smoothstep(0.30, 0.68, n1)), own = vec3(0.0);
	float round_ = atan(d.x, d.z), up = acos(clamp(d.y, -1.0, 1.0));
	if (kind == 0) {        // grey stone with strokes like fur, and a belt of claws in the colour of the clan
		float fur = fbm(vec2(round_ * 9.0 + n1 * 3.0, up * 2.2)); col *= 0.62 + 0.75 * fur; float saw = abs(fract(round_ * 1.432) - 0.5) * 2.0, y = up - 1.42; float claw = smoothstep(0.03, -0.03, abs(y - 0.13 * saw) - 0.085 * (1.0 - saw * 0.7)); col = mix(col, tint * (0.42 + 0.4 * n2), claw * 0.85); rough = 0.86; }
	else if (kind == 1) {   // blue-black, scaled like a wing, with specks of iron
		float y = up * 5.2, row = floor(y), x = round_ * 2.2282 + (mod(row, 2.0) * 0.5), fx = abs(fract(x) - 0.5) * 2.0, fy = fract(y), sc = clamp(1.0 - fx * fx * 0.9 - 0.6 * (1.0 - fy) * (1.0 - fy), 0.0, 1.0); col *= 0.35 + 0.95 * sc; col = mix(col, tint * 0.55, smoothstep(0.20, 0.05, sc) * 0.55); float sp = smoothstep(0.66, 0.72, n3); col = mix(col, vec3(0.42, 0.44, 0.47), sp * 0.8); rough = mix(0.34, 0.24, sp); spec = 0.6; }
	else if (kind == 2) {   // jelly: dark yolk within, warts without
		float yolk = smoothstep(0.42, 0.60, tri(d + vec3(0.0, 0.03 * sin(g_time), 0.0), 3.1)); col = mix(pale, deep, yolk); float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0); col += tint * rim * 0.45; own += tint * (1.0 - yolk) * 0.05; col = mix(col, tint * 0.7, smoothstep(0.70, 0.74, n3) * 0.6); rough = 0.10; spec = 0.75; }
	else if (kind == 3) {   // a red skin with veins
		float v = abs(tri(d, 3.4) - 0.5), v2 = abs(tri(d + 5.0, 6.5) - 0.5), vein = smoothstep(0.030, 0.004, v) + 0.6 * smoothstep(0.022, 0.004, v2); col = col * (0.65 + 0.6 * n2); col = mix(col, tint * 0.75, clamp(vein, 0.0, 1.0) * 0.8); own += tint * clamp(vein, 0.0, 1.0) * (0.10 + 0.25 * warm * beat); rough = 0.45; }
	else if (kind == 4) {   // black glass over embers
		float v = abs(tri(d, 2.6) - 0.5), v2 = abs(tri(d + 9.0, 5.5) - 0.5), ember = smoothstep(0.045, 0.0, v) + 0.7 * smoothstep(0.030, 0.0, v2); col = mix(col * (0.4 + 0.5 * n2), tint, clamp(ember, 0.0, 1.0)); own += mix(tint, vec3(1.0, 0.75, 0.35), 0.35) * clamp(ember, 0.0, 1.0) * (0.9 + 0.5 * beat); rough = 0.22; spec = 0.6; }
	else {                  // wound in silk
		float t = 0.0; for (int i = 0; i < 4; i++) { float a = float(i) * 0.83 + 0.3; vec3 ax = normalize(vec3(sin(a * 2.1), cos(a * 3.7) * 0.7, cos(a * 1.3))); float k = dot(d, ax) * (7.0 + float(i) * 1.7) + n1 * 1.2; t = max(t, smoothstep(0.17, 0.02, abs(fract(k) - 0.5))); } col = mix(deep, pale, 0.25 + 0.75 * t); col = mix(col, tint * 0.7, (1.0 - t) * 0.55); rough = 0.55; }
	own += tint * warm * 0.10 * (0.4 + 0.6 * beat) * smoothstep(0.75, 0.2, n1);
	if (crack > 0.0) { float a = 9.0, b = 9.0; vec3 q = normalize(d + 0.10 * (vec3(n2, n3, n1) - 0.5)); for (int i = 0; i < 14; i++) { float l = distance(q, seeds[i]); if (l < a) { b = a; a = l; } else if (l < b) b = l; }
		float open_ = smoothstep(1.0 - crack * 1.6, 1.25 - crack * 1.6, d.y * 0.5 + 0.5), e = b - a, line = smoothstep(0.012 + 0.055 * crack, 0.0, e) * open_; col = mix(col, vec3(0.02), line); own += mix(tint, vec3(1.0, 0.92, 0.7), 0.55) * smoothstep(0.03 + 0.10 * crack, 0.0, e) * open_ * crack * (1.6 + 1.2 * beat); }
	ALBEDO = col * cloud_shade(wp.xz, g_time); EMISSION = own; ROUGHNESS = mix(rough, 0.25, g_wet * 0.6); SPECULAR = spec;
}
