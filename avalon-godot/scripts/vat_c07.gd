extends RefCounted
## Things that only the seventh land has (the city that fell: its gate, its armoury). world.gd finds them by their names: c07_NAME lives in vat_c07.gd.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c07_winch": ["clean", Vector2(2.5, 1.5), Vector2(0, -0.1), [], 0],
	"c07_crest": ["clean", Vector2(2.3, 1.5), Vector2(0, 0.05), [], 0],
	"c07_armour": ["clean", Vector2(0.62, 0), Vector2.ZERO, [], 0]}
const OAK := Color("6b4f36"); const OLD := Color("83735d"); const IRON := Color("43454a"); const RUST := Color("6e4a34"); const STONE := Color("a39b8b"); const GOLD := Color("c29a4e"); const STEEL := Color("8b929b")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(700 + i * 23 + kind.length())
	match kind:
		"c07_winch": _winch(m, i)
		"c07_crest": _crest(m, i)
		"c07_armour": _armour(m, i)
	return [m]

static func iron(m: MB, p: Vector3) -> Color: return IRON.lerp(RUST, 0.8 * smoothstep(-0.1, 0.55, Relics.nz(p * 3.7 + V(3, 0, 0)))) * m.r(0.94, 1.06)
static func chain(m: MB, pts: Array, s: float) -> void: (load("res://scripts/vat_c06.gd") as GDScript).chain(m, pts, s)

## The windlass of the drawbridge with its chain still on the drum, and the portcullis it once held, broken through in the middle.
static func _winch(m: MB, s: int) -> void:
	for sg: float in [-1.0, 1.0]:      # two frames of oak on a sill
		var x := sg * 0.78; m.box(T(V(x, 0.07, 0.10)), V(0.20, 0.16, 1.10), OAK.lerp(OLD, 0.3), MB.WOOD, 0.02)
		for e: float in [-1.0, 1.0]: m.board(V(x, 0.10, 0.10 + e * 0.44), V(x, 1.02, 0.10 + e * 0.07), 0.15, 0.13, OAK.lerp(OLD, m.r(0.1, 0.6)), V(1, 0, 0)); Wares.pip(m, V(x + sg * 0.07, 0.24, 0.10 + e * 0.37), V(sg, 0, 0), 0.020, IRON)
		m.box(T(V(x, 0.92, 0.10)), V(0.17, 0.22, 0.34), OAK.darkened(0.15), MB.WOOD, 0.02); var strap := []; for k in 9: var a := PI * k / 8.0; strap.append(V(x + sg * 0.092, 0.88 + 0.15 * sin(a), 0.10 + 0.15 * cos(a)))
		m.tube(strap, strap.map(func(_q): return Vector2(0.010, 0.026)), iron(m, V(x, 1, 0)), MB.METAL, 5, 0.0, V(1, 0, 0))
	var y := 0.90; var z := 0.10; m.tube([V(-1.16, y, z), V(1.16, y, z)], [0.048, 0.048], iron(m, V(0, 1, 0)), MB.METAL, 9)
	m.tube(range(9).map(func(k): return V(-0.62 + 0.155 * k, y, z)), range(9).map(func(k): return 0.205 if k in [0, 8] else 0.170 + 0.006 * (k % 2)), OAK.lerp(OLD, 0.45), MB.WOOD, 16, 0.04); for x: float in [-0.60, 0.60]: m.tube([V(x - 0.03, y, z), V(x + 0.03, y, z)], [0.212, 0.212], iron(m, V(x, 0, 0)), MB.METAL, 16)
	var wound := []; for k in 61: var a := TAU * k / 10.0; wound.append(V(-0.34 + 0.0108 * k, y + 0.215 * cos(a), z + 0.215 * sin(a)))      # six turns of chain
	wound.append(V(0.32, 0.42, 0.42)); wound.append(V(0.36, 0.05, 0.62)); wound.append(V(0.75, 0.035, 0.86)); wound.append(V(0.62, 0.035, 1.02)); wound.append(V(0.20, 0.035, 0.92)); chain(m, wound, 0.115)
	for sg: float in [-1.0, 1.0]:      # a wheel of spokes at each end; one spoke has snapped
		var x := sg * 1.06; m.tube([V(x - 0.06, y, z), V(x + 0.06, y, z)], [0.105, 0.105], OAK.darkened(0.1), MB.WOOD, 12); for h: float in [-0.055, 0.055]: m.tube([V(x + h - 0.012, y, z), V(x + h + 0.012, y, z)], [0.112, 0.112], iron(m, V(x, h * 9, 1)), MB.METAL, 12)
		for k in 6:
			var a := TAU * k / 6.0 + 0.25 * sg; var d := V(0, cos(a), sin(a)); var L := 0.30 if k == 4 and sg > 0 else 0.66; m.tube([V(x, y, z) + d * 0.08, V(x, y, z) + d * 0.35, V(x, y, z) + d * (L - 0.06), V(x, y, z) + d * L], [0.030, 0.024, 0.026, 0.017 if L > 0.5 else 0.005], OAK.lerp(OLD, m.r(0.2, 0.7)), MB.WOOD, 7, 0.05)
	# the portcullis leans on what is left of the gatehouse
	for q in [[-0.95, 0.24, -0.74, 0.62, 0.48], [0.25, 0.20, -0.80, 0.80, 0.42], [1.02, 0.17, -0.72, 0.44, 0.34], [-0.55, 0.62, -0.86, 0.60, 0.34], [0.55, 0.54, -0.88, 0.52, 0.30]]: Relics.block(m, T(V(q[0], q[1], q[2]), V(0, m.r(-0.12, 0.12), m.r(-0.05, 0.05))), V(q[3], q[4], 0.42), STONE.lerp(Props.DARKS, m.r(0.0, 0.5)), 5, 0.014, 0.04)
	var o := T(V(-0.08, 0.02, -0.30), V(-0.36, 0.0, -0.10 + 0.14 * s)); m.at = o
	for k in 7:
		var x := -0.96 + 0.32 * k; var top := 1.92 if k not in [3, 4] else 1.10 + 0.22 * (k - 3); var bar := OAK.lerp(OLD, m.r(0.3, 0.9)); m.box(T(V(x, top / 2 + 0.10, 0)), V(0.095, top, 0.075), bar, MB.WOOD, 0.012)
		if k in [3, 4]: for j in 4: m.tube([V(x - 0.03 + 0.02 * j, top + 0.06, 0.01 * (j % 2)), V(x - 0.035 + 0.024 * j, top + 0.12 + m.r(0.06, 0.20), 0.0)], [0.018, 0.002], Color("b39a72"), MB.WOOD, 4)
		Wares.turned(m, V(x, -0.12, 0), [Vector2(0.0, 0.0), Vector2(0.030, 0.09), Vector2(0.058, 0.18), Vector2(0.058, 0.30), Vector2(0.050, 0.31)], iron(m, V(x, 0, 2)), MB.METAL, 7)      # shod with iron points
	for j in 5:
		var yy := 0.42 + 0.36 * j; var spans := [[-1.04, 1.04]] if j < 2 else [[-1.04, -0.10 - 0.06 * (j % 2)], [0.42 + 0.08 * (j % 2), 1.04]]
		for sp in spans: m.box(T(V((sp[0] + sp[1]) / 2, yy, 0.062), V(0, 0, m.r(-0.02, 0.02))), V(sp[1] - sp[0], 0.085, 0.050), OAK.lerp(OLD, m.r(0.2, 0.8)), MB.WOOD, 0.010)
		for k in 7: var x := -0.96 + 0.32 * k; if spans.any(func(sp): return x > sp[0] and x < sp[1]): m.ball(V(x, yy, 0.092), V(0.026, 0.026, 0.016), iron(m, V(x, yy, 0)), MB.METAL, 7, 4)
	m.at = Transform3D.IDENTITY; m.board(V(0.52, 0.05, 0.60), V(-0.42, 0.045, 0.78), 0.09, 0.06, OAK.lerp(OLD, 0.5)); m.board(V(-0.95, 0.04, 0.72), V(-0.62, 0.05, 0.40), 0.08, 0.05, OLD)
	for k in 9: m.rock(V(m.r(-1.2, 1.2), 0.02, m.r(-0.6, -0.3) if k % 2 else m.r(0.6, 0.85)), V(0.12, 0.08, 0.10) * m.r(0.5, 1.4), STONE, 6, 1)
	Wares.foot(m, 1.15, 0.65, 16, 12)

## How high the carving stands at x, y of the arms of the city: a bell under a crown, between two boughs of laurel, on a shield 1.9 wide and 2.2 high.
static func _low(x: float) -> float: return -0.10 - 1.0 * sqrt(maxf(0.0, 1.0 - x * x / 0.9025))
static func _carved(x: float, y: float) -> Vector2:      # height, and which paint: 0 the field, 1 gold
	var ax := absf(x); var edge := minf(minf(0.95 - ax, 1.10 - y), (y - _low(x)) * 0.8); if edge < 0.10: return Vector2(0.055 * smoothstep(0.0, 0.03, edge) * smoothstep(0.115, 0.085, edge) + 0.01, 1.0)
	var h := 0.0; var t := (y + 0.52) / 0.72
	if t > -0.06 and t < 1.05: var w := lerpf(0.21, 0.135, smoothstep(0.35, 0.9, t)) + 0.17 * pow(1.0 - clampf(t, 0, 1), 3.0) - 0.135 * smoothstep(0.86, 1.05, t); h = maxf(h, 0.085 * sqrt(clampf((w - ax) / maxf(w, 0.02), 0, 1)) + (0.012 if absf(t - 0.12) < 0.03 or absf(t - 0.70) < 0.03 else 0.0) if ax < w else 0.0)
	h = maxf(h, 0.07 * sqrt(maxf(0.0, 1.0 - (x * x + pow(y + 0.62, 2)) / 0.0049)))      # its clapper
	if y > 0.36 and y < 0.86 and ax < 0.42: var peak := 0.50 + 0.26 * maxf(0.0, 1.0 - absf(fposmod(x + 0.14, 0.28) - 0.14) / 0.12); h = maxf(h, (0.075 if y < 0.48 else 0.055) * smoothstep(0.0, 0.025, peak - y) * smoothstep(0.42, 0.40, ax)); h = maxf(h, 0.07 * sqrt(maxf(0.0, 1.0 - (pow(fposmod(x + 0.14, 0.28) - 0.14, 2) + pow(y - 0.78, 2)) / 0.0016)))
	if ax > 0.38 and y < 0.36:
		for k in 7:
			var a := -1.25 + k * 0.27; var c := Vector2(cos(a) * 0.60, sin(a) * 0.66 - 0.02); var sd := 1.0 if k % 2 else -1.0; var d := Vector2(ax, y) - c - Vector2(cos(a), sin(a)) * 0.05 * sd; var u := Vector2(-sin(a) + 0.5 * sd * cos(a), cos(a) + 0.5 * sd * sin(a)).normalized(); var p := d.dot(u) / 0.125; var q := d.dot(Vector2(-u.y, u.x)) / 0.045; h = maxf(h, 0.055 * sqrt(maxf(0.0, 1.0 - p * p - q * q)))
	return Vector2(h, 1.0 if h > 0.012 else 0.0)

static func _near(x: float, y: float) -> float:      # 0 where a carved edge is close by
	var far := 0.06
	for d in [Vector2(0.03, 0), Vector2(-0.03, 0), Vector2(0, 0.03), Vector2(0, -0.03)]: if _carved(x + d.x, y + d.y).x > 0.012: far = 0.0
	return far

## The arms that stood over the gate. They fell with it and broke in two: the upper half leans on the rubble, the point lies before it.
static func _crest(m: MB, s: int) -> void:
	var tear := func(x: float) -> float: return maxf(-0.50 + 0.16 * x * (1.0 if s % 2 == 0 else -1.0) + 0.07 * Relics.nz(V(x * 4.0, 2, s)) + 0.03 * Relics.nz(V(x * 13.0, 5, s)), _low(x) + 0.02)
	var hue := func(x: float, y: float, k: Vector2) -> Color:
		var c := STONE.lerp(Color("756f64"), 0.45 * smoothstep(-0.4, 0.6, Relics.nz(V(x * 2.2, y * 2.2, 3 + s)))); var chip := Relics.nz(V(x * 7.0 + 7, y * 7.0, s)) + 0.6 * Relics.nz(V(x * 19.0, y * 19.0, s))
		if k.y > 0.5: c = c.lerp(GOLD.darkened(0.30), 0.66 * smoothstep(0.55, 0.20, chip))      # the gilding holds, but for the chips
		else: c = c.lerp(Color("6f3a34"), 0.42 * smoothstep(0.05, 0.02, _near(x, y)) + 0.16 * smoothstep(0.2, 0.6, chip))      # of the red ground only what lies in the corners of the carving
		return c * (0.62 + 0.50 * smoothstep(0.0, 0.05, k.x))
	for piece in 2:
		var wide := 1.898 - 0.33 * piece      # the ends of the lower half have crumbled
		m.at = T(V(0.02, 0.86, -0.16), V(-0.66, 0.10, 0.06)) if piece == 0 else T(V(0.20, 0.27, 0.62), V(-1.22, -0.32, 0.0))
		var lo := (func(x: float) -> float: return tear.call(x)) if piece == 0 else (func(x: float) -> float: return _low(x)); var hi := (func(_x: float) -> float: return 1.10) if piece == 0 else (func(x: float) -> float: return tear.call(x)); var nu := 84; var nv := 72 if piece == 0 else 24
		m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * wide; var y := lerpf(lo.call(x), hi.call(x), v); return V(x, y + 0.45 * piece, _carved(x, y).x - 0.012 * maxf(0.0, Relics.nz(V(x * 6, y * 6, 1)))), nu, nv, func(u: float, v: float) -> Color: var x := (u - 0.5) * wide; var y := lerpf(lo.call(x), hi.call(x), v); return hue.call(x, y, _carved(x, y)), MB.STONE, Vector2(1.9, 1.6), V(0, 0, 1))
		var rim := []
		for k in 29: var x := (k / 28.0 - 0.5) * wide; rim.append(V(x, lo.call(x) + 0.45 * piece, 0))
		for k in 29: var x := (0.5 - k / 28.0) * wide; rim.append(V(x, hi.call(x) + 0.45 * piece, 0))
		var mid := V(0, 0.35 if piece == 0 else -0.30, 0)
		for k in rim.size(): var a: Vector3 = rim[k]; var b: Vector3 = rim[(k + 1) % rim.size()]; if a.distance_to(b) > 0.002: m.face([a, b, b - V(0, 0, 0.24), a - V(0, 0, 0.24)], ((a + b) / 2 - mid) * V(1, 1, 0), m.shade(STONE.darkened(0.12), 0.05), MB.STONE, [Vector2(k * 0.07, 0), Vector2(k * 0.07 + 0.07, 0), Vector2(k * 0.07 + 0.07, 0.24), Vector2(k * 0.07, 0.24)])
		if piece == 0: m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * wide; return V(x, lerpf(lo.call(x), hi.call(x), v), -0.24), 8, 2, STONE.darkened(0.25), MB.STONE, Vector2.ONE, V(0, 0, -1))
	m.at = Transform3D.IDENTITY
	for q in [[-0.62, 0.22, -0.62, 0.70, 0.44, 0.5], [0.30, 0.26, -0.66, 0.86, 0.52, 0.5], [0.92, 0.16, -0.40, 0.42, 0.32, 0.4], [-0.98, 0.14, -0.10, 0.34, 0.28, 0.36], [-0.15, 0.64, -0.78, 0.66, 0.30, 0.4]]: Relics.block(m, T(V(q[0], q[1], q[2]), V(m.r(-0.08, 0.08), m.r(-0.3, 0.3), m.r(-0.08, 0.08))), V(q[3], q[4], q[5]), STONE.lerp(Props.DARKS, m.r(0.1, 0.6)), 6, 0.016, 0.045)
	for k in 12: var a := m.r(-0.2, PI + 0.2); m.rock(V(cos(a) * m.r(1.05, 1.25), 0.02, 0.45 + sin(a) * m.r(0.85, 1.05)), V(0.13, 0.09, 0.11) * m.r(0.5, 1.5), STONE, 7, 1)
	Relics.foot(m, 1.12, 26, false)

## A suit on its stand, as it was left on the last evening. Nobody came back for it. Three kinds: whole, without its helmet, fallen askew.
static func _armour(m: MB, s: int) -> void:
	var how := s % 3; var cloth: Color = [Color("7a2f2c"), Color("33486a"), Color("5a5a34")][how]; var lean := T(Vector3.ZERO, V(0, 0, 0)) if how < 2 else T(V(0.04, 0, 0), V(0.05, 0.2, -0.16))
	for k in 2: var a := PI / 4 + PI / 2 * k; m.board(V(cos(a), 0.10, sin(a)) * V(0.40, 0.5, 0.40), V(-cos(a), 0.10, -sin(a)) * V(0.40, 0.5, 0.40), 0.10, 0.08, OAK.lerp(OLD, 0.4))
	m.at = lean; m.tube([V(0, 0.05, 0), V(0.01, 0.8, 0), V(0, 1.62, 0)], [0.045, 0.040, 0.036], OAK, MB.WOOD, 7, 0.06); m.tube([V(-0.38, 1.33, 0), V(0, 1.36, 0), V(0.38, 1.33, 0)], [0.028, 0.036, 0.028], OAK, MB.WOOD, 7, 0.05)
	var steel := func(p: Vector3) -> Color: return STEEL.lerp(RUST, 0.85 * smoothstep(0.05, 0.6, Relics.nz(p * 4.2 + V(s * 5, 0, 0)))).darkened(0.15 * maxf(0.0, Relics.nz(p * 9.0)))
	# breast and back: a waist, a deep chest with a ridge down the middle, a hollow for the neck
	var prof := [[0.86, 0.175, 0.135], [0.90, 0.170, 0.130], [0.98, 0.180, 0.150], [1.08, 0.205, 0.180], [1.18, 0.222, 0.190], [1.28, 0.220, 0.172], [1.36, 0.190, 0.140], [1.41, 0.130, 0.105], [1.42, 0.100, 0.090]]
	var trunk_ := func(i: int, j: int) -> Vector3: var a := TAU * j / 32.0; var P: Array = prof[i]; var rz: float = P[2] * (1.0 + 0.16 * exp(-pow((a - PI / 2) / 0.22, 2))); return V(cos(a) * P[1], P[0] - 0.03 * float(i == 8) * maxf(0.0, sin(a)), sin(a) * rz)
	Relics.skin(m, 8, 32, trunk_, func(i: int, j: int) -> Color: var p: Vector3 = trunk_.call(i, j); return (steel.call(p) as Color) * (1.18 if i in [0, 8] else 1.0), MB.METAL)
	var neck := []; var waist := []; for j in 33: neck.append(trunk_.call(8, j % 32)); waist.append(trunk_.call(1, j % 32) * V(1.02, 1, 1.02))
	m.tube(neck, neck.map(func(_q): return 0.013), GOLD.lerp(RUST, 0.3), MB.METAL, 6, 0.0, V(0, 1, 0), false); m.tube(waist, waist.map(func(_q): return Vector2(0.012, 0.030)), Color("4b3423"), MB.LEATHER, 6, 0.0, V(0, 1, 0), false); m.box(T(V(0.02, 0.90, 0.165)), V(0.062, 0.058, 0.018), GOLD, MB.METAL, 0.008)
	m.tube([V(0, 1.40, 0.02), V(0, 1.415, 0.02)], [0.095, 0.02], Color("141210"), MB.LEATHER, 12)      # nobody inside
	for k in 4:      # the skirt of hoops
		var y := 0.845 - 0.058 * k; Wares.turned(m, V(0, y - 0.066, 0), [Vector2(0.198 + 0.018 * k, 0.0), Vector2(0.205 + 0.018 * k, 0.004), Vector2(0.186 + 0.018 * k, 0.074)], func(u: float, w: float) -> Color: return (steel.call(V(cos(u * TAU), y, sin(u * TAU)) * V(0.3, 1, 0.3)) as Color) * (1.15 if w < 0.4 else 0.92), MB.METAL, 26)
	m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * 0.24 * (1.0 + 0.35 * v); return V(x, 0.885 - 0.62 * v * (1.0 - 0.10 * absf(sin(u * 11.0 + s)) * v), 0.185 + 0.085 * v - 0.05 * v * v + 0.020 * sin(u * 15.0) * v), 12, 14, func(u: float, v: float) -> Color: var c := cloth if absf(u - 0.5) < 0.40 else GOLD.darkened(0.2); return c.darkened(0.30 * smoothstep(0.4, 1.0, v) + 0.12 * absf(sin(u * 15.0))), MB.CLOTH, Vector2(0.4, 1), V(0, 0, 1))
	for q in [[0.0, 0.0, 0.0, 0.052], [0.0, -0.065, 0.006, 0.026]]: m.ball(V(q[0], 0.62 + q[1], 0.248 + q[2]), V(q[3], q[3] * 1.2, 0.006), GOLD, MB.CLOTH, 9, 6)      # the bell of the city, sewn on
	for sg: float in [-1.0, 1.0]:
		if how == 2 and sg > 0: continue      # this shoulder lies on the ground
		_sleeve(m, T(V(sg * 0.285, 1.335, 0), V(0.10, 0, sg * 0.10)), sg, steel)
	if how != 1: Relics.helm(m, T(V(0, 1.60, 0.0), V(0.10 if how == 0 else 0.35, 0.12, -0.06 - 0.12 * float(how == 2))), 1.25, STEEL.lerp(RUST, 0.15)); _plume(m, V(0, 1.80, -0.03), cloth)
	else: m.ball(V(0, 1.63, 0), V(0.048, 0.048, 0.048), OAK.lightened(0.1), MB.WOOD, 9, 6)
	m.at = Transform3D.IDENTITY; var web := func(a: Vector3, b: Vector3) -> void: m.tube(range(5).map(func(k): return a.lerp(b, k / 4.0) - V(0, 0.045 * sin(PI * k / 4.0), 0)), [0.0022, 0.0022, 0.0022, 0.0022, 0.0022], Color("c9c6bd"), MB.CLOTH, 3)
	for k in 5: web.call(V(0.12 + 0.03 * k, 1.50 - 0.07 * k, 0.03), V(0.33, 1.32 - 0.13 * k, 0.05)); web.call(V(0.20 + 0.025 * k, 1.47 - 0.05 * k, 0.03), V(0.24 + 0.02 * k, 1.36 - 0.10 * k, 0.05))
	Relics.shield(m, T(V(-0.36, 0.30, 0.26), V(1.18, 0.42, 0.10)), 0.31, cloth, how != 0); Relics.blade_(m, T(V(0.40, 1.02, 0.18), V(PI + 0.16, 0.3, -0.10)), 0.86, 0.034, STEEL, Color("3b2a20"), GOLD)
	if how == 1: Relics.helm(m, T(V(0.30, 0.12, 0.42), V(0.2, 0.5, 1.35)), 1.2, STEEL.lerp(RUST, 0.3))
	if how == 2: _sleeve(m, T(V(0.42, 0.12, 0.34), V(1.3, 0.6, 1.2)), 1.0, steel)
	Wares.foot(m, 0.42, 0.40, 9, 7)

static func _sleeve(m: MB, t: Transform3D, sg: float, steel: Callable) -> void:      # shoulder in three lames, upper arm, elbow, forearm, an empty glove; hangs down from the origin
	var o := m.at; m.at = o * t
	for k in 3: m.sheet(func(u: float, v: float) -> Vector3: var a := lerpf(-1.75, 1.75, u); var b := lerpf(0.15, 1.05, v) + 0.30 * k; var r := 0.108 + 0.004 * k; return V(sg * cos(a) * sin(b) * r * 0.95, cos(b) * r - 0.030 * k, sin(a) * sin(b) * r * 1.1), 14, 4, func(u: float, v: float) -> Color: return (steel.call(t.origin + V(u, v + k, 0)) as Color) * (1.2 if v > 0.9 else 1.0), MB.METAL, Vector2.ONE, V(sg, 0.6, 0))
	m.tube([V(0, -0.02, 0), V(sg * 0.01, -0.12, 0), V(sg * 0.012, -0.21, 0.005)], [0.052, 0.056, 0.048], steel.call(t.origin), MB.METAL, 11); m.ball(V(sg * 0.014, -0.245, 0.006), V(0.056, 0.050, 0.060), (steel.call(t.origin * 2.0) as Color).lightened(0.08), MB.METAL, 11, 8); m.ball(V(sg * 0.068, -0.245, 0.0), V(0.012, 0.045, 0.045), GOLD.lerp(RUST, 0.3), MB.METAL, 8, 5)
	m.tube([V(sg * 0.012, -0.28, 0.012), V(sg * 0.008, -0.38, 0.03), V(0, -0.47, 0.045)], [0.047, 0.052, 0.038], steel.call(t.origin * 1.5), MB.METAL, 11); m.tube([V(0, -0.455, 0.045), V(0, -0.475, 0.048), V(0, -0.53, 0.058)], [0.056, 0.052, 0.040], steel.call(t.origin * 1.2), MB.METAL, 11)
	for k in 4: var x := (k - 1.5) * 0.019; m.tube([V(x, -0.53, 0.062), V(x * 1.1, -0.575, 0.078), V(x * 1.1, -0.61, 0.074)], [0.0115, 0.0105, 0.008], IRON, MB.METAL, 5)
	m.at = o

static func _plume(m: MB, p: Vector3, col: Color) -> void:
	for k in 15: var a := m.r(-0.35, 0.35); var h := m.r(0.10, 0.17); m.tube([p, p + V(a * 0.10, h, -0.03), p + V(a * 0.26, h * 0.95, -0.13), p + V(a * 0.36, h * 0.35, -0.23)], [0.006, 0.012, 0.010, 0.002], m.shade(col.lightened(0.10), 0.2), MB.CLOTH, 4)
