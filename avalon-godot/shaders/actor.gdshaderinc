// The skin of every actor and thing. One surface, many stuffs: UV2.x = stuff + 32 * colour slot + 512 * group, UV2.y = own light.
// COLOR.rgb = half the detail colour, COLOR.a = open sky (ambient occlusion). CUSTOM0 = the place at rest (so patterns stick) and worn edges.
#include "common.gdshaderinc"
uniform vec3 pal[16];                 // colours of the slots; slot 0 is plain white
uniform vec3 rim_col = vec3(0.55, 0.68, 0.85);
uniform float rim = 0.30;
uniform float hurt = 0.0;             // a flash when struck
uniform float gone = 0.0;             // 0 here, 1 burnt away
uniform vec3 gone_col = vec3(1.0, 0.55, 0.2);
uniform vec3 vein_col = vec3(1.0, 0.35, 0.05);  // glowing cracks
uniform float vein = 0.0;
uniform float frost = 0.0;
uniform float moss_k = 0.0;
uniform float stars = 0.0;
uniform float wet = 0.0;
instance uniform vec3 weather = vec3(0.0);      // soaked by rain 0..1, wet up to this height from wading, snow that lies on it 0..1
uniform float ghost = 0.0;             // how much of the whole body is only light
uniform float wild = 0.0;             // a creature: living hide, thick coat, old bone (the block "wild" below)
uniform float power = 1.0;            // how hard its lights burn
uniform sampler2D face_map : source_color, filter_linear_mipmap_anisotropic, repeat_disable;  // a painted face, seen from the front; its alpha says where it counts
uniform sampler2D face_bump : filter_linear_mipmap_anisotropic, repeat_disable;  // for painted clothes (stuff 16): slopes in rgb, shine in alpha
uniform float face_on = 0.0;
uniform int hide = 0;                 // groups that are taken off, one bit each: 1 hair, 2 coat, 4 shoulders, 8 bracers, 16 boots, 32 cloak, 64 gloves
varying vec3 rp; varying float edge; varying flat float kind; varying flat float slot; varying vec3 wn;

float n3(vec3 p) { vec3 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); vec2 u = (i.xy + vec2(37.0, 17.0) * i.z + 1.0) / 256.0; vec4 a = textureGather(g_grain, u, 0), b = textureGather(g_grain, u, 1), q = mix(a, b, f.z); return mix(mix(q.w, q.z, f.x), mix(q.x, q.y, f.x), f.y); }
float f3(vec3 p) { return n3(p) * 0.55 + n3(p * 2.03 + 11.0) * 0.28 + n3(p * 4.1 + 5.0) * 0.17; }
float cells(vec2 p) { vec2 i = floor(p), f = fract(p); float d = 9.0, e = 9.0; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec2 r = g + vec2(hash2(i + g), hash2(i + g + 31.7)) - f; float q = dot(r, r); if (q < d) { e = d; d = q; } else if (q < e) e = q; } return sqrt(e) - sqrt(d); }

void vertex() {
	rp = CUSTOM0.xyz; edge = CUSTOM0.w; float grp = floor(UV2.x / 512.0 + 0.001); float rest_ = UV2.x - grp * 512.0; slot = floor(rest_ / 32.0 + 0.01); kind = rest_ - slot * 32.0; if (hide > 0 && grp > 0.5 && (hide >> (int(grp + 0.5) - 1)) % 2 == 1) VERTEX = vec3(uintBitsToFloat(0x7fc00000u)); wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	if (g_wind > 0.0 && (abs(kind - 5.0) < 0.4 || abs(kind - 10.0) < 0.4)) { vec2 w = wind_at((MODEL_MATRIX * vec4(VERTEX, 1.0)).xz + rp.xy * 3.0, TIME * 1.6 + rp.y * 2.0); VERTEX += (vec4(w.x, 0.0, w.y, 0.0) * MODEL_MATRIX).xyz * 0.0045 * (0.4 + 0.6 * sin(TIME * 9.0 + rp.x * 60.0 + rp.y * 45.0)); }      // fur and feathers ruffle
#ifdef SHEER
	int s = int(kind + 0.5); if (s == 13) { float up = max(UV2.y - 1.0, 0.0); VERTEX += (vec3(sin(TIME * 5.0 + rp.y * 9.0 + rp.x * 7.0), 0.0, cos(TIME * 4.3 + rp.y * 8.0)) * 0.05) * up; }
#endif
}

// tilts the normal by a height known only at this pixel
vec3 bumped(vec3 p, vec3 n, float h) { vec3 dx = dFdx(p), dy = dFdy(p), a = cross(dy, n), b = cross(n, dx); float d = dot(dx, a); vec3 g = sign(d) * (dFdx(h) * a + dFdy(h) * b); return normalize(abs(d) * n - g + n * 1e-9); }

void fragment() {
	int s = int(kind + 0.5); vec3 col = srgb(clamp(COLOR.rgb * 2.0, vec3(0.0), vec3(1.6))) * srgb(pal[int(slot + 0.5)]); float ao = clamp(COLOR.a, 0.0, 1.0); float own = UV2.y; if (own < 0.0 && s != 6) { col = mix(col, srgb(clamp(COLOR.rgb * 2.0, vec3(0.0), vec3(1.6))) * srgb(pal[2]), clamp(-own + (f3(rp * 30.0) - 0.5) * 0.9 * smoothstep(0.0, 0.3, -own) * smoothstep(1.0, 0.7, -own), 0.0, 1.0)); own = 0.0; } float rough = 0.8, metal = 0.0, spec = 0.35, h = 0.0; vec3 glow = vec3(0.0); float px = length(fwidth(rp)); float near = 1.0 - smoothstep(0.0006, 0.0030, px); float mid = 1.0 - smoothstep(0.004, 0.016, px); vec3 n = NORMAL; float face = clamp(dot(n, VIEW), 0.0, 1.0); float big = f3(rp * 9.0), small = f3(rp * 46.0); float dirt = smoothstep(0.85, 0.35, ao); float alpha = 1.0;
	if (s == 0) {          // wool and linen
		float w = sin(UV.x * 3900.0) * sin(UV.y * 3900.0); float fold = f3(vec3(rp.x * 26.0, rp.y * 17.0, rp.z * 26.0)); h = w * 0.00006 * near + fold * 0.0042 * mid + small * 0.0006 * near;
		col *= 0.80 + 0.34 * big; col *= 1.0 + 0.07 * w * near; col *= 0.90 + 0.22 * small; col = mix(col, col * vec3(0.60, 0.54, 0.47), dirt * 0.55 + 0.35 * smoothstep(0.62, 0.8, f3(rp * 5.0 + 9.0))); col = mix(col, col * 1.45 + 0.02, edge * 0.5); rough = 0.93; spec = 0.18; col += col * pow(1.0 - face, 3.0) * 0.55;
	} else if (s == 1) {   // leather
		float c = cells(rp.xy * 210.0 + rp.zz * 150.0); float cr = f3(rp * vec3(30.0, 64.0, 30.0)); h = (smoothstep(0.0, 0.35, c) * 0.00035) * near + cr * 0.0016 * mid; col *= 0.66 + 0.55 * big; col *= 0.86 + 0.2 * smoothstep(0.0, 0.4, c) * near + 0.1 * (1.0 - near); float worn = clamp(edge * 0.8 + smoothstep(0.60, 0.78, small + 0.1 * big) * 0.45, 0.0, 1.0); col = mix(col, col * 1.55 + vec3(0.020, 0.014, 0.008), worn); col *= 1.0 - 0.45 * dirt; rough = 0.52 + 0.20 * cr; spec = 0.42;
	} else if (s == 2) {   // metal
		float sc = n3(vec3(rp.x * 90.0 + rp.y * 420.0, rp.y * 60.0, rp.z * 380.0)); float dent = f3(rp * 24.0); h = dent * 0.0016 * mid + sc * 0.00012 * near; metal = 0.92; rough = 0.30 + 0.24 * big + 0.12 * sc * near; col *= 0.80 + 0.30 * big; float rust = smoothstep(0.55, 0.85, f3(rp * 15.0 + 4.0) + dirt * 0.55); col = mix(col, col * vec3(0.42, 0.33, 0.26), rust * 0.75); metal -= 0.35 * rust; rough += 0.28 * rust; col = mix(col, min(col * 1.6 + 0.08, vec3(0.97)), edge * 0.8); rough = mix(rough, 0.22, edge * 0.6); spec = 0.5; col *= 1.0 - 0.35 * dirt;
	} else if (s == 3) {   // wood
		float g = fbm(vec2(UV.x * 7.0, UV.y * 95.0)); float k = fbm(vec2(UV.x * 3.0 + 9.0, UV.y * 210.0)); h = g * 0.0016 * mid; col *= 0.55 + 0.75 * g; col *= 1.0 - 0.35 * smoothstep(0.58, 0.72, k); col = mix(col, col * 1.45, edge * 0.7); col *= 1.0 - 0.4 * dirt; rough = 0.68; spec = 0.3;
	} else if (s == 4) {   // skin
		ao = max(ao, 0.42 * smoothstep(0.0, 0.04, abs(rp.x)));      // skin under hair is not black when the wind lifts the hair (the mouth, in the middle, stays dark)
		vec4 fm = vec4(0.0); if (face_on > 0.5 && UV.x > 39.5) { fm = texture(face_map, UV - 40.0); if (slot > 0.5) fm.rgb *= srgb(pal[int(slot + 0.5)]); col = mix(col, fm.rgb, fm.a); ao = mix(ao, 1.0, fm.a * 0.7); dirt *= 1.0 - fm.a * 0.8; }
		float pore = n3(rp * 900.0); float bl = f3(rp * 60.0); h = pore * 0.00009 * near + bl * 0.00022 * near; h += dot(fm.rgb, vec3(0.33)) * fm.a * 0.0011 * near; col *= 0.94 + 0.12 * bl; rough = 0.58 - 0.10 * small + 0.10 * dirt; spec = 0.32; col = mix(col, col * vec3(0.72, 0.42, 0.36), dirt * 0.55); col += vec3(0.16, 0.035, 0.018) * pow(1.0 - face, 2.5) * col; BACKLIGHT = vec3(0.20, 0.05, 0.03) * 0.5;
#ifdef NEAR_BY
			SSS_STRENGTH = 0.22;   // light under the skin: only up close, for one such face makes the card draw the whole picture in two parts
#endif
	} else if (s == 5) {   // hair and fur
		float fw = fwidth(UV.y), k1 = 1.0 - smoothstep(0.0003, 0.0009, fw), k2 = 1.0 - smoothstep(0.0009, 0.0026, fw); float st = mix(0.5, n3(vec3(UV.y * 1300.0, UV.x * 14.0, 3.0)), k1), st2 = mix(0.5, n3(vec3(UV.y * 420.0, UV.x * 8.0, 9.0)), k2); h = st * 0.00022 * k1 + st2 * 0.0007 * k2; col *= 0.58 + 0.40 * st + 0.44 * st2; rough = 0.50 + 0.20 * st2; spec = 0.35; ao = max(ao, 0.34); col *= 1.0 - 0.5 * dirt; col += col * pow(1.0 - face, 2.0) * 0.5; BACKLIGHT = col * 0.25; if (UV.x > 30.0) { spec = 0.04; rough = 0.78; BACKLIGHT = col * 0.06; }   // fine locks (nan/cai_dau.py): no white glare along them when a light stands behind
		if (!FRONT_FACING) { spec = 0.08; rough = 0.85; if (UV.x > 30.0) { ao = max(ao, 0.9); col = max(col, srgb(vec3(0.40, 0.22, 0.13)) * (0.75 + 0.5 * st2)); BACKLIGHT = col * 0.3; glow += col * 0.12; } else col *= 0.62; }   // the inner side of a lock that the wind turns over
	} else if (s == 6) {   // eye: UV is the angle from its axis
		float r = length(UV) * 0.80; vec2 d = UV / max(length(UV), 0.001); n = normalize(mix(n, VIEW, 0.45)); vec3 iris = srgb(clamp(COLOR.rgb * 2.0, vec3(0.0), vec3(1.0))) * srgb(pal[int(slot + 0.5)]); float a = atan(d.y, d.x); float fi = n3(vec3(a * 9.0 + 40.0, r * 8.0, 1.0)) * 0.6 + n3(vec3(a * 26.0 + 90.0, r * 5.0, 7.0)) * 0.4; vec3 w = vec3(0.70, 0.66, 0.62) * (1.0 - 0.45 * smoothstep(0.55, 1.15, r)); w = mix(w, vec3(0.55, 0.20, 0.16), 0.22 * smoothstep(0.6, 1.2, r) * n3(vec3(a * 12.0, r * 9.0, 2.0)));
		if (own < -0.5) { col = mix(w, vec3(0.60, 0.66, 0.70), 1.0 - smoothstep(0.38, 0.52, r)); } else { vec3 q = iris * (0.55 + 1.0 * fi) * mix(1.5, 0.75, smoothstep(0.18, 0.46, r)); q *= 1.0 + 0.8 * smoothstep(0.1, -0.5, UV.y); q = mix(q, q * 0.18, smoothstep(0.38, 0.50, r)); q = mix(vec3(0.004), q, smoothstep(0.17, 0.22, r)); col = mix(q, w, smoothstep(0.47, 0.54, r)); }
		col *= mix(1.0, 0.42, smoothstep(0.12, 0.60, UV.y)); ao = max(ao, 0.8); glow += w * 0.05; rough = 0.06; spec = 0.6; float sh = 1.0 - smoothstep(0.05, 0.10, length(UV - vec2(0.17, 0.24))); glow += vec3(0.75, 0.80, 0.85) * sh * (own < -0.5 ? 0.3 : 0.9); if (own > 0.0) glow += iris * own * 6.0 * (1.0 - smoothstep(0.30, 0.62, r)) * power; own = 0.0;
	} else if (s == 7) {   // bone, horn, teeth
		float c = f3(rp * vec3(38.0, 90.0, 38.0)); h = c * 0.0020 * mid + small * 0.0008 * near; col *= 0.70 + 0.44 * c; col = mix(col, col * vec3(0.46, 0.36, 0.25), clamp(dirt * 0.95 + smoothstep(0.60, 0.72, f3(rp * 21.0 + 2.0)) * 0.45, 0.0, 1.0)); col = mix(col, col * 1.35, edge * 0.7); rough = 0.56; spec = 0.4;
	} else if (s == 8) {   // stone, ice, gem
		col *= 0.70 + 0.6 * big; h = big * 0.002 * mid; rough = 0.16 + 0.2 * small; spec = 0.8; glow += col * (0.10 + 0.9 * pow(1.0 - face, 2.5)); col = mix(col, vec3(1.0), edge * 0.25);
	} else if (s == 9) {   // light
		float w = 0.82 + 0.18 * sin(TIME * 3.0 + rp.y * 14.0); glow += col * (own > 0.0 ? own : 1.0) * 4.0 * w * power; own = 0.0; rough = 0.4;
	} else if (s == 10) {  // feather: UV.x along the quill, UV.y across
		float b = sin(UV.x * 900.0 + abs(UV.y - 0.5) * 60.0); float q = 1.0 - smoothstep(0.0, 0.06, abs(UV.y - 0.5)); h = b * 0.0002 * near - q * 0.0006 * mid; col *= 0.72 + 0.12 * b * near + 0.45 * n3(vec3(UV.x * 40.0, UV.y * 9.0, 3.0)); col = mix(col, col * 2.0 + 0.012, q * 0.6); rough = 0.58; spec = 0.28; float irid = pow(1.0 - face, 1.6); col += vec3(0.012, 0.025, 0.045) * irid; col *= 1.0 - 0.45 * dirt;
	} else if (s == 11) {  // hide: scales, warts, shell of insects
		vec3 fl = abs(normalize(cross(dFdx(rp), dFdy(rp)) + 1e-12)); fl = max(fl - 0.35, 0.0); fl /= fl.x + fl.y + fl.z; float c = 0.0; if (fl.x > 0.01) c += fl.x * cells(rp.yz * 70.0); if (fl.y > 0.01) c += fl.y * cells(rp.xz * 70.0); if (fl.z > 0.01) c += fl.z * cells(rp.xy * 70.0); float b = smoothstep(0.0, 0.42, c); h = b * 0.0020 * mid + small * 0.0008 * near; col *= 0.58 + 0.42 * b + 0.32 * big; rough = 0.34 + 0.25 * (1.0 - b) + 0.12 * small; spec = 0.55; col *= 1.0 - 0.45 * dirt;
	} else if (s == 12) {  // ghost cloth
		float w = f3(rp * vec3(8.0, 3.0, 8.0) - vec3(0.0, TIME * 0.35, 0.0)); glow += col * (0.35 + 1.5 * pow(1.0 - face, 2.0)) * (0.5 + w) * power; alpha = clamp(0.30 + 0.75 * pow(1.0 - face, 1.3) + 0.35 * (w - 0.5), 0.0, 1.0); alpha *= 1.0 - own; own = 0.0; rough = 0.9; h = w * 0.01 * mid;
	} else if (s == 14) {  // mail: rows of small rings, every other row shifted
		vec3 fl = abs(normalize(cross(dFdx(rp), dFdy(rp)) + 1e-12)); vec2 q = vec2(fl.x > fl.z ? rp.z : rp.x, fl.y > 0.8 ? rp.z : rp.y) * vec2(118.0, 150.0); float row = floor(q.y); q.x += 0.5 * mod(row, 2.0); vec2 c = fract(q) - 0.5; float ring = 1.0 - smoothstep(0.07, 0.19, abs(length(c * vec2(1.0, 0.86)) - 0.34)); ring = mix(0.55, ring, mid); h = ring * 0.0016 * mid; metal = 0.85; rough = 0.34 + 0.20 * big; col *= (0.30 + 0.85 * ring) * (0.80 + 0.35 * big); col = mix(col, col * vec3(0.50, 0.38, 0.28), 0.5 * smoothstep(0.55, 0.8, f3(rp * 12.0 + 4.0))); spec = 0.5; col *= 1.0 - 0.35 * dirt;
	} else if (s == 15) {  // scales of a dragon, each lying over the two below
		vec3 fl = abs(normalize(cross(dFdx(rp), dFdy(rp)) + 1e-12)); vec2 q = vec2((fl.x > fl.z ? rp.z : rp.x) * 40.0, (fl.y > 0.8 ? rp.z : rp.y) * 46.0); float row = floor(q.y); float top = 0.0, best = -1.0; float id = 0.0;
		for (int i = 0; i < 2; i++) { float r0 = row + float(i); vec2 c = vec2(fract(q.x + 0.5 * mod(r0, 2.0)) - 0.5, q.y - r0); float lip = 0.95 - 1.9 * abs(c.x) * abs(c.x) * 1.7; float dd = c.y + float(1 - i) * 0.0 + (0.72 - lip) ; if (dd > 0.0 && best < 0.0) { best = dd; id = hash2(vec2(floor(q.x + 0.5 * mod(r0, 2.0)), r0)); top = clamp(1.0 - dd * 0.75, 0.0, 1.0); } }
		float rimk = 1.0 - smoothstep(0.0, 0.16, best); h = top * 0.0050 * mid; col *= 0.42 + 0.75 * top + 0.35 * (id - 0.5); col = mix(col, col * 1.9 + vec3(0.02, 0.012, 0.004), rimk * mid * 0.6); metal = 0.35; rough = 0.30 + 0.18 * small; spec = 0.6; col *= 1.0 - 0.45 * dirt; col = mix(col, col * 1.5, edge * 0.5);
	} else if (s == 16) {  // a body whose clothes and skin are painted on one sheet
		col = srgb(texture(face_map, UV).rgb) * srgb(clamp(COLOR.rgb * 2.0, vec3(0.0), vec3(1.6))); vec4 b = texture(face_bump, UV); vec3 t3 = b.rgb * 2.0 - 1.0; vec3 q1 = dFdx(VERTEX), q2 = dFdy(VERTEX), c1 = cross(q2, n), c2 = cross(n, q1); vec2 s1 = dFdx(UV), s2 = dFdy(UV); vec3 tx = c1 * s1.x + c2 * s2.x, ty = c1 * s1.y + c2 * s2.y; float m = inversesqrt(max(max(dot(tx, tx), dot(ty, ty)), 1e-20)); n = normalize(tx * m * t3.x - ty * m * t3.y + n * max(t3.z, 0.2));
		rough = mix(0.92, 0.42, b.a); spec = 0.12 + 0.38 * b.a; h = small * 0.0003 * near;
	} else if (s == 17) {  // silk: smooth, a soft gleam that runs along the folds, no wool in it
		float w = sin(UV.x * 5200.0) * near; h = w * 0.00002 + small * 0.00010 * near; col *= 0.93 + 0.12 * big; float sh = pow(1.0 - face, 2.4), li = pow(clamp(1.0 - abs(n.y * 0.6 + n.x * 0.35 - 0.12), 0.0, 1.0), 7.0); col += col * (sh * 0.60 + li * 0.16); rough = 0.47 + 0.08 * small; spec = 0.42;
	} else {               // flame
		float w = f3(vec3(rp.x * 9.0, rp.y * 5.0 - TIME * 2.4, rp.z * 9.0)); float up = max(own - 1.0, 0.0); float core = pow(face, 1.4); glow += mix(mix(col * col, col, 0.35 + 0.4 * core), vec3(1.0, 0.92, 0.70), core * core * 0.28 * (1.0 - up)) * (0.70 + 1.7 * core) * power; alpha = smoothstep(0.10, 0.45, core * (1.15 - up) + (w - 0.55) * (0.35 + up)); own = 0.0; col *= 0.1; rough = 1.0;
	}
	if (wild > 0.5) {
		if (s == 11) {        // hide: blotches, creases where it folds, damp and dry places, light that goes through where it is thin
			float bl = smoothstep(0.42, 0.62, f3(rp * 5.5 + 21.0)); float cr = 1.0 - smoothstep(0.0, 0.085, abs(n3(vec3(rp.x * 15.0, rp.y * 44.0, rp.z * 15.0) + big * 2.5) - 0.5)); float damp = smoothstep(0.35, 0.7, n3(rp * 13.0 + 40.0));
			col *= mix(0.74, 1.20, bl); col = mix(col, col * vec3(1.18, 0.86, 0.72), 0.30 * (1.0 - bl)); col *= 1.0 - 0.34 * cr * mid; h -= cr * 0.0022 * mid; rough = clamp(rough + 0.16 - 0.30 * damp, 0.16, 0.9); spec = 0.42 + 0.24 * damp; BACKLIGHT = col * vec3(0.55, 0.28, 0.20) * (0.35 + 0.65 * ao); col += col * edge * 0.35;
		} else if (s == 5) {  // coat: tufts that lie over one another, dark at the root, a soft gleam along the back, warm light through the tips
			float tuft = n3(vec3(rp.x * 17.0, rp.y * 13.0, rp.z * 9.0)); float str = f3(rp * 3.2 + 6.0); col *= mix(0.62, 1.30, smoothstep(0.28, 0.72, tuft)); col = mix(col, col * vec3(1.22, 1.02, 0.80), 0.40 * smoothstep(0.45, 0.70, str)); h += tuft * 0.0045 * mid; rough = mix(rough, 0.62, 0.5); spec = 0.24;
			float back = smoothstep(0.1, 0.9, wn.y); col += col * back * (0.18 + 0.55 * pow(1.0 - face, 2.0)); BACKLIGHT = col * vec3(0.62, 0.46, 0.34);
		} else if (s == 7) {  // bone: stained in the hollows, polished on the ridges, fine cracks along it
			float ck = 1.0 - smoothstep(0.0, 0.030, abs(n3(vec3(rp.x * 34.0, rp.y * 9.0, rp.z * 34.0)) - 0.5)); col *= 1.0 - 0.50 * ck * mid * (1.0 - edge); h -= ck * 0.0012 * mid; col = mix(col, col * vec3(1.12, 1.0, 0.78), 0.5); rough = mix(0.62, 0.34, clamp(edge + 0.6 * smoothstep(0.55, 0.75, small), 0.0, 1.0)); BACKLIGHT = col * vec3(0.30, 0.20, 0.12);
		} else if (s == 4) { col *= mix(0.80, 1.14, smoothstep(0.35, 0.65, big)); rough = clamp(rough - 0.08, 0.1, 1.0); BACKLIGHT = col * vec3(0.45, 0.16, 0.10); }
		else if (s == 10) { col *= 0.80 + 0.45 * n3(rp * 21.0); BACKLIGHT = col * 0.30; }
	}
	if (vein > 0.0 && s != 6 && s != 9 && s != 13) { vec3 q = rp * 6.5 + 3.0 + 0.55 * vec3(small, big, n3(rp * 17.0 + 5.0)); float r = abs(n3(q) - 0.5); float r2 = abs(n3(q * 2.3 + 7.0) - 0.5) + 0.06 * smoothstep(0.05, 0.30, r); float c = max(1.0 - smoothstep(0.008, 0.036, r), 0.7 * (1.0 - smoothstep(0.006, 0.045, r2))); r = min(r, r2); float beat = 0.7 + 0.3 * sin(TIME * 2.2 + rp.y * 6.0); glow += srgb(vein_col) * c * vein * 5.0 * beat * power; col = mix(col, col * 0.25, (1.0 - smoothstep(0.05, 0.13, r)) * min(vein, 1.0) * 0.85); }
	if (frost > 0.0 && s != 6) { float up = smoothstep(-0.1, 0.8, wn.y + (small - 0.5) * 1.6); float k = clamp(up * 0.9 + 0.18 + edge * 0.4, 0.0, 1.0) * frost; col = mix(col, vec3(0.58, 0.78, 0.92) * (0.7 + 0.5 * small), k * 0.75); rough = mix(rough, 0.30, k); spec = mix(spec, 0.7, k); metal *= 1.0 - 0.6 * k; glow += vec3(0.10, 0.30, 0.48) * pow(1.0 - face, 3.0) * frost; }
	if (moss_k > 0.0 && s != 6) { float up = smoothstep(0.15, 0.75, wn.y * 0.8 + (f3(rp * 13.0) - 0.42) * 1.8); float k = up * moss_k; col = mix(col, srgb(vec3(0.33, 0.43, 0.15)) * (0.5 + 1.0 * small), k); rough = mix(rough, 1.0, k); metal *= 1.0 - k; h += k * small * 0.004 * mid; }
	if (stars > 0.0 && s != 6) { vec3 q = rp * 34.0; float d = hash2(floor(q.xy) + floor(q.z) * 17.0); float tw = 0.5 + 0.5 * sin(TIME * (1.0 + d * 3.0) + d * 40.0); float g = 1.0 - smoothstep(0.05, 0.28, length(fract(q) - 0.5)); glow += mix(vec3(0.45, 0.55, 1.0), vec3(1.0, 0.85, 1.0), d) * step(0.90, d) * g * tw * 6.0 * stars * power; glow += vec3(0.07, 0.04, 0.20) * big * pow(1.0 - face, 1.2) * stars; }
	if (weather.x + weather.y > 0.0) {      // drenched cloth is darker and gleams
		float w = max(weather.x * (0.72 + 0.28 * smoothstep(0.30, 0.62, big)), weather.y > 0.0 ? 1.0 - smoothstep(weather.y - 0.05, weather.y + 0.03, rp.y + (small - 0.5) * 0.09) : 0.0); if (s == 6 || s == 9 || s == 12 || s == 13) w = 0.0;
		float soft = s == 0 || s == 5 || s == 10 ? 1.0 : s == 1 || s == 3 ? 0.7 : 0.25; col *= 1.0 - 0.42 * w * soft; rough = mix(rough, rough * (0.42 + 0.20 * soft), w); spec = mix(spec, max(spec, 0.5), w);
	}
	if (weather.z > 0.0 && s != 6 && s != 9 && s != 12 && s != 13) { float up = smoothstep(0.25, 0.80, wn.y + (small - 0.5) * 0.9 + (big - 0.5) * 0.5); float k = up * weather.z * (s == 4 ? 0.35 : 0.9) * smoothstep(0.25, 0.7, ao); col = mix(col, vec3(0.80, 0.86, 0.92), k); rough = mix(rough, 0.9, k); metal *= 1.0 - k; }
	rough = mix(rough, rough * 0.45, wet); if (own > 0.0) glow += col * own * 5.0 * power;
	if (mid > 0.0) n = bumped(VERTEX, n, h);
	float r = pow(1.0 - face, 3.2); glow += srgb(rim_col) * r * rim * ao * (0.35 + 0.65 * smoothstep(-0.5, 0.8, wn.y)) * (0.25 + col) * (s == 10 ? 0.35 : s == 5 && !FRONT_FACING ? 0.06 : s == 5 && UV.x > 30.0 ? 0.25 : 1.0);
#ifdef BURNS
	if (gone > 0.0) { float w = f3(rp * 11.0) * 0.8 + 0.2 * small; float e = w - gone * 1.15 + 0.08; if (e < 0.0) discard; glow += srgb(gone_col) * 9.0 * (1.0 - smoothstep(0.0, 0.07, e)); }
#endif
	glow += (vec3(0.9, 0.55, 0.45) * (0.07 + 0.95 * pow(1.0 - face, 2.0))) * hurt;
	NORMAL = n; ALBEDO = col; ROUGHNESS = clamp(rough, 0.05, 1.0); METALLIC = clamp(metal, 0.0, 1.0); SPECULAR = spec; AO = ao; AO_LIGHT_AFFECT = 0.45; EMISSION = glow;
#ifdef SHEER
	if (ghost > 0.0 && s != 13 && s != 12) { float w = f3(rp * vec3(7.0, 3.5, 7.0) - vec3(0.0, TIME * 0.30, 0.0)); float ri = pow(1.0 - face, 1.7); alpha *= clamp(1.0 - ghost + ri * 0.75 + (w - 0.45) * 0.5, 0.04, 1.0) * smoothstep(0.22, 0.75, rp.y + (w - 0.5) * 0.35); EMISSION += srgb(vec3(0.50, 0.80, 1.0)) * (ri * 0.9 + 0.22 * w) * ghost * power; METALLIC *= 0.3; }
	ALPHA = alpha * (1.0 - gone);
#endif
}
