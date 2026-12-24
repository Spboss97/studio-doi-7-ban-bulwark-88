extends RefCounted
## Things that only the sixth land has (the drowned lake, where the ship of the children went down). world.gd finds them by their names: c06_NAME lives in vat_c06.gd.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c06_anchor": ["clean", Vector2(0.95, 0), Vector2.ZERO, [[Vector3(-0.85, 1.15, 0.35), Color("8fe6dc"), 1.3, 4.5, false]], 0],
	"c06_names": ["clean", Vector2(2.7, 0.55), Vector2.ZERO, [[Vector3(-0.55, 0.45, 0.55), Color("ffc27a"), 1.0, 3.6, false]], 0],
	"c06_buoy": ["low", Vector2(0.80, 0), Vector2.ZERO, [[Vector3(0, 1.95, 0), Color("8fe6dc"), 1.5, 5.5, false]], 1]}
const RUST := Color("5d4236"); const DEEP := Color("33343a"); const ORANGE := Color("8a5433"); const WET := Color("5b5347"); const DRY := Color("857a68"); const GHOST := Color("a5f2e6"); const WEED := Color("3c5236"); const BRASS := Color("7d7a4c")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(600 + i * 23 + kind.length())
	match kind:
		"c06_anchor": _anchor(m, i)
		"c06_names": _names(m, i)
		"c06_buoy": _buoy(m, i)
	return [m]

## Iron that has lain in the lake: dark, with rust where the noise is high.
static func iron(m: MB, p: Vector3) -> Color: return DEEP.lerp(RUST, smoothstep(-0.45, 0.25, Relics.nz(p * 3.1 + V(7, 0, 0)))).lerp(ORANGE, 0.75 * smoothstep(0.15, 0.65, Relics.nz(p * 5.3))) * m.r(0.94, 1.06)

## A chain laid along pts: oval links, each turned a quarter against the last. s: the length of a link.
static func chain(m: MB, pts: Array, s: float, th := 0.0) -> void:
	th = th if th > 0 else s * 0.13; var step := s * 0.66; var left := 0.0; var n := 0
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; var L := a.distance_to(b); var d := (b - a) / maxf(L, 0.0001); var x := (Vector3.UP if absf(d.y) < 0.85 else Vector3.RIGHT).cross(d).normalized(); var y := d.cross(x)
		while left < L:
			var p := a + d * left; var side := x if n % 2 else y; var ring := []; n += 1; left += step
			for k in 9: var t := TAU * k / 8.0; ring.append(p + d * cos(t) * s * 0.5 + side * sin(t) * s * 0.30)
			m.tube(ring, ring.map(func(_q): return th), iron(m, p), MB.METAL, 5, 0.0, d.cross(side), false)
		left -= L

## Weed that hangs down from p, limp and dripping.
static func weed(m: MB, p: Vector3, tall: float, col := WEED) -> void:
	var a := m.r(0, TAU); var side := V(cos(a), 0, sin(a)) * m.r(0.012, 0.022); var c := m.shade(col, 0.25)
	m.sheet(func(u: float, v: float) -> Vector3: return p + side * (u - 0.5) * 2.0 * (1.0 - 0.7 * v) - V(0, tall * v, 0) + side.cross(Vector3.UP).normalized() * sin(v * 9.0 + a) * 0.02, 1, 5, func(_u: float, v: float) -> Color: return c.lightened(0.12 * v), MB.LEATHER, Vector2.ONE, side.cross(Vector3.UP))

## A child's boat, cut from one piece of wood, with a rag for a sail. It is s long and points to +x.
static func toy(m: MB, t: Transform3D, s: float, col: Color, sail: Color) -> void:
	var o := m.at; m.at = o * t * Transform3D(Basis.from_scale(Vector3.ONE * s), Vector3.ZERO)
	Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * PI; var x := w * 2.0 - 1.0; var b := 0.22 * (1.0 - pow(absf(x), 2.4)) + 0.004; return V(x * 0.5, 0.10 - sin(a) * 0.17 * (1.0 - 0.45 * pow(absf(x), 3.0)) + 0.05 * x * x, cos(a) * b), 10, 10, col, MB.WOOD, Vector2(0.5, 1), V(0, 0.1, 0))
	m.sheet(func(u: float, v: float) -> Vector3: var x := v * 2.0 - 1.0; return V(x * 0.49, 0.085 + 0.05 * x * x, (u - 0.5) * 0.42 * (1.0 - pow(absf(x), 2.4))), 2, 8, col.darkened(0.35), MB.WOOD); m.tube([V(0.04, 0.05, 0), V(0.03, 0.78, 0)], [0.022, 0.014], DRY, MB.WOOD, 5)
	m.sheet(func(u: float, v: float) -> Vector3: return V(0.03 - 0.30 * u * (1.0 - 0.25 * v), 0.20 + 0.50 * v, 0.07 * sin(u * PI) * (1.0 - 0.5 * v)), 4, 4, func(u: float, v: float) -> Color: return sail.darkened(0.25 * absf(sin(u * 7.0 + v * 9.0))), MB.CLOTH, Vector2.ONE, V(0, 0, 1)); m.at = o

## A small lamp that burns with the cold light of the lake; p: where it hangs from.
static func lamp(m: MB, p: Vector3, k := 1.0) -> void:
	var top := p - V(0, 0.12, 0) * k; m.tube([p, top], [0.006 * k, 0.006 * k], DEEP, MB.METAL, 4); Wares.turned(m, top - V(0, 0.30, 0) * k, [Vector2(0.0, 0.0), Vector2(0.085, 0.0), Vector2(0.085, 0.03), Vector2(0.06, 0.035)].map(func(q): return q * k), RUST, MB.METAL, 8)
	Wares.turned(m, top - V(0, 0.08, 0) * k, [Vector2(0.095, 0.0), Vector2(0.09, 0.02), Vector2(0.03, 0.07), Vector2(0.012, 0.09), Vector2(0.0, 0.09)].map(func(q): return q * k), RUST, MB.METAL, 8); m.ball(top - V(0, 0.175, 0) * k, V(0.052, 0.085, 0.052) * k, Props.glow(GHOST, 0.75), MB.SKIN, 9, 7)
	for i in 4: var a := PI / 4 + PI / 2 * i; var d := V(cos(a), 0, sin(a)) * 0.075 * k; m.tube([top + d - V(0, 0.07, 0) * k, top + d - V(0, 0.27, 0) * k], [0.006 * k, 0.006 * k], DEEP, MB.METAL, 4)

## The anchor of the ship that was left behind. One arm has sunk into the shore; from its stock hang the boats the children had whittled.
static func _anchor(m: MB, s: int) -> void:
	var lean := T(V(0.18, 0.10, 0.0), V(-0.16, 0.25 - 0.5 * s, 0.42)); m.at = lean
	var shank := []; var th := []
	for k in 9: var t := k / 8.0; shank.append(V(0, 0.04 + 2.02 * t, 0)); th.append(Vector2(lerpf(0.105, 0.070, t), lerpf(0.125, 0.085, t)))
	m.tube(shank, th, range(9).map(func(k): return iron(m, shank[k])), MB.METAL, 8, 0.05)
	for sg: float in [-1.0, 1.0]:
		var arm := []; var w := []
		for k in 9: var t := k / 8.0; var a := t * 1.28 * sg; arm.append(V(sin(a) * 0.80, 0.80 - cos(a) * 0.80, 0)); w.append(Vector2(lerpf(0.135, 0.050, t), lerpf(0.115, 0.060, t)))
		m.tube(arm, w, range(9).map(func(k): return iron(m, arm[k])), MB.METAL, 8, 0.05)
		var tip: Vector3 = arm[8]; var out := (arm[8] - arm[7]).normalized() as Vector3; var in_ := V(-out.y * sg, out.x * sg, 0) * 1.0; var b := Basis(V(0, 0, 1), out, V(0, 0, 1).cross(out))      # the fluke: a spade across the arm
		Wares.plate(m, Transform3D(b, tip - out * 0.12 + in_ * 0.05), [Vector2(-0.21, -0.20), Vector2(0.21, -0.20), Vector2(0.17, 0.02), Vector2(0.0, 0.26), Vector2(-0.17, 0.02)], 0.055, iron(m, tip), MB.METAL)
	m.tube([V(0, 1.72, -0.98), V(0, 1.74, -0.5), V(0, 1.75, 0), V(0, 1.74, 0.5), V(0, 1.72, 0.98)], [0.055, 0.085, 0.115, 0.085, 0.055], WET, MB.WOOD, 9, 0.06)      # the stock is of oak, hooped with iron
	for z: float in [-0.72, -0.28, 0.28, 0.72]: m.tube([V(0, 1.735, z - 0.03), V(0, 1.735, z + 0.03)], [0.116 - 0.052 * absf(z), 0.116 - 0.052 * absf(z)], iron(m, V(0, 1, z)), MB.METAL, 9)
	var ring := []; for k in 15: var a := TAU * k / 14.0; ring.append(V(sin(a) * 0.17, 2.16 + 0.17 * cos(a), 0))
	m.tube(ring, ring.map(func(_q): return 0.028), iron(m, V(0, 2, 0)), MB.METAL, 7, 0.0, V(0, 0, 1), false); m.at = Transform3D.IDENTITY
	var top := lean * V(0, 2.02, 0); var ch := [top]; for k in 5: ch.append(top.lerp(V(-1.05, 0.05, -0.32), (k + 1) / 5.0) - V(0, 0.30 * sin(PI * (k + 1) / 5.0), 0))
	for k in 11: var a := PI * 1.12 - k * 0.34; ch.append(V(cos(a) * (0.98 + 0.05 * sin(k * 2.0)), 0.045, sin(a) * 0.86 * (-1.0) + 0.06))
	chain(m, ch, 0.155); var rope := func(z: float, drop: float) -> Vector3: var a := lean * V(0, 1.735, z); var b := a - V(0, drop, 0); Wares.cord(m, [a + V(0, 0.09, 0), a + V(0.02, -0.1, 0.0), b], 0.008); return b
	var cols := [Color("8c4a3a"), Color("4c6a78"), Color("8a7a4a"), Color("6b7a55")]
	for k in 4: var z: float = [-0.88, -0.42, 0.42, 0.62][k]; var p: Vector3 = rope.call(z, [0.62, 0.40, 0.52, 0.86][k]); toy(m, T(p - V(0, 0.25, 0), V(m.r(-0.15, 0.15), m.r(-0.9, 0.9), m.r(-0.2, 0.2))), m.r(0.32, 0.42), cols[(k + s) % 4], Color("b9b2a0"))
	lamp(m, rope.call(0.90, 0.16), 1.15)
	for k in 5: var a := 0.5 + k * 0.42; toy(m, T(V(cos(a) * 0.72, 0.03, sin(a) * 0.70), V(m.r(-0.2, 0.2), m.r(0, TAU), m.r(-0.12, 0.12))), m.r(0.22, 0.30), cols[(k + 1) % 4], Color("a9a392"))      # and some have put theirs down here since
	for k in 12: weed(m, lean * V(m.r(-0.06, 0.06), m.r(0.7, 1.7), m.r(-0.06, 0.06)) if k < 6 else lean * V(m.r(-0.65, -0.2), 0.32, 0), m.r(0.15, 0.40))
	for k in 16: var y := m.r(0.1, 1.0); var a := m.r(0, TAU); m.ball(lean * V(cos(a) * 0.10, y, sin(a) * 0.12), V(0.022, 0.018, 0.022) * m.r(0.7, 1.5), Color("a8a596").darkened(m.r(0, 0.3)), MB.STONE, 6, 4)      # barnacles
	for k in 7: var a := m.r(0, TAU); m.rock(V(cos(a) * 0.55, 0.01, sin(a) * 0.45), V(0.13, 0.09, 0.12) * m.r(0.6, 1.3), Props.GREY, 6, 1)
	Wares.foot(m, 0.80, 0.70, 14, 10)

## The boards that bore the names of the ships, hung up between two ribs. Somebody has planed the names away, one after the other.
static func _names(m: MB, s: int) -> void:
	for sg: float in [-1.0, 1.0]:      # the ribs of a hull, bent as they grew
		var rib := []; var th := []
		for k in 9: var t := k / 8.0; rib.append(V(sg * (1.12 + 0.26 * sin(t * 2.5) - 0.10 * t), -0.15 + 2.30 * t, 0.10 * sin(t * 3.0))); th.append(Vector2(0.075, 0.095) * lerpf(1.15, 0.75, t))
		m.tube(rib, th, range(9).map(func(k): return WET.lerp(DRY, k / 9.0)), MB.WOOD, 7, 0.08); for k in 4: Wares.pip(m, rib[2 + k] + V(0, 0, 0.075), V(0, 0, 1), 0.016, ORANGE)
		m.tube([V(sg * 1.30, -0.1, -0.55), V(sg * 1.27, 1.25, 0.0)], [0.045, 0.035], WET, MB.WOOD, 6, 0.08)
	m.tube([V(-1.42, 2.00, 0.03), V(-0.5, 2.05, 0.02), V(0.5, 2.04, 0.02), V(1.42, 1.98, 0.03)], [0.045, 0.055, 0.055, 0.045], DRY, MB.WOOD, 8, 0.07)
	for sg: float in [-1.0, 1.0]: for k in 4: Wares.cord(m, range(9).map(func(j): return V(sg * (1.10 + 0.035 * k), 2.02 + 0.085 * cos(TAU * j / 8.0), 0.03 + 0.105 * sin(TAU * j / 8.0))), 0.014)
	var boards := [[-0.10, 1.70, 1.62, 0.25, 0.04], [0.16, 1.31, 1.80, 0.27, -0.05], [-0.18, 0.93, 1.42, 0.24, 0.07], [0.22, 0.56, 1.30, 0.22, -0.13]]; var tints := [Color("3f5a66"), Color("6d3b33"), Color("4f5b3f"), Color("6a5a3a")]
	for k in 4:
		var B: Array = boards[k]; var t := T(V(B[0], B[1], 0.10 + 0.01 * k), V(-0.05, 0.02 * k, B[4] * (1.0 if s % 2 == 0 else -1.0))); board(m, t, B[2], B[3], tints[(k + s) % 4], k + s)
		for sg: float in [-1.0, 1.0]: var a: Vector3 = t * V(sg * (B[2] / 2 - 0.16), B[3] / 2 - 0.03, 0.0); var up := V(a.x + sg * 0.03, 2.0 if k == 0 else a.y + 0.20, 0.04); Wares.cord(m, [a, a.lerp(up, 0.5) + V(0.01, 0, 0.02), up], 0.010)
	board(m, T(V(0.55, 0.16, 0.52), V(-1.12, 0.22, 0.05)), 1.25, 0.25, Color("5a4a52"), 7 + s)      # one has fallen
	for k in 3: var p := V(-0.62 + 0.16 * k, 0.0, 0.50 + 0.07 * (k % 2)); Relics.candle(m, p, [0.22, 0.14, 0.18][k], 0.045)
	toy(m, T(V(-0.98, 0.03, 0.46), V(0, 0.7, 0.05)), 0.30, Color("8c4a3a"), Color("b9b2a0")); for k in 3: Wares.cord(m, range(17).map(func(j): var a: float = TAU * j / 16.0 + k; var q: float = 0.20 + 0.022 * k; return V(1.20 + q * sin(a) * 0.55, 0.92 + q * 1.25 * cos(a), 0.17 + 0.030 * k)), 0.022)      # the rope of one of them, hung on its rib
	for k in 9: weed(m, V(m.r(-1.2, 1.2), 2.03, 0.08), m.r(0.12, 0.35))
	Wares.foot(m, 1.25, 0.25, 16, 8)

## A name board: a moulded edge, old paint, and in the middle bare wood where a plane went over the letters; the first or the last stroke is still there.
static func board(m: MB, t: Transform3D, L: float, h: float, paint: Color, s: int) -> void:
	var o := m.at; m.at = o * t; var e := h * 0.36; var out := []
	for q in [[-1, -0.5], [-0.93, -1], [0.93, -1], [1, -0.5], [1.05, 0], [1, 0.5], [0.93, 1], [-0.93, 1], [-1, 0.5], [-1.05, 0]]: out.append(Vector2(q[0] * L / 2, q[1] * h / 2))
	Wares.plate(m, T(Vector3.ZERO), out, 0.045, WET.lerp(DRY, 0.4))
	m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * L * 0.94; var y := (v - 0.5) * h * 0.80; var g := smoothstep(0.36, 0.30, absf(u - 0.5)) * smoothstep(0.42, 0.34, absf(v - 0.5)); return V(x, y, 0.032 - 0.013 * g - 0.004 * g * absf(sin(u * 46.0 + v * 3.0))), 40, 8, func(u: float, v: float) -> Color:
		var g := smoothstep(0.36, 0.31, absf(u - 0.5) + 0.03 * Relics.nz(V(u * 9, v * 5, s))) * smoothstep(0.44, 0.36, absf(v - 0.5)); var worn := smoothstep(0.05, 0.5, Relics.nz(V(u * 11.0, v * 3.0, s * 3.0)))
		return paint.lerp(DRY, 0.8 * worn).lerp(Color("b39c78").darkened(0.16 * absf(sin(u * 40.0 + v * 5.0))), g), MB.WOOD, Vector2(L, h), V(0, 0, 1))
	var rim := out.duplicate(); rim.append(out[0]); m.tube(rim.map(func(q): return V(q.x * 0.985, q.y * 0.94, 0.030)), rim.map(func(_q): return 0.012), Color("8f7c4a"), MB.WOOD, 5, 0.0, V(0, 0, 1), false)
	var x0 := -L * 0.33 if s % 2 else L * 0.29; for q in [[[0, -1], [0, 1]], [[0, 1], [0.6, 0.1]], [[0, 0.0], [0.5, -1]]].slice(0, 2 + s % 2): m.tube([V(x0 + q[0][0] * e * 0.7, q[0][1] * e * 0.6, 0.026), V(x0 + q[1][0] * e * 0.7, q[1][1] * e * 0.6, 0.026)], [0.011, 0.009], Color("a8915a"), MB.WOOD, 5)
	for sg: float in [-1.0, 1.0]: Wares.pip(m, V(sg * L * 0.44, 0, 0.034), V(0, 0, 1), 0.018, ORANGE)
	m.at = o

## A buoy with a bell: the swell rings it. It marks where the ship went down.
static func _buoy(m: MB, s: int) -> void:
	m.at = T(V(0, 0.02, 0), V(0.07, s * 1.3, -0.09)); var prof := [[0.0, -0.42], [0.30, -0.40], [0.62, -0.22], [0.76, -0.02], [0.78, 0.10], [0.72, 0.20], [0.58, 0.27], [0.30, 0.30], [0.0, 0.31]]
	Relics.skin(m, 8, 28, func(i: int, j: int) -> Vector3: var a := TAU * j / 28.0; var r: float = prof[i][0] * (1.0 - 0.03 * maxf(0.0, Relics.nz(V(cos(a) * 2, i, sin(a) * 2)))); return V(cos(a) * r, prof[i][1], sin(a) * r), func(i: int, j: int) -> Color:
		var a := TAU * j / 28.0; var y: float = prof[i][1]; var n := j / 2; var c := (WET if n % 3 else Color("6b3d33")).lerp(DRY, 0.30 + 0.30 * sin(n * 2.4)); c = c.darkened(0.35 if j % 2 == 0 else 0.0); return c.lerp(WEED.darkened(0.2), smoothstep(0.10, -0.02, y)), MB.WOOD)
	Wares.hoop(m, V(0, 0.10, 0), 0.80, 0.05, RUST, 28); Wares.hoop(m, V(0, 0.262, 0), 0.60, 0.035, RUST, 28); Wares.turned(m, V(0, 0.27, 0), [Vector2(0.34, 0.0), Vector2(0.34, 0.035), Vector2(0.0, 0.045)], RUST, MB.METAL, 18)
	for k in 10: var a := TAU * k / 10; Wares.pip(m, V(cos(a) * 0.80, 0.10, sin(a) * 0.80), V(cos(a), 0, sin(a)), 0.018, ORANGE)
	for k in 4:
		var a := PI / 4 + PI / 2 * k; var d := V(cos(a), 0, sin(a)); var leg := [d * 0.50 + V(0, 0.27, 0), d * 0.40 + V(0, 0.85, 0), d * 0.24 + V(0, 1.45, 0), d * 0.10 + V(0, 1.68, 0)]
		m.tube(leg, [0.034, 0.030, 0.027, 0.024], range(4).map(func(j): return iron(m, leg[j])), MB.METAL, 7)
		var b := V(cos(a + PI / 2), 0, sin(a + PI / 2)); m.tube([d * 0.445 + V(0, 0.60, 0), b * 0.445 + V(0, 0.60, 0)], [0.018, 0.018], iron(m, d), MB.METAL, 5); m.tube([d * 0.265 + V(0, 1.36, 0), b * 0.265 + V(0, 1.36, 0)], [0.018, 0.018], iron(m, d * 2.0), MB.METAL, 5)
	for a: float in [PI / 4, -PI / 4]: m.tube([V(cos(a) * 0.265, 1.36, sin(a) * 0.265), V(-cos(a) * 0.265, 1.36, -sin(a) * 0.265)], [0.020, 0.020], iron(m, V(a, 1, 0)), MB.METAL, 5)
	var bell := [Vector2(0.235, 0.0), Vector2(0.245, 0.02), Vector2(0.215, 0.07), Vector2(0.18, 0.16), Vector2(0.155, 0.27), Vector2(0.13, 0.34), Vector2(0.06, 0.385), Vector2(0.0, 0.39)]; m.at = m.at * T(V(0, 0.92, 0), V(0.14, 0, 0.10))
	Wares.turned(m, Vector3.ZERO, bell, func(u: float, w: float) -> Color: return BRASS.lerp(Color("4f7a68"), smoothstep(-0.2, 0.5, Relics.nz(V(cos(u * TAU) * 2.0, w * 3.0, sin(u * TAU) * 2.0)))), MB.METAL, 20); Wares.turned(m, Vector3.ZERO, [Vector2(0.0, 0.30), Vector2(0.13, 0.28), Vector2(0.17, 0.12), Vector2(0.225, 0.004)], Color("26251f"), MB.LEATHER, 16)
	m.tube([V(0, 0.28, 0), V(0.03, 0.0, 0.02), V(0.035, -0.05, 0.02)], [0.012, 0.014, 0.014], DEEP, MB.METAL, 5); m.ball(V(0.036, -0.07, 0.02), V(0.045, 0.05, 0.045), DEEP, MB.METAL, 8, 6); m.tube([V(0, 0.38, 0), V(0, 0.47, 0)], [0.030, 0.030], RUST, MB.METAL, 6)
	m.at = T(V(0, 0.02, 0), V(0.07, s * 1.3, -0.09)); lamp(m, V(0, 2.12, 0), 1.25); m.tube([V(0.0, 1.62, 0.0), V(0.0, 1.72, 0.0)], [0.11, 0.09], RUST, MB.METAL, 8)
	m.tube([V(-0.10, 1.66, 0), V(-0.17, 1.90, 0), V(-0.13, 2.12, 0), V(-0.02, 2.16, 0), V(0.0, 2.11, 0)], [0.016, 0.015, 0.014, 0.013, 0.012], RUST, MB.METAL, 6)
	for k in 22: var a := TAU * k / 22 + m.r(-0.1, 0.1); weed(m, V(cos(a) * 0.79, m.r(0.02, 0.09), sin(a) * 0.79), m.r(0.10, 0.28))
	chain(m, [V(0.62, 0.24, 0.30), V(0.86, 0.12, 0.42), V(1.0, -0.10, 0.50), V(1.05, -0.45, 0.52)], 0.13); m.at = Transform3D.IDENTITY
