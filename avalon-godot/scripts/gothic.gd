class_name Gothic
extends RefCounted
## The carving of the dark castle (castle.gd puts it in place): windows set deep in cut stone, corner stones, beasts on the ledges, iron on the ridges, chains, cages, briars.
## Everything is metres. t: a frame whose x runs along the wall, y up, z out of it.

const DRESSED: int = 8; const MOULD: int = 9; const HALL: int = 10; const ROSE: int = 11; const EMBER: int = 12      # further stuffs of castle.gdshader
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

## One stone set in a wall: like MB.box, without the back nobody sees. t: its middle, z out of the wall.
static func brick(m: MB, t: Transform3D, size: Vector3, col: Color, b := 0.025) -> void:
	var x := size.x / 2; var y := size.y / 2; var z := size.z / 2; b = minf(b, minf(x, minf(y, size.z)) * 0.7); var c := m.shade(col); var o := Vector2(m.r(0, 40), m.r(0, 40)); var rings := [[x, y, -z], [x, y, z - b], [x - b, y - b, z]]; var g := []
	for q in rings: g.append([V(-q[0], -q[1], q[2]), V(q[0], -q[1], q[2]), V(q[0], q[1], q[2]), V(-q[0], q[1], q[2])])
	var U := func(e: Vector3) -> Vector2: return o + Vector2(e.x + e.z, e.y + e.z * 0.7)
	for j in 2:
		for i in 4: var k := (i + 1) % 4; var q := [g[j][i], g[j][k], g[j + 1][k], g[j + 1][i]]; var out: Vector3 = g[j][i] + g[j][k]; out.z = 0.0 if j == 0 else 0.7 * absf(out.x + out.y); m.face(q.map(func(e): return t * e), t.basis * out, c, DRESSED, q.map(U))
	m.face(g[2].map(func(e): return t * e), t.basis.z, c, DRESSED, g[2].map(U))

## A moulding drawn round a pointed opening. prof: [how far outside the opening, how far out of the wall]. from..to: which part of the way round (0..1).
static func sweep(m: MB, t: Transform3D, w: float, h: float, prof: Array, col: Color, stuff := MOULD, n := 7, from := 0.0, to := 1.0) -> void:
	var lines := []
	for p in prof:
		var o: float = p[0]; var l := Castle.arch(w + o * 2, h + o * 1.12, n); lines.append(l.map(func(q): return q + V(0, 0, p[1])))
	var count: int = lines[0].size(); var a := int(from * (count - 1)); var b := int(ceil(to * (count - 1))); var across := 0.0
	for j in prof.size() - 1:
		var step := Vector2(prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]); var run := 0.0
		for i in range(a, b):
			var p0: Vector3 = lines[j][i]; var p1: Vector3 = lines[j][i + 1]; var q0: Vector3 = lines[j + 1][i]; var q1: Vector3 = lines[j + 1][i + 1]
			var way := (p1 - p0).normalized(); var away := V(-way.y, way.x, 0); var out := away * -step.y + V(0, 0, step.x); var long := p0.distance_to(p1)
			if out.length() > 0.0001: m.face([t * p0, t * p1, t * q1, t * q0], t.basis * out, col, stuff, [Vector2(run, across), Vector2(run + long, across), Vector2(run + long, across + step.length()), Vector2(run, across + step.length())])
			run += long
		across += step.length()

## The cut stones round an opening, one by one: long and short up the sides, wedges in the arch.
static func voussoirs(m: MB, t: Transform3D, w: float, h: float, off: float, wide: float, z: float, col: Color) -> void:
	var up := h - w * 0.88; var rows := maxi(2, roundi(up / 0.42)); var tall := up / rows
	for sg: float in [-1.0, 1.0]:
		for i in rows:
			var k := wide * (1.35 if i % 2 == 0 else 0.85); var deep := z + m.r(-0.02, 0.025)
			brick(m, t * Transform3D(Basis.IDENTITY, V(sg * (w / 2 + off + k / 2), tall * (i + 0.5), deep / 2)), V(k, tall - 0.018, deep), col, 0.022)
		var n := maxi(3, roundi(w * 1.05 / 0.40)); var inner := Castle.arch(w + off * 2, h + off * 1.12, n); var outer := Castle.arch(w + (off + wide) * 2, h + (off + wide) * 1.12, n)
		for i in n:
			var a: Vector3 = inner[i + 1]; var b: Vector3 = inner[i + 2]; var c: Vector3 = outer[i + 2]; var d: Vector3 = outer[i + 1]; var mid := (a + b + c + d) / 4; var deep := z + m.r(-0.015, 0.03); var cc := m.shade(col, 0.14); var q := []
			for e: Vector3 in [a, b, c, d]: var f := mid.lerp(e, 0.955); q.append(V(f.x * sg * -1.0, f.y, 0))
			m.face(q.map(func(e): return t * (e + V(0, 0, deep))), t.basis.z, cc, DRESSED, q.map(func(e): return Vector2(e.x + i * 3.1, e.y)))
			for s in 4: var g: Vector3 = q[s]; var g2: Vector3 = q[(s + 1) % 4]; m.face([t * (g + V(0, 0, deep)), t * (g2 + V(0, 0, deep)), t * g2, t * g], t.basis * ((g + g2) / 2 - V(mid.x * sg * -1.0, mid.y, 0)), cc.darkened(0.15), DRESSED, [Vector2(0, 0), Vector2(0.3, 0), Vector2(0.3, deep), Vector2(0, deep)])

static func pane(m: MB, t: Transform3D, w: float, h: float, z: float, col: Color, stuff := Castle.GLASS) -> void:   # what fills an opening, closed below
	var l := Castle.arch(w, h, 9); var k := m.v.size(); var out := t.basis.z; col.a = m.r(0.02, 0.98); m.point(t * V(0, h * 0.45, z), out, col, Vector2(0, h * 0.45), stuff)
	for q: Vector3 in l: m.point(t * (q + V(0, 0, z)), out, col, Vector2(q.x, q.y), stuff)
	for i in l.size() - 1: m.tri(k, k + 1 + i, k + 2 + i)
	m.tri(k, k + l.size(), k + 1)

static func bar(m: MB, t: Transform3D, l: Array, r: float, z: float, col: Color, stuff := Castle.CARVED) -> void:   # a rib of tracery: sharp in front
	m.tube(l.map(func(q): return t * (q + V(0, 0, z))), l.map(func(_q): return Vector2(r, r * 1.5)), col, stuff, 6, 0.0, Vector3.ZERO, false)

static func foil(m: MB, t: Transform3D, p: Vector3, r: float, thick: float, col: Color, leaves := 4) -> void:   # a ring with leaves cut into it
	var ring := range(17).map(func(i): return p + V(cos(TAU * i / 16.0), sin(TAU * i / 16.0), 0) * r); bar(m, t, ring, thick, 0.0, col)
	var inner := []
	for i in leaves * 6 + 1: var a := TAU * i / (leaves * 6.0) + PI / 4; var k := r * (0.52 + 0.36 * absf(sin((a - PI / 4) * leaves / 2.0))); inner.append(p + V(cos(a), sin(a), 0) * k)
	bar(m, t, inner, thick * 0.62, 0.0, col)

## A window. w, h: the light itself. rich: 0 a slit with a frame, 1 with cut stones and a hood, 2 with tracery.
static func window(m: MB, t: Transform3D, w: float, h: float, lit: Color, col := Castle.TRIM, rich := 1) -> void:
	var deep := clampf(w * 0.34, 0.12, 0.46); var splay := 0.05 + w * 0.17; var iron := Castle.BLACK; pane(m, t, w, h, 0.03, lit)
	sweep(m, t, w, h, [[0, 0.02], [0, deep * 0.42], [splay * 0.30, deep * 0.42], [splay * 0.38, deep * 0.62], [splay * 0.62, deep * 0.62], [splay, deep], [splay + 0.05, deep], [splay + 0.05, 0.0]], col, MOULD, 7 if w > 0.5 else 5)
	if rich > 0:
		voussoirs(m, t, w, h, splay + 0.05, clampf(w * 0.24, 0.16, 0.34), deep * 0.72, col.darkened(0.10))
		var o := splay + 0.05 + clampf(w * 0.24, 0.16, 0.34); var k := clampf(w * 0.10, 0.07, 0.14); sweep(m, t, w, h, [[o - 0.02, deep * 0.6], [o, deep + k], [o + k * 0.6, deep + k * 1.4], [o + k * 1.3, deep + k * 0.9], [o + k * 1.3, 0.0]], col.lightened(0.05), MOULD, 7, 0.06, 0.94)
		for sg: float in [-1.0, 1.0]:      # skulls carry the hood, plain knobs where it is small
			var q := t * V(sg * (w / 2 + o + k * 0.6), (h - w * 0.88) * 0.94, deep * 0.9)
			if w > 0.85: head(m, q, k * 1.5, t.basis, col)
			else: m.ball(q, Vector3.ONE * k * 1.3, col, Castle.CARVED, 6, 4)
	var W := w / 2 + splay + 0.12      # the sill slopes, with teeth under it
	m.face([t * V(-W, 0.02, 0.02), t * V(W, 0.02, 0.02), t * V(W + 0.06, -0.10 - deep * 0.2, deep + 0.16), t * V(-W - 0.06, -0.10 - deep * 0.2, deep + 0.16)], t.basis * V(0, 1, 0.5), col, DRESSED, [Vector2(-W, 0), Vector2(W, 0), Vector2(W, 0.4), Vector2(-W, 0.4)])
	m.box(t * Transform3D(Basis.IDENTITY, V(0, -0.20 - deep * 0.2, (deep + 0.16) / 2)), V(W * 2 + 0.12, 0.20, deep + 0.16), col, DRESSED, 0.03)
	if rich > 0: for i in maxi(2, int(W * 2 / 0.34)): var x := lerpf(-W + 0.1, W - 0.1, float(i) / (maxi(2, int(W * 2 / 0.34)) - 1)); brick(m, t * Transform3D(Basis.IDENTITY, V(x, -0.40 - deep * 0.2, deep * 0.36)), V(0.13, 0.22, deep * 0.72), col.darkened(0.15), 0.03)
	var bars := int(h / 0.62)
	for i in bars: var y := (i + 1) * h * 0.86 / (bars + 1); if y < h - w * 0.75: m.board(t * V(-w / 2, y, 0.07), t * V(w / 2, y, 0.07), 0.035, 0.035, iron, t.basis.z, Castle.IRON, 0.006)
	if rich < 2:
		if w > 0.45: for sg: float in [-1.0, 1.0]: bar(m, t, [V(sg * w * 0.5, h - w * 0.86, 0), V(sg * w * 0.26, h - w * 0.66, 0), V(sg * w * 0.33, h - w * 0.42, 0), V(0, h - w * 0.20, 0)], w * 0.050, 0.10, col)      # cusps
		return
	var th := w * 0.042; var up := h - w * 0.88; var lights := 3 if w > 2.2 else 2; var lw := w / lights; var top := up + lw * 0.45      # posts, an arch over each light, foils above them
	for i in range(1, lights): m.board(t * V(-w / 2 + lw * i, 0, 0.12), t * V(-w / 2 + lw * i, top, 0.12), th * 2.0, th * 3.0, col, t.basis.z, MOULD, th * 0.7)
	for i in lights:
		var c := V(-w / 2 + lw * (i + 0.5), 0, 0); var l := Castle.arch(lw, top, 6).slice(1, -1).map(func(q): return q + c); bar(m, t, l, th, 0.12, col)
		for sg: float in [-1.0, 1.0]: bar(m, t, [c + V(sg * lw * 0.5, top - lw * 0.86, 0), c + V(sg * lw * 0.22, top - lw * 0.62, 0), c + V(sg * lw * 0.30, top - lw * 0.38, 0), c + V(0, top - lw * 0.16, 0)], th * 0.6, 0.12, col)
	var place := t * Transform3D(Basis.IDENTITY, V(0, 0, 0.12))
	if lights == 2: foil(m, place, V(0, h - w * 0.40, 0), w * 0.20, th, col)
	else: foil(m, place, V(0, h - w * 0.30, 0), w * 0.15, th, col, 5); for sg: float in [-1.0, 1.0]: foil(m, place, V(sg * w * 0.19, h - w * 0.54, 0), w * 0.115, th * 0.8, col, 3)

static func head(m: MB, p: Vector3, r: float, b: Basis, col: Color) -> void:   # a skull of stone with horns
	var D := Color("0a0a0c"); var C := Castle.CARVED; m.ball(p + b * V(0, r * 0.25, 0), V(r * 0.78, r * 0.80, r * 0.88), col, C, 9, 6, b); m.box(Transform3D(b, p + b * V(0, -r * 0.42, r * 0.34)), V(r * 0.86, r * 0.62, r * 0.80), col, C, r * 0.18); m.box(Transform3D(b * Basis(Vector3.RIGHT, 0.25), p + b * V(0, -r * 0.98, r * 0.26)), V(r * 0.70, r * 0.30, r * 0.76), col, C, r * 0.10)
	m.ball(p + b * V(0, -r * 0.16, r * 0.80), V(r * 0.11, r * 0.20, r * 0.10), D, Castle.IRON, 5, 4, b); for i in 5: m.box(Transform3D(b, p + b * V((i - 2) * r * 0.15, -r * 0.76, r * 0.70)), V(r * 0.11, r * 0.24, r * 0.08), col.lightened(0.2), C, 0.004)
	for sg: float in [-1.0, 1.0]: m.ball(p + b * V(sg * r * 0.34, r * 0.12, r * 0.70), V(r * 0.23, r * 0.20, r * 0.18), D, Castle.IRON, 7, 5, b * Basis(Vector3.BACK, sg * 0.35)); m.tube([p + b * V(sg * r * 0.55, r * 0.60, 0), p + b * V(sg * r * 1.20, r * 0.95, 0), p + b * V(sg * r * 1.40, r * 1.75, r * 0.15)], [r * 0.24, r * 0.17, r * 0.02], col, C, 6)

## A leaf of stone that curls up from an edge. o: away from the edge, side: across the leaf, k: how long.
static func crocket(m: MB, p: Vector3, o: Vector3, side: Vector3, k: float, col := Castle.TRIM) -> void:
	var up := (Vector3.UP - o * o.y).normalized() if absf(o.y) < 0.95 else side.cross(o)
	m.tube([p - o * k * 0.15, p + o * k * 0.35, p + o * k * 0.70 + up * k * 0.22, p + o * k * 0.78 + up * k * 0.55, p + o * k * 0.52 + up * k * 0.66], [Vector2(k * 0.12, k * 0.12), Vector2(k * 0.10, k * 0.10), Vector2(k * 0.20, k * 0.09), Vector2(k * 0.15, k * 0.07), k * 0.02], col, Castle.CARVED, 6, 0.0, side)
	for sg: float in [-1.0, 1.0]: m.tube([p + o * k * 0.30, p + o * k * 0.50 + side * sg * k * 0.22 + up * k * 0.12, p + o * k * 0.52 + side * sg * k * 0.36 + up * k * 0.36], [k * 0.07, k * 0.09, k * 0.01], col, Castle.CARVED, 5)

## A slit for bowmen, in the shape of a cross, black inside.
static func slit(m: MB, t: Transform3D, h: float, col := Castle.TRIM) -> void:
	for q in [[0.0, h / 2, 0.11, h], [0.0, h * 0.60, 0.46, 0.11]]: m.face([t * V(q[0] - q[2] / 2, q[1] - q[3] / 2, 0.075), t * V(q[0] + q[2] / 2, q[1] - q[3] / 2, 0.075), t * V(q[0] + q[2] / 2, q[1] + q[3] / 2, 0.075), t * V(q[0] - q[2] / 2, q[1] + q[3] / 2, 0.075)], t.basis.z, Color("08080b"), Castle.IRON)
	for sg: float in [-1.0, 1.0]:
		for i in 4: var y := h * (0.12 + 0.25 * i); if i != 2: m.box(t * Transform3D(Basis.IDENTITY, V(sg * (0.21 if i % 2 else 0.26), y, 0.05)), V(0.28 if i % 2 else 0.38, h * 0.235, 0.12), col, DRESSED, 0.02)
	for y: float in [-0.10, h + 0.10]: m.box(t * Transform3D(Basis.IDENTITY, V(0, y, 0.06)), V(0.86, 0.19, 0.15), col, DRESSED, 0.025)

## Corner stones of a block that stands on p (the same p and size as Castle.block), long and short by turns. Only the corners that are seen: front ones, or all four.
static func quoins(m: MB, p: Vector3, size: Vector3, col := Castle.TRIM, all := false, k := 1.0) -> void:
	var n := int(size.y / (0.46 * k)); var tall := size.y / n
	for sx: float in [-1.0, 1.0]:
		for sz: float in ([-1.0, 1.0] if all else [1.0]):
			for i in n:
				var a := (0.78 if i % 2 == 0 else 0.44) * k; var b := (0.44 if i % 2 == 0 else 0.78) * k; var o := m.r(0.035, 0.075)
				m.box(Transform3D(Basis.IDENTITY, p + V(sx * (size.x / 2 - a / 2 + o), tall * (i + 0.5), sz * (size.z / 2 - b / 2 + o))), V(a, tall - 0.022, b), col.darkened(m.r(0.0, 0.22)), DRESSED, 0.03)

## Stones that stand a hand out of a flat wall. t: the foot of its middle. keep: places [x, y, half width, half height] to leave free.
static func proud(m: MB, t: Transform3D, wide: float, tall: float, many: int, col: Color, keep := []) -> void:
	for i in many:
		var row := m.rng.randi() % maxi(1, int(tall / 0.46)); var w := m.r(0.45, 1.05); var x := m.r(-wide / 2 + w / 2, wide / 2 - w / 2); var y := (row + 0.5) * 0.46
		if keep.any(func(q): return absf(x - q[0]) < q[2] + w / 2 and absf(y - q[1]) < q[3] + 0.23): continue
		var o := m.r(0.05, 0.13); brick(m, t * Transform3D(Basis(Vector3.BACK, m.r(-0.012, 0.012)), V(x, y, o / 2)), V(w, 0.435, o), col.darkened(m.r(-0.10, 0.25)), 0.028)
static func proud_round(m: MB, p: Vector3, R: float, y0: float, y1: float, many: int, col: Color, face := PI / 2, open := 1.7) -> void:
	for i in many:
		var y := (ceilf(y0 / 0.46) + m.rng.randi() % maxi(1, int((y1 - y0) / 0.46)) + 0.5) * 0.46; var a := face + m.r(-open, open); var o := V(cos(a), 0, sin(a))
		brick(m, Transform3D(Basis(Vector3.UP, PI / 2 - a), p + o * R + V(0, y, 0)), V(m.r(0.42, 0.8), 0.435, m.r(0.12, 0.26)), col.darkened(m.r(-0.10, 0.25)), 0.028)

## A beast crouching on a ledge: it leans out over the court, wings half open. It looks along +z of yaw.
static func gargoyle(m: MB, p: Vector3, yaw: float, k: float, col := Castle.TRIM) -> void:
	var was := m.at; m.at = m.at * Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * k), p); var c := col.darkened(0.18); var C := Castle.CARVED
	m.tube([V(0, 0.26, -0.55), V(0, 0.46, -0.35), V(0, 0.66, 0.0), V(0, 0.80, 0.32), V(0, 0.90, 0.58), V(0, 0.93, 0.80)], [0.12, 0.27, 0.30, 0.25, 0.16, 0.13], c, C, 10)      # back, chest, neck
	m.ball(V(0, 0.98, 0.92), V(0.17, 0.16, 0.20), c, C, 10, 7); m.tube([V(0, 1.00, 0.98), V(0, 0.97, 1.18), V(0, 0.93, 1.36)], [Vector2(0.14, 0.09), Vector2(0.10, 0.065), Vector2(0.055, 0.045)], c, C, 8); m.tube([V(0, 0.88, 0.96), V(0, 0.80, 1.14), V(0, 0.77, 1.28)], [Vector2(0.11, 0.05), Vector2(0.075, 0.04), Vector2(0.03, 0.025)], c, C, 8)
	m.ball(V(0, 0.885, 1.12), V(0.06, 0.045, 0.14), Castle.BLACK, Castle.IRON, 7, 5)
	for sg: float in [-1.0, 1.0]:
		m.tube([V(sg * 0.10, 1.10, 0.86), V(sg * 0.20, 1.26, 0.74), V(sg * 0.22, 1.40, 0.56), V(sg * 0.16, 1.50, 0.44)], [0.055, 0.045, 0.03, 0.005], c, C, 6); m.tube([V(sg * 0.14, 1.00, 0.84), V(sg * 0.32, 1.06, 0.74)], [0.055, 0.008], c, C, 5); m.ball(V(sg * 0.085, 1.045, 1.05), V(0.028, 0.022, 0.028), Castle.FIRE, EMBER, 6, 4)
		for i in 3: m.tube([V(sg * (0.055 + 0.01 * i), 0.93, 1.14 + i * 0.07), V(sg * (0.055 + 0.01 * i), 0.865, 1.15 + i * 0.07)], [0.014, 0.002], TRIM_(col), C, 4)
		m.tube([V(sg * 0.20, 0.46, -0.30), V(sg * 0.36, 0.52, 0.02), V(sg * 0.32, 0.22, -0.12), V(sg * 0.30, 0.06, 0.06)], [0.17, 0.14, 0.085, 0.07], c, C, 8); m.tube([V(sg * 0.20, 0.74, 0.26), V(sg * 0.32, 0.44, 0.30), V(sg * 0.24, 0.10, 0.44)], [0.12, 0.085, 0.06], c, C, 8)
		for q in [V(sg * 0.30, 0.04, 0.10), V(sg * 0.24, 0.06, 0.48)]: for i in 3: m.tube([q + V((i - 1) * 0.06, 0.02, 0), q + V((i - 1) * 0.085, 0.01, 0.10), q + V((i - 1) * 0.09, -0.08, 0.14)], [0.035, 0.028, 0.004], c, C, 5)
		var root := V(sg * 0.18, 0.84, 0.02); var elbow := V(sg * 0.52, 1.42, -0.20); var tips := [V(sg * 1.05, 1.52, -0.42), V(sg * 0.98, 0.98, -0.60), V(sg * 0.70, 0.60, -0.66), V(sg * 0.26, 0.40, -0.52)]; m.tube([root, elbow, tips[0]], [0.075, 0.05, 0.01], c, C, 6)
		for i in range(1, 4): m.tube([elbow, elbow.lerp(tips[i], 0.5) + V(0, 0.06, -0.04), tips[i]], [0.035, 0.025, 0.006], c, C, 5)
		for i in 3:
			var a: Vector3 = tips[i]; var b: Vector3 = tips[i + 1]; m.sheet(func(u: float, w: float): var rim := a.lerp(b, u) + (elbow - (a + b) / 2) * 0.24 * sin(PI * u); return elbow.lerp(rim, w), 6, 4, c.darkened(0.2), C, Vector2(0.6, 0.6), Vector3.BACK)
	m.tube([V(0, 0.28, -0.52), V(0.10, 0.14, -0.78), V(0.34, 0.08, -0.80), V(0.48, 0.16, -0.62)], [0.09, 0.06, 0.04, 0.01], c, C, 6); m.at = was
static func TRIM_(c: Color) -> Color: return c.lightened(0.25)

## Iron along a ridge: a rail, and thorns of iron, every second one tall.
static func crest(m: MB, a: Vector3, b: Vector3, tall := 0.8, step := 0.42) -> void:
	var d := b - a; var L := d.length(); d /= L; var n := maxi(2, int(L / step)); m.board(a + V(0, 0.10, 0), b + V(0, 0.10, 0), 0.07, 0.10, Castle.BLACK, Vector3.UP, Castle.IRON, 0.01); m.board(a + V(0, tall * 0.42, 0), b + V(0, tall * 0.42, 0), 0.04, 0.05, Castle.BLACK, Vector3.UP, Castle.IRON, 0.008)
	for i in n + 1:
		var p := a + d * L * i / n; var h := tall * (1.0 if i % 2 == 0 else 0.68); m.tube([p, p + V(0, h * 0.62, 0), p + V(0, h * 0.72, 0), p + V(0, h, 0)], [0.024, 0.022, 0.05, 0.003], Castle.BLACK, Castle.IRON, 5)
		if i % 2 == 0: for sg: float in [-1.0, 1.0]: m.tube([p + V(0, h * 0.50, 0), p + d * sg * 0.12 + V(0, h * 0.60, 0), p + d * sg * 0.15 + V(0, h * 0.76, 0)], [0.018, 0.018, 0.003], Castle.BLACK, Castle.IRON, 4)

static func chain(m: MB, a: Vector3, b: Vector3, sag: float, link := 0.26, thick := 0.028) -> void:
	var n := maxi(3, int(a.distance_to(b) * (1.0 + sag * 0.12) / (link * 0.74))); var at := func(i: float) -> Vector3: var u := i / n; return a.lerp(b, u) - V(0, sin(PI * u) * sag, 0)
	for i in n:
		var p: Vector3 = at.call(float(i)); var q: Vector3 = at.call(i + 1.0); var y := (q - p).normalized(); var x := y.cross(Vector3.BACK if absf(y.z) < 0.9 else Vector3.RIGHT).normalized(); var z := x.cross(y)
		if i % 2: var w := x; x = z; z = -w
		var mid := (p + q) / 2; var l := []
		for s in 9: var e := TAU * s / 8.0; l.append(mid + x * cos(e) * link * 0.30 + y * sin(e) * link * 0.52)
		m.tube(l, l.map(func(_e): return thick), Castle.BLACK, Castle.IRON, 5, 0.0, z, false)

## A cage on a chain, hung from an arm in the wall. p: where the arm leaves the wall, out: which way.
static func cage(m: MB, p: Vector3, out: Vector3, drop: float) -> void:
	var I := Castle.IRON; var B := Castle.BLACK; var e := p + out * 1.5; m.board(p, e + out * 0.15, 0.12, 0.12, B, Vector3.UP, I, 0.015); m.tube([p - V(0, 1.1, 0), p + out * 0.55 - V(0, 0.75, 0), p + out * 1.15 - V(0, 0.05, 0)], [0.05, 0.05, 0.04], B, I, 6)
	chain(m, e, e - V(0, drop, 0), 0.0, 0.22, 0.022); var c := e - V(0, drop + 1.55, 0); var R := 0.42
	for y: float in [0.0, 0.55, 1.05]: Castle._ring(m, Transform3D(Basis(Vector3.RIGHT, PI / 2), c + V(0, y, 0)), R, 0.028, B, I, 14)
	for i in 8: var a := TAU * i / 8; var o := V(cos(a), 0, sin(a)); m.tube([c + V(0, -0.14, 0), c + o * R * 0.7 - V(0, 0.10, 0), c + o * R, c + o * R + V(0, 1.05, 0), c + o * R * 0.6 + V(0, 1.38, 0), c + V(0, 1.55, 0)], [0.018, 0.018, 0.018, 0.018, 0.018, 0.018], B, I, 5)
	m.ball(c + V(0, 1.57, 0), Vector3.ONE * 0.07, B, I, 7, 5); m.tube([c - V(0, 0.12, 0), c - V(0, 0.50, 0)], [0.05, 0.004], B, I, 5)

## A briar without leaves that climbs a wall. t: the foot of the wall there.
static func briar(m: MB, t: Transform3D, tall: float, wide: float, many := 4) -> void:
	var C := Color("1a1519"); var W := Castle.CARVED
	for s in many:
		var x := m.r(-0.35, 0.35) * wide; var l := []; var way := m.r(-1, 1); var H := tall * m.r(0.55, 1.0); var n := 14
		for i in n + 1: var u := float(i) / n; x += (sin(u * 9.0 + s * 2.1) * 0.5 + way * 0.6 + m.r(-0.3, 0.3)) * wide / n; l.append(V(x, u * H - 0.1, 0.10 + 0.10 * absf(sin(u * 13.0 + s)) + 0.35 * (1.0 - u) * (1.0 - u)))
		var r0 := m.r(0.07, 0.12); m.tube(l.map(func(q): return t * q), range(n + 1).map(func(i): return r0 * (1.0 - 0.9 * i / float(n)) + 0.006), C, W, 6, 0.12)
		for i in range(1, n):
			var q: Vector3 = l[i]; for j in 3: var a := m.r(0, PI); var d := V(cos(a), sin(a) * 0.4, m.r(0.2, 0.9)).normalized(); var o := q.lerp(l[i + 1], j / 3.0); m.tube([t * o, t * (o + d * m.r(0.12, 0.22))], [0.022, 0.001], C.lightened(0.08), W, 4)
			if i % 3 != 1: continue
			var b := []; var dir := -1.0 if m.rng.randf() < 0.5 else 1.0
			for j in 6: b.append(q + V(dir * j * 0.16 + 0.05 * sin(j * 2.0), j * 0.13 * m.r(0.5, 1.2), 0.03 * sin(j * 1.7)))
			m.tube(b.map(func(e): return t * e), range(6).map(func(j): return r0 * 0.4 * (1.0 - j / 5.5)), C, W, 5)

## Blind arches in a row, cut into a wall below its battlements. a, b: ends of the row at the foot of the arches, on the face of the wall.
static func arcade(m: MB, a: Vector3, b: Vector3, w: float, h: float, out: Vector3, col := Castle.TRIM) -> void:
	var L := a.distance_to(b); var n := maxi(1, int(L / (w * 1.28))); var d := (b - a) / n; var x := out.cross(Vector3.UP) * -1.0
	for i in n:
		var t := Transform3D(Basis(x, Vector3.UP, out), a + d * (i + 0.5)); pane(m, t, w, h, 0.02, Color("0d0d12"), Castle.CARVED); sweep(m, t, w, h, [[0, 0.02], [0, 0.11], [w * 0.06, 0.16], [w * 0.13, 0.16], [w * 0.13, 0.0]], col, MOULD, 5); m.box(t * Transform3D(Basis.IDENTITY, V(-w * 0.64, -0.10, 0.12)), V(w * 0.26, 0.22, 0.24), col, DRESSED, 0.03)
	m.board(a - V(0, 0.02, 0) + out * 0.08, b - V(0, 0.02, 0) + out * 0.08, 0.20, 0.10, col, Vector3.UP, MOULD, 0.02)

## What holds a statue on a wall and what covers it.
static func niche(m: MB, p: Vector3, tall: float, r: float, col := Castle.TRIM) -> void:
	Castle.turned(m, p, [[0.02, -r * 1.9], [r * 0.35, -r * 1.35], [r * 0.45, -r * 0.8], [r * 0.95, -r * 0.35], [r * 1.12, -r * 0.28], [r * 1.12, 0], [0, 0]], col, Castle.CARVED, 8, true, PI / 8); head(m, p + V(0, -r * 0.85, r * 0.55), r * 0.30, Basis.IDENTITY, col)
	Castle.turned(m, p, [[0, tall], [r * 0.95, tall], [r * 1.1, tall + r * 0.12], [r * 1.1, tall + r * 0.5], [r * 0.62, tall + r * 0.75], [0.02, tall + r * 2.6]], col, Castle.CARVED, 8, true, PI / 8)
	for i in 8: var a := TAU * i / 8 + PI / 8; m.tube([p + V(cos(a) * r, tall + r * 0.4, sin(a) * r), p + V(cos(a) * r * 1.02, tall + r * 1.25, sin(a) * r * 1.02)], [r * 0.10, 0.004], col, Castle.CARVED, 5)

static func _plate(m: MB, p: Vector3, r: float) -> void:   # iron that holds a chain in the wall
	m.box(Transform3D(Basis(Vector3.BACK, PI / 4), p), V(r * 1.5, r * 1.5, 0.10), Castle.BLACK, Castle.IRON, 0.03); m.box(Transform3D(Basis.IDENTITY, p + V(0, 0, 0.02)), V(r * 1.3, r * 1.3, 0.12), Castle.BLACK.lightened(0.05), Castle.IRON, 0.03); Castle._ring(m, Transform3D(Basis(Vector3.UP, PI / 2), p + V(0, -r * 0.2, 0.14)), r * 0.42, 0.045, Castle.BLACK, Castle.IRON, 12)
