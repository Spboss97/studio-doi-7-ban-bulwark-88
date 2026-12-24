class_name Mason
extends RefCounted
## Masonry, carpentry and roofs of the other lands, for Props and Props2: squared stones with knocked-off corners and mortar behind them, arches turned stone by stone, beams with pegs, shingles and slates one by one.
## Two stuffs of their own in thing.gdshaderinc: HEWN (cut stone: chisel strokes, pits, water stains) and BEAM (old timber: cracks along the grain, silver edges).

const HEWN := 8; const BEAM := 9
const SOOT := Color("171412"); const MORTAR := Color("5f5a50"); const TURF := [Color("5d7434"), Color("7d8c42"), Color("4a5f30")]
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
## The colour of one stone among others: lighter, darker, colder, rusty.
static func tone(m: MB, col: Color, deep := 0.34) -> Color:
	var c := col.lerp(col.darkened(deep), m.r(0, 0.9)); var k := m.rng.randf()
	return Color(c.r * 0.93, c.g * 0.97, c.b * 1.05) if k > 0.80 else Color(c.r * 1.06, c.g * 0.98, c.b * 0.88) if k < 0.16 else c

# ---------------------------------------------------------------- stones and beams
## shown: which faces are ever seen (1 +x, 2 -x, 4 +y, 8 -y, 16 +z, 32 -z); the rest, buried in the wall, is not built.
## A block whose eight corners are each worn by themselves; one in four has lost a corner. As many faces as MB.box.
static func hewn(m: MB, t: Transform3D, size: Vector3, col: Color, wear := 0.03, stuff := HEWN, broken := 0.25, shown := 63) -> void:
	var s := size / 2; var most := minf(s.x, minf(s.y, s.z)) * 0.85; var long := size.max_axis_index(); var o := Vector2(m.r(0, 40), m.r(0, 40)); var c := m.shade(col, 0.08); var b := []; var lost := m.rng.randi() % 8 if m.rng.randf() < broken else -1
	for i in 8: b.append(minf(wear * (m.r(2.4, 4.2) if i == lost else m.r(0.45, 1.5)), most))
	var P := func(ax: int, i: int) -> Vector3: var w: float = b[i]; var q := V((-1 if i & 1 else 1) * (s.x - w), (-1 if i & 2 else 1) * (s.y - w), (-1 if i & 4 else 1) * (s.z - w)); q[ax] = (-s[ax] if i & (1 << ax) else s[ax]); return q
	var U := func(q: Vector3) -> Vector2: return o + Vector2(q[long], q[(long + 1) % 3] + q[(long + 2) % 3])
	var put := func(pts: Array, out: Vector3, cc: Color) -> void: m.face(pts.map(func(q): return t * (q as Vector3)), t.basis * out, cc, stuff, pts.map(U))
	var pale := c.lightened(0.10)      # broken edges are fresh stone
	for ax in 3:
		var a := 1 << ax; var a1 := 1 << ((ax + 1) % 3); var a2 := 1 << ((ax + 2) % 3)
		for lo in [0, a]:
			var out := Vector3.ZERO; out[ax] = -1.0 if lo else 1.0; var own := (shown >> (ax * 2 + (1 if lo else 0))) & 1
			if own: put.call([P.call(ax, lo), P.call(ax, lo | a1), P.call(ax, lo | a1 | a2), P.call(ax, lo | a2)], out, c)
			for hi in [0, a1]: if own or (shown >> ((ax + 1) % 3 * 2 + (1 if hi else 0))) & 1: var e0: int = lo | hi; var e1: int = e0 | a2; var oo := out; oo[(ax + 1) % 3] = -1.0 if hi else 1.0; put.call([P.call(ax, e0), P.call(ax, e1), P.call((ax + 1) % 3, e1), P.call((ax + 1) % 3, e0)], oo, pale)
	for i in 8: if shown & ((2 if i & 1 else 1) | (8 if i & 2 else 4) | (32 if i & 4 else 16)): put.call([P.call(0, i), P.call(1, i), P.call(2, i)], V(-1 if i & 1 else 1, -1 if i & 2 else 1, -1 if i & 4 else 1), pale)
## A beam hewn with the axe from a to b, with a peg at each end if pegs.
static func beam(m: MB, a: Vector3, b: Vector3, wide: float, thick: float, col: Color, up := Vector3.UP, pegs := false) -> void:
	var z := (b - a).normalized(); var x := up.cross(z)
	if x.length() < 0.01: x = Vector3.RIGHT.cross(z)
	x = x.normalized(); var y := z.cross(x); hewn(m, Transform3D(Basis(x, y, z), (a + b) / 2), V(wide * m.r(0.94, 1.06), thick, a.distance_to(b)), col, 0.016, BEAM, 0.4)
	if pegs:
		for e in [a + z * wide * 0.55, b - z * wide * 0.55]: m.tube([e + y * thick * 0.4, e + y * (thick * 0.5 + 0.022)], [0.017, 0.014], col.lightened(0.18), MB.WOOD, 6)
static func nail(m: MB, p: Vector3, out: Vector3, s := 0.014) -> void: m.tube([p, p + out * s * 0.9], [s, s * 0.6], Color("4b4744"), MB.METAL, 5)
## What gathers at the foot of a wall from a to b (out: the free side): earth, fallen chips, grass.
static func foot(m: MB, a: Vector3, b: Vector3, out: Vector3, col: Color, much := 1.0) -> void:
	var L := a.distance_to(b)
	for i in int(L * 3.4 * much): var p := a.lerp(b, m.r(0, 1)) + out * m.r(0.0, 0.16); var s := m.r(0.035, 0.105); m.stone(V(p.x, m.r(-0.02, 0.02), p.z), V(s, s * 0.62, s * 0.8), tone(m, col).darkened(0.12), 5) if i % 3 == 0 else hewn(m, T(V(p.x, s * 0.25, p.z), V(m.r(-0.3, 0.3), m.r(0, TAU), m.r(-0.3, 0.3))), V(s * 1.7, s * 0.9, s * 1.2), tone(m, col).darkened(0.1), s * 0.25)
	for i in int(L * 5.0 * much): tuft(m, a.lerp(b, m.r(0, 1)) + out * m.r(-0.02, 0.10), m.r(0.10, 0.24))
static func tuft(m: MB, p: Vector3, tall: float) -> void:
	for k in 5: var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)); var side := V(-d.z, 0, d.x) * 0.011; var c: Color = TURF[m.rng.randi() % 3]; var mid := p + d * tall * 0.16 + V(0, tall * 0.62, 0); m.face([p - side, p + side, mid + side * 0.8, p + d * tall * m.r(0.35, 0.6) + V(0, tall, 0), mid - side * 0.8], V(d.x, 1.0, d.z), c.darkened(m.r(0, 0.25)), MB.CLOTH)

# ---------------------------------------------------------------- walls
## half the width of an opening at height y. Openings with their head in the wall are pointed; those that run out of the top are straight. q: along, up, width, height
static func _half(q: Array, y: float, tall: float) -> float:
	var w: float = q[2] / 2.0; var top: float = q[1] + q[3]
	if y <= q[1] or y >= top: return 0.0
	if top > tall - 0.05: return w
	var R := w * 1.6; var ys := top - sqrt(R * R - (R - w) * (R - w))
	return w if y < ys else maxf(sqrt(maxf(R * R - (y - ys) * (y - ys), 0.0)) - (R - w), 0.0)
## Courses of blocks from a to b with mortar behind. ragged: how far the top is broken down; holes: openings, dressed with their own stones.
static func wall(m: MB, a: Vector3, b: Vector3, tall: float, thick: float, col: Color, ragged := 0.0, holes := []) -> void:
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var y := -0.10; var ph := m.r(0, 6); var out := V(-d.z, 0, d.x)
	var top := func(x: float) -> float: return tall - ragged * (0.5 + 0.5 * sin(x * 1.6 + ph))
	while y < tall - 0.03:
		var arch := holes.any(func(q): return y + 0.3 > q[1] + q[3] - q[2] and y < q[1] + q[3] and q[1] + q[3] < tall - 0.05); var hh := m.r(0.15, 0.20) if arch else m.r(0.24, 0.40); var x := -m.r(0, 0.35)
		if tall - y - hh < 0.10: hh = tall - y
		while x < L:
			var w := m.r(0.34, 0.80) * (0.75 if arch else 1.0); var parts := [[maxf(x, 0), minf(x + w, L)]]; x += w
			if L - x < 0.12: parts[0][1] = L; x = L
			for q in holes:
				var hw := _half(q, y + hh / 2, tall); var nx := []
				for p in parts: nx.append([p[0], minf(p[1], q[0] - hw)]); nx.append([maxf(p[0], q[0] + hw), p[1]])
				if hw > 0: parts = nx.filter(func(p): return p[1] - p[0] > 0.05)
			for p in parts:
				var mid: float = (p[0] + p[1]) / 2; var lw: float = p[1] - p[0]; var th := thick + m.r(-0.05, 0.05)
				if lw < 0.05 or ragged > 0 and y + hh * 0.6 > top.call(mid) * m.r(0.93, 1.0): continue
				var c := tone(m, col).darkened(0.14 if y < 0.12 else 0.0); var split := lw > 0.3 and hh > 0.27 and m.rng.randf() < 0.22
				for k in 2 if split else 1: var h2 := hh / 2 if split else hh; hewn(m, T(a + d * mid + V(0, y + h2 * (k + 0.5), 0), V(m.r(-0.012, 0.012), yaw + m.r(-0.012, 0.012), m.r(-0.012, 0.012))), V(lw - 0.022, h2 - 0.022, th), tone(m, c, 0.2), 0.026, HEWN, 0.25, 48 | (4 if ragged > 0 or y + hh > tall - 0.05 else 0) | (1 if p[1] > L - 0.02 or holes else 0) | (2 if p[0] < 0.02 or holes else 0))
		y += hh
	var n := ceili(L / 0.17); var half := thick * 0.40      # the mortar: columns, so that it follows openings and broken tops
	for i in n:
		var x0 := L * i / n + (0.02 if i == 0 else 0.0); var x1 := L * (i + 1.0) / n - (0.02 if i == n - 1 else 0.0); var mid := (x0 + x1) / 2; var spans := [[-0.1, minf((top.call(mid) as float) - (0.22 if ragged > 0 else 0.03), tall - 0.03)]]
		for q in holes:
			var lo := INF; var hi := -INF; var nx := []
			for k in 13:
				var yy: float = q[1] + q[3] * (k + 0.5) / 13.0
				if absf(mid - q[0]) < _half(q, yy, tall) + (x1 - x0) * 0.55: lo = minf(lo, yy); hi = maxf(hi, yy)
			if hi <= lo: continue
			for s in spans: nx.append([s[0], minf(s[1], lo - 0.04)]); nx.append([maxf(s[0], hi + 0.04), s[1]])
			spans = nx
		for s in spans:
			if s[1] - s[0] < 0.05: continue
			for sg: float in [-1.0, 1.0]: var e := out * half * sg; m.face([a + d * x0 + e + V(0, s[0], 0), a + d * x1 + e + V(0, s[0], 0), a + d * x1 + e + V(0, s[1], 0), a + d * x0 + e + V(0, s[1], 0)], out * sg, MORTAR, HEWN)
			m.face([a + d * x0 - out * half + V(0, s[1], 0), a + d * x1 - out * half + V(0, s[1], 0), a + d * x1 + out * half + V(0, s[1], 0), a + d * x0 + out * half + V(0, s[1], 0)], Vector3.UP, MORTAR, HEWN)
			if ragged > 0 and m.rng.randf() < 0.55: var ss := m.r(0.10, 0.19); m.stone(a + d * mid + V(0, s[1] + ss * 0.45, 0) + out * m.r(-0.3, 0.3) * thick, V(ss * 1.2, ss * 0.8, ss), tone(m, col), 7)      # loose rubble on the broken top
			elif ragged > 0 and m.rng.randf() < 0.5: tuft(m, a + d * mid + V(0, s[1] + 0.06, 0), m.r(0.12, 0.22))
	for q in holes: if q[1] + q[3] < (tall - 0.05 if ragged == 0 else top.call(q[0]) - 0.1): dress(m, a + d * q[0], d, out, q, tall, thick + 0.10, col.lightened(0.10))
	if a.y == 0.0 and thick > 0.3: for sg: float in [-1.0, 1.0]: foot(m, a + out * thick * 0.5 * sg, b + out * thick * 0.5 * sg, out * sg, col, 0.6)
## Dressed stones round an opening: jambs long and short, an arch with its keystone, a sill.
static func dress(m: MB, p: Vector3, d: Vector3, out: Vector3, q: Array, tall: float, thick: float, col: Color, edge := 0.15) -> void:
	var w: float = q[2] / 2.0; var top: float = q[1] + q[3]; var R := w * 1.6; var ys := top - sqrt(R * R - (R - w) * (R - w)); var yaw := atan2(-d.z, d.x); var y0 := maxf(q[1], -0.08); var n := maxi(2, roundi((ys - y0) / 0.27))
	for sg: float in [-1.0, 1.0]:
		for i in n: var lw := edge * (1.5 if i % 2 else 0.95); hewn(m, T(p + d * sg * (w + lw / 2 - 0.02) + V(0, lerpf(y0, ys, (i + 0.5) / n), 0), V(0, yaw, 0)), V(lw, (ys - y0) / n - 0.012, thick), tone(m, col, 0.2), 0.020)
		var k := maxi(3, roundi(R * acos((R - w) / R) / 0.15)); var most := acos((R - w) / R)
		for i in k: var an := most * (i + 0.5) / k; var rr := R + edge * 0.42; var c := V(-(R - w), 0, 0) + V(cos(an), sin(an), 0) * rr; hewn(m, Transform3D(Basis(d * sg * cos(an) + V(0, sin(an), 0), d * -sg * sin(an) + V(0, cos(an), 0), (d * sg * cos(an) + V(0, sin(an), 0)).cross(d * -sg * sin(an) + V(0, cos(an), 0))), p + d * sg * c.x + V(0, ys + c.y, 0)), V(edge * 1.1, rr * most / k - 0.008, thick), tone(m, col, 0.2), 0.016)
	hewn(m, T(p + V(0, top + edge * 0.45, 0), V(0, yaw, 0)), V(edge * 0.95, edge * 1.5, thick + 0.05), col.lightened(0.05), 0.022)
	if q[1] > 0.2: hewn(m, T(p + V(0, q[1] - 0.05, 0), V(0, yaw, 0)), V(q[2] + edge * 2.2, 0.11, thick + 0.10), tone(m, col, 0.2), 0.022)
## Rings of curved courses over a plinth, a string course half way up; mortar inside.
static func tower(m: MB, R: float, tall: float, col: Color, ragged := 0.0, taper := 0.0) -> void:
	var y := -0.12; var ph := m.r(0, 6); var row := 0; var belt := tall * 0.56; var big := R > 0.8
	while y < tall - 0.03:
		var hh := m.r(0.25, 0.38) if big else m.r(0.17, 0.24); var sill := big and y < belt and y + hh >= belt; var low := big and y < 0.42
		if sill: hh = 0.17
		if tall - y - hh < 0.12: hh = tall - y
		var rr := R - taper * y / tall + (0.07 if low else 0.05 if sill else 0.0); var a := m.r(0, 1); var end := a + TAU; var arc := (0.52 if big else 0.36)
		while a < end - 0.02:
			var w := m.r(0.62, 1.25) * arc / rr; if end - a - w < 0.3 * arc / rr: w = end - a
			var mid := a + w / 2; a += w
			if ragged > 0 and y + hh > (tall - ragged * (0.5 + 0.5 * sin(mid + ph))) * m.r(0.95, 1.0): continue
			var th := 0.34 + m.r(-0.03, 0.03); hewn(m, T(V(cos(mid) * rr, y + hh / 2, sin(mid) * rr), V(0, -mid + PI / 2, m.r(-0.012, 0.012))), V(rr * w * 1.05 - 0.014, hh - 0.020, th), (tone(m, col) if not sill else col.lightened(0.10)).darkened(0.13 if low else 0.0), 0.026, HEWN, 0.25, 16 | (4 if low or sill or ragged > 0 or y + hh > tall - 0.05 else 0) | (8 if sill else 0) | (32 if ragged > 0 or not big else 0))
		y += hh; row += 1
	m.sheet(func(u: float, w: float) -> Vector3: var a := u * TAU; var h := (tall - ragged * (0.5 + 0.5 * sin(a + ph)) - 0.16 if ragged > 0 else tall - 0.04) * w; var rr := R - taper * h / tall + 0.09; return V(cos(a) * rr, h - 0.1 * (1 - w), sin(a) * rr), 26, 3, MORTAR, HEWN, Vector2(TAU * R, tall), Vector3.UP)
	m.sheet(func(u: float, w: float) -> Vector3: var a := u * TAU; var h := (tall - ragged * (0.5 + 0.5 * sin(a + ph)) - 0.16 if ragged > 0 else tall - 0.04) * w; var rr := R - taper * h / tall - 0.12; return V(cos(a) * rr, h, sin(a) * rr), 22, 2, col.darkened(0.55), HEWN, Vector2(TAU * R, tall), Vector3.UP)
	if ragged > 0 or not big: m.tube([V(0, 0, 0), V(0, maxf(tall - ragged - 0.4, 0.1), 0)], [R - 0.14, R - taper - 0.14], col.darkened(0.6), MB.STONE, 14)
	else: m.tube([V(0, tall - 0.12, 0), V(0, tall - 0.06, 0)], [R - taper - 0.02, R - taper - 0.02], col.darkened(0.35), HEWN, 18)
	if big: for i in 9: var a := TAU * i / 9.0; var b := TAU * (i + 1) / 9.0; foot(m, V(cos(a), 0, sin(a)) * (R + 0.26), V(cos(b), 0, sin(b)) * (R + 0.26), V(cos((a + b) / 2), 0, sin((a + b) / 2)), col, 0.55)

# ---------------------------------------------------------------- roofs
## One shingle or slate: x across, z down the slope, y out. Only what is seen of it.
static func shake(m: MB, t: Transform3D, size: Vector3, col: Color, stuff: int, lower := 1.0) -> void:
	var s := size / 2; var c := m.shade(col); var o := Vector2(m.r(0, 40), m.r(0, 40)); var b := 0.007; var j := m.r(-0.014, 0.014)
	var put := func(q: Array, out: Vector3, d: float) -> void: m.face(q.map(func(p): return t * (p as Vector3)), t.basis * out, c.darkened(d), stuff, q.map(func(p): return o + Vector2(p.z, p.x + p.y)))
	var ux := s.x * lower; put.call([V(-ux, s.y, -s.z), V(ux, s.y, -s.z), V(s.x - b, s.y, s.z - b + j), V(-s.x + b, s.y, s.z - b - j)], Vector3.UP, 0.0)
	put.call([V(-s.x + b, s.y, s.z - b - j), V(s.x - b, s.y, s.z - b + j), V(s.x, s.y - b, s.z + j), V(-s.x, s.y - b, s.z - j)], V(0, 1, 1), -0.12)
	put.call([V(-s.x, s.y - b, s.z - j), V(s.x, s.y - b, s.z + j), V(s.x, -s.y, s.z + j), V(-s.x, -s.y, s.z - j)], V(0, 0, 1), 0.22)
	for e: float in [-1.0, 1.0]: put.call([V(e * ux, s.y, -s.z), V(e * (s.x - b), s.y, s.z - b), V(e * s.x, -s.y, s.z), V(e * ux, -s.y, -s.z)], V(e, 0.2, 0), 0.16)
static func _slate(col: Color) -> bool: return col.b > col.r
static func _tile(m: MB, col: Color, x: float, t: float) -> Color:
	var c := col.lerp(col.darkened(0.42), m.r(0, 1)).lerp(Color(0.60, 0.57, 0.50), m.r(0, 0.16)); return c.lerp(Haven.MOSS, clampf((Haven.waves(x * 1.3, t * 5.0) - 0.62) * 2.4, 0.0, 0.6) * (0.4 + 0.6 * t))
## Two slopes, the ridge along x, over battens and rafters. gone: the share that has fallen off, in patches, so that the bones of the roof show.
static func roof(m: MB, W: float, D: float, y0: float, rise: float, col: Color, gone := 0.0) -> void:
	var a := atan2(rise, D / 2); var over := 0.3; var long := Vector2(D / 2 + over, rise * (D / 2 + over) / (D / 2)).length(); var L := W / 2 + 0.22; var stuff := HEWN if _slate(col) else MB.WOOD; var rows := maxi(3, int(long / 0.195)); var ph := m.r(0, 9); var wood := col.darkened(0.42) if not _slate(col) else Props.DARKW
	var on := func(d: float, x: float, lift: float, sg: float) -> Vector3: return V(x, y0 + rise - sin(a) * d + cos(a) * lift - 0.045 * (1.0 - pow(absf(x) / L, 4.0)) * (1.0 - d / long), sg * (cos(a) * d + sin(a) * lift))      # an old ridge sags
	for sg: float in [-1.0, 1.0]:
		for j in rows:
			var x := -L - m.r(0, 0.12)
			while x < L - 0.03:
				var w := m.r(0.13, 0.25); var x1 := minf(x + w, L); var x0 := maxf(x, -L); var mid := (x0 + x1) / 2; x += w; var t := (j + 0.5) / rows
				if x1 - x0 < 0.05 or gone > 0 and Haven.waves(mid * 1.5 + ph, t * 3.0 + sg * 2.0) * 0.75 + m.rng.randf() * 0.35 < gone * 0.95: continue
				var slip := 0.05 * m.rng.randf() + (0.10 if m.rng.randf() < 0.025 + gone * 0.1 else 0.0); var p: Vector3 = on.call(long * t + slip, mid, 0.052, sg); var turn := T(p) * T(Vector3.ZERO, V(0, 0.0 if sg > 0 else PI, 0)) * T(Vector3.ZERO, V(a - 0.075 + m.r(-0.015, 0.03), 0, 0)) * T(Vector3.ZERO, V(0, m.r(-0.035, 0.035), 0)); shake(m, turn, V((x1 - x0) * 0.95, 0.022 if _slate(col) else 0.030, long / rows * 1.8), _tile(m, col, mid + ph, t), stuff)
		var nb := maxi(3, int(long / 0.36))
		if gone < 0.05: m.sheet(func(u: float, v: float) -> Vector3: return on.call(long * v * 0.985, lerpf(-L + 0.03, L - 0.03, u), -0.02, sg), 4, 2, Color("2e2620"), MB.WOOD, Vector2(W, long), V(0, -1, -sg))
		else: for k in nb: if gone < 0.4 or m.rng.randf() > 0.2: beam(m, on.call(long * (k + 0.6) / nb, -L + m.r(0, 0.1), 0.0, sg), on.call(long * (k + 0.6) / nb, L - m.r(0, 0.4) * gone, 0.0, sg), 0.05, 0.022, wood, V(0, cos(a), sg * sin(a)))
		var nr := maxi(2, roundi(W / 0.62)); for k in nr + 1: var x := lerpf(-L + 0.09, L - 0.09, float(k) / nr); beam(m, on.call(0.04, x, -0.065, sg), on.call(long - 0.03, x, -0.065, sg), 0.075, 0.095, wood, V(0, cos(a), sg * sin(a)))
		for e: float in [-1.0, 1.0]: beam(m, on.call(0.0, e * (L + 0.02), 0.0, sg), on.call(long + 0.02, e * (L + 0.02), 0.0, sg), 0.045, 0.17, wood.lightened(0.10), V(0, cos(a), sg * sin(a)))      # barge boards
	var rn := maxi(3, int(L * 2 / 0.42))
	for k in rn: if gone < 0.3 or m.rng.randf() > gone * 0.8: for sg: float in [-1.0, 1.0]: var x0 := lerpf(-L - 0.03, L + 0.03, float(k) / rn); var x1 := lerpf(-L - 0.03, L + 0.03, (k + 1.0) / rn) + 0.02; m.board(on.call(0.055, x0, 0.092 + 0.006 * (k % 2), sg), on.call(0.055, x1, 0.092, sg), 0.15, 0.028, col.darkened(0.25 + m.r(0, 0.12)), V(0, cos(a), sg * sin(a)), stuff, 0.008)
## A pointed hat of shingles or slates over a round tower, with a skirt of rafters under it and a lead knob on top.
static func cone(m: MB, R: float, y: float, tall: float, col: Color) -> void:
	var sl := atan2(tall, R); var long := Vector2(R, tall).length() + 0.10; var rows := maxi(6, int(long / 0.17)); var stuff := HEWN if _slate(col) else MB.WOOD
	for j in rows:
		var t := float(j) / rows; var rr := (R + 0.05) * (1.0 - t) + 0.02; var n := maxi(6, int(TAU * rr / 0.20)); var o := m.r(0, 1); var up := (R + 0.05) * maxf(1.0 - t - 1.5 / rows, 0.0) + 0.02
		for i in n:
			var a := TAU * (i + o + m.r(-0.08, 0.08)) / n; var q := T(V(cos(a) * rr * 0.965, y + tall * t + 0.07, sin(a) * rr * 0.965), V(0, -a + PI / 2, 0)) * T(Vector3.ZERO, V(sl - 0.09 + m.r(-0.02, 0.03), 0, m.r(-0.03, 0.03))); shake(m, q, V(TAU * rr / n * 0.99, 0.026, long / rows * 1.7), _tile(m, col, a * R, 1.0 - t), stuff, clampf(up / rr * 1.1, 0.1, 1.0))
	m.tube([V(0, y + 0.02, 0), V(0, y + tall * 0.97, 0)], [R * 0.95, 0.02], Color("2e2620"), MB.WOOD, 18, 0.0, Vector3.ZERO, false)
	var nr := int(TAU * R / 0.42); for i in nr: var a := TAU * i / nr; var d := V(cos(a), 0, sin(a)); beam(m, d * R * 0.55 + V(0, y - 0.02, 0), d * R * 1.02 + V(0, y - 0.03, 0), 0.07, 0.08, Props.DARKW)
	m.tube([V(0, y + tall - 0.16, 0), V(0, y + tall + 0.02, 0), V(0, y + tall + 0.05, 0)], [0.13, 0.05, 0.05], Color("6a6e73"), MB.METAL, 10); m.ball(V(0, y + tall + 0.11, 0), V(0.075, 0.075, 0.075), Color("6a6e73"), MB.METAL, 10, 6); m.tube([V(0, y + tall + 0.16, 0), V(0, y + tall + 0.46, 0)], [0.022, 0.008], Props.IRON, MB.METAL, 6)

# ---------------------------------------------------------------- a bridge
## Of stone, along +z from 0 to long: worn slabs, parapets with coping, an arch turned under it. The way over it is Land.deck_at.
static func bridge(s: int, long: float, wide: float, col: Color) -> MB:
	var m := MB.new(s); var n := int(long / 0.40); var slope := func(t: float) -> float: return -atan((Land.deck_at(minf(t + 0.02, 1.0)) - Land.deck_at(maxf(t - 0.02, 0.0))) / (0.04 * long))
	for i in n:
		var t := (i + 0.5) / n; var y := Land.deck_at(t); var up: float = slope.call(t); var x := -wide
		while x < wide - 0.02:      # flags of unlike width, the middle worn hollow and light by feet
			var w := m.r(0.30, 0.62); if wide - x - w < 0.22: w = wide - x
			var mid := x + w / 2; x += w; var worn := 1.0 - absf(mid) / wide; hewn(m, T(V(mid, y - 0.145 - 0.012 * worn + m.r(-0.007, 0.005), t * long), V(up + m.r(-0.012, 0.012), m.r(-0.01, 0.01), m.r(-0.012, 0.012))), V(w - 0.020, 0.28, long / n - 0.016), tone(m, col).lightened(0.10 * worn), 0.022)
	hewn(m, T(V(0, Land.deck_at(0.5) - 0.40, long / 2)), V(wide * 1.6, 0.30, long * 0.42), MORTAR, 0.02)
	for sg: float in [-1.0, 1.0]:
		var z := 0.0; var k := 0
		while z < long - 0.05:      # parapet: two courses and a coping that sits a little proud
			var w := m.r(0.42, 0.72); if long - z - w < 0.3: w = long - z
			var t := (z + w / 2) / long; var y := Land.deck_at(t); var up: float = slope.call(t); var x := sg * (wide + 0.10); z += w; k += 1
			hewn(m, T(V(x, y - 0.02, z - w / 2), V(up, 0, 0)), V(0.30, 0.24, w - 0.018), tone(m, col), 0.026); hewn(m, T(V(x, y + 0.21, z - w / 2 + 0.06), V(up, 0, 0)), V(0.27, 0.21, w - 0.018), tone(m, col), 0.026)
			if m.rng.randf() > 0.10: hewn(m, T(V(x, y + 0.355, z - w / 2), V(up, m.r(-0.02, 0.02), m.r(-0.03, 0.03))), V(0.36, 0.10, w - 0.012), tone(m, col).lightened(0.10), 0.024)
			elif k % 2: tuft(m, V(x, y + 0.31, z - w / 2), 0.16)
			for q in 3: hewn(m, T(V(sg * (wide - 0.02), y - 0.26 - 0.22 * q, z - w / 2 + (0.09 if q % 2 else 0.0)), V(up, 0, 0)), V(0.34, 0.205, w - 0.018), tone(m, col).darkened(0.10 + 0.08 * q), 0.026)      # the spandrel
		for e: float in [0.02, 0.98]: var y := Land.deck_at(e); hewn(m, T(V(sg * (wide + 0.10), y + 0.20, e * long)), V(0.42, 0.95, 0.42), tone(m, col, 0.15), 0.035); hewn(m, T(V(sg * (wide + 0.10), y + 0.73, e * long)), V(0.50, 0.12, 0.50), col.lightened(0.10), 0.03); hewn(m, T(V(sg * (wide + 0.10), y + 0.84, e * long), V(0, PI / 4, 0)), V(0.26, 0.12, 0.26), col, 0.05)      # end posts
	var na := maxi(9, int(long / 0.34))
	for i in na:      # the arch: voussoirs on both faces, the vault between them
		var t := (i + 0.5) / na; var an := PI * t; var p := V(0, Land.deck_at(t) - 0.66 - 0.55 * absf(cos(an)), t * long); var tilt: float = -atan2(0.55 * sin(an) * signf(cos(an)) * PI / long + (Land.deck_at(minf(t + 0.02, 1.0)) - Land.deck_at(maxf(t - 0.02, 0.0))) / (0.04 * long), 1.0)
		for sg: float in [-1.0, 1.0]: hewn(m, T(V(sg * (wide - 0.01), p.y - 0.16, p.z), V(tilt, 0, 0)), V(0.42, 0.44, long / na * 0.97), tone(m, col).lightened(0.04), 0.03)
		hewn(m, T(V(0, p.y - 0.06, p.z), V(tilt, 0, 0)), V(wide * 1.7, 0.42, long / na * 1.02), tone(m, col).darkened(0.30), 0.03)
	for e: float in [0.0, 1.0]: for sg: float in [-1.0, 1.0]: for k in 4: tuft(m, V(sg * (wide + m.r(0.05, 0.35)), Land.deck_at(e) + 0.0, e * long + m.r(-0.3, 0.3)), m.r(0.14, 0.26))
	return m

# ---------------------------------------------------------------- the smithy's hearth
## Of fieldstone below and brick above, an arched mouth to +z, soot where the smoke licks out. Coals lie where the flames of world.gd stand.
static func forge(s: int) -> MB:
	var m := MB.new(s); var brick := Color("7d5746"); var grey := Props.GREY; var kind := s % 3
	var black := func(p: Vector3) -> float: var q := V(p.x, maxf(p.y - 1.05, 0.0) * 0.62 - maxf(1.05 - p.y, 0) * 1.4, 0); return clampf(1.45 - q.length() / 0.62, 0.0, 0.94) if p.z > 0.2 else 0.0      # how much soot lies there
	var ring := func(y: float, w: float, d: float, hh: float, len0: float, len1: float, col: Color, deep: float, half: float, wear: float) -> void:
		for side in 4:
			var L: float = w if side % 2 == 0 else d; var o: float = (d if side % 2 == 0 else w) / 2; var x := -L / 2 + (0.10 if side % 2 else 0.0); var end := L / 2 - (0.10 if side % 2 else 0.0)
			while x < end - 0.02:
				var b := m.r(len0, len1); if end - x - b < len0 * 0.6: b = end - x
				var x0 := x; var x1 := x + b; x += b
				if side == 0 and half > 0:
					if (x0 + x1) / 2 > 0: x0 = maxf(x0, half)
					else: x1 = minf(x1, -half)
				if x1 - x0 < 0.05: continue
				var p := V((x0 + x1) / 2, y + hh / 2, o - deep / 2).rotated(Vector3.UP, PI / 2 * side); var c := tone(m, col).lerp(SOOT, black.call(p) as float)
				hewn(m, T(p, V(m.r(-0.015, 0.015), PI / 2 * side + m.r(-0.025, 0.025), m.r(-0.015, 0.015))), V(x1 - x0 - 0.016, hh - 0.016, deep + m.r(-0.02, 0.03)), c, wear, HEWN, 0.25, 16 | (4 if y > 1.45 and y < 2.2 else 0) | (3 if side == 0 and half > 0 or x0 < -L / 2 + 0.12 or x1 > L / 2 - 0.12 else 0))
	var gap := func(y: float) -> float: return 0.0 if y < 0.40 or y > 1.28 else 0.43 if y < 0.90 else maxf(sqrt(maxf(0.43 * 0.43 - (y - 0.90) * (y - 0.90) * 1.35, 0.0)), 0.0)
	var y := -0.12
	for hh: float in [0.21, 0.18, 0.19]: ring.call(y, 1.80, 1.40, hh, 0.22, 0.46, grey, 0.26, 0.0, 0.034); y += hh
	m.box(T(V(0, 0.18, 0)), V(1.5, 0.52, 1.1), MORTAR, MB.STONE)
	hewn(m, T(V(0, 0.475, 0.585)), V(1.06, 0.09, 0.34), grey.lerp(SOOT, 0.55), 0.03)      # the hearth stone
	y = 0.46
	while y < 1.40: ring.call(y, 1.72, 1.32, 0.105, 0.16, 0.27, brick, 0.20, gap.call(y + 0.05), 0.014); y += 0.105
	for sg: float in [-1.0, 1.0]: m.box(T(V(sg * 0.66, 0.92, 0)), V(0.34, 0.92, 1.18), MORTAR.darkened(0.3), MB.STONE)
	m.box(T(V(0, 0.95, -0.36)), V(1.2, 1.1, 0.16), SOOT, MB.STONE); m.box(T(V(0, 1.36, 0.0)), V(1.4, 0.10, 1.16), SOOT, MB.STONE); m.box(T(V(0, 0.36, 0)), V(1.3, 0.10, 1.1), SOOT, MB.STONE)
	for i in 11: var a := PI * (i + 0.5) / 11.0; var p := V(-cos(a) * 0.49, 0.90 + sin(a) * 0.44, 0.595); hewn(m, T(p, V(0, 0, PI / 2 - a)), V(0.125, 0.20, 0.22), tone(m, grey.lightened(0.06)).lerp(SOOT, 0.80 - 0.10 * absf(i - 5)), 0.020)      # the arch over the mouth
	hewn(m, T(V(0, 1.42, 0.62)), V(0.17, 0.26, 0.24), grey.lerp(SOOT, 0.72), 0.024)
	hewn(m, T(V(0, 1.45, 0)), V(1.84, 0.10, 1.44), tone(m, grey).lerp(SOOT, 0.55), 0.03)      # a ledge, then the hood
	y = 1.50
	while y < 2.10: var k := (y - 1.50) / 0.60; ring.call(y, lerpf(1.58, 0.80, pow(k, 0.8)), lerpf(1.20, 0.74, pow(k, 0.8)), 0.112, 0.15, 0.26, brick.lerp(grey, 0.2), 0.18, 0.0, 0.016); y += 0.112
	while y < 3.26: ring.call(y, 0.70, 0.66, 0.112, 0.15, 0.26, brick.lerp(SOOT, 0.60 * smoothstep(2.6, 3.3, y)), 0.16, 0.0, 0.016); y += 0.112
	m.tube([V(0, 1.45, 0), V(0, 2.08, 0), V(0, 3.2, 0)], [0.80, 0.32, 0.26], MORTAR.darkened(0.45), MB.STONE, 4, 0.0, V(1, 0, 1), false)
	for e in [[0.84, 0.07, 0.0], [0.94, 0.09, 0.09]]: for side in 4: hewn(m, T(V(0, y + 0.05 + e[2], e[0] / 2 - 0.10).rotated(Vector3.UP, PI / 2 * side), V(0, PI / 2 * side, 0)), V(e[0] - 0.02, e[1], 0.22), grey.lerp(SOOT, 0.45), 0.02)
	m.box(T(V(0, y + 0.10, 0)), V(0.42, 0.10, 0.42), Color("0b0908"), MB.STONE)
	for i in 64: var a := m.r(0, TAU); var q := sqrt(m.r(0, 1)); var hot := 1.0 - q; m.stone(V(cos(a) * q * 0.40, 0.42 + 0.13 * hot + m.r(0, 0.03), 0.12 + sin(a) * q * 0.38), Vector3.ONE * m.r(0.035, 0.075), Color("2a2220") if i % 3 == 0 or hot < 0.12 else Props.glow(Color("ff5a16").lerp(Color("ffb848"), hot * m.r(0.5, 1.0)), clampf(hot * 1.2 + m.r(-0.1, 0.1), 0.25, 0.95)), 4)
	for i in 16: var s2 := m.r(0.02, 0.05); m.stone(V(m.r(-0.55, 0.55), 0.53 if i % 2 else 0.01, m.r(0.55, 0.72) if i % 2 else m.r(0.74, 0.98)), Vector3.ONE * s2, Color("26201d").lightened(m.r(0, 0.12)), 4)      # cinders fallen out
	# tools of the trade on the free sides: tongs and a rake on pegs, a bellows whose snout goes in at the back
	var iron := Props.IRON; var sd := 1.0 if kind != 1 else -1.0
	m.at = T(V(sd * 0.88, 0, 0), V(0, sd * PI / 2, 0)); m.board(V(-0.50, 1.26, 0.03), V(0.50, 1.26, 0.03), 0.09, 0.05, Props.OLD, V(0, 1, 0), BEAM)
	for k in 4: var x := -0.38 + 0.25 * k; m.tube([V(x, 1.26, 0.05), V(x, 1.28, 0.12)], [0.013, 0.011], iron, MB.METAL, 5)
	for sg: float in [-1.0, 1.0]: m.tube([V(-0.38 + sg * 0.045, 0.62, 0.10), V(-0.38 + sg * 0.018, 0.98, 0.10), V(-0.38, 1.08, 0.10), V(-0.38 - sg * 0.045, 1.17, 0.10), V(-0.38 - sg * 0.012, 1.25, 0.10)], [0.011, 0.012, 0.016, 0.014, 0.010], iron, MB.METAL, 6)
	m.tube([V(-0.13, 0.52, 0.10), V(-0.13, 1.30, 0.10)], [0.012, 0.012], iron, MB.METAL, 6); m.box(T(V(-0.13, 0.53, 0.11)), V(0.17, 0.035, 0.05), iron, MB.METAL, 0.008); m.tube([V(0.12, 0.74, 0.10), V(0.12, 1.31, 0.10)], [0.018, 0.015], Props.OAK, MB.WOOD, 7); m.box(T(V(0.12, 0.76, 0.10)), V(0.15, 0.075, 0.075), iron, MB.METAL, 0.012)
	for k in 9: var a := TAU * k / 9.0; var a1 := TAU * (k + 1) / 9.0; m.tube([V(0.37 + sin(a) * 0.09, 1.17 + cos(a) * 0.09, 0.10), V(0.37 + sin(a1) * 0.09, 1.17 + cos(a1) * 0.09, 0.10)], [0.012, 0.012], iron.darkened(0.2), MB.METAL, 5)
	m.at = Transform3D.IDENTITY
	for q in [[V(-0.90, 0, 0.70), V(-0.45, 0, 0.70), V(0, 0, 1)], [V(0.45, 0, 0.70), V(0.90, 0, 0.70), V(0, 0, 1)], [V(-0.9, 0, -0.7), V(0.9, 0, -0.7), V(0, 0, -1)], [V(-0.9, 0, -0.7), V(-0.9, 0, 0.7), V(-1, 0, 0)], [V(0.9, 0, -0.7), V(0.9, 0, 0.7), V(1, 0, 0)]]: foot(m, q[0], q[1], q[2], grey, 0.7)
	return m

# ---------------------------------------------------------------- the house of the inland villages
## Oak frame on a fieldstone footing, limewash between the posts, its door to +z and the lit window at x 1. s: one under shingles, one under straw, one boarded in the gables. burnt: what fire leaves of it.
static func house(s: int, burnt: bool) -> MB:
	var m := MB.new(s); var W := 3.1; var D := 2.5; var H := 1.80; var R := 1.35; var z := D / 2; var kind := (s + 2) % 3; var wood := Color("332b26") if burnt else Props.DARKW.lerp(Haven.GREYWOOD, 0.12); var paint: Color = [Color("6d4a2f"), Color("4d6660"), Color("7b3f31")][kind]
	Haven._rubble(m, V(-W / 2, 0, z), V(W / 2, 0, z), 0.40, 0.30, Haven.STONE.darkened(0.45 if burnt else 0.0), [[W / 2, -1, 0.84, 3]]); Haven._rubble(m, V(-W / 2, 0, -z), V(W / 2, 0, -z), 0.40, 0.30, Haven.STONE.darkened(0.45 if burnt else 0.0))
	for x: float in [-W / 2, W / 2]: Haven._rubble(m, V(x, 0, -z), V(x, 0, z), 0.40, 0.30, Haven.STONE.darkened(0.45 if burnt else 0.0))
	if burnt: _ruin(m, W, D, H, R, wood); return m
	m.box(T(V(0, 1.0, 0)), V(W - 0.30, 1.6, D - 0.30), Color("2b231c"))
	var flat := func(_x: float) -> float: return H - 0.02
	var gable := func(x: float) -> float: return H + 0.02 + R * (1.0 - absf(x) / z) * 0.96
	for turn in 4:
		m.at = T(Vector3.ZERO, V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var hs := [[0.0, 0.0, 0.84, 1.52], [1.0, 0.84, 0.56, 0.54]] if turn == 0 else ([[0.0, 0.94, 0.42, 0.42]] if turn == 1 + kind else [])
		if turn % 2 and kind == 2: Haven._wash(m, -w / 2, w / 2, 0.38, flat, d + 0.01, turn * 2.0 + s, hs); Haven._planks(m, -w / 2, w / 2, H, gable, d + 0.03, Props.OLD)
		else: Haven._wash(m, -w / 2, w / 2, 0.38, flat if turn % 2 == 0 else gable, d + 0.01, turn * 2.0 + s, hs)
		var f := d + 0.045; var up := V(0, 0, 1)
		if turn: beam(m, V(-w / 2 - 0.05, 0.43, f - 0.01), V(w / 2 + 0.05, 0.43, f - 0.01), 0.14, 0.15, wood, up)      # sill
		else: for sg: float in [-1.0, 1.0]: beam(m, V(sg * 0.49, 0.43, f - 0.01), V(sg * (w / 2 + 0.05), 0.43, f - 0.01), 0.14, 0.15, wood, up)
		beam(m, V(-w / 2 - 0.02, H - 0.14, f - 0.02), V(w / 2 + 0.02, H - 0.14, f - 0.02), 0.14, 0.14, wood, up)
		for e: float in [-1.0, 1.0]: beam(m, V(e * (w / 2 - 0.03), 0.48, f), V(e * (w / 2 - 0.03), H - 0.10, f), 0.17, 0.16, wood, up, true)
		if turn % 2 == 0:
			for x: float in ([-0.52, 0.52] if turn == 0 else [-0.52, 0.52]): beam(m, V(x, 0.10 if turn == 0 else 0.48, f), V(x, H - 0.10, f), 0.14, 0.15, wood, up, true)
			for e: float in [-1.0, 1.0]: if turn or e < 0: beam(m, V(e * 0.60, 0.50, f - 0.02), V(e * (w / 2 - 0.12), H - 0.14, f - 0.02), 0.12, 0.12, wood, up, true)
			if turn == 0: beam(m, V(0.58, 0.74, f - 0.02), V(w / 2 - 0.1, 0.74, f - 0.02), 0.10, 0.12, wood, up)
		else:
			beam(m, V(0, H, f), V(0, H + R * 0.92, f), 0.13, 0.13, wood, up, true); beam(m, V(-w * 0.27, H + R * 0.44, f), V(w * 0.27, H + R * 0.44, f), 0.12, 0.12, wood, up, true)
			for e: float in [-1.0, 1.0]: if hs.is_empty(): beam(m, V(e * 0.06, 0.52, f - 0.02), V(e * (w / 2 - 0.12), H - 0.14, f - 0.02), 0.12, 0.12, wood, up, true)
			if hs: Haven._window(m, 0.0, 1.15, d + 0.05, 0.38, 0.38, paint, false, true, 0.0)
	m.at = Transform3D.IDENTITY; Haven._door(m, 0.0, z + 0.03, 0.74, 1.44, paint); Haven._window(m, 1.0, 1.11, z + 0.07, 0.50, 0.50, paint, kind != 2, true, 0.55)
	if kind == 1: Haven._thatch(m, W, D, H + 0.10, R, 0.34, float(s))
	else: roof(m, W, D, H + 0.03, R, Color("6f5138") if kind == 2 else Color("80715c"))
	Haven._chimney(m, -0.95, -0.42, H + 0.5, H + R + 0.55, 0.46)
	# what leans at its walls
	for k in 15: var row := k / 6; var col := k % 6; m.tube([V(-W / 2 + 0.16 + 0.125 * (col + row * 0.5), 0.07 + row * 0.108, z + 0.17), V(-W / 2 + 0.16 + 0.125 * (col + row * 0.5), 0.07 + row * 0.108, z + 0.17 + m.r(0.26, 0.32))], [0.056, 0.054], Props.OAK.darkened(m.r(0.0, 0.35)), MB.BARK, 7, 0.05)
	Haven._bucket(m, V(1.36, 0, z + 0.34), 0.78); m.at = T(V(-W / 2 - 0.16, 0, 0.55), V(0, 0, -0.12)); m.tube([V(0, 0, 0), V(0, 1.42, 0)], [0.016, 0.014], Props.OAK, MB.WOOD, 6); m.box(T(V(0, 1.42, 0)), V(0.05, 0.035, 0.32), Props.OLD, MB.WOOD, 0.008); for k in 7: m.tube([V(0.0, 1.41, -0.14 + 0.046 * k), V(0.07, 1.35, -0.14 + 0.046 * k)], [0.007, 0.004], Props.OLD, MB.WOOD, 4)      # a rake
	m.at = Transform3D.IDENTITY; Haven._lantern(m, V(-0.68, 1.50, z + 0.26)); m.tube([V(-0.62, 1.55, z + 0.08), V(-0.68, 1.51, z + 0.28)], [0.013, 0.011], Props.IRON, MB.METAL, 5)
	_feet(m, W, D, Haven.STONE, 1.0); return m
static func _feet(m: MB, W: float, D: float, col: Color, much: float) -> void:
	var x := W / 2 + 0.16; var z := D / 2 + 0.16
	for q in [[V(-x, 0, z), V(-0.5, 0, z), V(0, 0, 1)], [V(0.5, 0, z), V(x, 0, z), V(0, 0, 1)], [V(-x, 0, -z), V(x, 0, -z), V(0, 0, -1)], [V(-x, 0, -z), V(-x, 0, z), V(-1, 0, 0)], [V(x, 0, -z), V(x, 0, z), V(1, 0, 0)]]: foot(m, q[0], q[1], q[2], col, much)
static func _ruin(m: MB, W: float, D: float, H: float, R: float, wood: Color) -> void:
	var z := D / 2; var clay := Color("8b7f6c"); var up := V(0, 0, 1); var ph := m.r(0, 6)
	for turn in 4:      # what clay still hangs in the frame, black towards the top where the fire came out
		m.at = T(Vector3.ZERO, V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var n := int(w / 0.09)
		for i in n:
			var x0 := lerpf(-w / 2, w / 2, float(i) / n); var x1 := lerpf(-w / 2, w / 2, (i + 1.0) / n); var mid := (x0 + x1) / 2
			if turn == 0 and (absf(mid) < 0.46 or mid > 0.5): continue
			var top := H * (0.42 + 0.62 * Haven.waves(mid * 1.9 + ph, turn * 3.0)) if turn != 2 else H * (0.75 + 0.3 * Haven.waves(mid * 1.6 + ph, 1.0)); top = minf(top, H - 0.03)
			for k in 5: var a := lerpf(0.36, top, k / 5.0); var b := lerpf(0.36, top, (k + 1) / 5.0); for sg: float in [-1.0, 1.0]: m.face([V(x0, a, d + 0.035 * sg), V(x1, a, d + 0.035 * sg), V(x1, b + (m.r(-0.05, 0.05) if k == 4 else 0.0), d + 0.035 * sg), V(x0, b, d + 0.035 * sg)], V(0, 0, sg), clay.lerp(SOOT, clampf(0.25 + 0.75 * k / 5.0 + 0.4 * (Haven.waves(mid * 3.0, a * 3.0) - 0.5), 0.05, 0.95)), MB.STONE, [Vector2(x0, a), Vector2(x1, a), Vector2(x1, b), Vector2(x0, b)])
			if i % 2 == 0 and top < H - 0.15: m.tube([V(mid, top - 0.1, d), V(mid + m.r(-0.03, 0.03), minf(top + m.r(0.08, 0.32), H - 0.05), d)], [0.012, 0.006], wood.darkened(0.2), MB.WOOD, 4)      # charred wattle
		for x: float in ([-w / 2, -0.50, 0.50, w / 2] if turn % 2 == 0 else [0.0]):
			var stump := H - 0.06 - (m.r(0.5, 1.0) if turn == 0 and x > 0.6 else 0.0); beam(m, V(x, 0.10, d), V(x + m.r(-0.03, 0.03), stump, d + m.r(-0.03, 0.03)), 0.16, 0.16, wood, up); if stump < H - 0.2: _charred(m, V(x, stump, d), 0.15)
		if turn: beam(m, V(-w / 2 - 0.08, H, d), V(w / 2 + 0.08, H - (0.10 if turn == 1 else 0.0), d), 0.16, 0.16, wood, up)
		if turn % 2: for e: float in [-1.0, 1.0]: beam(m, V(e * 0.08, 0.5, d), V(e * (w / 2 - 0.1), H - 0.12, d), 0.11, 0.11, wood, up)
	m.at = Transform3D.IDENTITY; beam(m, V(-W / 2 - 0.1, H, z), V(0.62, H - 0.03, z), 0.16, 0.16, wood, up); _charred(m, V(0.64, H - 0.03, z), 0.14)
	roof(m, W, D, H + 0.03, R, Color("463c34"), 0.62)
	for i in 6: var a := V(m.r(-1.3, 1.3), 0.10, m.r(-0.7, 0.8)); var an := m.r(0, TAU); beam(m, a, a + V(cos(an) * m.r(0.7, 1.3), m.r(0.0, 0.5), sin(an) * m.r(0.4, 0.8)), 0.12, 0.10, SOOT.lightened(0.05))
	for i in 3: var a := V(m.r(-1.2, 1.3), 0.06, z + m.r(0.25, 0.6)); beam(m, a, a + V(m.r(-0.9, 0.9), m.r(0.0, 0.22), m.r(-0.1, 0.35)), 0.11, 0.09, SOOT.lightened(0.06))
	m.ball(V(0, 0.02, 0), V(1.25, 0.16, 0.95), Color("37322e"), MB.STONE, 16, 6)      # ash
	for i in 26: var a := m.r(0, TAU); var q := sqrt(m.r(0, 1)); m.stone(V(cos(a) * q * 1.15, 0.16 * (1.0 - q * q) + 0.02, sin(a) * q * 0.85), Vector3.ONE * m.r(0.035, 0.08), Color("231d1a") if i % 5 < 3 else Props.glow(Color("ff5418").lerp(Color("ffa038"), m.r(0, 0.6)), m.r(0.5, 0.9)), 4)
	# the chimney outlives the house
	Haven._chimney(m, -0.95, -0.42, 0.0, H + R + 0.15, 0.62); _feet(m, W, D, Color("4c4641"), 0.8)
static func _charred(m: MB, p: Vector3, w: float) -> void: for k in 5: var a := TAU * k / 5.0 + m.r(-0.3, 0.3); m.tube([p + V(cos(a) * w * 0.3, -0.06, sin(a) * w * 0.3), p + V(cos(a) * w * 0.22, m.r(0.05, 0.20), sin(a) * w * 0.22)], [w * 0.30, 0.004], SOOT, MB.WOOD, 5)

# ---------------------------------------------------------------- doors and windows in stone
## In a wall that looks to +z, its outer face at depth z: a pointed door of planks with straps, in a frame of dressed stones that stands a little proud. Middle at x, foot at y.
static func door(m: MB, x: float, y: float, z: float, w: float, h: float, col: Color, stone: Color) -> void:
	var q := [0.0, 0.0, w, h]; var n := maxi(4, roundi(w / 0.15)); m.box(T(V(x, y + h * 0.45, z - 0.03)), V(w * 1.02, h * 0.9, 0.03), Color("120d0a"), MB.LEATHER)
	for i in n:
		var px := -w / 2 + (i + 0.5) * w / n; var tall := h - 0.02
		while tall > h * 0.5 and _half(q, tall, h + 1.0) < absf(px) - w / n * 0.3: tall -= 0.02
		hewn(m, T(V(x + px, y + tall / 2, z + m.r(-0.004, 0.006))), V(w / n - 0.010, tall, 0.05), col.lerp(Haven.GREYWOOD, m.r(0.05, 0.25)).darkened(m.r(0, 0.15)), 0.010, BEAM, 0.1, 16)
	for e: float in [0.20, 0.62]:
		m.box(T(V(x - w * 0.06, y + h * e, z + 0.036)), V(w * 0.80, 0.060, 0.018), Props.IRON, MB.METAL, 0.006); m.ball(V(x + w * 0.36, y + h * e, z + 0.038), V(0.045, 0.045, 0.014), Props.IRON, MB.METAL, 8, 5)
		for k in 4: nail(m, V(x - w * 0.40 + w * 0.22 * k, y + h * e, z + 0.044), V(0, 0, 1), 0.017)
	for k in 9: var a := TAU * k / 9.0; var b := TAU * (k + 1) / 9.0; m.tube([V(x + w * 0.30 + sin(a) * 0.05, y + h * 0.42 + cos(a) * 0.05, z + 0.055), V(x + w * 0.30 + sin(b) * 0.05, y + h * 0.42 + cos(b) * 0.05, z + 0.055)], [0.010, 0.010], Props.IRON, MB.METAL, 5)
	dress(m, V(x, y, z + 0.02), V(1, 0, 0), V(0, 0, 1), q, h + 1.0, 0.26, stone, 0.14); hewn(m, T(V(x, y - 0.02, z + 0.20)), V(w + 0.34, 0.14, 0.34), tone(m, stone), 0.03); hewn(m, T(V(x + 0.03, y - 0.09, z + 0.44)), V(w + 0.10, 0.14, 0.28), tone(m, stone), 0.03)
## Leaded glass in a pointed frame (light: how bright; 0: dark), or with no colour a slit for arrows.
static func glass(m: MB, x: float, y: float, z: float, w: float, h: float, col: Color, stone: Color, light := 0.5, frame := true) -> void:
	var q := [0.0, 0.0, w, h]; var n := 14; var c := Props.glow(col, light) if light > 0 else Color("0d0b0b")
	for i in n: var a := h * i / n; var b := h * (i + 1.0) / n; var wa := maxf(_half(q, maxf(a, 0.001), h + 1.0), 0.0); var wb := _half(q, b - 0.001, h + 1.0); m.face([V(x - wa, y + a, z), V(x + wa, y + a, z), V(x + wb, y + b, z), V(x - wb, y + b, z)], V(0, 0, 1), c.darkened(0.10 * (i % 3)) if light > 0 else c, MB.SKIN if light > 0 else MB.LEATHER)
	if light > 0:
		var step := 0.13; var k := int(h / step); var lead := Color("241f1b"); m.box(T(V(x, y + h * 0.47, z + 0.016)), V(0.030, h * 0.94, 0.03), stone.darkened(0.25), HEWN, 0.006)
		for i in range(1, k): var yy := h * i / k; var hw := _half(q, yy, h + 1.0); m.box(T(V(x, y + yy, z + 0.010)), V(hw * 2, 0.011, 0.012), lead, MB.METAL, 0.002)
		for e: float in [-0.5, 0.5]: m.box(T(V(x + e * w * 0.5, y + h * 0.40, z + 0.010)), V(0.011, h * 0.80, 0.012), lead, MB.METAL, 0.002)
	if frame: dress(m, V(x, y, z + 0.03), V(1, 0, 0), V(0, 0, 1), q, h + 1.0, 0.20, stone, 0.11 if w > 0.25 else 0.09); hewn(m, T(V(x, y - 0.05, z + 0.06)), V(w + 0.28, 0.10, 0.26), tone(m, stone), 0.022)
## Dressed stones one on the other from y0 to y1, for corners and buttresses.
static func pier(m: MB, x: float, z: float, y0: float, y1: float, w: float, d: float, col: Color) -> void:
	var n := maxi(1, roundi((y1 - y0) / 0.28)); for i in n: var g := 0.03 if i % 2 else 0.0; hewn(m, T(V(x, lerpf(y0, y1, (i + 0.5) / n), z), V(0, m.r(-0.02, 0.02), 0)), V(w - g, (y1 - y0) / n - 0.014, d - 0.03 + g), tone(m, col), 0.026)
## A gable in courses over a wall from x -W/2 to W/2 at depth z, with a coping that climbs in steps.
static func gable(m: MB, W: float, z: float, y0: float, rise: float, thick: float, col: Color) -> void:
	var y := y0; var n := maxi(4, roundi(rise / 0.24)); var hh := rise / n
	for i in n:
		var w := W * (1.0 - (i + 0.5) / n); var x := -w / 2
		while x < w / 2 - 0.02:
			var l := m.r(0.30, 0.62)
			if w / 2 - x - l < 0.18: l = w / 2 - x
			hewn(m, T(V(x + l / 2, y + hh / 2, z)), V(l - 0.02, hh - 0.02, thick + m.r(-0.03, 0.03)), tone(m, col), 0.024, HEWN, 0.25, 48); x += l
		y += hh
	m.face([V(-W / 2, y0, z + thick * 0.4), V(W / 2, y0, z + thick * 0.4), V(0, y0 + rise, z + thick * 0.4)], V(0, 0, 1), MORTAR, HEWN); m.face([V(-W / 2, y0, z - thick * 0.4), V(W / 2, y0, z - thick * 0.4), V(0, y0 + rise, z - thick * 0.4)], V(0, 0, -1), MORTAR, HEWN)
