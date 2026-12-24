extends RefCounted
## Things that only the eighth land has (Camlann, the field of the last battle, under the ice). world.gd finds them by their names: c08_NAME lives here.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c08_drum": ["low", Vector2(2.5, 1.15), Vector2.ZERO, [], 0],
	"c08_knight": ["low", Vector2(0.74, 0), Vector2.ZERO, [], 0],
	"c08_mammoth": ["low", Vector2(2.5, 2.7), Vector2(0, 0.85), [], 0]}
const ICE := Color("a9d3e6"); const STEEL := Color("77838f"); const TIMBER := Color("5d4a3a"); const IRON := Color("4a4d52"); const GOLD := Color("b8924a"); const HIDE := Color("c9b48e"); const RED := Color("7d2a28"); const BLUE := Color("35476a"); const BONE := Color("cfc6ae"); const TUSK := Color("e0d6bb"); const ROPE := Color("8f7a55")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(800 + i * 31 + kind.length()); var l := MB.new(840 + i * 17)
	match kind:
		"c08_drum": _drum(m, l, i)
		"c08_knight": _knight(m, l, i)
		"c08_mammoth": _mammoth(m, l, i)
	return [m, l]

static func _ice(m: MB, p: Vector3, top: Vector3, w: float, k := 0.0) -> void: Relics.crystal(m, p, top, w, Props.glow(ICE.lerp(Color("5f9cc0"), k), 0.10), 5, MB.LEATHER)
static func _drip(m: MB, p: Vector3, long: float) -> void: m.tube([p + V(0, 0.02, 0), p - V(0, long * 0.35, 0), p - V(0, long, 0)], [long * 0.11 + 0.008, long * 0.07 + 0.004, 0.002], Props.glow(ICE.lightened(0.15), 0.12), MB.LEATHER, 5)      # an icicle
static func _stones(m: MB, R: float, n: int) -> void:
	for i in n: var a := i * 2.4 + 0.7; m.stone(V(cos(a) * R, 0.02, sin(a) * R) * m.r(0.85, 1.15), V(0.15, 0.10, 0.13) * m.r(0.6, 1.4), Color("6c7680"), 8)
static func _wrap(m: MB, p: Vector3, d: Vector3, R: float, n: int, col := ROPE) -> void:      # rope wound n times about something that runs along d
	var x := d.cross(V(0.31, 0.2, 0.93)).normalized(); var y := d.cross(x).normalized(); var pts := []
	for i in n * 10 + 1: var a := TAU * i / 10.0; pts.append(p + (x * cos(a) + y * sin(a)) * R + d * (0.036 * (i / 10.0 - n / 2.0)))
	m.tube(pts, pts.map(func(_q): return 0.019), col, MB.STRAW, 5)

## The war drum of the brigade of ice. Its drummer froze in the middle of the call; nobody has struck it since.
static func _drum(m: MB, l: MB, s: int) -> void:
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]: m.tube([V(x * 1.10, -0.15, z * 0.66), V(x * 1.06, 1.0, z * 0.36), V(x * 1.02, 2.20, z * 0.05)], [Vector2(0.088, 0.075), Vector2(0.080, 0.068), Vector2(0.070, 0.060)], m.shade(TIMBER, 0.1), MB.WOOD, 8, 0.05); m.tube([V(x * 1.10, -0.05, z * 0.66), V(x * 1.095, 0.14, z * 0.62)], [0.118, 0.110], IRON, MB.METAL, 9)
		m.board(V(x * 1.09, 0.52, -0.60), V(x * 1.09, 0.52, 0.60), 0.12, 0.09, Relics.dim(TIMBER, 0.92)); _wrap(m, V(x * 1.02, 2.10, 0), V(0, 1, 0), 0.165, 5); m.tube([V(x * 0.74, 1.24, 0), V(x * 1.10, 1.24, 0)], [0.062, 0.062], IRON, MB.METAL, 9); m.board(V(x * 1.06, 1.24, -0.38), V(x * 1.06, 1.24, 0.38), 0.13, 0.10, Relics.dim(TIMBER, 1.08)); m.ball(V(x * 1.15, 1.24, 0), V(0.05, 0.095, 0.095), IRON, MB.METAL, 10, 6)
		m.tube([V(x * 1.30, 2.24, 0), V(x * 1.52, 2.27, 0.02), V(x * 1.68, 2.42, 0.03), V(x * 1.72, 2.66, 0.02), V(x * 1.64, 2.86, 0)], [0.085, 0.078, 0.060, 0.036, 0.006], [Relics.dim(TUSK, 0.8), TUSK, TUSK, Relics.dim(TUSK, 0.95), Relics.dim(TUSK, 0.7)], MB.SKIN, 10, 0.02); m.tube([V(x * 1.26, 2.235, 0), V(x * 1.35, 2.245, 0)], [0.100, 0.096], GOLD, MB.METAL, 10)      # a horn at each end of the beam
	m.tube([V(-1.32, 2.24, 0), V(-0.5, 2.27, 0), V(0.5, 2.265, 0), V(1.32, 2.24, 0)], [Vector2(0.095, 0.085), Vector2(0.10, 0.09), Vector2(0.10, 0.09), Vector2(0.095, 0.085)], TIMBER, MB.WOOD, 9, 0.05); m.board(V(-1.0, 0.30, -0.62), V(1.0, 0.34, -0.62), 0.12, 0.08, Relics.dim(TIMBER, 0.9))
	# the drum lies with its axis along z and looks a little up
	m.at = T(V(0, 1.24, 0), V(-0.20, 0, 0.05)); var N := 60; var prof := [[-0.40, 0.76], [-0.37, 0.78], [-0.22, 0.835], [0.0, 0.86], [0.22, 0.835], [0.37, 0.78], [0.40, 0.76]]
	Relics.skin(m, 6, N, func(i: int, j: int) -> Vector3: var a := TAU * j / N; var r: float = prof[i][1] - (0.014 if j % 5 == 0 else 0.0); return V(cos(a) * r, sin(a) * r, prof[i][0]), func(i: int, j: int) -> Color: return Relics.dim((RED if (j / 5) % 2 else BLUE).lerp(TIMBER, 0.22 + 0.4 * smoothstep(0.1, 0.6, Relics.nz(V(j * 0.4, i * 0.7, s * 9.0)))), 0.45 if j % 5 == 0 else 1.0), MB.WOOD)
	for z: float in [-0.385, 0.385, -0.13, 0.13]:
		var edge := absf(z) > 0.3; var R := 0.785 if edge else 0.862; var ring := []; for j in 41: var a := TAU * j / 40; ring.append(V(cos(a) * R, sin(a) * R, z))
		m.tube(ring, ring.map(func(_p): return Vector2(0.026, 0.040) if edge else Vector2(0.013, 0.024)), IRON if edge else GOLD, MB.METAL, 6, 0.03, V(1, 0, 0), false)
		if edge: for j in 24: var a := TAU * (j + 0.5) / 24; m.ball(V(cos(a) * 0.80, sin(a) * 0.80, z + signf(z) * 0.018), Vector3.ONE * 0.022, GOLD, MB.METAL, 6, 4)
	var lace := []; for j in 49: var a := TAU * j / 48; lace.append(V(cos(a) * 0.872, sin(a) * 0.872, 0.33 if j % 2 else -0.33) * V(0.96, 0.96, 1)); if j < 48: var b := TAU * (j + 0.5) / 48; lace.append(V(cos(b) * 0.880, sin(b) * 0.880, 0))
	m.tube(lace, lace.map(func(_p): return 0.012), ROPE, MB.STRAW, 5, 0.0, V(0, 0, 1), false)
	for side: float in [1.0, -1.0]:      # the two skins; that of the second drum has burst
		var burst := s % 2 == 1 and side > 0; var a0 := 0.55; var a1 := TAU - 0.35 if burst else a0 + TAU
		m.sheet(func(u: float, v: float) -> Vector3: var a := lerpf(a0, a1, u); var tear := 0.10 * absf(sin(v * 17.0)) * float(burst and (u < 0.01 or u > 0.99)); var r := 0.765 * maxf(v, 0.02); return V(cos(a + tear) * r, sin(a + tear) * r, side * (0.402 - 0.030 * (1.0 - v * v)) + 0.10 * float(burst) * (1.0 - v) * -side), 56, 12, func(u: float, v: float) -> Color:
			var a := lerpf(a0, a1, u); var n := Relics.nz(V(cos(a) * v * 3.0, sin(a) * v * 3.0, 4.0 + s)); var c := HIDE.lerp(Color("9b8262"), smoothstep(-0.1, 0.6, n) * 0.7).lerp(Color("e4ddcc"), 0.5 * (1.0 - smoothstep(0.0, 0.45, v))); return c.lerp(RED, 0.8) if absf(v - 0.80) < 0.045 else c, MB.LEATHER, Vector2(3, 1.4), V(0, 0, side))
		if burst: m.ball(V(0, 0, 0.12), V(0.72, 0.72, 0.03), Color("15100d"), MB.LEATHER, 20, 5); for q in 3: var a := 0.40 - q * 0.26; m.tube([V(cos(a) * 0.74, sin(a) * 0.74, 0.40), V(cos(a) * 0.58, sin(a) * 0.55, 0.50), V(cos(a) * 0.50, sin(a) * 0.40 - 0.08, 0.60)], [Vector2(0.105, 0.007), Vector2(0.085, 0.006), Vector2(0.015, 0.004)], HIDE, MB.LEATHER, 6)
		else:      # painted on it: three tusks that turn about a sun
			for k in 3:
				var line := []
				for e in 9: var t := e / 8.0; var a := TAU * k / 3.0 + 0.5 + t * 1.9; var r := 0.17 + 0.36 * t; line.append(V(cos(a) * r, sin(a) * r, side * (0.404 - 0.030 * (1.0 - pow(r / 0.765, 2.0)))))
				m.tube(line, range(9).map(func(e): return Vector2(0.052 * sin(PI * (0.25 + 0.72 * e / 8.0)) + 0.004, 0.006)), Relics.dim(RED, 0.8), MB.LEATHER, 6, 0.0, V(0, 0, 1).cross(line[1] - line[0]).normalized())
			m.ball(V(0, 0, side * 0.378), V(0.10, 0.10, 0.010), Relics.dim(RED, 0.8), MB.LEATHER, 14, 5)
	m.at = Transform3D.IDENTITY
	for k in 11: _drip(m, V(-1.2 + k * 0.24 + m.r(-0.05, 0.05), 2.18, m.r(-0.03, 0.06)), m.r(0.14, 0.42))
	for k in 9: var x := -0.62 + k * 0.155; _drip(m, V(x, 1.24 - sqrt(0.74 - x * x) + 0.02, m.r(-0.2, 0.32)), m.r(0.12, 0.34))
	for k in 6: var a := k * 1.05 + 0.4; var sx := -1.0 if s % 2 else 1.0; _ice(m, V(sx * 1.10, -0.02, -0.55) + V(cos(a), 0, sin(a)) * 0.12, V(sx * 1.10, 0, -0.55) + V(cos(a) * 0.36, [1.15, 0.8, 0.95, 0.6, 0.5, 0.7][k], sin(a) * 0.30), 0.13 - k * 0.010, 0.1 * k)
	for q in [[V(0.62, 0.03, 0.86), V(1.02, 0.52, 0.72)], [V(-0.95, 0.06, 0.95), V(-0.30, 0.05, 1.05)]]: var d: Vector3 = (q[1] - q[0]).normalized(); m.tube([q[1], q[0] + d * 0.1], [0.021, 0.026], TIMBER, MB.WOOD, 7, 0.03); m.ball(q[0] + V(0, 0.07, 0), V(0.115, 0.115, 0.115), HIDE, MB.LEATHER, 12, 8); _wrap(m, q[0] + V(0, 0.07, 0) + d * 0.09, d, 0.055, 3)      # the two mallets
	Props2.flag(l, V(-0.92, 2.17, 0.10), 0.50, 0.62, BLUE, 0.5, -1); _stones(m, 1.15, 9)

## A knight of Camlann. The frost came faster than death, and he still does what he did then: one kneels on his sword, one holds the line.
static func _knight(m: MB, l: MB, s: int) -> void:
	var up := s % 2 == 1; var K := 1.12 if up else 1.30; var o := V(m.r(0, 50), 0, 0)
	var J: Dictionary = {"pel": V(0, 0.92, 0), "waist": V(0, 1.06, 0.02), "chest": V(0, 1.30, 0.03), "neck": V(0, 1.50, 0.05), "head": V(0, 1.63, 0.09), "kR": V(-0.20, 0.50, 0.02), "fR": V(-0.26, 0.05, -0.16), "kL": V(0.17, 0.52, 0.20), "fL": V(0.20, 0.05, 0.22), "eR": V(-0.44, 1.18, 0.02), "hR": V(-0.40, 1.22, 0.30), "eL": V(0.38, 1.14, 0.14), "hL": V(0.16, 1.16, 0.38)} if up else {"pel": V(0, 0.52, -0.06), "waist": V(0, 0.66, -0.02), "chest": V(0, 0.90, 0.07), "neck": V(0, 1.08, 0.15), "head": V(0, 1.17, 0.27), "kR": V(-0.19, 0.09, 0.14), "fR": V(-0.17, 0.08, -0.36), "kL": V(0.19, 0.54, 0.32), "fL": V(0.19, 0.05, 0.30), "eR": V(-0.37, 0.80, 0.24), "hR": V(-0.05, 0.93, 0.47), "eL": V(0.37, 0.80, 0.24), "hL": V(0.05, 0.87, 0.47)}
	for q in J: J[q] *= K
	var frost := func(c: Color, y: float) -> Color: return c.lerp(Color("b9d2df"), clampf(0.30 * (1.0 - y / 1.4) + 0.28 * Relics.nz(V(y * 5.0, y * 2.0, 1.0) + o), 0.0, 0.6))
	var steel: Color = frost.call(STEEL, 0.9)
	m.tube([J.pel - V(0, 0.05, 0), J.waist, J.chest - V(0, 0.03, 0), J.chest + V(0, 0.10, 0), J.neck], [Vector2(0.175, 0.135) * K, Vector2(0.155, 0.125) * K, Vector2(0.205, 0.165) * K, Vector2(0.200, 0.140) * K, Vector2(0.080, 0.080) * K], [Relics.dim(steel, 0.8), Relics.dim(steel, 0.9), steel, Relics.dim(steel, 1.1), Relics.dim(steel, 0.8)], MB.METAL, 18, 0.0, V(1, 0, 0)); m.tube([J.chest + V(0, -0.16, 0.15) * K, J.chest + V(0, 0, 0.180) * K, J.chest + V(0, 0.11, 0.135) * K], [0.012, 0.016, 0.010], Relics.dim(steel, 1.25), MB.METAL, 6)
	var belt := []; for i in 17: var a := TAU * i / 16; belt.append(J.waist + V(cos(a) * 0.168, -0.04, sin(a) * 0.138) * K)
	m.tube(belt, belt.map(func(_p): return Vector2(0.012, 0.028)), Color("4a3527"), MB.LEATHER, 6, 0.0, V(1, 0, 0), false); m.box(T(J.waist + V(0, -0.04, 0.142) * K), V(0.08, 0.065, 0.025), GOLD, MB.METAL, 0.008)
	for sg: float in [-1.0, 1.0]:
		var side := "R" if sg < 0 else "L"; var hip: Vector3 = J.pel + V(sg * 0.10, -0.03, 0) * K; var kn: Vector3 = J["k" + side]; var ft: Vector3 = J["f" + side]; var sh: Vector3 = J.chest + V(sg * 0.235, 0.09, 0.0) * K; var el: Vector3 = J["e" + side]; var hd: Vector3 = J["h" + side]
		m.tube([hip, hip.lerp(kn, 0.4), kn], [0.098 * K, 0.092 * K, 0.066 * K], frost.call(STEEL, kn.y), MB.METAL, 12); m.tube([kn, kn.lerp(ft, 0.35), kn.lerp(ft, 0.92)], [0.064 * K, 0.074 * K, 0.050 * K], frost.call(STEEL, ft.y), MB.METAL, 12); m.ball(kn + V(0, 0, 0.012), Vector3.ONE * 0.082 * K, Relics.dim(steel, 1.12), MB.METAL, 12, 8)
		var toe := V(0, 0, 1) if ft.z > -0.3 else V(0, -0.5, -0.4); m.tube([ft - toe * 0.07 + V(0, 0.02, 0), ft + toe * 0.07, ft + toe * 0.20 - V(0, 0.02, 0)], [0.062 * K, Vector2(0.066, 0.052) * K, Vector2(0.040, 0.022) * K], frost.call(STEEL, 0.05), MB.METAL, 10, 0.0, V(1, 0, 0))
		m.tube([sh, sh.lerp(el, 0.5), el], [0.070 * K, 0.064 * K, 0.052 * K], Relics.dim(STEEL, 0.72), MB.METAL, 10); m.tube([el, el.lerp(hd, 0.35), hd], [0.054 * K, 0.060 * K, 0.040 * K], steel, MB.METAL, 11); m.ball(el, Vector3.ONE * 0.068 * K, Relics.dim(steel, 1.12), MB.METAL, 10, 7); m.ball(hd, V(0.052, 0.050, 0.058) * K, Relics.dim(STEEL, 0.8), MB.METAL, 10, 6)
		for k in 3: m.ball(sh + V(sg * (0.018 + 0.030 * k), 0.035 - 0.052 * k, 0) * K, V(0.118 - 0.010 * k, 0.070, 0.128 - 0.008 * k) * K, Relics.dim(steel, 1.12 - 0.10 * k), MB.METAL, 14, 7, Basis.from_euler(V(0, 0, -sg * (0.35 + 0.22 * k))))      # three plates one over the other
		m.ball(sh + V(sg * 0.03, 0.10, 0) * K, V(0.12, 0.040, 0.13) * K, Color("dbe5ec"), MB.LEATHER, 12, 5, Basis.from_euler(V(0, 0, -sg * 0.25)))      # the snow that lay down there
	var cloth_: Color = [Color("96302c"), Color("3a5488")][s % 2]; var hq := T(J.head, V(0.50 if not up else 0.05, 0.0 if not up else -0.2, 0)); Relics.helm(m, hq, 1.18 * K, steel); m.ball(hq * V(0, 0.17, -0.02), V(0.10, 0.035, 0.12), Color("dbe5ec"), MB.LEATHER, 11, 5)
	for k in 5: var f := k / 4.0; m.tube([hq * V(0, 0.19 - 0.05 * f, 0.04 - 0.16 * f), hq * V(m.r(-0.02, 0.02), 0.34 - 0.10 * f, -0.02 - 0.22 * f), hq * V(m.r(-0.03, 0.03), 0.36 - 0.22 * f, -0.12 - 0.26 * f)], [0.020, 0.030, 0.004], cloth_.lerp(Color("dbe5ec"), 0.15), MB.CLOTH, 6)      # what is left of his plume stands stiff
	# the coat and the cloak: stiff as boards, white at the hem
	var cloth: Color = [Color("96302c"), Color("3a5488")][s % 2]; var pel: Vector3 = J.pel; var low := 0.10 if not up else 0.46
	m.sheet(func(u: float, v: float) -> Vector3: var a := lerpf(-1.0, 1.0, u) * 2.5; var r := lerpf(0.165, 0.30 if up else 0.34, v) * K * (1.0 + 0.08 * v * sin(a * 6.0)); return V(sin(a) * r, lerpf(pel.y + 0.05, low + 0.05 * sin(a * 5.0), v), pel.z - cos(a) * r * 0.85), 40, 9, func(u: float, v: float) -> Color: return Relics.dim(cloth, 0.95 + 0.22 * sin(lerpf(-2.5, 2.5, u) * 6.0) * v).lerp(Color("cfdde6"), smoothstep(0.55, 1.0, v) * 0.75), MB.CLOTH, Vector2(1.6, 0.6), V(0, 0, -1))
	var nape: Vector3 = J.chest + V(0, 0.17, -0.10) * K; var sway := 0.42 if up else 0.10
	m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * 2.0; var fold := sin(x * 8.0 + 1.0) * 0.030 * (0.3 + v); return V(x * lerpf(0.21, 0.42, v) * K + sway * v * v * 0.7, lerpf(nape.y, 0.05 + 0.07 * absf(sin(x * 6.0)) + (0.30 * absf(x) * v if up else 0.0), v), nape.z - 0.06 - (0.30 if up else 0.34) * sin(v * 1.45) + 0.12 * x * x + fold), 30, 18, func(u: float, v: float) -> Color: return Relics.dim(cloth, 0.80 + 0.22 * sin((u - 0.5) * 16.0 + 1.0)).lerp(Color("cfdde6"), smoothstep(0.50, 1.0, v) * 0.8), MB.CLOTH, Vector2(1.5, 2.0), V(0, 0, -1))
	if up:
		var hR: Vector3 = J.hR; m.tube([V(hR.x - 0.02, -0.1, hR.z + 0.02), hR, V(hR.x + 0.03, 2.45, hR.z - 0.05)], [0.022, 0.021, 0.017], TIMBER, MB.WOOD, 8, 0.03); m.tube([V(hR.x + 0.03, 2.42, hR.z - 0.05), V(hR.x + 0.032, 2.50, hR.z - 0.052), V(hR.x + 0.034, 2.60, hR.z - 0.054), V(hR.x + 0.036, 2.84, hR.z - 0.058)], [0.026, 0.024, Vector2(0.055, 0.013), 0.003], Relics.dim(steel, 1.15), MB.METAL, 8, 0.0, V(1, 0, 0)); Props2.flag(l, V(hR.x + 0.04, 2.36, hR.z - 0.05), 0.62, 0.34, RED, 0.5, 3)
		Relics.shield(m, T(J.hL + V(0.06, -0.10, 0.09), V(PI / 2 - 0.10, 0.18, 0)), 0.40 * K, Color("3a5488")); for k in 5: _drip(m, J.hL + V(-0.16 + k * 0.11, -0.50 + 0.05 * absf(k - 2.0), 0.13), m.r(0.10, 0.26))
	else: Relics.blade_(m, T(V(0, -0.04, 0.62)), 1.10, 0.058, Relics.dim(STEEL, 1.1), Color("3b2f2a"), GOLD); for k in 4: _drip(m, V(-0.13 + k * 0.085, 1.05, 0.62), m.r(0.06, 0.16))
	for k in 6: var sg := -1.0 if k % 2 else 1.0; var e: Vector3 = J["eR" if sg < 0 else "eL"]; _drip(m, e + V(sg * 0.02, -0.05, 0.03 * (k - 3)), m.r(0.10, 0.28))
	# the ice that holds him: high at his back, low before him, and one solid foot
	m.rock(V(0, 0.04, -0.03), V(0.52, 0.20, 0.50), Props.glow(ICE.lerp(Color("6fa6c4"), 0.35), 0.08), 9, 2)
	for k in 11:      # it leaves his back free, so that the cloak is seen on the snow
		var a: float = -PI / 2 + [-2.35, -2.0, -1.6, -1.2, -0.8, 0.75, 1.15, 1.5, 1.85, 2.2, 2.5][k]; var d := V(cos(a), 0, sin(a)); var tall: float = [0.26, 0.40, 0.52, 0.86, 1.10, 1.30, 0.78, 0.60, 0.36, 0.42, 0.22][k]; _ice(m, d * 0.44 + V(0, -0.05, 0), d * (0.56 + 0.26 * tall) + V(m.r(-0.05, 0.05), tall, 0), 0.085 + 0.045 * tall, 0.06 * (k % 5))
	_stones(m, 0.72, 7)

## The head of the last but one of the mammoths, half in the snow. Whoever came by hung a bell between its tusks, so that the wind has something to say.
static func _mammoth(m: MB, l: MB, s: int) -> void:
	var o := V(m.r(0, 50), 0, 0); m.at = T(V(0, -0.16, -0.05), V(-0.17, 0, [0.05, -0.09][s % 2])); var rows := 26; var sides := 40; var near := func(d: Vector3, to: Vector3, w: float) -> float: return exp(-d.distance_squared_to(to.normalized()) / (w * w))
	var way := func(i: int, j: int) -> Vector3: var a := PI * i / rows; var b := TAU * j / sides; return V(sin(a) * sin(b), -cos(a), sin(a) * cos(b))
	var pit := func(d: Vector3) -> float: var h := V(absf(d.x), d.y, d.z); return minf(1.0, 1.25 * near.call(V(h.x * 0.75, h.y * 1.35, h.z), V(0.13, 0.33, 0.93), 0.23)) + minf(1.0, 1.5 * near.call(h, V(0.70, 0.02, 0.70), 0.21)) + 0.4 * near.call(h, V(0.95, 0.05, -0.05), 0.3)
	Relics.skin(m, rows, sides, func(i: int, j: int) -> Vector3:
		var d: Vector3 = way.call(i, j); var h := V(absf(d.x), d.y, d.z); var low := smoothstep(0.1, -0.8, d.y); var k: float = 1.0 - 0.34 * pit.call(d) + 0.13 * near.call(h, V(0.36, 0.86, 0.30), 0.36) - 0.16 * near.call(d, V(0, 0.95, 0.35), 0.20) - 0.10 * near.call(h, V(0.92, 0.42, 0.1), 0.30) + 0.15 * near.call(h, V(0.60, 0.26, 0.76), 0.15) + 0.10 * near.call(d, V(0, 0.06, 1.0), 0.16) + 0.16 * near.call(h, V(0.34, -0.42, 0.84), 0.24) + 0.018 * Relics.nz(d * 4.0 + o); return V(d.x * 0.64 * (1.0 - 0.34 * low), 0.90 + d.y * 0.72, d.z * 0.62 * (1.0 - 0.10 * low)) * k + V(0, 0.90 * (1.0 - k), 0), func(i: int, j: int) -> Color: var d: Vector3 = way.call(i, j); return Relics.dim(BONE.lerp(Color("8d8168"), 0.5 * smoothstep(0.0, 0.6, Relics.nz(d * 3.0 + o))), (1.0 - 0.86 * smoothstep(0.30, 0.80, pit.call(d))) * lerpf(0.72, 1.06, smoothstep(-0.9, 0.3, d.y))), MB.SKIN)
	for sg: float in [-1.0, 1.0]:
		m.tube([V(sg * 0.34, 0.74, 0.42), V(sg * 0.54, 0.66, 0.30), V(sg * 0.63, 0.62, 0.02), V(sg * 0.50, 0.66, -0.26)], [Vector2(0.05, 0.075), Vector2(0.045, 0.080), Vector2(0.042, 0.075), Vector2(0.05, 0.06)], Relics.dim(BONE, 1.05), MB.SKIN, 9, 0.03)      # the arch of the cheek
		m.tube([V(sg * 0.21, 0.86, 0.36), V(sg * 0.25, 0.62, 0.56), V(sg * 0.31, 0.42, 0.76), V(sg * 0.335, 0.36, 0.86)], [0.130, 0.158, 0.156, 0.143], [Relics.dim(BONE, 0.95), BONE, Relics.dim(BONE, 1.02), Relics.dim(BONE, 0.82)], MB.SKIN, 14, 0.06)
		var short := s % 2 == 1 and sg > 0; var ctl := [V(sg * 0.31, 0.42, 0.74), V(sg * 0.42, 0.22, 1.12), V(sg * 0.68, 0.14, 1.55), V(sg * 1.00, 0.34, 1.93), V(sg * 1.16, 0.78, 2.10), V(sg * 1.06, 1.26, 2.08), V(sg * 0.78, 1.62, 1.92)]; var path := []; var th := []; var c := []; var n := 24
		for i in n + 1:
			var t := float(i) / n; if short and t > 0.60: break
			var x := t * (ctl.size() - 1); var j := mini(int(x), ctl.size() - 2); var a: Vector3 = ctl[maxi(j - 1, 0)]; var d: Vector3 = ctl[mini(j + 2, ctl.size() - 1)]; path.append((ctl[j] as Vector3).cubic_interpolate(ctl[j + 1], a, d, x - j)); th.append(0.128 * pow(1.0 - t, 0.62) + 0.010 + 0.003 * sin(i * 2.1)); c.append(Relics.dim(TUSK.lerp(Color("8a6f4c"), 0.55 * smoothstep(0.35, 0.0, t) + 0.35 * smoothstep(0.75, 1.0, t)), 0.94 + 0.08 * sin(i * 1.7)))
		m.tube(path, th, c, MB.SKIN, 14, 0.015)
		if short: for k in 6: var a := TAU * k / 6; var e: Vector3 = path[-1]; m.tube([e + V(cos(a), sin(a), 0) * 0.045, e + V(cos(a) * 0.05, sin(a) * 0.05 + 0.04, m.r(0.05, 0.13))], [0.034, 0.004], Relics.dim(TUSK, 0.9), MB.SKIN, 5)
		for k: int in [5, 6, 11]:      # bands of iron and gold: it went to war in them
			var d: Vector3 = (path[k + 1] - path[k - 1]).normalized(); m.tube([path[k] - d * 0.045, path[k] - d * 0.03, path[k] + d * 0.03, path[k] + d * 0.045], [th[k] + 0.006, th[k] + 0.022, th[k] + 0.022, th[k] + 0.006], GOLD if k == 6 else IRON, MB.METAL, 14)
		for k in 3: _drip(m, path[6 + k * 3] - V(0, th[6 + k * 3] * 0.8, 0), m.r(0.08, 0.20) * (1.0 if k else 0.5))
		for k in 5: m.box(T(V(sg * 0.17, 0.27, 0.36 - k * 0.12), V(0.1, 0, 0)), V(0.12, 0.10, 0.09), Relics.dim(BONE, 0.9), MB.SKIN, 0.02)      # cheek teeth like files
	var a0 := V(-0.60, 1.10, 0.16); var a1 := V(0.60, 1.12, 0.16); var brow := []; for k in 15: var t := k / 14.0; var u := pow(maxf(0.0, sin(PI * t)), 0.55); brow.append(a0.lerp(a1, t) * V(1.05, 1, 1) + V(0, 0.33 * u, 0.36 * u))
	m.tube(brow, brow.map(func(_p): return Vector2(0.050, 0.014)), Color("4a3527"), MB.LEATHER, 6, 0.0, V(0, 1, 0)); for k in 5: m.ball(brow[1 + k * 3] + V(0, 0, 0.022), V(0.046, 0.046, 0.018), GOLD, MB.METAL, 10, 5)      # the brow band of its harness
	m.at = Transform3D.IDENTITY
	if s % 2 == 0:
		var r0 := V(-1.10, 0.86, 1.98); var r1 := V(1.14, 0.94, 1.98); var line := []; for k in 13: var t := k / 12.0; line.append(r0.lerp(r1, t) - V(0, 0.30 * sin(PI * t), 0))
		m.tube(line, line.map(func(_p): return 0.013), ROPE, MB.STRAW, 5); var b: Vector3 = line[6]; m.tube([b + V(0, 0.01, 0), b - V(0, 0.03, 0), b - V(0, 0.07, 0), b - V(0, 0.17, 0), b - V(0, 0.22, 0)], [0.014, 0.040, 0.062, 0.078, 0.105], GOLD, MB.METAL, 14); m.ball(b - V(0, 0.235, 0), Vector3.ONE * 0.026, IRON, MB.METAL, 8, 5)
		for k: int in [2, 4, 8, 10]: Props2.flag(l, line[k] + V(-0.06, 0, 0), 0.16, 0.34, [RED, BLUE, HIDE, RED][k / 3], 0.5)
	for q in [[-0.72, -0.42, 2.05, 0.18, -0.10], [-0.42, -0.66, 1.70, -0.10, -0.22], [0.70, -0.50, 1.85, -0.24, 0.05]]:      # spears that somebody left standing in its neck
		var p := V(q[0], 0.35, q[1]); var top := p + V(q[3], q[2] - 0.35, q[4]) * 1.0; m.tube([p - V(0, 0.45, 0), p.lerp(top, 0.5), top], [0.022, 0.021, 0.017], TIMBER, MB.WOOD, 7, 0.03); m.tube([top - V(0, 0.02, 0), top + V(0, 0.05, 0), top + V(0, 0.13, 0), top + V(q[3] * 0.1, 0.36, 0)], [0.024, 0.022, Vector2(0.050, 0.012), 0.003], STEEL, MB.METAL, 7)
	Props2.flag(l, V(-0.50, 1.94, -0.52), 0.58, 0.72, RED, 0.5, 0)
	for k in 9: var a := PI + 0.35 + k * 0.31; var d := V(cos(a) * 0.80, 0, sin(a) * 0.62 - 0.10); _ice(m, d - V(0, 0.05, 0), d * 1.18 + V(0, [0.5, 0.85, 0.6, 1.0, 0.7, 0.9, 0.55, 0.8, 0.45][k], 0), 0.10 + 0.01 * (k % 3), 0.08 * (k % 4))
	_stones(m, 0.95, 8)
