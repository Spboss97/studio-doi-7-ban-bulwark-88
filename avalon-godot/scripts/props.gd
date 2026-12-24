class_name Props
extends RefCounted
## Every made thing and every tree of the camp, built from boards, tubes, stones and cloth. Each stands on its own foot at (0,0,0).

const OAK := Color("8a6844"); const OLD := Color("75614a"); const DARKW := Color("54412f"); const GREY := Color("7f7d78"); const DARKS := Color("5c5b5c")
const CANVAS := Color("cdb88e"); const CANVAS2 := Color("93765a"); const IRON := Color("55585e"); const ROPE := Color("b09a6c"); const RED := Color("9c3a2c")
static var BARKC := Color("6b5746"); static var PAL := [Color("4a3a22"), Color("a07a3a"), Color("8f4a2c"), Color("66703a")]   # leaves: dark side, light side, warm turn, green turn
static func glow(c: Color, k: float) -> Color: c.a = 1.0 - k; return c
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

# ---------------------------------------------------------------- trees
static func _limb(m: MB, l: MB, p: Vector3, d: Vector3, rad: float, len_: float, deep: int, kind: String) -> void:
	var path := [p]; var rr := [rad]; var q := p; var segs := 5 if deep > 1 else 4
	for i in range(1, segs + 1):
		d = (d + Vector3(m.r(-0.3, 0.3), m.r(-0.12, 0.26) - (0.10 if kind == "willow" and deep < 2 else 0.0), m.r(-0.3, 0.3))).normalized(); q += d * len_ / segs; path.append(q); rr.append(rad * lerpf(1.0, 0.5 if deep > 0 else 0.15, float(i) / segs))
	m.tube(path, rr, BARKC, MB.BARK, [4, 5, 7, 9][mini(deep, 3)], 0.10)
	if kind == "willow" and deep <= 1:
		for i in range(1, path.size()):
			for k in 2: _strand(l, path[i] + Vector3(m.r(-0.2, 0.2), 0, m.r(-0.2, 0.2)), m.r(0.9, 2.3))
	if kind == "crown" and deep == 0: _clump(l, q, m.r(0.6, 0.95), 210)
	if kind == "snag" and deep == 0 and m.rng.randf() < 0.22: _strand(l, path[2], m.r(0.4, 0.9))
	if deep == 0: return
	var kids := m.rng.randi_range(2, 3) + (1 if deep > 1 else 0)
	for i in kids:
		var t := m.r(0.45, 1.0) if i else 1.0; var j := clampi(int(round(t * segs)), 1, segs); var a := m.r(0, TAU); var nd := (d + Vector3(cos(a), m.r(-0.1, 0.5), sin(a)) * m.r(0.7, 1.15)).normalized()
		_limb(m, l, path[j], nd, rr[j] * 0.78, len_ * m.r(0.58, 0.8), deep - 1, kind)

static func _strand(l: MB, p: Vector3, tall: float) -> void:   # a hanging twig with narrow leaves
	var q := p; var k := int(tall / 0.12); var drift := Vector3(l.r(-0.25, 0.25), 0, l.r(-0.25, 0.25)); var hue := l.r(0, 1)
	for i in k:
		var t := float(i) / k; q += Vector3(0, -0.12, 0) + drift * 0.07 * (1 - t); var s := 1.0 if i % 2 else -1.0; var col := Color("3f5033").lerp(Color("7d8b50"), clampf(t * 0.8 + hue * 0.35, 0, 1))
		l.leaf(q, Vector3(s * l.r(0.04, 0.10), -0.15, l.r(-0.08, 0.08)), Vector3(0.031, 0, 0.031 * s), l.shade(col), 0.25 + 0.75 * t, (Vector3(p.x, 0, p.z).normalized() * 0.7 + Vector3(0, 0.7, 0)).normalized())

static func _clump(l: MB, p: Vector3, s: float, k: int) -> void:   # a cushion of leaves; their light follows the cushion, so it reads as one soft mass
	var warm := l.r(0, 1)
	for i in k:
		var d := Vector3(l.r(-1, 1), l.r(-0.7, 1), l.r(-1, 1)).normalized(); var q := p + d * Vector3(s, s * 0.66, s) * l.r(0.55, 1.05); var t := clampf(d.y * 0.5 + 0.5, 0, 1); var a := Vector3(l.r(-1, 1), l.r(-0.5, 0.4), l.r(-1, 1)).normalized() * l.r(0.12, 0.19)
		var col: Color = PAL[0].lerp(PAL[1], t).lerp(PAL[2], warm * 0.5).lerp(PAL[3], 0.35 * (1 - warm)); l.leaf(q, a, a.cross(d).normalized() * 0.042, l.shade(col, 0.18), 0.35, (d + Vector3.UP * 0.35).normalized())

static func tree(kind: String, s: int) -> Array:
	var m := MB.new(s); var l := MB.new(s + 7); var tall := 2.7 if kind != "snag" else 3.4; var lean := Vector3(m.r(-0.3, 0.3), 0, m.r(-0.2, 0.2)); var rad := 0.40 if kind == "willow" else 0.30 if kind == "crown" else 0.27
	var path := []; var rr := []
	for i in 7: var t := i / 6.0; path.append(Vector3(sin(t * 3.0 + s) * 0.13, -0.25 + t * (tall + 0.25), cos(t * 2.4 + s) * 0.10) + lean * t * t); rr.append(rad * (1.0 + 0.95 * pow(1 - t, 5)) * lerpf(1.0, 0.62, t))
	m.tube(path, rr, BARKC, MB.BARK, 13, 0.09)
	for i in 7:   # roots that grip the ground
		var a := TAU * i / 7 + m.r(-0.3, 0.3); var d := Vector3(cos(a), 0, sin(a)); var far := rad * m.r(2.6, 4.2); var bend := d.cross(Vector3.UP) * m.r(-0.3, 0.3)
		m.tube([d * rad * 0.7 + Vector3(0, 0.55, 0), d * rad * 1.35 + Vector3(0, 0.22, 0), d * far * 0.66 + bend * 0.5 + Vector3(0, 0.05, 0), d * far + bend + Vector3(0, -0.12, 0)], [rad * 0.42, rad * 0.36, rad * 0.22, 0.03], BARKC, MB.BARK, 7, 0.08)
	var top: Vector3 = path[6]; var k := 5 if kind == "willow" else 4
	for i in k: var a := TAU * i / k + m.r(-0.4, 0.4); _limb(m, l, path[6 if i < 3 else 5], Vector3(cos(a), m.r(0.45, 0.95), sin(a)).normalized(), rad * 0.55, m.r(1.1, 1.6), 2, kind)
	if kind == "snag": _limb(m, l, top, Vector3.UP, rad * 0.6, 1.5, 2, kind)
	if kind == "crown": _clump(l, top + Vector3(0, 1.3, 0), 1.0, 330)
	return [m, l]

static func _shelf(m: MB, p: Vector3, out: Vector3, w: float) -> void:   # a bracket fungus
	var o := Vector3(out.x, 0, out.z).normalized(); var sd := o.cross(Vector3.UP); var col := Color("b98a52"); var k := m.v.size(); m.point(p + Vector3(0, w * 0.22, 0), (Vector3.UP + o * 0.3).normalized(), col.darkened(0.35), Vector2.ZERO, MB.LEATHER)
	for i in 8: var a := PI * i / 7; m.point(p + sd * cos(a) * w + o * sin(a) * w * 0.8, (Vector3.UP + o * 0.4).normalized(), Color("dcc79a"), Vector2(i, 1), MB.LEATHER)
	for i in 7: m.tri(k, k + 1 + i, k + 2 + i)
	var d := m.v.size(); m.point(p - Vector3(0, w * 0.12, 0), Vector3.DOWN, col, Vector2.ZERO, MB.LEATHER)
	for i in 8: var a := PI * i / 7; m.point(p + sd * cos(a) * w + o * sin(a) * w * 0.8, (Vector3.DOWN + o * 0.8).normalized(), Color("c9b184"), Vector2(i, 1), MB.LEATHER)
	for i in 7: m.tri(d, d + 1 + i, d + 2 + i)

static func stump(s: int) -> MB:   # sawn off, snapped off with splinters, or hollow with age
	var m := MB.new(s); var how := s % 3; var tall: float = [0.42, 0.50, 0.38][how]; var rad: float = [0.33, 0.30, 0.36][how]; var pale := Color("a98a5f") if how != 2 else Color("7d6446")
	m.tube([Vector3(0, -0.15, 0), Vector3(0, 0.03, 0), Vector3(0, 0.12, 0), Vector3(0.01, 0.26, 0), Vector3(0.02, tall, 0)], [rad * 1.62, rad * 1.34, rad * 1.14, rad * 1.03, rad], BARKC, MB.BARK, 18, 0.07, Vector3.RIGHT, false)
	m.tube([Vector3(0.02, tall - 0.01, 0), Vector3(0.02, tall + 0.012, 0)], [rad * 0.99, rad * 0.93], BARKC.darkened(0.25), MB.BARK, 18, 0.04, Vector3.RIGHT, false)
	if how == 2: m.tube([Vector3(0.02, tall + 0.005, 0), Vector3(0.02, tall - 0.10, 0), Vector3(0.02, tall - 0.26, 0)], [rad * 0.94, rad * 0.62, rad * 0.5], [pale, pale.darkened(0.55), Color("1d150f")], MB.WOOD, 16, 0.10, Vector3.RIGHT, false); m.rings(Vector3(0.02, tall - 0.25, 0), Vector3.UP, rad * 0.5, Color("1d150f"))
	else: m.rings(Vector3(0.02, tall + 0.008, 0), Vector3.UP, rad * 0.95, pale)
	if how == 1:
		for i in 9: var a := m.r(-0.5, 2.3); var d := Vector3(cos(a), 0, sin(a)) * rad * m.r(0.45, 0.9); var h := m.r(0.10, 0.34); m.tube([Vector3(0.02, tall - 0.04, 0) + d, Vector3(0.02, tall + h * 0.6, 0) + d * 1.02, Vector3(0.02, tall + h, 0) + d * 1.06], [m.r(0.035, 0.06), 0.028, 0.004], pale.darkened(m.r(0, 0.25)), MB.WOOD, 5, 0.2)
	var n := 7
	for i in n: # roots that fork before they go under
		var a := TAU * i / n + m.r(-0.25, 0.25); var d := Vector3(cos(a), 0, sin(a)); var far := m.r(0.60, 0.98); var bend := d.cross(Vector3.UP) * m.r(-0.30, 0.30); var g := m.r(0.075, 0.125)
		m.tube([d * rad * 0.80 + Vector3(0, 0.20, 0), d * rad * 1.22 + Vector3(0, 0.055, 0), d * lerpf(rad * 1.22, far, 0.45) + bend * 0.25 + Vector3(0, 0.012, 0), d * lerpf(rad * 1.22, far, 0.75) + bend * 0.65 + Vector3(0, -0.012, 0), d * far + bend + Vector3(0, -0.08, 0)], [g * 1.15, g * 1.05, g * 0.72, g * 0.45, 0.02], BARKC, MB.BARK, 8, 0.10)
		if i % 2: var f := d * far * 0.62 + bend * 0.4; m.tube([f + Vector3(0, 0.03, 0), f + (d - bend * 3.0).normalized() * 0.18 + Vector3(0, 0.0, 0), f + (d - bend * 3.0).normalized() * 0.32 + Vector3(0, -0.07, 0)], [g * 0.5, g * 0.36, 0.015], BARKC, MB.BARK, 6, 0.1)
	for i in 3 + how: var a := m.r(0.2, 2.6); var d := Vector3(cos(a), 0, sin(a)); _shelf(m, d * rad * 1.04 + Vector3(0.01, 0.16 + 0.07 * i, 0), d, m.r(0.045, 0.085))
	return m
static func fallen(s: int) -> MB:   # along x; one is broken in two, one has rotted open
	var m := MB.new(s); var how := s % 3; var pale := Color("a98a5f"); var A := [Vector3(-1.5, 0.22, 0), Vector3(-1.1, 0.235, 0.02), Vector3(-0.5, 0.24, 0.06), Vector3(0.05, 0.23, 0.04), Vector3(0.6, 0.22, 0), Vector3(1.1, 0.205, 0.05), Vector3(1.5, 0.2, 0.1)]; var R := [0.30, 0.275, 0.27, 0.262, 0.25, 0.22, 0.20]
	if how == 1: # snapped: the two halves have slipped a little apart
		m.tube(A.slice(0, 4), R.slice(0, 4), BARKC, MB.BARK, 16, 0.07, Vector3.ZERO, false); var off := Vector3(0.10, -0.03, 0.07); m.tube(A.slice(3).map(func(q): return q + off), R.slice(3), BARKC, MB.BARK, 16, 0.07, Vector3.ZERO, false); m.rings(A[3], Vector3.RIGHT, 0.25, pale); m.rings(A[3] + off, Vector3.LEFT, 0.25, pale)
		for i in 10: var a := m.r(0, TAU); var d := Vector3(0, cos(a), sin(a)) * m.r(0.08, 0.22); var h := m.r(0.05, 0.13); m.tube([A[3] + d - Vector3(0.03, 0, 0), A[3] + d * 1.02 + Vector3(h, 0, 0)], [m.r(0.02, 0.045), 0.004], pale.darkened(m.r(0, 0.3)), MB.WOOD, 5, 0.2)
	else: m.tube(A, R, BARKC, MB.BARK, 16, 0.07, Vector3.ZERO, false)
	if how == 2: m.tube([A[0] + Vector3(0.01, 0, 0), A[0] + Vector3(0.12, 0, 0), A[0] + Vector3(0.40, 0, 0)], [0.285, 0.22, 0.17], [pale, pale.darkened(0.6), Color("1d150f")], MB.WOOD, 16, 0.08, Vector3.ZERO, false); m.rings(A[0] + Vector3(0.38, 0, 0), Vector3.LEFT, 0.18, Color("1d150f"))
	else: m.rings(A[0], Vector3.LEFT, 0.285, pale)
	m.rings(A[6], Vector3.RIGHT, 0.19, pale)
	m.tube([Vector3(0.4, 0.35, 0), Vector3(0.6, 0.7, 0.1), Vector3(0.80, 0.86, 0.06), Vector3(0.95, 0.95, 0.05)], [0.1, 0.07, 0.05, 0.03], BARKC, MB.BARK, 9, 0.1, Vector3.ZERO, false); m.rings(Vector3(0.95, 0.95, 0.05), Vector3(0.7, 0.7, 0), 0.03, pale); m.tube([Vector3(0.62, 0.71, 0.1), Vector3(0.60, 0.86, 0.26), Vector3(0.66, 0.96, 0.36)], [0.04, 0.026, 0.006], BARKC, MB.BARK, 6, 0.1)
	m.tube([Vector3(-0.6, 0.35, 0.1), Vector3(-0.72, 0.5, 0.21), Vector3(-0.8, 0.6, 0.3)], [0.085, 0.06, 0.045], BARKC, MB.BARK, 8, 0.1, Vector3.ZERO, false); m.rings(Vector3(-0.8, 0.6, 0.3), Vector3(-0.5, 0.6, 0.6), 0.044, pale)
	for i in 6: var x := m.r(-1.2, 1.2); _shelf(m, Vector3(x, m.r(0.20, 0.34), 0.03 + 0.235), Vector3(m.r(-0.3, 0.3), 0, 1), m.r(0.04, 0.09))
	return m
static func rocks(s: int, big := 1.0) -> MB:   # a boulder with its broken pieces, one that has split in two, or a low heap of slabs
	var m := MB.new(s); var how := s % 3; var b := big
	if how == 0: m.rock(Vector3(0, 0.28, 0) * b, Vector3(0.74, 0.74, 0.60) * b, GREY, 9); m.rock(Vector3(0.60, 0.13, 0.18) * b, Vector3(0.44, 0.40, 0.40) * b, GREY, 8, 2); m.rock(Vector3(-0.50, 0.09, 0.32) * b, Vector3(0.38, 0.32, 0.34) * b, DARKS.lightened(0.1), 8, 2)
	elif how == 1: m.rock(Vector3(-0.30, 0.30, -0.02) * b, Vector3(0.50, 0.80, 0.62) * b, GREY, 9, 3, 0.0, Basis(Vector3.BACK, 0.16)); m.rock(Vector3(0.42, 0.18, 0.06) * b, Vector3(0.42, 0.60, 0.56) * b, GREY.darkened(0.06), 9, 3, 0.0, Basis(Vector3.BACK, -0.30)); m.rock(Vector3(0.12, 0.03, 0.55) * b, Vector3(0.26, 0.22, 0.22) * b, GREY, 7, 2)
	else: m.rock(Vector3(0.02, 0.10, 0) * b, Vector3(0.88, 0.36, 0.70) * b, GREY.darkened(0.08), 8, 3, 2.6); m.rock(Vector3(-0.10, 0.38, -0.06) * b, Vector3(0.66, 0.34, 0.54) * b, GREY, 8, 3, 2.6, Basis(Vector3.BACK, 0.10)); m.rock(Vector3(0.50, 0.10, 0.40) * b, Vector3(0.36, 0.26, 0.30) * b, DARKS.lightened(0.12), 7, 2)
	for i in 11: var a := m.r(0, TAU); var g := m.r(0.05, 0.13) * b; m.rock(Vector3(cos(a) * m.r(0.62, 0.95), 0.012, sin(a) * m.r(0.52, 0.85)) * b, Vector3(g, g * 0.75, g * m.r(0.7, 1.0)), GREY if i % 3 else DARKS.lightened(0.12), 6, 1)   # what has fallen off it
	return m

# ---------------------------------------------------------------- camp
static func tent(s: int, lit := false) -> MB:   # ridge tent, its door to +z
	var m := MB.new(s); var L := 1.55; var H := 1.95; var W := 1.4; var warm := func(u: float, w: float) -> Color: return glow(CANVAS.lerp(Color("e8b566"), 0.35 if lit else 0.0), (0.085 * smoothstep(0.0, 0.5, w) if lit else 0.0))
	for sg in [-1.0, 1.0]:
		m.sheet(func(u: float, w: float): var y := H * (1 - w); return Vector3(sg * W * w, y + 0.06 - 0.17 * sin(u * PI) * (1 - w * 0.6) - 0.10 * sin(w * PI), lerpf(-L, L, u) * (1 + 0.04 * w)), 12, 9, warm, MB.CLOTH, Vector2(3, 2.2), Vector3(sg, 0.6, 0))
		m.sheet(func(u: float, w: float): return Vector3(sg * (W * w * (1 - 0.0 * u) * lerpf(1.0, 0.45, u)), H * (1 - w) * 1.0 + 0.03, L - 0.02 - (0.0 if u < 0.01 else 0.10 * sin(u * 5) - 0.38 * u * w)), 5, 8, CANVAS.darkened(0.08), MB.CLOTH, Vector2(1, 2), Vector3(0, 0, 1))   # door flaps, tied back
		m.tube([Vector3(sg * 1.05, -0.1, L + 0.05), Vector3(0, H + 0.28, L + 0.05), Vector3(sg * -0.12, H + 0.45, L + 0.05)], [0.045, 0.035, 0.03], OLD, MB.WOOD, 6)
		m.tube([Vector3(sg * 1.05, -0.1, -L - 0.05), Vector3(0, H + 0.28, -L - 0.05), Vector3(sg * -0.12, H + 0.45, -L - 0.05)], [0.045, 0.035, 0.03], OLD, MB.WOOD, 6)
		for z in [-L, 0.0, L]: m.tube([Vector3(sg * W, 0.10, z), Vector3(sg * (W + 0.42), -0.02, z * 1.12)], [0.012, 0.012], ROPE, MB.STRAW, 4); m.tube([Vector3(sg * (W + 0.38), 0.16, z * 1.12), Vector3(sg * (W + 0.47), -0.1, z * 1.12)], [0.03, 0.02], DARKW, MB.WOOD, 5)
	m.face([Vector3(-W, 0.02, -L), Vector3(W, 0.02, -L), Vector3(0, H, -L)], Vector3(0, 0, -1), CANVAS.darkened(0.1), MB.CLOTH); m.tube([Vector3(0, H + 0.05, -L - 0.2), Vector3(0, H, 0), Vector3(0, H + 0.05, L + 0.25)], [0.04, 0.04, 0.04], OLD, MB.WOOD, 6)
	m.tube([Vector3(-0.55, 0.12, -1.0), Vector3(-0.55, 0.13, 0.7)], [Vector2(0.3, 0.09), Vector2(0.32, 0.1)], Color("6a4a3c"), MB.CLOTH, 9); m.tube([Vector3(-0.8, 0.26, -0.85), Vector3(-0.3, 0.26, -0.85)], [0.11, 0.11], Color("b7a37d"), MB.CLOTH, 8)
	m.box(T(Vector3(0.65, 0.2, -0.7)), Vector3(0.45, 0.36, 0.4), OAK)
	if lit: m.ball(Vector3(0.65, 0.5, -0.7), Vector3(0.09, 0.12, 0.09), glow(Color("ffb04a"), 0.9), MB.METAL, 8, 5)
	return m

static func yurt(s: int) -> MB:   # round tent on a ring of poles, door to +z
	var m := MB.new(s); var sides := 40; var R := 1.65; var prof := [[1.0, 0.0], [1.02, 0.5], [0.99, 1.05], [1.09, 1.10], [0.62, 1.72], [0.30, 2.2], [0.07, 2.62]]
	m.sheet(func(u: float, w: float):
		var a: float = -PI * 1.5 + 0.20 + u * (TAU - 0.40); var f: float = w * 6; var i := mini(int(f), 5); var t: float = f - i; var q := [lerpf(prof[i][0], prof[i + 1][0], t), lerpf(prof[i][1], prof[i + 1][1], t)]; var pole := absf(cos(a * 5)); var sag := 1.0 - 0.055 * pole * smoothstep(0.55, 0.75, w); return Vector3(cos(a) * R * q[0] * sag, q[1], sin(a) * R * q[0] * sag), sides, 48, func(u: float, w: float): return CANVAS2.lerp(CANVAS, 0.25 if w > 0.52 else 0.0).lerp(RED, 0.75 if w > 0.44 and w < 0.485 else 0.0), MB.CLOTH, Vector2(8, 3), Vector3.UP)
	for sg in [-1.0, 1.0]: m.sheet(func(u: float, w: float): var a: float = PI / 2 + sg * (0.21 + 0.16 * u); return Vector3(cos(a) * (R + 0.05 + 0.10 * sin(u * 6) * w), 1.12 * (1 - w) + 0.02, sin(a) * (R + 0.07 + 0.16 * w * u)), 5, 6, CANVAS2.darkened(0.15), MB.CLOTH, Vector2(0.4, 1.1), Vector3(0, 0, 1))
	for i in 10: var a := TAU * i / 10; var d := Vector3(cos(a), 0, sin(a)); m.tube([d * 0.02 + Vector3(0, 2.5, 0), d * -0.22 + Vector3(0, 2.95, 0)], [0.028, 0.02], OLD, MB.WOOD, 5)
	m.tube([Vector3(0, 0.03, 0), Vector3(0, 0.05, 0)], [R * 0.94, R * 0.94], Color("4b392d"), MB.CLOTH, 20); m.ball(Vector3(0.1, 0.72, -0.3), Vector3(0.09, 0.12, 0.09), glow(Color("ffa840"), 0.9), MB.METAL, 8, 5); m.box(T(Vector3(0.1, 0.3, -0.3)), Vector3(0.4, 0.58, 0.4), OAK); return m

static func jar(m: MB, p: Vector3, s: float, col: Color) -> void: m.tube([p, p + Vector3(0, 0.05, 0) * s, p + Vector3(0, 0.17, 0) * s, p + Vector3(0, 0.27, 0) * s, p + Vector3(0, 0.31, 0) * s, p + Vector3(0, 0.36, 0) * s], [0.07 * s, 0.10 * s, 0.13 * s, 0.08 * s, 0.055 * s, 0.075 * s], col, MB.STONE, 10)

static func stall(s: int) -> MB:   # goods to +z
	var m := MB.new(s); var W := 1.25
	for x in [-W, W]:
		m.board(Vector3(x, -0.1, 0.62), Vector3(x * 1.02, 1.98, 0.66), 0.10, 0.10, OLD, Vector3.FORWARD); m.board(Vector3(x, -0.1, -0.55), Vector3(x, 2.35, -0.55), 0.10, 0.10, OLD, Vector3.FORWARD); m.board(Vector3(x, 1.95, 0.8), Vector3(x, 2.33, -0.65), 0.07, 0.07, OLD)
	for i in 5: m.board(Vector3(-W - 0.12, 0.86, 0.12 + i * 0.145), Vector3(W + 0.12, 0.86 + m.r(-0.008, 0.008), 0.12 + i * 0.145), 0.138, 0.05, OAK)
	for i in 9: var x := -W + 0.12 + i * 0.285; m.board(Vector3(x, 0.05, 0.68), Vector3(x + m.r(-0.02, 0.02), 0.82, 0.68), 0.265, 0.04, OAK.darkened(m.r(0, 0.22)), Vector3.FORWARD)
	for y in [0.75, 1.35]: m.board(Vector3(-W, y, -0.45), Vector3(W, y, -0.45), 0.3, 0.04, OLD)
	m.sheet(func(u: float, w: float): var scal := 0.10 * absf(sin(u * PI * 6)); var ww := minf(w / 0.85, 1.0); var z := lerpf(-0.72, 0.98, ww); var y := lerpf(2.42, 2.02, ww) - 0.09 * sin(ww * PI) - 0.05 * absf(sin(u * PI * 2)) * ww; return Vector3(lerpf(-W - 0.2, W + 0.2, u), y - (maxf(w - 0.85, 0) / 0.15) * (0.27 - scal), z + maxf(w - 0.85, 0) * 0.1), 36, 14, func(u: float, w: float): return RED if int(u * 12 + 0.01) % 2 else Color("d9c79f"), MB.CLOTH, Vector2(2.8, 2), Vector3(0, 1, 0.3))
	var cols := [Color("a5603c"), Color("566b6b"), Color("8d7a55"), Color("6f4a3a")]
	for i in 6: jar(m, Vector3(-1.05 + i * 0.41, 0.79 if i % 2 else 1.39, -0.42), m.r(0.75, 1.1), cols[i % 4])
	for i in 3: jar(m, Vector3(-1.0 + i * 0.3, 0.88, 0.32 + m.r(-0.08, 0.1)), m.r(0.7, 1.0), cols[(i + 1) % 4])
	m.tube([Vector3(0.2, 0.89, 0.42), Vector3(0.2, 1.0, 0.42)], [0.17, 0.22], ROPE.darkened(0.2), MB.STRAW, 12)
	for i in 9: var a := i * 2.4; m.ball(Vector3(0.2 + cos(a) * 0.03 * i * 0.6, 1.02 + (0.05 if i < 3 else 0.0), 0.42 + sin(a) * 0.03 * i * 0.6), Vector3.ONE * 0.062, m.shade(Color("b5402e") if i % 3 else Color("c39a3c")), MB.LEATHER, 7, 5)
	m.box(T(Vector3(0.62, 0.92, 0.36), Vector3(0, 0.3, 0)), Vector3(0.3, 0.07, 0.22), Color("5a2f2a"), MB.LEATHER); m.box(T(Vector3(0.64, 0.98, 0.36), Vector3(0, -0.2, 0)), Vector3(0.27, 0.06, 0.2), Color("35495a"), MB.LEATHER); m.tube([Vector3(0.9, 0.95, 0.5), Vector3(1.25, 0.95, 0.3)], [0.07, 0.07], Color("50708a"), MB.CLOTH, 9)
	for i in 4: var x := -0.8 + i * 0.5; m.tube([Vector3(x, 1.93, 0.72), Vector3(x, 1.72, 0.74), Vector3(x + 0.02, 1.55, 0.74)], [0.012, 0.05, 0.02], [Color("7d6a3c"), Color("5f7038"), Color("7a7a40")], MB.STRAW, 6, 0.2)
	return m

static func forge(s: int) -> MB:   # its mouth to +z
	var m := MB.new(s)
	var course := func(y: float, w: float, d: float, hh: float, hole: bool) -> void:
		for side in 4:
			var L: float = w if side % 2 == 0 else d; var x := -L / 2
			while x < L / 2 - 0.02:
				var b := minf(m.r(0.24, 0.44), L / 2 - x); var mid := x + b / 2; x += b
				if L / 2 - x < 0.1: mid += (L / 2 - x) / 2; b += L / 2 - x; x = L / 2
				if hole and side == 0 and absf(mid) < 0.40: continue
				var p := Vector3(mid, y + hh / 2, d / 2 - 0.10) if side == 0 else Vector3(w / 2 - 0.10, y + hh / 2, mid) if side == 1 else Vector3(mid, y + hh / 2, -d / 2 + 0.10) if side == 2 else Vector3(-w / 2 + 0.10, y + hh / 2, mid)
				m.box(Transform3D(Basis(Vector3.UP, PI / 2 * (side % 2) + m.r(-0.03, 0.03)), p + Vector3(m.r(-0.02, 0.02), 0, m.r(-0.02, 0.02))), Vector3(b * 0.98, hh * 0.97, 0.24), GREY.lerp(DARKS, m.r(0, 1)), MB.STONE, 0.035)
	for i in 6: course.call(-0.1 + i * 0.22, 1.75, 1.35, 0.22, i in [3, 4, 5] or i == 2)
	for i in 4: course.call(1.22 + i * 0.2, 1.6 - i * 0.27, 1.22 - i * 0.18, 0.2, false)
	for i in 7: course.call(2.02 + i * 0.19, 0.66, 0.62, 0.19, false)
	m.box(T(Vector3(0, 3.38, 0)), Vector3(0.84, 0.1, 0.8), DARKS, MB.STONE, 0.03); m.box(T(Vector3(0, 0.33, 0)), Vector3(1.4, 0.08, 1.05), Color("241c19"), MB.STONE); m.box(T(Vector3(0, 0.95, -0.32)), Vector3(1.2, 1.2, 0.1), Color("1c1614"), MB.STONE); m.box(T(Vector3(0, 1.26, 0.58)), Vector3(1.12, 0.2, 0.3), DARKS, MB.STONE, 0.04)
	for i in 46: m.stone(Vector3(m.r(-0.42, 0.42), 0.40 + m.r(0, 0.10), m.r(-0.2, 0.5)), Vector3.ONE * m.r(0.05, 0.10), Color("2a2220") if i % 3 == 0 else glow(Color("ff6a1c").lerp(Color("ffb040"), m.r(0, 0.6)), m.r(0.35, 0.95)), 4)
	return m
static func anvil(s: int) -> MB:
	var m := MB.new(s); m.tube([Vector3(0, -0.1, 0), Vector3(0, 0.48, 0)], [0.30, 0.27], BARKC, MB.BARK, 11, 0.06); m.tube([Vector3(0, 0.47, 0), Vector3(0, 0.49, 0)], [0.26, 0.26], Color("a98a5f"), MB.WOOD, 11); m.box(T(Vector3(0, 0.53, 0)), Vector3(0.34, 0.09, 0.22), IRON, MB.METAL); m.box(T(Vector3(0, 0.62, 0)), Vector3(0.18, 0.12, 0.13), IRON, MB.METAL); m.box(T(Vector3(0.03, 0.73, 0)), Vector3(0.46, 0.12, 0.17), IRON, MB.METAL, 0.02)
	m.tube([Vector3(-0.2, 0.75, 0), Vector3(-0.34, 0.76, 0), Vector3(-0.47, 0.79, 0)], [0.07, 0.05, 0.012], IRON, MB.METAL, 8); m.board(Vector3(0.02, 0.81, 0.02), Vector3(0.34, 0.82, 0.16), 0.035, 0.035, OAK); m.box(T(Vector3(0.03, 0.83, 0.03), Vector3(0, 0.4, 0)), Vector3(0.07, 0.08, 0.15), IRON, MB.METAL, 0.01); return m
static func fire(s: int) -> MB:
	var m := MB.new(s)
	for i in 11: var a := TAU * i / 11 + m.r(-0.1, 0.1); m.stone(Vector3(cos(a) * 0.62, 0.07, sin(a) * 0.62), Vector3(0.17, 0.15, 0.15) * m.r(0.8, 1.15), GREY.lerp(DARKS, m.r(0, 1)), 8)
	for i in 6: var a := TAU * i / 6 + 0.3; var d := Vector3(cos(a), 0, sin(a)); m.tube([d * 0.52 + Vector3(0, 0.05, 0), d * 0.05 + Vector3(0, 0.42, 0)], [0.075, 0.055], [DARKW, Color("1d1512")], MB.BARK, 7, 0.1)
	for i in 26: var a := m.r(0, TAU); var q := m.r(0, 0.36); m.stone(Vector3(cos(a) * q, 0.05, sin(a) * q), Vector3.ONE * m.r(0.04, 0.08), glow(Color("ff5a14").lerp(Color("ffa030"), m.r(0, 0.6)), m.r(0.3, 0.9)), 4)
	for i in 3: var a := TAU * i / 3 + 0.5; var d := Vector3(cos(a), 0, sin(a)); m.tube([d * 0.82 + Vector3(0, -0.05, 0), d * 0.03 + Vector3(0, 1.45, 0), d * -0.06 + Vector3(0, 1.6, 0)], [0.03, 0.026, 0.02], OLD, MB.WOOD, 6)
	m.tube([Vector3(0, 1.43, 0), Vector3(0, 1.06, 0)], [0.012, 0.012], IRON, MB.METAL, 4); m.tube([Vector3(0, 0.74, 0), Vector3(0, 0.78, 0), Vector3(0, 0.9, 0), Vector3(0, 1.02, 0), Vector3(0, 1.05, 0)], [0.10, 0.17, 0.215, 0.19, 0.215], Color("3a3a3e"), MB.METAL, 12); return m
static func bench(s: int) -> MB:
	var m := MB.new(s); m.tube([Vector3(-0.75, 0.24, 0), Vector3(0, 0.25, 0.02), Vector3(0.75, 0.24, 0)], [0.2, 0.19, 0.2], BARKC, MB.BARK, 10, 0.07)
	for x in [-0.76, 0.76]: m.tube([Vector3(x * 0.99, 0.24, 0), Vector3(x, 0.24, 0)], [0.17, 0.165], Color("a98a5f"), MB.WOOD, 10)
	for x in [-0.5, 0.5]: m.stone(Vector3(x, 0.02, 0), Vector3(0.2, 0.12, 0.3), DARKS, 6)
	return m
static func chair(s: int) -> MB:      # of split oak, a little crooked, its seat 0.44 high; he sits looking to +z
	var m := MB.new(s); var c := OAK.lerp(OLD, m.r(0.0, 0.8))
	for x in [-0.19, 0.19]:
		m.tube([Vector3(x * 1.08, -0.04, 0.19), Vector3(x, 0.42, 0.17)], [0.026, 0.030], c.darkened(0.12), MB.WOOD, 7, 0.06)
		m.tube([Vector3(x * 1.08, -0.04, -0.21), Vector3(x, 0.42, -0.17), Vector3(x * 0.98, 0.74, -0.21), Vector3(x * 0.96, 1.0, -0.27)], [0.026, 0.032, 0.026, 0.020], c.darkened(0.12), MB.WOOD, 7, 0.06)
		m.tube([Vector3(x, 0.17, -0.19), Vector3(x, 0.16, 0.18)], [0.015, 0.015], c.darkened(0.2), MB.WOOD, 6)
	m.tube([Vector3(-0.19, 0.24, 0.18), Vector3(0.19, 0.23, 0.18)], [0.016, 0.016], c.darkened(0.2), MB.WOOD, 6)
	for i in 3: var x := (i - 1) * 0.142; m.box(T(Vector3(x, 0.425, 0.0), Vector3(m.r(-0.01, 0.01), m.r(-0.015, 0.015), 0)), Vector3(0.138, 0.032, 0.43 + m.r(-0.012, 0.012)), m.shade(c, 0.10), MB.WOOD, 0.008)
	for y in [0.62, 0.78, 0.92]: m.box(T(Vector3(0, y, -0.19 - (y - 0.6) * 0.16), Vector3(-0.14, 0, m.r(-0.02, 0.02))), Vector3(0.40, 0.075 if y < 0.9 else 0.10, 0.020), m.shade(c, 0.10), MB.WOOD, 0.008)
	return m
static func crate(m: MB, p: Vector3, s: float, turn: float) -> void:
	var b := Transform3D(Basis(Vector3.UP, turn), p); var h := s / 2; m.box(b * T(Vector3(0, h, 0)), Vector3(s * 0.92, s * 0.94, s * 0.92), OAK.darkened(0.45))
	for side in 4:
		var q := b * T(Vector3(0, 0, 0), Vector3(0, PI / 2 * side, 0))
		for i in 4: m.box(q * T(Vector3((i - 1.5) * s * 0.24, h, h - 0.02)), Vector3(s * 0.23, s * 0.95, 0.04), OAK)
		for y in [0.08, 0.92]: m.box(q * T(Vector3(0, s * y, h + 0.012)), Vector3(s * 1.03, s * 0.12, 0.04), OLD)
		m.box(q * T(Vector3(0, h, h + 0.012), Vector3(0, 0, 0.72)), Vector3(s * 1.05, s * 0.1, 0.03), OLD)
	for i in 4: m.box(b * T(Vector3((i - 1.5) * s * 0.25, s, 0)), Vector3(s * 0.24, 0.04, s * 1.02), OAK)
static func barrel(m: MB, p: Vector3, s := 1.0, col := OAK) -> void:
	m.tube([p, p + Vector3(0, 0.2, 0) * s, p + Vector3(0, 0.42, 0) * s, p + Vector3(0, 0.64, 0) * s, p + Vector3(0, 0.84, 0) * s], [0.25 * s, 0.30 * s, 0.32 * s, 0.30 * s, 0.25 * s], col, MB.WOOD, 16, 0.012); m.tube([p + Vector3(0, 0.8, 0) * s, p + Vector3(0, 0.81, 0) * s], [0.23 * s, 0.23 * s], OLD, MB.WOOD, 14)
	for y in [0.10, 0.27, 0.58, 0.75]: var q: float = 0.32 - 0.072 * pow(absf(y - 0.42) / 0.42, 2.0) + 0.008; m.tube([p + Vector3(0, y - 0.025, 0) * s, p + Vector3(0, y + 0.025, 0) * s], [q * s, q * s], IRON, MB.METAL, 16)
static func sack(m: MB, p: Vector3, s := 1.0) -> void: m.tube([p, p + Vector3(0, 0.1, 0) * s, p + Vector3(0, 0.3, 0) * s, p + Vector3(0.02, 0.46, 0) * s, p + Vector3(0.03, 0.52, 0) * s, p + Vector3(0.05, 0.62, 0) * s], [0.2 * s, 0.27 * s, 0.24 * s, 0.1 * s, 0.05 * s, 0.11 * s], Color("a58d62"), MB.CLOTH, 11, 0.08)
static func goods(s: int) -> MB:
	var m := MB.new(s); crate(m, Vector3(-0.42, 0, 0), 0.72, 0.12); crate(m, Vector3(-0.36, 0.74, -0.02), 0.5, -0.3); barrel(m, Vector3(0.38, 0, 0.02)); sack(m, Vector3(0.05, 0, 0.56), 0.85); return m
static func barrels(s: int) -> MB: var m := MB.new(s); barrel(m, Vector3(-0.32, 0, 0)); barrel(m, Vector3(0.34, 0, -0.12), 0.95, OLD); sack(m, Vector3(0.1, 0, 0.48), 0.9); sack(m, Vector3(0.55, 0, 0.42), 0.75); return m
static func trough(s: int) -> MB:
	var m := MB.new(s)
	for z in [-0.24, 0.24]: m.box(T(Vector3(0, 0.3, z)), Vector3(1.1, 0.4, 0.06), OAK)
	for x in [-0.52, 0.52]: m.box(T(Vector3(x, 0.24, 0)), Vector3(0.07, 0.56, 0.5), OLD)
	m.box(T(Vector3(0, 0.36, 0)), Vector3(1.0, 0.03, 0.44), Color("2c4a4c"), MB.METAL); return m
static func lantern(s: int, ghost := false) -> MB:   # the arm reaches to +x
	var m := MB.new(s); m.tube([Vector3(0, -0.25, 0), Vector3(0.02, 0.8, 0.01), Vector3(-0.03, 1.7, 0), Vector3(0.02, 2.55, 0)], [0.085, 0.07, 0.06, 0.05], OLD, MB.WOOD, 8, 0.07); m.board(Vector3(-0.2, 2.38, 0), Vector3(0.68, 2.44, 0), 0.07, 0.08, OLD); m.board(Vector3(0.03, 1.98, 0), Vector3(0.40, 2.38, 0), 0.05, 0.05, OLD, Vector3.FORWARD)
	for i in 3: var a := TAU * i / 3; m.stone(Vector3(cos(a) * 0.15, 0.03, sin(a) * 0.15), Vector3(0.14, 0.12, 0.13), GREY, 7)
	var p := Vector3(0.6, 1.98, 0); m.tube([p + Vector3(0, 0.42, 0), p + Vector3(0, 0.2, 0)], [0.01, 0.01], IRON, MB.METAL, 4); m.tube([p + Vector3(0, 0.24, 0), p + Vector3(0, 0.19, 0), p + Vector3(0, 0.12, 0)], [0.02, 0.08, 0.135], IRON, MB.METAL, 6); m.tube([p + Vector3(0, -0.17, 0), p + Vector3(0, -0.13, 0)], [0.12, 0.12], IRON, MB.METAL, 6)
	for i in 6: var a := TAU * i / 6; var d := Vector3(cos(a), 0, sin(a)) * 0.108; m.tube([p + d + Vector3(0, -0.14, 0), p + d + Vector3(0, 0.13, 0)], [0.009, 0.009], IRON, MB.METAL, 4)
	m.tube([p + Vector3(0, -0.13, 0), p + Vector3(0, 0.0, 0), p + Vector3(0, 0.12, 0)], [0.075, 0.092, 0.07], glow(Color("8fe6d2") if ghost else Color("ffa63c"), 0.85), MB.SKIN, 8); return m
static func bridge(s: int, long: float, wide: float) -> MB:   # along +z from 0 to long; boards lie on two beams
	var m := MB.new(s); var k := int(long / 0.235)
	for x in [-wide * 0.72, wide * 0.72]:
		var q := []; var rr := []
		for i in 9: var t := i / 8.0; q.append(Vector3(x, Land.deck_at(t) - 0.14, t * long)); rr.append(0.095)
		m.tube(q, rr, DARKW, MB.WOOD, 7, 0.04)
	for i in k: var t := (i + 0.5) / k; var y := Land.deck_at(t) - 0.03; m.box(Transform3D(Basis.from_euler(Vector3(-0.34 * PI * cos(t * PI) / long, m.r(-0.025, 0.025), m.r(-0.012, 0.012))), Vector3(m.r(-0.05, 0.05), y, t * long)), Vector3(wide * 2 + m.r(-0.08, 0.14), 0.06, 0.215), OAK.lerp(OLD, m.r(0, 1)).darkened(m.r(0, 0.18)), MB.WOOD, 0.016)
	for x in [-wide - 0.02, wide + 0.02]:
		var tops := []
		for i in 5:
			var t := i / 4.0; var y := Land.deck_at(t); var z := lerpf(0.12, long - 0.12, t); m.tube([Vector3(x, -1.5, z), Vector3(x + m.r(-0.02, 0.02), y + 0.66, z)], [0.09, 0.075], OLD, MB.WOOD, 8, 0.05); m.tube([Vector3(x, y + 0.44, z), Vector3(x, y + 0.56, z)], [0.10, 0.10], ROPE, MB.STRAW, 8, 0.06); tops.append(Vector3(x, y + 0.5, z))
		for i in 4:
			var q := []; var rr := []
			for j in 7: var t := j / 6.0; q.append(tops[i].lerp(tops[i + 1], t) - Vector3(0, 0.17 * sin(t * PI), 0)); rr.append(0.028)
			m.tube(q, rr, ROPE, MB.STRAW, 5)
	return m
static func hut(s: int) -> MB:   # on stilts in the lake
	var m := MB.new(s); var F := 1.5
	for x in [-1.5, 0.0, 1.5]:
		for z in [-1.2, 1.2]: m.tube([Vector3(x * 1.06, -2.4, z * 1.06), Vector3(x, F + 0.1, z)], [0.12, 0.10], DARKW, MB.WOOD, 8, 0.05)
	m.board(Vector3(-1.5, 0.2, 1.25), Vector3(0, F - 0.1, 1.25), 0.07, 0.07, OLD); m.board(Vector3(1.5, 0.2, 1.25), Vector3(0, F - 0.1, 1.25), 0.07, 0.07, OLD)
	for i in 14: m.board(Vector3(-1.95 + i * 0.3, F, -1.5), Vector3(-1.95 + i * 0.3, F, 1.95), 0.285, 0.07, OLD)
	for side in 4:
		var q := T(Vector3(0, 0, -0.1), Vector3(0, PI / 2 * side, 0)); var w := 1.45 if side % 2 == 0 else 1.15; var d := 1.15 if side % 2 == 0 else 1.45; var k := int(w * 2 / 0.24)
		for i in k:
			var x := -w + (i + 0.5) * w * 2 / k; var door := side == 0 and absf(x + 0.55) < 0.33; var win := side == 0 and absf(x - 0.6) < 0.3
			if door: continue
			if win: m.box(q * T(Vector3(x, F + 0.36, d)), Vector3(0.24, 0.66, 0.06), OAK.darkened(m.r(0.1, 0.3))); m.box(q * T(Vector3(x, F + 1.4, d)), Vector3(0.24, 0.3, 0.06), OAK.darkened(m.r(0.1, 0.3)))
			else: m.box(q * T(Vector3(x, F + 0.8, d)), Vector3(0.235, 1.56, 0.06), OAK.darkened(m.r(0.1, 0.35)))
	m.box(T(Vector3(0.6, F + 0.97, 0.98)), Vector3(0.6, 0.56, 0.03), glow(Color("ffb14e"), 0.42), MB.SKIN); m.box(T(Vector3(0.6, F + 0.97, 1.07)), Vector3(0.05, 0.6, 0.05), DARKW); m.box(T(Vector3(0.6, F + 0.97, 1.07)), Vector3(0.62, 0.05, 0.05), DARKW); m.box(T(Vector3(-0.55, F + 0.7, 0.9)), Vector3(0.6, 1.4, 0.05), DARKW)
	for sg in [-1.0, 1.0]:
		for row in 6:
			for i in 29: var t := row / 6.0; var y := lerpf(F + 1.42, F + 2.78, t); var z: float = sg * lerpf(1.62, 0.12, t) - 0.1; var x := -1.96 + i * 0.14 + m.r(-0.04, 0.04); m.tube([Vector3(x, y + 0.36, z - sg * 0.32), Vector3(x, y + 0.05, z + sg * 0.04), Vector3(x + m.r(-0.05, 0.05), y - 0.14 + m.r(-0.06, 0.05), z + sg * 0.2)], [Vector2(0.09, 0.05), Vector2(0.10, 0.07), Vector2(0.05, 0.02)], Color("a08a55").darkened(m.r(0, 0.4)), MB.STRAW, 6, 0.15, Vector3.RIGHT)
	m.tube([Vector3(-2.0, F + 2.98, -0.1), Vector3(2.0, F + 2.98, -0.1)], [0.14, 0.14], Color("8a7446"), MB.STRAW, 8, 0.12)
	for i in 8: m.board(Vector3(-0.95, -0.4 + i * 0.27, 2.35 - i * 0.055), Vector3(-0.4, -0.4 + i * 0.27, 2.35 - i * 0.055), 0.06, 0.05, OLD)
	for x in [-0.95, -0.4]: m.tube([Vector3(x, -1.6, 2.6), Vector3(x, F + 0.35, 1.93)], [0.05, 0.04], OLD, MB.WOOD, 6)
	return m
static func pillar(s: int, tall: float, arch: float) -> MB:   # an old stone gatepost; arch: which way a piece of the broken arch still reaches
	var m := MB.new(s); m.box(T(Vector3(0, 0.08, 0)), Vector3(1.05, 0.4, 1.05), DARKS, MB.STONE, 0.05); var y := 0.28
	while y < tall:
		var hh := m.r(0.3, 0.46); var turn := PI / 2 * (m.v.size() / 24 % 2); var cut := m.r(-0.12, 0.12)
		for sg in [-1.0, 1.0]: var w: float = 0.40 + sg * cut; m.box(T(Vector3(0, y + hh / 2, 0), Vector3(0, turn, 0)) * T(Vector3(sg * (0.40 - w / 2), m.r(-0.01, 0.01), m.r(-0.025, 0.025)), Vector3(0, m.r(-0.03, 0.03), 0)), Vector3(w * 0.99, hh * 1.0, 0.80), GREY.lerp(DARKS, m.r(0, 1)), MB.STONE, 0.03)
		y += hh
	if arch != 0: 
		m.box(T(Vector3(0, y + 0.09, 0)), Vector3(0.98, 0.18, 0.98), GREY, MB.STONE, 0.04)
		for i in 3: var a := 0.22 + i * 0.36; m.box(T(Vector3(0, y + 0.3 + sin(a) * 1.0 - 0.1, arch * (1.15 - cos(a) * 1.15)), Vector3(arch * (a - 0.1), 0, 0)), Vector3(0.62, 0.42, 0.46), GREY.lerp(DARKS, m.r(0, 0.7)), MB.STONE, 0.05)
	else: m.stone(Vector3(0.05, y, 0), Vector3(0.42, 0.24, 0.4), GREY, 9)
	return m
static func sign_(s: int) -> MB:
	var m := MB.new(s); m.tube([Vector3(0, -0.2, 0), Vector3(0.02, 1.6, 0)], [0.07, 0.055], OLD, MB.WOOD, 8, 0.05); m.box(T(Vector3(0.16, 1.32, 0.06), Vector3(0, 0, 0.05)), Vector3(0.95, 0.24, 0.05), OAK); m.box(T(Vector3(0.66, 1.345, 0.06), Vector3(0, 0, 0.05 + PI / 4)), Vector3(0.17, 0.17, 0.045), OAK); m.box(T(Vector3(-0.14, 1.0, 0.06), Vector3(0, 0, -0.06)), Vector3(0.8, 0.2, 0.05), OAK.darkened(0.15)); return m
static func boat(s: int) -> MB:   # along x
	var m := MB.new(s)
	for sg in [-1.0, 1.0]:
		for row in 4:
			var q := []; var rr := []
			for i in 11: var x := lerpf(-1.4, 1.4, i / 10.0); var w := sqrt(maxf(0, 1 - pow(absf(x) / 1.42, 2.6))); var t := row / 3.0; q.append(Vector3(x, 0.02 + t * 0.36 + pow(absf(x) / 1.4, 3) * 0.24, sg * (0.18 + 0.33 * t) * w)); rr.append(Vector2(0.092, 0.03))
			m.tube(q, rr, OAK.darkened(0.12 * row), MB.WOOD, 6, 0.0, Vector3.UP)
	m.tube([Vector3(-1.2, 0.03, 0), Vector3(0, 0.0, 0), Vector3(1.2, 0.03, 0)], [Vector2(0.05, 0.05), Vector2(0.06, 0.34), Vector2(0.05, 0.05)], OLD, MB.WOOD, 8, 0.0, Vector3.UP)
	for x in [-0.55, 0.5]: m.box(T(Vector3(x, 0.27, 0)), Vector3(0.22, 0.04, 0.84), OLD)
	m.tube([Vector3(-0.9, 0.36, 0.2), Vector3(1.3, 0.5, -0.35)], [0.022, 0.022], OLD, MB.WOOD, 5); m.box(T(Vector3(1.45, 0.51, -0.39), Vector3(0, 0.25, 0.06)), Vector3(0.5, 0.025, 0.13), OLD); return m

# ---------------------------------------------------------------- small plants (each one tuft; thousands are set out by the world)
static func grass(s: int) -> MB:   # 1 to 4: blades; 5: tall, gone to seed; 6: a low weed with broad leaves
	var m := MB.new(s); var mid := Color(0.5, 0.5, 0.5)
	if s == 5:
		for i in 5: var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); m.blade(d * m.r(0.01, 0.09), m.r(0.26, 0.42), d * m.r(0.08, 0.2), m.r(0.010, 0.015), mid, mid, 3, 1.0, Vector3(d.x * 0.25, 1, d.z * 0.25).normalized())
		for i in 3:
			var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); var h := m.r(0.42, 0.58); var top := d * m.r(0.07, 0.16) + Vector3(0, h, 0); m.blade(d * 0.02, h, Vector3(top.x, 0, top.z), 0.006, mid, Color(0.72, 0.62, 0.42), 3, 1.0, Vector3.UP)
			for j in 6: var y := j * 0.026; var sg := 1.0 if j % 2 else -1.0; m.leaf(top + Vector3(0, y - 0.10, 0) - d * 0.012 * (3 - j), d.cross(Vector3.UP) * sg * 0.030 + Vector3(0, 0.034, 0), d * 0.010 + Vector3(0, 0.004, 0), Color(0.82, 0.66, 0.40), 1.0, Vector3.UP)
		return m
	if s == 6:
		for i in 9: var a := TAU * i / 9 + m.r(-0.3, 0.3); var d := Vector3(cos(a), 0, sin(a)); var L := m.r(0.10, 0.20); m.leaf(d * 0.015 + Vector3(0, 0.01, 0), d * L + Vector3(0, L * m.r(0.25, 0.9), 0), d.cross(Vector3.UP) * L * 0.24, mid.lerp(Color(0.40, 0.55, 0.38), m.r(0, 1)), 0.55, (Vector3.UP + d * 0.4).normalized())
		return m
	for i in 8: var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); m.blade(d * m.r(0.01, 0.13), m.r(0.17, 0.40), d * m.r(0.04, 0.17), m.r(0.011, 0.019), Color(0.5, 0.5, 0.5), Color(0.5, 0.5, 0.5), 3, 1.0, Vector3(d.x * 0.25, 1, d.z * 0.25).normalized())
	return m
static func reed(s: int) -> MB:
	var m := MB.new(s)
	for i in 11: var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); m.blade(d * m.r(0.02, 0.18), m.r(0.75, 1.45), d * m.r(0.1, 0.5), m.r(0.016, 0.028), Color("3a4426"), Color("8b9150").lerp(Color("b39a58"), m.r(0, 0.7)), 5, 1.0, Vector3(d.x * 0.6, 0.8, d.z * 0.6).normalized())
	for i in 3:
		var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); var h := m.r(1.2, 1.6); var top := d * m.r(0.12, 0.25) + Vector3(0, h, 0); m.tube([d * 0.05, top * 0.6 + d * 0.0, top], [0.009, 0.008, 0.006], [Color("4d5a30", 0.0), Color("7b8348", 0.5), Color("8a8a50", 1.0)], MB.WOOD, 4); m.tube([top - Vector3(0, 0.02, 0), top + Vector3(0, 0.02, 0), top + Vector3(0, 0.17, 0), top + Vector3(0, 0.2, 0)], [0.01, 0.03, 0.03, 0.008], Color("6b4023"), MB.WOOD, 7)
	return m
static func fern(s: int) -> MB:
	var m := MB.new(s)
	for i in 9:
		var a := TAU * i / 9 + m.r(-0.3, 0.3); var d := Vector3(cos(a), 0, sin(a)); var L := m.r(0.42, 0.68); var side := d.cross(Vector3.UP)
		for j in 11:
			var t := (j + 1) / 11.0; var p := d * L * t + Vector3(0, L * 0.95 * sin(t * 2.2) * 0.62, 0); var w := 0.17 * sin(PI * minf(t * 0.85 + 0.15, 1.0)) + 0.015; var col := Color("2f4a2b").lerp(Color("6f9145"), t)
			for sg in [-1.0, 1.0]: m.leaf(p, side * sg * w + d * w * 0.35 - Vector3(0, w * 0.2, 0), d * 0.022, col, t * 0.8, (Vector3.UP + d * 0.4).normalized())
	return m
static func lily(s: int) -> MB:
	var m := MB.new(s)
	for i in 5:
		var a := TAU * i / 5 + m.r(-0.4, 0.4); var p := Vector3(cos(a), 0, sin(a)) * (m.r(0.25, 0.5) if i else 0.0); var R := m.r(0.14, 0.25); var turn := m.r(0, TAU); var col := m.shade(Color("4d7440").lerp(Color("7c8c45"), m.r(0, 0.6)), 0.1); col.a = 0.0; var k := m.v.size(); m.point(p + Vector3(0, 0.012, 0), Vector3.UP, col.darkened(0.12), Vector2.ZERO, 0); var rim := col.lightened(0.10); rim.a = 0
		for j in 15: var b := turn + 0.22 + (TAU - 0.44) * j / 14; m.point(p + Vector3(cos(b) * R, 0.018 + 0.012 * sin(b * 3), sin(b) * R), Vector3(cos(b) * 0.15, 1, sin(b) * 0.15), rim, Vector2.ZERO, 0)
		for j in 14: m.tri(k, k + 1 + j, k + 2 + j)
	if s % 2:
		for ring in 2:
			for i in 7: var a := TAU * i / 7 + ring * 0.4; var d := Vector3(cos(a), 0, sin(a)); m.leaf(Vector3(0.05, 0.03 + ring * 0.02, 0.05), d * (0.13 - ring * 0.04) + Vector3(0, 0.06 + ring * 0.05, 0), d.cross(Vector3.UP) * 0.035, Color("e9d3d6").lerp(Color("d98fa6"), ring * 0.5), 0.0, (d * 0.5 + Vector3.UP).normalized())
	return m
static func litter(s: int, col := ["", ""]) -> MB:   # one fallen leaf
	var m := MB.new(s); m.leaf(Vector3(0, 0.012, 0), Vector3(0.10, 0.02, 0), Vector3(0, 0.012, 0.028), Color(col[s % 2]) if col[0] else Color("7d4f2a") if s % 2 else Color("5f4a2a"), 0.0, Vector3.UP); return m
