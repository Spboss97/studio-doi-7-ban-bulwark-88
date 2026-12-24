class_name Relics
extends RefCounted
## What time has worn: hewn blocks with chipped edges, fluted drums, ivy, embroidered cloth that has torn. Props and Props2 build their ruins from these.

const THREE := ["grave", "standing_stone", "column", "statue", "banner", "cairn", "sword_grave"]      # kinds of the map with three shapes, as Wares.THREE
static var _n: FastNoiseLite
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func nz(p: Vector3) -> float:   # smooth noise, -1 to 1; one hump is about 1 long
	if _n == null: _n = FastNoiseLite.new(); _n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; _n.fractal_type = FastNoiseLite.FRACTAL_NONE; _n.frequency = 0.7; _n.seed = 9
	return _n.get_noise_3dv(p)
static func dim(c: Color, k: float) -> Color: return Color(c.r * k, c.g * k, c.b * k, c.a)

## A skin over a grid: f(i, j) gives the place, col(i, j) its colour; j runs round and closes. Its light is smooth.
static func skin(m: MB, rows: int, sides: int, f: Callable, col: Callable, stuff := MB.STONE) -> void:
	var g: Array[PackedVector3Array] = []; var mids := PackedVector3Array(); var k := m.v.size(); var o := m.r(0, 20)
	for i in rows + 1:
		var ring := PackedVector3Array(); var mid := Vector3.ZERO
		for j in sides: var q: Vector3 = f.call(i, j); ring.append(q); mid += q
		g.append(ring); mids.append(mid / sides)
	var nn := PackedVector3Array(); var sum := 0.0
	for i in rows + 1:
		for j in sides: var q := (g[i][(j + 1) % sides] - g[i][(j - 1 + sides) % sides]).cross(g[mini(i + 1, rows)][j] - g[maxi(i - 1, 0)][j]).normalized(); nn.append(q); sum += q.dot(g[i][j] - mids[i])
	var turn := -1.0 if sum < 0 else 1.0
	for i in rows + 1:
		for j in sides + 1:
			var e := j % sides; var u := nn[i * sides + e] * turn; if u.length_squared() < 0.5: u = (mids[i] - mids[i - 1 if i else 1]).normalized()      # where all threads meet
			m.point(g[i][e], u, col.call(i, e), Vector2(o + mids[i].y, o + float(j) / sides), stuff)
	for i in rows:
		for j in sides: var a := k + i * (sides + 1) + j; var b := a + sides + 1; m.tri(a, a + 1, b); m.tri(a + 1, b + 1, b)

## A hewn block. t: its middle and turn. chip: how many corners and edges time has struck off. Worn edges are pale, the foot and the joints dark.
static func block(m: MB, t: Transform3D, size: Vector3, col: Color, chip := 3, rough := 0.012, bevel := 0.035, fine := 2) -> void:
	var s := size / 2; var b := minf(bevel, minf(s.x, minf(s.y, s.z)) * 0.6); var o := V(m.r(0, 90), m.r(0, 90), m.r(0, 90)); var cuts := []; col = m.shade(col, 0.10)
	for i in chip:
		var d := V(m.r(0.55, 1), m.r(0.55, 1), m.r(0.55, 1)) * V(signf(m.r(-1, 1)), signf(m.r(-0.5, 1)), signf(m.r(-1, 1))); var gone := m.rng.randi() % 4
		if gone < 3: d[gone] *= 0.12      # an edge; else a corner
		d = d.normalized(); cuts.append([d, absf(d.x) * s.x + absf(d.y) * s.y + absf(d.z) * s.z - m.r(0.3, 1.0) * minf(0.11, s[s.min_axis_index()] * 0.55)])
	var place := func(ax: int, sg: float, u: float, w: float) -> Array:
		var p := Vector3.ZERO; p[ax] = sg * s[ax]; var a1 := (ax + 1) % 3; var a2 := (ax + 2) % 3; p[a1] = u; p[a2] = w; var q := p.clamp(-(s - Vector3.ONE * b), s - Vector3.ONE * b); var out := (p - q).normalized(); p = q + out * b; var worn := 1.0 if absf(u) > s[a1] - b * 1.01 or absf(w) > s[a2] - b * 1.01 else 0.0
		p += out * nz((p + o) * 9.0) * rough
		for c in cuts: var over: float = p.dot(c[0]) - c[1] + nz((p + o) * 14.0) * 0.012; if over > 0: p -= c[0] * over; worn = 0.7
		return [p, worn]
	for ax in 3:
		var a1 := (ax + 1) % 3; var a2 := (ax + 2) % 3; var us := _cuts(s[a1], b, fine); var ws := _cuts(s[a2], b, fine)
		for sg in [-1.0, 1.0]:
			var g := []
			for u in us:
				var row := []
				for w in ws: row.append(place.call(ax, sg, u, w))
				g.append(row)
			for i in us.size() - 1:
				for j in ws.size() - 1:
					for q in [[g[i][j], g[i + 1][j], g[i + 1][j + 1]], [g[i][j], g[i + 1][j + 1], g[i][j + 1]]]:
						var a: Vector3 = q[0][0]; var e: Vector3 = q[1][0]; var d: Vector3 = q[2][0]; var nn := (e - a).cross(d - a)
						if nn.length_squared() < 1e-12: continue
						if nn.dot(a + e + d) < 0: nn = -nn
						var k := m.v.size()
						for h in q: var p: Vector3 = h[0]; m.point(t * p, t.basis * nn, dim(col, 0.90 + 0.26 * h[1] + 0.10 * nz((p + o) * 3.0)), Vector2(p.x + p.z, p.y), MB.STONE)
						m.tri(k, k + 1, k + 2)
static func _cuts(s: float, b: float, fine: int) -> Array:
	var q := [-s, -s + b]
	for i in range(1, fine): q.append(lerpf(-s + b, s - b, float(i) / fine))
	q.append_array([s - b, s]); return q

## A drum of a fluted column from y0 to y1. broken: how far its top is torn down on one side.
static func drum(m: MB, at: Vector3, y0: float, y1: float, R: float, col: Color, flutes := 16, broken := 0.0, lay := Basis.IDENTITY) -> void:
	var o := V(m.r(0, 90), m.r(0, 90), m.r(0, 90)); var sides := flutes * 4; var hh := y1 - y0; var ups := [0.0, 0.025, 0.07, 0.35, 0.65, 0.93, 0.975, 1.0]; var way := m.r(0, TAU); col = m.shade(col, 0.07); var q0 := m.r(0, TAU)
	var deep := func(j: int) -> float: return [0.0, 0.75, 1.0, 0.75][j % 4]
	var spot := func(i: int, j: int) -> Vector3:
		var a := TAU * j / sides; var t: float = ups[i]; var d := V(cos(a), 0, sin(a)); var y := hh * t
		if broken > 0: var top := hh - broken * (0.5 + 0.5 * cos(a - way)) - 0.13 * absf(nz(d * 2.6 + o)) - 0.05 * nz(d * 9.0 + o); y = top * t
		var joint := 0.018 if t == 0 or t == 1 else 0.0; var r: float = R - joint - (0.035 * (R / 0.32) * deep.call(j) if joint == 0 else 0.02); var worn := nz(V(d.x * 2.2, y * 3.4, d.z * 2.2) + o); r -= maxf(0, worn - 0.42) * 0.13 + 0.006 * nz(V(d.x * 5, y * 11, d.z * 5) + o)      # here and there a piece of the ridges is gone
		return at + lay * V(d.x * r, y0 + y, d.z * r)
	var tone := func(i: int, j: int) -> Color:
		var t: float = ups[i]; var a := TAU * j / sides; var run := smoothstep(0.1, 0.7, nz(V(cos(a) * 3, t * 0.3, sin(a) * 3) + o)); return dim(col, (1.12 - 0.42 * deep.call(j)) * (0.62 if t == 0 or t == 1 and broken == 0 else 1.0) * (1.0 - 0.22 * run))
	skin(m, ups.size() - 1, sides, spot, tone)
	for e in ([0, ups.size() - 1] if lay != Basis.IDENTITY else [ups.size() - 1]):      # the end: rough where it broke
		var ring := []
		for j in range(0, sides, 2): ring.append(spot.call(e, j))
		face_(m, ring, lay * V(0, -1 if e == 0 else 1, 0), dim(col, 1.12), 0.05 if broken > 0 or lay != Basis.IDENTITY else 0.0, o)

## A rough face that fills a ring: its middle and a ring half way, both a little out of flat.
static func face_(m: MB, ring: Array, out: Vector3, col: Color, rough: float, o := Vector3.ZERO) -> void:
	var mid := Vector3.ZERO; var n := ring.size()
	for q in ring: mid += q / n
	var half := []
	for q in ring: var p: Vector3 = mid.lerp(q, 0.55); half.append(p - out * (p - mid).dot(out) * 0.6 + out * rough * nz(p * 9.0 + o) * 1.6)
	mid += out * rough * 0.6
	for j in n:
		var a: Vector3 = ring[j]; var b: Vector3 = ring[(j + 1) % n]; var c: Vector3 = half[j]; var d: Vector3 = half[(j + 1) % n]
		for q in [[a, b, d], [a, d, c], [c, d, mid]]:
			var nn: Vector3 = (q[1] - q[0]).cross(q[2] - q[0]); if nn.length_squared() < 1e-14: continue
			if nn.dot(out) < 0: nn = -nn
			var k := m.v.size(); var cc := dim(col, 0.92 + 0.3 * nz(q[0] * 7.0 + o))
			for e in q: m.point(e, nn, cc, Vector2(e.x, e.z), MB.STONE)
			m.tri(k, k + 1, k + 2)

## A ring moulding round the y axis: prof holds (radius, height).
static func moulding(m: MB, at: Vector3, prof: Array, col: Color, sides := 28, wear := 0.012) -> void:
	var o := V(m.r(0, 90), 0, m.r(0, 90)); col = m.shade(col, 0.06); var big := 0.0
	for q in prof: big = maxf(big, q.x)
	skin(m, prof.size() - 1, sides, func(i: int, j: int) -> Vector3: var a := TAU * j / sides; var d := V(cos(a), 0, sin(a)); var r: float = prof[i].x * (1.0 - wear * 4.0 * maxf(0, nz(d * 3.0 + o + V(0, prof[i].y * 5, 0)) - 0.35)); return at + V(d.x * r, prof[i].y, d.z * r), func(i: int, _j: int) -> Color: return dim(col, 0.72 + 0.42 * pow(prof[i].x / big, 5.0)))

## A leaf of stone that leans on the bell of a capital and curls over at its tip.
static func acanthus(m: MB, at: Vector3, a: float, R: float, tall: float, wide: float, col: Color) -> void:
	var d := V(cos(a), 0, sin(a)); var e := V(-sin(a), 0, cos(a)); var pts := []; var o := m.r(0, 50)
	for i in 6:
		var t := i / 5.0; var out := R + 0.02 + 0.03 * t + 0.115 * pow(t, 3.0); var y := tall * (t if t < 0.85 else 0.85 - (t - 0.85) * 0.5); var w := wide * sin(PI * (0.16 + 0.76 * t)) * (0.86 if i % 2 else 1.08); var row := []
		for j in 5: var u := (j - 2) / 2.0; row.append(at + d * (out - 0.035 * u * u + (0.018 if j == 2 else 0.0)) + e * u * w + V(0, y - 0.03 * absf(u) * t, 0))
		pts.append(row)
	var k := m.v.size()
	for i in 6:
		for j in 5: var nn: Vector3 = (pts[i][mini(j + 1, 4)] - pts[i][maxi(j - 1, 0)]).cross(pts[mini(i + 1, 5)][j] - pts[maxi(i - 1, 0)][j]).normalized(); nn = -nn if nn.dot(d + V(0, 0.3, 0)) < 0 else nn; m.point(pts[i][j], nn, dim(col, [0.86, 0.66, 1.16, 0.66, 0.86][j] * (0.72 + 0.09 * i) + 0.05 * nz(V(o, i, j))), Vector2(i, j) * 0.1, MB.STONE)
	for i in 5:
		for j in 4: var q := k + i * 5 + j; m.tri(q, q + 1, q + 5); m.tri(q + 1, q + 6, q + 5)

## Ivy that climbs: from foot upward round a post of the half width R. f(angle, height) gives the wall.
static func ivy(m: MB, f: Callable, a0: float, up: float, turns: float, leaves: int, s := 1.0) -> void:
	var path := []; var rad := []; var n := 9
	for i in n: var t := float(i) / (n - 1); path.append(f.call(a0 + turns * t + 0.35 * sin(t * 9.0 + a0), up * t)); rad.append(0.016 * (1.15 - t))
	m.tube(path, rad, Color("4a3b2a"), MB.BARK, 5, 0.1)
	for i in leaves:
		var t := pow(m.r(0, 1), 0.8); var a := a0 + turns * t + 0.35 * sin(t * 9.0 + a0) + m.r(-0.5, 0.5) * (1.1 - 0.6 * t); var y := up * t + m.r(-0.05, 0.12); var p: Vector3 = f.call(a, y); var d := V(cos(a), 0.15, sin(a)).normalized(); var e := V(-sin(a), 0, cos(a)); var L := m.r(0.055, 0.10) * s; var hang := (V(0, -1, 0) + e * m.r(-0.7, 0.7) + d * m.r(0.1, 0.5)).normalized(); var side := hang.cross(d).normalized()
		var c := m.shade(Color("2f4522").lerp(Color("5f7030"), m.r(0, 1) * (0.3 + 0.7 * t)), 0.18); if m.rng.randi() % 14 == 0: c = Color("6a6030")
		_ivy_leaf(m, p + d * 0.02, hang * L, side * L * 0.62, d, c)
static func _ivy_leaf(m: MB, p: Vector3, along: Vector3, side: Vector3, d: Vector3, c: Color) -> void:      # three lobes, folded along the middle
	var k := m.v.size(); var up := along.length() * 0.18 * d; var pts := [p, p + along * 0.12 + side * 0.85 - up, p + along * 0.42 + side * 0.55, p + along * 0.55 + side * 0.72 - up, p + along * 1.05 - up, p + along * 0.55 - side * 0.72 - up, p + along * 0.42 - side * 0.55, p + along * 0.12 - side * 0.85 - up, p + along * 0.45 + up * 0.6]
	for i in 9: m.point(pts[i], (d + (pts[i] - pts[8]) * 4.0).normalized(), dim(c, 1.25 if i == 8 or i == 0 else 0.95), Vector2(i, 0) * 0.1, MB.LEATHER)
	for i in 8: m.tri(k + 8, k + i, k + (i + 1) % 8)

## Grass and moss cushions where a stone meets the ground.
static func foot(m: MB, R: float, n: int, square := true) -> void:
	var first := m.v.size(); _tufts(m, R, n, square)
	for i in range(first, m.v.size()): m.c[i].a = 1.0      # a blade leaves its alpha at nought, and in thing.gdshader that means a light of its own
static func _tufts(m: MB, R: float, n: int, square: bool) -> void:
	for i in n:
		var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)); var k := R * (1.0 / maxf(absf(d.x), absf(d.z)) if square else 1.0) + m.r(0.0, 0.07); var p := d * k
		for j in 5: m.blade(p + V(m.r(-0.05, 0.05), -0.02, m.r(-0.05, 0.05)), m.r(0.09, 0.22), V(m.r(-0.08, 0.08), 0, m.r(-0.08, 0.08)) + d * 0.05, 0.010, Color("2a3519"), Color("5a6631"), 2, 0.0)
	for i in n / 3: var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)); var k := R * (1.0 / maxf(absf(d.x), absf(d.z)) if square else 1.0) + 0.1; m.stone(d * k + V(0, 0.01, 0), V(0.09, 0.06, 0.08) * m.r(0.6, 1.5), Props.GREY, 6)

# ---------------------------------------------------------------- cloth
## A torn banner that hangs from p to the right. Its foot ends in shreds, holes gape in it; hem, bands and sign are sewn on, so they stay sharp. sign: 0 bell, 1 sword, 2 tree, 3 crown.
static func banner(l: MB, p: Vector3, wide: float, tall: float, col: Color, torn: float, sign := -1) -> void:
	var big := wide * tall > 0.6; var nu := 26 if big else 12; var nv := 26 if big else 9; var ph := l.r(0, 60); var o := V(l.r(0, 90), l.r(0, 90), 0); var fr := []; var tail := []; var gold := Color("c9a24e").lerp(col.lightened(0.4), 0.35)
	for i in nu + 1:      # how far down each thread still reaches: long tongues, deep tears between them, loose threads at the very end
		var u := float(i) / nu; var tongue := absf(nz(V(u * wide * 3.4, ph, 0))) * 1.6; var rip := pow(maxf(0, nz(V(u * wide * 8.0, ph + 20, 0))), 2.0) * 2.2; fr.append(clampf(1.0 - torn * (0.10 + 0.75 * clampf(tongue, 0, 1) * (0.45 + 0.75 * u) + rip), 0.46, 1.0)); tail.append(l.r(0.0, 1.0))
	var low := func(u: float) -> float: var x := clampf(u, 0, 1) * nu; var i := mini(int(x), nu - 1); return lerpf(fr[i], fr[i + 1], x - i)
	var on := func(u: float, w: float) -> Vector3:      # w: share of the whole length, not of what is left of it
		var fold := sin(u * 13.0 + ph + w * 1.3) * 0.026 * (0.35 + w) + sin(u * 5.0 + w * 3.0 + ph) * 0.05 * u; return p + V(u * wide * (1.0 - 0.04 * w), -w * tall - 0.03 * sin(PI * u) * wide, fold * (1.0 if big else 0.6))
	var loose := func(u: float, w: float) -> float: return clampf(u * 0.75 + w * 0.25, 0, 1)
	var holes := []
	if big: for i in int(2 + torn * 7): holes.append([Vector2(l.r(0.12, 0.95), l.r(0.3, 0.85)), l.r(0.02, 0.055)])
	var gone := func(u: float, w: float) -> bool: return holes.any(func(h): return Vector2((u - h[0].x) * wide, (w - h[0].y) * tall).length() < h[1])
	var k := l.v.size(); var flat := func(u: float, w: float) -> Vector3: var a: Vector3 = on.call(u + 0.01, w) - on.call(u - 0.01, w); var b: Vector3 = on.call(u, w + 0.01) - on.call(u, w - 0.01); var nn := b.cross(a).normalized(); return nn if nn.z > 0 else -nn
	for j in nv + 1:
		for i in nu + 1:
			var u := float(i) / nu; var w: float = float(j) / nv * fr[i]; var n: Vector3 = flat.call(u, w); var worn := 0.5 + 0.5 * nz(V(u * wide * 4, w * tall * 4, 0) + o); var c := dim(col, (0.80 + 0.30 * worn) * (0.86 + 0.5 * n.x)); c = c.lerp(Color("4a4034"), smoothstep(fr[i] - 0.22, fr[i], w) * 0.55); c.a = loose.call(u, w); l.point(on.call(u, w), n + V(0, 0.25, 0), c, Vector2(u, w), MB.CLOTH)
	for j in nv:
		for i in nu:
			var u := (i + 0.5) / nu; var w: float = (j + 0.5) / nv * (fr[i] + fr[i + 1]) / 2; if gone.call(u, w): continue
			if j > nv - 4 and absf(fr[i] - fr[i + 1]) > 0.13: continue      # between a long thread and a short one the cloth has parted
			var a := k + j * (nu + 1) + i; var b := a + nu + 1; l.tri(a, a + 1, b); l.tri(a + 1, b + 1, b)
	for i in nu + 1:
		if tail[i] > 0.45: var u := float(i) / nu; var w: float = fr[i]; _strip(l, on, loose, flat, [Vector2(u, w - 0.01), Vector2(u + l.r(-0.02, 0.02), w + 0.10 * tail[i] / tall)], 0.006, col.darkened(0.25), wide, tall, 0.0, true)
	var sew := func(pts: Array, w: float, c: Color) -> void: _strip(l, on, loose, flat, pts.filter(func(q): return q.y < low.call(q.x) - 0.02 and not gone.call(q.x, q.y)), w, c, wide, tall, 0.007)
	var line := func(a: Vector2, b: Vector2, n: int) -> Array: return range(n + 1).map(func(i): return a.lerp(b, float(i) / n))
	sew.call(line.call(Vector2(0.0, 0.035), Vector2(1.0, 0.035), nu), tall * 0.032, gold.darkened(0.15)); if not big: return
	sew.call(line.call(Vector2(0.03, 0.05), Vector2(0.03, 0.98), nv), wide * 0.022, gold.darkened(0.25)); sew.call(line.call(Vector2(0.97, 0.05), Vector2(0.97, 0.98), nv), wide * 0.022, gold.darkened(0.25)); sew.call(line.call(Vector2(0.06, 0.11), Vector2(0.94, 0.11), nu), tall * 0.008, gold)
	for i in 7: var x := 0.08 + i * 0.14; _strip(l, on, loose, flat, [Vector2(x - 0.02, -0.02), Vector2(x, 0.05)], 0.02, gold.darkened(0.45), wide, tall, 0.012)      # loops that hold it to the pole
	if sign < 0: return
	var mid := Vector2(0.5, 0.40); var S := minf(wide * 0.36, tall * 0.21); var at := func(x: float, y: float) -> Vector2: return mid + Vector2(x * S / wide, -y * S / tall)
	var arc := func(rx: float, ry: float, y0: float, a0: float, a1: float, n: int) -> Array: return range(n + 1).map(func(i): var a := lerpf(a0, a1, float(i) / n); return at.call(cos(a) * rx, y0 + sin(a) * ry))
	var th := S * 0.066
	match sign:
		0:      # the bell, and the ten strokes round it
			var side := [[0.0, 0.62], [0.24, 0.55], [0.34, 0.30], [0.40, -0.10], [0.52, -0.38], [0.66, -0.50]]
			for sg in [-1.0, 1.0]: sew.call(side.map(func(q): return at.call(sg * q[0], q[1])), th, gold)
			for y in [-0.50, -0.34]: var w := 0.66 if y < -0.4 else 0.50; sew.call(line.call(at.call(-w, y), at.call(w, y), 8), th if y < -0.4 else th * 0.6, gold)
			sew.call(arc.call(0.10, 0.10, 0.72, 0, TAU, 10), th * 0.8, gold); sew.call(arc.call(0.06, 0.06, -0.64, 0, TAU, 8), th * 1.4, gold)
			for i in 10: var a := TAU * (i + 0.5) / 10; sew.call(line.call(at.call(cos(a) * 0.92, sin(a) * 0.92), at.call(cos(a) * 1.10, sin(a) * 1.10), 2), th * 0.8, gold.darkened(0.1))
		1:      # a sword point down between two boughs
			sew.call(line.call(at.call(0, 0.45), at.call(0, -1.0), 9), th * 1.7, Color("c9ccd0").lerp(col, 0.15)); sew.call(line.call(at.call(-0.36, 0.45), at.call(0.36, 0.45), 5), th * 1.2, gold); sew.call(line.call(at.call(0, 0.45), at.call(0, 0.85), 3), th, gold.darkened(0.3)); sew.call(arc.call(0.07, 0.07, 0.94, 0, TAU, 8), th, gold)
			for sg in [-1.0, 1.0]:
				sew.call(range(9).map(func(i): var a: float = lerpf(-1.45, 0.75, i / 8.0); return at.call(sg * cos(a) * 0.75, sin(a) * 0.85)), th * 0.6, gold)
				for i in 7: var a := lerpf(-1.2, 0.75, i / 6.0); var q := Vector2(sg * cos(a) * 0.75, sin(a) * 0.85); for e in [0.17, -0.17]: sew.call([at.call(q.x, q.y), at.call(q.x + sg * cos(a) * e, q.y + sin(a) * e + 0.12)], th * 0.8, gold)
		2:      # the tree with its roots
			sew.call(line.call(at.call(0, -0.55), at.call(0, 0.35), 6), th * 1.8, gold)
			for sg in [-1.0, 1.0]:
				sew.call(range(5).map(func(i): var t: float = i / 4.0; return at.call(sg * 0.42 * t, lerpf(-0.15, 0.30, sqrt(t)))), th, gold)
				for q in [[0.60, -0.90], [0.24, -1.0]]: sew.call(range(5).map(func(i): var t: float = i / 4.0; return at.call(sg * q[0] * t, lerpf(-0.5, q[1], t * t))), th * 0.8, gold)
			sew.call(range(43).map(func(i): var a: float = TAU * i / 42 - PI / 2; var kk: float = 0.60 + 0.10 * absf(sin(a * 3.5 + PI / 4)); return at.call(cos(a) * kk * 1.2, 0.42 + sin(a) * kk * 0.9)), th * 0.8, gold)
			for i in 11: var a := i * 2.4; var kk := 0.15 * sqrt(i); sew.call([at.call(cos(a) * kk * 1.15, 0.42 + sin(a) * kk - 0.05), at.call(cos(a) * kk * 1.15 + 0.05, 0.42 + sin(a) * kk + 0.06)], th * 1.3, Color("9fae5e").lerp(col, 0.1))
		_:      # an empty crown
			for y in [-0.45, -0.25]: sew.call(line.call(at.call(-0.62, y), at.call(0.62, y), 8), th * 1.1, gold)
			var top := [[-0.62, -0.25], [-0.80, 0.45], [-0.40, 0.02], [0.0, 0.68], [0.40, 0.02], [0.80, 0.45], [0.62, -0.25]]; for i in 6: sew.call(line.call(at.call(top[i][0], top[i][1]), at.call(top[i + 1][0], top[i + 1][1]), 4), th, gold)
			for q in [[-0.80, 0.55], [0.0, 0.79], [0.80, 0.55]]: sew.call(range(7).map(func(i): var a: float = TAU * i / 6; return at.call(q[0] + cos(a) * 0.05, q[1] + sin(a) * 0.05)), th * 1.2, Color("a9c4c8"))

static func _strip(l: MB, on: Callable, loose: Callable, flat: Callable, pts: Array, wd: float, c: Color, wide: float, tall: float, lift: float, thread := false) -> void:      # a ribbon that follows the cloth on both its sides
	if pts.size() < 2: return
	for sg in ([1.0] if thread else [1.0, -1.0]):
		var k := l.v.size()
		for i in pts.size():
			var q: Vector2 = pts[i]; var d: Vector2 = (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]) * Vector2(wide, tall); d = d.normalized().orthogonal() * wd / 2 / Vector2(wide, tall); var a: float = loose.call(q.x, q.y); var n: Vector3 = flat.call(clampf(q.x, 0, 1), q.y) * sg
			for e in [-1.0, 1.0]: var w: Vector2 = q + d * e; l.point(on.call(w.x, w.y) + n * lift, n + V(0, 0.25, 0), Color(dim(c, 0.92 + 0.16 * (e + 1) / 2), a), w, MB.CLOTH)
		for i in pts.size() - 1: var a := k + i * 2; l.tri(a, a + 1, a + 2); l.tri(a + 1, a + 3, a + 2)

# ---------------------------------------------------------------- bones, crystals, wax
static func _near(d: Vector3, to: Vector3, wide: float) -> float: return exp(-d.distance_squared_to(to.normalized()) / (wide * wide))

## A skull that looks along +z of q. s: 1 is a grown man. jaw: does it still have its lower jaw.
static func skull(m: MB, q: Transform3D, s: float, col: Color, jaw := true) -> void:
	var rows := 16; var sides := 24; col = m.shade(col, 0.10); var o := V(m.r(0, 50), 0, 0)
	var way := func(i: int, j: int) -> Vector3: var a := PI * i / rows; var b := TAU * j / sides; return V(sin(a) * sin(b), -cos(a), sin(a) * cos(b))
	var pit := func(d: Vector3) -> float: var h := V(absf(d.x), d.y, d.z); return minf(1.0, 1.7 * _near(h, V(0.40, 0.02, 0.92), 0.24)) + 1.1 * _near(d, V(0, -0.36, 0.93), 0.15) + 0.5 * _near(h, V(0.85, -0.2, 0.45), 0.2)
	skin(m, rows, sides, func(i: int, j: int) -> Vector3:
		var d: Vector3 = way.call(i, j); var h := V(absf(d.x), d.y, d.z); var front := smoothstep(0.1, 0.9, d.z); var low := smoothstep(-0.25, -0.75, d.y)
		var k: float = 1.0 - 0.30 * pit.call(d) + 0.10 * _near(h, V(0.38, 0.36, 0.86), 0.17) + 0.10 * _near(h, V(0.62, -0.34, 0.72), 0.17) + 0.05 * _near(d, V(0, -0.12, 1), 0.10) + 0.42 * _near(d, V(0, -0.66, 0.75), 0.30) + 0.02 * nz(d * 3.0 + o)
		return q * (V(d.x * 0.098 * (1.0 - 0.20 * front) * (1.0 - 0.38 * low), 0.105 + d.y * (0.094 + 0.012 * front * low), d.z * 0.122 + 0.012 * low * front - 0.01) * k * s), func(i: int, j: int) -> Color: var d: Vector3 = way.call(i, j); return dim(col, (1.0 - 0.90 * smoothstep(0.35, 0.8, pit.call(d))) * (0.92 + 0.16 * nz(d * 4.0 + o)) * lerpf(0.72, 1.05, smoothstep(-0.9, 0.2, d.y))), MB.SKIN)
	var teeth := func(y0: float, y1: float) -> void:
		for i in 7:
			var b := (i - 3) * 0.26; var e := V(sin(b), 0, cos(b)); var f := V(cos(b), 0, -sin(b)); var at := e * V(0.047, 0, 0.055) + V(0, 0, 0.052); m.face([q * ((at - f * 0.0055 + V(0, y0, 0)) * s), q * ((at + f * 0.0055 + V(0, y0, 0)) * s), q * ((at + f * 0.0045 + V(0, y1, 0)) * s), q * ((at - f * 0.0045 + V(0, y1, 0)) * s)], q.basis * e, dim(col, 1.12), MB.SKIN)
	teeth.call(0.022, 0.002)
	if not jaw: return
	var line := []; var th := []
	for i in 9: var b := (i - 4) * 0.42; line.append(q * (V(sin(b) * 0.056, -0.014 + 0.066 * pow(absf(b) / 1.68, 4.0), cos(b) * 0.066 + 0.030) * s)); th.append(Vector2(0.010, 0.016) * s)
	m.tube(line, th, dim(col, 0.92), MB.SKIN, 6, 0.0, q.basis * V(0, 0, 1)); teeth.call(-0.010, 0.004)

## A long bone: a bent shaft with two knuckles at each end.
static func bone(m: MB, a: Vector3, b: Vector3, w: float, col: Color) -> void:
	var d := (b - a).normalized(); var e := d.cross(Vector3.UP); e = (V(1, 0, 0) if e.length() < 0.2 else e.normalized()); var L := a.distance_to(b); var bow := e.cross(d) * L * m.r(-0.05, 0.05); col = m.shade(col, 0.12); var c := []
	var path := [a, a.lerp(b, 0.07), a.lerp(b, 0.17) + bow * 0.4, a.lerp(b, 0.5) + bow, a.lerp(b, 0.83) + bow * 0.4, a.lerp(b, 0.93), b]
	for i in 7: c.append(dim(col, [0.86, 0.98, 1.08, 1.0, 1.08, 0.98, 0.86][i]))
	m.tube(path, [w * 1.25, w * 1.25, w * 0.82, w * 0.70, w * 0.80, w * 1.2, w * 1.2], c, MB.SKIN, 8, 0.05)
	for q in [[a, 1.0], [b, -1.0]]:
		for sg in [-1.0, 1.0]: m.ball(q[0] + e * sg * w * 0.85, V(w, w, w) * m.r(0.95, 1.15), dim(col, 0.95), MB.SKIN, 7, 4)

## A crystal with true flat sides. Its point is cut aslant, thin steps run round it, and it grows clearer to the tip.
static func crystal(m: MB, p: Vector3, top: Vector3, w: float, col: Color, sides := 6, stuff := MB.STONE) -> void:
	var d := top - p; var L := d.length(); d /= L; var x := V(1, 0, 0) - d * d.x; x = x.normalized() if x.length() > 0.1 else V(0, 0, 1); var y := d.cross(x); var metal := stuff == MB.METAL; var a0 := m.r(0, TAU); var angs := []; var rad := []; var up := []; col = m.shade(col, 0.06)
	for i in sides: angs.append(a0 + TAU * (i + (0.0 if metal else m.r(-0.18, 0.18))) / sides); rad.append(w * (1.0 if metal else m.r(0.82, 1.08))); up.append(0.72 if metal else m.r(0.56, 0.86))
	var tip := top + (Vector3.ZERO if metal else (x * m.r(-1, 1) + y * m.r(-1, 1)) * w * 0.22); var bands := [-0.05, 0.02, 0.30, 0.55]; var o := m.r(0, 90)
	var ring := func(i: int, t: float) -> Vector3: var k: float = rad[i] * (0.8 if t < 0 else 1.0 - 0.22 * t); return p + d * L * t + (x * cos(angs[i]) + y * sin(angs[i])) * k
	var own := 1.0 - col.a
	var c := func(t: float, edge: float) -> Color: var q := dim(col, 0.52 + 0.62 * t + 0.30 * edge); q.a = 1.0 - clampf(own * (0.35 + 1.15 * t), 0, 1); return q
	for i in sides:
		var j := (i + 1) % sides; var pts := []
		for b in bands.size(): var t: float = bands[b]; var st := 0.0 if metal or b < 2 else 0.018 * w / 0.2 * signf(nz(V(o, i, b))); var push := (x * cos((angs[i] + angs[j]) / 2) + y * sin((angs[i] + angs[j]) / 2)) * st; pts.append([ring.call(i, t) + push, ring.call(j, t) + push, t])
		pts.append([ring.call(i, up[i]), ring.call(j, up[j]), 0.8])
		for b in pts.size() - 1: _flat(m, [pts[b][0], pts[b][1], pts[b + 1][1], pts[b + 1][0]], p + d * L * 0.4, [c.call(maxf(0, pts[b][2]), 0.3), c.call(maxf(0, pts[b][2]), 0.0), c.call(pts[b + 1][2], 0.0), c.call(pts[b + 1][2], 0.3)], stuff)
		_flat(m, [ring.call(i, up[i]), ring.call(j, up[j]), tip], p + d * L * 0.4, [c.call(0.85, 0.5), c.call(0.85, 0.2), c.call(1.0, 0.6)], stuff)
static func _flat(m: MB, pts: Array, inside: Vector3, cols: Array, stuff: int) -> void:
	var nn: Vector3 = (pts[1] - pts[0]).cross(pts[2] - pts[0]); if nn.length_squared() < 1e-14: return
	if nn.dot(pts[0] + pts[1] + pts[2] - inside * 3) < 0: nn = -nn
	var k := m.v.size()
	for i in pts.size(): m.point(pts[i], nn, cols[i], Vector2(pts[i].x + pts[i].z, pts[i].y), stuff)
	for i in range(1, pts.size() - 1): m.tri(k, k + i, k + i + 1)

## A candle that has burnt for long: a hollow rim, wax that ran down, a pool at its foot, a flame.
static func candle(m: MB, p: Vector3, tall: float, w := 0.052, lit := true) -> void:
	var wax := m.shade(Color("d8cba8"), 0.06); var o := m.r(0, 90); var sides := 11; var prof := [[1.9, 0.0], [1.7, 0.014], [1.25, 0.03], [1.0, 0.075], [0.95, tall * 0.55], [1.0, tall - 0.02], [1.02, tall], [0.72, tall - 0.004], [0.5, tall - 0.022]]
	var spot := func(i: int, j: int) -> Vector3: var a := TAU * j / sides; var d := V(cos(a), 0, sin(a)); return p + d * w * prof[i][0] * (1.0 + (0.22 if i < 3 else 0.07) * nz(V(d.x * 2, i * 0.4, d.z * 2) + V(o, 0, 0))) + V(0, prof[i][1] + (0.016 * nz(d * 2.0 + V(0, o, 0)) if i > 4 and i < 7 else 0.0), 0)
	skin(m, prof.size() - 1, sides, spot, func(i: int, _j: int) -> Color: var q := dim(wax, [0.7, 0.8, 0.86, 0.9, 1.0, 1.08, 1.12, 1.0, 0.8][i]); q = q.lerp(Color("f0b860"), smoothstep(0.45, 1.0, prof[i][1] / maxf(tall, 0.05)) * 0.5) if lit else q; q.a = 1.0 - (0.10 * smoothstep(0.5, 1.0, prof[i][1] / maxf(tall, 0.05)) if lit else 0.0); return q, MB.SKIN)
	for i in 4: var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)); var low := tall * m.r(0.25, 0.85); m.tube([p + d * w * 0.93 + V(0, tall - 0.004, 0), p + d * w * 1.08 + V(0, lerpf(tall, low, 0.3), 0), p + d * w * 1.05 + V(0, low + 0.012, 0), p + d * w * 1.06 + V(0, low, 0)], [0.008, 0.009, 0.013, 0.006], dim(wax, 1.05), MB.SKIN, 5)
	var tip := p + V(m.r(-0.005, 0.005), tall, m.r(-0.005, 0.005)); m.tube([tip - V(0, 0.02, 0), tip + V(0, 0.022, 0)], [0.005, 0.004], Color("1d1613"), MB.LEATHER, 5); if not lit: return
	var lean := V(m.r(-0.012, 0.012), 0, m.r(-0.012, 0.012)); m.tube([tip + V(0, 0.008, 0), tip + V(0, 0.030, 0), tip + V(0, 0.062, 0) + lean * 0.3, tip + V(0, 0.105, 0) + lean, tip + V(0, 0.16, 0) + lean * 2.0], [0.006, 0.022, 0.025, 0.013, 0.001], [Props.glow(Color("6a86d8"), 0.5), Props.glow(Color("ff9a3a"), 0.9), Props.glow(Color("ffc060"), 1.0), Props.glow(Color("ffd890"), 1.0), Props.glow(Color("ffb050"), 1.0)], MB.LEATHER, 7)

# ---------------------------------------------------------------- figures
## A carved person in a long robe, standing at the height y, looking to +z. k: size; lost: 1 his head and one hand are gone.
static func figure(m: MB, y: float, k: float, col: Color, wings: bool, sword: bool, lost := 0) -> void:
	var o := V(m.r(0, 90), m.r(0, 90), m.r(0, 90)); col = m.shade(col, 0.05)
	var prof := [[0.0, 0.29, 0.27, 1.0], [0.06, 0.285, 0.26, 1.0], [0.2, 0.25, 0.225, 0.95], [0.4, 0.215, 0.19, 0.8], [0.6, 0.185, 0.16, 0.62], [0.76, 0.165, 0.135, 0.45], [0.80, 0.160, 0.128, 0.3], [0.84, 0.166, 0.134, 0.4], [0.96, 0.190, 0.142, 0.3], [1.06, 0.196, 0.128, 0.2], [1.12, 0.150, 0.105, 0.1], [1.17, 0.075, 0.07, 0.0], [1.23, 0.055, 0.058, 0.0]]
	var fold := func(i: int, a: float) -> float: var h: float = prof[i][0]; return (sin(a * 9.0 + o.x + 1.3 * nz(V(cos(a), h * 1.4, sin(a)) + o)) * 0.6 + sin(a * 5.0 - o.y) * 0.4)
	var tone := func(p: Vector3, f: float) -> Color: var run := smoothstep(0.15, 0.7, nz(V(p.x * 7.0, p.y * 0.9, p.z * 7.0) + o)); return dim(col, (1.0 + 0.24 * f) * (1.0 - 0.26 * run))
	var robe := func(i: int, j: int) -> Vector3: var a := TAU * j / 44; var q: Array = prof[i]; var f: float = 1.0 + 0.075 * q[3] * fold.call(i, a); return V(sin(a) * q[1] * k * f, y + q[0] * k + (0.02 * fold.call(i, a) * k if i == 0 else 0.0), cos(a) * q[2] * k * f + 0.012 * k)
	skin(m, prof.size() - 1, 44, robe, func(i: int, j: int) -> Color: return tone.call(robe.call(i, j), fold.call(i, TAU * j / 44) * prof[i][3]))
	for sg in [-1.0, 1.0]: m.ball(V(sg * 0.09, y + 0.025 * k, 0.27 * k), V(0.055, 0.04, 0.09) * k, dim(col, 0.9), MB.STONE, 8, 5)      # the tips of his shoes
	var cord := []; for i in 15: var a := TAU * i / 14; cord.append(V(sin(a) * 0.168 * k, y + (0.80 - 0.02 * cos(a)) * k, cos(a) * 0.137 * k + 0.012 * k))
	m.tube(cord, cord.map(func(_q): return 0.013 * k), dim(col, 1.08), MB.STONE, 5, 0.0, V(0, 1, 0), false)
	for sg in [-1.0, 1.0]: m.tube([V(sg * 0.015, y + 0.78 * k, 0.15 * k), V(sg * 0.03, y + 0.62 * k, 0.185 * k), V(sg * 0.035, y + 0.42 * k, 0.225 * k)], [0.012 * k, 0.010 * k, 0.017 * k], dim(col, 1.06), MB.STONE, 5)
	# a mantle over the shoulders, its hem in waves
	var cape := [[1.19, 0.078, 0.075], [1.15, 0.12, 0.10], [1.10, 0.185, 0.128], [1.03, 0.225, 0.150], [0.93, 0.238, 0.165]]
	skin(m, 4, 36, func(i: int, j: int) -> Vector3: var a := TAU * j / 36; var q: Array = cape[i]; var f := 1.0 + 0.012 * i * sin(a * 8.0 + o.z); return V(sin(a) * q[1] * k * f, y + (q[0] - (0.05 * absf(sin(a)) * 0.5 + 0.018 * sin(a * 8.0 + o.z)) * (1.0 if i == 4 else 0.0)) * k, cos(a) * q[2] * k * f + 0.01 * k), func(i: int, j: int) -> Color: var a := TAU * j / 36; return tone.call(V(sin(a), i * 0.1, cos(a)) * 0.3, 0.6 * sin(a * 8.0 + o.z) * i / 4.0 + 0.2))
	for sg in [-1.0, 1.0]:      # wide sleeves; the hands meet before the breast
		var hurt: bool = lost > 0 and sg > 0; var wrist := V(sg * 0.075, y + 0.80 * k, 0.215 * k); var pts := [V(sg * 0.19, y + 1.06 * k, 0), V(sg * 0.25, y + 0.95 * k, 0.03 * k), V(sg * 0.245, y + 0.84 * k, 0.09 * k), V(sg * 0.16, y + 0.80 * k, 0.165 * k), V(sg * 0.105, y + 0.795 * k, 0.20 * k)]
		if hurt: pts = pts.slice(0, 3)
		m.tube(pts, [0.066 * k, 0.062 * k, Vector2(0.075, 0.085) * k, Vector2(0.07, 0.10) * k, Vector2(0.062, 0.105) * k].slice(0, pts.size()), dim(col, 0.98), MB.STONE, 10, 0.05)
		if hurt: continue
		for i in 4: m.tube([wrist + V(sg * 0.02, 0.022 - i * 0.016, -0.02) * k, wrist + V(-sg * 0.035, 0.026 - i * 0.016, 0.028) * k, wrist + V(-sg * 0.085, 0.022 - i * 0.016, 0.018) * k], [0.013 * k, 0.0115 * k, 0.008 * k], dim(col, 1.08), MB.STONE, 5)
	if lost == 0:      # a face within a hood
		var c := V(0, y + 1.335 * k, 0.018 * k); var way := func(i: int, j: int, n: int) -> Vector3: var a := PI * i / n; var b := TAU * j / 22; return V(sin(a) * sin(b), -cos(a), sin(a) * cos(b))
		var pit := func(d: Vector3) -> float: return _near(V(absf(d.x), d.y, d.z), V(0.36, 0.06, 0.93), 0.20) + 0.6 * _near(d, V(0, -0.55, 0.83), 0.13)
		skin(m, 14, 22, func(i: int, j: int) -> Vector3: var d: Vector3 = way.call(i, j, 14); var f: float = 1.0 - 0.13 * pit.call(d) + 0.30 * _near(d, V(0, -0.18, 0.98), 0.12) + 0.05 * _near(V(absf(d.x), d.y, d.z), V(0.3, 0.25, 0.92), 0.14) + 0.06 * _near(d, V(0, -0.8, 0.6), 0.2); return c + V(d.x * 0.088 * (1.0 - 0.2 * maxf(0, -d.y)), d.y * 0.125, d.z * 0.102) * f * k, func(i: int, j: int) -> Color: var d: Vector3 = way.call(i, j, 14); return dim(col, (1.12 - 0.62 * pit.call(d)) * (0.8 if d.z < 0.3 else 1.0)))
		var hood := func(i: int, j: int) -> Vector3: var a := lerpf(-2.35, 2.35, j / 21.0) + PI; var t := i / 7.0; var up := PI * (0.12 + 0.86 * t); var R := 0.125 + 0.022 * (1.0 - t); return c + V(sin(a) * sin(up) * R * 1.0, cos(up) * R * -1.28 - 0.01, cos(a) * sin(up) * R * 1.02 + 0.012) * k
		m.sheet(func(u: float, w: float) -> Vector3: return hood.call(roundi(w * 7), roundi(u * 21)), 21, 7, func(u: float, w: float) -> Color: return dim(col, 1.14 if u < 0.03 or u > 0.97 else 0.9 + 0.12 * sin(u * 26 + w * 4)), MB.STONE, Vector2(1, 1), V(0, 0.2, -1)); var rim := []
		for i in 13: var a := lerpf(-2.35, 2.35, i / 12.0); rim.append(c + V(sin(a) * 0.112, cos(a) * 0.155 + 0.004, 0.045 - 0.03 * absf(sin(a / 2))) * k)
		m.tube(rim, rim.map(func(_q): return Vector2(0.017, 0.024) * k), dim(col, 1.10), MB.STONE, 6)
	else: m.stone(V(0.01, y + 1.24 * k, 0.01), V(0.062, 0.035, 0.06) * k, dim(col, 1.15), 8)
	if wings:
		for sg in [-1.0, 1.0]:
			var root := V(sg * 0.08, y + 1.0 * k, -0.13); var arm := [root, root + V(sg * 0.16, 0.24, -0.05), root + V(sg * 0.30, 0.42, -0.08), root + V(sg * 0.47, 0.52, -0.10)]; m.tube(arm, [0.055, 0.05, 0.042, 0.025], dim(col, 1.05), MB.STONE, 8, 0.03)
			for row in 3:
				var n: int = [10, 9, 7][row]
				for i in n:
					var t := float(i) / (n - 1); var from: Vector3 = (arm[0] as Vector3).lerp(arm[1], t * 3) if t < 0.333 else (arm[1] as Vector3).lerp(arm[2], t * 3 - 1) if t < 0.667 else (arm[2] as Vector3).lerp(arm[3], t * 3 - 2)
					var a := lerpf(2.75, 1.35, t * t * 0.6 + t * 0.4); var L: float = [0.60, 0.38, 0.20][row] * (0.72 + 0.35 * sin(PI * (0.25 + 0.6 * t))); if row == 0 and lost == 0 and int(o.x) % n == i: L *= 0.55      # a tip has broken off
					_feather(m, from + V(0, 0, 0.012 + 0.020 * row), V(sg * sin(a), cos(a), -0.05) * L, 0.052 - 0.006 * row, dim(col, 0.94 + 0.08 * row))
	if sword:
		var b0 := y + 0.03; var b1 := y + 0.80 * k; var z := 0.268 * k; var c2 := col.lightened(0.08); var w := 0.042
		for q in [[-w, 0.0], [0.0, w]]: for f in [1.0, -1.0]: var a := V(q[0], 0, 0.004 * f if q[0] != 0 else 0.016 * f); var e := V(q[1], 0, 0.004 * f if q[1] != 0 else 0.016 * f); m.face([a + V(0, b0 + 0.12, z), e + V(0, b0 + 0.12, z), e + V(0, b1, z), a + V(0, b1, z)], V(signf(q[0] + q[1]) * 0.5, 0, f), c2, MB.STONE); m.face([a + V(0, b0 + 0.12, z), e + V(0, b0 + 0.12, z), V(0, b0, z)], V(signf(q[0] + q[1]) * 0.5, 0, f), c2, MB.STONE)
		m.tube([V(-0.17, b1 + 0.02, z), V(-0.08, b1, z), V(0, b1 - 0.005, z), V(0.08, b1, z), V(0.17, b1 + 0.02, z)], [0.028, 0.02, 0.026, 0.02, 0.028], c2, MB.STONE, 7); m.tube([V(0, b1, z), V(0, b1 + 0.13 * k, z)], [0.019, 0.016], dim(col, 0.8), MB.STONE, 7); m.ball(V(0, b1 + 0.15 * k, z), Vector3.ONE * 0.036, c2, MB.STONE, 8, 5)
static func _feather(m: MB, p: Vector3, d: Vector3, w: float, col: Color) -> void:
	var e := d.cross(V(0, 0, 1)).normalized() * w; var k := m.v.size(); var up := V(0, 0, 1)
	for q in [[0.0, 0.5], [0.35, 0.95], [0.75, 1.0], [0.93, 0.62], [1.0, 0.0]]:
		for sg in [-1.0, 0.0, 1.0]: m.point(p + d * q[0] + e * q[1] * sg + up * (0.012 if sg == 0 else 0.0), (up + e.normalized() * sg * 0.6), dim(col, (1.14 if sg == 0 else 0.84) * (0.85 + 0.2 * q[0])), Vector2(q[0], sg), MB.STONE)
	for i in 4: for j in 2: var a := k + i * 3 + j; m.tri(a, a + 1, a + 3); m.tri(a + 1, a + 4, a + 3)

## The block a figure stands on: a stepped foot, a die with a sunk panel, a moulded top.
static func plinth(m: MB, w: float, tall: float, col: Color) -> void:
	var T := func(y: float) -> Transform3D: return Transform3D(Basis.IDENTITY, V(0, y, 0))
	block(m, T.call(0.05), V(w * 1.25, 0.24, w * 1.25), dim(col, 0.85), 5, 0.014, 0.04, 3); block(m, T.call(0.22), V(w * 1.12, 0.11, w * 1.12), dim(col, 0.95), 3, 0.010, 0.045, 3); block(m, T.call(0.27 + tall / 2), V(w, tall, w), col, 4, 0.010, 0.03, 3); block(m, T.call(0.265 + tall), V(w * 1.07, 0.06, w * 1.07), dim(col, 0.95), 2, 0.006, 0.025); block(m, T.call(0.325 + tall), V(w * 1.15, 0.08, w * 1.15), dim(col, 1.06), 5, 0.008, 0.025, 3)
	for i in 4:      # a frame, and old letters nobody can read any more
		var b := Basis(V(0, 1, 0), PI / 2 * i); var h := tall * 0.30; var u := w * 0.36; var z := w / 2 + 0.004; var y := 0.27 + tall / 2
		for q in [[V(-u, h, z), V(u, h, z)], [V(-u, -h, z), V(u, -h, z)], [V(-u, -h, z), V(-u, h, z)], [V(u, -h, z), V(u, h, z)]]: m.tube([b * q[0] + V(0, y, 0), b * q[1] + V(0, y, 0)], [0.014, 0.014], dim(col, 1.08), MB.STONE, 5)
		if i == 0:
			for row in 3: for c in 6: if m.rng.randf() < 0.8: var x := -u * 0.72 + c * u * 0.29; var y1 := y + h * (0.5 - row * 0.5); for e in [0.0, m.r(0.012, 0.022)]: var y2 := y1 + m.r(0.0, 0.02); m.face([V(x + e, y1 - 0.018, z + 0.003), V(x + e + 0.006, y1 - 0.018, z + 0.003), V(x + e + 0.006, y2, z + 0.003), V(x + e, y2, z + 0.003)], V(0, 0, 1), dim(col, 0.45), MB.STONE)
	foot(m, w * 0.66, 10)

# ---------------------------------------------------------------- whole things
static func at_(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

## A stone raised by hands: tall, split by frost, chiselled runes that glow. Gives its face back: f(angle, height).
static func menhir(m: MB, tall: float, wx: float, wz: float, col: Color, split := 0.0) -> Callable:
	var o := V(m.r(0, 90), m.r(0, 90), m.r(0, 90)); var lean := V(m.r(-0.06, 0.06), 0, m.r(-0.05, 0.02)); var planes := []
	for i in 9: planes.append([V(m.r(-1, 1), m.r(-0.15, 0.35), m.r(-1, 1)).normalized(), m.r(0.72, 0.92)])
	var f := func(a: float, h: float) -> Vector3:
		var t := clampf(h / tall, -0.1, 1.0); var c := cos(a); var s := sin(a); var k := 1.0 / pow(pow(absf(c), 3.2) + pow(absf(s), 3.2), 1.0 / 3.2); var tip := sqrt(maxf(0, 1.0 - pow(maxf(0, (t - 0.80) / 0.20), 2.0))) if t > 0.80 else 1.0; tip = maxf(tip, 0.42); var u := V(s * k, (t - 0.5) * 2.0, c * k)
		for q in planes: var over: float = V(u.x, u.y * 0.35, u.z).dot(q[0]) - q[1]; if over > 0: u -= q[0] * V(1, 0, 1) * over
		var w := (1.0 - 0.24 * t + 0.08 * (1.0 - t)) * tip * (1.0 + 0.05 * nz(V(c * 1.6, h * 2.2, s * 1.6) + o) + 0.02 * nz(V(c * 6, h * 8, s * 6) + o)); return V(u.x * wx * w, h - split * maxf(0, sin(a - 1.0)) * smoothstep(0.75, 1.0, t), u.z * wz * w) + lean * h
	var rows := 16; skin(m, rows, 30, func(i: int, j: int) -> Vector3: return f.call(TAU * j / 30, lerpf(-0.12, tall, i / float(rows))), func(i: int, j: int) -> Color: var h := lerpf(0, 1, i / float(rows)); var a := TAU * j / 30; return dim(col, (0.80 + 0.28 * h) * (1.0 + 0.16 * nz(V(cos(a) * 3, h * 4, sin(a) * 3) + o)) * (1.0 - 0.35 * smoothstep(0.45, 0.6, absf(nz(V(cos(a) * 1.5, h * 1.1, sin(a) * 1.5) - o))))))
	var top := []; for j in 30: top.append(f.call(TAU * j / 30, tall))
	face_(m, top, V(0, 1, 0), dim(col, 1.1), 0.04, o); return f
static func runes(m: MB, f: Callable, from: float, to: float, n: int, col: Color) -> void:      # one under the other on the side of +z; cut into the stone, so each lies on it
	var marks := [[[0, 0, 0, 1], [0, 1, 0.6, 0.65], [0, 0.65, 0.6, 0.3]], [[0, 0, 0, 1], [0, 0.95, 0.6, 0.7], [0, 0.6, 0.6, 0.35]], [[-0.4, 0, 0, 1], [0.4, 0, 0, 1], [-0.25, 0.45, 0.25, 0.45]], [[-0.35, 0, 0.35, 1], [0.35, 0, -0.35, 1]], [[-0.4, 0, -0.4, 1], [0.4, 0, 0.4, 1], [-0.4, 0.7, 0.4, 0.4]], [[0, 0, 0, 1], [-0.4, 0.6, 0, 1], [0.4, 0.6, 0, 1]]]
	for i in n:
		var h := lerpf(to, from, i / maxf(1, n - 1)); var s := 0.115; var mark: Array = marks[m.rng.randi() % marks.size()]
		for q in mark:
			var pts := []
			for e in 4: var t := e / 3.0; pts.append(f.call(lerpf(q[0], q[2], t) * s * 1.7, h + lerpf(q[1], q[3], t) * s * 1.45) + V(0, 0, 0.002))
			m.tube(pts, [0.010, 0.013, 0.013, 0.010], col, MB.STONE, 5)

## A grave. s: 0 a round slab with a cross cut in it, 1 a ringed cross, 2 a slab that broke in two.
static func grave(m: MB, s: int) -> void:
	var G := Props.GREY; var k := m.r(0.92, 1.05); var lean := V(-0.08, 0.0, m.r(-0.07, 0.07)); var back := T3(V(0, 0, 0), lean)
	if s == 1:
		for q in [[V(0, 0.30, 0), V(0.20, 0.72, 0.15)], [V(0, 0.84, 0), V(0.155, 0.44, 0.13)], [V(-0.205, 0.80, 0), V(0.26, 0.15, 0.125)], [V(0.205, 0.80, 0), V(0.26, 0.15, 0.125)]]: block(m, back * at_(V(0, 0, 0)) * at_(q[0] * k), q[1] * k, G, 2, 0.008, 0.022)
		var ring := []; for i in 21: var a := TAU * i / 20; ring.append(back * (V(cos(a) * 0.205, 0.80 + sin(a) * 0.205, 0) * k))
		m.tube(ring, ring.map(func(_q): return Vector2(0.036, 0.030)), dim(G, 0.95), MB.STONE, 7, 0.05, V(0, 0, 1), false); m.ball(back * (V(0, 0.80, 0.07) * k), V(0.05, 0.05, 0.03), dim(G, 1.1), MB.STONE, 8, 5); block(m, at_(V(0, 0.02, 0)), V(0.44, 0.16, 0.30), dim(G, 0.85), 4)
	else:
		var W := 0.29; var T_ := 0.068; var o := V(m.r(0, 90), 0, 0); var H := (0.98 if s == 0 else 0.62) * k; var ups := 11
		var edge := func(t: float) -> Vector2: return Vector2(W * (cos((t - 0.68) / 0.32 * PI / 2) if t > 0.68 else 1.0), 0) if s == 0 else Vector2(W, 0)
		var spot := func(i: int, j: int) -> Vector3:
			var a := TAU * j / 28; var t := float(i) / ups; var w: float = maxf(0.02, edge.call(minf(t, 0.985)).x); var h := -0.10 + (H + 0.10) * (0.68 + 0.32 * sin((t - 0.68) / 0.32 * PI / 2) if t > 0.68 and s == 0 else t); var q := 4.5; var c := cos(a); var e := sin(a); var r := 1.0 / pow(pow(absf(c), q) + pow(absf(e), q), 1.0 / q)
			if s == 2: h -= (0.20 * maxf(0, sin(c * r * 2.2 + 0.4)) + 0.05 * absf(nz(V(c * r * 3, e, 2) + o))) * smoothstep(0.6, 1.0, t)
			return back * (V(c * r * w, h, e * r * T_) * (1.0 + 0.010 * nz(V(c * 4, t * 6, e * 4) + o)))
		skin(m, ups, 28, spot, func(i: int, j: int) -> Color: return dim(G, (0.82 + 0.22 * i / float(ups)) * (1.0 + 0.14 * nz(V(j * 0.3, i * 0.5, 0) + o)) * (1.08 if j % 7 == 3 else 1.0)))
		if s == 2:
			var ring := []; for j in 28: ring.append(spot.call(ups, j))
			face_(m, ring, back.basis * V(0, 1, 0), dim(G, 1.15), 0.03, o); block(m, at_(V(0.12, 0.10, 0.30), V(-1.25, 0.5, 0.1)), V(0.54, 0.36, 0.12), G, 6, 0.010, 0.025, 3)
		var z := T_ + 0.004; var line := func(x0: float, y0: float, x1: float, y1: float, w: float) -> void: var a := V(x0, y0, z); var b := V(x1, y1, z); var e := (b - a).cross(V(0, 0, 1)).normalized() * w; m.face([back * (a - e), back * (a + e), back * (b + e), back * (b - e)], back.basis * V(0, 0, 1), dim(G, 0.42), MB.STONE)
		if s == 0: line.call(0, 0.42, 0, 0.80, 0.016); line.call(-0.12, 0.68, 0.12, 0.68, 0.016)
		for i in (3 if s == 0 else 2): var y := 0.34 - i * 0.065; var x := -0.18; while x < 0.16: var w := m.r(0.02, 0.07); line.call(x, y, minf(x + w, 0.18), y + m.r(-0.004, 0.004), 0.007); x += w + 0.018
	var earth := Color("4b3e31"); var o2 := V(m.r(0, 90), 0, 0)      # the mound, sunk in the middle, with a kerb of small stones
	skin(m, 6, 26, func(i: int, j: int) -> Vector3: var a := TAU * j / 26; var t := i / 6.0; return V(cos(a) * 0.36 * (1 - t), 0.14 * sin(minf(t, 0.8) * PI * 0.62) + 0.030 * nz(V(cos(a) * 1.4 * (1 - t), 0, sin(a) * 2.4 * (1 - t)) * 2.0 + o2) - 0.03, 0.62 + sin(a) * 0.60 * (1 - t)), func(i: int, j: int) -> Color: return dim(earth, 0.85 + 0.12 * i / 3.0 + 0.2 * nz(V(cos(TAU * j / 26), 0, sin(TAU * j / 26)) * (6 - i) * 0.6 + o2)))
	for i in 15: var a := TAU * i / 15 + m.r(-0.1, 0.1); if m.rng.randf() < 0.85: m.stone(V(cos(a) * 0.38, 0.03, 0.62 + sin(a) * 0.60), V(0.075, 0.06, 0.06) * m.r(0.7, 1.35), G.lerp(Props.DARKS, m.r(0, 1)), 8)
	foot(m, 0.32, 7); ivy(m, func(a: float, h: float) -> Vector3: return back * V(clampf(cos(a) * 0.40, -0.29, 0.29) if s != 1 else cos(a) * 0.10, h, clampf(sin(a) * 0.4, -0.072, 0.072)), 2.2 + s, 0.55, 0.8, 34, 0.8)
static func T3(p: Vector3, e: Vector3) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

## A sword stuck in the ground: q places its point's end, y up along it. How long the war is over shows on it.
static func blade_(m: MB, q: Transform3D, long: float, w: float, col: Color, grip: Color, gold: Color) -> void:
	var pts := [-0.12, long * 0.25, long * 0.5, long * 0.75, long]; var o := m.r(0, 90); var rust := Color("6e4a34"); var secs := [[-1.0, 0.0], [-0.35, 0.8], [0.0, 0.45], [0.35, 0.8], [1.0, 0.0]]
	for f in [1.0, -1.0]:
		var k := m.v.size()
		for y: float in pts:
			for x in secs: var nick: float = 1.0 - (0.16 * maxf(0, nz(V(x[0] * 3, y * 9, o))) if absf(x[0]) == 1 else 0.0); m.point(q * V(x[0] * w * nick, y, x[1] * w * 0.16 * f), q.basis * V(x[0] * 0.5 if x[0] != 0 else 0.0, 0, f), col.lerp(rust, 0.55 * smoothstep(0.1, 0.5, nz(V(x[0], y * 4, o + 9)) + 0.35 * (1 - y / long))) * (1.12 if absf(x[0]) == 1 else 0.8 if x[0] == 0 else 1.0), Vector2(y, x[0]), MB.METAL); m.c[-1].a = 1.0
		for i in pts.size() - 1: for j in 4: var a := k + i * 5 + j; m.tri(a, a + 1, a + 5); m.tri(a + 1, a + 6, a + 5)
	m.tube([q * V(-0.16, long + 0.03, 0), q * V(-0.10, long + 0.008, 0), q * V(0, long + 0.012, 0), q * V(0.10, long + 0.008, 0), q * V(0.16, long + 0.03, 0)], [0.024, 0.016, 0.024, 0.016, 0.024], Props.IRON, MB.METAL, 7); var hilt := []; var th := []
	for i in 8: hilt.append(q * V(0, long + 0.02 + i * 0.032, 0)); th.append(0.021 if i % 2 else 0.0175)
	m.tube(hilt, th, grip, MB.LEATHER, 7); m.ball(q * V(0, long + 0.27, 0), V(0.038, 0.034, 0.024), gold, MB.METAL, 8, 5)

## A round shield of boards with an iron rim; it lies or leans as q says, its face to +y.
static func shield(m: MB, q: Transform3D, R: float, col: Color, hurt := true) -> void:
	var n := 7
	for i in n:
		var x0 := -R + 2 * R * i / n; var x1 := x0 + 2 * R / n - 0.006; var h0 := sqrt(maxf(0.0004, R * R - pow(x0, 2))); var h1 := sqrt(maxf(0.0004, R * R - pow(x1, 2))); var c := m.shade(col.lerp(Props.OLD, 0.15 + 0.5 * float(i % 3 == 1)), 0.10); var hi := 0.022 * (1.0 - pow((x0 + x1) / 2 / R, 2)); var lost := hurt and i == 5
		var a := [V(x0, hi, -h0), V(x1, hi, -h1), V(x1, hi, h1 * (0.35 if lost else 1.0)), V(x0, hi, h0 * (0.2 if lost else 1.0))]; m.face(a.map(func(p): return q * p), q.basis * V(0, 1, 0), c, MB.WOOD, a.map(func(p): return Vector2(p.z, p.x))); m.face(a.map(func(p): return q * (p - V(0, 0.03, 0))), q.basis * V(0, -1, 0), dim(Props.OLD, 0.7), MB.WOOD, a.map(func(p): return Vector2(p.z, p.x)))
	var ring := []; for i in 25: var a := lerpf(1.15, 1.15 + TAU - (0.55 if hurt else 0.0), i / 24.0); ring.append(q * V(cos(a) * R, 0, sin(a) * R))
	m.tube(ring, ring.map(func(_q): return Vector2(0.018, 0.026)), Props.IRON, MB.METAL, 6, 0.04, q.basis * V(0, 1, 0)); m.tube([q * V(0, 0.01, 0), q * V(0, 0.032, 0), q * V(0, 0.062, 0), q * V(0, 0.082, 0)], [R * 0.33, R * 0.30, R * 0.18, 0.012], Props.IRON.lightened(0.08), MB.METAL, 12)
	for i in 8: var a := TAU * i / 8; m.ball(q * V(cos(a) * R * 0.27, 0.030, sin(a) * R * 0.27), Vector3.ONE * 0.011, Props.IRON.lightened(0.25), MB.METAL, 5, 3)

static func helm(m: MB, q: Transform3D, s: float, col: Color) -> void:      # it lies on its side in the grass
	var o := m.r(0, 90); skin(m, 9, 22, func(i: int, j: int) -> Vector3: var a := TAU * j / 22; var t := i / 9.0; var r := cos(t * PI / 2 * 0.98) if t > 0.45 else 0.80 + 0.05 * t; r = minf(r, 0.80) * 1.2; var dent := 1.0 - 0.10 * maxf(0, nz(V(cos(a) * 2, t * 3, sin(a) * 2 + o))); return q * (V(cos(a) * 0.115 * r * dent, -0.10 + 0.27 * t, sin(a) * 0.135 * r * dent) * s), func(i: int, j: int) -> Color: var a := TAU * j / 22; return dim(col.lerp(Color("6e4a34"), 0.6 * smoothstep(0.15, 0.6, nz(V(cos(a) * 3, i * 0.4, sin(a) * 3 + o)))), 1.0 if i < 8 else 1.15), MB.METAL)
	for sg in [-1.0, 1.0]: m.face([q * (V(sg * 0.012, 0.022, 0.134) * s), q * (V(sg * 0.075, 0.030, 0.108) * s), q * (V(sg * 0.078, 0.046, 0.106) * s), q * (V(sg * 0.012, 0.046, 0.134) * s)], q.basis * V(0, 0, 1), Color("0c0a09"), MB.LEATHER)
	m.tube([q * (V(0, -0.09, 0.136) * s), q * (V(0, 0.06, 0.140) * s), q * (V(0, 0.14, 0.085) * s), q * (V(0, 0.172, 0) * s), q * (V(0, 0.13, -0.09) * s)], [0.011 * s, 0.013 * s, 0.014 * s, 0.014 * s, 0.008 * s], dim(col, 1.2), MB.METAL, 5)
	var rim := []; for i in 17: var a := TAU * i / 16; rim.append(q * (V(cos(a) * 0.112, -0.098, sin(a) * 0.132) * s))
	m.tube(rim, rim.map(func(_q): return 0.009 * s), dim(col, 1.15), MB.METAL, 5, 0.0, Vector3.ZERO, false); m.ball(q * (V(0, -0.02, 0) * s), V(0.095, 0.05, 0.11) * s, Color("0c0a09"), MB.LEATHER, 9, 5)

## One joint of a backbone: a body, a spine that points up, two short wings.
static func joint(m: MB, p: Vector3, along: Vector3, up: Vector3, s: float, col: Color, tall := 1.0) -> void:
	var e := along.cross(up).normalized(); m.tube([p - along * s * 0.42, p - along * s * 0.30, p, p + along * s * 0.30, p + along * s * 0.42], [s * 0.36, s * 0.42, s * 0.31, s * 0.42, s * 0.36], dim(col, 0.95), MB.SKIN, 8, 0.05)
	m.tube([p + up * s * 0.25, p + up * s * (0.25 + 0.55 * tall) - along * s * 0.15, p + up * s * (0.25 + 0.95 * tall) - along * s * 0.38], [Vector2(0.10, 0.20) * s, Vector2(0.08, 0.17) * s, Vector2(0.09, 0.11) * s], dim(col, 1.08), MB.SKIN, 6, 0.0, e)
	for sg in [-1.0, 1.0]: m.tube([p + e * sg * s * 0.25 + up * s * 0.1, p + e * sg * s * 0.75 + up * s * 0.16 - along * s * 0.1], [s * 0.13, s * 0.07], dim(col, 1.0), MB.SKIN, 5)
static func rib(m: MB, pts: Array, w: float, col: Color, broken := false) -> void:
	var path := []; var th := []; var c := []; var n := 9; var end := 6 if broken else n
	for i in end:
		var t := i / float(n - 1) * (pts.size() - 1); var j := mini(int(t), pts.size() - 2); var f := t - j; var a: Vector3 = pts[maxi(j - 1, 0)]; var b: Vector3 = pts[j]; var d: Vector3 = pts[j + 1]; var e: Vector3 = pts[mini(j + 2, pts.size() - 1)]; path.append(b.cubic_interpolate(d, a, e, f)); var u := i / float(n - 1); th.append(Vector2(w * lerpf(1.0, 0.45, u), w * lerpf(0.75, 0.40, u) * 1.5)); c.append(dim(col, 0.88 + 0.22 * sin(PI * u)))
	m.tube(path, th, c, MB.SKIN, 6, 0.05)

# ---------------------------------------------------------------- old trees
## A trunk grown of strands that twist about each other, and roots that go down between the stones.
static func bole(m: MB, tall: float, R: float, strands: int, twist: float, col: Color, light := false) -> void:
	m.tube([V(0, -0.2, 0), V(0, tall * 0.35, 0), V(0, tall, 0)], [R * 0.95, R * 0.62, 0.03], dim(col, 0.8), MB.BARK, 6 if light else 10, 0.05)
	for i in strands:
		var a := TAU * i / strands + m.r(-0.15, 0.15); var path := []; var th := []; var c := []; var far := m.r(1.9, 2.7)
		for j in 9:
			if light and j in [3, 5, 7]: continue
			var t := j / 8.0; var e := a + twist * t; var d := V(cos(e), 0, sin(e))
			if j == 0: path.append(d * R * far + V(0, -0.10, 0)); th.append(R * 0.12)
			elif j == 1: path.append(d * R * (far * 0.62) + V(0, 0.04, 0)); th.append(R * 0.26)
			else: var h := pow((t - 0.125) / 0.875, 1.25); path.append(d * R * lerpf(0.78, 0.03, h) + V(0, 0.10 + h * (tall - 0.10), 0)); th.append(lerpf(R * 0.46, 0.014, h))
			c.append(dim(col, 0.85 + 0.25 * absf(sin(i * 2.3 + t * 3.0))))
		m.tube(path, th, c, MB.BARK, 4 if light else 7, 0.10)

## One bough: a stem that sinks and lifts its end, sprays of needles to both sides and hanging under it.
## light: for a tree that stands far off. Every number is drawn as before, so both trees have the same outline; every other spray is left out and the rest are broader, of two faces.
static func bough(m: MB, l: MB, from: Vector3, d: Vector3, L: float, fall: float, lift: float, low: Color, high: Color, sprays: int, fine: float, light := false) -> void:
	var at := func(t: float) -> Vector3: return from + d * L * t + V(0, -fall * L * t * (1.0 - 0.35 * t) + lift * L * t * t * t, 0)
	if light: m.tube([at.call(0.0), at.call(0.9)], [0.030 * sqrt(L), 0.006], Color("4c3a2b"), MB.BARK, 3)
	else: m.tube([at.call(0.0), at.call(0.5), at.call(0.95)], [0.030 * sqrt(L), 0.018 * sqrt(L), 0.005], Color("4c3a2b"), MB.BARK, 5)
	var e := d.cross(Vector3.UP).normalized()
	for i in sprays:
		var t := (i + 0.6) / sprays; var p: Vector3 = at.call(t); var g: Vector3 = (at.call(minf(t + 0.06, 1.0)) - at.call(maxf(t - 0.06, 0.0))).normalized(); var sg := 1.0 if i % 2 else -1.0; var w := L * 0.42 * sin(PI * (0.22 + 0.70 * t)) * l.r(0.8, 1.2); var col := l.shade(low.lerp(high, clampf(0.15 + 0.75 * t + l.r(-0.15, 0.15), 0, 1)), 0.12); var side := (e * sg + g * 0.75 + V(0, l.r(-0.35, 0.05), 0)).normalized()
		if light and (i / 2) % 2: continue
		for q in (1 if light and i % 4 else 2):
			var h: Vector3 = (side + V(0, -0.45 * q, 0) + g * 0.35 * q).normalized(); var turn := h.cross(V(0, 1, 0)).normalized()
			if light: _spray(l, p, h * w * (1.04 - 0.25 * q), turn * w * fine * 2.5, col.darkened(0.16 * q), 0.15 + 0.45 * t, (V(0, 0.9, 0) + d * 0.45 + h * 0.3).normalized())
			else: l.leaf(p, h * w * (1.0 - 0.25 * q), turn * w * fine, col.darkened(0.16 * q), 0.15 + 0.45 * t, (V(0, 0.9, 0) + d * 0.45 + h * 0.3).normalized())
	var tip: Vector3 = at.call(0.93); l.leaf(tip, (d + V(0, lift - fall * 0.3, 0)).normalized() * L * 0.26, e * L * 0.05, high, 0.6, (V(0, 0.9, 0) + d * 0.5).normalized())

static func _spray(l: MB, p: Vector3, along: Vector3, side: Vector3, col: Color, loose: float, nn: Vector3) -> void:      # a leaf of two faces
	col.a = loose; var pale := col.lightened(0.08); pale.a = loose; var k := l.v.size(); l.point(p, nn, col, Vector2(0.5, 0), 0); l.point(p + along * 0.5 + side, nn, col, Vector2(0, 0.5), 0); l.point(p + along * 0.5 - side, nn, col, Vector2(1, 0.5), 0); l.point(p + along, nn, pale, Vector2(0.5, 1), 0); l.ix.append_array([k, k + 1, k + 2, k + 1, k + 3, k + 2])

static func pine(m: MB, l: MB, tall: float, light := false) -> void:
	bole(m, tall * 0.97, 0.20, 7, 0.5, Color("54402f"), light); var tiers := 14
	for j in tiers:
		var t := j / float(tiers); var R := 1.42 * pow(1.0 - t, 0.80) + 0.16; var n := int(4 + 5 * (1.0 - t)); var y := lerpf(0.95, tall * 0.96, pow(t, 0.92))
		for i in n: var a := TAU * (i + 0.5 * (j % 2)) / n + l.r(-0.2, 0.2); bough(m, l, V(0, y + l.r(-0.06, 0.06), 0), V(cos(a), 0, sin(a)), R * l.r(0.82, 1.12), 0.46 - 0.35 * t, 0.26, Color("1b3022"), Color("5b8052"), int(9 + 9 * R), 0.17, light)
	for i in 5: var a := TAU * i / 5; l.leaf(V(0, tall * 0.94, 0), V(cos(a) * 0.07, 0.30, sin(a) * 0.07), V(-sin(a), 0, cos(a)) * 0.03, Color("5b8052"), 0.6, V(cos(a), 0.6, sin(a)).normalized())
	for i in 5: var a := i * 2.4; m.tube([V(cos(a) * 0.13, 0.45 + i * 0.09, sin(a) * 0.13), V(cos(a) * 0.36, 0.42 + i * 0.09, sin(a) * 0.36)], [0.022, 0.006], Color("5d4a39"), MB.BARK, 5)      # dead stubs under the green
	for i in 7: var a := i * 2.4 + 0.5; var t := l.r(0.35, 0.8); var R := 0.75 * (1.42 * pow(1 - t, 0.8)); var p := V(cos(a) * R, lerpf(0.95, tall, t) - R * 0.38, sin(a) * R); m.tube([p, p - V(0, 0.05, 0), p - V(0, 0.13, 0), p - V(0, 0.17, 0)], [0.012, 0.034, 0.028, 0.006], Color("7a5a3c"), MB.BARK, 3 if light else 6, 0.08)
	if not light: foot(m, 0.42, 6, false)

static func yew(m: MB, l: MB, tall: float, light := false) -> void:      # the graveyard tree: a red twisted trunk, green so dark it is near black, and berries
	bole(m, tall * 0.92, 0.25, 8, 2.2, Color("6b4433"), light); var tiers := 17
	for j in tiers:
		var t := j / float(tiers); var R := 0.70 * sin(PI * (0.26 + 0.70 * t)) + 0.14; var n := 8 if t < 0.8 else 5
		for i in n:
			var a := TAU * (i + 0.5 * (j % 2)) / n + l.r(-0.2, 0.2); var d := V(cos(a), 0, sin(a)); var y := lerpf(0.55, tall * 0.90, t); bough(m, l, V(0, y, 0) + d * 0.05, d, R * l.r(0.85, 1.12), -0.50, 0.12, Color("142319"), Color("3d6142"), 10, 0.20, light)
			if (i * 3 + j) % 5 == 0: var p := V(0, y + R * 0.38, 0) + d * R * 0.88; l.ball(p, V(0.026, 0.028, 0.026), Color(Color("b3262a"), 0.3), MB.SKIN, 4 if light else 6, 2 if light else 4)
	if not light: foot(m, 0.45, 7, false)

## The door in the hollow oak: thick lips of bark grown round a dark that goes in, with mushrooms and a sill worn smooth.
static func hollow(m: MB, bark: Color) -> void:
	bole_skirt(m, bark); var z := func(y: float) -> float: return lerpf(0.86, 0.50, clampf(y / 1.2, 0, 1))
	var ring := func(k: float, a: float) -> Vector3: var y := 0.60 + sin(a) * 0.50 * k; var x := cos(a) * (0.29 - 0.07 * sin(a)) * k; return V(x, y, z.call(y))
	skin(m, 5, 24, func(i: int, j: int) -> Vector3: var a := -TAU * j / 24; var t := i / 5.0; return ring.call(lerpf(1.06, 0.55, t), a) + V(0, 0, 0.05 - 0.30 * t), func(i: int, _j: int) -> Color: return dim(bark, [0.9, 0.5, 0.26, 0.14, 0.08, 0.05][i]), MB.BARK)
	var back := []; for j in 16: back.append(ring.call(0.60, TAU * j / 16) - V(0, 0, 0.18))
	m.face(back, V(0, 0, 1), Color("070504"), MB.LEATHER)
	for q in [[1.10, 0.095, 1.0], [1.36, 0.065, 0.85], [1.58, 0.045, 0.75]]:
		var path := []; var th := []; for i in 21: var a := -PI / 2 + TAU * i / 20; path.append(ring.call(q[0] * (1.0 + 0.04 * sin(a * 5 + q[0] * 9)), a) + V(0, 0, 0.05 - 0.09 * (q[0] - 1.1))); th.append(Vector2(q[1], q[1] * 1.15) * (1.0 + 0.22 * sin(a * 3.0 + q[0] * 5)))
		m.tube(path, th, dim(bark, q[2] * 1.12), MB.BARK, 8, 0.08, V(0, 0, 1), false)
	for i in 7: var a: float = [0.3, 0.55, 2.7, 2.95, 3.3, -0.1, 2.45][i]; var p: Vector3 = ring.call(1.42, a) + V(0, 0, 0.05); var s := m.r(0.05, 0.085); m.tube([p - V(0, 0.010, 0), p, p + V(0, 0.028, 0)], [Vector2(s * 0.7, s * 0.7), Vector2(s, s), Vector2(s * 0.45, s * 0.45)], [Color("d8c6a0"), Color("b9683a"), Color("a4512c")], MB.SKIN, 9)
	foot(m, 0.85, 10, false)
static func bole_skirt(m: MB, bark: Color) -> void:      # the swollen base; it follows the trunk that is already in m, which leans
	var mid := []
	for i in 14:
		var y := lerpf(-0.2, 2.15, i / 13.0); var sum := V(0, 0, 0); var n := 0
		for k in mini(m.v.size(), 100): if absf(m.v[k].y - y) < 0.30: sum += m.v[k]; n += 1
		mid.append(V(sum.x / maxf(1, n), 0, sum.z / maxf(1, n)) * smoothstep(0.35, 0.75, i / 13.0))
	var o := V(m.r(0, 90), 0, 0); skin(m, 13, 40, func(i: int, j: int) -> Vector3: var a := TAU * j / 40; var h := i / 13.0; var y := lerpf(-0.2, 2.15, h); var r := lerpf(0.92, 0.17, pow(h, 0.62)); r *= 1.0 + 0.10 * (1 - h) * sin(a * 7 + h * 2.0 + o.x) + 0.05 * sin(a * 17 + h * 5) * (1 - 0.6 * h) + 0.05 * nz(V(cos(a) * 2, h * 4, sin(a) * 2) + o); var x := sin(a) * r; var in_: float = 0.55 * smoothstep(1.5, 0.9, pow(x / 0.29, 2) + pow((y - 0.6) / 0.5, 2)) if cos(a) > 0 else 0.0; return V(x, y, cos(a) * r - in_) + mid[i], func(i: int, j: int) -> Color: var a := TAU * j / 40; return dim(bark, 0.95 + 0.20 * sin(a * 7 + i / 13.0 * 2.0 + o.x) + 0.08 * sin(a * 17)), MB.BARK)
	for i in 7: var a := TAU * i / 7 + 0.45; var d := V(sin(a), 0, cos(a)); m.tube([d * 0.74 + V(0, 0.40, 0), d * 0.94 + V(0, 0.14, 0), d * 1.20 + V(d.z, 0, -d.x) * 0.10 + V(0, 0.02, 0), d * 1.42 + V(0, -0.12, 0)], [0.17, 0.14, 0.08, 0.03], dim(bark, 0.95), MB.BARK, 8, 0.10)

# ---------------------------------------------------------------- ice, black glass, fire under a crust
## The colour of hot stone: 0 a cold crust, 1 the heart of the fire. It shines by itself only where it is hot.
static func heat(k: float, cold := Color("1f1b1c")) -> Color:
	k = clampf(k, 0, 1); var q := cold.lerp(Color("8f1c08"), smoothstep(0.0, 0.35, k)).lerp(Color("e8480c"), smoothstep(0.35, 0.72, k)).lerp(Color("ff9a30"), smoothstep(0.72, 1.0, k)); q.a = 1.0 - 0.34 * smoothstep(0.10, 0.95, k); return q
## Plates of cooled lava that drift on what still glows between them. hot(t): how hot the seams are at t, 0 the middle, 1 the rim, which lies `sunk` lower.
static func crust(m: MB, p: Vector3, R: float, plates: int, hot: Callable, sunk := 0.08, rows := 14, sides := 48) -> void:
	var at := []; for i in plates: var a := i * 2.4 + m.r(-0.3, 0.3); at.append(Vector2(cos(a), sin(a)) * sqrt((i + 0.4) / plates) * R * m.r(0.9, 1.08))
	var tint := []; for i in plates: tint.append(m.r(0.75, 1.35))
	var look := func(q: Vector2) -> Vector3:
		var a := 9.0; var b := 9.0; var who := 0; q += Vector2(nz(V(q.x * 5, 3, q.y * 5)), nz(V(q.x * 5, 9, q.y * 5))) * R * 0.09
		for i in plates:
			var d := q.distance_to(at[i])
			if d < a: b = a; a = d; who = i
			elif d < b: b = d
		return V(b - a, who, a)
	var place := func(i: int, j: int) -> Vector2: var a := TAU * j / sides; return Vector2(cos(a), sin(a)) * R * maxf(0.01, float(i) / rows)
	skin(m, rows, sides, func(i: int, j: int) -> Vector3: var q: Vector2 = place.call(i, j); var e: Vector3 = look.call(q); var t := float(i) / rows; return p + V(q.x, R * 0.085 * smoothstep(0.0, 0.16 * R, e.x) + 0.012 * nz(V(q.x * 9, e.y, q.y * 9)) - sunk * t * t * t, q.y), func(i: int, j: int) -> Color: var e: Vector3 = look.call(place.call(i, j)); var h: float = hot.call(float(i) / rows); return heat(h * (1.0 - smoothstep(0.0, 0.15 * R, e.x)), dim(Color("2b2728"), tint[int(e.y)])), MB.STONE)

## One facet of a gem between four corners (low left, low right, high left, high right): shallow scallops struck out of it, its own light on every point. col(place, edge, up).
static func facet(m: MB, A: Vector3, B: Vector3, C: Vector3, D: Vector3, inside: Vector3, nt: int, scallops: int, deep: float, col: Callable, stuff: int) -> void:
	var us := [0.0, 0.10, 0.36, 0.64, 0.90, 1.0]; var out := (B - A).cross(C - A).normalized(); if out.length() < 0.5: return
	if out.dot(A + B + C + D - inside * 4) < 0: out = -out
	var dents := []; for i in scallops: dents.append([Vector2(m.r(0.1, 0.9), m.r(0.0, 1.0)), m.r(0.22, 0.42), m.r(0.5, 1.0) * deep])
	var tall := (C + D - A - B).length() / 2; var wide := maxf(0.02, (B - A).length()); var g := []
	for i in nt + 1:
		var t := float(i) / nt; var row := PackedVector3Array()
		for u: float in us:
			var q := A.lerp(B, u).lerp(C.lerp(D, u), t); var in_ := 0.0
			for d in dents: var far: float = Vector2(u - d[0].x, (t - d[0].y) * tall / wide).length() / d[1]; if far < 1.0: in_ = maxf(in_, d[2] * (1.0 - far * far))
			row.append(q - out * in_ * smoothstep(0.0, 0.2, minf(u, 1.0 - u)) * smoothstep(0.0, 0.12, minf(t, 1.0 - t)))
		g.append(row)
	var k := m.v.size(); var w := us.size()
	for i in nt + 1:
		for j in w: var nn: Vector3 = (g[i][mini(j + 1, w - 1)] - g[i][maxi(j - 1, 0)]).cross(g[mini(i + 1, nt)][j] - g[maxi(i - 1, 0)][j]).normalized(); nn = out if nn.length() < 0.5 else (nn if nn.dot(out) > 0 else -nn); var q: Vector3 = g[i][j]; m.point(q, nn, col.call(q, 1.0 if j == 0 or j == w - 1 else 0.0, float(i) / nt), Vector2(q.x + q.z, q.y), stuff)
	for i in nt: for j in w - 1: var a := k + i * w + j; var b := a + w; m.tri(a, a + 1, b); m.tri(a + 1, b + 1, b)
## A pillar of ice or a splinter of black glass, from p to top. flat: how thin it is across. lit(place, edge, up from 0 to 1) gives the colour.
static func gem(m: MB, p: Vector3, top: Vector3, w: float, lit: Callable, sides := 6, flat := 1.0, scallops := 0, stuff := MB.LEATHER) -> void:
	var d := top - p; var L := d.length(); d /= L; var x := V(1, 0, 0) - d * d.x; x = x.normalized() if x.length() > 0.1 else V(0, 0, 1); var y := d.cross(x); var a0 := m.r(0, TAU); var low := []; var high := []; var tip := top + (x * m.r(-1, 1) + y * m.r(-1, 1)) * w * 0.25; var nt := clampi(int(L / 0.17), 3, 9)
	for i in sides: var a := a0 + TAU * (i + m.r(-0.2, 0.2)) / sides; var k := w * m.r(0.80, 1.10); var up := m.r(0.55, 0.86); var q := x * cos(a) * k + y * sin(a) * k * flat; low.append(p - d * 0.10 + q * 0.9); high.append(p + d * L * up + q * (1.0 - 0.24 * up))
	for i in sides: var j := (i + 1) % sides; facet(m, low[i], low[j], high[i], high[j], p + d * L * 0.4, nt, scallops, w * 0.16, func(q: Vector3, e: float, t: float) -> Color: return lit.call(q, e, t * 0.75), stuff); facet(m, high[i], high[j], tip, tip, p + d * L * 0.4, 3, 0, 0, func(q: Vector3, e: float, t: float) -> Color: return lit.call(q, e, 0.75 + 0.25 * t), stuff)

static func ice(m: MB, s: int) -> void:
	var blue := Color("5e9fc4"); var o := V(s * 7.0, 0, 3); var hoar := Color("e4eff5")
	var lit := func(q: Vector3, e: float, t: float) -> Color:
		var crack := 1.0 - smoothstep(0.02, 0.13, absf(nz(q * 2.6 + o))); var mist := smoothstep(0.0, 0.7, nz(q * V(1.4, 0.7, 1.4) + o * 2)); var c := Color("2f6d92").lerp(blue, smoothstep(0.0, 0.55, t)).lerp(Color("a9d3e6"), 0.55 * mist + 0.35 * t); c = c.lerp(hoar, clampf(0.55 * e + 0.60 * crack + 0.8 * smoothstep(0.86, 1.0, t), 0, 0.9)); c.a = 1.0 - 0.055 * (1.0 - e) * (1.0 - crack); return c
	for i in 9: var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.085 * i; var top := d * (k + 0.12 * i) + V(0, [2.2, 1.7, 1.3, 1.5, 1.0, 0.8, 0.9, 0.6, 0.5][i], 0); gem(m, d * k, top, 0.24 - i * 0.014, lit, 6 if i < 5 else 5)
	skin(m, 6, 30, func(i: int, j: int) -> Vector3: var a := TAU * j / 30; var t := i / 6.0; var R := 0.84 + 0.14 * nz(V(cos(a) * 1.6, s * 4.0, sin(a) * 1.6)); return V(cos(a) * R * t, 0.17 * (1 - t * t) + 0.05 * nz(V(cos(a) * t * 4, s, sin(a) * t * 4)) * (1 - t) - 0.05 * t * t, sin(a) * R * t), func(i: int, j: int) -> Color: return Color(Color("bcd6ea").lerp(Color("9cc0d8"), clampf(0.15 * i / 2.0 + 0.3 * nz(V(i, j * 0.4, s)), 0, 0.7)), 0.965), MB.STONE)
	for i in 46:      # needles of rime, all leaning away from the ice
		var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)); var p := d * m.r(0.42, 0.92); p.y = 0.10 * (1.0 - p.length()); var L := m.r(0.10, 0.26); m.tube([p, p + d * L * m.r(0.3, 0.8) + V(0, L, 0)], [m.r(0.012, 0.022), 0.001], hoar.lerp(blue, m.r(0, 0.4)), MB.LEATHER, 4, 0.0, Vector3.ZERO, false)

static func obsidian(m: MB, s: int) -> void:
	var o := V(s * 5.0, 2, 1); var glass := Color("17141d")
	crust(m, V(0, 0.01, 0), 0.92, 17, func(t: float) -> float: return 1.0 - 0.95 * smoothstep(0.25, 0.92, t), 0.12, 13, 44)
	for i in 9:
		var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.095 * i; var tone := m.r(0.8, 1.3); var lit := func(q: Vector3, e: float, t: float) -> Color:
			var sheen := smoothstep(0.1, 0.7, nz(q * V(2.2, 1.1, 2.2) + o)); var c := dim(glass, tone).lerp(Color("5a4a78"), 0.42 * sheen).lerp(Color("a59ab8"), 0.55 * e); var warm := (1.0 - smoothstep(0.02, 0.34, q.y)) * (0.65 - 0.05 * i); c = c.lerp(Color("c23a0c"), clampf(warm, 0, 1) * 0.55); c.a = 1.0 - 0.05 * clampf(warm, 0, 1); return c
		gem(m, d * k, d * (k + 0.16 * i) + V(0, [1.9, 1.5, 1.1, 1.35, 0.85, 0.7, 0.8, 0.5, 0.45][i], 0), 0.27 - i * 0.015, lit, 5, 0.62, 5, MB.LEATHER)
	for i in 14: var a := m.r(0, TAU); var q := V(cos(a), 0.05, sin(a)) * m.r(0.6, 1.02); q.y = 0.02; var e := m.r(0, TAU); var w := m.r(0.03, 0.07); gem(m, q, q + V(cos(e) * w * 2.4, w * m.r(0.4, 1.8), sin(e) * w * 2.4), w, func(_q: Vector3, ed: float, _t: float) -> Color: return glass.lerp(Color("8a80a0"), 0.5 * ed), 4, 0.5)

## Six-sided columns as cooling lava splits into: they stand wall to wall, each cracked across into drums.
static func column6(m: MB, x: float, z: float, y0: float, tall: float, R: float, col: Color, loose := false, by: Array = []) -> void:      # by: how high the neighbour stands on each of its sides
	var y := y0; var turn := PI / 6; var last := false; var lean := V(m.r(-1, 1), 0, m.r(-1, 1)) * (0.16 if m.rng.randf() < 0.3 else 0.03)
	while not last:
		var h := m.r(0.30, 0.56); last = y + h > tall - 0.16; if last: h = tall - y
		var c := V(x + m.r(-0.010, 0.010), y, z + m.r(-0.010, 0.010)); var k := R * m.r(0.955, 1.0); var tone := dim(col, m.r(0.88, 1.12)); var ring := []      # height, how wide, how light
		for q in [[0.0, 0.94, 0.45], [0.028, 1.0, 1.0], [h - 0.028, 1.0, 1.04], [h, 0.94, 0.55 if not last else 1.1]]: ring.append(q)
		for i in 6:
			var a := turn + TAU * i / 6; var b := turn + TAU * (i + 1) / 6; var pa := V(cos(a + 0.07), 0, sin(a + 0.07)); var pb := V(cos(b - 0.07), 0, sin(b - 0.07)); var out := (pa + pb).normalized(); var n0 := m.v.size(); var bow := m.r(-0.012, 0.010)
			for q in ring:
				var up := V(0, q[0], 0) + (V(0, 1, 0) * (pa * k).dot(lean) if last and q[0] > 0.1 else Vector3.ZERO); var u2 := V(0, q[0], 0) + (V(0, 1, 0) * (pb * k).dot(lean) if last and q[0] > 0.1 else Vector3.ZERO)
				for e in 3: var p: Array = [pa * k * q[1] + up, (pa + pb) * 0.5 * k * q[1] + out * bow + (up + u2) / 2, pb * k * q[1] + u2]; m.point(c + p[e], out, dim(tone, q[2]), Vector2(0.0 if e == 1 else 0.7, q[0]), MB.ROCK)
				var pc := V(cos(b + 0.07), 0, sin(b + 0.07)); var nn := V(cos(b), 0, sin(b)); var u3 := V(0, q[0], 0) + (V(0, 1, 0) * (pc * k).dot(lean) if last and q[0] > 0.1 else Vector3.ZERO)
				m.point(c + pb * k * q[1] + u2, nn, dim(tone, q[2] * 1.22), Vector2(1, q[0]), MB.ROCK); m.point(c + pc * k * q[1] + u3, nn, dim(tone, q[2] * 1.22), Vector2(1, q[0]), MB.ROCK)
			var hid: bool = by.size() == 6 and y + h < by[i]; var hid2: bool = hid and y + h < by[(i + 1) % 6]
			for j in 3: for e in ([] if hid2 else [3] if hid else [0, 1, 3]): var f := n0 + j * 5 + int(e); m.tri(f, f + 1, f + 5); m.tri(f + 1, f + 6, f + 5)
		if last:      # its head: worn at the rim, a little hollow, where the rain stands
			var n0 := m.v.size(); m.point(c + V(0, h - 0.030, 0), Vector3.UP, dim(tone, 0.92), Vector2.ZERO, MB.ROCK)
			for t: float in [0.55, 0.94]: for i in 13: var a := turn + TAU * (i / 2) / 6 + (0.07 if i % 2 else -0.07); var p: Vector3 = V(cos(a), 0, sin(a)) * k * t; m.point(c + p + V(0, h - 0.022 * (0.94 - t) / 0.39 + p.dot(lean), 0), (Vector3.UP - lean).normalized(), dim(tone, 0.98 if t < 0.9 else 1.2), Vector2(0.0 if t < 0.9 else 1.0, 0), MB.ROCK)
			for i in 12: m.tri(n0, n0 + 1 + i, n0 + 2 + i); m.tri(n0 + 1 + i, n0 + 14 + i, n0 + 2 + i); m.tri(n0 + 2 + i, n0 + 14 + i, n0 + 15 + i)
		if loose:      # it lies on its side, and its foot is seen
			var under := []; for i in 12: var a := turn + TAU * (i / 2) / 6 + (0.07 if i % 2 else -0.07); under.append(c + V(cos(a), 0, sin(a)) * k * 0.94)
			m.face(under, V(0, -1, 0), dim(tone, 0.95), MB.ROCK)
		y += h
static func basalt(m: MB, s: int, col: Color) -> void:
	var R := 0.30; var step := R * sqrt(3.0); var high := {}
	for i in range(-2, 3):
		for j in range(-2, 3):
			if absi(i + j) > 2: continue
			var x := step * (i + j * 0.5); var z := step * j * sqrt(3.0) / 2; var k := Vector2(x, z).length(); var h := 2.25 - 1.05 * k + 0.28 * nz(V(i * 1.7, s * 5.0, j * 1.7)) + m.r(-0.18, 0.18); if k > 0.95: h -= 0.45
			high[Vector2i(i, j)] = maxf(0.16, h)
	for c: Vector2i in high:      # what its six neighbours hide is not built
		var by := []; for d in [Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, -1), Vector2i(1, 0)]: by.append(high.get(c + d, -0.2))
		var low: float = by.min()
		column6(m, step * (c.x + c.y * 0.5), step * c.y * sqrt(3.0) / 2, minf(low, high[c] - 0.1) - (0.0 if low < 0 else 0.12), high[c], R * 1.005, col.lerp(Color("6a6468"), m.r(0, 0.55)), false, by)
	for i in 3:      # drums that fell
		var a := i * 2.2 + s + 0.5; var was := m.at; m.at = was * Transform3D(Basis.from_euler(V(m.r(1.35, 1.6), m.r(0, TAU), m.r(-0.2, 0.2))), V(cos(a) * 1.42, 0.17, sin(a) * 1.42)); column6(m, 0, 0, -0.16, 0.18, R * 0.72, col.lerp(Color("6a6468"), 0.3), true); m.at = was
	for i in 7: var a := m.r(0, TAU); m.stone(V(cos(a), 0, sin(a)) * m.r(1.25, 1.55), V(0.10, 0.07, 0.09) * m.r(0.5, 1.5), dim(col, 1.25), 7)

## A small chimney of lava that spat itself up: lumps and tongues that froze as they ran, and fire in its throat.
static func vent(m: MB, s: int) -> void:
	var prof := [Vector2(0.98, -0.08), Vector2(0.86, 0.03), Vector2(0.72, 0.13), Vector2(0.61, 0.26), Vector2(0.53, 0.39), Vector2(0.47, 0.49), Vector2(0.405, 0.525), Vector2(0.35, 0.48), Vector2(0.325, 0.37), Vector2(0.33, 0.24), Vector2(0.36, 0.14)]; var o := V(s * 9.0, 0, 0); var rows := 30; var cold := Color("373235")
	var on := func(t: float, a: float, off := 0.0) -> Vector3:
		var f := t * (prof.size() - 1); var i := mini(int(f), prof.size() - 2); var q: Vector2 = prof[i].cubic_interpolate(prof[i + 1], prof[maxi(i - 1, 0)], prof[mini(i + 2, prof.size() - 1)], f - i); var u := V(cos(a), 0, sin(a)); var outer := smoothstep(0.66, 0.4, t); var lump := nz(u * 1.9 + V(0, q.y * 4.5, 0) + o) * 0.6 + nz(u * 5.0 + V(0, q.y * 10.0, 0) + o) * 0.4; var rim := nz(u * 1.3 + o) * 0.10 + nz(u * 4.0 + o) * 0.045
		return u * (q.x + lump * lerpf(0.03, 0.085, outer) + off) + V(0, q.y + rim * smoothstep(0.1, 0.5, t) * smoothstep(1.0, 0.8, t) + off * 0.5, 0)
	skin(m, rows, 52, func(i: int, j: int) -> Vector3: return on.call(float(i) / rows, TAU * j / 52), func(i: int, j: int) -> Color:
		var t := float(i) / rows; var a := TAU * j / 52; var u := V(cos(a), 0, sin(a)); var seam := 1.0 - smoothstep(0.02, 0.14, absf(nz(u * 2.6 + V(0, t * 5.0, 0) + o * 3)))
		return heat(maxf(smoothstep(0.62, 0.95, t) * (0.72 + 0.25 * nz(u * 3 + V(0, t * 9, 0))), seam * smoothstep(0.18, 0.6, t) * 0.85), dim(cold, 0.8 + 0.35 * nz(u * 3.0 + V(0, t * 6, 0)) + 0.3 * smoothstep(0.35, 0.6, t))), MB.STONE)
	crust(m, V(0, 0.17, 0), 0.40, 11, func(t: float) -> float: return 1.0 - 0.25 * t, 0.0, 9, 32)
	for i in 9:      # tongues over the rim
		var a := i * 2.4 + m.r(-0.2, 0.2); var end := m.r(0.08, 0.36); var path := []; var th := []; var c := []; var w := m.r(0.07, 0.13); var hot := 0.8 if i % 4 == 0 else 0.0
		for k in 7: var t := k / 6.0; path.append(on.call(lerpf(0.60, end, t), a + 0.22 * sin(t * 4 + i) * t, -0.004)); th.append(Vector2(0.026 + 0.014 * sin(t * 9.0 + i), w * (0.55 + 0.35 * sin(t * 7.0 + i * 2) * t + 0.45 * t)) * (1.0 if k < 6 else 0.35)); c.append(heat(hot * smoothstep(0.35, 1.0, t), dim(cold, m.r(0.95, 1.2))))
		m.tube(path, th, c, MB.STONE, 9, 0.05, V(cos(a), 0.6, sin(a)))
	for i in 16: var a := m.r(0, TAU); var k := m.r(0.05, 0.11); m.stone(V(cos(a), 0, sin(a)) * m.r(0.86, 1.12), V(k, k * 0.65, k * 0.9), dim(cold, m.r(0.8, 1.2)), 7)

## Fire that still eats a burnt trunk: glowing seams up the bark, black lips on both sides, ash about the roots. The trunk (Props.tree: seven rings of 13) is the first thing in m.
static func embers(m: MB) -> void:
	var on := func(a: float, h: float) -> Vector3: a = fposmod(a, 1.0) * 13; h = clampf(h, 0, 5.99); var i := int(h); var j := int(a) % 13; var u := a - int(a); return m.v[i * 14 + j].lerp(m.v[i * 14 + j + 1], u).lerp(m.v[(i + 1) * 14 + j].lerp(m.v[(i + 1) * 14 + j + 1], u), h - i)
	var mid := func(h: float) -> Vector3:
		var q := V(0, 0, 0)
		for i in 13: q += on.call(i / 13.0, h) / 13.0
		return q
	for i in 9:
		var a := i * 0.382 + m.r(-0.04, 0.04); var h := m.r(0.55, 2.2); var n := m.rng.randi_range(9, 17); var path := []; var th := []; var lip := []; var c := []; var w := m.r(0.016, 0.030); var o := m.r(0, 50); var ref := Vector3.ZERO
		for k in n:
			var t := k / float(n - 1); var p: Vector3 = on.call(a, h); var out: Vector3 = p - mid.call(h); out.y = 0; out = out.normalized(); if k == 0: ref = out
			path.append(p + out * 0.006); var thin := sin(PI * lerpf(0.08, 0.98, t)); th.append(Vector2(0.012, w * thin * m.r(0.7, 1.3))); lip.append(Vector2(0.010, w * thin * 2.3 + 0.012)); c.append(heat(thin * (0.72 + 0.35 * nz(V(o, t * 6, 0))))); h += m.r(0.10, 0.22); a += m.r(-0.022, 0.022)
		m.tube(path, lip, Color("0e0b0a"), MB.STONE, 6, 0.12, ref); m.tube(path, th, c, MB.STONE, 6, 0.0, ref)
	skin(m, 6, 34, func(i: int, j: int) -> Vector3: var a := TAU * j / 34; var t := i / 6.0; var u := V(cos(a), 0, sin(a)); var R := 1.0 + 0.22 * nz(u * 1.5); return u * R * t + V(0, 0.15 * (1 - t) * (1 + t) + 0.04 * nz(u * t * 5) * (1 - t) - 0.04 * t, 0), func(i: int, j: int) -> Color: var a := TAU * j / 34; var u := V(cos(a), 0, sin(a)) * i / 6.0; return heat(0.85 * (1.0 - smoothstep(0.03, 0.12, absf(nz(u * 4.2 + V(0, 7, 0))))) * smoothstep(0.75, 0.3, i / 6.0), Color("6f6a68").lerp(Color("37322f"), 0.5 + 0.5 * nz(u * 3.0))), MB.STONE)
