extends RefCounted
## Things that only the second land has (the forest of the white deer): the mother wolf's den, the traps somebody tied shut, and the antlers where the forest keeps an oath and counts to nine. world.gd finds them by their names, as those of vat_c10.gd.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c02_den": ["old", Vector2(2.9, 1.3), Vector2(0, -0.15), [[Vector3(0, 0.55, 0.35), Color("ffbf6a"), 0.25, 1.8, false]], 0],
	"c02_traps": ["old", Vector2(2.5, 0.6), Vector2.ZERO, [[Vector3(0, 1.5, 0.9), Color("b4ccf0"), 1.1, 3.4, false]], 0],
	"c02_oath": ["clean", Vector2(2.3, 0.5), Vector2.ZERO, [[Vector3(0, 1.35, 0.45), Color("ffdf8a"), 1.7, 5.0, false]], 0]}
const ROOT := Color("6a5642"); const MOSS := Color("5f7a2c"); const IRON := Color("5c5a5c"); const RUST := Color("7c4a30"); const HORN := Color("cdbb98"); const HORNLOW := Color("7d6448"); const BONE := Color("cfc6ae"); const LINEN := Color("dcd8cc"); const HIDE := Color("9c7c58")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func _solid(m: MB) -> void:      # leaves and blades leave alpha at nought, and that would shine
	for i in m.c.size(): if m.c[i].a < 0.02: m.c[i].a = 1.0

static func make(kind: String, i: int) -> Array:
	var m := MB.new(200 + i * 23 + kind.length())
	match kind:
		"c02_den": _den(m, i)
		"c02_traps": _traps(m, i)
		"c02_oath": _oath(m, i)
	_solid(m); return [m]

static func smooth(p: Array, n: int) -> Array:      # a soft line through these points
	var c := Curve3D.new(); for i in p.size(): var d: Vector3 = (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]) / 6.0; c.add_point(p[i], -d, d)
	var L := c.get_baked_length(); return range(n + 1).map(func(i): return c.sample_baked(L * i / n, true))

static func _root(m: MB, p: Array, r0: float, r1: float, col: Color, n := 16, sides := 12) -> void:      # it swells and thins as roots do, moss on its back
	var q := smooth(p, n); var o := m.r(0, 9); var th := []; var cs := []
	for i in n + 1: var t := float(i) / n; th.append(lerpf(r0, r1, t) * (1.0 + 0.14 * sin(t * 13.0 + o) + 0.06 * sin(t * 29.0 + o))); cs.append(col.darkened(0.18 * (0.5 + 0.5 * sin(t * 17.0 + o))).lerp(MOSS.darkened(0.25), 0.35 * float(sin(t * 9.0 + o) > 0.3)))
	m.tube(q, th, cs, MB.BARK, sides, 0.085)

static func _fern(m: MB, p: Vector3, s: float, n := 7) -> void:
	for k in n:
		var a := TAU * k / n + m.r(-0.3, 0.3); var d := V(cos(a), 0, sin(a)); var L := s * m.r(0.75, 1.1); var c := Color("5d7a30").lerp(Color("8f9a3c"), m.r(0, 1)); var side := d.cross(Vector3.UP)
		for e in 7: var t := (e + 1) / 7.5; var q := p + d * L * t + Vector3.UP * L * (0.95 * t - 0.75 * t * t); var w := L * 0.30 * sin(PI * (0.18 + 0.80 * t)); for g: float in [-1.0, 1.0]: m.leaf(q, side * g * w + d * w * 0.45, d * w * 0.17, c, 0.0, Vector3.UP + d * 0.3)

static func _cap(m: MB, p: Vector3, out: Vector3, s: float, col: Color) -> void:      # a bracket of fungus on wood
	out = out.normalized(); var side := out.cross(Vector3.UP).normalized(); Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * PI; var q: float = s * [0.0, 0.55, 0.92, 1.0, 0.94, 0.5, 0.0][roundi(w * 6)]; var y: float = s * [0.34, 0.30, 0.16, 0.05, -0.02, -0.03, -0.02][roundi(w * 6)]; return p + (side * cos(a) + out * sin(a) * 0.85) * q + V(0, y, 0), 12, 6, func(_u: float, w: float) -> Color: return col.lerp(Color("efe2c2"), smoothstep(0.40, 0.55, w)).darkened(0.12 * float(roundi(w * 6) % 2)), MB.SKIN, Vector2(0.2, 0.1), p)

## Roots of an oak that fell long ago, over a hollow in the ground. In it: warm bedding, what is left of many meals, and two pairs of eyes.
static func _den(m: MB, s: int) -> void:
	# the hill it is dug into: open in front; its mouth is black
	Wares.shell(m, func(u: float, w: float) -> Vector3:
		var a := lerpf(PI * 1.10, -PI * 0.10, u); var q := w * PI * 0.5; var lump := 1.0 + 0.055 * sin(a * 7.0 + w * 9.0) + 0.04 * sin(a * 13.0 - w * 15.0); var p := V(cos(a) * cos(q) * 1.62, sin(q) * 1.36 - 0.10, -absf(sin(a)) * cos(q) * 1.10 - 0.08) * lump
		return p + V(0, 0, 0.55 * sin(q) * (1 - absf(cos(a)) * 0.3)), 34, 16, func(u: float, w: float) -> Color: return Color("4a3a28").lerp(MOSS.darkened(0.18), smoothstep(0.30, 0.75, w + 0.18 * sin(u * 21.0) + 0.12 * sin(u * 47.0 + w * 20.0))).darkened(0.16 * (0.5 + 0.5 * sin(u * 60.0 + w * 33.0))), MB.STRAW, Vector2(4.0, 1.6), V(0, 0, -0.6))
	m.sheet(func(u: float, w: float) -> Vector3: var a := lerpf(PI, 0, u); return V(cos(a) * 0.86 * maxf(w, 0.03), sin(a) * 0.98 * maxf(w, 0.03) - 0.02, -0.02 - 0.26 * (1.0 - w * w)), 22, 7, func(_u: float, w: float) -> Color: return Color("0d0a08").lerp(Color("33261a"), smoothstep(0.72, 1.0, w)), MB.LEATHER, Vector2(1, 1), V(0, 0, 1))
	# the great roots: two that hold the arch, others that hang into it or creep down over the hill
	_root(m, [V(-1.72, -0.12, 0.40), V(-1.22, 0.36, 0.24), V(-0.98, 0.95, 0.16), V(-0.42, 1.36, 0.10), V(0.30, 1.52, 0.02), V(0.95, 1.80, -0.20)], 0.20, 0.135, ROOT, 22, 15)
	_root(m, [V(1.66, -0.12, 0.44), V(1.16, 0.30, 0.28), V(0.96, 0.88, 0.17), V(0.52, 1.24, 0.13), V(-0.10, 1.36, 0.16), V(-0.72, 1.58, -0.10), V(-1.12, 1.72, -0.32)], 0.185, 0.10, ROOT.darkened(0.08), 22, 15)
	_root(m, [V(-0.95, 1.62, -0.25), V(-0.30, 1.72, -0.12), V(0.42, 1.68, -0.02), V(1.10, 1.22, 0.06), V(1.46, 0.55, 0.12), V(1.98, -0.10, 0.22)], 0.12, 0.08, ROOT.lightened(0.05), 20, 11)
	_root(m, [V(0.20, 1.66, -0.10), V(-0.62, 1.50, 0.06), V(-1.32, 1.02, 0.02), V(-1.62, 0.42, -0.02), V(-2.02, -0.08, 0.06)], 0.105, 0.06, ROOT.darkened(0.04), 18, 11)
	for q in [[-0.55, 1.26, 0.42], [-0.24, 1.34, 0.30], [0.12, 1.34, 0.52], [0.44, 1.24, 0.34], [0.70, 1.08, 0.46]]:
		var x: float = q[0]; _root(m, [V(x, q[1], 0.16), V(x + m.r(-0.07, 0.07), q[1] - q[2] * 0.5, 0.20), V(x + m.r(-0.12, 0.12), q[1] - q[2], 0.17)], 0.032, 0.006, ROOT.lightened(0.08), 8, 6)
	for k in 9: var g := -1.0 if k % 2 else 1.0; var z := m.r(0.20, 0.5); _root(m, [V(g * m.r(1.15, 1.45), 0.25, z * 0.6), V(g * m.r(1.45, 1.70), 0.08, z), V(g * m.r(1.55, 2.05), -0.05, z + m.r(0.05, 0.28))], 0.055, 0.016, ROOT.darkened(0.10), 8, 7)
	# in the hollow: a bed of dry fern and shed hair, two pairs of eyes
	m.ball(V(0.0, 0.0, 0.10), V(0.80, 0.13, 0.40), Color("6a5636"), MB.STRAW, 22, 7)
	for k in 70: var a := m.r(0, TAU); var q := sqrt(m.r(0, 1)); var p := V(cos(a) * q * 0.82, 0.12 * (1 - q * q) + 0.02, 0.12 + sin(a) * q * 0.42); var d := V(m.r(-1, 1), m.r(0.0, 0.35), m.r(-1, 1)).normalized(); m.tube([p, p + d * 0.09, p + d * 0.17 + V(0, -0.03, 0)], [0.007, 0.007, 0.002], Color("a08850").lerp(Color("8f8a82"), float(k % 3 == 0)).darkened(m.r(0, 0.3)), MB.STRAW, 4)
	for q in [[-0.24, 0.46, -0.10, 0.052], [0.20, 0.34, -0.06, 0.042]]:
		for g: float in [-1.0, 1.0]: m.ball(V(q[0] + g * q[3], q[1] - absf(g) * 0.0, q[2]), V(0.020, 0.015, 0.010), Props.glow(Color("ffcf5a"), 0.95), MB.SKIN, 9, 5, Basis.from_euler(V(0, 0, g * 0.35)))
	# many meals: skulls, ribs, long bones, an antler dragged in from somewhere
	Relics.skull(m, T(V(0.92, 0.10, 0.62), V(-0.15, -0.6, 0.12)), 0.62, BONE); Relics.skull(m, T(V(-0.98, 0.08, 0.70), V(-0.3, 0.8, -0.25)), 0.52, BONE.darkened(0.12), false)
	for k in 13: var a := m.r(0, PI); var p := V(cos(a) * m.r(0.35, 1.25), 0.035, 0.42 + sin(a) * m.r(0.05, 0.42)); var t := m.r(0, TAU); Relics.bone(m, p, p + V(cos(t), m.r(0.0, 0.15), sin(t)) * m.r(0.16, 0.34), 0.017, BONE.darkened(m.r(0, 0.25)))
	for k in 5: var x := 0.28 + 0.085 * k; Relics.rib(m, range(8).map(func(i): var t: float = i / 7.0 * 2.4; return V(x + 0.02 * t, 0.02 + sin(t) * 0.22, 0.86 - cos(t) * 0.13)), 0.014, BONE.darkened(0.08 * (k % 2)), k == 3)
	_antler(m, T(V(-0.52, 0.04, 0.66), V(PI * 0.5, 0.0, 1.05)), 0.62, 1.0, m.r(0, 9), false)
	for q in [V(-1.40, 0.05, 0.62), V(1.55, 0.02, 0.66), V(-1.78, 0.0, -0.12), V(1.86, 0.0, -0.10), V(0.42, 1.66, -0.02), V(-0.62, 1.62, -0.04)]: _fern(m, q, m.r(0.28, 0.42))
	for q in [[V(-1.05, 0.86, 0.32), 0.13], [V(-1.08, 0.66, 0.36), 0.10], [V(1.10, 0.72, 0.36), 0.12], [V(1.02, 0.96, 0.32), 0.085]]: _cap(m, q[0], V(signf(q[0].x) * 0.35, 0, 1), q[1], Color("c07a3a"))
	Wares.foot(m, 1.72, 0.66, 14, 10)

## One antler, its burr at the middle of t, growing up along y, its points to the side of +x.
static func _antler(m: MB, t: Transform3D, s: float, side: float, o: float, mossy := true) -> Array:
	var beam := smooth([V(0, 0, 0), V(side * 0.20, 0.30, 0.02), V(side * 0.34, 0.75, -0.02), V(side * 0.26, 1.25, -0.05), V(side * 0.02, 1.68, 0.0), V(-side * 0.24, 1.95, 0.05)].map(func(p): return p * s), 26); var tips := []
	var tone := func(h: float) -> Color: return HORNLOW.lerp(HORN, smoothstep(0.02, 0.45, h)).lerp(Color("efe6cc"), smoothstep(0.75, 1.0, h))
	var th := []; var cs := []
	for i in 27: var h := i / 26.0; th.append(s * lerpf(0.074, 0.016, pow(h, 1.25)) * (1.0 + 0.06 * sin(h * 40.0 + o)) * (1.35 if i == 0 else 1.0)); cs.append((tone.call(h) as Color).darkened(0.10 * (0.5 + 0.5 * sin(h * 55.0 + o))).lerp(MOSS, 0.35 * float(mossy and h < 0.42 and sin(h * 30.0 + o) > 0.1)))
	m.tube(beam.map(func(p): return t * p), th, cs, MB.SKIN, 13, 0.045)
	for k in 9: var a := TAU * k / 9.0; m.ball(t * (V(cos(a) * 0.082, 0.015, sin(a) * 0.082) * s), V(0.030, 0.026, 0.030) * s, HORNLOW.darkened(0.1), MB.SKIN, 7, 5)      # the burr
	for q in [[2, 0.46, 1.0, 0.50, 0.30], [6, 0.40, 1.0, 0.75, 0.24], [12, 0.52, 1.0, 1.0, 0.10], [17, 0.46, 0.75, 1.3, -0.22], [21, 0.34, 0.35, 1.5, 0.20], [24, 0.22, 0.9, 1.0, 0.0]]:
		var b: Vector3 = beam[q[0]]; var h: float = q[0] / 26.0; var d := V(side * q[2], q[3] * 0.55, q[4]).normalized(); var L: float = q[1] * s; var r: float = s * lerpf(0.050, 0.020, h); var p := [b, b + d * L * 0.35, b + d * L * 0.70 + V(0, 0.07 * L / 0.4, 0) * 0.8, b + d * L * 0.95 + V(0, 0.34 * L, 0)]
		m.tube(smooth(p, 9).map(func(w): return t * w), range(10).map(func(i): return r * lerpf(1.0, 0.16, pow(i / 9.0, 1.3))), range(10).map(func(i): return (tone.call(h) as Color).lerp(Color("f2ead2"), i / 9.0)), MB.SKIN, 9, 0.03); tips.append(t * p[3])
	return tips

## The trapper is long gone. Somebody hung up all his irons, tied each jaw shut with a strip of white linen, and the forest is taking the frame back.
static func _traps(m: MB, s: int) -> void:
	var w := Color("7a664c")
	for g: float in [-1.0, 1.0]:
		Wares.trunk(m, V(g * 1.42, -0.2, 0.30), V(g * 1.02, 2.12, -0.03), 0.070, 0.050, w.darkened(m.r(0, 0.15)), MB.BARK, 11, 0.06, 0.02); Wares.trunk(m, V(g * 1.36, -0.2, -0.34), V(g * 1.05, 2.14, 0.04), 0.066, 0.046, w.darkened(m.r(0, 0.2)), MB.BARK, 11, 0.06, 0.02)
		for q in 5: Wares.cord(m, range(11).map(func(i): var a: float = TAU * i / 10.0; return V(g * 1.065 + cos(a) * 0.080, 1.90 + q * 0.024 + 0.045 * sin(a) * g, sin(a) * 0.105 + 0.01)), 0.012)
	Wares.trunk(m, V(-1.46, 1.93, 0.02), V(1.48, 1.99, 0.0), 0.062, 0.050, w.lightened(0.06), MB.BARK, 12, 0.06, 0.02); Wares.ends(m, V(-1.462, 1.93, 0.02), V(-1, 0, 0), 0.060); Wares.ends(m, V(1.482, 1.99, 0), V(1, 0, 0), 0.050)
	var y0 := func(x: float) -> float: return 1.955 + 0.02 * x
	for q in [[-0.78, 0.62, 1.0], [-0.20, 0.86, 0.86], [0.92, 0.70, 0.94]]:
		var x: float = q[0]; var top: float = y0.call(x); m.tube(range(9).map(func(i): var a: float = TAU * i / 8.0; return V(x, top + cos(a) * 0.072, 0.01 + sin(a) * 0.072)), range(9).map(func(_i): return 0.009), IRON, MB.METAL, 6); var links := int((q[1] - 0.10) / 0.062)
		for k in links: _link(m, V(x, top - 0.10 - k * 0.062, 0.02), 0.026, k % 2 == 0)
		_jaws(m, V(x, top - q[1] - 0.24 * q[2], 0.03), q[2], m.r(-0.25, 0.25))
	# a hide on a hoop of ash, laced all round
	var c := V(0.37, 1.30, 0.03); var R := 0.40; m.tube(range(33).map(func(i): var a: float = TAU * i / 32.0; return c + V(cos(a) * R, sin(a) * R * 1.12, 0)), range(33).map(func(_i): return 0.022), w.lightened(0.08), MB.BARK, 8, 0.05)
	var edge := func(a: float) -> float: return R * (0.77 + 0.07 * cos(a * 4.0 + 0.8) + 0.035 * cos(a * 9.0))
	m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var q: float = edge.call(a) * maxf(v, 0.03); return c + V(cos(a) * q, sin(a) * q * 1.12, 0.012 * sin(a * 6.0) * v), 48, 7, func(u: float, v: float) -> Color: return HIDE.lerp(Color("c9b28c"), smoothstep(0.55, 1.0, v) * 0.7).lerp(Color("6c5038"), 0.5 * maxf(0.0, 1.0 - absf(cos(u * TAU)) * 7.0) * (1.0 - v * 0.5)).darkened(0.08 * float(sin(u * 40.0 + v * 9.0) > 0.4)), MB.LEATHER, Vector2(0.8, 0.8), V(0, 0, 1))
	for k in 20: var a := TAU * k / 20.0; var b := TAU * (k + 0.5) / 20.0; var e: float = edge.call(a) * 0.94; Wares.cord(m, [c + V(cos(a) * e, sin(a) * e * 1.12, 0.016), c + V(cos(b) * R, sin(b) * R * 1.12, 0.030), c + V(cos(b) * (R + 0.024), sin(b) * (R + 0.024) * 1.12, 0)], 0.006)
	for g: float in [-1.0, 1.0]: Wares.cord(m, [c + V(g * 0.12, R * 1.08, 0), V(0.37 + g * 0.08, y0.call(0.37) + 0.05, 0.05), V(0.37 + g * 0.07, y0.call(0.37) + 0.06, -0.04), c + V(g * 0.11, R * 1.08, -0.02)], 0.009)
	for x: float in [-1.16, -0.50]:      # snares of cord, their loops drawn open and cut through
		var top: float = y0.call(x); Wares.cord(m, [V(x, top + 0.06, 0.0), V(x, top, 0.066), V(x + 0.01, top - 0.32, 0.05)], 0.008); Wares.cord(m, range(13).map(func(i): var a: float = lerpf(PI * 0.5, PI * 2.2, i / 12.0); return V(x + 0.01 + cos(a) * 0.10, top - 0.44 + sin(a) * 0.12, 0.05)), 0.008)
	# one trap lies below, open once; ferns grow through its jaws now
	m.at = T(V(-0.62, 0.05, 0.42), V(-PI / 2 + 0.10, 0.0, 0.5)); _jaws(m, Vector3.ZERO, 1.1, 0.0, false); m.at = Transform3D.IDENTITY; _fern(m, V(-0.62, 0.0, 0.42), 0.40, 9)
	for k in 5: _link(m, V(-0.28 + k * 0.060, 0.03, 0.44 + 0.02 * sin(k * 2.0)), 0.026, k % 2 == 0, true)
	Wares.trunk(m, V(0.62, 0.0, 0.36), V(0.62, 0.34, 0.36), 0.17, 0.15, Props.BARKC, MB.BARK, 14, 0.08); m.rings(V(0.62, 0.345, 0.36), Vector3.UP, 0.152, Color("a98c62"))
	m.board(V(0.60, 0.37, 0.34), V(0.94, 0.78, 0.30), 0.040, 0.030, Color("80654a")); m.box(T(V(0.585, 0.37, 0.345), V(0, 0, 0.88)), V(0.035, 0.12, 0.17), IRON.lerp(RUST, 0.4), MB.METAL, 0.010)      # his hatchet, left in the block
	for q in [[-1.36, 0.0, 0.52], [1.44, 0.0, 0.48], [1.12, 0.0, -0.30], [-1.10, 0.0, -0.32]]: _fern(m, V(q[0], q[1], q[2]), m.r(0.30, 0.42))
	for k in 60:      # ivy up the left leg and along the pole
		var t := k / 60.0; var p := V(-1.40, 0.05, 0.28).lerp(V(-1.04, 1.96, -0.02), minf(t * 1.7, 1.0)) if t < 0.59 else V(lerpf(-1.04, 0.15, (t - 0.59) / 0.41), 1.95, 0.02); var a := k * 2.1; var d := V(cos(a), 0.15, sin(a)) if t < 0.59 else V(0.1, cos(a) * 0.7 + 0.2, absf(sin(a))); Relics._ivy_leaf(m, p + d * 0.062, (d + V(0, -0.6, 0)).normalized() * 0.085, d.cross(Vector3.UP).normalized() * 0.075, d, Color("4c6a2c").lerp(Color("7f9438"), m.r(0, 1)))
	for q in [[V(1.30, 0.55, 0.26), 0.11], [V(1.26, 0.74, 0.24), 0.085], [V(1.33, 0.40, 0.30), 0.09]]: _cap(m, q[0], V(0.3, 0, 1), q[1], Color("c9883e"))
	Wares.foot(m, 1.45, 0.42, 10, 6)

static func _link(m: MB, p: Vector3, r: float, flat: bool, lying := false) -> void: m.tube(range(9).map(func(i): var a: float = TAU * i / 8.0; var u := cos(a) * r * 0.68; var h := sin(a) * r * 1.5; return p + (V(h, 0, u) if lying and flat else V(h, u, 0) if lying else V(u, h, 0) if flat else V(0, h, u))), range(9).map(func(_i): return 0.0068), IRON.lerp(RUST, m.r(0.1, 0.7)), MB.METAL, 5)

static func _jaws(m: MB, p: Vector3, s: float, turn: float, tied := true) -> void:      # an iron trap; shut: both jaws bitten together, standing upright; the spring below
	var b := T(p, V(0, turn, 0)); var rust := func() -> Color: return IRON.lerp(RUST, m.r(0.15, 0.65))
	for g: float in [-1.0, 1.0]:
		var lean := g * (0.075 if tied else 0.72); var arc := func(a: float, q := 1.0) -> Vector3: var h := sin(a) * 0.225 * q; return b * (V(cos(a) * 0.215 * q, -0.10 + h * cos(lean), h * sin(lean) + g * 0.012) * s)
		m.tube(range(17).map(func(i): return arc.call(PI * i / 16.0)), range(17).map(func(_i): return Vector2(0.013, 0.021) * s), rust.call(), MB.METAL, 7, 0.0, b.basis * V(0, 0, 1))
		for k in 9: var a := PI * (k + 1.0 + 0.25 * g) / 10.0; var q: Vector3 = arc.call(a); var tip: Vector3 = arc.call(a, 0.76); m.tube([q, tip + b.basis * V(0, 0, -g * 0.02 * s)], [0.017 * s, 0.002], IRON.lightened(0.12), MB.METAL, 5)
	m.box(b * T(V(0, -0.115, 0) * s), V(0.50, 0.030, 0.055) * s, rust.call(), MB.METAL, 0.006); m.box(b * T(V(0, -0.118, 0) * s, V(0, PI / 2, 0)), V(0.26, 0.026, 0.045) * s, rust.call(), MB.METAL, 0.006)
	for g: float in [-1.0, 1.0]: m.tube([V(g * 0.20, -0.09, 0), V(g * 0.30, -0.115, 0.012), V(g * 0.365, -0.10, 0), V(g * 0.30, -0.078, -0.012), V(g * 0.19, -0.05, 0)].map(func(q): return b * (q * s)), range(5).map(func(_i): return Vector2(0.007, 0.022) * s), rust.call(), MB.METAL, 6, 0.0, b.basis * V(0, 0, 1))
	if tied:
		for q in 3: m.tube(range(11).map(func(i): var a: float = TAU * i / 10.0; return b * (V(-0.02 + 0.020 * q, 0.115 + cos(a) * 0.044, sin(a) * 0.046) * s)), range(11).map(func(_i): return Vector2(0.006, 0.014) * s), m.shade(LINEN, 0.05), MB.CLOTH, 6, 0.0, b.basis * V(1, 0, 0))
		for g: float in [-1.0, 1.0]: m.sheet(func(u: float, v: float) -> Vector3: return b * (V(g * (0.015 + 0.075 * v + 0.012 * sin(v * 6.0)) + (u - 0.5) * 0.040, 0.10 - 0.17 * v - 0.02 * absf(u - 0.5) * float(v > 0.9), 0.055 + 0.018 * sin(v * 7.0 + g)) * s), 3, 9, LINEN.darkened(0.06 + 0.05 * float(g > 0)), MB.CLOTH, Vector2(0.1, 0.3), b.basis * V(0, 0, 1))
	else: m.tube([b * (V(0, -0.10, 0) * s), b * (V(0, -0.085, 0) * s)], [0.062 * s, 0.058 * s], rust.call(), MB.METAL, 14)

## Two great antlers set up in moss, leaning to each other. Nine acorns of light hang between them: eight burn, the ninth is dark. A strip of a white dress is tied where they cross; below stands water in the print of a hoof.
static func _oath(m: MB, s: int) -> void:
	for g: float in [-1.0, 1.0]:
		_antler(m, T(V(g * 0.86, 0.17, 0), V(0, 0.10 * g, g * 0.16)), 1.18, g, 3.0 + g, true)
		for k in 9: var a := TAU * k / 9.0; var q := m.r(0.14, 0.26); var z := m.r(0.09, 0.15); m.rock(V(g * 0.88 + cos(a) * q, z * 0.45, sin(a) * q), V(z * 1.2, z, z * 1.1), Color("77766c"), 8, 2)
		m.ball(V(g * 0.88, 0.08, 0), V(0.24, 0.13, 0.23), MOSS, MB.STRAW, 16, 7)
	# the garland: nine cords from a vine between the antlers
	var vine := smooth([V(-1.13, 1.38, 0.04), V(-0.60, 1.62, 0.07), V(0, 1.76, 0.05), V(0.60, 1.62, 0.07), V(1.13, 1.38, 0.04)], 28); m.tube(vine, range(29).map(func(_i): return 0.016), Color("5c5a34"), MB.BARK, 6, 0.1)
	for k in 58: var p: Vector3 = vine[k / 2]; var a := k * 2.4; var d := V(0.2 * cos(a), sin(a) * 0.8, 0.25 + absf(cos(a))).normalized(); var e := d.cross(V(cos(k * 1.7), 0.3, 0)).normalized(); m.leaf(p + d * 0.015, (e + d * 0.4) * 0.085, e.cross(d) * 0.030, [Color("6f8a34"), Color("b98a2e"), Color("8a9a3a"), Color("a8642a")][k % 4], 0.0, d)
	for k in 9:
		var x := -0.84 + 0.21 * k; var top: Vector3 = vine[clampi(roundi((x + 1.13) / 2.26 * 28), 0, 28)]; var drop := [0.30, 0.52, 0.36, 0.62, 0.42, 0.62, 0.36, 0.52, 0.30][k] as float; var p := V(x, top.y - drop, top.z + 0.02); Wares.cord(m, [top, V(x, lerpf(top.y, p.y, 0.5), p.z), p + V(0, 0.082, 0)], 0.0055, Color("8a7a50")); _acorn(m, p, 1.0, k != 8)
	# where the points of the antlers cross
	var knot := V(0.0, 2.36, 0.03)
	for g: float in [-1.0, 1.0]: m.tube(smooth([V(g * 0.86 - g * 0.24, 2.34, 0.05), V(g * 0.30, 2.40, 0.05), knot], 8), range(9).map(func(i): return lerpf(0.030, 0.022, i / 8.0)), HORN.lightened(0.08), MB.SKIN, 9, 0.03)
	for q in 4: m.tube(range(11).map(func(i): var a: float = TAU * i / 10.0; return knot + V(-0.045 + 0.030 * q, cos(a) * 0.046, sin(a) * 0.046)), range(11).map(func(_i): return Vector2(0.007, 0.019)), m.shade(LINEN, 0.05), MB.CLOTH, 6, 0.0, V(1, 0, 0))
	for g: float in [-1.0, 1.0]: m.sheet(func(u: float, v: float) -> Vector3: return knot + V(g * (0.02 + 0.16 * v + 0.03 * sin(v * 5.0)) + (u - 0.5) * (0.10 - 0.02 * v), -0.03 - (0.52 if g > 0 else 0.38) * v - 0.05 * absf(sin(u * 9.0)) * float(v > 0.95), 0.05 + 0.045 * sin(v * 6.0 + g + u)), 6, 14, func(u: float, v: float) -> Color: return LINEN.darkened(0.10 * v + 0.10 * float(int(u * 6.0) % 3 == 0)), MB.CLOTH, Vector2(0.2, 0.8), V(0, 0, 1))
	# the stone in the middle, the print of a hoof in it full of water
	m.rock(V(0, 0.02, 0.12), V(0.44, 0.17, 0.32), Color("7f7f74"), 7, 3); for g: float in [-1.0, 1.0]: m.ball(V(g * 0.052, 0.170, 0.13), V(0.042, 0.010, 0.095), Color("1d3438"), MB.METAL, 14, 4, Basis(Vector3.UP, -g * 0.12))
	for k in 11: var a := TAU * k / 11.0 + 0.2; _flower(m, V(cos(a) * m.r(0.50, 0.68), 0.0, 0.12 + sin(a) * m.r(0.34, 0.42)), m.r(0.10, 0.18))
	Wares.foot(m, 1.12, 0.40, 13, 4)

static func _acorn(m: MB, p: Vector3, s: float, lit: bool) -> void:
	var c := Color("ffd873") if lit else Color("5a452c"); Wares.turned(m, p, [Vector2(0.003, -0.090), Vector2(0.012, -0.080), Vector2(0.038, -0.058), Vector2(0.052, -0.020), Vector2(0.054, 0.012), Vector2(0.050, 0.030)].map(func(q): return q * s), Props.glow(c, 0.80) if lit else c, MB.SKIN, 14)
	Wares.turned(m, p, [Vector2(0.050, 0.014), Vector2(0.062, 0.020), Vector2(0.062, 0.036), Vector2(0.048, 0.058), Vector2(0.022, 0.071), Vector2(0.008, 0.074), Vector2(0.007, 0.092)].map(func(q): return q * s), Color("6c5232"), MB.BARK, 14, 0.05)

static func _flower(m: MB, p: Vector3, h: float) -> void:      # small and white, as grow where deer lie
	var top := p + V(m.r(-0.03, 0.03), h, m.r(-0.03, 0.03)); m.tube([p, top], [0.005, 0.004], Color("5e7a30"), MB.STRAW, 4)
	for e in 6: var a := TAU * e / 6.0; m.leaf(top, V(cos(a) * 0.040, 0.014, sin(a) * 0.040), V(-sin(a), 0, cos(a)) * 0.014, Color("eceadd"), 0.0, Vector3.UP)
	m.ball(top + V(0, 0.006, 0), V(0.011, 0.008, 0.011), Color("d9b23c"), MB.SKIN, 7, 4); for e in 3: var a := m.r(0, TAU); m.leaf(p, V(cos(a) * 0.07, 0.05, sin(a) * 0.07), V(-sin(a), 0, cos(a)) * 0.012, Color("6c8a36"), 0.0, Vector3.UP)
