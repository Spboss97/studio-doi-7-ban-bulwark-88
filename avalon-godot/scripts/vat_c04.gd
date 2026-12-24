extends RefCounted
## Things that only the fourth land has (the mines of the red mountain): the board where every miner hangs his tag before he goes down, the winch over a shaft nobody counts any more, and the hand of a giant of stone that sleeps under the spoil. world.gd finds them by their names, as in vat_c10.gd.

const KINDS := {
	"c04_tags": ["tall", Vector2(2.2, 0.55), Vector2.ZERO, [[Vector3(0.98, 1.75, 0.42), Color("ffae4a"), 1.7, 5.0, true]], 0],
	"c04_winch": ["tall", Vector2(1.9, 1.75), Vector2.ZERO, [[Vector3(0, 0.05, 0), Color("4fd0b4"), 1.1, 3.4, false]], 0],
	"c04_hand": ["low", Vector2(1.15, 0), Vector2(0, -0.1), [[Vector3(0.05, 1.35, 0.15), Color("63e0c4"), 1.7, 4.6, false]], 0]}
const BEAM := Color("6b4c34"); const IRON := Color("4b4643"); const RUST := Color("86482c"); const BRASS := Color("b98f4a"); const RED := Color("7d4a38"); const COPPER := Color("5fe0c0")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(400 + i * 23 + kind.length())
	match kind:
		"c04_tags": _tags(m, i)
		"c04_winch": _winch(m, i)
		"c04_hand": _hand(m, i)
	for k in m.c.size(): if m.c[k].a < 0.02: m.c[k].a = 1.0      # leaves and blades leave alpha at nought, and that would shine
	return [m]

static func _nail(m: MB, p: Vector3, d := Vector3.BACK) -> void: Wares.pip(m, p, d, 0.016, IRON)

## A tag of brass on its nail for each one below. Where the tag still hangs in the evening, a lamp is left burning.
static func _tags(m: MB, s: int) -> void:
	for g: float in [-1.0, 1.0]:
		m.box(T(V(g * 1.02, 0.98, 0), V(0, 0, g * 0.012)), V(0.14, 2.30, 0.14), BEAM.darkened(0.12), MB.WOOD, 0.018); m.board(V(g * 1.02, 0.62, -0.05), V(g * 1.02, 0.0, -0.40), 0.09, 0.08, BEAM.darkened(0.22), V(1, 0, 0)); m.board(V(g * 1.02, 0.06, 0.30), V(g * 1.02, 0.06, -0.42), 0.13, 0.11, BEAM.darkened(0.25))
	for k in 6: m.box(T(V(m.r(-0.01, 0.01), 0.72 + 0.205 * k, 0.045), V(0, 0, m.r(-0.008, 0.008))), V(2.02, 0.196, 0.036), BEAM.lerp(Color("8a7258"), m.r(0.1, 0.6)), MB.WOOD, 0.006)
	for g: float in [-1.0, 1.0]: for k in 6: _nail(m, V(g * 0.95, 0.68 + 0.205 * k, 0.066)); _nail(m, V(g * 0.92, 0.76 + 0.205 * k, 0.066))
	m.box(T(V(0, 1.905, 0.07)), V(1.62, 0.17, 0.045), BEAM.darkened(0.30), MB.WOOD, 0.010); for k in 9: var x := -0.64 + k * 0.16; for q in 2 + m.rng.randi() % 2: m.box(T(V(x + m.r(-0.03, 0.03), 1.905 + m.r(-0.035, 0.035), 0.095), V(0, 0, m.rng.randi_range(0, 3) * 0.8)), V(0.012, 0.085, 0.006), Color("d0b98a"), MB.WOOD, 0.001)      # painted letters worn away
	# the small roof of shingles
	for lay_ in 3: for k in 12: m.box(T(V(-1.17 + 0.212 * k + 0.05 * (lay_ % 2), 2.255 - 0.062 * lay_, -0.13 + 0.145 * lay_), V(0.42, m.r(-0.03, 0.03), 0)), V(0.205, 0.022, 0.24), Color("6e5a48").darkened(m.r(0, 0.35)), MB.WOOD, 0.005)
	m.board(V(-1.22, 2.24, -0.22), V(1.22, 2.24, -0.22), 0.07, 0.07, BEAM.darkened(0.3)); for g: float in [-1.0, 1.0]: m.board(V(g * 1.02, 2.20, -0.24), V(g * 1.02, 2.05, 0.30), 0.06, 0.07, BEAM.darkened(0.2))
	# nails and tags in four rows. Some nails are bare, some tags have grown green
	for row in 4:
		for k in 11:
			var p := V(-0.80 + k * 0.16, 1.72 - row * 0.215, 0.066); m.tube([p, p + V(0, 0.004, 0.030), p + V(0, 0.020, 0.036)], [0.006, 0.006, 0.005], IRON, MB.METAL, 5)
			if (k * 7 + row * 5 + s * 3) % 9 in [1, 4]: continue
			var tilt := m.r(-0.14, 0.14); var old := (k * 3 + row + s) % 5 == 0; var c := BRASS.lerp(Color("5f8f7c"), 0.75) if old else BRASS.lightened(m.r(0.0, 0.18)); var t := T(p + V(0, 0.0, 0.024), V(0.05, 0, tilt)); var disc := []
			for q in 12: var a := TAU * q / 12.0; disc.append(V(cos(a) * 0.045, -0.058 + sin(a) * 0.045, 0))
			Wares.plate(m, t, disc.map(func(q): return Vector2(q.x, q.y)), 0.007, c, MB.METAL); m.tube([t * V(-0.008, 0.012, 0.006), t * V(0, 0.022, 0.006), t * V(0.008, 0.012, 0.006), t * V(0, -0.018, 0.005)], [0.003, 0.003, 0.003, 0.003], IRON, MB.METAL, 4)
			for q in 2 + (k + row) % 2: m.box(t * T(V(-0.014 + 0.014 * q, -0.060, 0.005)), V(0.005, 0.030, 0.003), Relics.dim(c, 0.35), MB.METAL, 0.0005)
	# the lamp that burns for those who are late, a helmet, a pick, boots that wait
	m.tube([V(0.86, 1.98, 0.06), V(0.92, 2.02, 0.30), V(0.98, 2.00, 0.42), V(0.98, 1.95, 0.44)], [0.013, 0.012, 0.011, 0.009], IRON, MB.METAL, 6); _lamp(m, V(0.98, 1.75, 0.42), true); _lamp(m, V(-0.62, 0.0, 0.36) + V(0, 0.115, 0), false); _lamp(m, V(-0.40, 0.115, 0.42), s % 2 == 0)
	_helmet(m, T(V(0.52, 0.03, 0.40), V(0.12, 0.5, 0.18))); var a0 := V(-0.98, 0.02, 0.42); var a1 := V(-0.83, 0.98, 0.10); m.tube([a0, a0.lerp(a1, 0.5), a1], [0.020, 0.018, 0.022], Color("8a6a48"), MB.WOOD, 7); m.tube([a1 + V(-0.30, -0.13, 0.06), a1 + V(-0.15, -0.025, 0.03), a1, a1 + V(0.15, -0.025, -0.0), a1 + V(0.27, -0.10, 0.0)], [0.004, 0.022, 0.030, 0.022, 0.006], IRON.lightened(0.1), MB.METAL, 6)
	for q in 5: m.ball(V(0.16 + 0.035 * q, 0.012, 0.36 + 0.02 * (q % 2)), V(0.020, 0.005, 0.020), BRASS, MB.METAL, 9, 3)      # tags somebody took down and laid here
	Wares.foot(m, 1.15, 0.42, 9, 14)

static func _lamp(m: MB, p: Vector3, lit: bool) -> void:      # a miner's lamp: brass foot, a cage, a hook
	Wares.turned(m, p, [Vector2(0.050, -0.115), Vector2(0.056, -0.105), Vector2(0.056, -0.055), Vector2(0.046, -0.045), Vector2(0.034, -0.040)], BRASS.darkened(0.15), MB.METAL, 14); Wares.turned(m, p, [Vector2(0.050, 0.050), Vector2(0.054, 0.060), Vector2(0.040, 0.085), Vector2(0.014, 0.105), Vector2(0.004, 0.110)], BRASS.darkened(0.25), MB.METAL, 14)
	for k in 6: var a := TAU * k / 6.0; var d := V(cos(a) * 0.047, 0, sin(a) * 0.047); m.tube([p + d + V(0, -0.05, 0), p + d + V(0, 0.055, 0)], [0.0045, 0.0045], IRON, MB.METAL, 4)
	m.ball(p + V(0, 0.002, 0), V(0.034, 0.045, 0.034), Props.glow(Color("ffb454"), 0.92) if lit else Color("3a3a38"), MB.SKIN, 10, 7); m.tube(range(9).map(func(i): var a: float = PI * i / 8.0; return p + V(cos(a) * 0.040, 0.085 + sin(a) * 0.085, 0)), range(9).map(func(_i): return 0.004), IRON, MB.METAL, 4)

static func _helmet(m: MB, t: Transform3D) -> void:
	Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; var q := [[0.176, 0.0], [0.170, 0.012], [0.132, 0.022], [0.124, 0.060], [0.106, 0.105], [0.066, 0.140], [0.0, 0.152]]; var r: Array = q[roundi(w * 6)]; return t * V(cos(a) * r[0] * 0.92, r[1], sin(a) * r[0] * 1.10), 22, 6, func(_u: float, w: float) -> Color: return Color("6a4a34").darkened(0.2 * float(w < 0.2)), MB.LEATHER, Vector2(0.7, 0.3), t * V(0, 0.03, 0))
	for a: float in [0.0, PI / 2]: m.tube(range(9).map(func(i): var b: float = PI * i / 8.0; return t * (Basis(Vector3.UP, a) * V(cos(b) * 0.120, 0.024 + sin(b) * 0.133, 0) * V(0.96, 1, 1.10))), range(9).map(func(_i): return Vector2(0.004, 0.010)), IRON, MB.METAL, 5)
	Relics.candle(m, t * V(0, 0.09, 0.115), 0.055, 0.016, false)

## A wheel taller than a man turns a drum over a square shaft; far below it something green gives light. The rope has been cut.
static func _winch(m: MB, s: int) -> void:
	for g: float in [-1.0, 1.0]:      # the shaft: a frame of four beams laid crosswise in two rows
		for y in 2: m.box(T(V(0, 0.06 + 0.13 * y, g * 0.66), V(0, m.r(-0.02, 0.02), 0)), V(1.62, 0.13, 0.14), BEAM.darkened(0.15 + 0.1 * y), MB.WOOD, 0.014); m.box(T(V(g * 0.66, 0.125 + 0.13 * y - 0.06, 0), V(0, m.r(-0.02, 0.02), 0)), V(0.14, 0.13, 1.62), BEAM.darkened(0.2), MB.WOOD, 0.014)
	# the hole is painted: dark walls that go in and a green gleam in the middle
	m.sheet(func(u: float, v: float) -> Vector3: var q := Vector2(u - 0.5, v - 0.5) * 1.20; return V(q.x, 0.045 - 0.028 * (1.0 - 2.0 * maxf(absf(u - 0.5), absf(v - 0.5))), q.y), 16, 16, func(u: float, v: float) -> Color: var d := 2.0 * maxf(absf(u - 0.5), absf(v - 0.5)); return Props.glow(Color("0d2622").lerp(COPPER.darkened(0.45), pow(1.0 - d, 3.0)), 0.55 * pow(1.0 - d, 2.0)) if d < 0.96 else Color("17120f"), MB.STONE, Vector2(1.2, 1.2))
	for k in 5: var a := m.r(0, TAU); Relics.crystal(m, V(cos(a) * 0.52, 0.03, sin(a) * 0.52) * V(0.95, 1, 0.95), V(cos(a) * 0.40, m.r(0.14, 0.30), sin(a) * 0.40), m.r(0.025, 0.05), Props.glow(COPPER, 0.35))
	for g: float in [-1.0, 1.0]:      # two trestles
		for e: float in [-1.0, 1.0]: m.board(V(g * 0.74, 0.20, e * 0.62), V(g * 0.70, 1.56, e * 0.05), 0.12, 0.11, BEAM.darkened(m.r(0, 0.15)), V(1, 0, 0))
		m.board(V(g * 0.73, 0.72, -0.44), V(g * 0.73, 0.72, 0.44), 0.08, 0.09, BEAM.darkened(0.12), V(1, 0, 0)); m.box(T(V(g * 0.70, 1.60, 0)), V(0.15, 0.16, 0.28), BEAM.darkened(0.25), MB.WOOD, 0.02); for e: float in [-1.0, 1.0]: _nail(m, V(g * 0.70 + g * 0.076, 1.60, e * 0.09), V(g, 0, 0))
		Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; return V(g * (0.785 + 0.02 * w), 1.60 + cos(a) * 0.055 * (1 - 0.5 * w), sin(a) * 0.055 * (1 - 0.5 * w)), 12, 2, IRON, MB.METAL, Vector2(0.2, 0.1), V(0, 1.6, 0))
	m.tube([V(-1.02, 1.60, 0), V(0, 1.60, 0), V(0.98, 1.60, 0)], [0.034, 0.034, 0.034], IRON, MB.METAL, 9); m.tube([V(-0.58, 1.60, 0), V(-0.56, 1.60, 0), V(0.50, 1.60, 0), V(0.52, 1.60, 0)], [0.155, 0.125, 0.125, 0.155], BEAM.lightened(0.06), MB.WOOD, 16)
	var rope := []; for k in 133: var a := TAU * k / 12.0; rope.append(V(-0.42 + 0.0062 * k, 1.60 + cos(a) * 0.140, sin(a) * 0.140))
	m.tube(rope, rope.map(func(_p): return 0.021), Color("9a8258"), MB.STRAW, 5); m.tube([rope[-1], V(0.40, 1.42, 0.16), V(0.39, 1.12, 0.155), V(0.405, 0.92, 0.150)], [0.021, 0.021, 0.020, 0.018], Color("9a8258"), MB.STRAW, 6)
	for k in 7: var a := TAU * k / 7.0; m.tube([V(0.405, 0.93, 0.150), V(0.405 + cos(a) * 0.024, 0.87, 0.150 + sin(a) * 0.024), V(0.405 + cos(a) * 0.045, 0.80 + m.r(-0.02, 0.03), 0.150 + sin(a) * 0.045)], [0.007, 0.006, 0.003], Color("a8926a"), MB.STRAW, 4)      # where it was cut
	# the great wheel, on the left: a rim of curved boards, eight spokes, pegs to climb on
	var X := -0.96; var R := 0.86
	for ring in [[R, 0.040, 0.055], [R - 0.14, 0.022, 0.034]]:
		var path := []; for k in 41: var a := TAU * k / 40.0; path.append(V(X, 1.60 + cos(a) * ring[0], sin(a) * ring[0]))
		m.tube(path, path.map(func(_p): return Vector2(ring[1], ring[2])), BEAM.darkened(0.05), MB.WOOD, 8, 0.03, V(0, 1, 0))
	for k in 8: var a := TAU * k / 8.0 + 0.2; var d := V(0, cos(a), sin(a)); m.board(V(X, 1.60, 0) + d * 0.09, V(X, 1.60, 0) + d * (R - 0.02), 0.075, 0.050, BEAM.darkened(m.r(0.05, 0.25)), V(1, 0, 0)); m.tube([V(X - 0.12, 1.60, 0) + d * (R + 0.0), V(X + 0.12, 1.60, 0) + d * (R + 0.0)], [0.018, 0.018], Color("8a6a48"), MB.WOOD, 6)
	for k in 8: var a := TAU * (k + 0.5) / 8.0 + 0.2; var d := V(0, cos(a), sin(a)); var e := V(0, -sin(a), cos(a)); m.box(Transform3D(Basis(V(1, 0, 0), d, e), V(X, 1.60, 0) + d * R), V(0.125, 0.105, 0.055), IRON.lerp(RUST, m.r(0.2, 0.8)), MB.METAL, 0.008)      # iron over each joint of the rim
	m.ball(V(X, 1.60, 0), V(0.115, 0.13, 0.13), IRON.lerp(RUST, 0.4), MB.METAL, 14, 8)
	# the bucket that came up, and what was in it
	var b := V(0.98, 0, 0.62); Wares.bucket(m, b, 1.35); for k in 5: var a := TAU * k / 5.0; Relics.crystal(m, b + V(cos(a) * 0.07, 0.22, sin(a) * 0.07), b + V(cos(a) * 0.14, m.r(0.42, 0.56), sin(a) * 0.14), 0.036, Props.glow(COPPER, 0.40))
	Wares.coil(m, V(0.42, 0.0, 0.98), 0.17, 3); Wares.foot(m, 1.0, 0.95, 9, 16)

## Five fingers taller than a child come out of the spoil and close on a crystal. He was here before the mine.
static func _hand(m: MB, s: int) -> void:
	var rock := RED.lerp(Color("8f7a68"), 0.35); var glow_ := Props.glow(COPPER, 0.60)
	for k in 13: var a := TAU * k / 13.0 + m.r(-0.15, 0.15); var r := m.r(0.80, 1.12); m.rock(V(cos(a) * r, m.r(-0.02, 0.08), sin(a) * r - 0.08), V(m.r(0.16, 0.34), m.r(0.13, 0.24), m.r(0.16, 0.30)), RED.darkened(m.r(0, 0.25)), 9, 2, 0.4)
	m.rock(V(0.02, 0.14, -0.06), V(1.02, 0.60, 0.74), rock, 17, 3, 0.4); m.rock(V(-0.30, 0.38, -0.20), V(0.50, 0.52, 0.46), rock.lightened(0.05), 11, 2, 0.3); m.rock(V(0.26, 0.40, -0.20), V(0.54, 0.50, 0.46), rock.darkened(0.06), 11, 2, 0.3); m.rock(V(-0.02, 0.42, -0.26), V(0.48, 0.50, 0.42), rock, 11, 2, 0.3)
	var fingers := [[-0.44, -0.12, 0.54, -0.18, 1.0], [-0.17, -0.26, 0.64, -0.06, 1.16], [0.12, -0.27, 0.64, 0.05, 1.20], [0.38, -0.17, 0.56, 0.16, 1.04]]
	for i in 4:
		var f: Array = fingers[i]; var p := V(f[0], f[2], f[1]); var bend := 0.10; var L := [0.36, 0.30, 0.24]
		for k in 3:
			var d := V(f[3] * (1.0 - 0.9 * k), cos(bend), sin(bend)).normalized(); var e: Vector3 = p + d * L[k] * f[4]; var x := V(1, 0, 0); x = (x - d * d.x).normalized(); var w: float = [0.135, 0.118, 0.098][k]
			m.rock((p + e) / 2, V(w * 1.72, L[k] * f[4] * 1.20, w * 1.75), rock.darkened(m.r(-0.08, 0.10)), 14, 2, 0.35, Basis(x, d, x.cross(d)))
			if k < 2:      # a seam of light in each joint
				var ring := []; for q in 13: var a := TAU * q / 12.0; ring.append(e + (x * cos(a) + x.cross(d) * sin(a)) * w * 0.70)
				m.tube(ring, ring.map(func(_p): return 0.030), glow_, MB.STONE, 5)
			p = e; bend += [0.62, 0.66, 0.0][k]
	var t0 := V(0.58, 0.34, 0.08); var t1 := V(0.70, 0.66, 0.26); var t2 := V(0.52, 0.94, 0.42)      # the thumb, before the others
	for q in [[t0, t1, 0.155], [t1, t2, 0.125]]: var d: Vector3 = (q[1] - q[0]).normalized(); var x := (V(0, 0, 1) - d * d.z).normalized(); m.rock((q[0] + q[1]) / 2, V(q[2] * 1.75, q[0].distance_to(q[1]) * 1.22, q[2] * 1.7), rock.lightened(0.04), 14, 2, 0.35, Basis(x, d, x.cross(d)))
	for k in 7: var a := TAU * k / 7.0 + s; var tall := 0.62 if k == 0 else m.r(0.24, 0.46); Relics.crystal(m, V(cos(a) * 0.10 * float(k > 0), 0.42, 0.12 + sin(a) * 0.10 * float(k > 0)), V(cos(a) * 0.24 * float(k > 0) + 0.02, 0.46 + tall, 0.14 + sin(a) * 0.20 * float(k > 0)), 0.095 if k == 0 else m.r(0.035, 0.060), Props.glow(COPPER, 0.42))
	for q in [[V(-0.10, 0.44, 0.12), V(-0.26, 0.42, 0.16), V(-0.40, 0.30, 0.26)], [V(0.12, 0.44, 0.14), V(0.26, 0.40, 0.20), V(0.40, 0.24, 0.30)]]: m.tube(q, [0.010, 0.016, 0.005], glow_, MB.STONE, 5)      # veins on the palm
	var pk := V(0.86, 0.02, 0.62); m.tube([pk, pk + V(-0.18, 0.28, -0.12), pk + V(-0.36, 0.56, -0.24)], [0.018, 0.018, 0.021], Color("8a6a48"), MB.WOOD, 7); m.tube([pk + V(-0.58, 0.40, -0.12), pk + V(-0.47, 0.53, -0.18), pk + V(-0.36, 0.57, -0.24), pk + V(-0.25, 0.55, -0.31), pk + V(-0.17, 0.46, -0.36)], [0.004, 0.022, 0.030, 0.022, 0.006], IRON, MB.METAL, 6)      # a pick left stuck in the wrist
	_helmet(m, T(V(-0.72, 0.02, 0.62), V(-0.1, 1.1, -0.15))); Wares.foot(m, 1.12, 1.0, 9, 22)
