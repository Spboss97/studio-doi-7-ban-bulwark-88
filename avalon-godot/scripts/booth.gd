class_name Booth
extends RefCounted
## Tents, the merchant's stall and the hut on stilts: cloth with seams, patches and folds that run to the pegs, goods that can be told apart, posts and boards with nails.

static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
## Stitches from a to b on a cloth that looks to out.
static func stitch(m: MB, a: Vector3, b: Vector3, out: Vector3, col: Color, step := 0.045) -> void:
	var n := maxi(1, int(a.distance_to(b) / step)); var d := (b - a).normalized(); var s := d.cross(out).normalized()
	for i in n: var p := a.lerp(b, (i + 0.5) / n) + out * 0.004; m.face([p - s * 0.014 - d * 0.004, p + s * 0.014 + d * 0.004, p + s * 0.014 + d * 0.011, p - s * 0.014 + d * 0.003], out, col, MB.STRAW)
## A patch sewn on a cloth given by f(u, v), from u0, v0, sized du by dv.
static func patch(m: MB, f: Callable, u0: float, v0: float, du: float, dv: float, out: Vector3, col: Color) -> void:
	m.sheet(func(a: float, b: float) -> Vector3: return (f.call(u0 + du * a, v0 + dv * b) as Vector3) + out * 0.010, 4, 4, col, MB.CLOTH, Vector2(0.4, 0.4), out)
	var c: Array = [f.call(u0, v0), f.call(u0 + du, v0), f.call(u0 + du, v0 + dv), f.call(u0, v0 + dv)]; for i in 4: stitch(m, c[i] + out * 0.012, c[(i + 1) % 4] + out * 0.012, out, Props.ROPE.lightened(0.15))
static func rope(m: MB, a: Vector3, b: Vector3, sag := 0.0, r := 0.012) -> void: var q := []; var rr := []; for i in 6: q.append(a.lerp(b, i / 5.0) - V(0, sag * sin(PI * i / 5.0), 0)); rr.append(r); if i == 5: m.tube(q, rr, Props.ROPE, MB.STRAW, 5)
static func peg(m: MB, p: Vector3, lean: Vector3) -> void:      # driven slantwise, its head split by the mallet, a turn of rope round it
	var u := (V(0, 1, 0) + lean * 0.5).normalized(); m.tube([p - u * 0.12, p + u * 0.10, p + u * 0.17], [0.018, 0.028, 0.032], Props.DARKW, MB.WOOD, 7, 0.06); m.tube([p + u * 0.085, p + u * 0.115], [0.038, 0.038], Props.ROPE, MB.STRAW, 7); Mason.tuft(m, p + V(0.03, 0, 0.02), 0.13)

# ---------------------------------------------------------------- tents
static func tent(s: int, lit := false) -> MB:
	var m := MB.new(s); var L := 1.55; var H := 1.95; var W := 1.4; var kind := s % 3; var base: Color = [Props.CANVAS, Color("b6b08f"), Color("c4a27a")][kind]; var warm := base.lerp(Color("e8b566"), 0.35 if lit else 0.0)
	var hue := func(u: float, w: float) -> Color: var c := warm.darkened([0.0, 0.07, 0.03, 0.10, 0.02, 0.06][int(clampf(u, 0, 0.999) * 6)]).lerp(Color("6f5d42"), 0.55 * smoothstep(0.80, 1.0, w) * (0.5 + 0.8 * Haven.waves(u * 7.0, 2.0)) + 0.18 * smoothstep(0.62, 0.9, Haven.waves(u * 5.0 + s, w * 2.0))); return Props.glow(c, 0.085 * smoothstep(0.0, 0.5, w) if lit else 0.0)
	for sg: float in [-1.0, 1.0]:
		var side := func(u: float, w: float) -> Vector3:      # u along the ridge, w down to the hem; the cloth hangs between the ridge pole and five pegs
			var y := H * (1.0 - w); var pull := absf(cos(u * PI * 4.0)); var fold := 0.016 * sin(u * PI * 26.0) * w * w * (1.0 - pull * 0.5); return V(sg * (W * w + fold + 0.05 * (pull - 0.6) * w * w * w), y + 0.06 - 0.15 * sin(u * PI) * (1.0 - w * 0.6) - 0.10 * sin(w * PI) + 0.055 * (1.0 - pull) * smoothstep(0.75, 1.0, w), lerpf(-L, L, u) * (1.0 + 0.04 * w))
		var out := V(sg, 0.65, 0).normalized(); m.sheet(side, 60, 16, hue, MB.CLOTH, Vector2(3, 2.2), out)
		for k in range(1, 6): m.tube(range(9).map(func(j: int) -> Vector3: return (side.call(k / 6.0, j / 8.0 * 0.99) as Vector3) + out * 0.004), range(9).map(func(_j: int) -> float: return 0.009), warm.darkened(0.22), MB.CLOTH, 5, 0.0, Vector3.ZERO, false)      # seams
		m.tube(range(25).map(func(j: int) -> Vector3: return side.call(j / 24.0, 0.995)), range(25).map(func(_j: int) -> float: return 0.016), warm.darkened(0.30), MB.CLOTH, 6)      # a rope sewn in the hem
		patch(m, side, 0.18 if sg > 0 else 0.60, 0.42, 0.10, 0.17, out, [Color("8f7a58"), Color("7b5a4a"), Color("6c7560")][kind])
		if sg > 0: patch(m, side, 0.70, 0.62, 0.08, 0.12, out, Color("a88f62"))
		for k in 5: var u := k / 4.0; var a: Vector3 = side.call(u, 0.97); var b := V(sg * (W + 0.40), 0.03, a.z * 1.10); m.ball(a, V(0.03, 0.03, 0.03), Props.ROPE, MB.STRAW, 6, 4); rope(m, a, b + V(0, 0.07, 0), 0.01); peg(m, b, V(sg, 0, a.z * 0.2))
		var flap := func(u: float, w: float) -> Vector3: return V(sg * (W * w * lerpf(1.0, 0.42 + 0.10 * sin(w * PI), u)), H * (1.0 - w) + 0.03, L - 0.02 + 0.10 * sin(u * 5.0 + w * 2.0) * smoothstep(0.0, 0.2, u) + 0.34 * u * w)
		m.sheet(flap, 12, 14, func(u: float, w: float) -> Color: return warm.darkened(0.06 + 0.10 * absf(sin(u * 7.0))).lerp(Color("6f5d42"), 0.5 * smoothstep(0.85, 1.0, w)), MB.CLOTH, Vector2(1, 2), V(0, 0, 1))      # door flaps, tied back
		var knot: Vector3 = flap.call(1.0, 0.62); m.tube([knot + V(-sg * 0.05, 0.02, 0.03), knot + V(sg * 0.12, 0.05, 0.03), knot + V(sg * 0.24, 0.03, -0.10)], [0.014, 0.014, 0.012], Props.RED, MB.CLOTH, 6)
		m.face([V(0, H + 0.02, -L - 0.01), V(sg * W * 0.5, H * 0.5, -L - 0.03), V(sg * W, 0.02, -L), V(0, 0.02, -L)], V(0, 0, -1), warm.darkened(0.12), MB.CLOTH); stitch(m, V(sg * 0.02, H - 0.1, -L - 0.02), V(sg * 0.02, 0.1, -L - 0.015), V(0, 0, -1), Props.ROPE)
		for z: float in [-L - 0.05, L + 0.05]:
			m.tube([V(sg * 1.05, -0.1, z), V(sg * 0.5, 1.16, z), V(0, H + 0.28, z), V(sg * -0.12, H + 0.50, z)], [0.050, 0.043, 0.037, 0.026], Props.OLD.lerp(Haven.GREYWOOD, 0.3), MB.BARK, 8, 0.07); if sg > 0: for k in 4: m.tube([V(-0.05, H + 0.20 + 0.035 * k, z + 0.055), V(0.055, H + 0.23 + 0.035 * k, z + 0.055), V(0.06, H + 0.22 + 0.035 * k, z - 0.055), V(-0.055, H + 0.20 + 0.035 * k, z - 0.055), V(-0.05, H + 0.21 + 0.035 * k, z + 0.055)], [0.013, 0.013, 0.013, 0.013, 0.013], Props.ROPE, MB.STRAW, 5)
	m.tube([V(0, H + 0.06, -L - 0.26), V(0, H - 0.05, -0.3), V(0, H + 0.02, 0.5), V(0, H + 0.07, L + 0.30)], [0.040, 0.043, 0.043, 0.036], Props.OLD, MB.BARK, 8, 0.05)
	# within: a bed of skins on straw, a rolled blanket, a chest with a lamp, boots at the door
	m.sheet(func(u: float, w: float) -> Vector3: return V(lerpf(-1.18, 1.18, u), 0.012, lerpf(-1.45, 1.40, w)), 2, 2, Color("5a4632"), MB.CLOTH, Vector2(3, 3), Vector3.UP)
	for k in 26: var p := V(m.r(-0.95, -0.15), 0.03, m.r(-1.2, 0.85)); m.tube([p, p + V(m.r(-0.12, 0.12), 0.02, m.r(-0.14, 0.14))], [0.007, 0.005], Haven.DRY, MB.STRAW, 3)
	m.sheet(func(u: float, w: float) -> Vector3: var e := absf(u - 0.5) * 2.0; return V(lerpf(-0.92, -0.18, u) + 0.02 * sin(w * 40.0) * e, 0.17 * (1.0 - pow(e, 4.0)) + 0.02 + 0.012 * sin(w * 17.0 + u * 9.0), lerpf(-0.75, 0.72, w) + 0.02 * sin(u * 30.0)), 14, 18, func(u: float, w: float) -> Color: return Color("6e5138").lerp(Color("a78a63"), Haven.waves(u * 4.0, w * 7.0)), MB.CLOTH, Vector2(1, 2), Vector3.UP)
	m.tube([V(-0.92, 0.23, -0.92), V(-0.20, 0.23, -0.92)], [0.125, 0.125], [Color("7d3b33"), Color("3f5a66"), Color("5e6b3c")][kind], MB.CLOTH, 12); for x: float in [-0.74, -0.38]: m.tube([V(x, 0.23, -0.92), V(x + 0.025, 0.23, -0.92)], [0.131, 0.131], Color("4a3424"), MB.LEATHER, 12)
	for k in 3: Mason.hewn(m, T(V(0.66, 0.08 + 0.11 * k, -0.7)), V(0.50, 0.105, 0.38), Props.OAK.darkened(m.r(0, 0.15)), 0.010, Mason.BEAM); m.sheet(func(u: float, w: float) -> Vector3: return V(lerpf(0.40, 0.92, u), 0.36 + 0.06 * sin(w * PI), lerpf(-0.90, -0.50, w)), 2, 6, Props.OLD, MB.WOOD, Vector2(0.5, 0.5), Vector3.UP)
	for x: float in [0.50, 0.82]: m.box(T(V(x, 0.20, -0.505)), V(0.035, 0.34, 0.012), Props.IRON, MB.METAL, 0.004)
	if lit: Haven._lantern(m, V(0.62, 0.80, -0.7)); m.tube([V(0.62, 0.78, -0.7), V(0.62, 0.90, -0.62), V(0.62, 0.78, -0.55)], [0.006, 0.006, 0.006], Props.IRON, MB.METAL, 4)
	for x: float in [0.35, 0.50]: m.tube([V(x, 0.03, 1.05), V(x, 0.05, 0.92), V(x, 0.24, 0.90)], [Vector2(0.045, 0.030), Vector2(0.050, 0.045), Vector2(0.055, 0.055)], Color("4b3626"), MB.LEATHER, 9)
	m.sheet(func(u: float, w: float) -> Vector3: return V(-0.12 - 0.42 * u, H + 0.46 - 0.10 * w * (1.0 - u) - 0.05 * u - 0.03 * sin(u * 5.0), L + 0.05 + 0.05 * sin(u * 6.0)), 10, 3, [Props.RED, Color("3f6474"), Color("b08a34")][kind], MB.CLOTH, Vector2(0.5, 0.2), V(0, 0, 1))      # a pennon
	return m

static func yurt(s: int) -> MB:
	var m := MB.new(s); var R := 1.65; var kind := s % 3; var felt: Color = [Color("a58a68"), Color("9a9080"), Color("8d6f58")][kind]; var dye: Color = [Props.RED, Color("2f5568"), Color("7a4a7a")][kind]; var gold := Color("c9a24e")
	var prof := [[1.0, 0.0], [1.02, 0.5], [0.99, 1.05], [1.09, 1.10], [0.62, 1.72], [0.30, 2.2], [0.09, 2.60]]
	var on := func(a: float, w: float, lift: float) -> Vector3:
		var f := clampf(w, 0, 1) * 6.0; var i := mini(int(f), 5); var t := f - i; var rr: float = lerpf(prof[i][0], prof[i + 1][0], t); var y: float = lerpf(prof[i][1], prof[i + 1][1], t); var sag := 1.0 - 0.05 * absf(cos(a * 6.0)) * smoothstep(0.55, 0.75, w) * smoothstep(1.0, 0.8, w) + 0.008 * sin(a * 24.0) * (1.0 - smoothstep(0.35, 0.5, w)); var k := R * rr * sag + lift; return V(cos(a) * k, y + lift * smoothstep(0.52, 0.6, w), sin(a) * k)
	var gap := 0.24
	m.sheet(func(u: float, w: float) -> Vector3: var g := gap * (1.0 - smoothstep(0.46, 0.50, w)); return on.call(-PI * 1.5 + g + u * (TAU - g * 2), w, 0.0), 96, 60, func(u: float, w: float) -> Color:
		var c := felt.lerp(Props.CANVAS, 0.42 if w > 0.52 else 0.0).darkened(0.07 * (int(u * 9.0) % 2)); c = c.lerp(Color("5a4a38"), 0.55 * smoothstep(0.10, 0.0, w) + 0.22 * smoothstep(0.62, 0.9, Haven.waves(u * 12.0, w * 4.0)))
		return c, MB.CLOTH, Vector2(8, 3), Vector3.UP)
	m.sheet(func(u: float, w: float) -> Vector3: return on.call(-PI * 1.5 + gap + u * (TAU - gap * 2), 0.195 + 0.115 * w, 0.010), 240, 12, func(u: float, w: float) -> Color:      # the woven band under the eave
		var t := absf(fposmod(u * 24.0, 1.0) - 0.5) * 2.0; return gold.darkened(0.1) if w < 0.09 or w > 0.91 else gold if absf(w - 0.25 - t * 0.5) < 0.085 else (felt.lightened(0.15) if absf(w - 0.5) < 0.13 * (1.0 - absf(t * 2.0 - 1.0) * 2.0) + 0.02 else dye), MB.CLOTH, Vector2(8, 0.4), Vector3.UP)
	for w: float in [0.115, 0.190, 0.316]: m.tube(range(41).map(func(j: int) -> Vector3: return on.call(-PI * 1.5 + gap + j / 40.0 * (TAU - gap * 2), w, 0.012)), range(41).map(func(_j: int) -> float: return 0.015), Props.ROPE, MB.STRAW, 5)      # girths
	for k in 9: var a := -PI * 1.5 + gap + (k + 0.5) / 9.0 * (TAU - gap * 2); m.tube(range(8).map(func(j: int) -> Vector3: return on.call(a + 0.10 * sin(j * 0.9) * (1 if k % 2 else -1), 0.52 + 0.46 * j / 7.0, 0.018)), range(8).map(func(_j: int) -> float: return 0.012), Props.ROPE, MB.STRAW, 5); var e: Vector3 = on.call(a, 0.51, 0.02); rope(m, e, on.call(a, 0.115, 0.02), 0.0, 0.010)
	var ring := func(y: float, r0: float, th: float, col: Color, stuff: int) -> void: m.tube(range(25).map(func(j: int) -> Vector3: return V(cos(TAU * j / 24.0) * r0, y, sin(TAU * j / 24.0) * r0)), range(25).map(func(_j: int) -> float: return th), col, stuff, 6, 0.0, Vector3.UP)
	ring.call(2.62, 0.19, 0.030, Props.OAK, MB.WOOD); ring.call(2.72, 0.12, 0.016, Props.OAK, MB.WOOD)      # the crown where smoke goes out
	for i in 12: var a := TAU * i / 12.0; var d := V(cos(a), 0, sin(a)); m.tube([d * 0.62 * R + V(0, 1.80, 0), d * 0.17 + V(0, 2.60, 0), d * -0.16 + V(m.r(-0.03, 0.03), 2.96 + m.r(-0.06, 0.05), 0)], [0.030, 0.026, 0.017], Props.OLD, MB.BARK, 6, 0.05)
	var z := R + 0.03; var wood := Props.DARKW.lerp(dye, 0.25)      # the doorway: carved posts and lintel, the felt rolled up over it
	for sg: float in [-1.0, 1.0]:
		Mason.beam(m, V(sg * 0.40, -0.05, z), V(sg * 0.40, 1.22, z - 0.02), 0.11, 0.12, wood, V(0, 0, 1)); for k in 5: m.ball(V(sg * 0.40, 0.18 + 0.23 * k, z + 0.06), V(0.026, 0.026, 0.014), gold, MB.WOOD, 7, 4)
		m.sheet(func(u: float, w: float) -> Vector3: return V(sg * (0.35 - 0.16 * u * (0.4 + 0.6 * w) - 0.02 * sin(w * 9.0)), 1.12 - 1.08 * w, z - 0.05 + 0.04 * sin(u * 8.0 + w * 3.0) + 0.05 * w), 6, 10, dye.darkened(0.12), MB.CLOTH, Vector2(0.3, 1.1), V(0, 0, 1))
		m.tube([V(sg * 0.33, 0.72, z + 0.03), V(sg * 0.16, 0.66, z + 0.05)], [0.018, 0.016], gold, MB.CLOTH, 6)
	Mason.beam(m, V(-0.56, 1.24, z), V(0.56, 1.24, z), 0.15, 0.14, wood, V(0, 0, 1)); for k in 7: m.box(T(V(-0.42 + 0.14 * k, 1.24, z + 0.075), V(0, 0, PI / 4)), V(0.06, 0.06, 0.015), gold if k % 2 else dye, MB.WOOD, 0.004)
	m.tube([V(-0.46, 1.38, z + 0.05), V(0, 1.36, z + 0.07), V(0.46, 1.38, z + 0.05)], [0.075, 0.080, 0.075], felt.darkened(0.12), MB.CLOTH, 11); for x: float in [-0.28, 0.28]: m.tube([V(x, 1.37, z + 0.06), V(x + 0.02, 1.37, z + 0.06)], [0.084, 0.084], Color("4a3424"), MB.LEATHER, 10)
	Mason.hewn(m, T(V(0, 0.0, z + 0.05)), V(0.80, 0.10, 0.20), wood, 0.02, Mason.BEAM)
	for k in 11: var a := PI / 2 + (0.36 + k * (TAU - 0.72) / 10.0); var p := V(cos(a), 0, sin(a)) * (R + 0.13); if k % 2: peg(m, p, V(cos(a), 0, sin(a)) * 0.6); m.stone(p + V(0.12, 0.03, 0), V(0.10, 0.07, 0.09), Props.GREY, 7); Mason.tuft(m, p * 1.03, 0.18)
	# within: a carpet, a hearth bowl, a chest, cushions
	m.tube([V(0, 0.01, 0), V(0, 0.03, 0)], [R * 0.95, R * 0.95], Color("4b392d"), MB.CLOTH, 24)
	m.sheet(func(u: float, w: float) -> Vector3: return V(lerpf(-0.62, 0.62, u), 0.042, lerpf(-0.55, 1.30, w)), 16, 24, func(u: float, w: float) -> Color: var q := absf(fposmod(u * 4.0, 1.0) - 0.5) + absf(fposmod(w * 6.0, 1.0) - 0.5); return gold if u < 0.08 or u > 0.92 or w < 0.05 or w > 0.95 else (dye.darkened(0.2) if q > 0.5 else dye.lerp(felt, 0.45)), MB.CLOTH, Vector2(1, 1.5), Vector3.UP)
	m.tube([V(0.1, 0.04, -0.3), V(0.1, 0.30, -0.3), V(0.1, 0.42, -0.3), V(0.1, 0.44, -0.3)], [0.13, 0.06, 0.20, 0.17], Props.IRON, MB.METAL, 14); for i in 14: m.stone(V(0.1 + m.r(-0.12, 0.12), 0.45 + m.r(0, 0.04), -0.3 + m.r(-0.12, 0.12)), Vector3.ONE * m.r(0.03, 0.05), Props.glow(Color("ff8a30"), m.r(0.4, 0.95)) if i % 3 else Color("2a2220"), 4)
	for q in [[-0.75, 0.25, dye], [0.80, 0.35, gold.darkened(0.2)], [-0.70, -0.55, felt.darkened(0.3)]]: m.ball(V(q[0], 0.12, q[1]), V(0.24, 0.10, 0.21), q[2], MB.CLOTH, 12, 7)
	return m

# ---------------------------------------------------------------- the merchant
static func stall(s: int) -> MB:
	var m := MB.new(s); var W := 1.25; var kind := s % 3; var dye: Color = [Color("35607a"), Color("6d7a3a"), Props.RED][kind]; var pale := Color("d9c79f"); var up := V(0, 0, 1); var old := Props.OLD.lerp(Haven.GREYWOOD, 0.25)
	for x: float in [-W, W]:
		Mason.beam(m, V(x, -0.1, 0.62), V(x * 1.02, 1.95, 0.66), 0.11, 0.11, old, up); Mason.beam(m, V(x, -0.1, -0.55), V(x, 2.29, -0.55), 0.11, 0.11, old, up); Mason.beam(m, V(x, 1.87, 0.80), V(x, 2.25, -0.66), 0.075, 0.08, old)
		Mason.beam(m, V(x, 1.60, 0.63), V(x * 0.72, 1.94, 0.66), 0.07, 0.07, old, up); Mason.beam(m, V(x, 0.30, -0.5), V(x, 0.80, 0.58), 0.07, 0.05, old, V(1, 0, 0)); m.stone(V(x, 0.02, 0.64), V(0.15, 0.10, 0.14), Props.GREY, 8); m.stone(V(x, 0.02, -0.56), V(0.14, 0.10, 0.15), Props.GREY, 8); Mason.tuft(m, V(x * 1.08, 0, 0.72), 0.2); Mason.tuft(m, V(x * 1.06, 0, -0.62), 0.22)
		for k in 3: m.tube([V(x - 0.065, 1.94 + 0.03 * k, 0.70), V(x + 0.065, 1.95 + 0.03 * k, 0.72), V(x + 0.065, 1.94 + 0.03 * k, 0.58), V(x - 0.065, 1.94 + 0.03 * k, 0.60), V(x - 0.065, 1.95 + 0.03 * k, 0.70)], [0.011, 0.011, 0.011, 0.011, 0.011], Props.ROPE, MB.STRAW, 5)
	Mason.beam(m, V(-W - 0.1, 1.92, 0.70), V(W + 0.1, 1.92, 0.70), 0.08, 0.08, old, up); Mason.beam(m, V(-W - 0.1, 2.27, -0.58), V(W + 0.1, 2.27, -0.58), 0.08, 0.08, old, up)
	for i in 5: Mason.hewn(m, T(V(m.r(-0.03, 0.03), 0.86 + m.r(-0.006, 0.006), 0.12 + i * 0.145), V(0, 0, m.r(-0.003, 0.003))), V(W * 2 + 0.24, 0.05, 0.138), Props.OAK.darkened(m.r(0, 0.14)), 0.010, Mason.BEAM); for x: float in [-W, 0.0, W]: Mason.nail(m, V(x, 0.886, 0.12 + i * 0.145), Vector3.UP, 0.011)      # the counter
	for i in 9:
		var x := -W + 0.13 + i * 0.281; var y0 := m.r(0.04, 0.09); Mason.hewn(m, T(V(x, (y0 + 0.82) / 2, 0.68 + m.r(-0.005, 0.005)), V(0, 0, m.r(-0.012, 0.012))), V(0.268, 0.82 - y0, 0.04), Props.OAK.darkened(m.r(0.05, 0.28)), 0.010, Mason.BEAM); for y: float in [0.18, 0.72]: Mason.nail(m, V(x + m.r(-0.03, 0.03), y, 0.703), up, 0.011)
	for y: float in [0.18, 0.72]: m.board(V(-W, y, 0.645), V(W, y, 0.645), 0.07, 0.035, old, up)
	for y: float in [0.75, 1.35]: for k in 2: Mason.hewn(m, T(V(0, y, -0.52 + 0.15 * k)), V(W * 2, 0.035, 0.145), old.darkened(0.08 * k), 0.008, Mason.BEAM)
	m.sheet(func(u: float, w: float) -> Vector3: return V(lerpf(-W, W, u), lerpf(2.25, 0.05, w), -0.60 + 0.03 * sin(u * 21.0) * w), 40, 6, func(u: float, w: float) -> Color: return pale.darkened(0.30 + 0.08 * sin(u * 21.0)).lerp(Color("5a4a38"), 0.6 * smoothstep(0.85, 1.0, w)), MB.CLOTH, Vector2(3, 2), V(0, 0, 1))      # a cloth hangs behind
	var awn := func(u: float, w: float) -> Vector3: var ww := minf(w / 0.86, 1.0); var dn := maxf(w - 0.86, 0.0) / 0.14; var scal := 0.11 * sqrt(absf(sin(u * PI * 12.0))); return V(lerpf(-W - 0.2, W + 0.2, u), lerpf(2.42, 2.03, ww) - 0.09 * sin(ww * PI) - 0.045 * absf(sin(u * PI * 2.0)) * ww + 0.006 * sin(u * PI * 48.0) * ww - dn * (0.16 + scal), lerpf(-0.72, 0.98, ww) + dn * 0.02 + 0.012 * sin(u * 40.0) * dn)
	m.sheet(awn, 96, 18, func(u: float, w: float) -> Color: return (dye if int(u * 12.0 + 0.01) % 2 else pale).lerp(Color("6f5d42"), 0.28 * smoothstep(0.55, 0.9, Haven.waves(u * 6.0 + s, w * 3.0))).darkened(0.10 * smoothstep(0.90, 0.86, w) * smoothstep(0.80, 0.86, w)), MB.CLOTH, Vector2(2.8, 2), V(0, 1, 0.3))
	for k in 12: var p: Vector3 = awn.call((k + 0.5) / 12.0, 1.0); m.ball(p - V(0, 0.02, 0), V(0.020, 0.028, 0.020), Color("c9a24e"), MB.CLOTH, 6, 5)      # tassels
	for k in range(1, 12): m.tube(range(7).map(func(j: int) -> Vector3: return (awn.call(k / 12.0, j / 6.0 * 0.86) as Vector3) + V(0, 0.004, 0)), range(7).map(func(_j: int) -> float: return 0.006), pale.darkened(0.35), MB.CLOTH, 4, 0.0, Vector3.ZERO, false)
	patch(m, awn, 0.255, 0.30, 0.07, 0.16, V(0, 1, 0.25).normalized(), Color("8f7a58"))
	# on the shelves: jars and bottles, a row of books, cheeses; on the counter: baskets of fruit, loaves, cloth in rolls, a pair of scales
	var clay := [Color("a5603c"), Color("566b6b"), Color("8d7a55"), Color("6f4a3a")]
	for i in 6: var x := -1.05 + i * 0.41; var y := 0.77 if i % 2 else 1.37; Props.jar(m, V(x, y, -0.44), m.r(0.75, 1.1), clay[i % 4]); m.tube([V(x, y + 0.32, -0.44), V(x, y + 0.36, -0.44)], [0.055, 0.045], pale.darkened(0.2), MB.CLOTH, 9)
	for i in 5: var x := -0.88 + i * 0.41; var y := 1.37 if i % 2 else 0.77; var c: Color = [Color("3f6b52"), Color("6d4a7a"), Color("9a6a2c"), Color("2f5a70"), Color("7a2f34")][i]; m.tube([V(x, y, -0.40), V(x, y + 0.13, -0.40), V(x, y + 0.17, -0.40), V(x, y + 0.23, -0.40)], [0.045, 0.045, 0.018, 0.018], Props.glow(c, 0.06), MB.METAL, 10); m.tube([V(x, y + 0.23, -0.40), V(x, y + 0.26, -0.40)], [0.019, 0.016], Props.OAK, MB.WOOD, 7)
	for q in [[-0.98, 0.36, 0.20, 0], [-0.52, 0.38, 0.18, 1], [-0.08, 0.40, 0.19, 2]]:
		var p := V(q[0], 0.885, q[1]); m.tube([p, p + V(0, 0.05, 0), p + V(0, 0.11, 0), p + V(0, 0.125, 0)], [q[2] * 0.80, q[2] * 0.95, q[2], q[2] * 1.02], Props.ROPE.darkened(0.25), MB.STRAW, 16, 0.02)
		for i in 15: var a := i * 2.4; var d: float = q[2] * 0.80 * sqrt(i / 15.0); var r: float = [0.050, 0.044, 0.060][q[3]]; var c: Color = [[Color("b5402e"), Color("c97a3a")], [Color("7d9a3c"), Color("a6b04a")], [Color("c9a06a"), Color("a87a44")]][q[3]][i % 2]; m.ball(p + V(cos(a) * d, 0.12 + 0.05 * (1.0 - d / q[2]), sin(a) * d), V(r, r * (0.90 if q[3] < 2 else 0.72), r), m.shade(c), MB.LEATHER, 9, 6); if q[3] < 2 and i < 9: m.tube([p + V(cos(a) * d, 0.12 + r + 0.03, sin(a) * d), p + V(cos(a) * d + 0.008, 0.12 + r + 0.06, sin(a) * d)], [0.004, 0.003], Props.DARKW, MB.WOOD, 3)
	for i in 3: var c: Color = [Color("50708a"), Color("8a3f4a"), Color("b39a4a")][i]; var y := 0.955 + (0.12 if i == 2 else 0.0); var z := 0.28 + 0.15 * i - (0.225 if i == 2 else 0.0); m.tube([V(0.86, y, z), V(1.28, y, z)], [0.070, 0.070], c, MB.CLOTH, 13); m.tube([V(0.855, y, z), V(0.853, y, z)], [0.045, 0.045], c.darkened(0.35), MB.CLOTH, 11); m.tube([V(0.850, y, z), V(0.848, y, z)], [0.018, 0.018], Props.OAK, MB.WOOD, 8)
	var gold := Color("c79a3e"); m.tube([V(0.45, 0.885, 0.40), V(0.45, 0.905, 0.40), V(0.45, 0.92, 0.40), V(0.45, 1.25, 0.40)], [0.075, 0.07, 0.014, 0.010], gold, MB.METAL, 10); m.tube([V(0.29, 1.255, 0.40), V(0.45, 1.235, 0.40), V(0.61, 1.215, 0.40)], [0.008, 0.012, 0.008], gold, MB.METAL, 6)
	for sg: float in [-1.0, 1.0]:
		var e := V(0.45 + sg * 0.16, 1.235 - sg * 0.02, 0.40); for k in 3: var a := TAU * k / 3.0; m.tube([e, e + V(cos(a) * 0.065, -0.17, sin(a) * 0.065)], [0.003, 0.003], gold, MB.METAL, 3)
		m.tube([e - V(0, 0.19, 0), e - V(0, 0.17, 0), e - V(0, 0.168, 0)], [0.035, 0.070, 0.066], gold, MB.METAL, 11)
	for i in 7: m.tube([V(0.70 + 0.022 * i, 0.887, 0.62 + 0.03 * sin(i * 2.0)), V(0.70 + 0.022 * i, 0.893, 0.62 + 0.03 * sin(i * 2.0))], [0.016, 0.016], gold, MB.METAL, 8)      # coins
	for i in 7:      # hung from the front bar: herbs, garlic, sausages, a hare's pelt
		var x := -1.0 + i * 0.30; var q := V(x, 1.89, 0.72); m.tube([q, q - V(0, 0.10, -0.01)], [0.006, 0.006], Props.ROPE, MB.STRAW, 4); q.y -= 0.10
		if i % 3 == 0: for k in 11: var a := k * 2.4; m.tube([q, q + V(cos(a) * 0.03, -0.14, sin(a) * 0.03), q + V(cos(a) * 0.075, -0.26 - 0.03 * (k % 3), sin(a) * 0.06)], [0.008, 0.012, 0.003], Color("6c7c3c").lerp(Color("9a8a4a"), m.r(0, 1)), MB.STRAW, 4)
		elif i % 3 == 1: for k in 8: m.ball(q - V(0.028 * (1 if k % 2 else -1), 0.035 * k, 0.0), V(0.034, 0.036, 0.034), Color("dcd2bc").darkened(m.r(0, 0.12)), MB.LEATHER, 8, 6)
		else: for k in 3: m.tube(range(7).map(func(j: int) -> Vector3: var a := PI * j / 6.0; return q + V(-0.045 + 0.045 * k + cos(a) * 0.022, -sin(a) * (0.20 - 0.03 * k), 0.012 * k)), [0.010, 0.017, 0.018, 0.018, 0.018, 0.017, 0.010], Color("8a4634").darkened(0.06 * k), MB.LEATHER, 7)
	Haven._lantern(m, V(1.02, 1.90, 0.60))
	Mason.hewn(m, T(V(-0.62, 0.52, 0.735), V(0.05, 0, 0.03)), V(0.46, 0.30, 0.025), Color("3a3430"), 0.010, Mason.BEAM); for k in 3: for j in 5: if (k * 3 + j * 2) % 7 != 3: m.box(T(V(-0.79 + 0.082 * j, 0.60 - 0.075 * k, 0.752), V(0.05, 0, 0.03)), V(m.r(0.03, 0.06), 0.014, 0.004), Color("d8d2c0"), MB.STONE, 0.001)      # prices in chalk
	return m

# ---------------------------------------------------------------- on stilts
static func hut(s: int) -> MB:
	var m := MB.new(s); var F := 1.5; var W := 2.9; var D := 2.3; var kind := s % 3; var paint: Color = [Color("8a5a3c"), Color("4d6660"), Color("7b3f31")][kind]; var grey := Haven.GREYWOOD.lerp(Props.OLD, 0.45); var wet := Props.DARKW.darkened(0.25)
	for x: float in [-1.5, 0.0, 1.5]:
		for z: float in [-1.2, 1.2]:
			m.tube([V(x * 1.06, -2.4, z * 1.06), V(x * 1.04 + 0.02, -0.2, z * 1.04), V(x * 1.02, 0.55, z * 1.02), V(x, F + 0.1, z)], [0.135, 0.125, 0.115, 0.105], [wet, wet.lerp(Haven.MOSS, 0.35), grey.darkened(0.25), grey.darkened(0.12)], MB.BARK, 10, 0.05)
			for k in 4: m.tube([V(x * 1.01, F - 0.30 + 0.034 * k, z * 1.01), V(x * 1.01, F - 0.27 + 0.034 * k, z * 1.01)], [0.130, 0.130], Props.ROPE, MB.STRAW, 10)
			for k in 5: var a := m.r(0, TAU); m.ball(V(x * 1.04 + cos(a) * 0.12, m.r(-0.1, 0.40), z * 1.04 + sin(a) * 0.12), V(0.035, 0.03, 0.035), Color("8f8a80").darkened(m.r(0, 0.3)), MB.STONE, 6, 4)      # shells on the wet wood
	for z: float in [-1.22, 1.22]: for sg: float in [-1.0, 1.0]: Mason.beam(m, V(sg * 1.52, 0.18, z), V(sg * 0.05, F - 0.12, z), 0.09, 0.07, grey, V(0, 0, 1), true); Mason.beam(m, V(sg * 1.95, F - 0.10, z), V(sg * 0.02, F - 0.10, z), 0.12, 0.13, grey.darkened(0.15), V(0, 0, 1))
	for x: float in [-1.5, 0.0, 1.5]: Mason.beam(m, V(x, F - 0.05, -1.55), V(x, F - 0.05, 2.0), 0.12, 0.10, grey.darkened(0.2))
	for i in 17: var x := -1.98 + i * 0.2475; Mason.hewn(m, T(V(x, F + m.r(-0.006, 0.008), 0.225 + m.r(-0.03, 0.03)), V(0, m.r(-0.008, 0.008), 0)), V(0.232, 0.06, 3.48), grey.darkened(m.r(0, 0.25)), 0.012, Mason.BEAM); for z: float in [-1.2, 1.2, 1.86]: Mason.nail(m, V(x + m.r(-0.04, 0.04), F + 0.034, z), Vector3.UP, 0.011)
	var cz := -0.1; var H := F + 1.68; m.box(T(V(0, F + 0.82, cz)), V(W - 0.2, 1.5, D - 0.2), Color("1f1914"))
	var flat := func(_x: float) -> float: return H
	var gable := func(x: float) -> float: return H + 1.18 * (1.0 - absf(x) / (D / 2)) * 0.96
	for turn in 4:
		m.at = T(V(0, 0, cz)) * T(Vector3.ZERO, V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var hs := [[-0.55, F, 0.66, 1.36], [0.6, F + 0.66, 0.58, 0.60]] if turn == 0 else ([[0.0, F + 0.72, 0.44, 0.44]] if turn == 1 else [])
		Haven._planks(m, -w / 2, w / 2, F + 0.03, flat if turn % 2 == 0 else gable, d, grey.darkened(0.08), hs)
		for e: float in [-1.0, 1.0]: Mason.beam(m, V(e * (w / 2 - 0.02), F, d + 0.02), V(e * (w / 2 - 0.02), H, d + 0.02), 0.13, 0.12, Props.DARKW, V(0, 0, 1))
		if turn != 0 and hs: Haven._window(m, 0.0, F + 0.94, d + 0.03, 0.40, 0.40, paint, false, true, 0.35)
		if turn % 2: Mason.beam(m, V(-w / 2, H, d + 0.03), V(w / 2, H, d + 0.03), 0.10, 0.10, Props.DARKW, V(0, 0, 1))
	m.at = T(V(0, F, cz)); Haven._door(m, -0.55, D / 2 + 0.02, 0.60, 1.26, paint); m.at = T(V(0, 0, cz)); Haven._window(m, 0.6, F + 0.97, D / 2 + 0.05, 0.54, 0.54, paint, kind != 1, true, 0.45)
	Haven._thatch(m, W - 0.05, D, H, 1.20, 0.30, 2.0 + s, Color("a08a55")); m.at = Transform3D.IDENTITY
	# rail along the free sides, with a net over it, fish in a row, a lantern on a crook, a crab pot, a coil of rope
	for q in [[V(-1.98, F, 1.88), V(-1.14, F, 1.88)], [V(-0.22, F, 1.88), V(1.98, F, 1.88)], [V(1.98, F, 1.88), V(1.98, F, 1.15)], [V(-1.98, F, 1.88), V(-1.98, F, 1.15)]]:
		var a: Vector3 = q[0]; var b: Vector3 = q[1]; var n := maxi(1, roundi(a.distance_to(b) / 0.75)); for k in n + 1: var p := a.lerp(b, float(k) / n); m.tube([p, p + V(m.r(-0.015, 0.015), 0.66, 0)], [0.036, 0.031], grey, MB.BARK, 7, 0.05)
		for y: float in [0.34, 0.63]: m.tube([a + V(0, y, 0), a.lerp(b, 0.5) + V(0, y - 0.02, 0), b + V(0, y, 0)], [0.028, 0.026, 0.028], grey.lightened(0.05), MB.BARK, 7, 0.05)
	Shore.net(m, func(u: float, v: float) -> Vector3: return V(lerpf(0.15, 1.20, u), F + 0.65 - v * (0.55 + 0.12 * sin(u * PI)) , 1.93 + 0.04 * sin(u * 11.0) * v), 11, 8, Shore.NET, 0.007)
	for k in 3: Shore._float(m, V(0.28 + 0.34 * k, F + 0.10, 1.98), 0.05, Shore.CORK if k % 2 else Shore.SAIL)
	m.tube([V(1.40, F + 1.16, 1.06), V(1.46, F + 1.20, 1.62)], [0.020, 0.016], Props.OLD, MB.WOOD, 6); Haven._lantern(m, V(1.46, F + 1.19, 1.58)); rope(m, V(-1.42, F + 1.30, 1.12), V(-0.98, F + 1.30, 1.12), 0.03, 0.008); for k in 3: Shore.fish(m, T(V(-1.36 + 0.14 * k, F + 1.28, 1.12), V(0, 0.3 * k, 0)), 0.26)
	for k in 3: m.tube(range(17).map(func(j: int) -> Vector3: return V(1.62 + cos(TAU * j / 16.0) * (0.17 - 0.012 * k), F + 0.055 + 0.038 * k, 1.42 + sin(TAU * j / 16.0) * (0.17 - 0.012 * k))), range(17).map(func(_j: int) -> float: return 0.020), Props.ROPE, MB.STRAW, 5)
	Haven._bucket(m, V(-1.70, F + 0.03, 1.40), 0.78)
	for x: float in [-1.0, -0.36]: m.tube([V(x, -1.6, 2.62), V(x, F + 0.10, 2.02), V(x, F + 0.66, 1.90)], [0.050, 0.044, 0.036], grey, MB.BARK, 8, 0.05)      # the ladder
	for i in 9: var y := -0.55 + i * 0.255; var z := lerpf(2.62, 2.02, (y + 1.6) / (F + 1.7)); m.tube([V(-1.08, y, z + 0.02), V(-0.28, y + m.r(-0.012, 0.012), z + 0.02)], [0.028, 0.028], grey.lightened(0.05), MB.BARK, 7, 0.05); for x: float in [-1.0, -0.36]: m.tube([V(x, y - 0.035, z + 0.01), V(x, y + 0.035, z)], [0.062, 0.062], Props.ROPE, MB.STRAW, 8)
	return m
