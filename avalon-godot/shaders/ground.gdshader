// Layer 1: the land. Vertex colour: r = how much grass, g = trodden path, b = wet.
shader_type spatial;
#include "common.gdshaderinc"
varying vec3 wp;
uniform float grass_on = 1.0;
uniform vec3 earth1 = vec3(0.22, 0.18, 0.14); uniform vec3 earth2 = vec3(0.37, 0.30, 0.22); uniform vec3 trod1 = vec3(0.36, 0.29, 0.22); uniform vec3 trod2 = vec3(0.53, 0.44, 0.33); uniform vec3 rock1 = vec3(0.30, 0.28, 0.26); uniform vec3 rock2 = vec3(0.50, 0.46, 0.40);
uniform float paved = 0.0;   // flagstones on the roads
uniform float strata = 0.0;  // the rock of the cliffs lies in beds with joints
uniform float cinder = 0.0;  // cracks with fire under them
uniform sampler2D small : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_white;   // pebbles and cracks (tuyen/dat.gd)
uniform sampler2D tread : repeat_disable, filter_linear, hint_default_white; uniform vec4 area = vec4(0.0, 0.0, 1.0, 1.0);   // the roads, seen from above
varying float steep; varying vec4 track;   // metres from the middle of the road, metres along it, how wide it is, 1 where no other road joins
void vertex() { track = vec4(UV, UV2); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; steep = 1.0 - NORMAL.y; }
vec4 slabs(vec2 p) { // flagstones in uneven courses: shade, joint, own number, lift
	p *= 1.65; p += (vec2(vnoise(p * 1.7), vnoise(p * 1.7 + 9.0)) - 0.5) * 0.20; float row = floor(p.y); float wide = 1.0 + 0.7 * hash2(vec2(row, 3.0)); float x = p.x / wide + hash2(vec2(row, 7.0)) * 5.0; vec2 f = vec2(fract(x) * wide, fract(p.y)); float n = hash2(vec2(floor(x), row));
	float e = min(min(f.x, wide - f.x), min(f.y, 1.0 - f.y)); return vec4(0.72 + 0.5 * n, smoothstep(0.02, 0.085, e), n, e); }
struct Flag { vec2 q; vec2 half_; vec2 mid; float n; float m; };   // one paving stone: where we are in it, its half size, its middle in the world, two numbers of its own
Flag flag(vec2 p) {
	vec2 s = p * 1.65; s += (vec2(fbm(p * 0.9), fbm(p * 0.9 + 9.0)) - 0.5) * 0.75; float row = floor(s.y), wide = 1.0 + 0.8 * hash2(vec2(row, 3.0)), x = s.x / wide + hash2(vec2(row, 7.0)) * 5.0; vec2 cell = vec2(floor(x), row), f = vec2(fract(x) * wide, fract(s.y)), h = vec2(wide, 1.0) * 0.5; float n = hash2(cell);
	vec2 c = h; if (n < 0.24) { float up = step(0.5, f.y); h.y = 0.25; c.y = 0.25 + 0.5 * up; cell.y += 0.5 * up; } else if (wide > 1.25 && n < 0.62) { float cut = wide * (0.38 + 0.4 * (n - 0.24)), r = step(cut, f.x); h.x = mix(cut, wide - cut, r) * 0.5; c.x = mix(cut * 0.5, (cut + wide) * 0.5, r); cell.x += 0.5 * r; }
	return Flag((f - c) / 1.65, h / 1.65, p + (c - f) / 1.65, hash2(cell * 2.0 + 41.0), hash2(cell * 2.0 + 77.0)); }
float relief(vec2 p, float path) { return fbm(p * 1.3) * 0.5 + fbm(p * 5.0) * 0.18 - path * 0.12 * smoothstep(0.45, 0.6, vnoise(vec2(p.x * 0.8, p.y * 5.0))); }
void fragment() {
	vec2 p = wp.xz; float n = fbm(p * 1.1), fine = fbm(p * 7.0);
	float grass = COLOR.r * grass_on, path = COLOR.g, wet = COLOR.b;
	float sodden = smoothstep(0.52, 0.66, fbm(p * 0.55 + 23.0)), dry = (1.0 - sodden) * (1.0 - g_wet) * (1.0 - smoothstep(0.02, 0.3, wet)), high = 0.0;   // high: what stands out of the ground or lies in it, in metres
	vec3 earth = mix(srgb(earth1), srgb(earth2), n * 0.75 + fine * 0.35);
	vec3 trod = mix(srgb(trod1), srgb(trod2), n * 0.6 + fine * 0.45); trod = mix(trod, earth, paved * 0.75);
	float road = smoothstep(0.25, 0.75, path + (n - 0.5) * 0.7); vec3 col = mix(earth, trod, road); col *= 1.0 - 0.26 * sodden * (1.0 - 0.5 * road);
	// ruts of carts on the wide roads, footprints on all of them
	float soft = road * track.w * (1.0 - 0.9 * paved), rut = 0.0; if (soft > 0.01) {
		float u = track.x + (fbm(vec2(track.y * 0.45, 3.0)) - 0.5) * 0.5, side = abs(abs(u) - 0.40), often = 0.35 + 0.65 * smoothstep(0.36, 0.50, fbm(p * 0.42 + 51.0)); float cart = soft * smoothstep(0.75, 1.0, track.z) * often; side += (fine - 0.5) * 0.07;
		rut = (1.0 - smoothstep(0.035, 0.105, side)) * cart; float berm = smoothstep(0.08, 0.13, side) * (1.0 - smoothstep(0.13, 0.22, side)) * cart; high += berm * 0.03 - rut * 0.06; col *= 1.0 - 0.48 * rut; col = mix(col, srgb(trod2) * (0.85 + 0.3 * fine), berm * 0.5);
		for (float w = 0.0; w < 2.0; w += 1.0) { // two people have walked here, one each way
			float at = track.y / 0.40 + w * 0.37, k = floor(at), left = mod(k, 2.0) * 2.0 - 1.0; vec2 q = vec2(track.x - (fbm(vec2(track.y * 0.16, 20.0 + w * 30.0)) - 0.5) * track.z * 2.0 - left * 0.095, (fract(at) - 0.5) * 0.40 * (1.0 - 2.0 * w)); q.x += left * q.y * 0.18;
			float sole = min(length((q - vec2(0.0, 0.035)) / vec2(0.050, 0.085)), length((q + vec2(0.0, 0.085)) / vec2(0.040, 0.045))); float print = (1.0 - smoothstep(0.75, 1.05, sole)) * step(0.30, hash2(vec2(k, w * 7.0 + 1.0))) * soft * smoothstep(0.36, 0.46, fbm(p * 0.6 + 90.0 + w * 9.0)); high -= print * 0.035; col *= 1.0 - 0.36 * print; } }
	// dried mud splits, pebbles lie about
	vec4 sm = texture(small, p * 0.125), s2 = texture(small, p.yx * 0.23 + 0.37); float split = (1.0 - smoothstep(0.10, 0.55, sm.b)) * dry * smoothstep(0.50, 0.62, fbm(p * 0.38 + 140.0)) * (1.0 - rut) * (1.0 - 0.6 * paved * road); high -= split * 0.018; col *= 1.0 - (0.14 + 0.34 * smoothstep(0.35, 0.65, fbm(p * 1.9 + 5.0))) * split;
	float lie = 0.10 + 0.90 * smoothstep(0.42, 0.66, fbm(p * 0.7 + 11.0) + 0.06 * road - 0.10 * rut), bare = 1.0 - grass * 0.8; float ph = (1.0 - sm.r) * step(1.0 - lie, sm.g + 0.02), ph2 = (1.0 - s2.r) * 0.5 * step(0.95 - 0.55 * lie, s2.g); float stone = smoothstep(0.05, 0.22, ph) * bare, grit = smoothstep(0.04, 0.16, ph2) * bare * 0.8;
	col = mix(col, mix(srgb(rock1), srgb(rock2), fract(s2.g * 7.0)) * (0.8 + 0.4 * fine), grit); col = mix(col, mix(srgb(rock1), srgb(rock2), fract(sm.g * 37.0)) * (0.72 + 0.35 * fine + 0.25 * ph), stone); high += (ph * 0.045 + ph2 * 0.02) * bare;
	float slab = 0.0, lift = 0.0; vec2 lean = vec2(0.0); if (paved > 0.0) { // worn flagstones: some have sunk, some stand out, moss and earth in the joints
		Flag f = flag(p); float there = texture(tread, (f.mid - area.xy) / area.zw).r; there = paved * step(0.50, there + (f.n - 0.5) * 0.62); vec2 q = abs(f.q) - f.half_ + 0.022 + 0.030 * f.m; float r = 0.05 + 0.06 * f.n; float d = length(max(q + r, 0.0)) - r + min(max(q.x, q.y) + r, 0.0) + (fbm(p * 5.5) - 0.5) * 0.075 + (fine - 0.5) * 0.02;
		slab = there * (1.0 - smoothstep(-0.008, 0.012, d)); float sunk = smoothstep(0.62, 0.9, f.m), worn = smoothstep(-0.09, 0.0, d); lift = slab * (0.030 * (1.0 - sunk) - 0.022 * worn * worn); lean = (vec2(f.n, fract(f.n * 17.0 + f.m)) - 0.5) * 0.13 * slab;
		vec3 sc = mix(srgb(trod1), srgb(trod2), 0.15 + 0.7 * fract(f.n * 7.0)); sc = mix(sc, mix(srgb(rock1), srgb(rock2), f.m), 0.28) * (0.78 + 0.34 * n + 0.30 * fine) * (0.86 + 0.24 * f.n); sc *= 1.0 - 0.18 * worn; float chip = smoothstep(0.57, 0.62, fbm(p * 3.1 + f.n * 40.0)); sc *= 1.0 - 0.16 * chip; lift -= chip * 0.006 * slab;
		float ang = f.n * 6.28, line = abs(dot(f.q, vec2(cos(ang), sin(ang))) + (fbm(p * 3.0 + 7.0) - 0.5) * 0.22); float broken = step(0.70, fract(f.m * 13.0)) * (1.0 - smoothstep(0.004, 0.016, line)); sc *= 1.0 - 0.6 * broken; lift -= broken * 0.02 * slab;
		float dust = smoothstep(0.45, 0.75, fbm(p * 1.7 + 33.0) + 0.35 * sunk - 0.10); sc = mix(sc, earth * 1.15, dust * 0.42);
		float damp_ = smoothstep(0.44, 0.60, fbm(p * 0.55 + 70.0)), mossy = damp_ * smoothstep(-0.075, 0.02, d + (fbm(p * 7.0 + 4.0) - 0.5) * 0.10); vec3 mo = srgb(g_moss) * (0.42 + 0.75 * fine); vec3 joint = mix(col * mix(1.0, 0.52, there), mo * 0.8, damp_ * there * 0.8);
		col = mix(joint, mix(sc, mo, mossy * 0.85), slab); high = mix(high * mix(1.0, 0.4, there), lift, slab); }
	float g = smoothstep(0.42, 0.58, grass + (fbm(p * 2.3) - 0.5) * 0.75 + (fine - 0.5) * 0.25);
	float stalks = fbm(vec2(p.x * 15.0 + p.y * 4.0, p.y * 6.0 - p.x * 1.6)); vec3 turf = mix(grass_low(p) * 0.8, grass_top(p), 0.04 + 0.62 * smoothstep(0.38, 0.78, stalks * 0.7 + fine * 0.3)); turf = mix(turf, earth, 0.55 * smoothstep(0.56, 0.68, fbm(p * 3.3 + 61.0))); col = mix(col, turf, g);
	float cliffy = smoothstep(0.20, 0.42, steep + (fine - 0.5) * 0.10);
	vec2 cq = vec2(wp.x * 0.9 + wp.z * 0.7, wp.y); float bed = fbm(vec2(cq.x * 0.55, cq.y * 3.2)), crack = fbm(vec2(cq.x * 3.0, cq.y * 0.9) + 20.0); vec4 ledge = slabs(vec2(cq.x * 0.46 + bed * 0.5, wp.y * 0.95 + cq.x * 0.10 + (fbm(cq * 0.6) - 0.5) * 0.9));   // looked up outside the branch, or the picture would not know how fine to be
	if (cliffy > 0.0) { vec3 rc = mix(srgb(rock1), srgb(rock2), smoothstep(0.25, 0.8, bed * 0.75 + fine * 0.4)); rc *= 1.0 - 0.5 * smoothstep(0.58, 0.70, crack); rc *= 0.7 + 0.35 * smoothstep(0.0, 1.6, wp.y);
		if (strata > 0.0) { vec3 sc = mix(srgb(rock1), srgb(rock2), clamp(0.15 + ledge.z * 0.55 + fine * 0.5, 0.0, 1.0)) * mix(0.42, 1.0, ledge.y) * (0.85 + 0.3 * fine); sc *= 1.0 - 0.35 * smoothstep(0.35, 0.05, wp.y); rc = mix(rc, sc, strata); }
		col = mix(col, rc, cliffy); g *= 1.0 - cliffy; }
	float white = 0.0; vec3 mirror = vec3(0.0); if (g_snow > 0.0) { float s = g_snow * smoothstep(0.30, 0.55, 0.92 - steep * 1.6 - path * 0.62 + (n - 0.5) * 0.7 - (1.0 - g_snow) * 0.35); white = s; vec3 sc = mix(vec3(0.52, 0.63, 0.77), vec3(0.76, 0.81, 0.88), smoothstep(0.3, 0.7, fbm(p * 0.9 + 3.0))) * (0.92 + 0.12 * fine); col = mix(col, sc, s); }
	float w = smoothstep(0.15, 0.85, wet + (n - 0.5) * 0.25); col *= mix(1.0, 0.56, w); if (w > 0.4 && cinder < 0.01) { float net = min(abs(fbm(p * 1.9 + vec2(g_time * 0.05, g_time * 0.03)) - 0.5), abs(fbm(p * 1.6 + vec2(7.0 - g_time * 0.04, g_time * 0.05)) - 0.5)); col *= 1.0 + 0.85 * (1.0 - smoothstep(0.0, 0.055, net)) * smoothstep(0.7, 0.95, w) * (1.0 - g_cloud * 0.5); }   // light that the waves throw on the bottom
	float e = 0.06; float h0 = relief(p, path); vec3 nn = normalize(NORMAL);
	vec3 world_n = normalize((INV_VIEW_MATRIX * vec4(nn, 0.0)).xyz + vec3(h0 - relief(p + vec2(e, 0.0), path), 0.0, h0 - relief(p + vec2(0.0, e), path)) / e * 0.16);
	high *= (1.0 - g) * (1.0 - cliffy) * (1.0 - 0.8 * white); vec2 dx = dFdx(p), dy = dFdy(p); float det = dx.x * dy.y - dx.y * dy.x, hx = dFdx(high), hy = dFdy(high); vec2 climb = abs(det) > 1e-9 ? clamp(vec2(hx * dy.y - hy * dx.y, hy * dx.x - hx * dy.x) / det, vec2(-1.2), vec2(1.2)) : vec2(0.0); world_n = normalize(world_n + vec3(lean.x * (1.0 - g) - climb.x, 0.0, lean.y * (1.0 - g) - climb.y));
	float pool = 0.0; if (g_wet > 0.0) { // rain darkens the ground and stands in its hollows
		float flat_ = (1.0 - smoothstep(0.01, 0.06, steep)) * (1.0 - white) * (1.0 - w); float fill = fbm(p * 0.62 + 17.0) + path * 0.05 - g * 0.30 - (1.0 - g_wet) * 0.20 + (fine - 0.5) * 0.035 + rut * 0.055 - high * 1.6 - slab * 0.034; float deep = clamp((fill - 0.605) / 0.085, 0.0, 1.0);
		pool = smoothstep(0.605, 0.617, fill) * flat_; col *= mix(1.0, 0.70, g_wet * (1.0 - g * 0.5) * (1.0 - white)); col *= 1.0 - 0.42 * smoothstep(0.535, 0.605, fill) * flat_ * (1.0 - 0.5 * g);   // the rim is dark with wet
		col = mix(col, col * mix(vec3(0.92, 0.86, 0.76), vec3(0.50, 0.48, 0.45), deep), pool);   // one sees the bottom, less of it the deeper it is
		vec2 dr = g_rain > 0.01 ? drops_slope(p, g_time) * 1.4 : vec2(0.0); dr += (vec2(fbm(p * 2.2 + vec2(g_time * 0.10, 0.0)), fbm(p * 2.2 + vec2(9.0, g_time * 0.08))) - 0.5) * 0.10; world_n = normalize(mix(world_n, vec3(dr.x, 1.0, dr.y), pool * (0.6 + 0.4 * deep)));
		float graze = pow(1.0 - clamp(dot(normalize(CAMERA_POSITION_WORLD - wp), world_n), 0.0, 1.0), 3.0); mirror = srgb(g_sky) * pool * (0.09 + 1.5 * graze) * (0.25 + 0.75 * deep) * (0.55 + 0.75 * smoothstep(0.34, 0.70, fbm(p * 0.42 + vec2(g_time * 0.03, 0.0) + dr * 0.6))); }
	NORMAL = normalize((VIEW_MATRIX * vec4(world_n, 0.0)).xyz);
	if (cinder > 0.0) { float cr = abs(fbm(p * 0.75 + 30.0) - 0.5), patch_ = smoothstep(0.52, 0.66, fbm(p * 0.21 + 80.0) + 0.22 * cinder - 0.075); float hot = (1.0 - smoothstep(0.004, 0.020, cr)) * patch_ * (1.0 - g) * (1.0 - slab) * (1.0 - 0.8 * smoothstep(0.2, 0.7, path)) * (0.55 + 0.45 * sin(g_time * 0.9 + p.x * 0.7 + p.y)); EMISSION = (vec3(1.0, 0.20, 0.03) * hot + vec3(1.0, 0.6, 0.2) * hot * hot * 0.6) * (0.35 + 0.65 * cinder) * 2.4; col *= 1.0 - 0.55 * (1.0 - smoothstep(0.01, 0.05, cr)) * patch_; }
	EMISSION += max(mirror, vec3(0.0));
	if (g_aurora > 0.01) EMISSION += (col * 0.8 + 0.03) * aurora_at(p, g_time) * 0.55;
	ALBEDO = col * cloud_shade(p, g_time); ROUGHNESS = mix(mix(mix(0.95, 0.62, w * (1.0 - g * 0.6)), 0.55, g_wet * (1.0 - g) * (1.0 - white)), 0.07, pool); SPECULAR = mix(mix(0.25, 0.32, w), 0.5, max(pool, g_wet * slab * 0.8));
}
