extends RefCounted
## Things that only the third land has (the Marsh of Shallow Roots): people hang a lamp for each one who did not come back, spiders keep what they caught, and a small shrine on one leg asks the snake of the marsh for leave. world.gd finds them by their names, as in vat_c10.gd.

const KINDS := {
	"c03_lamps": ["tall", Vector2(3.0, 0.5), Vector2.ZERO, [[Vector3(-0.55, 1.35, 0.25), Color("ffb052"), 1.7, 5.2, true], [Vector3(0.75, 1.25, 0.25), Color("8fe6d2"), 0.8, 3.2, false]], 0],
	"c03_cocoons": ["old", Vector2(2.7, 0.8), Vector2.ZERO, [], 0],
	"c03_shrine": ["old", Vector2(0.42, 0), Vector2.ZERO, [[Vector3(0, 1.42, 0.42), Color("9fe07a"), 1.2, 3.6, false]], 0]}
const BOG := Color("4a4334"); const SILK := Color("a3a596"); const PAPER := Color("c9ae7c"); const REED := Color("8b8053"); const SCALE := Color("5c6b4a")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(300 + i * 23 + kind.length())
	match kind:
		"c03_lamps": _lamps(m, i)
		"c03_cocoons": _cocoons(m, i)
		"c03_shrine": _shrine(m, i)
	return [m]

## Two bent posts out of the bog and a beam between them. On it hangs a gourd lamp for each one who did not come home, with his name on a slip of wood; some have gone out.
static func _lamps(m: MB, s: int) -> void:
	var beam := []; var th := []
	for k in 9: var t := k / 8.0; beam.append(V(lerpf(-1.75, 1.75, t), 1.98 + 0.13 * sin(t * PI) + 0.03 * sin(t * 9.0 + s), 0.03 * sin(t * 5.0))); th.append(0.062 - 0.018 * absf(t - 0.5) * 2.0)
	for g: float in [-1.0, 1.0]:
		Wares.trunk(m, V(g * 1.52, -0.25, 0.02), V(g * 1.40, 2.22, 0), 0.115, 0.066, BOG.darkened(m.r(0, 0.15)), MB.BARK, 13, 0.09, 0.05); m.tube([V(g * 1.44, 1.45, 0), V(g * 1.22, 1.78, 0.02), V(g * 0.98, 2.03, 0.02)], [0.034, 0.038, 0.028], BOG.darkened(0.12), MB.BARK, 8, 0.08)
		for q in 4: Wares.cord(m, range(10).map(func(i): var a: float = TAU * i / 9.0; return V(g * 1.405 + cos(a) * 0.092, 1.94 + q * 0.026 + 0.05 * sin(a) * g, sin(a) * 0.092)), 0.013)
		for q in 5: var a := m.r(0, TAU); m.tube([V(g * 1.51 + cos(a) * 0.10, 0.22, sin(a) * 0.10), V(g * 1.51 + cos(a) * 0.22, 0.04, sin(a) * 0.22), V(g * 1.51 + cos(a) * 0.42, -0.06, sin(a) * 0.40)], [0.030, 0.040, 0.018], BOG.darkened(0.2), MB.BARK, 7, 0.1)
	m.tube(beam, th, BOG.lightened(0.06), MB.BARK, 10, 0.08)
	var on := func(x: float) -> Vector3: var t := clampf((x + 1.75) / 3.5, 0, 1); return V(x, 1.98 + 0.13 * sin(t * PI) + 0.03 * sin(t * 9.0 + s), 0.03 * sin(t * 5.0))
	for k in 9:
		var x := -1.12 + k * 0.28 + m.r(-0.04, 0.04); var top: Vector3 = on.call(x); var drop := m.r(0.30, 0.42) + (0.42 if k % 2 else 0.0); var z := m.r(-0.03, 0.03); var p := V(x + m.r(-0.02, 0.02), top.y - drop, z); var size := m.r(0.78, 1.08); var lit := (k * 7 + s * 3) % 4 != 1; var old := (k + s) % 5 == 2
		Wares.cord(m, range(8).map(func(i): var a: float = TAU * i / 7.0; return V(x, top.y + cos(a) * 0.066, top.z + sin(a) * 0.066)), 0.006); Wares.cord(m, [V(x, top.y - 0.06, z), V(x, lerpf(top.y, p.y, 0.6), z), p + V(0, 0.13 * size, 0)], 0.006)
		_gourd(m, p, size, lit, old)
		var tag := p + V(0, -0.17 * size, 0); Wares.cord(m, [p + V(0, -0.10 * size, 0), tag], 0.0035); Wares.plate(m, T(tag + V(0, -0.075, 0), V(0, m.r(-0.5, 0.5), m.r(-0.08, 0.08))), [Vector2(-0.024, -0.075), Vector2(0.024, -0.075), Vector2(0.024, 0.060), Vector2(0.0, 0.078), Vector2(-0.024, 0.060)], 0.010, Color("a08a5c").darkened(0.45 if old else 0.0))
		for e in 3: m.box(T(tag + V(0, -0.035 - e * 0.030, 0.008), V(0, 0, m.r(-0.4, 0.4))), V(m.r(0.016, 0.030), 0.005, 0.004), Color("2a211a"), MB.WOOD, 0.001)      # the name, burnt in
	for k in 46:      # beard of moss under the beam, thread by thread in tufts
		var x := -1.3 + 0.52 * (k % 6) + m.r(-0.09, 0.09); var top: Vector3 = on.call(x); var L := m.r(0.08, 0.34); var z := m.r(-0.04, 0.045); var g := m.r(-0.03, 0.03)
		m.tube([top + V(0, -0.045, z), top + V(g * 0.5, -0.05 - L * 0.5, z * 1.3), top + V(g, -0.05 - L, z * 1.2)], [0.007, 0.006, 0.002], Color("4c5729").lerp(Color("79824a"), m.r(0, 1)), MB.STRAW, 4)
	# what they set down under it: shoes of one who went, a bowl, two candles, a wreath of reeds
	for g: float in [-1.0, 1.0]: _shoe(m, T(V(-0.42 + g * 0.075, 0.02, 0.30 + g * 0.03), V(0, 0.25 + g * 0.12, 0)))
	Wares.turned(m, V(0.20, 0.0, 0.34), [Vector2(0.05, 0.0), Vector2(0.055, 0.012), Vector2(0.10, 0.045), Vector2(0.118, 0.080), Vector2(0.108, 0.078), Vector2(0.085, 0.045), Vector2(0.02, 0.035)], Color("7c5a42"), MB.STONE, 16); m.ball(V(0.20, 0.052, 0.34), V(0.085, 0.022, 0.085), Color("d8d0b4"), MB.SKIN, 12, 5)
	for q in [[0.46, 0.30, 0.13], [0.55, 0.38, 0.08], [-0.10, 0.38, 0.10]]: Relics.candle(m, V(q[0], 0.0, q[1]), q[2], 0.030, q[2] > 0.09)
	for q in 3: m.tube(range(19).map(func(i): var a: float = TAU * i / 18.0; return V(0.86 + cos(a) * (0.17 + 0.012 * sin(a * 5 + q * 2)), 0.035 + 0.016 * q + 0.012 * sin(a * 4 + q), 0.28 + sin(a) * (0.17 + 0.012 * cos(a * 5 + q * 2)))), range(19).map(func(_i): return 0.015), m.shade(REED), MB.STRAW, 5)
	for q in 9: var a := TAU * q / 9.0; var p := V(0.86 + cos(a) * 0.18, 0.085, 0.28 + sin(a) * 0.18); for e in 5: var b := TAU * e / 5.0; m.leaf(p, V(cos(b) * 0.034, 0.012, sin(b) * 0.034), V(-sin(b), 0, cos(b)) * 0.014, Color("d8d6e4") if q % 3 else Color("8e7fb4"), 0.0, Vector3.UP)
	Wares.foot(m, 1.6, 0.42, 12, 9); _solid(m)

static func _solid(m: MB) -> void:      # leaves and blades leave alpha at nought, and that would shine
	for i in m.c.size(): if m.c[i].a < 0.02: m.c[i].a = 1.0

static func _gourd(m: MB, p: Vector3, k: float, lit: bool, old: bool) -> void:      # a dried gourd with slits, a flame in it
	var skin := (PAPER if not old else Color("7a6a4c")).darkened(m.r(0, 0.12)); var n := 14; var prof := [[0.012, 0.135], [0.020, 0.120], [0.030, 0.095], [0.060, 0.072], [0.092, 0.030], [0.102, -0.015], [0.092, -0.058], [0.062, -0.088], [0.020, -0.100]]
	Wares.shell(m, func(u: float, w: float) -> Vector3: var q: Array = prof[roundi(w * 8)]; var a := u * TAU; return p + V(cos(a) * q[0], q[1], sin(a) * q[0]) * k * V(1, 1, 1), n * 2, 8, func(u: float, w: float) -> Color:
		var slit := absf(fposmod(u * 7.0, 1.0) - 0.5) < 0.22 and w > 0.40 and w < 0.86; var c := skin.darkened(0.25 * absf(sin(u * TAU * 3.5))) if not slit else Color("ffb95c"); return Props.glow(c, 0.80) if slit and lit else Color("1f1a16") if slit else Props.glow(c.lerp(Color("e08a3c"), 0.35), 0.10) if lit else c, MB.LEATHER, Vector2(0.6, 0.4), p)
	Wares.hoop(m, p + V(0, 0.034 * k, 0), 0.094 * k, 0.010, Color("4a4038"), 16, 0.005); m.tube([p + V(0, 0.12, 0) * k, p + V(0.012, 0.150, 0) * k, p + V(0.004, 0.172, 0.006) * k], [0.013 * k, 0.010 * k, 0.012 * k], Color("5c4a2e"), MB.BARK, 6)

static func _shoe(m: MB, t: Transform3D) -> void:
	Wares.shell(m, func(u: float, w: float) -> Vector3:
		var a := u * TAU; var z := lerpf(-0.10, 0.13, w); var wide := 0.036 + 0.012 * sin(w * PI) if w < 0.92 else 0.012; var tall := lerpf(0.105, 0.030, smoothstep(0.25, 0.85, w)); var y := maxf(0.0, 0.5 + 0.62 * sin(a)) * tall; return t * V(cos(a) * wide, y, z), 14, 10, func(_u: float, w: float) -> Color: return Color("5a4230").darkened(0.35 * float(w < 0.05)), MB.LEATHER, Vector2(0.2, 0.3), t * V(0, 0.03, 0))
	Wares.cord(m, [t * V(-0.03, 0.082, 0.015), t * V(0.0, 0.094, 0.030), t * V(0.03, 0.080, 0.015)], 0.004); m.ball(t * V(0, 0.088, -0.055), V(0.028, 0.008, 0.038), Color("1c1713"), MB.LEATHER, 9, 4)

## Roots of a willow long gone make a gate; between them hang the bundles of the spiders. One of them still has a hand.
static func _cocoons(m: MB, s: int) -> void:
	var arch := func(t: float, k: int) -> Vector3: var a := PI * t; return V(-cos(a) * (1.22 + 0.12 * k) + 0.10 * sin(t * 11.0 + k * 2 + s), pow(sin(a), 0.72) * (2.02 + 0.10 * k) - 0.14 * float(t < 0.02 or t > 0.98), 0.20 * sin(t * 7.0 + k * 2.1) + 0.10 * (k - 1.5))
	for k in 5:
		var path := []; var th := []
		for j in 17: var t := j / 16.0; path.append(arch.call(t, k)); th.append(lerpf(0.135, 0.062, sin(t * PI)) * (1.0 if k < 3 else 0.55))
		m.tube(path, th, BOG.darkened(m.r(-0.05, 0.22)), MB.BARK, 11, 0.12)
	for g: float in [-1.0, 1.0]: for k in 6: var a := PI * k / 5.0 - PI / 2 + (PI if g < 0 else 0.0); m.tube([V(g * 1.25, 0.34, 0), V(g * 1.27 + cos(a) * 0.20, 0.13, sin(a) * 0.22), V(g * 1.27 + cos(a) * 0.48, 0.02, sin(a) * 0.46), V(g * 1.27 + cos(a) * 0.70, -0.09, sin(a) * 0.62)], [0.085, 0.065, 0.040, 0.014], BOG.darkened(0.15), MB.BARK, 8, 0.12)
	for q in [[-0.62, 1.12, 0.92, 0], [0.10, 0.98, 1.22, 1], [0.70, 1.22, 0.66, 2]]:      # x, middle, length, which
		var t := acos(clampf(-q[0] / 1.24, -1, 1)) / PI; var top: Vector3 = arch.call(t, 1); var c := V(q[0], q[1], 0.05); _bundle(m, c, q[2], top, q[3])
	# the web itself: spokes from the arch to its middle, and threads that sag between the spokes
	var mid := V(0.42, 1.52, -0.14); var ends_ := []
	for k in 13: var e: Vector3 = arch.call(0.13 + 0.74 * k / 12.0, 0); ends_.append(e); m.tube([mid, mid.lerp(e, 0.5) + V(0, -0.012, 0), e], [0.0045, 0.0038, 0.007], SILK, MB.CLOTH, 4)
	for w in 9: for k in 12: var f := 0.10 + 0.095 * w; var a: Vector3 = mid.lerp(ends_[k], f); var b: Vector3 = mid.lerp(ends_[k + 1], f); if (k * 5 + w * 3 + s) % 11 != 0: m.tube([a, a.lerp(b, 0.5) + (mid - a.lerp(b, 0.5)) * 0.035, b], [0.0032, 0.0032, 0.0032], SILK, MB.CLOTH, 3, 0.0, V(0, 0, 1), false)
	for k in 9:      # torn sheets of old silk along the roots
		var t := m.r(0.10, 0.90); var p: Vector3 = arch.call(t, 2) + V(0, -0.03, 0.06); var L := m.r(0.25, 0.70); var wd := m.r(0.10, 0.22)
		m.sheet(func(u: float, w: float) -> Vector3: return p + V((u - 0.5) * wd * (1.0 - 0.75 * w) + 0.03 * sin(w * 5 + t * 20), -w * L, 0.035 * sin(u * 6 + w * 4)), 4, 7, func(_u: float, w: float) -> Color: return SILK.darkened(0.10 + 0.25 * w), MB.CLOTH, Vector2(wd, L), Vector3.BACK)
	Relics.skull(m, T(V(-0.30, -0.01, 0.42), V(-0.3, 0.6, 0.25)), 1.0, Color("b9ae92")); for q in 5: var a := m.r(0, TAU); var p := V(m.r(-0.6, 0.9), 0.03, m.r(0.15, 0.5)); Relics.bone(m, p, p + V(cos(a), 0.04, sin(a)) * m.r(0.16, 0.30), 0.016, Color("b5a98a"))
	Wares.foot(m, 1.35, 0.5, 14, 9); _solid(m)

static func _bundle(m: MB, c: Vector3, L: float, top: Vector3, which: int) -> void:      # wound round and round; who is in it shows
	var R := 0.20 if which != 2 else 0.145; var ph := m.r(0, TAU)
	var at_ := func(a: float, y: float) -> Vector3: var t := clampf((y + L / 2) / L, 0, 1); var r := R * pow(maxf(sin(PI * lerpf(0.05, 0.96, t)), 0.0), 0.62) * (1.0 + 0.16 * sin(t * 7.0 + 0.7)); return c + V(cos(a) * r, y, sin(a) * r * 0.86) * V(1, 1, 1)
	Wares.shell(m, func(u: float, w: float) -> Vector3: return at_.call(u * TAU, (0.5 - w) * L), 22, 22, func(u: float, w: float) -> Color: return SILK.darkened(0.20 + 0.18 * sin(w * 60.0 + sin(u * TAU) * 2.0 + ph) + 0.10 * w), MB.CLOTH, Vector2(1.2, 1.6), c)
	for k in 15: var y0 := lerpf(-0.44, 0.44, k / 14.0) * L; var a0 := m.r(0, TAU); var tilt := m.r(-0.10, 0.10); m.tube(range(15).map(func(i): var a: float = TAU * i / 14.0; var y: float = clampf(y0 + tilt * sin(a + a0) * L * 0.5, -0.47 * L, 0.47 * L); var p: Vector3 = at_.call(a, y); return p + (p - V(c.x, p.y, c.z)) * 0.03), range(15).map(func(_i): return Vector2(0.011, 0.004)), SILK.lightened(0.10), MB.CLOTH, 4)
	for g: float in [-1.0, 0.0, 1.0]: m.tube([c + V(g * 0.03, L * 0.47, 0), (c + V(0, L / 2, 0)).lerp(top, 0.5) + V(g * 0.025, 0, 0), top + V(g * 0.11, 0.03, 0)], [0.012, 0.007, 0.010], SILK, MB.CLOTH, 5)
	if which == 1:      # a hand of bone came out of it
		var w := c + V(0.13, -0.02, 0.15); var e := w + V(0.16, -0.13, 0.15); Relics.bone(m, w, e, 0.016, Color("c2b696")); Relics.bone(m, w + V(0.02, -0.02, -0.02), e + V(0.022, -0.012, -0.012), 0.012, Color("b8ac8c"))
		for f in 5: var d := V(0.05 + 0.020 * f, -0.10 + 0.012 * absf(f - 2.0), 0.075 - 0.018 * f); m.tube([e, e + d * 0.6, e + d * 1.05 + V(0, -0.02, 0), e + d * 1.25 + V(-0.006, -0.055, -0.006)], [0.010, 0.0085, 0.0085, 0.004], Color("c2b696"), MB.SKIN, 5)
	elif which == 0: _shoe(m, Transform3D(Basis.from_euler(V(1.25, 0.5, 0)), c + V(0.02, -L * 0.44, 0.02)))      # and here a shoe

## One leg in the bog, a snake wound round it, a small house on top. The bowl is for the snake; so is the green light.
static func _shrine(m: MB, s: int) -> void:
	Wares.trunk(m, V(0.02, -0.3, 0), V(0, 1.16, 0), 0.115, 0.085, Color("5b5140"), MB.WOOD, 14, 0.05, 0.02); for k in 6: var a := TAU * k / 6.0 + 0.3; Wares.rock(m, V(cos(a) * 0.23, 0.02, sin(a) * 0.23), V(0.13, 0.10, 0.11) * m.r(0.8, 1.2), Color("5d5a4e"))
	# the snake: thick in its middle, its head laid on the sill
	var path := []; var th := []; var col := []
	for k in 57:
		var t := k / 56.0; var a := t * TAU * 3.15 + 0.6; var y := 0.06 + 1.10 * pow(t, 0.92); var r := 0.150 + 0.13 * (1.0 - smoothstep(0.0, 0.12, t)); path.append(V(cos(a) * r, y, sin(a) * r)); th.append(lerpf(0.010, 0.056, smoothstep(0.0, 0.45, t)) * (1.0 - 0.30 * smoothstep(0.80, 1.0, t))); col.append((Color("b0a45a") if k % 4 == 0 else Color("2c3324") if k % 4 == 2 else SCALE).darkened(0.05))
	var last: Vector3 = path[-1]; for q in [V(0.10, 1.235, 0.235), V(0.045, 1.265, 0.325), V(0.0, 1.255, 0.390)]: path.append(last.lerp(q, 0.5) if q.x == 0.10 else q); th.append(0.038); col.append(SCALE)
	m.tube(path, th, col, MB.WOOD, 9, 0.02); var h := V(-0.012, 1.258, 0.440); m.ball(h, V(0.050, 0.030, 0.068), SCALE.lightened(0.06), MB.WOOD, 12, 7); for g: float in [-1.0, 1.0]: m.ball(h + V(g * 0.030, 0.018, 0.022), V(0.010, 0.010, 0.010), Props.glow(Color("c8ff8a"), 0.9), MB.SKIN, 7, 5)
	m.tube([h + V(0, -0.006, 0.06), h + V(0.004, -0.012, 0.10), h + V(0.016, -0.022, 0.125)], [0.004, 0.003, 0.001], Color("8c2f2a"), MB.LEATHER, 4)
	# the house
	m.box(T(V(0, 1.175, 0.03)), V(0.62, 0.055, 0.60), Color("6b5c44"), MB.WOOD, 0.012); for g: float in [-1.0, 1.0]: m.board(V(g * 0.06, 0.86, 0.06), V(g * 0.24, 1.15, 0.16), 0.05, 0.04, Color("55493a"), V(0, 0, 1))
	for q in [[-0.24, -0.20], [0.24, -0.20], [-0.24, 0.16], [0.24, 0.16]]: m.box(T(V(q[0], 1.42, q[1])), V(0.052, 0.46, 0.052), Color("5e5140"), MB.WOOD, 0.010)
	for k in 5: m.box(T(V(-0.20 + 0.10 * k, 1.42, -0.20)), V(0.094, 0.44, 0.022), Color("6a5b45").darkened(m.r(0, 0.2)), MB.WOOD, 0.004)
	for g: float in [-1.0, 1.0]: for k in 3: m.box(T(V(g * 0.24, 1.42, -0.12 + 0.105 * k)), V(0.020, 0.44, 0.098), Color("65573f").darkened(m.r(0, 0.2)), MB.WOOD, 0.004)
	for g: float in [-1.0, 1.0]:      # a roof of reeds in three layers
		for lay_ in 3:
			var y0 := 1.96 - lay_ * 0.105; var x0 := lay_ * 0.115; m.sheet(func(u: float, w: float) -> Vector3: return V(g * (x0 + w * 0.205), y0 - w * 0.185 + 0.012 * sin(u * 31.0 + lay_ * 4), lerpf(-0.36, 0.40, u) + 0.010 * sin(w * 9 + u * 20)), 22, 3, func(u: float, w: float) -> Color: return REED.darkened(0.30 - 0.25 * w + 0.14 * sin(u * 57.0)), MB.STRAW, Vector2(0.7, 0.3), V(g, 1, 0))
			for k in 26: var z := lerpf(-0.35, 0.39, k / 25.0); var a := V(g * (x0 + 0.17), y0 - 0.145, z); m.tube([a, a + V(g * 0.06, -0.058 - m.r(0, 0.025), m.r(-0.01, 0.01))], [0.0085, 0.004], REED.darkened(m.r(0.0, 0.35)), MB.STRAW, 4)
	m.tube([V(0, 1.975, -0.39), V(0, 1.985, 0), V(0, 1.975, 0.43)], [0.030, 0.034, 0.030], REED.darkened(0.2), MB.STRAW, 8, 0.05); for z: float in [-0.25, 0.0, 0.27]: Wares.cord(m, range(9).map(func(i): var a: float = TAU * i / 8.0; return V(cos(a) * 0.040, 1.98 + sin(a) * 0.040, z)), 0.007)
	# inside: a face without eyes, the lamp and the bowl
	m.ball(V(0, 1.38, -0.07), V(0.085, 0.145, 0.065), Color("8d8874"), MB.STONE, 14, 10); m.tube([V(0, 1.44, -0.005), V(0, 1.38, 0.012), V(0, 1.36, 0.004)], [0.011, 0.014, 0.010], Color("8d8874"), MB.STONE, 6); m.tube([V(-0.032, 1.325, -0.008), V(0, 1.320, 0.002), V(0.032, 1.325, -0.008)], [0.004, 0.006, 0.004], Color("3a382f"), MB.STONE, 5)
	m.ball(V(0.0, 1.235, 0.125), V(0.052, 0.030, 0.052), Color("4c4a3e"), MB.STONE, 12, 6); m.ball(V(0.0, 1.278, 0.125), V(0.022, 0.040, 0.022), Props.glow(Color("a8f07c"), 0.95), MB.SKIN, 9, 7)
	for g: float in [-1.0, 1.0]: Wares.cord(m, [V(g * 0.24, 1.63, 0.19), V(g * 0.12, 1.575, 0.20), V(0, 1.60, 0.20)], 0.010); m.sheet(func(u: float, w: float) -> Vector3: return V(g * 0.12 + (u - 0.5) * 0.045, 1.575 - w * 0.13, 0.205 + 0.012 * sin(w * 7 + g)), 2, 4, Color("b9b08c"), MB.CLOTH, Vector2(0.05, 0.14), Vector3.BACK)
	Relics.foot(m, 0.30, 12, false); _solid(m)
