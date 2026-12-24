extends RefCounted
## Things that only the tenth land has (the isle of Avalon, where the old kings lie). world.gd finds them by their names: c10_NAME lives in vat_c10.gd, so nobody has to change a list.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c10_font": ["clean", Vector2(0.82, 0), Vector2.ZERO, [[Vector3(0, 1.35, 0), Color("a9d8ff"), 1.5, 4.5, false]], 0],
	"c10_bell": ["low", Vector2(1.05, 0), Vector2(0, 0.1), [], 0],
	"c10_barge": ["low", Vector2(4.6, 1.5), Vector2.ZERO, [[Vector3(2.0, 1.25, 0), Color("bfe0ff"), 1.6, 5.0, false]], 1]}
const SILVER := Color("aeb6c0"); const MARBLE := Color("b9bcc4"); const MOON := Color("bfe6ff"); const BLUE := Color("33476e"); const GOLD := Color("c9a55a"); const PALE := Color("d6d9de")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(900 + i * 23 + kind.length())
	match kind:
		"c10_font": _font(m, i)
		"c10_bell": _bell(m, i)
		"c10_barge": _barge(m, i)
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
