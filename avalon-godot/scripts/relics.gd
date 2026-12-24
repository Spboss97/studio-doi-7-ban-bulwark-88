class_name Relics
extends RefCounted
## What time has worn: hewn blocks with chipped edges, fluted drums, ivy, embroidered cloth that has torn. Props and Props2 build their ruins from these.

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
		for j in sides + 1: var e := j % sides; m.point(g[i][e], nn[i * sides + e] * turn, col.call(i, e), Vector2(o + mids[i].y, o + float(j) / sides), stuff)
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
