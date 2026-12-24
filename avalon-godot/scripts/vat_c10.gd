extends RefCounted
## Things that only the tenth land has (the isle of Avalon, where the old kings lie). world.gd finds them by their names: c10_NAME lives in vat_c10.gd, so nobody has to change a list.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c10_font": ["clean", Vector2(0.82, 0), Vector2.ZERO, [[Vector3(0, 1.35, 0), Color("a9d8ff"), 1.5, 4.5, false]], 0],
	"c10_bell": ["low", Vector2(1.05, 0), Vector2(0, 0.1), [], 0],
	"c10_barge": ["low", Vector2(4.6, 1.5), Vector2.ZERO, [[Vector3(2.0, 1.25, 0), Color("bfe0ff"), 1.6, 5.0, false]], 1],
	"c10_mirror": ["clean", Vector2(1.30, 0.46), Vector2.ZERO, [], 0],
	"c10_kneeler": ["clean", Vector2(0.50, 0), Vector2(0, 0.04), [], 0],
	"c10_lamp": ["clean", Vector2(0.30, 0), Vector2.ZERO, [[Vector3(0, 1.22, 0), Color("bfe0ff"), 1.7, 5.0, false]], 0],
	"c10_lamp_low": ["clean", Vector2(0.30, 0), Vector2.ZERO, [[Vector3(0, 1.16, 0), Color("8fb4e6"), 0.55, 2.8, false]], 0],
	"c10_lamp_out": ["clean", Vector2(0.30, 0), Vector2.ZERO, [], 0],
	"c10_stump": ["low", Vector2(1.18, 0), Vector2.ZERO, [], 0]}
const SILVER := Color("aeb6c0"); const MARBLE := Color("b9bcc4"); const MOON := Color("bfe6ff"); const BLUE := Color("33476e"); const GOLD := Color("c9a55a"); const PALE := Color("d6d9de")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(900 + i * 23 + kind.length())
	match kind:
		"c10_font": _font(m, i)
		"c10_bell": _bell(m, i)
		"c10_barge": _barge(m, i)
		"c10_mirror": _mirror(m, i)
		"c10_kneeler": _kneeler(m, i)
		"c10_lamp": _lamp(m, i, 2)
		"c10_lamp_low": _lamp(m, i, 1)
		"c10_lamp_out": _lamp(m, i, 0)
		"c10_stump": _stump(m, i)
	return [m]

## A basin of white stone on eight sides; the water in it holds the light of the moon by day as well.
static func _font(m: MB, s: int) -> void:
	for q in [[0.80, 0.0, 0.15], [0.62, 0.15, 0.29]]: Relics.moulding(m, V(0, 0, 0), [V(q[0], q[1] - 0.05, 0), V(q[0], q[2] - 0.03, 0), V(q[0] - 0.03, q[2], 0), V(0.05, q[2], 0)].map(func(p): return Vector2(p.x, p.y)), MARBLE, 8, 0.02)
	Relics.moulding(m, V(0, 0, 0), [Vector2(0.36, 0.28), Vector2(0.34, 0.36), Vector2(0.21, 0.44), Vector2(0.17, 0.58), Vector2(0.23, 0.63), Vector2(0.17, 0.68), Vector2(0.21, 0.78), Vector2(0.36, 0.86), Vector2(0.58, 0.94), Vector2(0.68, 1.04), Vector2(0.70, 1.14), Vector2(0.74, 1.16), Vector2(0.74, 1.21), Vector2(0.71, 1.23), Vector2(0.62, 1.23), Vector2(0.60, 1.20), Vector2(0.58, 1.08), Vector2(0.45, 1.02), Vector2(0.03, 1.00)], MARBLE, 40)
	for k in 8: var a := TAU * k / 8.0; Relics.acanthus(m, V(0, 0.70, 0), a, 0.20, 0.22, 0.13, MARBLE)
	for k in 16: var a := TAU * (k + 0.5) / 16.0; m.ball(V(cos(a) * 0.695, 1.09, sin(a) * 0.695), V(0.030, 0.030, 0.030), SILVER, MB.METAL, 8, 5)      # beads of silver under the rim
	m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; return V(cos(a) * 0.60 * v, 1.165 + 0.006 * sin(v * 16.0) * v, sin(a) * 0.60 * v), 28, 7, func(_u: float, v: float) -> Color: return Props.glow(MOON.lerp(Color("4f8fc0"), smoothstep(0.1, 1.0, v)), 0.075 - 0.05 * v), MB.SKIN)
	for k in 9: var a := m.r(0, TAU); var d := m.r(0.15, 0.52); var p := V(cos(a) * d, 1.182, sin(a) * d); m.ball(p, V(0.045, 0.006, 0.028), Color("e9d6df"), MB.CLOTH, 7, 4, Basis.from_euler(V(m.r(-0.1, 0.1), m.r(0, TAU), 0)))      # petals that fell in
	var wall := func(a: float, y: float) -> Vector3: var r := 0.80 if y < 0.13 else 0.63 if y < 0.28 else lerpf(0.36, 0.20, clampf((y - 0.3) / 0.2, 0, 1)) if y < 0.75 else lerpf(0.22, 0.75, clampf((y - 0.75) / 0.35, 0, 1)); return V(cos(a) * r, y, sin(a) * r)
	Relics.ivy(m, wall, 0.7 + s * 2.0, 1.14, 0.9, 34); Relics.foot(m, 0.82, 16, false)
	if s == 1: m.tube([V(0.30, 1.18, 0.1), V(0.52, 1.26, 0.16), V(0.80, 1.22, 0.24)], [0.013, 0.013, 0.011], SILVER, MB.METAL, 7); m.ball(V(0.27, 1.17, 0.09), V(0.055, 0.030, 0.055), SILVER, MB.METAL, 10, 6)      # a ladle that somebody left

## One of the nine bells: it fell, split, and the grass has begun to take it. Its letters still answer.
static func _bell(m: MB, s: int) -> void:
	var lean := T(V(0.0, 0.50, 0.0), V(-1.10, 0.35 - s * 0.9, 0.10)) * T(V(0, -0.62, 0)); m.at = lean; var prof := [[0.98, 0.0], [1.00, 0.05], [0.93, 0.13], [0.82, 0.24], [0.73, 0.42], [0.67, 0.66], [0.63, 0.90], [0.60, 1.08], [0.52, 1.21], [0.36, 1.29], [0.12, 1.33], [0.02, 1.335]]; var N := 44; var split := 9
	var R := func(y: float) -> float:
		for k in prof.size() - 1: if y <= prof[k + 1][1]: return lerpf(prof[k][0], prof[k + 1][0], inverse_lerp(prof[k][1], prof[k + 1][1], y))
		return 0.02
	var at := func(i: int, j: int, inner: float) -> Vector3:
		var gap := maxf(0.0, 1.0 - float(i) / 6.0) * 0.085; var d := j - split; var a := TAU * j / N; if absi(d) <= 1 and i < 6: a = TAU * split / N + (0.02 + gap + 0.03 * Relics.nz(V(i * 2.1, 3, 1))) * (1.0 if d >= 0 else -1.0)      # the crack: both lips stand apart at the rim
		var r: float = prof[i][0] - inner * 0.06; return V(cos(a) * r, prof[i][1] - inner * 0.02 * float(i > 7), sin(a) * r)
	var tarnish := func(i: int, j: int) -> Color: var a := TAU * j / N; var n := Relics.nz(V(cos(a) * 2.2, prof[i][1] * 2.4, sin(a) * 2.2)); return SILVER.lerp(Color("4a5560"), smoothstep(-0.35, 0.45, n) * 0.85).lerp(Color("5f8f86"), smoothstep(0.15, 0.6, -n) * 0.7) * Color(1, 1, 1) * (1.12 if i in [1, 7] else 1.0)
	for inner in [0.0, 1.0]:
		var k0 := m.v.size()
		for i in prof.size():
			for j in N + 1:
				var p: Vector3 = at.call(i, j % N, inner); var n := V(p.x, 0.0, p.z).normalized(); var up: float = (prof[maxi(i - 1, 0)][0] - prof[mini(i + 1, prof.size() - 1)][0]) / maxf(prof[mini(i + 1, prof.size() - 1)][1] - prof[maxi(i - 1, 0)][1], 0.01); n = (n + V(0, clampf(up, -3, 6), 0)).normalized(); var c: Color = tarnish.call(i, j % N); c.a = 1.0
				m.point(p, n if inner == 0.0 else -n, c if inner == 0.0 else Relics.dim(c, 0.42), Vector2(prof[i][1] * 1.3, float(j) / N * 5.0), MB.METAL)
		for i in prof.size() - 1: for j in N: if not (j == split and i < 5): var a := k0 + i * (N + 1) + j; var b := a + N + 1; m.tri(a, a + 1, b); m.tri(a + 1, b + 1, b)
	var lip := []; for j in range(split + 1, split + N): lip.append((at.call(0, j % N, 0.0) + at.call(0, j % N, 1.0)) * 0.5)
	m.tube(lip, lip.map(func(_p): return 0.034), Relics.dim(SILVER, 1.1), MB.METAL, 6)
	for y: float in [0.30, 0.55, 0.96, 1.05]:
		var ring := []
		for j in 47: var a := TAU * (split + 1.2 + j * (N - 2.4) / 46.0) / N; ring.append(V(cos(a), 0, sin(a)) * (R.call(y) + 0.004) + V(0, y, 0))
		m.tube(ring, ring.map(func(_p): return 0.014), SILVER, MB.METAL, 5)
	for n in 22:      # the band of letters: strokes that glow like embers of the moon
		var a0 := TAU * (split + 2.2 + n * (N - 4.4) / 21.0) / N; var strokes: Array = [[[0, 0, 0, 1], [0, 1, 1, 0.6]], [[0, 0, 1, 1], [1, 0, 0, 1]], [[0, 0, 0, 1], [1, 0, 1, 1], [0, 0.5, 1, 0.5]], [[0.5, 0, 0.5, 1], [0, 0.7, 0.5, 1], [1, 0.7, 0.5, 1]]][m.rng.randi() % 4]
		for q in strokes:
			var pts := []
			for e in 3: var t := e / 2.0; var y := 0.68 + 0.17 * lerpf(q[1], q[3], t); var a := a0 + (lerpf(q[0], q[2], t) - 0.5) * 0.12; pts.append(V(cos(a), 0, sin(a)) * (R.call(y) + 0.008) + V(0, y, 0))
			m.tube(pts, [0.009, 0.012, 0.009], Props.glow(MOON, 0.14), MB.STONE, 5)
	for a: float in [0.0, PI / 2]:
		var c := []
		for k in 9: var t := PI * k / 8.0; c.append(Basis(Vector3.UP, a) * V(cos(t) * 0.15, 1.31 + 0.21 * sin(t), 0))
		m.tube(c, c.map(func(_p): return 0.036), SILVER, MB.METAL, 7)      # the crown that held it to its beam
	m.tube([V(0, 1.22, 0), V(0.10, 0.70, 0.05), V(0.20, 0.10, 0.12)], [0.022, 0.026, 0.040], Color("5a5f66"), MB.METAL, 7); m.ball(V(0.22, 0.02, 0.13), V(0.12, 0.13, 0.12), Color("5a5f66"), MB.METAL, 12, 8); m.at = Transform3D.IDENTITY
	for k in 3: var a := 1.9 * k + 0.5 + s; m.stone(V(cos(a) * 1.0, 0.05, sin(a) * 1.0), V(m.r(0.2, 0.34), m.r(0.14, 0.22), m.r(0.16, 0.26)), Props.GREY, 9)
	Relics.foot(m, 0.92, 30, false)

## The boat that brings a king over: he lies under his cloth with his sword, and a lamp burns before him.
static func _barge(m: MB, s: int) -> void:
	Shore.hull(m, 5.0, 0.86, 0.52, BLUE, false, 7); for x in 7: m.board(V(-1.75 + x * 0.56, 0.30, -0.60 + 0.02 * x), V(-1.75 + x * 0.56, 0.30, 0.60 - 0.02 * x), 0.50, 0.035, Color("84817c").darkened(m.r(0, 0.16)))
	for e in [[2.36, 1.0], [-2.30, -1.0]]:      # both ends rise into the neck of a swan
		var neck := []; var th := []; for k in 9: var t := k / 8.0; neck.append(V(e[0] + e[1] * (0.30 * sin(t * PI) - 0.16 * t), 0.52 + 0.98 * t, 0)); th.append(lerpf(0.105, 0.052, t))
		m.tube(neck, th, PALE, MB.WOOD, 9); var top: Vector3 = neck[8]; m.ball(top + V(e[1] * 0.07, 0.03, 0), V(0.115, 0.075, 0.065), PALE, MB.WOOD, 11, 7); m.tube([top + V(e[1] * 0.15, 0.015, 0), top + V(e[1] * 0.29, -0.035, 0)], [0.036, 0.010], GOLD, MB.METAL, 7); for z: float in [-1.0, 1.0]: m.ball(top + V(e[1] * 0.10, 0.055, z * 0.056), V(0.014, 0.014, 0.010), Color("1c1e24"), MB.METAL, 6, 4)
	Relics.block(m, T(V(-0.15, 0.50, 0)), V(2.35, 0.36, 0.78), MARBLE)
	var body := func(u: float, v: float) -> float: var x := (u - 0.5) * 2.6; var w := absf(v - 0.5) * 2.0; var hill := 0.20 * exp(-pow((x + 0.62) / 0.30, 2)) + 0.17 * exp(-pow((x + 0.15) / 0.36, 2)) + 0.12 * exp(-pow((x - 0.5) / 0.55, 2)) + 0.16 * exp(-pow((x - 0.98) / 0.09, 2)); return hill * maxf(0.0, 1.0 - pow(w * 1.75, 2.0))
	m.sheet(func(u: float, v: float) -> Vector3:      # the pall: over him, over the edge, down in folds
		var w := (v - 0.5) * 2.0; var x := (u - 0.5) * 2.42 - 0.02; var drop := maxf(absf(w) - 0.62, 0.0) / 0.38; var fold := sin(u * 34.0 + s * 2.0) * 0.026 * drop; return V(x, 0.70 + body.call(u, v) - 0.40 * drop - 0.015 * drop * sin(u * 21.0), signf(w) * (minf(absf(w), 0.62) * 0.66 + 0.035 * drop + fold)), 64, 30, func(u: float, v: float) -> Color: var w := absf(v - 0.5) * 2.0; return GOLD if w > 0.94 or absf(u - 0.5) > 0.485 else (PALE if absf(w - 0.86) < 0.018 or (w < 0.05 and u > 0.52) else BLUE.lerp(Color("5a6f9c"), 0.25 + 0.2 * sin(u * 34.0 + v * 6.0))), MB.CLOTH, Vector2(3.2, 1.5))
	var head := V(-1.02, 0.80, 0); m.ball(V(-1.10, 0.735, 0), V(0.23, 0.065, 0.27), PALE, MB.CLOTH, 14, 7); m.ball(head, V(0.125, 0.115, 0.100), MARBLE, MB.STONE, 16, 10); m.ball(head + V(0.02, 0.10, 0), V(0.022, 0.036, 0.018), MARBLE, MB.STONE, 7, 5)      # he is of stone: nobody knows now which king it was
	var band := []; for k in 15: var a := TAU * k / 14.0; band.append(head + V(-0.055, sin(a) * 0.118, cos(a) * 0.106)); if k % 2 == 0 and sin(a) > -0.5: m.tube([band[-1], band[-1] + V(-0.085, sin(a) * 0.02, cos(a) * 0.02)], [0.014, 0.004], GOLD, MB.METAL, 5)
	m.tube(band, band.map(func(_p): return 0.013), GOLD, MB.METAL, 6); m.at = T(V(1.02, 0.905, 0.0), V(0, 0, PI / 2)) * T(Vector3.ZERO, V(0, PI / 2, 0)); Relics.blade_(m, Transform3D.IDENTITY, 0.98, 0.036, SILVER, Color("3b2f2a"), GOLD); m.at = Transform3D.IDENTITY
	for z: float in [-1.0, 1.0]: m.ball(V(-0.20, 0.915, z * 0.055), V(0.060, 0.030, 0.045), MARBLE, MB.STONE, 9, 6)
	for k in 26: var x := m.r(-1.2, 1.1); var z := m.r(0.42, 0.60) * (1.0 if k % 2 else -1.0); m.ball(V(x, 0.345 + 0.02 * m.r(0, 1), z), V(0.055, 0.030, 0.055) * m.r(0.7, 1.2), [Color("e6dfe6"), Color("c9b3d6"), Color("f0ead2")][k % 3], MB.CLOTH, 7, 4); m.blade(V(x, 0.32, z), 0.10, V(m.r(-0.06, 0.06), 0, m.r(-0.06, 0.06)), 0.012, Color("39502f"), Color("6d8a52"), 2, 0.0); for q in range(maxi(m.c.size() - 24, 0), m.c.size()): m.c[q].a = 1.0
	m.tube([V(1.72, 0.32, 0), V(1.74, 0.95, 0), V(1.86, 1.30, 0), V(2.0, 1.32, 0)], [0.030, 0.024, 0.020, 0.016], SILVER, MB.METAL, 7); m.ball(V(2.0, 1.13, 0), V(0.085, 0.115, 0.085), Props.glow(MOON, 0.55), MB.SKIN, 12, 8); for k in 6: var a := TAU * k / 6.0; m.tube([V(2.0, 1.27, 0), V(2.0 + cos(a) * 0.10, 1.20, sin(a) * 0.10), V(2.0 + cos(a) * 0.10, 1.05, sin(a) * 0.10), V(2.0, 0.99, 0)], [0.009, 0.009, 0.009, 0.009], SILVER, MB.METAL, 5)

## A suit of plates in the pose J (pel waist chest neck head, k f e h with R or L), K times as big. bare: without its helm.
static func _suit(m: MB, J: Dictionary, K: float, steel: Color, stuff := MB.METAL, bare := false) -> void:
	for q in J: J[q] *= K
	var D := func(k: float) -> Color: return Relics.dim(steel, k)
	m.tube([J.pel - V(0, 0.05, 0), J.waist, J.chest - V(0, 0.03, 0), J.chest + V(0, 0.10, 0), J.neck], [Vector2(0.175, 0.135) * K, Vector2(0.145, 0.120) * K, Vector2(0.205, 0.165) * K, Vector2(0.195, 0.140) * K, Vector2(0.085, 0.085) * K], [D.call(0.75), D.call(0.85), D.call(1.0), D.call(1.1), D.call(0.8)], stuff, 18, 0.0, V(1, 0, 0), not bare)
	for y in 3:
		var ring := []
		for i in 15: var a := -1.9 + 3.8 * i / 14.0; ring.append(J.waist.lerp(J.chest, 0.05 + 0.24 * y) + V(sin(a) * (0.152 + 0.018 * y), -0.02 * cos(a), cos(a) * (0.124 + 0.015 * y)) * K)
		m.tube(ring, ring.map(func(_p): return 0.009 * K), D.call(1.2), stuff, 5)      # hoops of the belly plates
	for sg: float in [-1.0, 1.0]:
		var side := "R" if sg < 0 else "L"; var hip: Vector3 = J.pel + V(sg * 0.10, -0.03, 0) * K; var kn: Vector3 = J["k" + side]; var ft: Vector3 = J["f" + side]; var sh: Vector3 = J.chest + V(sg * 0.235, 0.09, 0.0) * K; var el: Vector3 = J["e" + side]; var hd: Vector3 = J["h" + side]
		m.tube([hip, hip.lerp(kn, 0.4), kn], [0.098 * K, 0.092 * K, 0.066 * K], D.call(0.9), stuff, 12); m.tube([kn, kn.lerp(ft, 0.35), kn.lerp(ft, 0.92)], [0.064 * K, 0.074 * K, 0.050 * K], D.call(0.95), stuff, 12); m.ball(kn + V(0, 0, 0.012), Vector3.ONE * 0.084 * K, D.call(1.15), stuff, 12, 8)
		var toe := V(0, 0, 1) if ft.z > -0.3 * K else V(0, -0.5, -0.4); m.tube([ft - toe * 0.07 + V(0, 0.02, 0), ft + toe * 0.07, ft + toe * 0.20 - V(0, 0.02, 0)], [0.062 * K, Vector2(0.066, 0.052) * K, Vector2(0.034, 0.020) * K], D.call(0.9), stuff, 10, 0.0, V(1, 0, 0))
		m.tube([sh, sh.lerp(el, 0.5), el], [0.070 * K, 0.064 * K, 0.052 * K], D.call(0.72), stuff, 10); m.tube([el, el.lerp(hd, 0.35), hd], [0.054 * K, 0.062 * K, 0.040 * K], D.call(1.0), stuff, 11); m.ball(el, Vector3.ONE * 0.070 * K, D.call(1.15), stuff, 10, 7); m.ball(hd, V(0.052, 0.050, 0.058) * K, D.call(0.85), stuff, 10, 6)
		for k in 3: m.ball(sh + V(sg * (0.018 + 0.030 * k), 0.035 - 0.052 * k, 0) * K, V(0.122 - 0.010 * k, 0.070, 0.132 - 0.008 * k) * K, D.call(1.2 - 0.13 * k), stuff, 14, 7, Basis.from_euler(V(0, 0, -sg * (0.35 + 0.22 * k))))
		m.sheet(func(u: float, v: float) -> Vector3: var a := sg * lerpf(0.35, 1.9, u); return hip.lerp(kn, 0.62 * v) + V(sin(a) * (0.125 + 0.03 * v), 0.03, cos(a) * (0.125 + 0.03 * v)) * K, 8, 4, func(_u: float, v: float) -> Color: return D.call(0.8 + 0.3 * absf(sin(v * 9.0))), stuff, Vector2(0.4, 0.3), V(sg, 0, 0.6))      # tassets over the thigh

const KNEELS := {"pel": Vector3(0, 0.50, -0.06), "waist": Vector3(0, 0.65, -0.03), "chest": Vector3(0, 0.90, 0.05), "neck": Vector3(0, 1.08, 0.12), "head": Vector3(0, 1.17, 0.23), "kR": Vector3(-0.19, 0.09, 0.14), "fR": Vector3(-0.17, 0.08, -0.36), "kL": Vector3(0.19, 0.54, 0.30), "fL": Vector3(0.19, 0.05, 0.30), "eR": Vector3(-0.35, 0.80, 0.22), "hR": Vector3(-0.05, 0.93, 0.45), "eL": Vector3(0.35, 0.80, 0.22), "hL": Vector3(0.05, 0.87, 0.45)}
const STANDS := {"pel": Vector3(0, 0.92, 0), "waist": Vector3(0, 1.06, 0.02), "chest": Vector3(0, 1.30, 0.03), "neck": Vector3(0, 1.50, 0.03), "head": Vector3(0, 1.62, 0.05), "kR": Vector3(-0.17, 0.50, 0.04), "fR": Vector3(-0.21, 0.05, 0.02), "kL": Vector3(0.17, 0.50, 0.04), "fL": Vector3(0.21, 0.05, 0.02), "eR": Vector3(-0.36, 1.10, 0.06), "hR": Vector3(-0.04, 1.02, 0.24), "eL": Vector3(0.36, 1.10, 0.06), "hL": Vector3(0.04, 0.96, 0.24)}
static func _cloak(m: MB, J: Dictionary, K: float, col: Color, s: int) -> void:
	var nape: Vector3 = J.chest + V(0, 0.17, -0.10) * K
	m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * 2.0; var fold := sin(x * 8.0 + 1.0 + s) * 0.030 * (0.3 + v); return V(x * lerpf(0.21, 0.44, v) * K, lerpf(nape.y, 0.035 + 0.05 * absf(sin(x * 6.0 + s * 2.0)), v), nape.z - 0.05 - 0.36 * sin(v * 1.45) + 0.12 * x * x + fold), 30, 16, func(u: float, v: float) -> Color: return Relics.dim(col, 0.80 + 0.24 * sin((u - 0.5) * 16.0 + 1.0 + s)).lerp(Color("8f98a2"), smoothstep(0.55, 1.0, v) * 0.45), MB.CLOTH, Vector2(1.5, 2.0), V(0, 0, -1))

## Armour that went on kneeling after whoever wore it had gone. 0: it leans on its sword. 1: the helm lies before its knee, and white flowers stand where the head was.
static func _kneeler(m: MB, s: int) -> void:
	var K := 1.24; var J := KNEELS.duplicate(); var bare := s % 2 == 1; var steel := SILVER.lerp(Color("7f8b99"), 0.35); _suit(m, J, K, steel, MB.METAL, bare); _cloak(m, J, K, BLUE if not bare else Color("5a3550"), s)
	Relics.moulding(m, V(0, 0, 0.05), [Vector2(0.62, -0.08), Vector2(0.62, 0.03), Vector2(0.59, 0.055), Vector2(0.03, 0.055)], MARBLE, 8, 0.02)      # the slab he knelt down on
	if bare:
		var nk: Vector3 = J.neck; m.ball(nk + V(0, 0.000, 0), V(0.078, 0.02, 0.078) * K, Color("0d0f14"), MB.LEATHER, 12, 5); var ring := []; for i in 17: var a := TAU * i / 16; ring.append(nk + V(cos(a) * 0.090, 0.012 + 0.012 * sin(a), sin(a) * 0.090) * K)
		m.tube(ring, ring.map(func(_p): return 0.015), Relics.dim(steel, 1.25), MB.METAL, 6)
		for k in 11:      # stalks out of the collar, each with a flower of five leaves
			var a := k * 2.4; var out := V(cos(a), 0, sin(a)); var top := nk + out * m.r(0.05, 0.19) + V(0, m.r(0.13, 0.34), 0.02); m.tube([nk + out * 0.03 - V(0, 0.03, 0), nk.lerp(top, 0.55) + out * 0.02, top], [0.008, 0.007, 0.005], Color("5f7d62"), MB.SKIN, 4)
			for p in 5: var b := TAU * p / 5.0 + a; m.ball(top + V(cos(b) * 0.026, 0.008, sin(b) * 0.026), V(0.024, 0.008, 0.015), Props.glow(Color("eef2fb"), 0.05), MB.SKIN, 6, 4, Basis(Vector3.UP, -b))
			m.ball(top + V(0, 0.014, 0), V(0.011, 0.009, 0.011), GOLD, MB.SKIN, 6, 4)
			if k % 2 == 0: m.ball(nk.lerp(top, 0.5) + out * 0.035, V(0.034, 0.006, 0.014), Color("6f9070"), MB.SKIN, 6, 4, Basis(Vector3.UP, -a) * Basis(Vector3.BACK, 0.5))
		Relics.helm(m, T(V(-0.22, 0.17, 0.62), V(0.35, 0.5, 0.25)), 1.18 * K, steel); J.hR = J.hR
	else:
		var hq := T(J.head, V(0.55, 0.0, 0)); Relics.helm(m, hq, 1.18 * K, steel)
		for k in 5: var f := k / 4.0; m.tube([hq * V(0, 0.19 - 0.05 * f, 0.04 - 0.16 * f), hq * V(m.r(-0.02, 0.02), 0.31 - 0.10 * f, -0.04 - 0.22 * f), hq * V(m.r(-0.03, 0.03), 0.28 - 0.26 * f, -0.14 - 0.26 * f)], [0.020, 0.032, 0.004], PALE.lerp(BLUE, 0.25), MB.CLOTH, 6)
	m.at = T(V(0, 0.02, 0.60)); Relics.blade_(m, Transform3D.IDENTITY, 1.06, 0.052, SILVER, Color("3b2f2a"), GOLD); m.at = Transform3D.IDENTITY
	for k in 16: var a := m.r(0, TAU); var d := m.r(0.35, 0.75); m.ball(V(cos(a) * d, 0.062 if d < 0.58 else 0.03, 0.05 + sin(a) * d), V(0.040, 0.005, 0.024), Color("eadde4"), MB.CLOTH, 6, 4, Basis(Vector3.UP, m.r(0, TAU)))      # petals
	for k in 9: var a := TAU * k / 9.0 + 0.2; m.stone(V(cos(a) * 0.70, 0.01, 0.05 + sin(a) * 0.70), V(0.08, 0.05, 0.07) * m.r(0.6, 1.4), MARBLE.darkened(0.15), 7)
	Relics.foot(m, 0.74, 16, false)

## A tall mirror that broke, and still holds the knight who stood before it last: 0 upright with his sword, 1 on his knee.
static func _mirror(m: MB, s: int) -> void:
	for q in [[0.08, 0.24, 1.36, 0.50], [0.24, 0.10, 1.20, 0.38]]: Relics.block(m, T(V(0, q[0], 0)), V(q[2], q[1], q[3]), MARBLE, 4, 0.012, 0.03, 3)
	var W := 0.50; var y0 := 0.28; var y1 := 1.62; var arc := []; arc.append(V(-W, y0, 0)); for k in 6: arc.append(V(-W, lerpf(y0, y1, (k + 1) / 6.0), 0))
	for k in range(1, 15): var a := PI - PI * k / 14.0; arc.append(V(cos(a) * W, y1 + sin(a) * W * 1.18, 0))
	for k in 6: arc.append(V(W, lerpf(y1, y0, (k + 1) / 6.0), 0))
	m.tube(arc, arc.map(func(_p): return Vector2(0.060, 0.085)), Relics.dim(SILVER, 0.85), MB.METAL, 10, 0.0, V(0, 0, 1)); m.tube(arc.map(func(p): return V(p.x * 0.90, y0 + (p.y - y0) * 0.965, 0.062)), arc.map(func(_p): return 0.016), GOLD, MB.METAL, 6); m.tube(arc.map(func(p): return V(p.x * 1.07, y0 + (p.y - y0) * 1.022, 0.055)), arc.map(func(_p): return 0.014), Relics.dim(SILVER, 1.25), MB.METAL, 5)
	for sg: float in [-1.0, 1.0]:      # vines of silver climb the frame, with leaves
		var vine := []; for k in 26: var t := k / 25.0; var a := t * 15.0 + sg; vine.append(V(sg * (W + cos(a) * 0.085), lerpf(y0, y1 + 0.12, t), sin(a) * 0.105))
		m.tube(vine, vine.map(func(_p): return 0.013), Relics.dim(SILVER, 1.1), MB.METAL, 5)
		for k in range(2, 25, 2): var p: Vector3 = vine[k]; m.ball(p + V(sg * 0.035, 0.02, 0.012), V(0.044, 0.010, 0.022), Relics.dim(SILVER, 1.2), MB.METAL, 7, 4, Basis.from_euler(V(0.5, 0, sg * 0.7)))
		m.ball(V(sg * W, y0 + 0.03, 0), V(0.105, 0.075, 0.125), Relics.dim(SILVER, 0.95), MB.METAL, 12, 7)
	var top := y1 + W * 1.18; m.ball(V(0, top + 0.11, 0.01), V(0.075, 0.085, 0.060), Props.glow(MOON, 0.16), MB.SKIN, 12, 8)
	for k in 7: var a := lerpf(-1.25, 1.25, k / 6.0); m.tube([V(sin(a) * 0.07, top + 0.06, 0), V(sin(a) * 0.15, top + 0.09 + cos(a) * 0.11, 0.01), V(sin(a) * 0.20, top + 0.10 + cos(a) * 0.20, 0.0)], [0.020, 0.016, 0.004], Relics.dim(SILVER, 1.1), MB.METAL, 5)
	var half := func(y: float) -> float: return W if y < y1 else W * sqrt(maxf(0.0, 1.0 - pow((y - y1) / (W * 1.18), 2)))
	m.sheet(func(u: float, v: float) -> Vector3: var y := lerpf(y0, top, v); return V((u - 0.5) * 2.0 * half.call(y), y, -0.045), 8, 20, Color("4d443c"), MB.WOOD, Vector2(1.0, 0.6), V(0, 0, -1))
	var hit := V([0.24, -0.22][s % 2], [1.72, 1.42][s % 2], 0)      # where the blow fell
	m.sheet(func(u: float, v: float) -> Vector3: var y := lerpf(y0, top, v); return V((u - 0.5) * 2.0 * half.call(y), y, 0.0), 22, 36, func(u: float, v: float) -> Color:      # dusk stands in the glass, though there is none outside
		var x := u - 0.5; var band := smoothstep(0.05, 0.0, absf(fposmod(x * 0.9 + v * 1.6 + s * 0.3, 0.75) - 0.2) - 0.05); return Props.glow(Color("152238").lerp(Color("4a6f9c"), smoothstep(0.0, 1.0, v) * 0.75).lerp(Color("a9cdea"), band * 0.35), 0.075 + 0.05 * v), MB.METAL, Vector2(1, 1), V(0, 0, 1))
	var ghost := Props.glow(Color("4d6f97"), 0.045); var J := (STANDS if s % 2 == 0 else KNEELS).duplicate(); var K := 0.98 if s % 2 == 0 else 1.16; m.at = Transform3D(Basis.from_scale(V(1, 1, 0.12)), V(0, y0 + 0.05, 0.010)); _suit(m, J, K, ghost, MB.LEATHER)
	var hq := T(J.head, V(0.0 if s % 2 == 0 else 0.35, 0, 0)); Relics.helm(m, hq, 1.15 * K, ghost); for sg: float in [-1.0, 1.0]: m.ball(hq * (V(sg * 0.045, 0.034, 0.16) * 1.15 * K), V(0.020, 0.008, 0.02), Props.glow(Color("e8f6ff"), 0.55), MB.LEATHER, 7, 4)      # he looks back
	m.at = Transform3D(Basis.from_scale(V(1, 1, 0.12)), V(0, y0 + 0.05, 0.030)); var tip: float = J.hL.y - 0.02; m.tube([V(0, 0.03, 0.2), V(0, 0.10, 0.2), V(0, tip, 0.2)], [0.004, 0.030, 0.034], Props.glow(Color("8fb0d0"), 0.10), MB.LEATHER, 6); m.tube([V(-0.14, tip, 0.22), V(0.14, tip, 0.22)], [0.020, 0.020], ghost, MB.LEATHER, 6); m.at = Transform3D.IDENTITY
	for k in 9:      # cracks run from there to the frame
		var a := TAU * k / 9.0 + m.r(-0.2, 0.2); var pts := [hit + V(0, 0, 0.042)]; var d := V(cos(a), sin(a), 0)
		for j in 8:
			var p: Vector3 = pts[-1] + (d + V(m.r(-0.35, 0.35), m.r(-0.35, 0.35), 0)) * 0.14
			if absf(p.x) > half.call(p.y) - 0.03 or p.y < y0 + 0.03 or p.y > top - 0.03: break
			pts.append(p)
		if pts.size() > 1: m.tube(pts, pts.map(func(_p): return Vector2(0.0055, 0.004)), Props.glow(Color("b9cfe0"), 0.05), MB.LEATHER, 4)
	for k in 4:      # pieces are gone: one sees the wood behind
		var a := 0.5 + k * 1.7; var b := a + m.r(0.5, 0.8); var p := hit + V(cos(a), sin(a), 0) * m.r(0.12, 0.22); var q := hit + V(cos(b), sin(b), 0) * m.r(0.10, 0.20); var pts := [hit, p, q].map(func(w): return V(clampf(w.x, -half.call(w.y) + 0.05, half.call(w.y) - 0.05), w.y, 0.046)); m.face(pts, V(0, 0, 1), Color("1a1512"), MB.WOOD); m.tube([pts[1], pts[2]], [0.005, 0.005], Color("dfeefa"), MB.LEATHER, 4)
	for k in 10:      # they lie before it and hold a little of the sky
		var c := V(m.r(-0.62, 0.62), 0.035, m.r(0.34, 0.80)); var a := m.r(0, TAU); var L := m.r(0.05, 0.13); var tilt := Basis.from_euler(V(m.r(-0.35, 0.35), a, m.r(-0.35, 0.35))); var pts := [c + tilt * V(-L, 0, -L * 0.4), c + tilt * V(L * 0.9, 0, -L * 0.5), c + tilt * V(L * 0.1, 0, L)]
		m.face(pts, V(0, 1, 0), Props.glow(Color("3f6186"), 0.05), MB.METAL); m.tube(pts + [pts[0]], [0.004, 0.004, 0.004, 0.004], Color("dcecf8"), MB.LEATHER, 4)
	Relics.foot(m, 0.66, 14, true)

## A lamp of stone with a cage of silver. lit: 2 it burns, 1 it is almost out, 0 it is dark and a bird has nested in it.
static func _lamp(m: MB, s: int, lit: int) -> void:
	Relics.moulding(m, V(0, 0, 0), [Vector2(0.34, -0.06), Vector2(0.34, 0.10), Vector2(0.31, 0.13), Vector2(0.25, 0.15), Vector2(0.22, 0.21), Vector2(0.13, 0.27), Vector2(0.105, 0.50), Vector2(0.12, 0.54), Vector2(0.10, 0.58), Vector2(0.105, 0.80), Vector2(0.17, 0.90), Vector2(0.27, 0.95), Vector2(0.29, 1.00), Vector2(0.27, 1.03), Vector2(0.03, 1.03)], MARBLE, 8, 0.014)
	for k in 4: Relics.acanthus(m, V(0, 0.80, 0), TAU * k / 4.0 + PI / 4, 0.11, 0.15, 0.10, MARBLE)
	for k in 8:      # the cage
		var a := TAU * (k + 0.5) / 8.0; var d := V(cos(a), 0, sin(a)); m.tube([d * 0.215 + V(0, 1.02, 0), d * 0.230 + V(0, 1.14, 0), d * 0.215 + V(0, 1.34, 0), d * 0.13 + V(0, 1.50, 0)], [0.012, 0.010, 0.010, 0.013], SILVER, MB.METAL, 5)
		var e := V(cos(a + TAU / 8), 0, sin(a + TAU / 8)); m.tube([d * 0.226 + V(0, 1.12, 0), (d + e) * 0.5 * 0.226 + V(0, 1.20, 0), e * 0.226 + V(0, 1.12, 0)], [0.007, 0.007, 0.007], SILVER, MB.METAL, 4)
	Relics.moulding(m, V(0, 0, 0), [Vector2(0.03, 1.48), Vector2(0.17, 1.48), Vector2(0.185, 1.505), Vector2(0.14, 1.55), Vector2(0.075, 1.62), Vector2(0.040, 1.70), Vector2(0.050, 1.73), Vector2(0.02, 1.80), Vector2(0.004, 1.86)], MARBLE.darkened(0.08), 8, 0.014)
	m.ball(V(0, 1.05, 0), V(0.13, 0.035, 0.13), Relics.dim(SILVER, 0.7), MB.METAL, 14, 6)
	if lit > 0:
		var k := 1.0 if lit == 2 else 0.45; m.ball(V(0, 1.10 + 0.06 * k, 0), V(0.105 * k + 0.01, 0.140 * k, 0.105 * k + 0.01), Props.glow(MOON if lit == 2 else Color("86a9d8"), 0.62 if lit == 2 else 0.30), MB.SKIN, 14, 10); m.tube([V(0, 1.15, 0), V(0.012, 1.18 + 0.08 * k, 0), V(-0.008, 1.20 + 0.15 * k, 0.005)], [0.045 * k, 0.026 * k, 0.002], Props.glow(Color("e9f7ff"), 0.6 if lit == 2 else 0.25), MB.SKIN, 8)
	else:
		for k in 30: var a := m.r(0, TAU); var r := m.r(0.10, 0.15); var b := a + m.r(0.5, 1.2); m.tube([V(cos(a) * r, 1.07 + m.r(0, 0.05), sin(a) * r), V(cos((a + b) / 2) * r * 1.12, 1.08 + m.r(0, 0.06), sin((a + b) / 2) * r * 1.12), V(cos(b) * r, 1.07 + m.r(0, 0.05), sin(b) * r)], [0.006, 0.007, 0.004], m.shade(Color("7d6a4e"), 0.25), MB.STRAW, 4)
		for k in 3: m.ball(V(0.045 * cos(k * 2.1), 1.095, 0.045 * sin(k * 2.1)), V(0.026, 0.034, 0.026), Color("a9c6cf"), MB.LEATHER, 9, 6, Basis.from_euler(V(0.6, k * 2.0, 0)))
		for k in 5: var a := k * 1.3 + 0.4; m.ball(V(cos(a) * 0.15, 1.49, sin(a) * 0.15), V(0.045, 0.02, 0.045), Color("26282d"), MB.LEATHER, 8, 4)      # soot
	var wall := func(a: float, y: float) -> Vector3: var r := 0.32 if y < 0.12 else lerpf(0.24, 0.12, clampf((y - 0.15) / 0.15, 0, 1)) if y < 0.8 else lerpf(0.12, 0.29, clampf((y - 0.8) / 0.18, 0, 1)); return V(cos(a) * r, y, sin(a) * r)
	Relics.ivy(m, wall, 0.4 + s * 2.3, [1.0, 0.7, 0.45][lit], 0.8, [26, 18, 10][lit]); Relics.foot(m, 0.38, 10, false)

## What is left of the first apple tree: a shell of bark as wide as a room, open to the south. The silver tree came up out of its heart.
static func _stump(m: MB, s: int) -> void:
	var BARK_ := Color("6f655a"); var HEART := Color("a08a6c"); var N := 72; var open := 0.95; var o := V(3.0 + s * 7.0, 1.0, 2.0)
	var high := func(a: float) -> float: var b := absf(wrapf(a, -PI, PI)); return (0.22 + 0.98 * smoothstep(open - 0.25, 2.4, b)) * (1.0 + 0.30 * Relics.nz(V(cos(a) * 3.0, sin(a) * 3.0, 4.0) + o) + 0.16 * absf(sin(a * 11.0 + 1.0)))
	var rad := func(a: float, h: float) -> float: return lerpf(1.42, 1.10, pow(clampf(h, 0, 1), 0.45)) * (1.0 + 0.07 * sin(a * 7.0 + h) * (1.2 - h) + 0.035 * sin(a * 19.0 + h * 4.0) + 0.05 * Relics.nz(V(cos(a) * 2.2, h * 3.0, sin(a) * 2.2) + o))
	var ang := func(j: int) -> float: return lerpf(open, TAU - open, float(j) / N)
	for side in 2:      # its outside, then the hollow
		var k0 := m.v.size(); var rows := 9; var at := func(i: int, j: int) -> Vector3: var a: float = ang.call(j); var h := i / float(rows); var r: float = rad.call(a, h) - (0.0 if side == 0 else lerpf(0.26, 0.09, h)); return V(sin(a) * r, lerpf(-0.12, high.call(a), h), cos(a) * r)
		for i in rows + 1:
			for j in N + 1:
				var p: Vector3 = at.call(i, j); var n: Vector3 = (at.call(mini(i + 1, rows), j) - at.call(maxi(i - 1, 0), j)).cross(at.call(i, mini(j + 1, N)) - at.call(i, maxi(j - 1, 0))).normalized(); if n.dot(V(p.x, 0, p.z)) * (1.0 if side == 0 else -1.0) < 0: n = -n
				var c: Color = Relics.dim(BARK_, 0.72 + 0.45 * i / rows + 0.16 * sin(ang.call(j) * 19.0)) if side == 0 else Relics.dim(HEART, 0.30 + 0.62 * i / rows); m.point(p, n, c, Vector2(float(i) / rows * 1.2, float(j) / N * 7.0), MB.BARK if side == 0 else MB.WOOD)
		for i in rows: for j in N: var a := k0 + i * (N + 1) + j; var b := a + N + 1; m.tri(a, a + 1, b); m.tri(a + 1, b + 1, b)
	var lip := []; var th := []; for j in N + 1: var a: float = ang.call(j); var r: float = rad.call(a, 1.0) - 0.045; lip.append(V(sin(a) * r, high.call(a) - 0.01, cos(a) * r)); th.append(Vector2(0.062, 0.040))
	m.tube(lip, th, Relics.dim(HEART, 0.95), MB.WOOD, 6, 0.10, V(0, 1, 0))
	for sg: float in [-1.0, 1.0]: var a := sg * open; var r: float = rad.call(a, 0.0) - 0.12; m.tube([V(sin(a) * r, -0.10, cos(a) * r), V(sin(a) * (r - 0.02), 0.12, cos(a) * (r - 0.02)), V(sin(a) * (r - 0.12), high.call(a), cos(a) * (r - 0.12))], [0.17, 0.13, 0.06], Relics.dim(BARK_, 0.9), MB.BARK, 9, 0.10)
	for k in 11:      # its roots reach out farther than its crown did
		var a := lerpf(open + 0.05, TAU - open - 0.05, k / 10.0) + m.r(-0.06, 0.06); var d := V(sin(a), 0, cos(a)); var e := V(d.z, 0, -d.x) * m.r(-0.35, 0.35); var L := m.r(0.75, 1.15); m.tube([d * 1.22 + V(0, 0.34, 0), d * 1.42 + V(0, 0.15, 0), d * (1.42 + L * 0.35) + e * 0.35 + V(0, 0.085, 0), d * (1.42 + L * 0.7) + e * 0.9 + V(0, 0.030, 0), d * (1.42 + L) + e * 1.1 - V(0, 0.09, 0)], [0.20, 0.155, 0.105, 0.065, 0.03], Relics.dim(BARK_, m.r(0.85, 1.05)), MB.BARK, 9, 0.12)
	for k in 26: var a := m.r(open + 0.2, TAU - open - 0.2); var h := m.r(0.10, 0.75); var r: float = rad.call(a, h) + 0.005; m.ball(V(sin(a) * r, high.call(a) * h, cos(a) * r), V(m.r(0.06, 0.13), m.r(0.03, 0.06), 0.03), Color("6f8a6a").lerp(Color("9fb0a0"), m.r(0, 1)), MB.STRAW, 7, 4, Basis(Vector3.UP, a))      # moss
	for k in 5:      # and one twig of it is green
		var a := PI + 0.9 + k * 0.05; var r: float = rad.call(a, 1.0) - 0.04; var p := V(sin(a) * r, high.call(a), cos(a) * r); var top := p + V(m.r(-0.14, 0.14), m.r(0.22, 0.48), m.r(-0.12, 0.12)); m.tube([p, p.lerp(top, 0.5) + V(0.02, 0.02, 0), top], [0.016, 0.011, 0.005], Color("8d8374"), MB.BARK, 5)
		for j in 5: var t := 0.35 + 0.16 * j; var b := j * 2.4 + k; m.ball(p.lerp(top, t) + V(cos(b) * 0.045, 0.01, sin(b) * 0.045), V(0.045, 0.006, 0.020), Color("b9d3b6"), MB.SKIN, 6, 4, Basis.from_euler(V(0, -b, 0.35)))
	Relics.foot(m, 1.62, 26, false)
