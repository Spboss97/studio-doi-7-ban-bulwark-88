extends RefCounted
## What the hidden quests have him touch (scripts/legend.gd lays them down; ke-an.json names them: "prop"). Each has two states: 0 as he finds it, 1 as he leaves it. Nothing here stops feet.

const PIVOT := Vector3(0.05, 0.74, 0.04)      # where the bell hangs from its root; it swings about this
const MARBLE := Color("b9bcc4"); const SILVER := Color("aeb6c0"); const MOON := Color("bfe6ff"); const GOLD := Color("c9a55a"); const COAL := Color("26211f"); const ASH := Color("6e6a68"); const SNOW := Color("dfe8ee")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

## [the body, and for the bell a second one that swings]
static func make(kind: String, state: int, i: int) -> Array:
	match kind:
		"fire": return [_fire(state, i)]
		"seed": return [_seed(state, i)]
	return _bell(state)

## A watch fire that the storm put out: a ring of stones, black logs, snow blown up against them. 1: it burns again (the flames are legend.gd's).
static func _fire(on: int, s: int) -> MB:
	var m := MB.new(610 + s * 7); m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := v * (0.50 + 0.03 * sin(a * 5.0)); return V(cos(a) * r, 0.075 - 0.055 * v * v, sin(a) * r), 22, 5, func(u: float, v: float) -> Color: return Props.glow(Color("e8541a"), 0.30 * smoothstep(0.75, 0.2, v) * (0.5 + 0.5 * absf(sin(u * 40.0 + v * 22.0)))) if on else COAL.lerp(ASH, 0.5 * v + 0.25 * absf(sin(u * 30.0))), MB.LEATHER)
	for k in 11: var a := TAU * k / 11.0 + m.r(-0.10, 0.10); m.stone(V(cos(a) * 0.52, 0.06, sin(a) * 0.52), V(0.115, 0.095, 0.10) * m.r(0.8, 1.25), Color("6c7278").lerp(COAL, 0.35 * m.r(0, 1)), 10)
	for k in 6:      # logs that lean together; one has rolled out
		var a := TAU * k / 6.0 + 0.4 + m.r(-0.15, 0.15); var d := V(cos(a), 0, sin(a)); var out := k == 5; var p := d * (0.36 if not out else 0.44) + V(0, 0.07, 0); var q := d * -0.05 + V(0, m.r(0.30, 0.40), 0) if not out else d * 0.72 + V(d.z, 0, -d.x) * 0.42 + V(0, 0.055, 0); var r := m.r(0.045, 0.062)
		m.tube([p, p.lerp(q, 0.5) + V(0, 0.015, 0), q], [r, r * 0.95, r * 0.62], [Color("5b4636"), COAL.lightened(0.05), COAL], MB.BARK, 8, 0.14)
		if not on and k % 2 == 0: m.ball(p.lerp(q, 0.55) + V(0, r + 0.004, 0), V(0.075, 0.022, 0.055), SNOW, MB.CLOTH, 9, 5, Basis(Vector3.UP, -a))
	for k in 26: var a := m.r(0, TAU); var d := m.r(0.02, 0.36); m.stone(V(cos(a) * d, 0.085, sin(a) * d), Vector3.ONE * m.r(0.022, 0.046), Props.glow(Color("ff5a1a").lerp(Color("ffa83c"), m.r(0, 1)), m.r(0.25, 0.7)) if on and k % 3 else COAL.lerp(ASH, m.r(0, 0.7)), 5)
	if not on:      # the wind heaped snow on one side
		m.sheet(func(u: float, v: float) -> Vector3: var a := lerpf(2.3, 5.1, u); var w := sin(u * PI); var r := lerpf(0.30, 0.92, v); return V(cos(a) * r, -0.03 + 0.24 * w * sin(PI * pow(v, 0.7)) * (1.0 + 0.15 * sin(a * 7.0)), sin(a) * r), 22, 8, SNOW, MB.CLOTH)
		m.tube([V(0.02, 0.10, 0.05), V(0.14, 0.13, 0.12), V(0.30, 0.12, 0.17)], [0.010, 0.010, 0.007], Color("8f7a55"), MB.STRAW, 5)      # a wick of straw is still dry
	return m

## A hole that somebody dug in the ash and never filled. 1: it is filled, and what he sowed has come up.
static func _seed(on: int, s: int) -> MB:
	var m := MB.new(640 + s * 7); var EARTH := Color("4a3a30"); var RIM := Color("6a564a"); var h := func(r: float, a: float) -> float: var bank := 0.115 * exp(-pow((r - 0.36) / 0.10, 2)) * (1.0 + 0.30 * sin(a * 3.0 + s) + 0.12 * sin(a * 9.0)); return bank + (0.125 * exp(-pow(r / 0.20, 2)) if on else 0.0) - 0.02
	m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := v * 0.56; return V(cos(a) * r, h.call(r, a) + 0.010 * sin(a * 23.0 + v * 31.0) * v, sin(a) * r), 40, 13, func(u: float, v: float) -> Color: return (Color("120d0b") if not on else EARTH).lerp(EARTH, smoothstep(0.25, 0.5, v)).lerp(RIM, smoothstep(0.5, 0.75, v)).darkened(0.18 * absf(sin(u * 50.0 + v * 17.0))), MB.STRAW)
	for k in 30: var a := m.r(0, TAU); var d := m.r(0.27, 0.56); m.stone(V(cos(a) * d, h.call(d, a) + 0.008, sin(a) * d), Vector3.ONE * m.r(0.014, 0.042), RIM.lerp(EARTH, m.r(0, 1)).darkened(m.r(0, 0.2)), 5)
	if not on:
		m.tube([V(0.40, -0.05, -0.20), V(0.42, 0.22, -0.22), V(0.46, 0.50, -0.25)], [0.015, 0.014, 0.013], Color("7b6148"), MB.WOOD, 6); m.tube([V(0.38, 0.47, -0.30), V(0.46, 0.51, -0.25), V(0.55, 0.53, -0.20)], [0.013, 0.015, 0.012], Color("7b6148"), MB.WOOD, 6)      # the digging stick
		for k in 3: var a := k * 2.1 + s; m.ball(V(cos(a) * 0.055, 0.012, sin(a) * 0.055), V(0.028, 0.016, 0.018), Props.glow(Color("d8b45e"), 0.10), MB.LEATHER, 8, 5, Basis(Vector3.UP, a))      # apple pips
		return m
	var LEAF := Props.glow(Color("8fe07a"), 0.16); var top := V(0.02, 0.44, 0.01); m.tube([V(0, 0.07, 0), V(-0.018, 0.20, 0.01), V(0.012, 0.33, 0), top], [0.013, 0.011, 0.009, 0.006], Color("7fae62"), MB.LEATHER, 6)
	for q in [[0.18, 0.3, 0.13], [0.27, 2.4, 0.145], [0.35, 4.4, 0.125], [0.42, 0.9, 0.105], [0.44, 3.4, 0.09]]:      # five leaves, folded along the middle
		var d := V(cos(q[1]), 0, sin(q[1])); var e := V(-d.z, 0, d.x); var at := V(0, q[0], 0); m.sheet(func(u: float, v: float) -> Vector3: var w := (u - 0.5) * 2.0; var wide: float = q[2] * 0.46 * sin(PI * pow(clampf(v, 0.02, 0.98), 0.8)); return at + d * q[2] * v * 1.25 + V(0, q[2] * (0.75 * v - 0.62 * v * v) + 0.022 * absf(w), 0) + e * w * wide, 4, 7, func(u: float, v: float) -> Color: return LEAF.lightened(0.25 * (1.0 - absf(u - 0.5) * 2.0) + 0.1 * v), MB.LEATHER)
	return m

## A small bell that a root of the first apple lifted out of the ground: [the root, the bell, whose zero is where it hangs]. 1: it has been touched, and shines.
static func _bell(i: int) -> Array:
	var m := MB.new(77); var b := MB.new(78); var W := Color("7b7064"); var P := PIVOT
	m.tube([V(-0.46, -0.14, -0.06), V(-0.36, 0.10, -0.03), V(-0.30, 0.42, 0.0), V(-0.24, 0.74, 0.02), V(-0.12, 0.93, 0.04), V(0.03, 0.95, 0.05), V(0.14, 0.84, 0.05), V(0.17, 0.72, 0.04), V(0.12, 0.66, 0.02)], [0.085, 0.070, 0.055, 0.046, 0.038, 0.031, 0.023, 0.015, 0.005], W, MB.BARK, 9, 0.10)
	m.tube([V(-0.50, -0.10, 0.16), V(-0.40, 0.09, 0.07), V(-0.33, 0.30, 0.02), V(-0.27, 0.58, 0.045), V(-0.22, 0.76, 0.0)], [0.055, 0.046, 0.034, 0.024, 0.012], Relics.dim(W, 0.85), MB.BARK, 7, 0.10); m.tube([V(-0.36, 0.05, -0.02), V(-0.16, 0.055, -0.10), V(0.06, 0.03, -0.16), V(0.22, -0.05, -0.20)], [0.058, 0.040, 0.028, 0.012], Relics.dim(W, 0.92), MB.BARK, 7, 0.10); m.tube([V(-0.38, 0.05, 0.05), V(-0.28, 0.045, 0.22), V(-0.10, -0.05, 0.36)], [0.050, 0.030, 0.012], W, MB.BARK, 7, 0.10)
	for k in 7: var a := k * 1.9; var p := V(-0.24, 0.74, 0.02).lerp(V(0.06, 0.95, 0.05), k / 6.0); m.ball(p + V(cos(a) * 0.05, 0.045, sin(a) * 0.045), V(0.050, 0.007, 0.022), Color("c9dcd2").lerp(Color("9dbf9f"), m.r(0, 1)), MB.SKIN, 7, 4, Basis.from_euler(V(0.3, -a, 0.4)))
	var ring := []; for k in 9: var a := TAU * k / 8.0; ring.append(P + V(cos(a) * 0.026, 0.205 + sin(a) * 0.026, 0))
	m.tube(ring, ring.map(func(_p): return 0.007), GOLD, MB.METAL, 5); Relics.foot(m, 0.42, 8, false)
	b.tube([V(0, 0.19, 0), V(0, 0.0, 0)], [0.006, 0.006], GOLD, MB.METAL, 5); var hi := i % 2 == 1; var col := func(u: float) -> Color: var c := SILVER.lerp(Color("dfe9f2"), 0.35 + 0.3 * u); return Props.glow(c.lerp(MOON, 0.55), 0.035) if hi else Relics.dim(c, 0.92)
	b.tube([V(0, 0.03, 0), V(0, 0.005, 0), V(0, -0.02, 0), V(0, -0.07, 0), V(0, -0.15, 0), V(0, -0.21, 0), V(0, -0.235, 0)], [0.018, 0.055, 0.080, 0.098, 0.112, 0.142, 0.158], [col.call(0.0), col.call(0.2), col.call(0.4), col.call(0.5), col.call(0.6), col.call(0.9), col.call(1.0)], MB.METAL, 22, 0.0, V(1, 0, 0)); b.ball(V(0, -0.232, 0), V(0.135, 0.012, 0.135), Color("1b2028") if not hi else Props.glow(MOON, 0.22), MB.LEATHER, 16, 4)
	for y: float in [-0.055, -0.175]:
		var r := lerpf(0.098, 0.128, float(y < -0.1)); var q := []
		for k in 25: var a := TAU * k / 24.0; q.append(V(cos(a) * r, y, sin(a) * r))
		b.tube(q, q.map(func(_p): return 0.0055), GOLD, MB.METAL, 5)
	for k in 7: var a := TAU * k / 7.0; var d := V(cos(a), 0, sin(a)); var e := V(-d.z, 0, d.x); b.tube([d * 0.108 + V(0, -0.145, 0), d * 0.104 + V(0, -0.092, 0) + e * 0.012 * (1.0 if k % 2 else -1.0)], [0.005, 0.005], Props.glow(MOON, 0.55 if hi else 0.12), MB.LEATHER, 4)
	b.tube([V(0, -0.14, 0), V(0, -0.27, 0)], [0.008, 0.010], Color("5a5f66"), MB.METAL, 5); b.ball(V(0, -0.285, 0), V(0.030, 0.032, 0.030), Color("6a7078"), MB.METAL, 9, 6)
	return [m, b]
