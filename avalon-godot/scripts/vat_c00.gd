extends RefCounted
## Things that only the fishing village of the opening has (Sóng Ru): the gate of whale ribs with its name, the boat set on end for those the sea kept, the bones of an old ship. world.gd finds them by their names, as those of vat_c10.gd.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c00_gate": ["tall", Vector2(0.34, 0), Vector2(-1.78, 0), [[Vector3(-1.28, 1.55, 0.30), Color("ffb45a"), 1.3, 4.2, true]], 0],      # one leg stops feet by itself; on the other stands c00_cairn
	"c00_cairn": ["stone", Vector2(0.50, 0), Vector2.ZERO, [], 0],
	"c00_shrine": ["old", Vector2(1.5, 0.95), Vector2(0, 0.05), [[Vector3(0, 1.10, 0.85), Color("ffb860"), 0.9, 4.0, true]], 0],
	"c00_wreck": ["old", Vector2(5.0, 1.7), Vector2.ZERO, [], 1]}
const BONE := Color("b9ad92"); const OLDBONE := Color("7d725a"); const DRIFT := Color("857c6c"); const TAR := Color("4a4037"); const ROPE := Color("b09a6c"); const BLUE := Color("4c7f8c"); const RED := Color("a8402e"); const CORK := Color("b98a54"); const SHELLC := Color("e6d8c4"); const SAIL := Color("a89a80"); const IRON := Color("5c524a"); const WEED := Color("4d5a32")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func _solid(m: MB) -> void:      # leaves and blades leave alpha at nought, and that would shine
	for i in m.c.size(): if m.c[i].a < 0.02: m.c[i].a = 1.0

static func make(kind: String, i: int) -> Array:
	var m := MB.new(50 + i * 23 + kind.length())
	match kind:
		"c00_gate": _gate(m)
		"c00_cairn": _cairn(m)
		"c00_shrine": _shrine(m)
		"c00_wreck": _wreck(m)
	_solid(m); return [m]

static func smooth(p: Array, n: int) -> Array:      # a soft line through these points
	var c := Curve3D.new(); for i in p.size(): var d: Vector3 = (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]) / 6.0; c.add_point(p[i], -d, d)
	var L := c.get_baked_length(); return range(n + 1).map(func(i): return c.sample_baked(L * i / n, true))

static func _float(m: MB, p: Vector3, r: float, col: Color) -> void:      # a ball of cork, dipped in paint to its middle
	Wares.turned(m, p, [Vector2(0.004, -r), Vector2(r * 0.55, -r * 0.84), Vector2(r * 0.92, -r * 0.40), Vector2(r, 0), Vector2(r * 0.92, r * 0.40), Vector2(r * 0.55, r * 0.84), Vector2(0.004, r)], func(_u: float, w: float) -> Color: return col if w > 0.45 else CORK, MB.BARK, 12, 0.04)

static func _scallop(m: MB, t: Transform3D, r: float, col: Color) -> void:      # a ribbed shell, its hollow away from +z
	m.sheet(func(u: float, v: float) -> Vector3: var a := lerpf(-1.15, 1.15, u) + PI / 2; v = maxf(v, 0.04); var q := r * v * (1.0 + 0.035 * cos(u * TAU * 7.0)); return t * V(cos(a) * q, sin(a) * q - r * 0.45, r * (0.36 * sin(PI * minf(v * 0.85 + 0.08, 1.0)) + 0.030 * cos(u * TAU * 7.0) * v)), 28, 5, func(u: float, v: float) -> Color: return col.darkened(0.14 * float(int(v * 5.0) % 2) + 0.10 * (0.5 - 0.5 * cos(u * TAU * 7.0))), MB.SKIN, Vector2(0.2, 0.2), t.basis.z)

static func _rib(m: MB, p: Array, r: float, n := 26) -> void:      # one rib of a whale: flat, worn, cracked along its length
	var q := smooth(p, n); m.tube(q, range(n + 1).map(func(i): var t := float(i) / n; return Vector2(r * lerpf(1.0, 0.46, t), r * 0.62 * lerpf(1.0, 0.46, t)) * (1.0 + 0.04 * sin(t * 31.0))), range(n + 1).map(func(i): var t := float(i) / n; return OLDBONE.lerp(BONE, smoothstep(0.02, 0.35, t)).lerp(WEED, 0.45 * smoothstep(0.22, 0.05, t)).darkened(0.24 * (0.5 + 0.5 * sin(t * 23.0) * sin(t * 7.0 + 1.0)))), MB.SKIN, 14, 0.035, V(1, 0, 0))
	for k in 16: var i := m.rng.randi_range(2, n - 6); var z := m.r(-0.55, 0.55); var g := 1.0 if k % 4 else -1.0; var line := range(5).map(func(e): var w := lerpf(1.0, 0.46, float(i + e) / n); return (q[i + e] as Vector3) + V(z * r * 0.62 * w * 1.0 + 0.004 * sin(e * 3.0), 0, g * r * w * 0.62 * sqrt(1.0 - z * z) * 1.0)); m.tube(line, [0.001, 0.005, 0.006, 0.004, 0.001], OLDBONE.darkened(0.45), MB.LEATHER, 4)      # cracks along it

const LETTERS := {      # strokes in a field one wide and one tall
	"S": [[[0.86, 0.84], [0.58, 1.0], [0.24, 0.92], [0.16, 0.70], [0.42, 0.54], [0.70, 0.44], [0.86, 0.24], [0.66, 0.04], [0.32, 0.0], [0.10, 0.16]]], "O": [[[0.5, 1.0], [0.18, 0.84], [0.08, 0.5], [0.18, 0.16], [0.5, 0.0], [0.82, 0.16], [0.92, 0.5], [0.82, 0.84], [0.5, 1.0]], [[0.50, 1.18], [0.74, 1.40]]],
	"N": [[[0.12, 0.0], [0.14, 1.0]], [[0.14, 1.0], [0.86, 0.0]], [[0.86, 0.0], [0.86, 1.0]]], "G": [[[0.88, 0.82], [0.56, 1.0], [0.20, 0.84], [0.08, 0.5], [0.20, 0.15], [0.54, 0.0], [0.88, 0.16], [0.88, 0.46], [0.56, 0.46]]],
	"R": [[[0.14, 0.0], [0.14, 1.0], [0.58, 0.98], [0.82, 0.76], [0.60, 0.52], [0.16, 0.50]], [[0.46, 0.50], [0.88, 0.0]]], "U": [[[0.12, 1.0], [0.12, 0.34], [0.30, 0.04], [0.64, 0.02], [0.86, 0.30], [0.86, 1.0]]],
	"L": [[[0.16, 1.0], [0.16, 0.02], [0.80, 0.0]]], "W": [[[0.04, 1.0], [0.26, 0.0], [0.50, 0.70], [0.74, 0.0], [0.96, 1.0]]], "A": [[[0.06, 0.0], [0.50, 1.0], [0.94, 0.0]], [[0.24, 0.36], [0.76, 0.36]]], "V": [[[0.06, 1.0], [0.50, 0.0], [0.94, 1.0]]], "E": [[[0.82, 1.0], [0.16, 0.98], [0.16, 0.02], [0.84, 0.0]], [[0.16, 0.52], [0.66, 0.52]]]}

## Two ribs of a whale stand at the end of the road and meet over it. The board between them says LULLWAVE; its last letter is going, though the wood under it is not old.
static func _gate(m: MB) -> void:
	for g: float in [-1.0, 1.0]:
		_rib(m, [V(g * 1.80, -0.35, 0.02), V(g * 1.96, 0.55, 0.0), V(g * 1.90, 1.45, -0.03), V(g * 1.52, 2.30, 0.0), V(g * 0.86, 2.88, 0.03), V(g * 0.10, 3.12, 0.03 * g)], 0.170)
		for q in 5: m.tube(range(13).map(func(i): var a: float = TAU * i / 12.0; return V(g * (1.905 - 0.004 * q) + cos(a) * 0.170, 1.18 + q * 0.036 + 0.02 * sin(a), sin(a) * 0.125 - 0.02)), range(13).map(func(_i): return 0.018), m.shade(ROPE), MB.STRAW, 6)
	for q in 6: m.tube(range(13).map(func(i): var a: float = TAU * i / 12.0; return V(-0.13 + 0.05 * q, 3.105 + cos(a) * 0.105, sin(a) * 0.135)), range(13).map(func(_i): return 0.021), m.shade(ROPE), MB.STRAW, 6)
	for q in 7: var a := m.r(0, TAU); var z := m.r(0.10, 0.20); m.rock(V(-1.80 + cos(a) * m.r(0.18, 0.30), z * 0.35, sin(a) * m.r(0.18, 0.28)), V(z * 1.2, z, z), Color("7d7a70"), 7, 2)
	# the cord across and what the children hung on it
	var line := smooth([V(-1.52, 2.26, 0.10), V(-0.75, 2.10, 0.13), V(0, 2.05, 0.13), V(0.75, 2.10, 0.13), V(1.52, 2.26, 0.10)], 24); Wares.cord(m, line, 0.016)
	for k in 13:
		var p: Vector3 = line[1 + roundi(k * 22.0 / 12.0)]; if absf(p.x) < 0.90: continue
		var d := m.r(0.10, 0.26); Wares.cord(m, [p, p + V(0, -d, 0.01)], 0.006)
		if k % 3 == 0: _float(m, p + V(0, -d - 0.055, 0.01), 0.062, RED if k % 2 else BLUE)
		else: _scallop(m, T(p + V(0, -d - 0.04, 0.02), V(0, m.r(-0.4, 0.4), m.r(-0.2, 0.2))), 0.075, SHELLC if k % 2 else Color("dcae98"))
	# the board: a strake of an old boat, painted blue once
	var c := V(0, 1.66, 0.14); var W := 0.92; var H := 0.225
	for g: float in [-1.0, 1.0]: Wares.cord(m, [V(g * 0.70, 2.10, 0.13), V(g * 0.70, 1.92, 0.15), c + V(g * 0.70, H - 0.05, 0.03)], 0.014)
	for row in 2:
		var y := (0.5 - row) * H; var end := W + (0.04 if row else 0.0); m.sheet(func(u: float, v: float) -> Vector3: return c + V(lerpf(-end, end, u) + 0.02 * sin(v * 9.0) * float(u in [0.0, 1.0]), y + (v - 0.5) * H * 0.97, 0.022 - 0.010 * pow(absf(v - 0.5) * 2.0, 6.0) + 0.004 * sin(u * 9.0)), 30, 6, func(u: float, v: float) -> Color: var worn := smoothstep(0.35, 0.75, 0.5 + 0.30 * sin(u * 17.0 + row * 2.0) + 0.28 * sin(u * 41.0 + v * 5.0)); return BLUE.lerp(DRIFT, 0.30 + 0.45 * worn).darkened(0.25 * float(v < 0.05 or v > 0.95)), MB.WOOD, Vector2(1.8, 0.2), V(0, 0, 1))
		m.box(T(c + V(0, y, -0.004)), V(end * 2.0 - 0.01, H * 0.95, 0.040), DRIFT.darkened(0.12), MB.WOOD, 0.010)
	for g: float in [-1.0, 1.0]: m.box(T(c + V(g * 0.78, 0, -0.035), V(0, 0, g * 0.02)), V(0.07, H * 2.1, 0.035), DRIFT.darkened(0.2), MB.WOOD, 0.008); for y: float in [-0.5, 0.5]: Wares.pip(m, c + V(g * 0.78, y * H, 0.024), V(0, 0, 1), 0.016)
	var pen := -0.725; var word := ["L", "U", "L", "L", "W", "A", "V", "E"]
	for k in word.size():
		if word[k] == "": pen += 0.13; continue
		for st in LETTERS[word[k]]:
			var gone: bool = k == 7; var pts: Array = st.map(func(q): return c + V(pen + q[0] * 0.150, -0.125 + q[1] * 0.225, 0.030)); if word[k] == "U": pts = smooth(pts, 16)
			m.tube(pts, pts.map(func(_q): return Vector2(0.0085, 0.0040) if gone else Vector2(0.0150, 0.0070)), Color("7f938f") if gone else Color("f0e4c8"), MB.CLOTH, 6, 0.0, V(0, 0, 1))
		pen += 0.182
	# a lantern on the leg that stands by itself
	m.tube([V(-1.80, 2.02, 0.05), V(-1.52, 2.06, 0.28), V(-1.28, 1.98, 0.30)], [0.026, 0.022, 0.016], IRON, MB.METAL, 7); Wares.cord(m, [V(-1.28, 1.98, 0.30), V(-1.28, 1.80, 0.30)], 0.007); _lamp(m, V(-1.28, 1.60, 0.30), 1.0)
	for k in 26: var a := m.r(0, TAU); var g := 1.0 if k % 3 else -1.0; var p := V(g * 1.80 + cos(a) * 0.30, 0.0, sin(a) * 0.28); m.leaf(p, V(m.r(-0.10, 0.10), m.r(0.18, 0.34), m.r(-0.10, 0.10)), V(cos(a), 0, sin(a)).cross(Vector3.UP) * 0.012, Color("a8a05c").darkened(m.r(0, 0.3)), 0.0, V(cos(a), 0.6, sin(a)))

static func _lamp(m: MB, p: Vector3, s: float) -> void:      # panes of horn between four bars; warm light in it
	m.box(T(p + V(0, -0.115, 0) * s), V(0.17, 0.025, 0.17) * s, IRON, MB.METAL, 0.006); m.box(T(p + V(0, 0.105, 0) * s), V(0.17, 0.020, 0.17) * s, IRON, MB.METAL, 0.006)
	Wares.turned(m, p + V(0, 0.115, 0) * s, [Vector2(0.110 * s, 0.0), Vector2(0.050 * s, 0.055 * s), Vector2(0.022 * s, 0.075 * s), Vector2(0.004, 0.080 * s)], IRON.lightened(0.08), MB.METAL, 4)
	for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: m.tube([p + V(x * 0.072, -0.11, z * 0.072) * s, p + V(x * 0.072, 0.10, z * 0.072) * s], [0.010 * s, 0.010 * s], IRON, MB.METAL, 5)
	m.box(T(p), V(0.120, 0.200, 0.120) * s, Props.glow(Color("ffc56a"), 0.85), MB.SKIN, 0.01)

static func _cairn(m: MB) -> void:      # stones of the shore piled round the other leg: each who comes home adds one
	for ring in 5:
		var n: int = [9, 8, 6, 4, 3][ring]; var R: float = [0.40, 0.33, 0.25, 0.17, 0.08][ring]
		for k in n: var a := TAU * (k + 0.5 * (ring % 2)) / n + m.r(-0.1, 0.1); var z := m.r(0.115, 0.150) * (1.0 - 0.08 * ring); m.rock(V(cos(a) * R, 0.06 + ring * 0.155, sin(a) * R), V(z * 1.35, z * 0.85, z * 1.15), [Color("8a867a"), Color("a29a88"), Color("6f7270"), Color("9a7f6a")][(k + ring) % 4], 8, 1, 0.0, Basis(Vector3.UP, a))
	for q in [[0.30, 0.66, 0.24], [-0.22, 0.78, 0.18], [0.05, 0.83, 0.10]]: _scallop(m, T(V(q[0] * 0.8, q[1] - 0.05, q[2]), V(-0.6, q[0], 0)), 0.060, SHELLC)
	Wares.foot(m, 0.52, 0.52, 10, 9)

## A boat that will not go out again, stood on its stern in the sand. For each one the sea kept a small light; on the shelf lie nine white pebbles in a row, and there is room for one more.
static func _shrine(m: MB) -> void:
	# the boat: its bow is the roof of the niche. h: up along the keel; a: from one gunwale round the keel to the other
	var tall := 2.55
	var half := func(h: float) -> float: return 0.66 * pow(maxf(0.0, 1.0 - pow(h, 2.4)), 0.62) * lerpf(0.86, 1.0, smoothstep(0.0, 0.3, h))
	var deep := func(h: float) -> float: return 0.50 * (1.0 - 0.45 * pow(h, 3.0))
	var at := func(a: float, h: float, grow := 0.0) -> Vector3: var w: float = half.call(h) + grow; var s := sin(a); return V(-cos(a) * w * (1.0 - 0.10 * s), h * tall - 0.10, 0.22 + 0.16 * pow(h, 3.0) - s * (deep.call(h) + grow))
	for k in 6:      # strakes, each laid over the next
		for side in 2:
			var a0 := (k + 0.0) / 6.0 * PI / 2; var a1 := (k + 1.16) / 6.0 * PI / 2; var col := BLUE.lerp(DRIFT, 0.25) if k == 0 else Color("cfc4a8").lerp(DRIFT, 0.35) if k == 1 else DRIFT.darkened(m.r(0.0, 0.18)); for inner: float in [0.0, 1.0]: Wares.shell(m, func(u: float, w: float) -> Vector3: var a := lerpf(a0, a1, u); return at.call(a if side == 0 else PI - a, minf(w * 0.985, 0.985), (0.030 + 0.016 * (1.0 - u)) * (1.0 - inner)), 3, 18, func(u: float, w: float) -> Color: return (col.lerp(WEED, 0.55 * smoothstep(0.16, 0.0, w + 0.03 * sin(u * 9.0))) if inner == 0.0 else Color("6e5f4b")).darkened(0.22 * float(u > 0.9) + 0.10 * float(int(w * 18.0) % 5 == 0)), MB.WOOD, Vector2(0.15, 2.4), V(0, 1.2, 0.30) if inner == 0.0 else V(0, 1.2, -2.5), true)
	m.tube(range(20).map(func(i): return at.call(PI / 2, minf(i / 19.0, 0.985), 0.045)), range(20).map(func(_i): return Vector2(0.036, 0.052)), TAR.lightened(0.10), MB.WOOD, 8)
	for side in 2: m.tube(range(20).map(func(i): return at.call(0.0 if side == 0 else PI, minf(i / 19.0, 0.985), 0.022)), range(20).map(func(_i): return 0.034), Color("8d7a5e"), MB.WOOD, 8, 0.03)
	m.tube([V(0, tall - 0.32, 0.36), V(0, tall - 0.10, 0.40), V(0, tall + 0.10, 0.36)], [0.050, 0.045, 0.034], Color("8d7a5e"), MB.WOOD, 8, 0.04); m.tube(range(11).map(func(i): var a: float = TAU * i / 10.0; return V(cos(a) * 0.055, tall - 0.02, 0.385 + sin(a) * 0.055)), range(11).map(func(_i): return 0.016), ROPE, MB.STRAW, 6)
	for h: float in [0.14, 0.62, 0.80]: m.tube(range(15).map(func(i): return at.call(PI * (0.04 + 0.92 * i / 14.0), h, -0.030)), range(15).map(func(_i): return 0.026), Color("7a6850"), MB.WOOD, 6, 0.03)
	# the thwart is a shelf now, with a cloth on it
	m.board(V(-0.60, 0.82, 0.12), V(0.60, 0.82, 0.12), 0.40, 0.050, Color("94805f")); m.board(V(-0.56, 1.44, 0.05), V(0.56, 1.44, 0.05), 0.26, 0.040, Color("8a7656"))
	m.sheet(func(u: float, v: float) -> Vector3: var x := lerpf(-0.36, 0.36, u); return V(x, 0.852, lerpf(-0.04, 0.325, v / 0.55)) if v < 0.55 else V(x + 0.01 * sin(v * 20.0), 0.852 - (v - 0.55) * 0.46 - 0.018 * absf(sin(u * 22.0)) * float(v > 0.97), 0.328 + 0.016 * sin(u * 16.0) * (v - 0.55) * 2.0), 26, 11, func(u: float, v: float) -> Color: return RED.darkened(0.08) if v > 0.86 or (v > 0.76 and v < 0.80) else Color("ddd2b8").darkened(0.06 * float(int(u * 26.0) % 4 == 0)), MB.CLOTH, Vector2(0.7, 0.6), V(0, 0.6, 1))
	for k in 9: m.ball(V(-0.29 + 0.062 * k, 0.872, 0.245 + 0.006 * sin(k * 3.0)), V(0.026, 0.017, 0.021) * m.r(0.9, 1.12), Color("eee8da").darkened(m.r(0, 0.10)), MB.STONE, 10, 6)
	_lamp(m, V(0.0, 1.002, 0.09), 1.0)
	for q in [[-0.26, 0.10, 0.16], [-0.17, 0.05, 0.10], [0.20, 0.06, 0.13], [0.29, 0.10, 0.20], [-0.40, 0.06, 0.08], [0.42, 0.07, 0.09]]: Relics.candle(m, V(q[0], 0.846, q[1]), q[2], 0.030, true)
	for k in 5: _ship(m, V(-0.42 + 0.21 * k, 1.462, 0.09 + 0.02 * (k % 2)), 0.80 + 0.12 * sin(k * 2.0), [RED, Color("e0d6bc"), BLUE, Color("e0d6bc"), Color("c99a3c")][k])
	for k in 9:      # a string of shells from side to side under the bow
		var t := (k + 0.5) / 9.0; var p := V(lerpf(-0.60, 0.60, t), 2.02 - 0.20 * sin(PI * t), 0.36); _scallop(m, T(p + V(0, -0.05, 0.02), V(0, 0, m.r(-0.25, 0.25))), 0.060, [SHELLC, Color("dcae98"), Color("c9c0cc")][k % 3])
	Wares.cord(m, range(15).map(func(i): var t: float = i / 14.0; return V(lerpf(-0.64, 0.64, t), 2.03 - 0.20 * sin(PI * t), 0.355)), 0.010)
	# before it: flat stones, more lights, floats with a mark on each, an oar, flowers in a jug
	for k in 7: var a := lerpf(-0.2, PI + 0.2, k / 6.0); m.rock(V(cos(a) * 0.62, 0.0, 0.62 + sin(a) * 0.16), V(m.r(0.17, 0.24), 0.055, m.r(0.13, 0.18)), Color("8c887c"), 7, 2)
	for q in [[-0.50, 0.66, 0.14], [-0.36, 0.74, 0.09], [0.34, 0.76, 0.11], [0.52, 0.66, 0.17], [0.06, 0.80, 0.08]]: Relics.candle(m, V(q[0], 0.045, q[1]), q[2], 0.036, true)
	for q in [[-0.76, 0.12, 0.40, 0.105, 0], [-0.86, 0.10, 0.58, 0.085, 1], [0.80, 0.11, 0.46, 0.095, 1], [-0.70, 0.27, 0.44, 0.080, 1]]: _float(m, V(q[0], q[1], q[2]), q[3], RED if q[4] else BLUE)
	m.tube([V(0.96, 0.0, 0.40), V(0.86, 1.10, 0.16), V(0.78, 1.95, -0.02)], [0.024, 0.026, 0.024], Color("a08a68"), MB.WOOD, 9); Wares.plate(m, T(V(0.755, 2.20, -0.075), V(-0.20, 0.0, 0.085)), [Vector2(-0.030, -0.28), Vector2(0.030, -0.28), Vector2(0.075, 0.02), Vector2(0.070, 0.24), Vector2(0, 0.29), Vector2(-0.070, 0.24), Vector2(-0.075, 0.02)], 0.024, Color("a08a68"))
	Wares.jar(m, V(0.20, 0.03, 0.66), 0.55, Color("7f9aa0"))
	for k in 12: var a := k * 2.4; var top := V(0.20 + cos(a) * 0.10, 0.46 + 0.04 * sin(k * 5.0), 0.66 + sin(a) * 0.08); m.tube([V(0.20, 0.24, 0.66), top], [0.005, 0.004], Color("6f8240"), MB.STRAW, 4); for e in 6: var b := TAU * e / 6.0; m.leaf(top, V(cos(b) * 0.040, 0.012, sin(b) * 0.040), V(-sin(b), 0, cos(b)) * 0.014, [Color("e9a3a8"), Color("f0e8d8"), Color("b7a2d0")][k % 3], 0.0, V(0, 1, 0.3))
	Wares.foot(m, 0.86, 0.62, 12, 8)

static func _ship(m: MB, p: Vector3, s: float, sail: Color) -> void:      # whittled by a child: a hull, a stick, a rag
	Wares.shell(m, func(u: float, w: float) -> Vector3: var x := lerpf(-0.085, 0.085, w); var wide := 0.030 * pow(maxf(0.0, 1.0 - pow(absf(w * 2.0 - 1.0), 2.5)), 0.7); var a := PI + u * PI; return p + V(x, 0.040 + sin(a) * 0.036 + 0.014 * pow(absf(w * 2.0 - 1.0), 2.0), cos(a) * wide) * s, 8, 10, Color("a5865c"), MB.WOOD, Vector2(0.1, 0.2), p + V(0, 0.06, 0) * s); m.ball(p + V(0, 0.036, 0) * s, V(0.070, 0.004, 0.022) * s, Color("8a6d48"), MB.WOOD, 10, 3)
	m.tube([p + V(0.01, 0.03, 0) * s, p + V(0.01, 0.20, 0) * s], [0.005 * s, 0.004 * s], Color("7a6244"), MB.WOOD, 5); m.sheet(func(u: float, v: float) -> Vector3: return p + V(0.008 - 0.080 * u * (1.0 - v * 0.97), 0.070 + 0.118 * v, 0.016 * sin(PI * u) * (1.0 - v)) * s, 4, 5, sail, MB.CLOTH, Vector2(0.1, 0.1), V(0, 0, 1))

## The bones of a ship older than the village. Her stem stands up out of the sand like a neck; the children say she was looking for somebody.
static func _wreck(m: MB) -> void:
	var L := 2.75; var keel := func(t: float) -> Vector3: return V(lerpf(-L, L, t), -0.16 + 0.10 * pow(absf(t - 0.45) * 2.0, 3.0), 0.0)
	var wood := func(k := 0.0) -> Color: return TAR.lerp(DRIFT, m.r(0.25, 0.85)).darkened(k)
	m.tube(range(17).map(func(i): return keel.call(i / 16.0)), range(17).map(func(_i): return Vector2(0.12, 0.15)), TAR, MB.WOOD, 9, 0.06)
	var stem := smooth([V(2.40, -0.12, 0), V(2.95, 0.35, 0), V(3.18, 1.10, 0), V(3.22, 1.85, 0), V(3.06, 2.35, 0), V(2.80, 2.52, 0), V(2.64, 2.38, 0)], 26)      # the stem and the curl at its end
	m.tube(stem, range(27).map(func(i): return Vector2(0.088, 0.150) * lerpf(1.0, 0.55, i / 26.0) * (1.0 + 0.05 * sin(i * 2.1))), range(27).map(func(i): return TAR.lerp(DRIFT, 0.35 + 0.5 * smoothstep(3, 20, i))), MB.WOOD, 12, 0.04, V(0, 0, 1))
	for k in 7: var p: Vector3 = stem[8 + k * 2]; for g: float in [-1.0, 1.0]: Wares.pip(m, p + V(0, 0, g * 0.085), V(0, 0, g), 0.018, Color("6e4a35"))
	var hull := func(t: float, a: float) -> Vector3:      # a: 0 at the keel, 1 at the gunwale
		var w := 0.98 * pow(maxf(0.0, 1.0 - pow(absf(t - 0.42) * 1.85, 2.6)), 0.55); var q := a * PI * 0.54; return keel.call(t) + V(0.0, 1.22 * (1.0 - cos(q)) + 0.12, w * sin(q))
	for k in 11:      # her ribs; the storm side is lower and broken
		var t := 0.09 + 0.083 * k; for g: float in [-1.0, 1.0]:
			var far: float = ([0.55, 0.9, 1.0, 0.72, 1.0, 1.0, 0.86, 1.0, 0.95, 0.6, 0.9][k] if g < 0 else [0.42, 0.52, 0.30, 0.66, 0.46, 0.25, 0.62, 0.55, 0.36, 0.60, 0.5][k]); var n := 9; var pts := []; for i in n + 1: var p: Vector3 = hull.call(t, far * i / n); pts.append(V(p.x + 0.02 * sin(i + k), p.y, p.z * g))
			var c: Color = wood.call(); m.tube(pts, range(n + 1).map(func(i): return Vector2(0.060, 0.074) * lerpf(1.10, 0.66, float(i) / n)), range(n + 1).map(func(i): return c.lerp(WEED.darkened(0.2), 0.7 * smoothstep(0.42, 0.10, (pts[i] as Vector3).y))), MB.WOOD, 8, 0.05, V(1, 0, 0))
			if far < 0.95: var e: Vector3 = pts[n]; var d: Vector3 = (pts[n] - pts[n - 1]).normalized(); for s in 4: m.tube([e - d * 0.03, e + d * m.r(0.07, 0.20) + V(m.r(-0.03, 0.03), 0, 0)], [0.024, 0.002], c.lightened(0.12), MB.WOOD, 4)
	for q in [[0.20, 0.12, 0.78, -1.0], [0.36, 0.10, 0.92, -1.0], [0.52, 0.28, 0.70, -1.0], [0.68, 0.34, 0.95, -1.0], [0.84, 0.52, 0.93, -1.0], [0.22, 0.20, 0.62, 1.0], [0.38, 0.48, 0.90, 1.0]]:      # the planks that still hold
		var c: Color = wood.call(0.05); m.sheet(func(u: float, v: float) -> Vector3: var t := lerpf(q[1], q[2] + 0.02 * sin(v * 11.0), u); var p: Vector3 = hull.call(t, q[0] + (v - 0.5) * 0.135); var n := V(0, 0.35, 1).normalized(); p += n * (0.072 + 0.012 * v); return V(p.x, p.y, p.z * q[3]), 22, 3, func(u: float, v: float) -> Color: return c.darkened(0.25 * float(v < 0.1) + 0.12 * float(int(u * 22.0) % 6 == 0)).lerp(WEED, 0.5 * float(q[0] < 0.25) * (0.5 + 0.5 * sin(u * 31.0))), MB.WOOD, Vector2(2.5, 0.2), V(0, 0.2, q[3]))
	m.board(V(-0.55, 0.62, -0.80), V(-0.45, 0.30, 0.52), 0.20, 0.050, wood.call()); m.board(V(1.02, 0.70, -0.84), V(1.10, 0.60, 0.30), 0.18, 0.050, wood.call())
	Wares.trunk(m, V(-0.62, 0.10, 0.10), V(-1.15, 1.55, -0.12), 0.115, 0.085, DRIFT, MB.WOOD, 12, 0.03); for s in 7: m.tube([V(-1.15, 1.52, -0.12) + V(m.r(-0.06, 0.06), 0, m.r(-0.06, 0.06)), V(-1.20, m.r(1.66, 1.88), -0.13) + V(m.r(-0.07, 0.07), 0, m.r(-0.07, 0.07))], [0.026, 0.003], DRIFT.lightened(0.10), MB.WOOD, 4)      # the stump of her mast
	m.sheet(func(u: float, v: float) -> Vector3: var x := lerpf(-1.06, -0.10, u); return V(x, 1.30 - 0.62 * u - (0.36 + 0.10 * sin(u * 23.0) * float(v > 0.9)) * v, -0.10 + 0.16 * sin(v * 3.0 + u * 5.0) * v), 16, 8, func(u: float, v: float) -> Color: return SAIL.darkened(0.12 * float(int(u * 16.0) % 5 == 0) + 0.15 * v), MB.CLOTH, Vector2(0.9, 0.5), V(0, 0.2, 1)); Wares.cord(m, smooth([V(-1.12, 1.40, -0.10), V(-0.60, 0.98, -0.06), V(-0.08, 0.68, -0.08), V(0.24, 0.50, -0.60)], 12), 0.015)
	for k in 6: Relics.shield(m, T(hull.call(0.30 + 0.10 * k, 0.93) * V(1, 1, -1) + V(0, 0.0, -0.10), V(0.25, PI, 0)), 0.17, [RED, BLUE, Color("c0b290")][k % 3], true) if k in [1, 2, 4] else null
	for k in 44: var t := m.r(0.08, 0.95); var g := -1.0 if k % 3 else 1.0; var p: Vector3 = hull.call(t, m.r(0.05, 0.42)); m.ball(V(p.x, p.y, (p.z + 0.075) * g), V(0.022, 0.016, 0.022) * m.r(0.8, 1.6), Color("cfc8ba").darkened(m.r(0, 0.25)), MB.STONE, 6, 4)      # barnacles
	for k in 9: var t := m.r(0.1, 0.9); var p: Vector3 = hull.call(t, m.r(0.35, 0.60)) * V(1, 1, -1 if k % 2 else 1); var d := m.r(0.16, 0.34); for e in 3: m.tube([p, p + V(m.r(-0.03, 0.03), -d * 0.5, signf(p.z) * 0.07), p + V(m.r(-0.06, 0.06), -d, signf(p.z) * 0.06)], [Vector2(0.018, 0.004), Vector2(0.022, 0.004), Vector2(0.006, 0.002)], WEED.lerp(Color("7a6a34"), m.r(0, 0.7)), MB.LEATHER, 5)
	m.ball(V(-0.1, -0.12, 0.0), V(2.55, 0.26, 0.86), Color("c3ad82"), MB.CLOTH, 30, 7)      # sand drifted into her
	for k in 12: var a := m.r(0, TAU); var p := V(cos(a) * 2.5, 0.0, sin(a) * 1.0); _scallop(m, T(p + V(0, 0.03, 0), V(-1.2, m.r(0, TAU), 0)), 0.045, SHELLC)
