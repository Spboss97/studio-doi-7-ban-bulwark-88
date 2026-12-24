extends RefCounted
## Things that only the first land has (the village of ash): what the fire left of a roof and of a wine press, and the names of the children in the orchard it went round. world.gd finds them by their names, as those of vat_c10.gd.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c01_roof": ["old", Vector2(3.5, 0.75), Vector2.ZERO, [[Vector3(-0.55, 0.55, 0.55), Color("ff6a26"), 1.7, 4.4, true]], 0],
	"c01_press": ["old", Vector2(1.75, 1.2), Vector2.ZERO, [], 0],
	"c01_cider": ["low", Vector2(1.75, 1.2), Vector2.ZERO, [], 0],
	"c01_names": ["low", Vector2(2.7, 0.4), Vector2.ZERO, [], 0]}
const CHAR := Color("2a2421"); const SOOT := Color("463a33"); const TIMBER := Color("84684a"); const EMBER := Color("ff6a20"); const SCRAPED := Color("d9c096"); const REDCORD := Color("a5392c"); const APPLE := Color("b83428"); const GREENISH := Color("a8a440"); const IRON := Color("55565c")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func _solid(m: MB) -> void:      # leaves and blades leave alpha at nought, and that would shine
	for i in m.c.size(): if m.c[i].a < 0.02: m.c[i].a = 1.0

static func make(kind: String, i: int) -> Array:
	var m := MB.new(100 + i * 23 + kind.length())
	match kind:
		"c01_roof": _roof(m, i)
		"c01_press": _press(m, true)
		"c01_cider": _press(m, false)
		"c01_names": _names(m, i)
	_solid(m); return [m]

## A beam that burnt from b to a: charcoal in cushions at a, still timber at b; embers in its cracks. hot: how far up it still glows.
static func _burnt(m: MB, a: Vector3, b: Vector3, r: float, hot := 0.35, sound := 0.75) -> void:
	var L := a.distance_to(b); var d := (b - a) / L; var x := (Vector3.UP if absf(d.y) < 0.8 else Vector3.RIGHT).cross(d).normalized(); var y := d.cross(x); var nv := maxi(9, int(L / 0.055)); var nu := 24; var o := m.r(0, 40); var tip := m.r(0.05, 0.12) / L
	var cell := func(u: float, w: float) -> Vector2:      # how deep the crack is here; how near to its middle
		var q := w * L / 0.105 + 0.35 * sin(floorf(u * 8.0) * 5.1 + o); var e := minf(absf(fposmod(q, 1.0) - 0.5) * 2.0, 1.0); var g := absf(fposmod(u * 8.0 + 0.12 * sin(q * 2.0), 1.0) - 0.5) * 2.0; return Vector2(maxf(smoothstep(0.62, 1.0, e), smoothstep(0.70, 1.0, g)), sin(floorf(q) * 3.7 + floorf(u * 8.0) * 9.1 + o))
	Wares.shell(m, func(u: float, w: float) -> Vector3:
		var t := u * TAU; var c := cos(t); var s := sin(t); var sq := 1.0 / pow(pow(absf(c), 5.0) + pow(absf(s), 5.0), 0.2); var eaten := 1.0 - smoothstep(0.0, sound, w); var k: Vector2 = cell.call(u, w); var rr := r * lerpf(sq, 0.90, eaten * 0.8) * (1.0 - 0.30 * eaten) * (1.0 - 0.13 * k.x * smoothstep(0.02, 0.4, eaten)) * (0.25 + 0.75 * smoothstep(0.0, tip * 1.6, w + 0.02 * sin(t * 5.0 + o)))
		return a.lerp(b, w) + (x * c + y * s) * rr, nu, nv, func(u: float, w: float) -> Color:
			var eaten := 1.0 - smoothstep(0.0, sound, w); var k: Vector2 = cell.call(u, w); var c := TIMBER.lerp(SOOT, smoothstep(0.0, 0.35, eaten)).lerp(CHAR, smoothstep(0.25, 0.7, eaten)).darkened(0.10 * k.y); c = c.lerp(Color("8d8680"), 0.32 * smoothstep(0.5, 1.0, eaten) * maxf(k.y, 0.0) * (1.0 - k.x))
			return Props.glow(EMBER.lerp(Color("ffb04a"), maxf(k.y, 0.0)), 0.85) if k.x > 0.55 and w < hot * (0.75 + 0.35 * k.y) else c, MB.WOOD, Vector2(TAU * r, L), (a + b) / 2)
	Wares.ends(m, b + d * 0.002, d, r * 0.98, Wares.CUT.darkened(0.30), 14)

static func _slate(m: MB, p: Vector3, e: Vector3, s := 1.0) -> void: var c := Color("5e6068").lerp(Color("6e5a50"), m.r(0, 0.8)); var w := 0.11 * s; var h := 0.17 * s; Wares.plate(m, T(p, e), [Vector2(-w, -h + m.r(0, 0.05)), Vector2(m.r(-0.03, 0.03), -h), Vector2(w, -h + m.r(0, 0.09)), Vector2(w, h * m.r(0.5, 1.0)), Vector2(w * 0.4, h), Vector2(-w, h * m.r(0.7, 1.0))], 0.020, c, MB.STONE)

## The roof of the cellar came down with its middle truss: the tie beam lies across, one rafter still leans on the king post, the other broke. The horseshoe over the door kept its place, upside up.
static func _roof(m: MB, s: int) -> void:
	var foot := V(-1.62, 0.16, 0.10); var end := V(1.66, 0.34, -0.02); var peak := V(-0.06, 2.06, -0.24)
	_burnt(m, V(-0.35, 0.22, 0.08), end + V(0.10, 0.02, 0), 0.125, 0.30, 0.55); _burnt(m, V(-0.18, 0.24, 0.09), foot + V(-0.12, 0, 0), 0.125, 0.42, 0.85)
	_burnt(m, peak + V(0.02, 0.20, -0.03), V(0.02, 0.30, 0.02), 0.095, 0.10, 0.9)
	_burnt(m, peak + V(0.14, 0.12, -0.02), V(1.72, 0.42, -0.10), 0.100, 0.0, 0.40)      # the rafter that held
	_burnt(m, V(-0.72, 1.36, -0.16), V(-1.74, 0.24, 0.02), 0.100, 0.30, 0.9)      # the one that broke
	for k in 7: var q := V(-0.72, 1.36, -0.16) + V(m.r(-0.05, 0.05), m.r(-0.04, 0.05), m.r(-0.05, 0.05)); m.tube([q, q + V(m.r(0.04, 0.10), m.r(0.10, 0.24), m.r(-0.03, 0.03))], [0.022, 0.003], CHAR.lerp(TIMBER, m.r(0, 0.5)), MB.WOOD, 5)
	_burnt(m, V(-0.10, 1.02, -0.12), V(0.92, 1.12, -0.16), 0.062, 0.0, 0.5); _burnt(m, V(-0.62, 0.10, 0.46), V(-0.58, 1.40, -0.36), 0.060, 0.55, 1.1)
	# purlins that slid down over it, laths still nailed on, slates still hanging from them
	for q in [[V(0.28, 0.10, 0.52), V(1.44, 1.02, -0.32), 0.052], [V(1.88, 0.08, 0.36), V(0.62, 1.52, -0.30), 0.048], [V(-1.90, 0.06, 0.38), V(-0.42, 0.56, 0.26), 0.055]]: _burnt(m, q[0], q[1], q[2], 0.35, 0.8)
	var on := func(u: float, w: float) -> Vector3: return (peak + V(0.14, 0.12, -0.02)).lerp(V(1.72, 0.42, -0.10), u) + V(0.05, 0.10, 0.02) + V(0.02, -0.03, 1) * w * 0.62
	for k in 5:
		var u := 0.16 + 0.17 * k; var far_: float = [0.42, 0.9, 0.62, 1.0, 0.75][(k + s) % 5]; m.board(on.call(u, -0.42), on.call(u + m.r(-0.01, 0.01), far_), 0.065, 0.024, SOOT.lerp(TIMBER, m.r(0, 0.7)).darkened(m.r(0, 0.2)), V(0.7, 0.7, 0))
		for e in 4: if m.r(0, 1) > 0.18 and -0.32 + e * 0.27 < far_: _slate(m, on.call(u + 0.065, -0.30 + e * 0.27) + V(0.024, 0.045, 0), V(-PI / 2 + m.r(-0.10, 0.10), 0, 0) + V(0, 0, 0), 1.0)
	for k in 15: var a := m.r(0, TAU); _slate(m, V(0.55 + cos(a) * m.r(0.2, 1.25), 0.035 + m.r(0, 0.03), 0.28 + sin(a) * m.r(0.05, 0.34)), V(-PI / 2 + m.r(-0.25, 0.25), m.r(-0.2, 0.2), m.r(0, TAU)), m.r(0.7, 1.0))
	# the horseshoe on the tie beam
	m.tube(range(13).map(func(i): var a := lerpf(-0.25 * PI, 1.25 * PI, i / 12.0) + PI; return V(0.98 + cos(a) * 0.105, 0.33 + sin(a) * 0.125, 0.205)), range(13).map(func(i): return Vector2(0.024, 0.011) * (1.0 - 0.3 * absf(i - 6) / 6.0)), Color("8a8078"), MB.METAL, 7, 0.0, V(1, 0, 0))
	for g: float in [-1.0, 1.0]: Wares.pip(m, V(0.98 + g * 0.09, 0.30, 0.214), V(0, 0, 1), 0.012)
	for k in 26:      # charcoal and embers under the broken middle
		var a := m.r(0, TAU); var q := m.r(0, 1); var p := V(-0.45 + cos(a) * q * 0.85, 0.02, 0.26 + sin(a) * q * 0.30); var g := m.r(0.03, 0.085); var hot := k % 4 == 0; Wares.rock(m, p, V(g, g * 0.7, g), Props.glow(EMBER, 0.75) if hot else CHAR.lerp(Color("77706a"), m.r(0, 0.5)), 0, MB.WOOD)
	m.ball(V(-0.45, -0.05, 0.26), V(0.95, 0.10, 0.40), Color("6b6560"), MB.STONE, 18, 6); Wares.foot(m, 1.75, 0.46, 7, 10)

## The press of the village. In the cellar the fire has been at it and its basket has burst; in the orchard it still gives cider.
static func _press(m: MB, burnt: bool) -> void:
	var W := (SOOT.lerp(TIMBER, 0.22) if burnt else TIMBER); var wood := func() -> Color: return m.shade(W, 0.16)
	Relics.block(m, Transform3D(Basis.IDENTITY, V(0, 0.12, 0)), V(1.50, 0.26, 1.06), Color("77726a") if not burnt else Color("5e5a56"), 4)      # its bed: a stone with a channel, and the mouth of it to the front
	for q in [[0.66, 0.255, 0.030], [0.575, 0.268, 0.022]]: m.tube(range(33).map(func(i): var a: float = TAU * i / 32.0; return V(cos(a) * q[0] * 0.82, q[1], sin(a) * q[0] * 0.70)), range(33).map(func(_i): return q[2]), Color("6a655e") if burnt else Color("8a857b"), MB.STONE, 7)
	m.tube([V(0, 0.262, 0.40), V(0, 0.252, 0.54), V(0, 0.225, 0.64)], [Vector2(0.075, 0.030), Vector2(0.065, 0.028), Vector2(0.055, 0.024)], Color("7c766c"), MB.STONE, 9)
	var juice := Color("5a1a2c") if burnt else Color("d8952c")
	m.tube([V(0, 0.274, 0.38), V(0, 0.268, 0.55), V(0, 0.244, 0.655)], [Vector2(0.040, 0.010), Vector2(0.034, 0.010), Vector2(0.020, 0.008)], juice, MB.METAL, 7)
	for g: float in [-1.0, 1.0]:
		Mason.beam(m, V(g * 0.68, 0.0, -0.02), V(g * 0.68, 2.16, -0.02), 0.19, 0.19, wood.call(), V(0, 0, 1), true); Mason.beam(m, V(g * 0.68, 0.20, 0.46), V(g * 0.68, 0.92, 0.06), 0.10, 0.09, wood.call()); Mason.beam(m, V(g * 0.68, 0.20, -0.48), V(g * 0.68, 0.92, -0.10), 0.10, 0.09, wood.call())
		Mason.beam(m, V(g * 0.68, 0.07, -0.60), V(g * 0.68, 0.07, 0.60), 0.17, 0.14, wood.call())
		Wares.hoop(m, V(g * 0.68, 1.62, -0.02), 0.142, 0.045, IRON, 4, 0.008); m.box(T(V(g * 0.68, 2.21, -0.02)), V(0.25, 0.05, 0.25), wood.call(), MB.WOOD, 0.012)
	Mason.beam(m, V(-0.92, 1.92, -0.02), V(0.92, 1.92, -0.02), 0.26, 0.28, wood.call(), Vector3.UP, true); m.box(T(V(0, 1.75, -0.02)), V(0.42, 0.10, 0.27), wood.call(), MB.WOOD, 0.014)
	# the great screw, its nut in the beam, the head with the bar through it, the plate under it
	var low := 0.98; var turns := 9.0; Wares.shell(m, func(u: float, w: float) -> Vector3: var y := lerpf(low + 0.22, 2.42, w); var f := fposmod((y - low) * turns / 1.2 - u, 1.0); var r := 0.066 + 0.026 * smoothstep(0.0, 0.32, minf(f, 1.0 - f)); var a := u * TAU; return V(cos(a) * r, y, sin(a) * r - 0.02), 16, 78, func(u: float, w: float) -> Color: var y := lerpf(low + 0.22, 2.42, w); var f := fposmod((y - low) * turns / 1.2 - u, 1.0); return W.lightened(0.10).darkened(0.35 * (1.0 - smoothstep(0.0, 0.3, minf(f, 1.0 - f)))), MB.WOOD, Vector2(0.5, 1.2), V(0, 1.8, -0.02))
	Wares.turned(m, V(0, 0, -0.02), [Vector2(0.005, 2.47), Vector2(0.06, 2.46), Vector2(0.085, 2.42), Vector2(0.075, 2.39)], W, MB.WOOD, 14)
	Wares.turned(m, V(0, 0, -0.02), [Vector2(0.10, low + 0.02), Vector2(0.125, low + 0.05), Vector2(0.13, low + 0.20), Vector2(0.115, low + 0.24), Vector2(0.06, low + 0.25)], wood.call(), MB.WOOD, 16); Wares.hoop(m, V(0, low + 0.075, -0.02), 0.128, 0.030, IRON, 16, 0.007); Wares.hoop(m, V(0, low + 0.185, -0.02), 0.128, 0.030, IRON, 16, 0.007)
	var bar := T(V(0, low + 0.13, -0.02), V(0, 0.52, 0.03)); m.tube([bar * V(-0.86, 0, 0), bar * V(-0.80, 0, 0), bar * V(0.0, 0, 0), bar * V(0.80, 0, 0), bar * V(0.86, 0, 0)], [0.030, 0.036, 0.042, 0.036, 0.030], W.lightened(0.12), MB.WOOD, 11, 0.03)
	Wares.turned(m, V(0, 0, -0.02), [Vector2(0.01, low - 0.10), Vector2(0.385, low - 0.10), Vector2(0.395, low - 0.08), Vector2(0.395, low - 0.03), Vector2(0.385, low - 0.02), Vector2(0.30, low - 0.015), Vector2(0.13, low + 0.03), Vector2(0.02, low + 0.03)], wood.call(), MB.WOOD, 26)
	# the basket: staves with gaps between them, held by three hoops; what is in it shows through
	var n := 22; var pulp := Color("46162a") if burnt else Color("b07a3a")
	for k in n:
		var a := TAU * (k + 0.5) / n; var gone := burnt and k in [3, 4, 5, 6]; var c := V(cos(a), 0, sin(a)); var top := (0.48 + 0.10 * sin(k * 5.0) if gone else 0.86); var out := 0.09 if gone else 0.0
		m.board(V(0, 0.27, -0.02) + c * 0.455, V(0, top, -0.02) + c * (0.462 + out), 0.092, 0.030, wood.call().darkened(0.45 if gone else 0.0), c)
	for y: float in [0.34, 0.575, 0.80]:
		if burnt and y > 0.5: m.tube(range(24).map(func(i): var a: float = lerpf(1.95, TAU + 0.55, i / 23.0); return V(cos(a) * 0.486, y - (0.10 * float(i in [0, 23])), sin(a) * 0.486 - 0.02)), range(24).map(func(_i): return Vector2(0.007, 0.022)), Color("6a4a38"), MB.METAL, 6, 0.0, V(0, 0, 1))
		else: Wares.hoop(m, V(0, y, -0.02), 0.486, 0.044, IRON, 30, 0.008)
	Wares.turned(m, V(0, 0, -0.02), [Vector2(0.435, 0.27), Vector2(0.430, 0.55), Vector2(0.425, 0.74), Vector2(0.39, 0.78), Vector2(0.01, 0.79)] if not burnt else [Vector2(0.435, 0.27), Vector2(0.420, 0.42), Vector2(0.36, 0.50), Vector2(0.18, 0.57), Vector2(0.01, 0.58)], pulp, MB.CLOTH, 26, 0.03)
	if burnt:      # the wine that ran out dried on the stones; charred ends smoulder no more
		for q in [[V(0.40, 0.012, 0.66), V(0.42, 0.010, 0.22)], [V(0.12, 0.010, 0.82), V(0.24, 0.010, 0.16)]]: m.ball(q[0], q[1], Color("3a1220"), MB.METAL, 18, 4)
		for k in 7: var p := V(m.r(0.15, 0.85), 0.03, m.r(0.52, 0.86)); m.board(p, p + V(m.r(-0.24, 0.24), 0.02, m.r(-0.12, 0.12)), 0.085, 0.026, CHAR.lerp(SOOT, m.r(0, 1)))
		for k in 24: var a := m.r(0, TAU); var q := m.r(0, 0.30); m.ball(V(0.30 + cos(a) * q, 0.285, 0.36 + sin(a) * q * 0.35), V(0.028, 0.026, 0.028), Color("3c1a34").lightened(m.r(0, 0.14)), MB.SKIN, 7, 5)
		m.at = T(V(-0.42, 0.115, 0.76), V(PI / 2, 0.5, 0)); Wares.bucket(m, Vector3.ZERO, 0.85); m.at = Transform3D.IDENTITY
	else:
		Wares.bucket(m, V(0, 0.0, 0.72), 0.80); m.ball(V(0, 0.150, 0.72), V(0.095, 0.010, 0.095), juice, MB.METAL, 14, 4); m.tube([V(0, 0.236, 0.655), V(0, 0.20, 0.685), V(0, 0.15, 0.695)], [0.011, 0.007, 0.006], juice.lightened(0.15), MB.METAL, 6)
		for k in 30: var a := k * 2.4; var q := 0.040 * sqrt(k * 1.5); _apple(m, V(cos(a) * q * 1.45, 0.80 + 0.03 * sin(k * 3.0), sin(a) * q * 1.45 - 0.02), 0.052, k)
		_basket(m, V(-0.36, 0, 0.78), 0.9)
		for q in [V(0.42, 0.05, 0.74), V(0.56, 0.05, 0.64), V(0.33, 0.05, 0.90)]: _apple(m, q, 0.052, int(q.x * 40))
	Wares.foot(m, 0.95, 0.68, 11, 6)

static func _apple(m: MB, p: Vector3, r: float, k: int) -> void:
	var e := Basis.from_euler(V(m.r(-0.7, 0.7), m.r(0, TAU), m.r(-0.7, 0.7))); var c := APPLE.lerp(GREENISH, [0.0, 0.25, 0.7, 0.12][k % 4]); m.tube([-0.80, -0.97, -0.72, -0.2, 0.35, 0.80, 0.94, 0.78].map(func(y): return p + e * V(0, y * r * 0.92, 0)), [0.10, 0.42, 0.78, 1.0, 1.02, 0.72, 0.36, 0.04].map(func(q): return q * r), [c.lerp(GREENISH, 0.5), c, c, c.lightened(0.05), c.lightened(0.10), c.lerp(GREENISH, 0.35), c.lerp(GREENISH, 0.6), Color("5a4a2a")], MB.SKIN, 11, 0.0, e * Vector3.RIGHT, false); m.tube([p + e * V(0, r * 0.72, 0), p + e * V(r * 0.22, r * 1.28, 0)], [r * 0.07, r * 0.09], Color("4a3524"), MB.BARK, 4)

static func _basket(m: MB, p: Vector3, s: float) -> void:      # of split willow, heaped with apples
	var n := 20; Wares.shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; var q := (0.165 + 0.055 * w + 0.010 * sin(u * n * PI * 2.0 / 2.0 + floorf(w * 9.0) * PI)) * s; return p + V(cos(a) * q, w * 0.23 * s, sin(a) * q), 40, 9, func(u: float, w: float) -> Color: return Color("a27c48").darkened(0.30 * float(sin(u * n * PI + floorf(w * 9.0) * PI) < 0.0)), MB.STRAW, Vector2(1.4, 0.3), p)
	m.tube(range(21).map(func(i): var a: float = TAU * i / 20.0; return p + V(cos(a) * 0.225, 0.235, sin(a) * 0.225) * s), range(21).map(func(_i): return 0.017 * s), Color("8a6636"), MB.STRAW, 7); m.tube(range(13).map(func(i): var a: float = PI * i / 12.0; return p + V(cos(a) * 0.22, 0.235 + sin(a) * 0.21, 0) * s), range(13).map(func(_i): return 0.013 * s), Color("8a6636"), MB.STRAW, 6)
	for k in 15: var a := k * 2.4; var q := 0.048 * sqrt(k * 1.0); _apple(m, p + V(cos(a) * q, 0.245 - q * 0.22 + 0.02 * float(k < 4), sin(a) * q) * s, 0.050 * s, k)

## The rack by the last tree of the row: for every child of the village an apple tree, for every tree a board with a name. From one peg nothing hangs: its cord is cut, and pale shavings lie below.
static func _names(m: MB, s: int) -> void:
	for g: float in [-1.0, 1.0]:
		Mason.beam(m, V(g * 1.20, -0.2, 0), V(g * 1.17, 1.78, 0), 0.125, 0.125, m.shade(TIMBER), V(0, 0, 1), true); Mason.beam(m, V(g * 1.20, 0.05, 0.0), V(g * 0.90, 0.02, 0.0), 0.10, 0.08, m.shade(TIMBER)); Mason.beam(m, V(g * 1.17, 1.32, 0), V(g * 0.86, 1.70, 0), 0.070, 0.070, m.shade(TIMBER))
	Mason.beam(m, V(-1.36, 1.74, 0), V(1.36, 1.74, 0), 0.11, 0.12, TIMBER.lightened(0.05), Vector3.UP, true); Mason.beam(m, V(-1.18, 1.03, 0), V(1.18, 1.05, 0), 0.075, 0.080, m.shade(TIMBER))
	for side: float in [-1.0, 1.0]:      # a little roof of shingles over it, so that the rain leaves the names alone
		for row in (2 if side > 0 else 3): for k in 15: var x := -1.42 + 0.203 * k + 0.10 * (row % 2) + m.r(-0.012, 0.012); var up := 2.07 - 0.115 * row; var z := side * (0.030 + 0.125 * row); Wares.plate(m, T(V(x, up - 0.045, z + side * 0.050), V(-side * (PI / 2 - 0.74) if side > 0 else PI / 2 - 0.74, 0, m.r(-0.04, 0.04))), [Vector2(-0.094, -0.12), Vector2(0.0, -0.130 + m.r(0, 0.02)), Vector2(0.094, -0.12), Vector2(0.090, 0.115), Vector2(-0.090, 0.115)], 0.020, Color("7e6a50").lerp(Color("8c8a7c"), m.r(0, 0.8)).darkened(m.r(0, 0.22)))
	m.tube([V(-1.46, 2.085, 0), V(0, 2.075, 0), V(1.46, 2.085, 0)], [0.036, 0.034, 0.036], Color("6e5a42"), MB.WOOD, 9, 0.04)
	for g: float in [-1.0, 1.0]: Mason.beam(m, V(g * 1.18, 1.78, 0), V(g * 1.18, 2.05, 0), 0.08, 0.08, m.shade(TIMBER))
	var hues := [Color("b0402f"), Color("3f6a7c"), Color("7c8a3a"), Color("c98f34"), Color("8a4a6a"), Color("4a6a48")]
	for row in 2: for k in 8:
		var x := -0.98 + 0.28 * k; var y: float = [1.675, 0.985][row]; var none := row == 1 and k == 7; var z := 0.075
		m.tube([V(x, y, 0.03), V(x, y + 0.012, 0.105)], [0.014, 0.017], Color("5a4632"), MB.WOOD, 7)
		if none: Wares.cord(m, [V(x - 0.012, y + 0.018, z), V(x - 0.030, y - 0.06, z), V(x - 0.022, y - 0.13, z + 0.01)], 0.008, REDCORD); Wares.cord(m, [V(x + 0.012, y + 0.018, z), V(x + 0.024, y - 0.05, z), V(x + 0.034, y - 0.085, z + 0.01)], 0.008, REDCORD); continue
		var tilt := m.r(-0.07, 0.07); var h := m.r(0.180, 0.215); var w := m.r(0.098, 0.112); var c := y - 0.155 - h; var t := T(V(x, c, z + 0.01), V(0.02, m.r(-0.12, 0.12), tilt)); var tone := Color("b28a58").lerp(Color("8a745a"), m.r(0, 0.9))
		for g: float in [-1.0, 1.0]: Wares.cord(m, [V(x, y + 0.026, z), V(x + g * 0.018, y - 0.02, z), t * V(g * w * 0.55, h * 0.92, 0.012)], 0.008, REDCORD)
		Wares.plate(m, t, [Vector2(-w, -h * 0.90), Vector2(-w * 0.55, -h), Vector2(w * 0.55, -h), Vector2(w, -h * 0.90), Vector2(w, h * 0.72), Vector2(w * 0.5, h), Vector2(-w * 0.5, h), Vector2(-w, h * 0.72)], 0.028, tone); var hue: Color = hues[(k * 5 + row * 3 + s) % 6]
		m.ball(t * V(0, h * 0.40, 0.016), V(w * 0.50, w * 0.48, 0.010), hue, MB.CLOTH, 14, 5, t.basis); m.leaf(t * V(0.004, h * 0.40 + w * 0.40, 0.024), t.basis * V(0.050, 0.030, 0), t.basis * V(-0.010, 0.017, 0), Color("4f6a2e"), 0.0, t.basis.z)      # an apple painted on it, each its own
		for row_ in 2: for e in 4: m.box(T(t * V((e - 1.5) * w * 0.38, -h * (0.18 + 0.34 * row_), 0.016), t.basis.get_euler() + V(0, 0, m.r(-0.5, 0.5))), V(m.r(0.006, 0.009), m.r(0.030, 0.052), 0.006), Color("33251a"), MB.WOOD, 0.001); if e % 2 == row_: m.box(T(t * V((e - 1.5) * w * 0.38, -h * (0.18 + 0.34 * row_) + 0.012, 0.016), t.basis.get_euler()), V(0.030, 0.007, 0.006), Color("33251a"), MB.WOOD, 0.001)
	for k in 30: var a := m.r(0, TAU); var q := m.r(0.0, 0.24); var p := V(0.98 + cos(a) * q, 0.022, 0.26 + sin(a) * q * 0.7); var d := V(cos(a * 3), 0, sin(a * 3)); m.tube([p, p + d * 0.022 + V(0, 0.026, 0), p + d * 0.052 + V(0, 0.020, 0), p + d * 0.050 + V(0, 0.002, 0)], [Vector2(0.012, 0.002), Vector2(0.014, 0.002), Vector2(0.012, 0.002), Vector2(0.006, 0.002)], SCRAPED.darkened(m.r(0, 0.12)), MB.CLOTH, 5)
	_basket(m, V(-0.72, 0, 0.36), 1.05); for q in [V(-0.38, 0.045, 0.42), V(-0.46, 0.045, 0.24), V(-0.98, 0.045, 0.44)]: _apple(m, q, 0.052, int(q.x * 30 + 90))
	for k in 34:      # blossom wound round the posts
		var g := -1.0 if k % 2 else 1.0; var y := 0.25 + 1.35 * k / 34.0; var a := y * 7.0; var p := V(g * 1.185 + cos(a) * 0.088, y, sin(a) * 0.088); if k > 1: Wares.cord(m, [p, V(g * 1.185 + cos(a + 0.28) * 0.090, y + 0.040, sin(a + 0.28) * 0.090), V(g * 1.185 + cos(a + 0.56) * 0.088, y + 0.080, sin(a + 0.56) * 0.088)], 0.009, Color("5e6a34"))
		for e in 5: var b := TAU * e / 5.0; var out := V(cos(a), 0.2, sin(a)); var sd := out.cross(Vector3.UP).normalized(); m.leaf(p + out * 0.012, (sd * cos(b) + Vector3.UP * sin(b)) * 0.042, (Vector3.UP * cos(b) - sd * sin(b)) * 0.017, Color("f1dcdc") if k % 3 else Color("e2b2b4"), 0.0, out)
	Wares.foot(m, 1.34, 0.24, 12, 7)
