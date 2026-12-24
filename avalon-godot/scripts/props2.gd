class_name Props2
extends RefCounted
## The things of the other lands: village, forest, mine, abbey, ferry, castle, icefield, volcano, Avalon. Same sculptor, same scale as Props.

const COAL := Color("2b2724"); const CHAR := Color("3d342d"); const PLASTER := Color("b3a284"); const MARBLE := Color("cfcdc2"); const BONE := Color("cdc2a4"); const COPPER := Color("a8592f"); const VERDI := Color("4f8a78"); const ICE := Color("a9d3e6"); const BASALT := Color("3a393d"); const OBSID := Color("1d1a24"); const GOLD := Color("c79a3e"); const SAND := Color("a08f72")
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

# ---------------------------------------------------------------- helpers
## Courses of blocks from a to b. ragged: how far the top is broken down; holes: openings, as (along, up, width, height).
static func wall(m: MB, a: Vector3, b: Vector3, tall: float, thick: float, col: Color, ragged := 0.0, holes := []) -> void: Mason.wall(m, a, b, tall, thick, col, ragged, holes)
## Shingles on two slopes, the ridge along x. gone: the share that has fallen off.
static func roof(m: MB, W: float, D: float, y0: float, rise: float, col: Color, gone := 0.0) -> void: Mason.roof(m, W, D, y0, rise, col, gone)
static func bone(m: MB, a: Vector3, b: Vector3, w: float) -> void: var mid := (a + b) / 2; m.tube([a, a.lerp(b, 0.12), mid, a.lerp(b, 0.88), b], [w * 1.5, w, w * 0.75, w, w * 1.5], BONE, MB.SKIN, 7, 0.06)
static func skull(m: MB, p: Vector3, s: float, turn: float) -> void:
	var q := T(p, V(0, turn, 0)); m.ball(q * V(0, 0.1 * s, 0), V(0.1, 0.1, 0.12) * s, BONE, MB.STONE, 9, 6); m.box(q * T(V(0, 0.02 * s, 0.08 * s)), V(0.11, 0.06, 0.08) * s, BONE, MB.STONE, 0.01)
	for sg in [-1.0, 1.0]: m.ball(q * V(sg * 0.04 * s, 0.095 * s, 0.105 * s), V(0.027, 0.03, 0.02) * s, COAL, MB.STONE, 6, 4)
static func spike(m: MB, p: Vector3, top: Vector3, w: float, col: Color, sides := 6, stuff := MB.STONE) -> void:   # a crystal: straight sides, then a point
	var d := top - p; m.tube([p - d * 0.05, p + d * 0.02, p + d * 0.72, top], [w * 0.8, w, w * 0.8, 0.012], col, stuff, sides, 0.10, V(1, 0, 0), false)
static func house(s: int, burnt: bool) -> MB: return Mason.house(s, burnt)   # its door to +z
static func round_tower(m: MB, R: float, tall: float, col: Color, ragged := 0.0, taper := 0.0) -> void: Mason.tower(m, R, tall, col, ragged, taper)   # rings of blocks
static func cone(m: MB, R: float, y: float, tall: float, col: Color) -> void: Mason.cone(m, R, y, tall, col)
static func figure(m: MB, y: float, k: float, col: Color, wings := false, sword := false) -> void:   # a robed person of stone
	m.tube([V(0, y, 0), V(0, y + 0.1 * k, 0), V(0, y + 0.55 * k, 0.02), V(0, y + 0.85 * k, 0), V(0, y + 1.12 * k, 0), V(0, y + 1.2 * k, 0)], [Vector2(0.27, 0.25) * k, Vector2(0.28, 0.25) * k, Vector2(0.19, 0.17) * k, Vector2(0.2, 0.14) * k, Vector2(0.17, 0.11) * k, 0.05 * k], col, MB.STONE, 12, 0.05); m.ball(V(0, y + 1.33 * k, 0.02), V(0.105, 0.135, 0.12) * k, col, MB.STONE, 10, 7)
	for sg in [-1.0, 1.0]:
		m.tube([V(sg * 0.2, y + 1.08 * k, 0), V(sg * 0.24, y + 0.85 * k, 0.08), V(sg * 0.06, y + 0.8 * k, 0.22)], [0.07 * k, 0.06 * k, 0.045 * k], col, MB.STONE, 8, 0.04)
		if wings: for i in 6: var a := 0.5 + i * 0.27; m.board(V(sg * 0.08, y + 1.0 * k, -0.12), V(sg * (0.1 + sin(a) * 0.75), y + 1.0 * k + cos(a) * 0.75, -0.25), 0.15 * k, 0.05, col, V(0, 0, 1), MB.STONE)
	if sword: m.board(V(0, y + 0.05, 0.27), V(0, y + 0.95 * k, 0.25), 0.07, 0.03, col.lightened(0.1), V(0, 0, 1), MB.STONE); m.box(T(V(0, y + 0.8 * k, 0.25)), V(0.3, 0.05, 0.06), col, MB.STONE)
static func plinth(m: MB, w: float, tall: float, col: Color) -> void: m.box(T(V(0, 0.1, 0)), V(w * 1.25, 0.34, w * 1.25), col.darkened(0.15), MB.STONE, 0.04); m.box(T(V(0, 0.27 + tall / 2, 0)), V(w, tall, w), col, MB.STONE, 0.04); m.box(T(V(0, 0.3 + tall, 0)), V(w * 1.15, 0.12, w * 1.15), col.darkened(0.08), MB.STONE, 0.03)
static func flag(l: MB, p: Vector3, wide: float, tall: float, col: Color, torn := 0.3) -> void:   # hangs from p to the right; its loose end moves in the wind
	var ph := l.r(0, 6); var trim := col.lightened(0.35)
	l.sheet(func(u: float, w: float): var low := 1.0 - torn * (0.5 + 0.5 * sin(u * 23.0 + ph)) * (0.4 + 0.6 * u); return p + V(u * wide, -w * tall * low, 0.05 * sin(u * 7 + w * 3 + ph) * u), 14, 10, func(u: float, w: float): var c := trim if w < 0.08 or absf(u - 0.5) < 0.09 and absf(w - 0.45) < 0.22 or absf(w - 0.4) < 0.05 and absf(u - 0.5) < 0.25 else col; c.a = clampf(u * 0.75 + w * 0.25, 0, 1); return c, MB.CLOTH, Vector2(1, 1), V(0, 0.3, 1))

# ---------------------------------------------------------------- trees
static func grown(kind: String, s: int) -> Array:
	var bark := Props.BARKC; var pal := Props.PAL; var out := []
	match kind:
		"oak":
			Props.PAL = [Color("26361c"), Color("6f8f3c"), Color("8a8f38"), Color("4a7038")]; Props.BARKC = Color("66543f"); out = Props.tree("crown", s)
		"hollow_oak":
			Props.PAL = [Color("2a3a1e"), Color("74863a"), Color("9a7f34"), Color("50703a")]; Props.BARKC = Color("5f4c3a"); out = Props.tree("crown", s); var m: MB = out[0]
			m.tube([V(0, -0.2, 0), V(0, 0.5, 0), V(0.03, 1.4, 0), V(0.05, 2.2, 0)], [0.95, 0.62, 0.46, 0.16], Props.BARKC, MB.BARK, 15, 0.09); m.ball(V(0, 0.62, 0.50), V(0.26, 0.46, 0.16), Color("120e0b"), MB.LEATHER, 12, 8)
			for i in 9: var a := TAU * i / 9; m.tube([V(cos(a) * 0.27, 0.62 + sin(a) * 0.46, 0.56), V(cos(a + 0.7) * 0.27, 0.62 + sin(a + 0.7) * 0.46, 0.56)], [0.075, 0.075], Props.BARKC.lightened(0.08), MB.BARK, 6, 0.1)
		"apple_tree", "silver_tree":
			var silver := kind == "silver_tree"; Props.PAL = [Color("8fa3a0"), Color("dfe8e2"), Color("c9d9e6"), Color("b8c9b4")] if silver else [Color("3a3c22"), Color("7d7c3c"), Color("8a5a2c"), Color("5d6a34")]; Props.BARKC = Color("a9a59b") if silver else Color("574638"); out = Props.tree("crown", s); var l: MB = out[1]
			var leafy := l.v.size()
			for i in 34: var q: Vector3 = l.v[l.rng.randi() % leafy] - V(0, 0.06, 0); l.ball(q, Vector3.ONE * 0.085, Color(l.shade(GOLD.lightened(0.15) if silver else Color("a8322a")), 0.3), MB.SKIN, 7, 5)
		"pine", "yew":
			var yew := kind == "yew"; var m := MB.new(s); var l := MB.new(s + 7); var tall := 3.3 if yew else m.r(4.3, 5.2); m.tube([V(0, -0.25, 0), V(0, 0.3, 0), V(m.r(-0.06, 0.06), tall * 0.6, 0), V(0, tall * 0.97, 0)], [0.34, 0.2, 0.12, 0.03], Color("54402f"), MB.BARK, 10, 0.09)
			var tiers := 13 if yew else 11
			for j in tiers:
				var t := float(j) / tiers; var y := lerpf(0.45 if yew else 0.85, tall, t); var R := (0.72 * sin(PI * (0.25 + 0.75 * t)) + 0.08 if yew else 1.5 * pow(1 - t, 0.85) + 0.10) * l.r(0.9, 1.1); var n := int(44 * R) + 12
				for i in n:
					var a := TAU * i / n + l.r(-0.15, 0.15); var d := V(cos(a), 0, sin(a)); var k := l.r(0.45, 1.0); var p := V(0, y + (1 - k) * 0.22, 0) + d * R * k * 0.72; var L := l.r(0.26, 0.42) * (0.7 + 0.5 * R); var col := (Color("16261b").lerp(Color("35553a"), k * 0.8 + t * 0.2) if yew else Color("1f3626").lerp(Color("4f7549"), k * 0.75 + t * 0.25))
					l.leaf(p, d * L + V(0, L * (0.45 if yew else -0.42), 0), d.cross(Vector3.UP) * L * 0.27, l.shade(col, 0.14), 0.25 + 0.4 * k, (d * 0.7 + V(0, 0.8, 0)).normalized())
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
			round_tower(m, 1.25, 3.7, Color("8b8272"), 0.0, 0.35); cone(m, 1.15, 3.7, 1.25, Color("57463a")); Mason.door(m, 0, 0, 1.43, 0.72, 1.45, Color("5d432d"), Color("9a917f")); Mason.glass(m, 0, 2.15, 1.24, 0.34, 0.55, COAL, Color("9a917f"), 0.0); m.tube([V(0, 3.75, 0.8), V(0, 3.75, 1.7)], [0.12, 0.09], Props.DARKW, MB.WOOD, 9)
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
		"grave":
			var k := m.r(0.9, 1.1)
			if s: m.box(T(V(0, 0.45 * k, 0), V(-0.06, 0, 0.07)), V(0.16, 1.2 * k, 0.13), Props.GREY, MB.STONE, 0.02); m.box(T(V(-0.01, 0.75 * k, 0), V(-0.06, 0, 0.07)), V(0.62, 0.16, 0.12), Props.GREY, MB.STONE, 0.02)
			else: m.box(T(V(0, 0.33, 0), V(-0.08, 0, -0.05)), V(0.58, 0.8, 0.14), Props.GREY, MB.STONE, 0.03); m.tube([V(0.03, 0.72, -0.1), V(0.03, 0.72, 0.04)], [0.28, 0.28], Props.GREY, MB.STONE, 14); m.box(T(V(0.01, 0.5, 0.05), V(-0.08, 0, -0.05)), V(0.3, 0.04, 0.02), Props.DARKS, MB.STONE); m.box(T(V(0.01, 0.55, 0.05), V(-0.08, 0, -0.05)), V(0.04, 0.24, 0.02), Props.DARKS, MB.STONE)
			m.stone(V(0, -0.02, 0.62), V(0.36, 0.16, 0.6), Color("5a4c3c"), 6); m.stone(V(0.4, 0.03, 0.2), V(0.12, 0.09, 0.1), Props.GREY)
		"chest":
			m.box(T(V(0, 0.24, 0)), V(0.86, 0.46, 0.52), Color("7a4f2c"), MB.WOOD, 0.02); m.tube([V(-0.43, 0.47, 0), V(0.43, 0.47, 0)], [Vector2(0.26, 0.26), Vector2(0.26, 0.26)], Color("845733"), MB.WOOD, 14)
			for x in [-0.36, 0.0, 0.36]: m.box(T(V(x, 0.24, 0)), V(0.07, 0.49, 0.55), GOLD, MB.METAL, 0.01); m.tube([V(x - 0.035, 0.47, 0), V(x + 0.035, 0.47, 0)], [0.275, 0.275], GOLD, MB.METAL, 14)
			m.box(T(V(0, 0.42, 0.29)), V(0.14, 0.18, 0.05), GOLD.lightened(0.2), MB.METAL)
		"banner":
			m.tube([V(0, -0.2, 0), V(0.03, 1.6, 0), V(0, 3.0, 0)], [0.055, 0.045, 0.035], Props.OLD, MB.WOOD, 8, 0.04); m.tube([V(-0.05, 2.8, 0), V(0.95, 2.86, 0)], [0.03, 0.025], Props.OLD, MB.WOOD, 6); m.tube([V(0, 3.0, 0), V(0, 3.05, 0), V(0, 3.3, 0)], [0.03, 0.06, 0.008], Props.IRON, MB.METAL, 6); flag(l, V(0.05, 2.78, 0.02), 0.85, 1.45, [Color("7d2a28"), Color("2f4360")][s], 0.35)
			for i in 3: m.stone(V(m.r(-0.2, 0.2), 0.03, m.r(-0.2, 0.2)), Vector3.ONE * 0.14, Props.GREY)
		"standing_stone":
			m.stone(V(0, 0.95 - s * 0.15, 0), V(0.46, 1.5 - s * 0.25, 0.32), Color("85847c"), 9); m.stone(V(0.45, 0.06, 0.2), V(0.22, 0.17, 0.2), Props.GREY)
			for i in 3: m.box(T(V(0, 0.85 + i * 0.3, 0.30), V(-0.12, 0, m.r(-0.5, 0.5))), V(0.19, 0.03, 0.05), Props.glow(Color("7fd6c0"), 0.35), MB.STONE, 0.004)
		"mushrooms":
			for i in 7:
				var a := i * 2.4; var p := V(cos(a), 0, sin(a)) * (0.13 * i * 0.72); var k: float = [1.0, 0.7, 0.55, 0.8, 0.4, 0.5, 0.35][i]; var red: bool = (i + s) % 3 != 0; var cap := Color("a63a2a") if red else Color("5fa7a0")
				m.tube([p + V(0, -0.05, 0), p + V(0.02, 0.3, 0) * k, p + V(0, 0.6, 0) * k], [0.10 * k, 0.07 * k, 0.08 * k], Color("d3c6a8"), MB.SKIN, 8); m.tube([p + V(0, 0.52, 0) * k, p + V(0, 0.56, 0) * k, p + V(0, 0.68, 0) * k, p + V(0, 0.8, 0) * k, p + V(0, 0.86, 0) * k], [0.12 * k, 0.36 * k, 0.33 * k, 0.18 * k, 0.03 * k], cap if red else Props.glow(cap, 0.22), MB.SKIN, 13)
				if red: for j in 6: var b := j * 1.9; m.ball(p + V(cos(b) * 0.26, 0.70, sin(b) * 0.26) * k, V(0.05, 0.03, 0.05) * k, Color("e6dcc2"), MB.SKIN, 6, 4)
		"altar":
			m.box(T(V(0, 0.12, 0)), V(2.0, 0.3, 1.2), Props.DARKS, MB.STONE, 0.05)
			for x in [-0.6, 0.6]: m.box(T(V(x, 0.55, 0)), V(0.35, 0.6, 0.7), Props.GREY, MB.STONE, 0.04)
			m.box(T(V(0, 0.95, 0)), V(1.75, 0.2, 0.95), Color("8d8b84"), MB.STONE, 0.04); _candle(m, V(-0.65, 1.05, 0.1), 0.24); _candle(m, V(0.7, 1.05, -0.1), 0.18); _candle(m, V(0.5, 1.05, 0.2), 0.12); m.tube([V(0, 1.06, 0), V(0, 1.1, 0), V(0, 1.18, 0)], [0.10, 0.17, 0.22], GOLD, MB.METAL, 12)
		"skull_pile":
			for i in 11: var a := i * 2.4; var k := sqrt(i) * 0.14; skull(m, V(cos(a) * k, 0.02 + maxf(0, 0.24 - k * 0.55), sin(a) * k), m.r(0.9, 1.25), m.r(-1.2, 1.2))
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
			plinth(m, 0.75, 0.55, Props.GREY); figure(m, 0.9, 1.15, Color("a3a39b"), s == 0, s == 1)
		"swan":
			plinth(m, 0.95, 0.4, MARBLE); m.ball(V(0, 1.0, 0), V(0.32, 0.28, 0.52), MARBLE, MB.STONE, 13, 8); m.tube([V(0, 1.05, 0.38), V(0, 1.4, 0.58), V(0, 1.75, 0.48), V(0, 1.9, 0.3), V(0, 1.86, 0.42), V(0, 1.72, 0.66)], [0.14, 0.09, 0.075, 0.085, 0.085, 0.02], MARBLE, MB.STONE, 10)
			for sg in [-1.0, 1.0]: for i in 6: m.board(V(sg * 0.25, 1.05, 0.2 - i * 0.07), V(sg * (0.38 + i * 0.05), 1.3 + i * 0.09, -0.45 - i * 0.06), 0.17, 0.05, MARBLE, V(sg, 0, 0), MB.STONE)
		"candles":
			for i in 9: var a := i * 2.4; var k := sqrt(i) * 0.17; _candle(m, V(cos(a) * k, 0, sin(a) * k), [0.6, 0.42, 0.5, 0.3, 0.36, 0.22, 0.3, 0.18, 0.24][i])
		"chapel":
			var W := 3.0; var D := 2.6; var st := Color("8c8a84"); wall(m, V(-W / 2, 0, D / 2), V(W / 2, 0, D / 2), 2.3, 0.32, st, 0.0, [[W / 2, -1, 0.95, 2.9], [0.45, 0.8, 0.4, 1.1], [W - 0.45, 0.8, 0.4, 1.1]]); wall(m, V(-W / 2, 0, -D / 2), V(W / 2, 0, -D / 2), 2.3, 0.32, st)
			for x in [-W / 2, W / 2]:
				wall(m, V(x, 0, -D / 2), V(x, 0, D / 2), 2.3, 0.32, st.darkened(0.06), 0.0, [[0.8, 0.8, 0.4, 1.1], [1.8, 0.8, 0.4, 1.1]])
				for z in [-D / 2, D / 2]:
					Mason.pier(m, x * 1.06, z * 1.05, -0.1, 1.55, 0.44, 0.44, st); Mason.pier(m, x * 1.04, z * 1.03, 1.55, 2.10, 0.36, 0.36, st); Mason.hewn(m, T(V(x * 1.06, 1.57, z * 1.05)), V(0.50, 0.09, 0.50), st.lightened(0.1))
			Mason.door(m, 0, 0, D / 2 + 0.06, 0.90, 1.84, Color("5b3f2a"), st.lightened(0.12))
			var lit: Color = [Color("ffc873"), Color("7fb0e8")][s % 2]
			for x in [-1.05, 1.05]: Mason.glass(m, x, 0.80, D / 2 - 0.06, 0.40, 1.10, lit, st, 0.5, false)
			for sg in [-1.0, 1.0]:
				m.at = T(Vector3.ZERO, V(0, sg * PI / 2, 0))
				for x in [-0.5, 0.5]: Mason.glass(m, x, 0.80, W / 2 - 0.06, 0.40, 1.10, lit, st, 0.4, false)
			m.at = Transform3D.IDENTITY; Mason.gable(m, W, D / 2, 2.3, 1.80, 0.30, st); Mason.gable(m, W, -D / 2, 2.3, 1.80, 0.30, st); Mason.glass(m, 0, 2.62, D / 2 + 0.16, 0.42, 0.62, lit, st.lightened(0.1), 0.5)
			m.at = T(Vector3.ZERO, V(0, PI / 2, 0)); roof(m, D, W, 2.3, 1.9, Color("4d5560")); m.at = Transform3D.IDENTITY; Mason.hewn(m, T(V(0, 4.28, D / 2 + 0.05)), V(0.26, 0.22, 0.34), st); m.box(T(V(0, 4.72, D / 2 + 0.05)), V(0.075, 0.72, 0.075), GOLD, MB.METAL); m.box(T(V(0, 4.80, D / 2 + 0.05)), V(0.44, 0.075, 0.075), GOLD, MB.METAL); for q in [V(-0.23, 4.80, 0), V(0.23, 4.80, 0), V(0, 5.09, 0)]: m.ball(q + V(0, 0, D / 2 + 0.05), Vector3.ONE * 0.058, GOLD, MB.METAL, 8, 5)
		"bell_tower":
			var st := Color("85837d")
			for x in [-0.85, 0.85]: for z in [-0.85, 0.85]: wall(m, V(x - 0.25, 0, z), V(x + 0.25, 0, z), 3.4, 0.5, st)
			wall(m, V(-0.85, 0, 0.85), V(0.85, 0, 0.85), 2.1, 0.34, st, 0.0, [[0.85, -1, 0.75, 2.7]]); wall(m, V(-0.85, 0, -0.85), V(0.85, 0, -0.85), 2.1, 0.34, st)
			for x in [-0.85, 0.85]: wall(m, V(x, 0, -0.85), V(x, 0, 0.85), 2.1, 0.34, st)
			for k in 16: var u := (k % 4 - 1.5) * 0.59; m.at = T(Vector3.ZERO, V(0, PI / 2 * (k / 4), 0)); Mason.hewn(m, T(V(u, 3.5, 1.02)), V(0.575, 0.20, 0.36), Mason.tone(m, st).lightened(0.06), 0.03)
			m.at = Transform3D.IDENTITY; m.box(T(V(0, 3.5, 0)), V(1.8, 0.16, 1.8), st, MB.STONE); cone(m, 1.55, 3.6, 1.5, Color("4d5560")); m.board(V(-0.9, 3.2, 0), V(0.9, 3.2, 0), 0.14, 0.14, Props.DARKW)
			m.tube([V(0, 3.15, 0), V(0, 3.08, 0), V(0, 2.8, 0), V(0, 2.5, 0), V(0, 2.42, 0)], [0.06, 0.2, 0.26, 0.36, 0.44], GOLD.darkened(0.15), MB.METAL, 16); m.ball(V(0, 2.4, 0), Vector3.ONE * 0.08, Props.IRON, MB.METAL, 7, 5); m.box(T(V(0, 1.0, 0.2)), V(1.0, 2.0, 0.2), COAL, MB.LEATHER)
		"abbey_wall":
			wall(m, V(-1.7, 0, 0), V(1.7, 0, 0), 3.0, 0.42, Color("8c8a84"), 1.7 if s else 1.1, [[1.7, 0.75, 1.0, 2.0]])
			for i in 5: m.stone(V(m.r(-1.6, 1.6), 0.08, m.r(0.35, 0.7)), Vector3.ONE * m.r(0.15, 0.28), Props.GREY)
			for x in [-0.26, 0.26]: m.tube([V(x, 0.70, 0), V(x, 0.78, 0), V(x, 0.80, 0), V(x, [1.9, 1.25][s % 2] if x > 0 else 1.62, 0)], [0.085, 0.085, 0.05, 0.048], Color("a3a39b"), Mason.HEWN, 9)      # what is left of the tracery
		"castle_wall":
			wall(m, V(-1.7, 0, 0), V(1.7, 0, 0), 2.5, 0.8, Color("8b8375"), 1.3 * s)
			if s == 0: for i in 4: for k in 2: Mason.hewn(m, T(V(-1.35 + i * 0.9, 2.60 + 0.24 * k, 0)), V(0.54, 0.235, 0.80), Mason.tone(m, Color("8b8375")), 0.03); if k: Mason.hewn(m, T(V(-1.35 + i * 0.9, 2.99, 0)), V(0.62, 0.09, 0.90), Color("9a9284"), 0.03)
			for i in 6: m.stone(V(m.r(-1.6, 1.6), 0.1, m.r(0.5, 0.95)), Vector3.ONE * m.r(0.16, 0.34), Color("7d766a"))
		"tower":
			round_tower(m, 1.35, 4.6, Color("8b8375"), 2.0 if s else 0.5); Mason.door(m, 0, 0, 1.60, 0.78, 1.55, Color("5d432d"), Color("9a9284")); Mason.glass(m, 0, 2.12, 1.53, 0.17, 0.72, COAL, Color("9a9284"), 0.0)
			for i in 7: m.stone(V(m.r(0.85, 1.7) * (1 if i % 2 else -1), 0.1, m.r(1.3, 1.8)), Vector3.ONE * m.r(0.15, 0.32), Color("7d766a"))
		"white_tower":
			round_tower(m, 1.1, 5.2, MARBLE, 0.0, 0.2); cone(m, 1.25, 5.2, 1.9, Color("5f86a0")); Mason.door(m, 0, 0, 1.34, 0.66, 1.48, Color("5f86a0").darkened(0.3), MARBLE)
			for y in [2.02, 3.62]: Mason.glass(m, 0, y, 1.27 - y * 0.038, 0.30, 0.68, Color("ffe2a0"), MARBLE, 0.5)
		"lighthouse":
			round_tower(m, 1.15, 5.0, Color("8f8c84"), 0.0, 0.45); m.tube([V(0, 5.0, 0), V(0, 5.18, 0)], [1.15, 1.15], Props.DARKS, MB.STONE, 18); m.tube([V(0, 5.18, 0), V(0, 5.8, 0)], [0.42, 0.42], Props.glow(Color("ffd27a"), 1.0), MB.LEATHER, 12)
			for i in 6: var a := TAU * i / 6; m.board(V(cos(a) * 0.75, 5.15, sin(a) * 0.75), V(cos(a) * 0.75, 5.9, sin(a) * 0.75), 0.07, 0.07, Props.IRON, V(cos(a), 0, sin(a)), MB.METAL)
			cone(m, 1.05, 5.85, 0.8, Color("6e2f28")); Mason.door(m, 0, 0, 1.39, 0.66, 1.48, Color("5d432d"), Color("a3a095"))
			for y in [2.25, 3.55]: Mason.glass(m, 0, y, 1.33 - y * 0.09, 0.22, 0.46, COAL, Color("a3a095"), 0.0)
		"column":
			var c := MARBLE if s == 0 else MARBLE.darkened(0.1); m.box(T(V(0, 0.1, 0)), V(0.95, 0.36, 0.95), c.darkened(0.1), MB.STONE, 0.04); var y := 0.28
			for i in [5, 3][s]: m.tube([V(0, y, 0), V(0, y + 0.03, 0), V(0, y + 0.52, 0), V(0, y + 0.55, 0)], [0.31, 0.33, 0.32, 0.30], c, MB.STONE, 14, 0.03); y += 0.55
			if s == 0: m.box(T(V(0, y + 0.1, 0)), V(0.85, 0.22, 0.85), c, MB.STONE, 0.04)
			else: m.tube([V(0.6, 0.26, 0.45), V(1.25, 0.26, 0.2)], [0.29, 0.29], c, MB.STONE, 14, 0.04)
		"crypt":
			var st := Color("77757a"); wall(m, V(-1.1, 0, 1.0), V(1.1, 0, 1.0), 1.7, 0.34, st, 0.0, [[1.1, -1, 0.85, 2.4]]); wall(m, V(-1.1, 0, -1.0), V(1.1, 0, -1.0), 1.7, 0.34, st)
			for x in [-1.1, 1.1]: wall(m, V(x, 0, -1.0), V(x, 0, 1.0), 1.7, 0.34, st); m.tube([V(x * 0.8, 0, 1.3), V(x * 0.8, 1.65, 1.3)], [0.16, 0.14], MARBLE.darkened(0.2), MB.STONE, 11)
			m.box(T(V(0, 0.8, 0.85)), V(0.9, 1.6, 0.05), COAL, MB.LEATHER)
			for i in 5: m.tube([V(-0.32 + i * 0.16, 0, 1.02), V(-0.32 + i * 0.16, 1.45, 1.02)], [0.018, 0.018], Props.IRON, MB.METAL, 5)
			for i in 6: for k in 4: Mason.hewn(m, T(V(0, 1.75 + i * 0.14, 0.1 + (k - 1.5) * 0.675)), V(2.7 * (1 - i / 7.0) + m.r(-0.03, 0.03), 0.14, 0.66), Mason.tone(m, st).darkened(0.06 * (i % 2)), 0.03)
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
				var a := i * 2.4; var p := V(cos(a), 0, sin(a)) * 0.24 * i * 0.8; var tilt := V(m.r(-0.3, 0.3), 0, m.r(-0.3, 0.3)); var q := T(p, tilt)
				if i % 2 == 0: m.board(q * V(0, -0.1, 0), q * V(0, 0.75, 0), 0.075, 0.02, Color("8d949b"), V(0, 0, 1), MB.METAL); m.board(q * V(-0.15, 0.76, 0), q * V(0.15, 0.76, 0), 0.05, 0.05, Props.IRON, Vector3.UP, MB.METAL); m.tube([q * V(0, 0.76, 0), q * V(0, 1.0, 0)], [0.024, 0.024], Color("5a3a26"), MB.LEATHER, 6); m.ball(q * V(0, 1.02, 0), Vector3.ONE * 0.04, GOLD, MB.METAL, 6, 4)
				else: m.tube([q * V(0, -0.1, 0), q * V(0, 1.2, 0)], [0.024, 0.022], Props.OLD, MB.WOOD, 6)
			m.tube([V(0.25, 0.2, 0.42), V(0.27, 0.23, 0.48)], [0.34, 0.31], [Color("6e3a35"), Color("3f5068")][s], MB.WOOD, 16, 0.05); m.ball(V(0.27, 0.24, 0.5), Vector3.ONE * 0.08, Props.IRON, MB.METAL, 8, 5); m.ball(V(-0.42, 0.1, 0.3), V(0.14, 0.16, 0.16), Color("7e848a"), MB.METAL, 10, 6)
		"horse_bones":
			var sp := []
			for i in 9: sp.append(V(-0.85 + i * 0.2, 0.5 + 0.07 * sin(i * 0.6), 0));
			m.tube(sp, sp.map(func(_q): return 0.05), BONE, MB.SKIN, 7, 0.12)
			for i in 7:
				var x := -0.55 + i * 0.17
				for sg in [-1.0, 1.0]:
					m.tube([V(x, 0.52, 0), V(x + 0.03, 0.42, sg * 0.28), V(x + 0.05, 0.12, sg * 0.32), V(x + 0.03, 0.0, sg * 0.22)], [0.03, 0.028, 0.022, 0.012], BONE, MB.SKIN, 5)
			m.tube([V(0.75, 0.55, 0), V(1.0, 0.62, 0.05), V(1.2, 0.45, 0.1)], [0.055, 0.045, 0.045], BONE, MB.SKIN, 6, 0.1); m.tube([V(1.12, 0.52, 0.08), V(1.25, 0.4, 0.12), V(1.6, 0.12, 0.2)], [0.1, 0.12, 0.05], BONE, MB.SKIN, 9)
			for q in [[-0.7, 0.3], [-0.65, -0.35], [0.6, 0.35], [0.7, -0.3]]: bone(m, V(q[0], 0.35, q[1] * 0.5), V(q[0] + 0.25, 0.04, q[1] * 1.6), 0.035)
		"ice_spikes":
			for i in 9: var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.085 * i; spike(m, d * k, d * (k + 0.12 * i) + V(0, [2.2, 1.7, 1.3, 1.5, 1.0, 0.8, 0.9, 0.6, 0.5][i], 0), 0.24 - i * 0.014, Props.glow(ICE.lerp(Color("5f9cc0"), 0.12 * i), 0.10), 5, MB.LEATHER)
		"obsidian":
			for i in 9: var a := i * 2.4 + s; var d := V(cos(a), 0, sin(a)); var k := 0.095 * i; spike(m, d * k, d * (k + 0.16 * i) + V(0, [1.9, 1.5, 1.1, 1.35, 0.85, 0.7, 0.8, 0.5, 0.45][i], 0), 0.27 - i * 0.015, OBSID.lerp(Color("453a55"), 0.09 * i), 5, MB.LEATHER)
			m.ball(V(0, 0.06, 0), V(0.5, 0.05, 0.5), Props.glow(Color("ff5a1c"), 0.6), MB.STONE, 10, 4)
		"cairn":
			var y := 0.0
			for i in 7: var k := 1.0 - i * 0.12; m.stone(V(m.r(-0.05, 0.05), y + 0.11, m.r(-0.05, 0.05)), V(0.55 * k, 0.17, 0.48 * k), Props.GREY, 7); y += 0.2
			m.board(V(0, y - 0.1, 0), V(0.05, y + 0.7, 0), 0.05, 0.05, Props.OLD, V(0, 0, 1)); flag(l, V(0.05, y + 0.68, 0), 0.5, 0.35, Color("7d2a28"), 0.5)
		"basalt":
			for i in 13: var a := i * 2.4; var k := sqrt(i) * 0.36; var hh := maxf(0.3, (2.3 - k * 1.2) * m.r(0.75, 1.1)); m.tube([V(cos(a) * k, -0.2, sin(a) * k), V(cos(a) * k, hh - 0.03, sin(a) * k), V(cos(a) * k, hh, sin(a) * k)], [0.31, 0.31, 0.27], BASALT.lerp(Color("565258"), m.r(0, 0.6)), MB.STONE, 6, 0.0, V(1, 0, 0))
		"dragon_bones":
			for i in 6:
				var x := -1.6 + i * 0.55; var k: float = [0.7, 0.95, 1.1, 1.05, 0.85, 0.6][i]
				for sg in [-1.0, 1.0]:
					m.tube([V(x, 0.05, sg * 0.75 * k), V(x - 0.08, 0.95 * k, sg * 0.85 * k), V(x - 0.12, 1.65 * k, sg * 0.45 * k), V(x - 0.14, 1.85 * k, sg * 0.08)], [0.09, 0.085, 0.06, 0.02], BONE, MB.SKIN, 7, 0.05)
			for i in 12: var x := -1.9 + i * 0.32; m.stone(V(x, 0.10, m.r(-0.06, 0.06)), V(0.17, 0.15, 0.15), BONE, 6)
			m.tube([V(1.75, 0.35, 0), V(2.05, 0.42, 0), V(2.55, 0.26, 0), V(2.85, 0.14, 0)], [Vector2(0.24, 0.22), Vector2(0.34, 0.27), Vector2(0.2, 0.17), Vector2(0.1, 0.08)], BONE, MB.SKIN, 11, 0.04, V(0, 0, 1))
			for sg in [-1.0, 1.0]: m.tube([V(1.9, 0.55, sg * 0.18), V(1.65, 0.95, sg * 0.35), V(1.3, 1.15, sg * 0.42)], [0.075, 0.05, 0.01], BONE.darkened(0.2), MB.SKIN, 7); m.ball(V(2.2, 0.5, sg * 0.2), V(0.09, 0.08, 0.07), COAL, MB.LEATHER, 7, 5)
			for i in 8: var sd := 1.0 if i % 2 else -1.0; var tx := 2.3 + (i / 2) * 0.13; m.tube([V(tx, 0.2, sd * (0.17 - (i / 2) * 0.02)), V(tx, 0.02, sd * (0.18 - (i / 2) * 0.02))], [0.025, 0.004], BONE, MB.SKIN, 5)
		"vent":
			for i in 11: var a := TAU * i / 11; m.stone(V(cos(a) * 0.55, 0.12, sin(a) * 0.55), V(0.27, m.r(0.25, 0.45), 0.24), BASALT, 8)
			m.ball(V(0, 0.1, 0), V(0.45, 0.12, 0.45), Props.glow(Color("ff6a1e"), 0.9), MB.STONE, 12, 5)
		"arch":
			  # the Mist Gate
			for x in [-1.25, 1.25]: wall(m, V(x - 0.35, 0, 0), V(x + 0.35, 0, 0), 2.3, 0.75, MARBLE)
			for i in 13: var a := PI * (i + 0.5) / 13; Mason.hewn(m, T(V(-cos(a) * 1.25, 2.3 + sin(a) * 1.25, 0), V(0, 0, PI / 2 - a)), V(0.34, 0.72, 0.74), Mason.tone(m, MARBLE, 0.2), 0.04); Mason.hewn(m, T(V(-cos(a) * 1.64, 2.3 + sin(a) * 1.64, 0), V(0, 0, PI / 2 - a)), V(0.40, 0.11, 0.86), MARBLE, 0.025)
			m.box(T(V(0, 3.75, 0.05)), V(0.4, 0.5, 0.8), GOLD, MB.METAL, 0.05); l.sheet(func(u: float, w: float): return V(lerpf(-0.92, 0.92, u), w * (2.3 + 0.95 * sin(PI * u)), 0), 10, 8, Color("bfe3e6", 0.0), MB.CLOTH, Vector2(1, 1), V(0, 0, 1))
		"throne":
			m.box(T(V(0, 0.12, 0)), V(2.4, 0.34, 2.0), MARBLE.darkened(0.2), MB.STONE, 0.05); m.box(T(V(0, 0.36, -0.15)), V(1.8, 0.2, 1.4), MARBLE.darkened(0.1), MB.STONE, 0.05); m.box(T(V(0, 0.75, -0.2)), V(0.95, 0.6, 0.8), MARBLE, MB.STONE, 0.05); m.box(T(V(0, 1.7, -0.6)), V(1.0, 1.9, 0.18), MARBLE, MB.STONE, 0.05); m.box(T(V(0, 1.08, -0.15)), V(0.72, 0.09, 0.66), Color("5a2434"), MB.CLOTH); m.box(T(V(0, 1.75, -0.49)), V(0.62, 1.2, 0.05), Color("5a2434"), MB.CLOTH)
			for sg in [-1.0, 1.0]: m.box(T(V(sg * 0.55, 1.1, -0.15)), V(0.16, 0.5, 0.75), GOLD, MB.METAL); spike(m, V(sg * 0.5, 2.5, -0.6), V(sg * 0.62, 3.35, -0.62), 0.11, GOLD, 5, MB.METAL)
			spike(m, V(0, 2.6, -0.6), V(0, 3.7, -0.62), 0.14, GOLD, 5, MB.METAL)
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
static func _candle(m: MB, p: Vector3, tall: float) -> void: m.tube([p, p + V(0, 0.02, 0), p + V(0, tall, 0)], [0.09, 0.06, 0.05], Color("d8cba8"), MB.SKIN, 8, 0.06); m.tube([p + V(0, tall, 0), p + V(0, tall + 0.05, 0), p + V(0, tall + 0.16, 0)], [0.012, 0.028, 0.002], Props.glow(Color("ffc060"), 1.0), MB.LEATHER, 6)

static func bridge(s: int, long: float, wide: float, col: Color) -> MB: return Mason.bridge(s, long, wide, col)   # of stone, along +z from 0 to long
static func flower(s: int) -> MB:
	var m := MB.new(s); var cols := [Color("d9d3e8"), Color("8f9fd6"), Color("e3c46a"), Color("d98fa6")]
	for i in 5: var a := m.r(0, TAU); var d := V(cos(a), 0, sin(a)) * m.r(0.02, 0.16); var h := m.r(0.2, 0.38); m.blade(d, h, d * 0.3, 0.008, Color("3d5a30"), Color("6f9145"), 2, 1.0); var top := d * 1.3 + V(0, h * 0.97, 0); for j in 6: var b := TAU * j / 6; m.leaf(top, V(cos(b), 0.35, sin(b)) * 0.055, V(-sin(b), 0, cos(b)) * 0.02, cols[s % 4], 1.0, Vector3.UP)
	return m
static func rubble(s: int, col := Color("8a857c")) -> MB:
	var m := MB.new(s)
	for i in 5: var g := m.r(0.035, 0.105); m.rock(V(m.r(-0.18, 0.18), g * 0.25, m.r(-0.18, 0.18)), V(g, g * m.r(0.6, 0.95), g * m.r(0.7, 1.1)), col, 6, 1)
	return m
