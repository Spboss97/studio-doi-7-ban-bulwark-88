class_name Props2
extends RefCounted
## The things of the other lands: village, forest, mine, abbey, ferry, castle, icefield, volcano, Avalon. Same sculptor, same scale as Props.

const COAL := Color("2b2724"); const CHAR := Color("3d342d"); const PLASTER := Color("b3a284"); const MARBLE := Color("cfcdc2"); const BONE := Color("cdc2a4"); const COPPER := Color("a8592f"); const VERDI := Color("4f8a78"); const ICE := Color("a9d3e6"); const BASALT := Color("3a393d"); const OBSID := Color("1d1a24"); const GOLD := Color("c79a3e"); const SAND := Color("a08f72")
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

# ---------------------------------------------------------------- helpers
## Courses of blocks from a to b. ragged: how far the top is broken down; holes: openings, as (along, up, width, height).
static func wall(m: MB, a: Vector3, b: Vector3, tall: float, thick: float, col: Color, ragged := 0.0, holes := []) -> void:
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var y := -0.08; var ph := m.r(0, 6)
	while y < tall:
		var hh := m.r(0.30, 0.42); var x := -m.r(0, 0.35)
		while x < L:
			var w := m.r(0.45, 0.85); var x0 := maxf(x, 0); var x1 := minf(x + w, L); var mid := (x0 + x1) / 2; x += w
			if x1 - x0 < 0.12 or y + hh * 0.6 > tall - ragged * (0.5 + 0.5 * sin(mid * 1.6 + ph)) * m.r(0.75, 1.0): continue
			if holes.any(func(q): return absf(mid - q[0]) < q[2] / 2 + (x1 - x0) * 0.2 and y + hh * 0.5 > q[1] and y + hh * 0.5 < q[1] + q[3] - maxf(0, absf(mid - q[0]) - q[2] * 0.22) * 1.2): continue
			m.box(T(a + d * mid + V(0, y + hh / 2, 0), V(0, yaw, 0)), V(x1 - x0 - 0.015, hh - 0.012, thick + m.r(-0.05, 0.05)), col.lerp(col.darkened(0.35), m.r(0, 0.8)), MB.STONE, 0.035)
		y += hh
## Shingles on two slopes, the ridge along x. gone: the share that has fallen off.
static func roof(m: MB, W: float, D: float, y0: float, rise: float, col: Color, gone := 0.0) -> void:
	var a := atan2(rise, D / 2); var long := Vector2(D / 2 + 0.3, rise * (D / 2 + 0.3) / (D / 2)).length(); var rows := int(long / 0.27); var n := int(W / 0.34) + 2
	for sg in [-1.0, 1.0]:
		for j in rows:
			for i in n:
				if m.rng.randf() < gone: continue
				var t := (j + 0.5) / rows; var p := V(lerpf(-W / 2 - 0.22, W / 2 + 0.22, (i + (0.5 if j % 2 else 0.2)) / n), y0 + rise - sin(a) * long * t + 0.06, sg * cos(a) * long * t); m.box(T(p, V(sg * (a - 0.10), m.r(-0.05, 0.05), m.r(-0.02, 0.02))), V((W + 0.44) / n * 0.97, 0.045, long / rows * 1.35), col.lerp(col.darkened(0.4), m.r(0, 1)), MB.WOOD, 0.012)
	m.board(V(-W / 2 - 0.25, y0 + rise + 0.09, 0), V(W / 2 + 0.25, y0 + rise + 0.09, 0), 0.2, 0.09, col.darkened(0.3))
static func bone(m: MB, a: Vector3, b: Vector3, w: float) -> void: Relics.bone(m, a, b, w, BONE)
static func skull(m: MB, p: Vector3, s: float, turn: float) -> void: Relics.skull(m, T(p, V(0, turn, 0)), s, BONE)
static func spike(m: MB, p: Vector3, top: Vector3, w: float, col: Color, sides := 6, stuff := MB.STONE) -> void: Relics.crystal(m, p, top, w, col, sides, stuff)

static func house(s: int, burnt: bool) -> MB:   # its door to +z
	var m := MB.new(s); var W := 3.1; var D := 2.5; var H := 1.75; var wood := CHAR if burnt else Props.DARKW; var clay := Color("6b5f52") if burnt else PLASTER
	wall(m, V(-W / 2, 0, D / 2), V(W / 2, 0, D / 2), 0.36, 0.26, Props.GREY, 0.0, [[W / 2, -1, 0.7, 3]]); wall(m, V(-W / 2, 0, -D / 2), V(W / 2, 0, -D / 2), 0.36, 0.26, Props.GREY)
	for x in [-W / 2, W / 2]: wall(m, V(x, 0, -D / 2), V(x, 0, D / 2), 0.36, 0.26, Props.GREY)
	for z in [-D / 2, D / 2]:
		for x in [-W / 2, -0.45, 0.45, W / 2]: m.board(V(x, 0.2, z), V(x + (m.r(-0.08, 0.08) if burnt else 0.0), H - (m.r(0, 0.7) if burnt and x == W / 2 else 0.0), z), 0.15, 0.15, wood, V(0, 0, 1))
		if not (burnt and z > 0): m.board(V(-W / 2, H, z), V(W / 2, H, z), 0.16, 0.16, wood)
		for q in [[-W / 4 - 0.2, 0], [W / 4 + 0.2, 1]]:
			if burnt and q[1] and z > 0: continue
			m.box(T(V(q[0], 1.02, z)), V(W / 2 - 0.55, H - 0.4, 0.09), clay, MB.CLOTH, 0.01); m.board(V(q[0] - 0.4, 0.4, z + 0.05 * signf(z)), V(q[0] + 0.4, 1.65, z + 0.05 * signf(z)), 0.10, 0.05, wood, V(0, 0, 1))
	for x in [-W / 2, W / 2]:
		m.box(T(V(x, 1.02, 0)), V(0.09, H - 0.4, D - 0.1), clay.darkened(0.08), MB.CLOTH, 0.01); m.board(V(x * 1.03, 0.4, -D / 2 + 0.2), V(x * 1.03, 1.6, D / 2 - 0.2), 0.10, 0.05, wood, V(1, 0, 0))
		if not burnt or x < 0: m.face([V(x, H, -D / 2), V(x, H, D / 2), V(x, H + 1.35, 0)], V(x, 0, 0), clay, MB.CLOTH)
	for i in 5: var x := lerpf(-W / 2, W / 2, i / 4.0); var cut := m.r(0.5, 1.0) if burnt and i > 1 else 1.0; m.board(V(x, H - 0.05, D / 2 + 0.2), V(x, lerpf(H, H + 1.35, cut), (D / 2 + 0.2) * (1 - cut)), 0.12, 0.12, wood); m.board(V(x, H - 0.05, -D / 2 - 0.2), V(x, H + 1.35, 0), 0.12, 0.12, wood)
	if burnt:
		roof(m, W, D, H, 1.35, Color("453a31"), 0.62)
		for i in 7: m.board(V(m.r(-1.8, 1.8), 0.08, m.r(0.6, 1.9)), V(m.r(-1.8, 1.8), m.r(0.08, 0.5), m.r(0.4, 1.7)), 0.13, 0.1, COAL)
		for i in 6: m.ball(V(m.r(-1.1, 1.1), 0.07, m.r(-0.8, 0.9)), Vector3.ONE * m.r(0.05, 0.1), Props.glow(Color("ff5a1c"), 0.8), MB.STONE, 6, 4)
	else:
		roof(m, W, D, H, 1.35, Color("6f5138")); m.box(T(V(0, 0.75, D / 2)), V(0.72, 1.5, 0.07), Color("5a4029")); m.ball(V(0.25, 0.75, D / 2 + 0.06), Vector3.ONE * 0.035, Props.IRON, MB.METAL, 6, 4)
		m.box(T(V(1.0, 1.1, D / 2 + 0.05)), V(0.5, 0.5, 0.03), Props.glow(Color("ffb658"), 0.55)); m.board(V(1.0, 0.83, D / 2 + 0.08), V(1.0, 1.37, D / 2 + 0.08), 0.04, 0.03, wood, V(0, 0, 1)); m.board(V(0.75, 1.1, D / 2 + 0.08), V(1.25, 1.1, D / 2 + 0.08), 0.04, 0.03, wood)
		wall(m, V(-1.15, H + 0.3, -0.5), V(-0.65, H + 0.3, -0.5), 1.5, 0.45, Props.GREY)
	return m
static func round_tower(m: MB, R: float, tall: float, col: Color, ragged := 0.0, taper := 0.0) -> void:   # rings of blocks
	var y := -0.1; var ph := m.r(0, 6)
	while y < tall:
		var hh := m.r(0.34, 0.46); var rr := R - taper * y / tall; var n := int(TAU * rr / 0.62); var o := m.r(0, 1)
		for i in n:
			var a := TAU * (i + o) / n
			if y + hh > tall - ragged * (0.5 + 0.5 * sin(a + ph)) * m.r(0.8, 1.0): continue
			m.box(T(V(cos(a) * rr, y + hh / 2, sin(a) * rr), V(0, -a + PI / 2, 0)), V(TAU * rr / n * 0.99, hh - 0.01, 0.34 + m.r(-0.03, 0.03)), col.lerp(col.darkened(0.35), m.r(0, 0.8)), MB.STONE, 0.035)
		y += hh
	m.tube([V(0, 0, 0), V(0, tall - ragged - 0.1, 0)], [R - 0.12, R - taper - 0.12], col.darkened(0.6), MB.STONE, 14)
static func cone(m: MB, R: float, y: float, tall: float, col: Color) -> void:
	for j in 7:
		var t := j / 7.0; var rr := R * (1 - t); var n := maxi(5, int(TAU * rr / 0.33)); var sl := atan2(tall, R)
		for i in n: var a := TAU * (i + (j % 2) * 0.5) / n; m.box(T(V(cos(a) * rr * 0.93, y + tall * t + 0.08, sin(a) * rr * 0.93), V(0, -a + PI / 2, 0)) * T(Vector3.ZERO, V(sl, 0, 0)), V(TAU * rr / n * 1.02, 0.05, R / 7 / cos(sl) * 1.4), col.lerp(col.darkened(0.4), m.r(0, 1)), MB.WOOD, 0.012)
	m.tube([V(0, y + tall - 0.2, 0), V(0, y + tall + 0.45, 0)], [0.07, 0.02], Props.IRON, MB.METAL, 7)
static func figure(m: MB, y: float, k: float, col: Color, wings := false, sword := false, lost := 0) -> void: Relics.figure(m, y, k, col, wings, sword, lost)   # a robed person of stone
static func plinth(m: MB, w: float, tall: float, col: Color) -> void: Relics.plinth(m, w, tall, col)
static func flag(l: MB, p: Vector3, wide: float, tall: float, col: Color, torn := 0.3, sign := -1) -> void: Relics.banner(l, p, wide, tall, col, torn, sign)   # hangs from p to the right; its loose end moves in the wind

# ---------------------------------------------------------------- trees
static func grown(kind: String, s: int) -> Array:
	var bark := Props.BARKC; var pal := Props.PAL; var out := []
	match kind:
		"oak":
			Props.PAL = [Color("26361c"), Color("6f8f3c"), Color("8a8f38"), Color("4a7038")]; Props.BARKC = Color("66543f"); out = Props.tree("crown", s)
		"hollow_oak":
			Props.PAL = [Color("2a3a1e"), Color("74863a"), Color("9a7f34"), Color("50703a")]; Props.BARKC = Color("5f4c3a"); out = Props.tree("crown", s); var m: MB = out[0]
			Relics.hollow(m, Props.BARKC)
		"apple_tree", "silver_tree":
			var silver := kind == "silver_tree"; Props.PAL = [Color("8fa3a0"), Color("dfe8e2"), Color("c9d9e6"), Color("b8c9b4")] if silver else [Color("3a3c22"), Color("7d7c3c"), Color("8a5a2c"), Color("5d6a34")]; Props.BARKC = Color("a9a59b") if silver else Color("574638"); out = Props.tree("crown", s); var l: MB = out[1]
			var leafy := l.v.size()
			for i in 34: var q: Vector3 = l.v[l.rng.randi() % leafy] - V(0, 0.06, 0); l.ball(q, Vector3.ONE * 0.085, Color(l.shade(GOLD.lightened(0.15) if silver else Color("a8322a")), 0.3), MB.SKIN, 7, 5)
		"pine", "yew":
			var m := MB.new(s); var l := MB.new(s + 7)
			if kind == "yew": Relics.yew(m, l, 3.3)
			else: Relics.pine(m, l, m.r(4.3, 5.2))
			out = [m, l]
		_:   # ash_tree: burnt, a few embers left in it
			Props.BARKC = Color("38322e"); out = Props.tree("snag", s); out[1] = MB.new(s); var m: MB = out[0]
			for i in 5: var a := m.r(0, TAU); m.ball(V(cos(a) * 0.27, m.r(0.3, 2.0), sin(a) * 0.27), V(0.05, 0.11, 0.05), Props.glow(Color("ff5a1c"), 0.75), MB.STONE, 6, 4)
	Props.BARKC = bark; Props.PAL = pal; return out

# ---------------------------------------------------------------- things
static func make(kind: String, s: int) -> Array:
	var m := MB.new(s * 13 + 5); var l := MB.new(s * 7 + 3)
	match kind:
		"oak", "hollow_oak", "apple_tree", "silver_tree", "pine", "yew", "ash_tree": return grown(kind, [61, 77][s])
		"burnt_house": return [house(11 + s, true), l]
		"house": return [house(14 + s, false), l]
		"well":
			round_tower(m, 0.62, 0.78, Props.GREY); m.tube([V(0, 0.45, 0), V(0, 0.5, 0)], [0.46, 0.46], Color("16262b"), MB.LEATHER, 14)
			for x in [-0.72, 0.72]: m.board(V(x, -0.1, 0), V(x, 2.0, 0), 0.13, 0.13, Props.OLD, V(0, 0, 1))
			m.tube([V(-0.85, 1.55, 0), V(0.95, 1.55, 0)], [0.06, 0.06], Props.OAK); m.tube([V(0, 1.55, 0), V(0, 0.95, 0)], [0.018, 0.018], Props.ROPE, MB.STRAW, 5); m.tube([V(0, 0.68, 0), V(0, 0.95, 0)], [0.12, 0.15], Props.OAK, MB.WOOD, 10); roof(m, 1.5, 1.2, 1.95, 0.5, Color("63503c"), 0.08)
		"windmill":
			round_tower(m, 1.25, 3.7, Color("8b8272"), 0.0, 0.35); cone(m, 1.15, 3.7, 1.25, Color("57463a")); m.box(T(V(0, 0.75, 1.2)), V(0.75, 1.5, 0.12), Color("4d3827")); m.box(T(V(0, 2.4, 1.12)), V(0.4, 0.5, 0.1), COAL); m.tube([V(0, 3.75, 0.8), V(0, 3.75, 1.7)], [0.12, 0.09], Props.DARKW, MB.WOOD, 9)
			for i in 4:
				var a := 0.45 + i * PI / 2; var d := V(cos(a), sin(a), 0); var e := V(-sin(a), cos(a), 0); var far: float = [2.3, 2.3, 1.1, 1.9][i]; var o := V(0, 3.75, 1.62); m.board(o, o + d * far, 0.12, 0.08, Props.DARKW, V(0, 0, 1))
				for j in int(far / 0.28): var q := o + d * (0.45 + j * 0.28); if m.rng.randf() < 0.85 and 0.45 + j * 0.28 < far: m.board(q - e * 0.06, q + e * 0.5, 0.05, 0.03, Props.OLD, V(0, 0, 1))
				if i != 2: l.sheet(func(u: float, w: float): return o + V(0, 0, 0.04) + d * (0.5 + u * (far - 0.6)) + e * (0.05 + w * 0.42 * (1.0 - 0.6 * absf(sin(u * 9 + i)) * w)), 10, 4, Color("a89a7c", 0.05), MB.CLOTH, Vector2(1, 1), V(0, 0, 1))
		"haystack":
			for j in 6: m.tube([V(0, j * 0.24 - 0.1, 0), V(0, j * 0.24 + 0.2, 0)], [[0.95, 1.0, 0.95, 0.8, 0.55, 0.28][j], [1.0, 0.96, 0.84, 0.62, 0.36, 0.05][j]], Color("a98f4e"), MB.STRAW, 16, 0.07)
			for i in 90: var a := m.r(0, TAU); var y := m.r(0, 1.2); var rr := 1.0 - y * y * 0.55; m.blade(V(cos(a) * rr, y, sin(a) * rr), 0.02, V(cos(a), m.r(-0.6, 0.3), sin(a)) * m.r(0.1, 0.28), 0.012, Color("8a7440"), Color("c4ab66"), 2, 0.0)
			m.tube([V(0.5, 0, 0.75), V(0.25, 1.7, 0.35)], [0.025, 0.025], Props.OLD, MB.WOOD, 6)
		"scarecrow":
			m.board(V(0, -0.2, 0), V(0, 1.9, 0), 0.09, 0.09, Props.OLD, V(0, 0, 1)); m.board(V(-0.8, 1.38, 0), V(0.8, 1.42, 0), 0.07, 0.07, Props.OLD); m.tube([V(0, 0.75, 0), V(0, 1.1, 0), V(0, 1.48, 0)], [Vector2(0.27, 0.17), Vector2(0.22, 0.15), Vector2(0.2, 0.12)], Color("6e4a35"), MB.CLOTH, 10, 0.08)
			for sg in [-1.0, 1.0]:
				m.tube([V(sg * 0.15, 1.42, 0), V(sg * 0.7, 1.38, 0)], [0.11, 0.09], Color("6e4a35"), MB.CLOTH, 8, 0.1)
				for i in 7: m.blade(V(sg * 0.7, 1.38, 0), 0.0, V(sg * m.r(0.1, 0.25), m.r(-0.14, 0.05), m.r(-0.1, 0.1)), 0.012, Color("a98f4e"), Color("c4ab66"), 2, 0.0)
			m.ball(V(0, 1.7, 0), V(0.17, 0.2, 0.17), Color("b09a6c"), MB.CLOTH, 10, 7); m.tube([V(0, 1.82, 0), V(0, 1.85, 0), V(0, 2.02, 0), V(0.05, 2.2, -0.02)], [0.36, 0.2, 0.15, 0.03], Color("7a6234"), MB.STRAW, 12, 0.05)
			for sg in [-1.0, 1.0]: m.ball(V(sg * 0.06, 1.73, 0.155), Vector3.ONE * 0.028, COAL, MB.LEATHER, 6, 4)
		"fence":
			for i in 4: var x := -1.35 + i * 0.9; m.board(V(x, -0.2, 0), V(x + m.r(-0.05, 0.05), m.r(0.85, 1.05), m.r(-0.04, 0.04)), 0.11, 0.09, Props.OLD, V(0, 0, 1))
			m.board(V(-1.45, 0.42, 0.06), V(1.45, 0.38 + m.r(-0.04, 0.04), 0.06), 0.11, 0.045, Props.OAK, V(0, 0, 1)); m.board(V(-1.45, 0.76, 0.06), V([1.45, 0.4][s], 0.76 + m.r(-0.06, 0.04), 0.06), 0.11, 0.045, Props.OAK, V(0, 0, 1))
		"cart":
			for i in 5: m.board(V(-0.95, 0.62, -0.42 + i * 0.21), V(0.95, 0.62, -0.42 + i * 0.21), 0.2, 0.05, Props.OAK)
			for z in [-0.52, 0.52]:
				for y in [0.76, 0.95]: m.board(V(-0.95, y, z), V(0.95, y, z), 0.16, 0.04, Props.OLD, V(0, 0, 1))
				var c := V(-0.1, 0.42, z * 1.28); var ring := []
				for i in 17: var a := TAU * i / 16; ring.append(c + V(cos(a) * 0.42, sin(a) * 0.42, 0))
				m.tube(ring, ring.map(func(_q): return Vector2(0.05, 0.045)), Props.DARKW, MB.WOOD, 6, 0.0, V(0, 0, 1), false); m.ball(c, V(0.1, 0.1, 0.09), Props.DARKW, MB.WOOD, 8, 5)
				for i in 6: var a := TAU * i / 6 + 0.2; m.board(c, c + V(cos(a) * 0.4, sin(a) * 0.4, 0), 0.05, 0.035, Props.OLD, V(0, 0, 1))
				m.board(V(0.9, 0.6, z * 0.8), V(2.0, 0.12, z * 0.7), 0.07, 0.07, Props.OLD)
			Props.sack(m, V(-0.5, 0.64, 0.1)); Props.sack(m, V(-0.15, 0.64, -0.2), 0.85); Props.crate(m, V(0.45, 0.65, 0), 0.42, 0.2)
		"grave": Relics.grave(m, s % 3)
		"chest":
			m.box(T(V(0, 0.24, 0)), V(0.86, 0.46, 0.52), Color("7a4f2c"), MB.WOOD, 0.02); m.tube([V(-0.43, 0.47, 0), V(0.43, 0.47, 0)], [Vector2(0.26, 0.26), Vector2(0.26, 0.26)], Color("845733"), MB.WOOD, 14)
			for x in [-0.36, 0.0, 0.36]: m.box(T(V(x, 0.24, 0)), V(0.07, 0.49, 0.55), GOLD, MB.METAL, 0.01); m.tube([V(x - 0.035, 0.47, 0), V(x + 0.035, 0.47, 0)], [0.275, 0.275], GOLD, MB.METAL, 14)
			m.box(T(V(0, 0.42, 0.29)), V(0.14, 0.18, 0.05), GOLD.lightened(0.2), MB.METAL)
		"banner":
			m.tube([V(0, -0.2, 0), V(0.012, 0.5, 0), V(0.03, 1.6, 0), V(0.012, 2.4, 0), V(0, 3.0, 0)], [0.058, 0.052, 0.046, 0.04, 0.035], Props.OLD, MB.WOOD, 9, 0.05); m.tube([V(-0.10, 2.79, 0.01), V(0.4, 2.815, 0.02), V(1.0, 2.86, 0.01)], [0.028, 0.030, 0.024], Props.OLD, MB.WOOD, 7, 0.05)
			for x in [-0.11, 1.01]: m.ball(V(x, 2.79 + (x + 0.1) * 0.063, 0.01), V(0.042, 0.042, 0.042), Props.IRON, MB.METAL, 8, 5)
			for i in 5: m.tube([V(-0.045, 2.77 + i * 0.018, 0.03), V(0.0, 2.78 + i * 0.018, 0.055), V(0.05, 2.79 + i * 0.016, 0.03), V(0.0, 2.79 + i * 0.018, -0.05), V(-0.045, 2.77 + i * 0.018, 0.03)], [0.009, 0.009, 0.009, 0.009, 0.009], Props.ROPE, MB.STRAW, 5)
			m.tube([V(0.02, 2.78, 0.05), V(0.05, 2.62, 0.06), V(0.03, 2.45, 0.05)], [0.008, 0.007, 0.004], Props.ROPE, MB.STRAW, 5); m.tube([V(0, 2.96, 0), V(0, 3.0, 0), V(0, 3.03, 0), V(0, 3.06, 0)], [0.036, 0.05, 0.05, 0.026], Props.IRON, MB.METAL, 8); m.tube([V(0, 3.05, 0), V(0, 3.11, 0), V(0, 3.32, 0)], [Vector2(0.012, 0.008), Vector2(0.052, 0.012), Vector2(0.004, 0.003)], Props.IRON.lightened(0.15), MB.METAL, 6); m.tube([V(0, 0.0, 0), V(0, 0.09, 0)], [0.068, 0.062], Props.IRON, MB.METAL, 9)
			flag(l, V(0.05, 2.78, 0.02), 0.90, 1.55, [Color("7d2a28"), Color("2f4360"), Color("3d4a34")][s % 3], [0.32, 0.45, 0.55][s % 3], [0, 1, 2][s % 3])
			for i in 7: var a := i * 0.9; m.stone(V(cos(a) * 0.15, 0.03, sin(a) * 0.15), V(0.11, 0.09, 0.10) * m.r(0.7, 1.25), Props.GREY, 9)
			Relics.foot(m, 0.2, 5, false)
		"standing_stone":
			var tall: float = [2.40, 2.05, 1.70][s % 3]; var f := Relics.menhir(m, tall, [0.45, 0.50, 0.42][s % 3], [0.29, 0.27, 0.31][s % 3], Color("85847c"), [0.0, 0.35, 0.15][s % 3]); Relics.runes(m, f, 0.62, tall * 0.68, [5, 4, 3][s % 3], Props.glow(Color("7fd6c0"), 0.35)); Relics.ivy(m, func(a: float, h: float) -> Vector3: return f.call(PI / 2 - a, h), 3.1 if s % 2 == 0 else 0.0, tall * 0.7, -0.5 if s % 2 == 0 else 0.4, 70, 0.9)
			for i in 9: var a := i * 2.4 + s; m.stone(V(cos(a) * m.r(0.42, 0.62), 0.03, sin(a) * m.r(0.32, 0.5)), V(0.14, 0.10, 0.12) * m.r(0.6, 1.5), Props.GREY, 9)
			Relics.foot(m, 0.40, 12, false)
		"mushrooms":
			for i in 7:
				var a := i * 2.4; var p := V(cos(a), 0, sin(a)) * (0.13 * i * 0.72); var k: float = [1.0, 0.7, 0.55, 0.8, 0.4, 0.5, 0.35][i]; var red: bool = (i + s) % 3 != 0; var cap := Color("a63a2a") if red else Color("5fa7a0")
				m.tube([p + V(0, -0.05, 0), p + V(0.02, 0.3, 0) * k, p + V(0, 0.6, 0) * k], [0.10 * k, 0.07 * k, 0.08 * k], Color("d3c6a8"), MB.SKIN, 8); m.tube([p + V(0, 0.52, 0) * k, p + V(0, 0.56, 0) * k, p + V(0, 0.68, 0) * k, p + V(0, 0.8, 0) * k, p + V(0, 0.86, 0) * k], [0.12 * k, 0.36 * k, 0.33 * k, 0.18 * k, 0.03 * k], cap if red else Props.glow(cap, 0.22), MB.SKIN, 13)
				if red: for j in 6: var b := j * 1.9; m.ball(p + V(cos(b) * 0.26, 0.70, sin(b) * 0.26) * k, V(0.05, 0.03, 0.05) * k, Color("e6dcc2"), MB.SKIN, 6, 4)
		"altar":
			var G := Color("8d8b84"); var B := Relics; B.block(m, T(V(0, 0.05, 0)), V(2.0, 0.20, 1.2), Props.DARKS, 6, 0.016, 0.04, 4); B.block(m, T(V(0, 0.19, 0)), V(1.8, 0.10, 1.02), Props.GREY.darkened(0.1), 4, 0.010, 0.03, 4)
			for x in [-0.6, 0.6]:
				B.block(m, T(V(x, 0.29, 0)), V(0.42, 0.10, 0.76), Props.GREY, 2); B.block(m, T(V(x, 0.56, 0)), V(0.33, 0.46, 0.66), Props.GREY, 3); B.block(m, T(V(x, 0.81, 0)), V(0.42, 0.08, 0.76), Props.GREY.lightened(0.05), 2)
				for z in [-1.0, 1.0]: m.tube([V(x - 0.10, 0.40, z * 0.335), V(x - 0.10, 0.60, z * 0.335), V(x, 0.72, z * 0.335), V(x + 0.10, 0.60, z * 0.335), V(x + 0.10, 0.40, z * 0.335)], [0.014, 0.014, 0.014, 0.014, 0.014], G, MB.STONE, 5)
			B.block(m, T(V(0, 0.95, 0)), V(1.75, 0.20, 0.95), G, 7, 0.010, 0.035, 5)
			var red := Color("6b2226"); var fall := func(u: float, w: float) -> Vector3: var z := lerpf(-0.75, 0.80, w); var over := maxf(0, absf(z) - 0.485); var x := (u - 0.5) * 0.52 * (1.0 + 0.10 * over); return V(x, 1.062 - over * 1.02 + 0.004 * sin(x * 30), signf(z) * minf(absf(z), 0.485) + signf(z) * 0.018 * (1.0 + sin(x * 26.0 + z)) * float(over > 0))
			m.sheet(fall, 12, 26, func(u: float, w: float) -> Color: return GOLD.darkened(0.1) if absf(u - 0.5) > 0.40 and absf(u - 0.5) < 0.46 or w > 0.93 and w < 0.96 or w < 0.07 and w > 0.04 else red.darkened(0.25 * absf(sin(u * 14))), MB.CLOTH, Vector2(1, 2), V(0, 1, 0.3))
			for i in 9: var q: Vector3 = fall.call(i / 8.0, 1.0); m.tube([q, q - V(0, 0.05, 0)], [0.007, 0.011], GOLD, MB.STRAW, 4)
			_candle(m, V(-0.65, 1.05, 0.1), 0.24); _candle(m, V(0.7, 1.05, -0.1), 0.18); _candle(m, V(0.5, 1.05, 0.2), 0.12); _candle(m, V(-0.52, 1.05, -0.22), 0.09)
			m.tube([V(0, 1.065, 0), V(0, 1.075, 0), V(0, 1.10, 0), V(0, 1.15, 0), V(0, 1.165, 0), V(0, 1.18, 0), V(0, 1.21, 0), V(0, 1.26, 0), V(0, 1.31, 0)], [0.085, 0.08, 0.03, 0.02, 0.036, 0.02, 0.055, 0.082, 0.088], GOLD, MB.METAL, 14); m.tube([V(0, 1.295, 0), V(0, 1.30, 0)], [0.076, 0.076], Color("3a0f12"), MB.LEATHER, 12)
			for i in 6: var a := TAU * i / 6; m.ball(V(cos(a) * 0.080, 1.25, sin(a) * 0.080), V(0.012, 0.014, 0.012), [Color("a8322a"), Color("2f6f9e")][i % 2], MB.METAL, 5, 4)
			B.foot(m, 0.62, 5); for i in 10: var x := m.r(-1.0, 1.0); m.stone(V(x, 0.01, 0.62 * [1, -1][i % 2]), V(0.08, 0.05, 0.07) * m.r(0.6, 1.4), Props.GREY, 7)
		"skull_pile":
			for i in 11: var a := i * 2.4; var k := sqrt(i) * 0.14; Relics.skull(m, T(V(cos(a) * k, 0.02 + maxf(0, 0.24 - k * 0.55), sin(a) * k), V(m.r(-0.75, 0.1), m.r(-1.2, 1.2), m.r(-0.35, 0.35))), m.r(0.95, 1.25), BONE.lerp(Color("9c8f6c"), m.r(0, 0.45)), i % 3 != 0)
			for i in 5: var a := m.r(0, TAU); bone(m, V(cos(a) * 0.3, 0.06, sin(a) * 0.3), V(cos(a + 0.5) * 0.75, 0.05, sin(a + 0.5) * 0.75), 0.03)
			m.board(V(0, 0, -0.15), V(0.05, 1.25, -0.2), 0.06, 0.06, Props.OLD, V(0, 0, 1)); skull(m, V(0.05, 1.2, -0.17), 1.4, 0.1)
		"net_rack":
			for x in [-1.0, 1.0]: m.tube([V(x, -0.2, 0), V(x, 1.65, 0)], [0.06, 0.05], Props.OLD, MB.WOOD, 7, 0.05)
			m.tube([V(-1.15, 1.6, 0), V(1.15, 1.6, 0)], [0.045, 0.045], Props.OLD, MB.WOOD, 6)
			for i in 17: var x := -0.96 + i * 0.12; l.tube([V(x, 1.6, 0.03), V(x + 0.04, 1.0 - 0.15 * sin(i), 0.09), V(x, 0.5 + 0.12 * sin(i * 0.8), 0.05)], [0.009, 0.009, 0.009], [Color("8c8468", 0.0), Color("8c8468", 0.35), Color("8c8468", 0.7)], MB.STRAW, 3)
			for j in 8: var y := 1.45 - j * 0.12; l.tube([V(-0.96, y, 0.04), V(-0.3, y - 0.04, 0.08), V(0.3, y - 0.04, 0.09), V(0.96, y, 0.04)], [0.008, 0.008, 0.008, 0.008], Color("8c8468", j * 0.08), MB.STRAW, 3)
			for i in 4: m.ball(V(-0.8 + i * 0.5, 0.45, 0.08), V(0.07, 0.09, 0.07), Color("a5603c"), MB.WOOD, 7, 5)
		"mine_gate":
			  # stands at the foot of a cliff
			for x in [-1.05, 1.05]: m.board(V(x, -0.1, 0.1), V(x * 0.92, 2.25, 0.05), 0.28, 0.28, Props.DARKW, V(0, 0, 1)); m.board(V(x, -0.1, -0.9), V(x * 0.92, 2.25, -0.9), 0.24, 0.24, Props.DARKW, V(0, 0, 1)); m.board(V(x * 0.9, 1.65, 0.12), V(x * 0.35, 2.2, 0.12), 0.16, 0.14, Props.OLD, V(0, 0, 1))
			m.board(V(-1.45, 2.36, 0.08), V(1.45, 2.36, 0.08), 0.3, 0.3, Props.OLD); m.box(T(V(0, 1.05, -0.75)), V(2.0, 2.3, 0.1), Color("0d0b0a"), MB.LEATHER)
			for i in 7: m.board(V(-1.2 + i * 0.4, 2.55, 0.35), V(-1.2 + i * 0.4, 2.62, -1.2), 0.36, 0.06, Props.OLD)
			for i in 9: var a := i / 8.0 * PI; m.stone(V(-cos(a) * 1.85, sin(a) * 2.2 + 0.45, -0.55), Vector3.ONE * m.r(0.5, 0.75), Color("7d5a48"), 8)
			for sg in [-0.3, 0.3]: m.board(V(sg, 0.09, -0.7), V(sg, 0.09, 1.5), 0.06, 0.08, Props.IRON, Vector3.UP, MB.METAL)
			for i in 5: m.board(V(-0.5, 0.03, -0.4 + i * 0.42), V(0.5, 0.03, -0.4 + i * 0.42), 0.15, 0.07, Props.DARKW)
			m.box(T(V(0.62, 2.0, 0.3)), V(0.18, 0.26, 0.18), Props.glow(Color("ffb04e"), 0.7))
		"mine_cart":
			for z in [-0.36, 0.36]: m.box(T(V(0, 0.62, z), V(0.12 * signf(z), 0, 0)), V(1.15, 0.6, 0.07), Color("6a5a50"), MB.METAL)
			for x in [-0.56, 0.56]:
				m.box(T(V(x, 0.62, 0)), V(0.07, 0.6, 0.74), Color("6a5a50"), MB.METAL)
				for z in [-0.33, 0.33]:
					m.tube([V(x * 0.7, 0.2, z - 0.05), V(x * 0.7, 0.2, z + 0.05)], [0.18, 0.18], Props.IRON, MB.METAL, 12)
			for i in 12: m.stone(V(m.r(-0.4, 0.4), m.r(0.75, 0.98), m.r(-0.22, 0.22)), Vector3.ONE * m.r(0.12, 0.2), COPPER if i % 3 else VERDI, 7)
			for z in [-0.33, 0.33]: m.board(V(-0.95, 0.02, z), V(0.95, 0.02, z), 0.06, 0.07, Props.IRON, Vector3.UP, MB.METAL)
		"rail":
			  # along x, one walks over it
			for z in [-0.33, 0.33]: m.board(V(-1.6, 0.05, z), V(1.6, 0.05, z), 0.055, 0.07, Color("7a5a48"), Vector3.UP, MB.METAL)
			for i in 7: m.board(V(-1.45 + i * 0.48, 0.0, -0.52), V(-1.45 + i * 0.48 + m.r(-0.05, 0.05), 0.0, 0.52), 0.17, 0.07, Props.DARKW)
		"ore":
			for i in 15: var a := i * 2.4; var k := sqrt(i) * 0.21; m.stone(V(cos(a) * k, 0.12 + maxf(0, 0.55 - k * 0.7), sin(a) * k), Vector3.ONE * m.r(0.2, 0.32), [Color("7d5a48"), COPPER, COPPER.lightened(0.1), VERDI][i % 4], 8)
			m.tube([V(0.35, 0.1, 0.55), V(-0.15, 1.0, 0.5)], [0.03, 0.03], Props.OAK, MB.WOOD, 6); m.tube([V(-0.5, 0.88, 0.5), V(-0.15, 1.02, 0.5), V(0.2, 1.05, 0.5)], [0.01, 0.045, 0.01], Props.IRON, MB.METAL, 6)
		"crystal":
			for i in 8: var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.09 * i; spike(m, d * k, d * (k + 0.10 * i) + V(0, [1.75, 1.3, 1.0, 1.2, 0.8, 0.65, 0.7, 0.45][i], 0), 0.2 - i * 0.012, Props.glow([Color("d9743c"), Color("58b8a4")][s].lightened(0.06 * (i % 3)), 0.22)) 
			for i in 4: var a := i * 1.7; m.stone(V(cos(a) * 0.6, 0.06, sin(a) * 0.5), Vector3.ONE * 0.24, Color("6b4f42"))
		"crane":
			for x in [-0.7, 0.7]: for z in [-0.6, 0.6]: m.board(V(x, -0.1, z), V(x * 0.35, 3.0, z * 0.3), 0.14, 0.14, Props.OLD, V(0, 0, 1))
			for y in [0.9, 1.9]:
				var k: float = 1.0 - y * 0.22
				for z in [-0.6, 0.6]:
					m.board(V(-0.7 * k, y, z * k), V(0.7 * k, y, z * k), 0.1, 0.07, Props.OAK)
			m.board(V(-0.9, 2.85, 0), V(2.0, 3.45, 0), 0.17, 0.17, Props.DARKW); var ring := []
			for i in 13: var a := TAU * i / 12; ring.append(V(cos(a) * 0.3 + 1.85, sin(a) * 0.3 + 3.4, 0.16))
			m.tube(ring, ring.map(func(_q): return 0.035), Props.IRON, MB.METAL, 5, 0.0, V(0, 0, 1), false); m.tube([V(1.98, 3.3, 0.1), V(1.98, 1.35, 0.1)], [0.022, 0.022], Props.ROPE, MB.STRAW, 5); m.tube([V(1.98, 0.8, 0.1), V(1.98, 1.25, 0.1)], [0.22, 0.29], Props.OAK, MB.WOOD, 11); m.tube([V(-0.55, 0.75, 0), V(0.55, 0.75, 0)], [0.16, 0.16], Props.ROPE, MB.STRAW, 10)
		"statue":
			plinth(m, 0.75, 0.55, Props.GREY); figure(m, 0.9, 1.15, Color("a3a39b"), s % 3 == 0, s % 3 == 1, 1 if s % 3 == 2 else 0)
		"swan":
			plinth(m, 0.95, 0.4, MARBLE); var B := Relics; var c := MARBLE
			B.skin(m, 12, 26, func(i: int, j: int) -> Vector3: var a := TAU * j / 26; var t := i / 12.0; var r := sin(PI * (0.04 + 0.93 * t)); return V(sin(a) * 0.32 * r, 0.98 - 0.02 + cos(a) * 0.27 * r + 0.20 * pow(maxf(0, 0.25 - t) / 0.25, 2.0), lerpf(-0.62, 0.50, t)), func(i: int, j: int) -> Color: return B.dim(c, 0.94 + 0.10 * cos(TAU * j / 26) + 0.06 * sin(i * 3.0 + j)))
			var neck := [V(0, 1.02, 0.36), V(0, 1.20, 0.54), V(0, 1.42, 0.59), V(0, 1.62, 0.52), V(0, 1.77, 0.41), V(0, 1.88, 0.37), V(0, 1.945, 0.44)]; m.tube(neck, [0.165, 0.118, 0.092, 0.078, 0.070, 0.068, 0.062], c, MB.STONE, 13); m.ball(V(0, 1.945, 0.475), V(0.068, 0.070, 0.095), c, MB.STONE, 12, 7)
			m.tube([V(0, 1.935, 0.54), V(0, 1.915, 0.62), V(0, 1.885, 0.70)], [Vector2(0.040, 0.034), Vector2(0.034, 0.020), Vector2(0.024, 0.010)], B.dim(c, 0.72), MB.STONE, 8, 0.0, V(1, 0, 0)); m.ball(V(0, 1.965, 0.555), V(0.020, 0.022, 0.024), B.dim(c, 0.55), MB.STONE, 6, 4)
			for sg in [-1.0, 1.0]:
				m.ball(V(sg * 0.052, 1.955, 0.51), V(0.010, 0.012, 0.014), B.dim(c, 0.35), MB.STONE, 6, 4)
				for row in 3:
					for i in [9, 8, 7][row]:
						var t: float = i / 8.0; var from := V(sg * (0.26 + 0.04 * row), 1.06 + 0.10 * t + 0.02 * row, 0.24 - t * 0.36); var d := V(sg * (0.06 + 0.10 * t), 0.02 + 0.62 * t * [1.0, 0.72, 0.45][row], -[0.62, 0.42, 0.24][row] * (1.0 - 0.25 * t)); var e := d.cross(V(sg, 0.2, 0)).normalized() * 0.062; var k := m.v.size()
						for q in [[0.0, 0.5], [0.4, 1.0], [0.8, 0.9], [1.0, 0.0]]: for h in [-1.0, 0.0, 1.0]: m.point(from + d * q[0] + e * q[1] * h + V(sg * (0.014 if h == 0 else 0.0), 0, 0), V(sg, 0.25, 0) + e.normalized() * h * 0.5, B.dim(c, (1.06 if h == 0 else 0.84) * (0.86 + 0.16 * q[0])), Vector2(q[0], h), MB.STONE)
						for q in 3: for h in 2: var a := k + q * 3 + h; m.tri(a, a + 1, a + 3); m.tri(a + 1, a + 4, a + 3)
			for i in 7: var a := (i - 3) * 0.24; B._feather(m, V(sin(a) * 0.10, 1.10, -0.50), V(sin(a) * 0.24, 0.18, -0.26), 0.05, B.dim(c, 0.96))
			var ring := []; for i in 15: var a := TAU * i / 14; ring.append(V(cos(a) * 0.094, 1.50 - 0.02 * sin(a), 0.572 + sin(a) * 0.092))
			m.tube(ring, ring.map(func(_q): return 0.016), GOLD, MB.METAL, 6, 0.0, V(0, 1, 0), false)
		"candles":
			for i in 9: var a := i * 2.4; var k := sqrt(i) * 0.17; _candle(m, V(cos(a) * k, 0, sin(a) * k), [0.6, 0.42, 0.5, 0.3, 0.36, 0.22, 0.3, 0.18, 0.24][i])
		"chapel":
			var W := 3.0; var D := 2.6; var st := Color("8c8a84"); wall(m, V(-W / 2, 0, D / 2), V(W / 2, 0, D / 2), 2.3, 0.32, st, 0.0, [[W / 2, -1, 0.95, 2.9], [0.45, 0.8, 0.4, 1.1], [W - 0.45, 0.8, 0.4, 1.1]]); wall(m, V(-W / 2, 0, -D / 2), V(W / 2, 0, -D / 2), 2.3, 0.32, st)
			for x in [-W / 2, W / 2]:
				wall(m, V(x, 0, -D / 2), V(x, 0, D / 2), 2.3, 0.32, st.darkened(0.06), 0.0, [[0.8, 0.8, 0.4, 1.1], [1.8, 0.8, 0.4, 1.1]])
				for z in [-D / 2, D / 2]:
					m.box(T(V(x * 1.06, 0.95, z * 1.05)), V(0.42, 2.0, 0.42), st, MB.STONE, 0.05)
			m.box(T(V(0, 0.95, D / 2 - 0.12)), V(0.95, 1.9, 0.08), Color("4a3424"))
			for x in [-1.05, 1.05]: m.box(T(V(x, 1.35, D / 2 - 0.08)), V(0.36, 1.0, 0.03), Props.glow([Color("ffc873"), Color("7fb0e8")][s], 0.5))
			for i in 12: var y := 2.35 + i * 0.15; var w := W * (1 - i / 13.0); m.box(T(V(0, y, D / 2)), V(w, 0.15, 0.28), st, MB.STONE, 0.02); m.box(T(V(0, y, -D / 2)), V(w, 0.15, 0.28), st, MB.STONE, 0.02)
			var q := MB.new(s + 40); q.at = T(Vector3.ZERO, V(0, PI / 2, 0)); m.at = q.at; roof(m, D, W, 2.3, 1.9, Color("4d5560")); m.at = Transform3D.IDENTITY; m.box(T(V(0, 4.65, D / 2)), V(0.09, 0.75, 0.09), GOLD, MB.METAL); m.box(T(V(0, 4.75, D / 2)), V(0.45, 0.09, 0.09), GOLD, MB.METAL)
		"bell_tower":
			var st := Color("85837d")
			for x in [-0.85, 0.85]: for z in [-0.85, 0.85]: wall(m, V(x - 0.25, 0, z), V(x + 0.25, 0, z), 3.4, 0.5, st)
			wall(m, V(-0.85, 0, 0.85), V(0.85, 0, 0.85), 2.1, 0.34, st, 0.0, [[0.85, -1, 0.75, 2.7]]); wall(m, V(-0.85, 0, -0.85), V(0.85, 0, -0.85), 2.1, 0.34, st)
			for x in [-0.85, 0.85]: wall(m, V(x, 0, -0.85), V(x, 0, 0.85), 2.1, 0.34, st)
			m.box(T(V(0, 3.5, 0)), V(2.35, 0.2, 2.35), st, MB.STONE, 0.04); cone(m, 1.55, 3.6, 1.5, Color("4d5560")); m.board(V(-0.9, 3.2, 0), V(0.9, 3.2, 0), 0.14, 0.14, Props.DARKW)
			m.tube([V(0, 3.15, 0), V(0, 3.08, 0), V(0, 2.8, 0), V(0, 2.5, 0), V(0, 2.42, 0)], [0.06, 0.2, 0.26, 0.36, 0.44], GOLD.darkened(0.15), MB.METAL, 16); m.ball(V(0, 2.4, 0), Vector3.ONE * 0.08, Props.IRON, MB.METAL, 7, 5); m.box(T(V(0, 1.0, 0.2)), V(1.0, 2.0, 0.2), COAL, MB.LEATHER)
		"abbey_wall":
			wall(m, V(-1.7, 0, 0), V(1.7, 0, 0), 3.0, 0.42, Color("8c8a84"), 1.7 if s else 1.1, [[1.7, 0.75, 1.0, 2.0]])
			for i in 5: m.stone(V(m.r(-1.6, 1.6), 0.08, m.r(0.35, 0.7)), Vector3.ONE * m.r(0.15, 0.28), Props.GREY)
			for x in [-0.5, 0.0, 0.5]: m.tube([V(x, 0.75, 0), V(x, 2.0 - absf(x) * 0.5, 0)], [0.05, 0.05], Color("a3a39b"), MB.STONE, 7)
		"castle_wall":
			wall(m, V(-1.7, 0, 0), V(1.7, 0, 0), 2.5, 0.8, Color("8b8375"), 1.3 * s)
			if s == 0: for i in 4: m.box(T(V(-1.35 + i * 0.9, 2.7, 0)), V(0.52, 0.5, 0.82), Color("8b8375"), MB.STONE, 0.05)
			for i in 6: m.stone(V(m.r(-1.6, 1.6), 0.1, m.r(0.5, 0.95)), Vector3.ONE * m.r(0.16, 0.34), Color("7d766a"))
		"tower":
			round_tower(m, 1.35, 4.6, Color("8b8375"), 2.0 if s else 0.5); m.box(T(V(0, 0.8, 1.42)), V(0.8, 1.6, 0.12), Color("4d3827")); m.box(T(V(0, 2.5, 1.48)), V(0.2, 0.7, 0.08), COAL, MB.LEATHER)
			for i in 7: m.stone(V(m.r(-1.7, 1.7), 0.1, m.r(1.5, 2.0)), Vector3.ONE * m.r(0.15, 0.32), Color("7d766a"))
		"white_tower":
			round_tower(m, 1.1, 5.2, MARBLE, 0.0, 0.2); cone(m, 1.25, 5.2, 1.9, Color("5f86a0")); m.box(T(V(0, 0.8, 1.2)), V(0.7, 1.6, 0.12), Color("5f86a0").darkened(0.3))
			for y in [2.3, 3.8]: m.box(T(V(0, y, 1.14)), V(0.28, 0.6, 0.12), Props.glow(Color("ffe2a0"), 0.5))
		"lighthouse":
			round_tower(m, 1.15, 5.0, Color("8f8c84"), 0.0, 0.45); m.tube([V(0, 5.0, 0), V(0, 5.18, 0)], [1.15, 1.15], Props.DARKS, MB.STONE, 18); m.tube([V(0, 5.18, 0), V(0, 5.8, 0)], [0.42, 0.42], Props.glow(Color("ffd27a"), 1.0), MB.LEATHER, 12)
			for i in 6: var a := TAU * i / 6; m.board(V(cos(a) * 0.75, 5.15, sin(a) * 0.75), V(cos(a) * 0.75, 5.9, sin(a) * 0.75), 0.07, 0.07, Props.IRON, V(cos(a), 0, sin(a)), MB.METAL)
			cone(m, 1.05, 5.85, 0.8, Color("6e2f28")); m.box(T(V(0, 0.8, 1.2)), V(0.7, 1.6, 0.14), Color("4d3827"))
			for y in [2.4, 3.7]: m.box(T(V(0, y, 1.0)), V(0.24, 0.4, 0.14), COAL, MB.LEATHER)
		"column":      # 0 whole, 1 broken with its fallen drum, 2 a stump with a capital beside it
			var c: Color = [MARBLE, MARBLE.darkened(0.08), MARBLE.lerp(SAND, 0.25)][s % 3].darkened(0.06); var y := 0.42; var up: int = [5, 3, 2][s % 3]; var B := Relics
			B.block(m, T(V(0, 0.09, 0)), V(0.95, 0.32, 0.95), c.darkened(0.14), 5, 0.016, 0.045, 3); B.moulding(m, Vector3.ZERO, [Vector2(0.36, 0.25), Vector2(0.41, 0.265), Vector2(0.425, 0.295), Vector2(0.41, 0.325), Vector2(0.365, 0.335), Vector2(0.355, 0.355), Vector2(0.375, 0.365), Vector2(0.385, 0.385), Vector2(0.37, 0.41), Vector2(0.33, 0.425)], c)
			for i in up: var hh: float = (0.28 + [5, 3, 2][s % 3] * 0.55 - 0.42) / up; B.drum(m, V(m.r(-0.008, 0.008), 0, m.r(-0.008, 0.008)), y, y + hh, 0.325 - 0.007 * i, c.lerp(SAND, m.r(0, 0.14)), 16, 0.30 if s % 3 and i == up - 1 else 0.0); y += hh
			var cap := func(at: Vector3) -> void:
				B.moulding(m, at, [Vector2(0.29, -0.30), Vector2(0.315, -0.29), Vector2(0.315, -0.265), Vector2(0.285, -0.255), Vector2(0.285, -0.14), Vector2(0.31, -0.04), Vector2(0.37, 0.0)], c)
				for i in 8: B.acanthus(m, at + V(0, -0.255, 0), TAU * i / 8, 0.285, 0.165, 0.10, c); B.acanthus(m, at + V(0, -0.225, 0), TAU * (i + 0.5) / 8, 0.285, 0.235, 0.095, c)
				B.block(m, T(at + V(0, 0.045, 0)), V(0.82, 0.08, 0.82), c, 3, 0.008, 0.02); B.block(m, T(at + V(0, 0.12, 0)), V(0.88, 0.08, 0.88), c.lightened(0.05), 5, 0.008, 0.025, 3)
			if s % 3 == 0: cap.call(V(0, y + 0.06, 0))
			elif s % 3 == 1: B.drum(m, V(0.62, 0.27, 0.47), 0.0, 0.62, 0.31, c, 16, 0.10, Basis(V(0, 0, 1), -1.5) * Basis(V(0, 1, 0), 1.0)); B.block(m, T(V(-0.52, 0.06, 0.52), V(0.3, 0.7, 0.25)), V(0.34, 0.18, 0.26), c, 6)
			else: m.at = T(V(0.72, 0.32, 0.36), V(0.25, 0.4, -1.25)); cap.call(V(0, 0, 0)); m.at = Transform3D.IDENTITY
			for i in 6: var a := i * 2.4 + s; B.block(m, T(V(cos(a), 0, sin(a)) * m.r(0.56, 0.78) + V(0, 0.03, 0), V(m.r(-0.5, 0.5), a, m.r(-0.5, 0.5))), V(0.18, 0.12, 0.14) * m.r(0.6, 1.4), c, 4, 0.01, 0.025, 1)
			B.ivy(m, func(a: float, h: float) -> Vector3: return V(cos(a), 0, sin(a)) * (0.335 if h > 0.2 else 0.42 - 0.4 * h) + V(0, 0.26 + h, 0), 0.6 + s, y * 0.72 - 0.2, 3.4, 95); B.foot(m, 0.49, 13)
		"crypt":
			var st := Color("77757a"); wall(m, V(-1.1, 0, 1.0), V(1.1, 0, 1.0), 1.7, 0.34, st, 0.0, [[1.1, -1, 0.85, 2.4]]); wall(m, V(-1.1, 0, -1.0), V(1.1, 0, -1.0), 1.7, 0.34, st)
			for x in [-1.1, 1.1]: wall(m, V(x, 0, -1.0), V(x, 0, 1.0), 1.7, 0.34, st); m.tube([V(x * 0.8, 0, 1.3), V(x * 0.8, 1.65, 1.3)], [0.16, 0.14], MARBLE.darkened(0.2), MB.STONE, 11)
			m.box(T(V(0, 0.8, 0.85)), V(0.9, 1.6, 0.05), COAL, MB.LEATHER)
			for i in 5: m.tube([V(-0.32 + i * 0.16, 0, 1.02), V(-0.32 + i * 0.16, 1.45, 1.02)], [0.018, 0.018], Props.IRON, MB.METAL, 5)
			for i in 6: m.box(T(V(0, 1.75 + i * 0.14, 0.1)), V(2.7 * (1 - i / 7.0), 0.15, 2.7), st.darkened(0.1 * (i % 2)), MB.STONE, 0.03)
			skull(m, V(0, 1.95, 1.42), 1.8, 0)
		"dummy":
			m.board(V(0, -0.2, 0), V(0, 1.75, 0), 0.1, 0.1, Props.OLD, V(0, 0, 1)); m.board(V(-0.62, 1.25, 0), V(0.62, 1.28, 0), 0.09, 0.09, Props.OLD); m.tube([V(0, 0.65, 0), V(0, 0.75, 0), V(0, 1.1, 0), V(0, 1.42, 0)], [0.12, 0.2, 0.23, 0.15], Color("a98f4e"), MB.STRAW, 11, 0.06); m.ball(V(0, 1.62, 0), V(0.14, 0.17, 0.14), Color("b09a6c"), MB.CLOTH, 9, 6)
			for y in [0.85, 1.25]: m.tube([V(0, y, 0), V(0, y + 0.05, 0)], [0.235, 0.235], Props.ROPE.darkened(0.3), MB.STRAW, 11)
			m.tube([V(-0.3, 0.98, 0.24), V(-0.3, 0.98, 0.29)], [0.3, 0.27], [Color("7d2a28"), Color("2f4360")][s], MB.WOOD, 16); m.ball(V(-0.3, 0.98, 0.3), Vector3.ONE * 0.07, Props.IRON, MB.METAL, 8, 5)
		"weapon_rack":
			for x in [-0.8, 0.8]: m.board(V(x, -0.1, -0.2), V(x, 1.25, 0), 0.09, 0.09, Props.OLD, V(0, 0, 1)); m.board(V(x, -0.1, 0.3), V(x, 1.15, 0), 0.08, 0.08, Props.OLD, V(0, 0, 1))
			for y in [0.45, 1.15]: m.board(V(-0.95, y, 0.05), V(0.95, y, 0.05), 0.1, 0.07, Props.OAK)
			for i in 6:
				var x := -0.65 + i * 0.26
				if i % 2: m.board(V(x, 0.15, 0.16), V(x, 1.15, 0.12), 0.065, 0.018, Color("9aa0a6"), V(0, 0, 1), MB.METAL); m.box(T(V(x, 1.17, 0.12)), V(0.24, 0.04, 0.05), GOLD, MB.METAL); m.tube([V(x, 1.18, 0.12), V(x, 1.4, 0.11)], [0.022, 0.022], Color("5a3a26"), MB.LEATHER, 6)
				else: m.tube([V(x, 0.0, 0.22), V(x, 1.9, 0.05)], [0.022, 0.022], Props.OAK, MB.WOOD, 6); m.tube([V(x, 1.88, 0.05), V(x, 1.95, 0.05), V(x, 2.2, 0.03)], [0.02, 0.055, 0.005], Color("9aa0a6"), MB.METAL, 5)
		"sword_grave":
			for i in 5:
				var a := i * 2.4; var p := V(cos(a), 0, sin(a)) * 0.24 * i * 0.8; var q := T(p, V(m.r(-0.3, 0.3), m.r(-0.6, 0.6), m.r(-0.3, 0.3)))
				if i % 2 == 0: Relics.blade_(m, q, 0.76, 0.040, Color("9aa1a8"), [Color("5a3a26"), Color("3a2f3a"), Color("4a2222")][i / 2], GOLD)
				else:      # a spear; the other one broke
					var L := 1.35 if i == 1 else 0.85; m.tube([q * V(0, -0.1, 0), q * V(0.01, L * 0.5, 0), q * V(0, L, 0)], [0.024, 0.023, 0.020], Props.OLD, MB.WOOD, 7, 0.05)
					if i == 1: m.tube([q * V(0, L - 0.06, 0), q * V(0, L + 0.02, 0), q * V(0, L + 0.07, 0), q * V(0, L + 0.27, 0)], [0.026, 0.022, Vector2(0.044, 0.012), 0.003], Color("8d949b"), MB.METAL, 6); l.sheet(func(u: float, w: float) -> Vector3: return q * V(0.02 + u * 0.26, L - 0.10 - w * 0.13 * (1.0 - 0.5 * u) - 0.05 * u, 0.02 * sin(u * 9)), 8, 3, func(u: float, _w: float) -> Color: return Color([Color("7d2a28"), Color("2f4360"), Color("5d5a30")][s % 3].darkened(0.2 * absf(sin(u * 9))), u * 0.6), MB.CLOTH, Vector2(1, 1), V(0, 0.2, 1))
					else: for k in 4: var b := k * 1.6; m.tube([q * V(cos(b) * 0.012, L - 0.02, sin(b) * 0.012), q * V(cos(b) * 0.018, L + m.r(0.03, 0.10), sin(b) * 0.018)], [0.009, 0.002], Props.OAK, MB.WOOD, 4)
			Relics.shield(m, T(V(0.27, 0.21, 0.44), V(1.05, 0.25, 0.0)), 0.33, [Color("6e3a35"), Color("3f5068"), Color("5b5f3a")][s % 3]); Relics.helm(m, T(V(-0.42, 0.10, 0.3), V(0.5, 0.7, 1.15)), 1.0, Color("7e848a"))
			for i in 3: var a := i * 2.1 + 0.6; m.stone(V(cos(a) * 0.5, 0.02, sin(a) * 0.45), V(0.10, 0.07, 0.09) * m.r(0.7, 1.3), Props.GREY, 8)
		"horse_bones":
			var B := Relics; var old := BONE.lerp(Color("9c8f6c"), 0.2); var sp := func(t: float) -> Vector3: return V(-0.95 + t * 1.75, 0.50 + 0.07 * sin(t * 5.4) + 0.05 * t, 0.03 * sin(t * 4.0))
			for i in 15: var t := i / 14.0; var d: Vector3 = (sp.call(t + 0.03) - sp.call(t - 0.03)).normalized(); B.joint(m, sp.call(t), d, V(0, 1, 0), 0.105, B.dim(old, m.r(0.92, 1.06)), 1.5 if i > 9 and i < 13 else 0.9)
			for i in 9:
				var x := -0.42 + i * 0.125; var k := 1.0 - 0.05 * absf(i - 5)
				for sg in [-1.0, 1.0]: B.rib(m, [V(x, 0.54, sg * 0.04), V(x - 0.03, 0.50 * k, sg * 0.24 * k), V(x - 0.04, 0.24, sg * 0.31 * k), V(x + 0.02, 0.01, sg * 0.20)], 0.021, old, (i * 5 + int(sg) + s) % 7 == 0)
			for i in 6: var t := i / 5.0; var p := V(0.80, 0.56, 0.03).lerp(V(1.16, 0.62, 0.10), t) + V(0, 0.10 * sin(PI * t), 0); B.joint(m, p, V(1, 0.2 - 0.6 * t, 0.15).normalized(), V(0.1, 1, 0).normalized(), 0.095, old, 0.7)
			# the long head: brow, eye, nose, cheek teeth, the lower jaw fallen open
			m.tube([V(1.13, 0.60, 0.09), V(1.20, 0.60, 0.10), V(1.29, 0.50, 0.12), V(1.42, 0.35, 0.15), V(1.56, 0.20, 0.185), V(1.64, 0.10, 0.20)], [Vector2(0.05, 0.05), Vector2(0.085, 0.078), Vector2(0.092, 0.095), Vector2(0.058, 0.076), Vector2(0.043, 0.052), Vector2(0.030, 0.026)], [B.dim(old, 0.8), old, old, B.dim(old, 1.08), B.dim(old, 1.05), B.dim(old, 0.8)], MB.SKIN, 12, 0.02, V(0, 0, 1))
			for sg in [-1.0, 1.0]: m.ball(V(1.29, 0.525, 0.12 + sg * 0.080), V(0.036, 0.034, 0.022), COAL, MB.LEATHER, 8, 5); m.tube([V(1.235, 0.56, 0.11 + sg * 0.088), V(1.29, 0.565, 0.12 + sg * 0.100), V(1.34, 0.50, 0.13 + sg * 0.092)], [0.012, 0.015, 0.011], B.dim(old, 1.1), MB.SKIN, 5); m.ball(V(1.60, 0.165, 0.193 + sg * 0.030), V(0.024, 0.014, 0.012), COAL, MB.LEATHER, 6, 4); m.tube([V(1.22, 0.46, 0.11 + sg * 0.075), V(1.27, 0.32, 0.12 + sg * 0.070), V(1.42, 0.17, 0.15 + sg * 0.045), V(1.60, 0.03, 0.19 + sg * 0.018)], [Vector2(0.018, 0.045), Vector2(0.016, 0.045), Vector2(0.015, 0.03), Vector2(0.014, 0.018)], B.dim(old, 0.95), MB.SKIN, 6, 0.0, V(0, 0, 1))
			for sg in [-1.0, 1.0]: for i in 6: var t := i / 5.0; var p := V(1.36, 0.29, 0.14 + sg * 0.05).lerp(V(1.50, 0.155, 0.17 + sg * 0.04), t); m.box(T(p, V(0, 0, -0.8)), V(0.022, 0.026, 0.018), B.dim(old, 1.12), MB.SKIN, 0.003)
			for q in [[-0.80, 0.25, 0.55, 0.30], [-0.72, -0.28, 0.45, -0.35], [0.58, 0.26, -0.2, 0.35], [0.70, -0.24, 0.3, -0.45]]:
				var h := V(q[0], 0.42, q[1] * 0.4); var kn := h + V(q[2] * 0.35, -0.24, q[1] * 1.0); var an := kn + V(-q[2] * 0.3, -0.13, q[3] * 0.65); kn.y = maxf(kn.y, 0.07); an.y = 0.035; B.bone(m, h, kn, 0.034, old); B.bone(m, kn, an, 0.026, old); m.tube([an, an + V(0.05, 0.0, q[3] * 0.12), an + V(0.10, -0.01, q[3] * 0.22)], [0.026, 0.036, 0.046], B.dim(Color("5b5044"), 1.0), MB.LEATHER, 7)
			m.ball(V(-0.92, 0.50, 0.0), V(0.13, 0.08, 0.15), old, MB.SKIN, 9, 5); B.foot(m, 0.35, 5)
		"ice_spikes":
			for i in 9: var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.085 * i; spike(m, d * k, d * (k + 0.12 * i) + V(0, [2.2, 1.7, 1.3, 1.5, 1.0, 0.8, 0.9, 0.6, 0.5][i], 0), 0.24 - i * 0.014, Props.glow(ICE.lerp(Color("5f9cc0"), 0.12 * i), 0.10), 5, MB.LEATHER)
		"obsidian":
			for i in 9: var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.095 * i; spike(m, d * k, d * (k + 0.16 * i) + V(0, [1.9, 1.5, 1.1, 1.35, 0.85, 0.7, 0.8, 0.5, 0.45][i], 0), 0.27 - i * 0.015, OBSID.lerp(Color("453a55"), 0.09 * i), 5, MB.LEATHER)
			m.ball(V(0, 0.06, 0), V(0.5, 0.05, 0.5), Props.glow(Color("ff5a1c"), 0.6), MB.STONE, 10, 4)
		"cairn":
			var y := 0.0
			for i in 7:
				var k := 1.0 - i * 0.12; var n: int = [6, 5, 4, 3, 2, 1, 1][i]
				for j in n: var a := TAU * j / n + i * 0.8 + s; var d: float = 0.0 if n == 1 else 0.33 * k; var w := (0.30 if n > 1 else 0.36) * k * m.r(0.85, 1.15); m.stone(V(cos(a) * d, y + 0.10, sin(a) * d * 0.9), V(w, 0.135, w * 0.85), Props.GREY.lerp(Props.DARKS, m.r(0, 0.7)).lerp(SAND, m.r(0, 0.2)), 10)
				if n > 2: m.stone(V(0, y + 0.08, 0), V(0.3 * k, 0.13, 0.3 * k), Props.DARKS, 6)
				y += 0.2
			m.tube([V(0, y - 0.3, 0), V(0.02, y + 0.3, 0), V(0.05, y + 0.72, 0)], [0.026, 0.024, 0.020], Props.OLD, MB.WOOD, 7, 0.06); flag(l, V(0.05, y + 0.68, 0), 0.5, 0.35, [Color("7d2a28"), Color("8a6a2a"), Color("3f5a68")][s % 3], 0.5)
			m.tube([V(0.05, y + 0.66, 0), V(0.16, y + 0.50, 0.12), V(0.33, y + 0.02, 0.30)], [0.006, 0.006, 0.006], Props.ROPE, MB.STRAW, 4); for i in 4: var t := 0.2 + i * 0.2; var p := V(0.05, y + 0.62, 0).lerp(V(0.33, y + 0.02, 0.30), t); l.sheet(func(u: float, w: float) -> Vector3: return p + V(u * 0.09 - 0.045, -w * 0.12 * (1.0 - 0.3 * absf(sin(u * 8 + i))), 0.01 * sin(u * 6)), 3, 3, func(_u: float, w: float) -> Color: return Color([Color("8f3a30"), Color("c0a04a"), Color("4a6a80"), Color("b9b09a")][i], w * 0.5), MB.CLOTH, Vector2(0.2, 0.2), V(0.5, 0.2, 1))
			if s % 3 == 1: Relics.skull(m, T(V(0.05, 0.42, 0.44), V(-0.2, 0.15, 0)), 1.1, BONE)
			for i in 6: var a := i * 1.05 + 0.4; m.stone(V(cos(a) * m.r(0.62, 0.8), 0.02, sin(a) * m.r(0.55, 0.75)), V(0.12, 0.08, 0.10) * m.r(0.7, 1.4), Props.GREY, 8)
			Relics.foot(m, 0.58, 10, false)
		"basalt":
			for i in 13: var a := i * 2.4; var k := sqrt(i) * 0.36; var hh := maxf(0.3, (2.3 - k * 1.2) * m.r(0.75, 1.1)); m.tube([V(cos(a) * k, -0.2, sin(a) * k), V(cos(a) * k, hh - 0.03, sin(a) * k), V(cos(a) * k, hh, sin(a) * k)], [0.31, 0.31, 0.27], BASALT.lerp(Color("565258"), m.r(0, 0.6)), MB.STONE, 6, 0.0, V(1, 0, 0))
		"dragon_bones":
			var B := Relics; var old := BONE.lerp(Color("9c8f6c"), 0.25)
			for i in 6:
				var x := -1.6 + i * 0.55; var k: float = [0.7, 0.95, 1.1, 1.05, 0.85, 0.6][i]
				for sg in [-1.0, 1.0]: B.rib(m, [V(x - 0.14, 1.88 * k, sg * 0.05), V(x - 0.12, 1.68 * k, sg * 0.48 * k), V(x - 0.08, 0.95 * k, sg * 0.86 * k), V(x, 0.0, sg * 0.74 * k)], 0.082, B.dim(old, m.r(0.9, 1.06)), i == 4 and sg > 0)
			for i in 17: var t := i / 16.0; var x := -2.0 + t * 3.55; var y := 0.14 + 0.03 * sin(i * 2.0); B.joint(m, V(x, y, 0.06 * sin(t * 6.0)), V(1, 0, 0.36 * cos(t * 6.0)).normalized(), V(0, 1, m.r(-0.3, 0.3)).normalized(), 0.21, B.dim(old, m.r(0.88, 1.05)), 1.3)
			for i in 7: var t := i / 6.0; B.joint(m, V(-2.12 - t * 0.55, 0.09 - 0.04 * t, 0.35 * t * t), V(-1, 0, 0.5 * t).normalized(), V(0, 1, 0), 0.17 * (1 - 0.6 * t), old, 0.8)
			var cr := func(i: int) -> Vector2: return [Vector2(0.10, 0.10), Vector2(0.25, 0.20), Vector2(0.33, 0.25), Vector2(0.27, 0.22), Vector2(0.19, 0.15), Vector2(0.17, 0.115), Vector2(0.15, 0.10), Vector2(0.06, 0.045)][i]
			var line := [V(1.62, 0.38, 0), V(1.74, 0.42, 0), V(2.00, 0.46, 0), V(2.24, 0.42, 0), V(2.42, 0.33, 0), V(2.64, 0.26, 0), V(2.82, 0.22, 0), V(2.93, 0.17, 0)]; B.skin(m, 7, 26, func(i: int, j: int) -> Vector3: var a := TAU * j / 26; var r: Vector2 = cr.call(i); var up := maxf(0, sin(a)); var ridge := 1.0 + 0.14 * exp(-pow((absf(cos(a)) - 0.55) / 0.2, 2)) * up * float(i < 5); return line[i] + V(0, sin(a) * r.y * ridge * (0.55 if sin(a) < 0 else 1.0), cos(a) * r.x * ridge), func(i: int, j: int) -> Color: return B.dim(old, (1.02 if sin(TAU * j / 26) > -0.2 else 0.65) * (1.0 + 0.15 * B.nz(V(i * 0.9, j * 0.4, 3)))), MB.SKIN)
			for sg in [-1.0, 1.0]:
				m.tube([V(1.84, 0.58, sg * 0.18), V(1.66, 0.80, sg * 0.32), V(1.42, 1.02, sg * 0.42), V(1.16, 1.12, sg * 0.42)], [0.085, 0.064, 0.042, 0.008], [B.dim(old, 0.8), B.dim(old, 0.7), B.dim(old, 0.62), B.dim(old, 0.5)], MB.SKIN, 9, 0.05); m.tube([V(1.80, 0.40, sg * 0.28), V(1.62, 0.44, sg * 0.42), V(1.42, 0.52, sg * 0.50)], [0.055, 0.035, 0.006], B.dim(old, 0.7), MB.SKIN, 7)
				m.ball(V(2.16, 0.52, sg * 0.22), V(0.10, 0.075, 0.06), COAL, MB.LEATHER, 10, 6); m.tube([V(2.03, 0.60, sg * 0.24), V(2.16, 0.635, sg * 0.25), V(2.29, 0.56, sg * 0.225)], [0.028, 0.036, 0.022], B.dim(old, 1.1), MB.SKIN, 6); m.ball(V(2.80, 0.30, sg * 0.075), V(0.05, 0.022, 0.03), COAL, MB.LEATHER, 7, 4)
				B.rib(m, [V(1.80, 0.28, sg * 0.30), V(2.10, 0.09, sg * 0.31), V(2.50, 0.05, sg * 0.21), V(2.88, 0.055, sg * 0.05)], 0.050, old)
				for i in 9: var t := i / 8.0; var p := V(2.28, 0.27, sg * 0.235).lerp(V(2.86, 0.165, sg * 0.095), t); var L := 0.16 if i in [6, 7] else m.r(0.07, 0.11); if m.rng.randf() < 0.9: m.tube([p, p - V(0.01, L * 0.5, -sg * 0.008), p - V(0.035, L, 0)], [0.022, 0.016, 0.002], B.dim(old, 1.12), MB.SKIN, 6)
				for i in 7: var p := V(2.34, 0.08, sg * 0.25).lerp(V(2.80, 0.07, sg * 0.10), i / 6.0); m.tube([p, p + V(-0.015, m.r(0.05, 0.09), 0)], [0.017, 0.002], B.dim(old, 1.08), MB.SKIN, 5)
			for q in [[-1.2, 1.15], [0.9, -1.2]]: var p := V(q[0], 0.09, q[1]); B.bone(m, p, p + V(0.62, 0, 0.16 * signf(q[1])), 0.075, old); for k in 4: B.bone(m, p + V(0.70 + 0.02 * k, -0.03, 0.16 * signf(q[1]) + (k - 1.5) * 0.09), p + V(0.98, -0.05, 0.18 * signf(q[1]) + (k - 1.5) * 0.17), 0.026, old)
		"vent":
			for i in 11: var a := TAU * i / 11; m.stone(V(cos(a) * 0.55, 0.12, sin(a) * 0.55), V(0.27, m.r(0.25, 0.45), 0.24), BASALT, 8)
			m.ball(V(0, 0.1, 0), V(0.45, 0.12, 0.45), Props.glow(Color("ff6a1e"), 0.9), MB.STONE, 12, 5)
		"arch":
			  # the Mist Gate
			for x in [-1.25, 1.25]: wall(m, V(x - 0.35, 0, 0), V(x + 0.35, 0, 0), 2.3, 0.75, MARBLE)
			for i in 11: var a := PI * (i + 0.5) / 11; m.box(T(V(-cos(a) * 1.25, 2.3 + sin(a) * 1.25, 0), V(0, 0, PI / 2 - a)), V(0.42, 0.72, 0.72), MARBLE.lerp(MARBLE.darkened(0.25), m.r(0, 1)), MB.STONE, 0.04)
			m.box(T(V(0, 3.75, 0.05)), V(0.4, 0.5, 0.8), GOLD, MB.METAL, 0.05); l.sheet(func(u: float, w: float): return V(lerpf(-0.92, 0.92, u), w * (2.3 + 0.95 * sin(PI * u)), 0), 10, 8, Color("bfe3e6", 0.0), MB.CLOTH, Vector2(1, 1), V(0, 0, 1))
		"throne":
			var B := Relics; var M := MARBLE; B.block(m, T(V(0, 0.10, 0)), V(2.4, 0.30, 2.0), M.darkened(0.2), 7, 0.012, 0.04, 5); B.block(m, T(V(0, 0.36, -0.15)), V(1.8, 0.20, 1.4), M.darkened(0.1), 6, 0.010, 0.035, 4); B.block(m, T(V(0, 0.52, -0.2)), V(1.06, 0.12, 0.90), M.darkened(0.05), 2, 0.006, 0.03, 3); B.block(m, T(V(0, 0.78, -0.2)), V(0.95, 0.42, 0.80), M, 3, 0.006, 0.03, 3)
			B.block(m, T(V(0, 1.55, -0.62)), V(1.0, 1.55, 0.18), M, 3, 0.006, 0.03, 4); B.block(m, T(V(0, 2.40, -0.62)), V(1.12, 0.14, 0.26), M.lightened(0.03), 4, 0.006, 0.03, 3)
			for sg in [-1.0, 1.0]:
				for z in [0.16, -0.50]: m.tube([V(sg * 0.55, 0.60, z), V(sg * 0.55, 0.66, z), V(sg * 0.55, 0.70, z), V(sg * 0.55, 1.10, z), V(sg * 0.55, 1.14, z), V(sg * 0.55, 1.18, z)], [0.08, 0.08, 0.055, 0.05, 0.075, 0.075], M, MB.STONE, 12)
				m.tube([V(sg * 0.55, 1.23, -0.55), V(sg * 0.55, 1.25, -0.1), V(sg * 0.55, 1.24, 0.14), V(sg * 0.55, 1.17, 0.25), V(sg * 0.55, 1.10, 0.22), V(sg * 0.55, 1.13, 0.15)], [Vector2(0.085, 0.05), Vector2(0.085, 0.05), Vector2(0.085, 0.05), Vector2(0.075, 0.042), Vector2(0.06, 0.03), Vector2(0.04, 0.02)], GOLD, MB.METAL, 9, 0.0, V(1, 0, 0))
				m.tube([V(sg * 0.53, 0.62, -0.52), V(sg * 0.53, 2.36, -0.52)], [0.030, 0.030], GOLD, MB.METAL, 8); for y in [1.4, 1.9]: m.ball(V(sg * 0.53, y, -0.52), Vector3.ONE * 0.045, GOLD.lightened(0.1), MB.METAL, 8, 5)
				spike(m, V(sg * 0.5, 2.5, -0.6), V(sg * 0.62, 3.35, -0.62), 0.085, GOLD, 6, MB.METAL); m.ball(V(sg * 0.5, 2.49, -0.6), V(0.10, 0.05, 0.10), GOLD, MB.METAL, 10, 5)
			spike(m, V(0, 2.6, -0.6), V(0, 3.7, -0.62), 0.11, GOLD, 6, MB.METAL); m.ball(V(0, 2.52, -0.6), V(0.14, 0.07, 0.12), GOLD, MB.METAL, 10, 5); for sg in [-1.0, 1.0]: spike(m, V(sg * 0.25, 2.5, -0.6), V(sg * 0.31, 3.0, -0.61), 0.06, GOLD, 6, MB.METAL)
			var red := Color("5a2434"); B.skin(m, 6, 28, func(i: int, j: int) -> Vector3: var a := TAU * j / 28; var t := i / 6.0; var c := cos(a); var e := sin(a); var r := 1.0 / pow(pow(absf(c), 5.0) + pow(absf(e), 5.0), 0.2) * (cos((t - 0.5) * PI * 0.92) * 0.25 + 0.75) * (1.0 if i < 6 else 0.05); return V(c * r * 0.38, 1.02 + t * 0.13 + (0.0 if i < 6 else 0.02), -0.15 + e * r * 0.34), func(i: int, _j: int) -> Color: return GOLD.darkened(0.1) if i == 3 else red.lightened(0.012 * i), MB.CLOTH)
			for row in 5: for i in 3: var p := V((i - 1) * 0.22, 1.22 + row * 0.235, -0.515); m.ball(p, V(0.135, 0.145, 0.040), red.lightened(0.04 * ((row + i) % 2)), MB.CLOTH, 9, 6); if row < 4 and i < 2: m.ball(p + V(0.11, 0.1175, 0.035), Vector3.ONE * 0.017, GOLD, MB.METAL, 6, 4)
			for q in [[V(-0.36, 1.08, -0.50), V(-0.36, 2.30, -0.50)], [V(0.36, 1.08, -0.50), V(0.36, 2.30, -0.50)], [V(-0.36, 2.30, -0.50), V(0.36, 2.30, -0.50)]]: m.tube([q[0], q[1]], [0.026, 0.026], GOLD, MB.METAL, 7)
			var carpet := func(u: float, w: float) -> Vector3: var z := lerpf(0.52, 1.25, w); return V((u - 0.5) * 0.7, 0.475 if z < 0.572 else maxf(0.268, 0.475 - (z - 0.572) * 12) if z < 1.022 else maxf(0.02, 0.268 - (z - 1.022) * 12), z)
			m.sheet(carpet, 8, 44, func(u: float, _w: float) -> Color: return GOLD.darkened(0.15) if absf(u - 0.5) > 0.36 and absf(u - 0.5) < 0.48 else red, MB.CLOTH, Vector2(1, 1), V(0, 1, 0.5))
		"dock":
			  # along z out into the lake
			for i in 13: m.board(V(-0.75, 0.5 + m.r(-0.01, 0.01), 1.9 - i * 0.31), V(0.75, 0.5 + m.r(-0.01, 0.01), 1.9 - i * 0.31 + m.r(-0.03, 0.03)), 0.28, 0.06, Props.OLD)
			for z in [1.8, 0.4, -1.0, -1.9]: for x in [-0.7, 0.7]: m.tube([V(x, -1.2, z), V(x, 0.95, z)], [0.09, 0.08], Props.DARKW, MB.WOOD, 8, 0.06); m.tube([V(x, 0.62, z), V(x, 0.74, z)], [0.115, 0.115], Props.ROPE, MB.STRAW, 8)
			Props.barrel(m, V(0.35, 0.53, -1.3), 0.75)
		"wreck":
			  # a sunken boat, half of it above the water
			m.at = T(V(0, 0.15, 0), V(0.35, 0, 0.42)); var o := MB.new(1); 
			for sg in [-1.0, 1.0]:
				for row in 5:
					var q := []; var rr := []; var cut := 1.0 if sg < 0 else 0.55 + 0.08 * row
					for i in 10: var x := lerpf(-1.9, 1.9 * cut, i / 9.0); var w := sqrt(maxf(0, 1 - pow(absf(x) / 1.92, 2.4))); var t := row / 4.0; q.append(V(x, t * 0.55 + pow(absf(x) / 1.9, 3) * 0.35, sg * (0.22 + 0.45 * t) * w)); rr.append(Vector2(0.11, 0.035))
					m.tube(q, rr, Color("5b5144").darkened(0.08 * row), MB.WOOD, 6, 0.0, Vector3.UP)
			for i in 5: var x := -1.3 + i * 0.6; m.tube([V(x, 0.6, -0.6), V(x, 0.05, 0), V(x, 0.5, 0.55)], [0.05, 0.06, 0.04], Props.DARKW, MB.WOOD, 6)
			m.tube([V(-0.2, 0, 0), V(-0.3, 2.3, 0.1)], [0.09, 0.06], Props.OLD, MB.WOOD, 8, 0.05); m.at = Transform3D.IDENTITY; flag(l, V(-1.05, 2.05, -0.55), 0.9, 1.0, Color("8a806a"), 0.7)
		"ship":
			  # the black ferry
			for sg in [-1.0, 1.0]:
				for row in 6:
					var q := []; var rr := []
					for i in 13: var x := lerpf(-2.7, 2.7, i / 12.0); var w := sqrt(maxf(0, 1 - pow(absf(x) / 2.75, 3.0))); var t := row / 5.0; q.append(V(x, -0.1 + t * 0.85 + pow(absf(x) / 2.7, 3) * 0.7, sg * (0.4 + 0.6 * t) * w)); rr.append(Vector2(0.12, 0.05))
					m.tube(q, rr, Color("2e2a2b").lightened(0.03 * row), MB.WOOD, 6, 0.0, Vector3.UP)
			for i in 17: var x := -2.2 + i * 0.27; var w := sqrt(maxf(0, 1 - pow(absf(x) / 2.75, 3.0))) * 0.85; m.board(V(x, 0.4, -w), V(x, 0.4, w), 0.26, 0.05, Color("4a4038"))
			m.tube([V(0, 0.3, 0), V(0, 4.0, 0)], [0.11, 0.07], Color("3a332d"), MB.WOOD, 9); m.tube([V(-1.3, 3.4, 0.08), V(1.3, 3.5, 0.08)], [0.06, 0.05], Color("3a332d"), MB.WOOD, 7); flag(l, V(-1.2, 3.38, 0.12), 2.4, 1.9, Color("33303a"), 0.4); m.box(T(V(2.4, 1.75, 0)), V(0.2, 0.3, 0.2), Props.glow(Color("6fd8c4"), 0.8)); m.tube([V(2.4, 1.0, 0), V(2.4, 1.65, 0)], [0.04, 0.03], Props.IRON, MB.METAL, 6)
		_: push_error("no such thing: " + kind)
	return [m, l]
static func _candle(m: MB, p: Vector3, tall: float) -> void: Relics.candle(m, p, tall)

static func bridge(s: int, long: float, wide: float, col: Color) -> MB:   # of stone, along +z from 0 to long
	var m := MB.new(s); var n := int(long / 0.42)
	for i in n:
		var t := (i + 0.5) / n; var y := Land.deck_at(t); var up := (Land.deck_at(t + 0.02) - Land.deck_at(t - 0.02)) / (0.04 * long)
		for j in 3: m.box(T(V((j - 1) * wide * 0.67, y - 0.14, t * long), V(-atan(up), 0, 0)), V(wide * 0.66, 0.28, long / n * 1.01), col.lerp(col.darkened(0.35), m.r(0, 0.8)), MB.STONE, 0.03)
		for sg in [-1.0, 1.0]: m.box(T(V(sg * (wide + 0.08), y + 0.14, t * long), V(-atan(up), 0, 0)), V(0.28, 0.5 if i % 4 else 0.85, long / n * 1.01), col.lerp(col.darkened(0.3), m.r(0, 0.8)), MB.STONE, 0.04)
	for i in 9: var t := (i + 0.5) / 9; m.box(T(V(0, Land.deck_at(t) - 0.62 - 0.5 * absf(cos(PI * t)), t * long)), V(wide * 1.9, 0.8, long / 9 * 1.02), col.darkened(0.35), MB.STONE, 0.04)
	return m
static func flower(s: int) -> MB:
	var m := MB.new(s); var cols := [Color("d9d3e8"), Color("8f9fd6"), Color("e3c46a"), Color("d98fa6")]
	for i in 5: var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)) * m.r(0.02, 0.16); var h := m.r(0.2, 0.38); m.blade(d, h, d * 0.3, 0.008, Color("3d5a30"), Color("6f9145"), 2, 1.0); var top := d * 1.3 + V(0, h * 0.97, 0); for j in 6: var b := TAU * j / 6; m.leaf(top, V(cos(b), 0.35, sin(b)) * 0.055, V(-sin(b), 0, cos(b)) * 0.02, cols[s % 4], 1.0, Vector3.UP)
	return m
static func rubble(s: int, col := Color("8a857c")) -> MB:
	var m := MB.new(s)
	for i in 4: m.stone(V(m.r(-0.18, 0.18), 0.02, m.r(-0.18, 0.18)), Vector3.ONE * m.r(0.04, 0.10), col, 6)
	return m
