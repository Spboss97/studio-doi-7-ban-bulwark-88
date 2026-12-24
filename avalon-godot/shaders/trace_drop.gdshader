shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// Drops and thrown snow (scripts/traces.gd). INSTANCE_CUSTOM: born (part of 64 seconds), life, size, kind: 0 water, 1 snow. COLOR: how it flew off.
uniform float now = 0.0;
varying flat float k; varying flat float kind;
void vertex() {
	float life = max(INSTANCE_CUSTOM.y, 0.01); float t = min(fract(now - INSTANCE_CUSTOM.x) * 64.0, life); k = t / life; kind = INSTANCE_CUSTOM.w; float g = kind > 0.5 ? 3.0 : 9.0;
	vec3 at = MODEL_MATRIX[3].xyz + COLOR.xyz * t - vec3(0.0, 0.5 * g * t * t, 0.0); float s = INSTANCE_CUSTOM.z * (kind > 0.5 ? 0.7 + k : 1.0); float on = step(0.001, length(MODEL_MATRIX[0].xyz));
	vec3 v = (VIEW_MATRIX * vec4(at, 1.0)).xyz + vec3(VERTEX.xz * s, 0.0) * on; POSITION = PROJECTION_MATRIX * vec4(v, 1.0); NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment() { float r = length(UV - 0.5) * 2.0; ALBEDO = kind > 0.5 ? vec3(0.93, 0.96, 1.0) : vec3(0.78, 0.88, 0.95); ALPHA = smoothstep(1.0, 0.35, r) * (1.0 - k * k) * 0.85; ROUGHNESS = 0.6; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); }
