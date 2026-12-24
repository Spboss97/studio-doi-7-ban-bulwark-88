extends RefCounted
## Things that only the fifth land has (the abbey where nobody may speak): the bell they wrapped in cloth so that it cannot answer, the stand of seven candles of which one never burns, and the great book whose mouth was sewn shut. world.gd finds them by their names, as in vat_c10.gd.

const KINDS := {
	"c05_bell": ["tall", Vector2(1.9, 0.95), Vector2.ZERO, [[Vector3(0.45, 0.55, 0.75), Color("ffc27a"), 1.2, 3.4, false]], 0],
	"c05_seven": ["tall", Vector2(0.45, 0), Vector2.ZERO, [[Vector3(0, 1.95, 0.1), Color("ffc27a"), 1.9, 5.2, true]], 0],
	"c05_book": ["old", Vector2(0.62, 0), Vector2.ZERO, [[Vector3(0.42, 1.35, 0.2), Color("ffc27a"), 1.0, 3.2, false]], 0]}
const STONE_ := Color("8e8d88"); const OAK := Color("55463a"); const IRON := Color("3c3a3a"); const LINEN := Color("b8b1a0"); const BRONZE := Color("8a6a3c"); const ROPE := Color("9a875f"); const HIDE := Color("4d2f28"); const PAGE := Color("cfc3a0")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(500 + i * 23 + kind.length())
	match kind:
		"c05_bell": _bell(m, i)
		"c05_seven": _seven(m, i)
		"c05_book": _book(m, i)
	for k in m.c.size(): if m.c[k].a < 0.02: m.c[k].a = 1.0      # leaves and blades leave alpha at nought, and that would shine
	return [m]

## The bell hangs in its frame, wound in linen and tied. Its tongue was taken out; it lies before it on a cushion.
static func _bell(m: MB, s: int) -> void:
	for g: float in [-1.0, 1.0]:
		m.box(T(V(g * 0.88, 0.06, 0)), V(0.20, 0.14, 1.02), OAK.darkened(0.25), MB.WOOD, 0.02); m.box(T(V(g * 0.88, 1.02, 0)), V(0.16, 1.84, 0.16), OAK, MB.WOOD, 0.018)
		for e: float in [-1.0, 1.0]: m.board(V(g * 0.88, 0.14, e * 0.42), V(g * 0.88, 0.92, e * 0.06), 0.09, 0.09, OAK.darkened(m.r(0.05, 0.2)), V(1, 0, 0))
		m.tube([V(g * 0.82, 1.42, 0), V(g * 0.70, 1.66, 0), V(g * 0.46, 1.83, 0)], [0.045, 0.050, 0.040], OAK.darkened(0.1), MB.WOOD, 8, 0.03)
		for y: float in [0.24, 1.72]: for e: float in [-1.0, 1.0]: Wares.pip(m, V(g * 0.88 + g * 0.082, y, e * 0.045), V(g, 0, 0), 0.017, IRON)
		m.tube([V(g * 1.10, 1.94, 0), V(g * 1.24, 1.97, 0), V(g * 1.33, 2.05, 0)], [0.080, 0.065, 0.030], OAK.darkened(0.15), MB.WOOD, 9, 0.03)
	m.box(T(V(0, 1.94, 0)), V(2.22, 0.18, 0.19), OAK.darkened(0.08), MB.WOOD, 0.02)
	for g: float in [-1.0, 1.0]: for k in 13: var u := -1.12 + k * 0.187; m.box(T(V(u, 2.145, g * 0.155), V(g * 0.60, 0, m.r(-0.02, 0.02))), V(0.18, 0.026, 0.37), Color("5b5a5c").darkened(m.r(0, 0.35)), MB.STONE, 0.005)
	m.tube([V(-1.24, 2.255, 0), V(0, 2.262, 0), V(1.24, 2.255, 0)], [0.040, 0.042, 0.040], Color("5b5a5c").darkened(0.2), MB.STONE, 8)
	for k in 5: m.tube(range(11).map(func(i): var a: float = TAU * i / 10.0; return V(-0.12 + 0.06 * k, 1.90 + cos(a) * 0.135, sin(a) * 0.125)), range(11).map(func(_i): return 0.017), ROPE, MB.STRAW, 5)
	for k in 5: var x := -0.12 + 0.06 * k; for g: float in [-1.0, 1.0]: m.tube([V(x, 1.80, g * 0.10), V(x * 0.75, 1.73, g * 0.06), V(x * 0.4, 1.66, g * 0.02)], [0.017, 0.017, 0.017], ROPE, MB.STRAW, 5)
	# the bell under its cloth: the shape shows through, the folds run down, the rim stands bare
	var prof := [[0.505, 0.62], [0.515, 0.655], [0.470, 0.73], [0.415, 0.86], [0.375, 1.05], [0.350, 1.25], [0.325, 1.42], [0.265, 1.54], [0.150, 1.61], [0.05, 1.63]]
	var R := func(y: float) -> float:
		for k in 9: if y <= prof[k + 1][1]: return lerpf(prof[k][0], prof[k + 1][0], clampf(inverse_lerp(prof[k][1], prof[k + 1][1], y), 0, 1))
		return 0.05
	for inner in 2: Wares.shell(m, func(u: float, w: float) -> Vector3: var q: Array = prof[roundi(w * 9)]; var a := u * TAU; var rr: float = q[0] - inner * 0.045; return V(cos(a) * rr, q[1] - inner * 0.02 * float(w > 0.5), sin(a) * rr), 36, 9, func(_u: float, w: float) -> Color: return BRONZE.lerp(Color("4f7f70"), 0.35).darkened(0.65 * inner + 0.15 * w), MB.METAL, Vector2(2, 1), V(0, 1.0, 0) if inner == 0 else V(0, 3.0, 0))
	m.tube(range(33).map(func(i): var a: float = TAU * i / 32.0; return V(cos(a) * 0.485, 0.622, sin(a) * 0.485)), range(33).map(func(_i): return 0.030), BRONZE, MB.METAL, 7)
	var ph := m.r(0, TAU); var fold := func(a: float, y: float) -> float: var low := smoothstep(1.55, 0.75, y); return 0.022 + low * (0.018 + 0.020 * sin(a * 9.0 + ph + 0.8 * sin(y * 4.0)) + 0.012 * sin(a * 17.0 - ph)) - 0.018 * (exp(-pow((y - 1.36) / 0.045, 2)) + exp(-pow((y - 0.98) / 0.05, 2)))
	Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; var low := 0.735 + 0.045 * sin(a * 3.0 + ph) + 0.022 * sin(a * 11.0); var y := lerpf(1.735, low, w); var rr: float = (R.call(minf(y, 1.62)) if w > 0.02 else 0.0) + fold.call(a, y); return V(cos(a) * rr, y, sin(a) * rr), 72, 26, func(u: float, w: float) -> Color: return LINEN.darkened(0.16 - 0.14 * sin(u * TAU * 9.0 + ph) + 0.26 * smoothstep(0.72, 1.0, w)), MB.CLOTH, Vector2(2.4, 1.2), V(0, 1.1, 0))
	for y: float in [1.375, 1.345, 0.995, 0.965]: m.tube(range(41).map(func(i): var a: float = TAU * i / 40.0; var rr: float = R.call(y) + maxf(fold.call(a, y), 0.012) + 0.010; return V(cos(a) * rr, y + 0.010 * sin(a * 2 + y * 9), sin(a) * rr)), range(41).map(func(_i): return 0.014), ROPE, MB.STRAW, 5)
	for k in 6: var a := TAU * k / 6.0 + 0.26; var p := []; for q in 5: var y := 1.36 - q * 0.0925; p.append(V(cos(a + 0.05 * sin(q * 2.0)), 0, sin(a + 0.05 * sin(q * 2.0))) * (R.call(y) + 0.060) + V(0, y, 0)); if q == 4: m.tube(p, [0.011, 0.011, 0.011, 0.011, 0.011], ROPE, MB.STRAW, 5)
	var kn := V(0.03, 1.36, R.call(1.36) + 0.045); m.ball(kn, V(0.034, 0.030, 0.026), ROPE, MB.STRAW, 8, 6); for g: float in [-1.0, 1.0]: m.tube([kn, kn + V(g * 0.05, -0.08, 0.03), kn + V(g * 0.045, -0.20, 0.045), kn + V(g * 0.07, -0.31, 0.050)], [0.012, 0.012, 0.011, 0.015], ROPE, MB.STRAW, 5)
	for k in 4: var x := -0.27 + 0.18 * k; var y := 1.19 + 0.035 * sin(k * 2.0 + s); var z := sqrt(maxf(pow(R.call(y) + 0.052, 2) - x * x, 0.0)); m.sheet(func(u: float, w: float) -> Vector3: return V(x + (u - 0.5) * 0.075, y + 0.10 - w * 0.22, z + 0.016 + 0.014 * w + 0.008 * sin(w * 6 + k)), 2, 5, Color("d9cfae"), MB.CLOTH, Vector2(0.08, 0.2), Vector3.BACK); m.ball(V(x, y + 0.085, z + 0.020), V(0.018, 0.018, 0.008), Color("7c2622"), MB.SKIN, 9, 5)      # vows on slips, sealed with wax
	# the tongue on its cushion
	m.box(T(V(0, 0.075, 0.42)), V(0.74, 0.15, 0.36), STONE_, MB.STONE, 0.02); Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; var b := PI * w; var c := V(signf(cos(a)) * pow(absf(cos(a)), 0.5) * sin(b), cos(b), signf(sin(a)) * pow(absf(sin(a)), 0.5) * sin(b)); return V(0, 0.200, 0.42) + V(c.x * 0.29, c.y * 0.055 * (1.0 - 0.45 * exp(-c.z * c.z * 9.0)), c.z * 0.145), 24, 10, Color("5c2a33"), MB.CLOTH, Vector2(0.8, 0.4), V(0, 0.2, 0.42))
	for g: float in [-1.0, 1.0]: for e: float in [-1.0, 1.0]: m.ball(V(g * 0.285, 0.198, 0.42 + e * 0.140), V(0.022, 0.022, 0.022), Color("b99a5a"), MB.CLOTH, 7, 5)
	m.tube([V(-0.26, 0.262, 0.41), V(-0.10, 0.258, 0.42), V(0.10, 0.262, 0.43), V(0.17, 0.268, 0.435), V(0.23, 0.268, 0.44), V(0.285, 0.262, 0.44)], [0.014, 0.018, 0.026, 0.052, 0.056, 0.018], IRON.lightened(0.08), MB.METAL, 10); m.tube(range(9).map(func(i): var a: float = TAU * i / 8.0; return V(-0.295 + cos(a) * 0.034, 0.262, 0.41 + sin(a) * 0.034)), range(9).map(func(_i): return 0.010), IRON, MB.METAL, 5)
	for g: float in [-1.0, 1.0]: Relics.candle(m, V(g * 0.52, 0.0, 0.46), 0.11 + 0.05 * float(g > 0), 0.036, g > 0)
	Wares.foot(m, 1.02, 0.56, 9, 12)

## A crown of iron on one leg. Six candles stand round it and burn; the seventh, in the middle, was never lit, and nobody says for whom it waits.
static func _seven(m: MB, _s: int) -> void:
	Relics.moulding(m, Vector3.ZERO, [Vector2(0.42, -0.04), Vector2(0.42, 0.06), Vector2(0.38, 0.10), Vector2(0.30, 0.115), Vector2(0.28, 0.20), Vector2(0.22, 0.235), Vector2(0.05, 0.24)], STONE_, 8, 0.02)
	for k in 3: var a := TAU * k / 3.0 + 0.5; var d := V(cos(a), 0, sin(a)); m.tube([d * 0.05 + V(0, 0.62, 0), d * 0.12 + V(0, 0.42, 0), d * 0.22 + V(0, 0.30, 0), d * 0.30 + V(0, 0.255, 0), d * 0.345 + V(0, 0.275, 0), d * 0.335 + V(0, 0.315, 0)], [0.016, 0.018, 0.020, 0.022, 0.018, 0.012], IRON, MB.METAL, 7)
	var stem := []; var th := []; for k in 21: var t := k / 20.0; stem.append(V(0, 0.22 + 1.36 * t, 0)); th.append(0.024 + 0.022 * exp(-pow((t - 0.32) / 0.025, 2)) + 0.028 * exp(-pow((t - 0.62) / 0.03, 2)) + 0.022 * exp(-pow((t - 0.93) / 0.03, 2)))
	m.tube(stem, th, IRON.lightened(0.04), MB.METAL, 10); m.tube(range(25).map(func(i): var t: float = i / 24.0; var a := t * TAU * 4.0; return V(cos(a) * 0.030, 0.72 + 0.32 * t, sin(a) * 0.030)), range(25).map(func(_i): return 0.007), BRONZE, MB.METAL, 4)
	for hoop in [[1.60, 0.44, 0.016], [1.36, 0.27, 0.011]]: m.tube(range(37).map(func(i): var a: float = TAU * i / 36.0; return V(cos(a) * hoop[1], hoop[0], sin(a) * hoop[1])), range(37).map(func(_i): return Vector2(hoop[2], hoop[2] * 1.8)), IRON, MB.METAL, 7, 0.0, V(1, 0, 0))
	for k in 24: var a := TAU * k / 24.0; m.tube([V(cos(a) * 0.44, 1.615, sin(a) * 0.44), V(cos(a) * 0.45, 1.655, sin(a) * 0.45), V(cos(a) * 0.455, 1.69, sin(a) * 0.455)], [0.012, 0.014, 0.002], IRON.lightened(0.05), MB.METAL, 5)      # a crown of small thorns
	for k in 7:
		var mid := k == 6; var a := TAU * k / 6.0 + 0.26; var d := V(cos(a), 0, sin(a)); var p := V(0, 1.86, 0) if mid else d * 0.44 + V(0, 1.655, 0)
		if mid: m.tube([V(0, 1.56, 0), V(0, 1.70, 0), V(0, 1.82, 0)], [0.020, 0.030, 0.016], IRON, MB.METAL, 9)
		else:
			var path := range(13).map(func(i): var t: float = i / 12.0; return d * (0.44 * sin(t * PI / 2)) + V(0, 1.12 + 0.48 * (1.0 - cos(t * PI / 2)) - 0.07 * sin(t * PI), 0)); m.tube(path, path.map(func(_p): return 0.0145), IRON, MB.METAL, 7); m.ball(path[7], V(0.025, 0.025, 0.025), BRONZE, MB.METAL, 9, 6)
			m.tube(range(12).map(func(i): var b: float = i * 0.55; var r: float = 0.058 * (1 - i / 14.0); return path[4] + d * (0.055 - cos(b) * r) + V(0, -0.060 + sin(b) * r, 0)), range(12).map(func(i): return 0.0085 - 0.0004 * i), IRON, MB.METAL, 5)
		Wares.turned(m, p, [Vector2(0.012, -0.03), Vector2(0.030, -0.010), Vector2(0.075, 0.012), Vector2(0.088, 0.030), Vector2(0.082, 0.032), Vector2(0.050, 0.016), Vector2(0.0, 0.014)], IRON.lerp(BRONZE, 0.35), MB.METAL, 14); Relics.candle(m, p + V(0, 0.014, 0), 0.30 if mid else m.r(0.10, 0.24), 0.040 if mid else 0.034, not mid)
		if mid:      # a black ribbon round the seventh
			m.tube(range(11).map(func(i): var b: float = TAU * i / 10.0; return p + V(cos(b) * 0.043, 0.16, sin(b) * 0.043)), range(11).map(func(_i): return 0.009), Color("2b2a30"), MB.CLOTH, 5)
			for g: float in [-1.0, 1.0]: m.sheet(func(u: float, w: float) -> Vector3: return p + V(g * (0.012 + 0.05 * w) + (u - 0.5) * 0.034, 0.155 - w * 0.36, 0.050 + 0.055 * minf(w * 4.0, 1.0) + 0.012 * sin(w * 7.0 + g)), 2, 9, Color("2b2a30"), MB.CLOTH, Vector2(0.05, 0.3), Vector3.BACK)
			continue
		for q in 3: var b := m.r(0, TAU); var e := V(cos(b), 0, sin(b)); var L := m.r(0.05, 0.19); m.tube([p + e * 0.070 + V(0, 0.028, 0), p + e * 0.092 + V(0, 0.022, 0), p + e * 0.090 + V(0, 0.022 - L * 0.6, 0), p + e * 0.089 + V(0, 0.022 - L, 0)], [0.011, 0.012, 0.0095, 0.004], Color("d8cba8"), MB.SKIN, 5)
	for k in 9: var a := TAU * k / 9.0 + m.r(-0.2, 0.2); var d := V(cos(a), 0, sin(a)); m.ball(d * m.r(0.20, 0.36) + V(0, 0.112, 0), V(0.040, 0.010, 0.036) * m.r(0.6, 1.2), Color("d8cba8"), MB.SKIN, 8, 4)      # wax that dripped on the foot
	for k in 4: var a := TAU * k / 4.0 + 0.2; Relics.candle(m, V(cos(a) * 0.50, 0.0, sin(a) * 0.50), m.r(0.05, 0.12), 0.032, k % 2 == 0)
	Relics.foot(m, 0.44, 12, false)

## A desk of stone with a kneeling board. The book on it is as wide as an arm is long; red thread runs through both its sides, and a chain holds it.
static func _book(m: MB, s: int) -> void:
	Relics.moulding(m, Vector3.ZERO, [Vector2(0.44, -0.04), Vector2(0.44, 0.09), Vector2(0.40, 0.13), Vector2(0.27, 0.16), Vector2(0.21, 0.24), Vector2(0.185, 0.34)], STONE_, 8, 0.015); Relics.drum(m, V(0, 0, -0.02), 0.32, 0.80, 0.180, STONE_, 10); Relics.moulding(m, V(0, 0, -0.02), [Vector2(0.18, 0.78), Vector2(0.21, 0.81), Vector2(0.20, 0.84), Vector2(0.27, 0.93), Vector2(0.31, 0.97), Vector2(0.05, 0.98)], STONE_, 8, 0.015); for k in 8: Relics.acanthus(m, V(0, 0.76, -0.02), TAU * k / 8.0, 0.19, 0.17, 0.11, STONE_)
	var t := T(V(0, 1.06, 0.0), V(0.50, 0, 0)); m.box(t, V(1.02, 0.075, 0.70), STONE_.lightened(0.05), MB.STONE, 0.014); m.box(t * T(V(0, 0.065, 0.335)), V(1.02, 0.075, 0.045), STONE_, MB.STONE, 0.012)      # the desk, its lower edge to +z
	var b := t * T(V(0, 0.050, -0.01)); m.box(b, V(0.88, 0.018, 0.56), HIDE, MB.LEATHER, 0.006); m.box(b * T(V(0, 0.010, 0)), V(0.06, 0.030, 0.55), HIDE.darkened(0.2), MB.LEATHER, 0.008)
	for g: float in [-1.0, 1.0]:      # both halves of the leaves swell to the fold
		var top := func(u: float, w: float) -> Vector3: return b * V(g * (0.012 + 0.405 * u), 0.016 + 0.058 * pow(sin(PI * clampf(0.10 + 0.90 * (1.0 - u), 0.0, 1.0)), 0.8) + 0.012, lerpf(-0.255, 0.255, w))
		m.sheet(top, 14, 8, func(u: float, w: float) -> Color: return PAGE.darkened(0.30 * smoothstep(0.14, 0.0, u) + 0.12 * smoothstep(0.85, 1.0, maxf(u, absf(w - 0.5) * 2.0))), MB.CLOTH, Vector2(0.4, 0.5), b.basis.y)
		for e: float in [0.0, 1.0]: for q in 5: var f := q / 5.0; m.tube(range(9).map(func(i): var p: Vector3 = top.call(i / 8.0, e); return p - b.basis.y * (p - b * V(0, 0.010, 0)).dot(b.basis.y) * f), range(9).map(func(_i): return 0.0068), PAGE.darkened(0.15 + 0.12 * (q % 2)), MB.CLOTH, 4)
		for q in 4: m.box(b * T(V(g * 0.420, 0.014 + 0.009 * q, 0)), V(0.008, 0.007, 0.51), PAGE.darkened(0.15 + 0.12 * (q % 2)), MB.CLOTH, 0.001)
		for line in 9: var w := 0.14 + 0.085 * line; var from_ := 0.16; while from_ < 0.86: var L := m.r(0.05, 0.13); var p0: Vector3 = top.call(from_, w); var p1: Vector3 = top.call(minf(from_ + L, 0.90), w); m.tube([p0 + b.basis.y * 0.0015, p1 + b.basis.y * 0.0015], [Vector2(0.0050, 0.0012), Vector2(0.0050, 0.0012)], Color("2e251f"), MB.CLOTH, 4, 0.0, b.basis.z, false); from_ += L + 0.035
		for e: float in [-1.0, 1.0]: m.box(b * T(V(g * 0.415, 0.006, e * 0.255)), V(0.060, 0.026, 0.060), BRONZE, MB.METAL, 0.006)
	for k in 9:      # the thread: over the fold from page to page, crossed, pulled tight
		var z := -0.225 + 0.056 * k; var hop := func(z0: float, z1: float) -> Array: return range(9).map(func(i): var f: float = i / 8.0; return b * V(lerpf(-0.125, 0.125, f), 0.088 + 0.018 * sin(f * PI), lerpf(z0, z1, f)))
		m.tube(hop.call(z, z + 0.050), range(9).map(func(_i): return 0.0062), Color("9c2a24"), MB.STRAW, 5); m.tube(hop.call(z + 0.050, z), range(9).map(func(_i): return 0.0062), Color("85221e"), MB.STRAW, 5); for g: float in [-1.0, 1.0]: m.ball(b * V(g * 0.127, 0.086, z), V(0.010, 0.006, 0.010), Color("3a1512"), MB.LEATHER, 6, 4)
	var nd := b * V(0.13, 0.090, 0.255); m.tube([nd, nd + V(0.03, -0.07, 0.09), nd + V(0.035, -0.20, 0.11), nd + V(0.02, -0.33, 0.10)], [0.006, 0.006, 0.006, 0.006], Color("9c2a24"), MB.STRAW, 5); m.tube([nd + V(0.02, -0.33, 0.10), nd + V(0.018, -0.45, 0.10)], [0.007, 0.001], Color("c8c8c0"), MB.METAL, 6)      # the needle still hangs on it
	var ch := []; for k in 23: var f := k / 22.0; ch.append(V(-0.45, 1.09, 0.17).lerp(V(-0.30, 0.13, 0.27), f) + V(-0.10 * sin(f * PI), -0.05 * sin(f * PI), 0.03 * sin(f * PI)))
	for k in 22: var p: Vector3 = (ch[k] + ch[k + 1]) / 2; var d: Vector3 = (ch[k + 1] - ch[k]).normalized(); var x := (V(0, 0, 1) if k % 2 else V(1, 0, 0)); x = (x - d * d.dot(x)).normalized(); m.tube(range(9).map(func(i): var a: float = TAU * i / 8.0; return p + d * cos(a) * 0.031 + x * sin(a) * 0.017), range(9).map(func(_i): return 0.0055), IRON.lightened(0.06), MB.METAL, 4)
	Relics.candle(m, t * V(0.445, 0.038, -0.22), 0.13, 0.034, true); Relics.candle(m, t * V(-0.450, 0.038, -0.24), 0.07, 0.036, false)
	m.box(T(V(0, 0.115, 0.70)), V(0.84, 0.05, 0.27), OAK, MB.WOOD, 0.012); for g: float in [-1.0, 1.0]: m.box(T(V(g * 0.34, 0.045, 0.70)), V(0.07, 0.10, 0.24), OAK.darkened(0.2), MB.WOOD, 0.01); m.ball(V(g * 0.17, 0.142, 0.70), V(0.085, 0.006, 0.085), OAK.darkened(0.35), MB.LEATHER, 12, 4)      # hollows of many knees
	Relics.foot(m, 0.46, 12, false)
