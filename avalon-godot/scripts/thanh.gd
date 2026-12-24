class_name Thanh
extends RefCounted
## The three walled cities that lie between the chapters: Thành Đồng Hoen (founders: red-brown stone, green copper, bronze), Thành Cờ Trắng (soldiers and those who fled: grey stone, white flags), Thành Bạc Cuối Đường (white stone, silver roofs, a bell that is silent).
## Walls, gates, towers and what stands on their squares. One set of forms; which city it is, and so its stone, metal and flag, is known by the seed of the map (tuyen/map_thanh_ve.py). Shops and town houses are in pho.gd.

const FIRE := Color("ffb45c")
# as in haven.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"tuong_thanh": ["old", Vector2(4.0, 1.25), Vector2.ZERO, [], 0], "tuong_thap": ["old", Vector2(4.0, 0.5), Vector2.ZERO, [], 0], "tru_thap": ["old", Vector2(0.44, 0), Vector2.ZERO, [], 0],
	"cong_thanh": ["old", Vector2.ZERO, Vector2.ZERO, [[Vector3(0, 2.5, 1.35), FIRE, 2.3, 6.0, false]], 0], "chan_cong": ["old", Vector2(2.2, 2.1), Vector2.ZERO, [], 0],
	"thap_goc": ["old", Vector2(1.66, 0), Vector2.ZERO, [], 0], "thap_chuong": ["tall", Vector2(3.1, 3.1), Vector2.ZERO, [[Vector3(0, 1.9, 2.0), FIRE, 1.5, 4.6, false]], 0],
	"dinh_thu": ["tall", Vector2(8.8, 5.0), Vector2(0, 0.2), [[Vector3(0, 1.9, 3.3), FIRE, 2.4, 6.5, false], [Vector3(-3.0, 1.5, 3.0), FIRE, 1.1, 3.6, false], [Vector3(3.0, 1.5, 3.0), FIRE, 1.1, 3.6, false]], 0],
	"dai_phun": ["low", Vector2(2.02, 0), Vector2.ZERO, [], 0], "tuong_dai": ["old", Vector2(1.9, 1.9), Vector2.ZERO, [], 0], "bao_cong": ["old", Vector2(3.0, 0.8), Vector2.ZERO, [[Vector3(0, 0.6, 0.75), Color("ffc87a"), 0.9, 2.8, false]], 0],
	"vong_gac": ["tall", Vector2(1.5, 1.5), Vector2.ZERO, [[Vector3(0.62, 2.0, 0.95), FIRE, 1.5, 4.4, false]], 0], "gia_vu_khi": ["low", Vector2(2.1, 0.7), Vector2.ZERO, [], 0], "co_thanh": ["clean", Vector2(0.42, 0), Vector2.ZERO, [], 0],
	"cot_den_da": ["low", Vector2(0.27, 0), Vector2.ZERO, [[Vector3(0, 2.25, 0), FIRE, 2.2, 6.0, false]], 0], "lo_duc": ["tall", Vector2(3.2, 2.5), Vector2.ZERO, [[Vector3(-0.35, 0.9, 1.7), Color("ff7a2c"), 2.6, 6.0, true]], 0], "hinh_nom": ["low", Vector2(0.34, 0), Vector2.ZERO, [], 0], "can_cong": ["low", Vector2(2.9, 0.4), Vector2.ZERO, [], 0]}
const THREE := ["tuong_thanh", "tuong_thap", "thap_goc", "co_thanh", "gia_vu_khi", "hinh_nom", "cot_den_da"]
const SMOKE := {"dinh_thu": [Vector3(-2.7, 7.4, -0.6), 0.7], "lo_duc": [Vector3(0.75, 5.3, -0.45), 1.7]}

const CITY := {3401: 0, 3702: 1, 3903: 2}; static var forced := 0      # the seeds of the three maps; forced: which city's things are made where there is no such map (gallery, tests)
static func city() -> int: return CITY.get(Land.shift, forced)
const PAL := [
	{"stone": Color("8d6350"), "trim": Color("b48f70"), "roof": Color("4c8a7a"), "metal": Color("8a6038"), "cloth": Color("7d2f22"), "sign": 0, "wood": Color("5b4231")},
	{"stone": Color("8f8b80"), "trim": Color("b7b1a2"), "roof": Color("55606e"), "metal": Color("6a6c70"), "cloth": Color("e4dfd0"), "sign": 1, "wood": Color("6a5a48")},
	{"stone": Color("bfc2c4"), "trim": Color("dcdfe2"), "roof": Color("8fa4b8"), "metal": Color("b9c2cc"), "cloth": Color("4f6f98"), "sign": 2, "wood": Color("7b7468")}]
const COPPER := Color("5f9c86")

static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var c := city(); var P: Dictionary = PAL[c]; var m := MB.new(1400 + i * 31 + c * 7 + kind.length()); var l := MB.new(1500 + i * 17 + c)
	match kind:
		"tuong_thanh": _wall(m, l, P, c, i)
		"tuong_thap": _low(m, P, i)
		"tru_thap": _post(m, P, c, i)
		"cong_thanh": _gate(m, l, P, c)
		"chan_cong": for sg: float in [-1.0, 1.0]: Mason.hewn(m, T(V(0, 0.13, sg * 0.52)), V(2.24, 0.36, 1.03), Mason.tone(m, P.stone).darkened(0.12), 0.04)
		"thap_goc": _tower(m, P, c, i)
		"thap_chuong": _belfry(m, P, c)
		"dinh_thu": _hall(m, l, P, c)
		"dai_phun": _fountain(m, P, c)
		"tuong_dai": _statue(m, P, c, i)
		"bao_cong": _honour(m, P, c, i)
		"vong_gac": _sentry(m, P, c, i)
		"gia_vu_khi": _rack(m, P, i)
		"co_thanh": _flag(m, l, P, c, i)
		"cot_den_da": _lamp(m, P, c, i)
		"lo_duc": _furnace(m, P)
		"hinh_nom": _dummy(m, i)
		"can_cong": _bar(m, P)
	if c == 2:      # the white city: its stone has no brown in it, its slates shine like old silver
		for k in m.v.size():
			if m.uv2[k].x != Mason.HEWN: continue
			var q := m.c[k]; var g := minf(q.get_luminance() * 1.10 + 0.06, 0.92); m.c[k] = q.lerp(Color(g * 0.98, g, g * 1.03), 0.78); m.c[k].a = q.a
	return [m, l]

# ---------------------------------------------------------------- parts
## A row of dressed stones along x from x0 to x1: string courses, copings, kerbs. y, z: the middle.
static func course(m: MB, x0: float, x1: float, y: float, z: float, high: float, deep: float, col: Color, step := 0.62, shown := 63) -> void:
	var x := x0
	while x < x1 - 0.01:
		var w := m.r(0.75, 1.25) * step; if x1 - x - w < step * 0.4: w = x1 - x
		Mason.hewn(m, T(V(x + w / 2, y, z), V(0, 0, m.r(-0.008, 0.008))), V(w - 0.012, high, deep + m.r(-0.02, 0.02)), Mason.tone(m, col, 0.18), minf(0.028, high * 0.18), Mason.HEWN, 0.25, shown); x += w
## Teeth of a wall along x, each with its coping. y: where they stand, z: their middle.
static func teeth(m: MB, x0: float, x1: float, y: float, z: float, n: int, deep: float, col: Color, trim: Color, hurt := 0.0, w := 0.76, tall := 0.62) -> void:
	for i in n:
		var x := lerpf(x0, x1, (i + 0.5) / n); var k := m.r(0.3, 0.6) if m.rng.randf() < hurt else 1.0
		for e: float in [-0.25, 0.25]: Mason.hewn(m, T(V(x + e * w, y + tall * 0.25 * k, z)), V(w / 2 - 0.012, tall * 0.5 * k - 0.012, deep), Mason.tone(m, col), 0.026)
		if k == 1.0: Mason.hewn(m, T(V(x, y + tall * 0.74, z)), V(w - 0.02, tall * 0.48, deep - 0.02), Mason.tone(m, col), 0.030); Mason.hewn(m, T(V(x, y + tall + 0.045, z)), V(w + 0.10, 0.10, deep + 0.11), Mason.tone(m, trim, 0.16), 0.024); Mason.hewn(m, T(V(x, y + tall + 0.12, z)), V(w - 0.10, 0.08, deep * 0.55), Mason.tone(m, trim, 0.16), 0.03)
		else: for j in 3: Mason.hewn(m, T(V(x + m.r(-0.3, 0.3), y + tall * 0.5 * k + 0.05, z + m.r(-0.08, 0.08)), V(m.r(-0.3, 0.3), m.r(0, 3), m.r(-0.3, 0.3))), V(0.18, 0.13, 0.15) * m.r(0.7, 1.2), Mason.tone(m, col), 0.03)
## The same thing in bronze or silver: what was built since vertex k becomes metal, green where rain stands and runs.
static func cast(m: MB, k: int, col: Color, green: Color, much := 0.6) -> void:
	for i in range(k, m.v.size()):
		var p := m.v[i]; var g := smoothstep(-0.25, 0.75, Relics.nz(V(p.x * 3.4, p.y * 0.9, p.z * 3.4)) + 0.35 * m.n[i].y) * much; var was := m.c[i].get_luminance(); var c := col.lerp(green, g); m.c[i] = Relics.dim(c, 0.55 + 1.0 * was); m.c[i].a = 1.0; m.uv2[i] = Vector2(MB.METAL, 0)
## A roof on four slopes over a square W wide, tile by tile.
static func pyramid(m: MB, W: float, y: float, tall: float, col: Color, knob: Color) -> void:
	var R := W / 2; var a := atan2(tall, R); var long := Vector2(R, tall).length(); var rows := maxi(5, int(long / 0.19)); var stuff := Mason.HEWN if Mason._slate(col) else MB.WOOD
	for side in 4:
		var B := T(Vector3.ZERO, V(0, side * PI / 2, 0))
		for j in rows:
			var t := (j + 0.5) / rows; var half := R * (1.0 - t) + 0.03; var x := -half
			while x < half - 0.02:
				var w := m.r(0.14, 0.24); if half - x - w < 0.08: w = half - x
				Mason.shake(m, B * T(V(x + w / 2, y + tall * t + 0.03, R * (1.0 - t) + 0.02)) * T(Vector3.ZERO, V(a - 0.07 + m.r(-0.015, 0.03), 0, m.r(-0.02, 0.02))), V(w * 0.96, 0.024, long / rows * 1.75), Mason._tile(m, col, x + side * 3.0, 1.0 - t), stuff); x += w
		m.face([B * V(-R, y - 0.02, R), B * V(R, y - 0.02, R), B * V(0, y + tall - 0.03, 0)], B.basis * V(0, 1, 1), Color("2e2620"), MB.WOOD)
		m.face([B * V(-R, y - 0.02, R), B * V(R, y - 0.02, R), B * V(0, y - 0.02, 0)], Vector3.DOWN, Color("2e2620"), MB.WOOD)
		m.tube([B * V(R + 0.03, y + 0.02, R + 0.03), B * V(0.02, y + tall + 0.02, 0.02)], [0.055, 0.045], col.darkened(0.25), MB.METAL if stuff == Mason.HEWN else MB.WOOD, 7, 0.04)
	var g := clampf(W / 2.6, 0.35, 1.0); m.tube([V(0, y + tall - 0.12 * g, 0), V(0, y + tall + 0.05 * g, 0), V(0, y + tall + 0.08 * g, 0)], [0.14 * g, 0.055 * g, 0.05 * g], knob, MB.METAL, 10); m.ball(V(0, y + tall + 0.16 * g, 0), Vector3.ONE * 0.09 * g, knob, MB.METAL, 10, 7); m.tube([V(0, y + tall + 0.22 * g, 0), V(0, y + tall + 0.70 * g, 0)], [0.024 * g, 0.006], knob, MB.METAL, 6)
## The arms of the city, on a wall that looks to +z: a disc with a bell, a sword between two boughs, an apple tree. s: its half width.
static func arms(m: MB, p: Vector3, s: float, P: Dictionary, c: int) -> void:
	var g: Color = P.metal.lightened(0.12); var at := func(x: float, y: float, z := 0.05) -> Vector3: return p + V(x * s, y * s, z)
	var line := func(q: Array, w: float) -> void: m.tube(q.map(func(e): return at.call(e[0], e[1])), q.map(func(_e): return w * s), g, MB.METAL, 7)
	m.tube([p + V(0, 0, -0.05), p + V(0, 0, 0.02), p + V(0, 0, 0.035)], [s * 1.08, s * 1.08, s * 1.0], P.trim.darkened(0.12), Mason.HEWN, 28); var ring := range(29).map(func(i: int): return p + V(cos(TAU * i / 28.0) * s, sin(TAU * i / 28.0) * s, 0.04)); m.tube(ring, ring.map(func(_q): return s * 0.075), P.trim.lightened(0.05), Mason.HEWN, 7, 0.0, V(0, 0, 1), false)
	match c:
		0:
			var q := [[0.02, 0.60], [0.16, 0.54], [0.24, 0.30], [0.30, -0.08], [0.42, -0.34], [0.50, -0.42]]; var n := q.size()
			for i in n - 1: m.face([at.call(-q[i][0], q[i][1], 0.09), at.call(q[i][0], q[i][1], 0.09), at.call(q[i + 1][0], q[i + 1][1], 0.09), at.call(-q[i + 1][0], q[i + 1][1], 0.09)], V(0, 0, 1), g, MB.METAL)
			for sg: float in [-1.0, 1.0]: line.call(q.map(func(e): return [e[0] * sg, e[1]]), 0.055)
			line.call([[-0.54, -0.44], [0.54, -0.44]], 0.07); m.ball(at.call(0, -0.56, 0.06), Vector3.ONE * s * 0.10, g, MB.METAL, 8, 6); m.ball(at.call(0, 0.70, 0.06), Vector3.ONE * s * 0.08, g, MB.METAL, 8, 6)
		1:
			line.call([[0, 0.40], [0, -0.80]], 0.075); line.call([[-0.28, 0.40], [0.28, 0.40]], 0.055); line.call([[0, 0.40], [0, 0.70]], 0.05); m.ball(at.call(0, 0.76), Vector3.ONE * s * 0.08, g, MB.METAL, 8, 6)
			for sg: float in [-1.0, 1.0]:
				line.call(range(8).map(func(i: int): var a := lerpf(-1.4, 0.7, i / 7.0); return [sg * cos(a) * 0.66, sin(a) * 0.72]), 0.032)
				for i in 6: var a := lerpf(-1.15, 0.7, i / 5.0); for e: float in [0.14, -0.14]: m.ball(at.call(sg * cos(a) * (0.66 + e), sin(a) * (0.72 + e) + 0.06), V(0.055, 0.10, 0.03) * s, g, MB.METAL, 6, 4)
		_:
			line.call([[0, -0.72], [0.02, -0.3], [0, 0.1]], 0.085)
			for q in [[-0.42, 0.30], [0.42, 0.30], [-0.22, 0.52], [0.24, 0.52], [0, 0.62]]: line.call([[0, -0.18], [q[0] * 0.5, q[1] * 0.45], q], 0.04)
			for i in 15: var a := i * 2.4; var k := 0.145 * sqrt(i); m.ball(at.call(cos(a) * k, 0.33 + sin(a) * k * 0.75, 0.06), V(0.10, 0.08, 0.05) * s, Color("a8322a") if i % 5 == 2 else g, MB.METAL, 7, 5)
			for sg: float in [-1.0, 1.0]: line.call([[0, -0.66], [sg * 0.22, -0.78], [sg * 0.42, -0.74]], 0.045)
## A bell that hangs from p: s is its height.
static func bell(m: MB, p: Vector3, s: float, col: Color, green: float) -> void:
	var k := m.v.size(); Wares.turned(m, p, [Vector2(0.03, 0.0), Vector2(0.20, -0.03), Vector2(0.27, -0.10), Vector2(0.29, -0.22), Vector2(0.31, -0.24), Vector2(0.31, -0.27), Vector2(0.30, -0.29), Vector2(0.34, -0.56), Vector2(0.40, -0.76), Vector2(0.43, -0.78), Vector2(0.43, -0.81), Vector2(0.45, -0.84), Vector2(0.54, -0.96), Vector2(0.55, -1.0), Vector2(0.50, -1.0), Vector2(0.40, -0.80), Vector2(0.28, -0.3)].map(func(q): return q * s), col, MB.METAL, 24)
	if green > 0: cast(m, k, col, COPPER, green)
	for a: float in [0.0, PI / 2]: m.tube(range(7).map(func(i: int): var b := PI * i / 6.0; return p + V(cos(b) * 0.13 * cos(a), sin(b) * 0.16, cos(b) * 0.13 * sin(a)) * s), range(7).map(func(_i): return 0.035 * s), col.darkened(0.2), MB.METAL, 6)
	m.tube([p - V(0, 0.2, 0) * s, p - V(0, 1.02, 0) * s], [0.03 * s, 0.045 * s], Props.IRON, MB.METAL, 6); m.ball(p - V(0, 1.06, 0) * s, Vector3.ONE * 0.10 * s, Props.IRON, MB.METAL, 9, 6)
## A lantern of iron and glass that hangs from p.
static func lantern(m: MB, p: Vector3, s := 1.0) -> void:
	m.tube([p, p - V(0, 0.10, 0) * s], [0.008, 0.008], Props.IRON, MB.METAL, 5); m.tube([p - V(0, 0.10, 0) * s, p - V(0, 0.17, 0) * s, p - V(0, 0.19, 0) * s], [0.02 * s, 0.10 * s, 0.105 * s], Props.IRON, MB.METAL, 6); m.tube([p - V(0, 0.40, 0) * s, p - V(0, 0.43, 0) * s], [0.085 * s, 0.06 * s], Props.IRON, MB.METAL, 6)
	m.tube([p - V(0, 0.19, 0) * s, p - V(0, 0.40, 0) * s], [0.082 * s, 0.068 * s], Props.glow(FIRE, 0.75), MB.SKIN, 6); for i in 6: var a := TAU * i / 6.0; var d := V(cos(a), 0, sin(a)); m.tube([p + (d * 0.092 - V(0, 0.18, 0)) * s, p + (d * 0.076 - V(0, 0.41, 0)) * s], [0.008 * s, 0.008 * s], Props.IRON, MB.METAL, 4)
static func bracket(m: MB, p: Vector3, out: Vector3, long: float) -> Vector3:      # an arm of iron with a curl under it; gives back where the lantern hangs
	var e := p + out * long; m.tube([p, e + V(0, 0.03, 0)], [0.018, 0.014], Props.IRON, MB.METAL, 6); m.tube(range(8).map(func(i: int): var a := -PI / 2 + i * 0.62; return p + out * long * (0.42 + 0.30 * cos(a) * (1.0 - i * 0.07)) + V(0, -0.13 + 0.12 * sin(a) * (1.0 - i * 0.07), 0)), range(8).map(func(_i): return 0.009), Props.IRON, MB.METAL, 5); m.tube([p - V(0, 0.28, 0), p + out * long * 0.45 - V(0, 0.08, 0)], [0.012, 0.010], Props.IRON, MB.METAL, 5); return e
static func ivy(m: MB, x: float, z: float, tall: float, wide: float) -> void:      # it climbs on a flat wall that looks to +z
	for s in 5:
		var q := V(x + m.r(-wide, wide) * 0.4, 0.0, z + 0.02); var pts := [q]
		while q.y < tall * m.r(0.7, 1.0) and pts.size() < 14: q += V(m.r(-0.16, 0.16) * wide * 1.6, m.r(0.18, 0.34), 0); pts.append(q)
		m.tube(pts, pts.map(func(_e): return 0.011), Color("4c3b2b"), MB.BARK, 5)
		for e in pts: for k in 4: var d := V(m.r(-1, 1), m.r(-0.7, 0.7), 0.25).normalized(); var side := d.cross(V(0, 0, 1)).normalized(); Relics._ivy_leaf(m, e + V(m.r(-0.10, 0.10), m.r(-0.1, 0.1), 0.02), d * m.r(0.08, 0.13), side * 0.05, V(m.r(-0.2, 0.2), 0.4, 1).normalized(), Color("4f6a34").lerp(Color("8a7a3a"), m.r(0, 0.5)))

# ---------------------------------------------------------------- walls
## Four metres of the city wall along x. Its inner face looks to +z; the walk on top lies open to the eye and the teeth stand on the far side.
static func _wall(m: MB, l: MB, P: Dictionary, c: int, i: int) -> void:
	var st: Color = P.stone; var H := 3.0; var holes := [[2.0, 1.55, 0.26, 0.85]] if i == 0 else [[2.0, 0.75, 1.0, 1.75]] if i == 2 else []
	Mason.wall(m, V(-2, 0, 0), V(2, 0, 0), H, 1.1, st, 0.0, holes)
	if holes: m.box(T(V(0, 1.6, -0.15)), V(1.3, 2.1, 0.5), Color("15110f") if i == 0 else st.darkened(0.45), MB.LEATHER if i == 0 else Mason.HEWN)
	for sg: float in [-1.0, 1.0]: course(m, -2, 2, 0.16, sg * 0.56, 0.40, 0.20, st.darkened(0.14), 0.70); course(m, -2, 2, H - 0.08, sg * 0.62, 0.17, 0.26, P.trim, 0.55)
	for k in 8: Mason.hewn(m, T(V(-1.75 + 0.5 * k, H - 0.27, 0.62)), V(0.19, 0.22, 0.24), Mason.tone(m, P.trim, 0.2), 0.03)
	for k in 7: for z: float in [-0.12, 0.42]: Mason.hewn(m, T(V(-2 + 4.0 * (k + 0.5) / 7, H + 0.03 + m.r(-0.006, 0.006), z)), V(0.555, 0.07, 0.52), Mason.tone(m, st).lightened(0.06), 0.02)      # the walk
	course(m, -2, 2, H + 0.20, -0.52, 0.42, 0.34, st, 0.6); teeth(m, -2, 2, H + 0.41, -0.52, 3, 0.36, st, P.trim, [0.0, 0.34, 0.05][c]); course(m, -2, 2, H + 0.11, 0.66, 0.14, 0.17, P.trim, 0.7)
	match i:
		0:
			for sg: float in [-1.0, 1.0]: for k in 3: m.tube([V(sg * 1.2, 2.15 - 0.09 * k, 0.60), V(sg * 1.2, 2.10 - 0.09 * k, 0.67), V(sg * 1.2, 2.02 - 0.09 * k, 0.60)], [0.012, 0.014, 0.012], Props.IRON, MB.METAL, 5)
			if c != 1: ivy(m, -1.35, 0.57, 2.5, 0.75)
			else: for q in [[-1.1, 1.5, 0.3], [0.9, 2.2, -0.2], [1.3, 1.1, 0.1]]: var a := V(q[0], q[1], 0.55); var d := V(q[2], 0.35, 1).normalized(); m.tube([a - d * 0.05, a + d * 0.52], [0.009, 0.009], Props.OLD, MB.WOOD, 5); for k in 3: var n := d.cross(Vector3.UP).normalized().rotated(d, k * TAU / 3); m.face([a + d * 0.36, a + d * 0.52, a + d * 0.54 + n * 0.035, a + d * 0.39 + n * 0.035], n.cross(d), Color("d8d2c2"), MB.CLOTH)      # arrows of the last siege
		1:      # a buttress on each side of the flag of the city
			for sg: float in [-1.0, 1.0]: Mason.pier(m, sg * 1.45, 0.66, 0.0, 2.35, 0.58, 0.42, st); Mason.hewn(m, T(V(sg * 1.45, 2.42, 0.66), V(0.30, 0, 0)), V(0.68, 0.14, 0.56), Mason.tone(m, P.trim), 0.03)
			m.tube([V(-0.72, 2.62, 0.74), V(0.72, 2.62, 0.74)], [0.028, 0.028], P.wood, MB.WOOD, 7); for sg: float in [-1.0, 1.0]: m.tube([V(sg * 0.6, 2.62, 0.52), V(sg * 0.6, 2.62, 0.78)], [0.016, 0.016], Props.IRON, MB.METAL, 5); m.ball(V(sg * 0.76, 2.62, 0.74), Vector3.ONE * 0.05, P.metal, MB.METAL, 8, 6)
			Relics.banner(l, V(-0.55, 2.60, 0.76), 1.1, 1.75, P.cloth, [0.18, 0.55, 0.06][c], P.sign)
		2:      # one of the old masters in a niche; somebody has struck the name off below him
			Mason.hewn(m, T(V(0, 0.68, 0.42)), V(1.16, 0.18, 0.62), Mason.tone(m, P.trim), 0.03); var k := m.v.size(); m.at = T(V(0, 0, 0.32)); Relics.figure(m, 0.77, 0.92, P.trim.darkened(0.08), false, c == 1, 1 if c == 1 else 0); m.at = Transform3D.IDENTITY
			if c == 0: cast(m, k, P.metal, COPPER, 0.8)
			Mason.hewn(m, T(V(0, 0.42, 0.60)), V(0.86, 0.26, 0.10), P.trim, 0.02); for e in 9: m.tube([V(m.r(-0.36, 0.36), 0.42 + m.r(-0.08, 0.08), 0.655), V(m.r(-0.36, 0.36), 0.42 + m.r(-0.08, 0.08), 0.655)], [0.006, 0.004], P.trim.lightened(0.25), MB.STONE, 4)
	if c == 0: for k in 5: m.ball(V(-1.6 + 0.8 * k, H - 0.08, 0.755), V(0.055, 0.055, 0.03), COPPER if k % 2 else P.metal, MB.METAL, 8, 5)
	if c == 2: course(m, -2, 2, 1.02, 0.555, 0.07, 0.06, P.roof, 0.9)

## The low wall towards the viewer: one can look over it.
static func _low(m: MB, P: Dictionary, i: int) -> void:
	Mason.wall(m, V(-2, 0, 0), V(2, 0, 0), 0.62, 0.40, P.stone); course(m, -2, 2, 0.69, 0, 0.13, 0.52, P.trim, 0.75)
	match i:
		0: for q in [[-1.1, 0.10], [0.4, 0.13]]: Wares.jar(m, V(q[0], 0.75, 0), q[1] * 1.6, P.metal.lerp(Color("9c6a4a"), 0.5)); for k in 3: Mason.tuft(m, V(q[0] + m.r(-0.03, 0.03), 0.92 + q[1] * 0.6, m.r(-0.03, 0.03)), 0.20)
		1: ivy(m, 0.5, 0.21, 0.8, 1.0)
		2: Mason.hewn(m, T(V(0.7, 0.83, 0.02), V(0, 0.2, 0.05)), V(0.34, 0.16, 0.26), Mason.tone(m, P.stone), 0.04)
static func _post(m: MB, P: Dictionary, c: int, _i: int) -> void:
	Mason.pier(m, 0, 0, -0.08, 1.12, 0.66, 0.66, P.stone); Mason.hewn(m, T(V(0, 1.19, 0)), V(0.84, 0.15, 0.84), P.trim, 0.03); Mason.hewn(m, T(V(0, 1.30, 0)), V(0.56, 0.10, 0.56), P.trim, 0.03); var k := m.v.size(); m.ball(V(0, 1.55, 0), Vector3.ONE * 0.23, P.trim, MB.STONE, 16, 10); if c != 1: cast(m, k, P.metal, COPPER if c == 0 else P.roof, 0.6)

# ---------------------------------------------------------------- the gate
## 6.9 wide; one walks through it along z, 2.4 free in the middle. What stops feet is chan_cong: one on each side, 2.3 from the middle (map_thanh_ve.py: gate).
static func _gate(m: MB, l: MB, P: Dictionary, c: int) -> void:
	var st: Color = P.stone; var H := 4.5; Mason.wall(m, V(-2.6, 0, 0), V(2.6, 0, 0), H, 1.7, st, 0.0, [[2.6, -1.0, 2.4, 4.45]])
	for sg: float in [-1.0, 1.0]:
		m.at = T(V(sg * 2.62, 0, 0)); Mason.tower(m, 0.94, 5.1, st); m.at = Transform3D.IDENTITY      # the two round towers of the gate
		for y: float in [2.0, 3.6]: m.at = T(V(sg * 2.62, 0, 0)); Mason.glass(m, 0, y, 1.10, 0.16, 0.62, Color.BLACK, P.trim, 0.0); m.at = Transform3D.IDENTITY
		for k in 10: var a := TAU * k / 10; Mason.hewn(m, T(V(sg * 2.62 + cos(a) * 1.10, 4.98, sin(a) * 1.10), V(0, PI / 2 - a, 0)), V(0.24, 0.26, 0.26), Mason.tone(m, P.trim), 0.03)
		m.at = T(V(sg * 2.62, 0, 0)); Mason.cone(m, 1.34, 5.14, 1.9, P.roof); m.at = Transform3D.IDENTITY
		# a leaf of the door, swung back against the side of the passage
		for k in 6: Mason.hewn(m, T(V(sg * 1.16, 1.32 - 0.02 * k * k * 0.0, -0.62 + 0.19 * k)), V(0.07, 2.55 - 0.13 * maxi(0, k - 3), 0.18), P.wood.lerp(Haven.GREYWOOD, m.r(0, 0.3)), 0.012, Mason.BEAM)
		for y: float in [0.45, 1.3, 2.1]: m.box(T(V(sg * 1.115, y, -0.15)), V(0.02, 0.08, 1.12), Props.IRON, MB.METAL, 0.005); for k in 5: m.ball(V(sg * 1.10, y, -0.62 + 0.23 * k), Vector3.ONE * 0.024, Props.IRON, MB.METAL, 6, 4)
		for zz: float in [-1.0, 1.0]: course(m, sg * 2.0 - 0.75, sg * 2.0 + 0.75, 0.17, zz * 0.88, 0.42, 0.20, st.darkened(0.12), 0.5)
		lantern(m, bracket(m, V(sg * 1.72, 2.75, 0.86), V(0, 0, 1), 0.42), 1.15)
		m.tube([V(sg * 1.72, 4.18, 0.88), V(sg * 1.72, 4.18, 1.16)], [0.02, 0.02], Props.IRON, MB.METAL, 5); Relics.banner(l, V(sg * 1.72 - 0.26, 4.20, 1.12), 0.52, 1.25, P.cloth, [0.12, 0.5, 0.05][c], P.sign)
	for k in 7: var x := -1.02 + 0.34 * k; m.tube([V(x, 4.3, -0.35), V(x, 2.75, -0.35), V(x, 2.55, -0.35)], [0.030, 0.030, 0.004], Props.IRON, MB.METAL, 6)      # the grating, drawn up
	for y: float in [2.9, 3.25, 3.6]: m.box(T(V(0, y, -0.35)), V(2.3, 0.05, 0.035), Props.IRON, MB.METAL, 0.006)
	for sg: float in [-1.0, 1.0]: course(m, -1.75, 1.75, H + 0.02, sg * 0.86, 0.19, 0.34, P.trim, 0.55); teeth(m, -1.75, 1.75, H + 0.12, sg * 0.80, 3, 0.36, st, P.trim, [0.0, 0.3, 0.0][c], 0.74)
	for k in 6: Mason.hewn(m, T(V(-1.5 + 0.6 * k, H + 0.03, 0)), V(0.57, 0.08, 1.35), Mason.tone(m, st).lightened(0.05), 0.02)
	arms(m, V(0, 4.02, 0.92), 0.40, P, c)
	for k in 9: for j in 4: Mason.hewn(m, T(V(-0.96 + 0.64 * j + (0.16 if k % 2 else -0.16), -0.015 + m.r(-0.006, 0.006), -0.98 + 0.245 * k)), V(0.61, 0.10, 0.225), Mason.tone(m, st).lightened(0.08), 0.02)      # the threshold, worn by carts

# ---------------------------------------------------------------- towers
static func _tower(m: MB, P: Dictionary, c: int, i: int) -> void:
	var tall: float = [4.7, 5.0, 4.5][i]; var R := 1.36; Mason.tower(m, R, tall, P.stone)
	for y: float in [1.5, 3.2]: for k in 3: m.at = T(Vector3.ZERO, V(0, -0.9 + 0.9 * k, 0)); Mason.glass(m, 0, y, R + 0.16, 0.17, 0.66, Color("ffb050"), P.trim, 0.45 if (k + int(y) + i) % 3 == 0 else 0.0); m.at = Transform3D.IDENTITY
	for k in 16: var a := TAU * k / 16; for e in 2: Mason.hewn(m, T(V(cos(a) * (R + 0.16 + 0.12 * e), tall - 0.14 + 0.20 * e, sin(a) * (R + 0.16 + 0.12 * e)), V(0, PI / 2 - a, 0)), V(0.24, 0.19, 0.24 + 0.1 * e), Mason.tone(m, P.trim), 0.03)
	for k in 14: var a := TAU * (k + 0.5) / 14; Mason.hewn(m, T(V(cos(a) * (R + 0.26), tall + 0.27, sin(a) * (R + 0.26)), V(0, PI / 2 - a, 0)), V(0.735, 0.17, 0.46), Mason.tone(m, P.trim, 0.2), 0.03)
	for k in 9:
		var a := TAU * k / 9; if c == 1 and m.rng.randf() < 0.25: continue
		for e: float in [-0.5, 0.5]: Mason.hewn(m, T(V(cos(a) * (R + 0.26), tall + 0.61, sin(a) * (R + 0.26)), V(0, PI / 2 - a, 0)) * T(V(e * 0.36, 0, 0)), V(0.35, 0.52, 0.34), Mason.tone(m, P.stone), 0.03)
		Mason.hewn(m, T(V(cos(a) * (R + 0.26), tall + 0.92, sin(a) * (R + 0.26)), V(0, PI / 2 - a, 0)), V(0.80, 0.10, 0.44), Mason.tone(m, P.trim, 0.2), 0.024)
	m.tube([V(0, tall + 0.2, 0), V(0, tall + 0.34, 0)], [R + 0.12, R + 0.12], P.stone.darkened(0.2), Mason.HEWN, 20)
	if c == 1 and i == 1:      # burnt out in the war: a beacon stands where the roof was
		for k in 3: var a := TAU * k / 3 + 0.4; m.tube([V(cos(a) * 0.55, tall + 0.3, sin(a) * 0.55), V(cos(a) * 0.22, tall + 1.25, sin(a) * 0.22)], [0.035, 0.03], Props.IRON, MB.METAL, 6)
		m.tube([V(0, tall + 1.15, 0), V(0, tall + 1.25, 0), V(0, tall + 1.55, 0)], [0.18, 0.36, 0.46], Props.IRON, MB.METAL, 10, 0.05, Vector3.ZERO, false); for k in 9: var a := k * 2.4; m.stone(V(cos(a) * 0.09 * sqrt(k), tall + 1.45 + 0.05 * (k % 3), sin(a) * 0.09 * sqrt(k)), V(0.13, 0.11, 0.12), Props.glow(Color("ff7a2c"), 0.8) if k % 2 else Color("2a2320"), 7)
	else:
		for k in 6: var a := TAU * (k + 0.5) / 6; Mason.beam(m, V(cos(a) * 1.0, tall + 0.3, sin(a) * 1.0), V(cos(a) * 1.0, tall + 1.35, sin(a) * 1.0), 0.13, 0.13, P.wood)
		Mason.cone(m, R + 0.10, tall + 1.35, [2.3, 1.9, 2.6][i], P.roof)
	if c != 1: m.at = T(V(0, 0, 0.30)); ivy(m, 0.4, R - 0.14, 1.9, 0.55); m.at = Transform3D.IDENTITY

## The bell tower: a square shaft with a door, a belfry open on four sides. In the first city the bell is green with age; in the second only its yoke is left, the bell went into swords; in the third it hangs whole, its clapper bound in cloth.
static func _belfry(m: MB, P: Dictionary, c: int) -> void:
	var st: Color = P.stone; var W := 2.6; var H := 5.4; var h := W / 2
	for side in 4: m.at = T(Vector3.ZERO, V(0, side * PI / 2, 0)); Mason.wall(m, V(-h + 0.2, 0, h - 0.18), V(h - 0.2, 0, h - 0.18), H, 0.36, st, 0.0, [[1.1, 3.0, 0.42, 1.25]] if side in [0, 1, 3] else []); course(m, -h - 0.1, h + 0.1, 2.72, h + 0.02, 0.15, 0.24, P.trim, 0.5); course(m, -h - 0.16, h + 0.16, H + 0.05, h + 0.05, 0.20, 0.36, P.trim, 0.5); course(m, -h - 0.12, h + 0.12, 0.15, h + 0.06, 0.42, 0.20, st.darkened(0.14), 0.6)
	m.at = Transform3D.IDENTITY; m.box(T(V(0, H / 2, 0)), V(W - 0.7, H - 0.1, W - 0.7), Color("15110f"), MB.LEATHER)
	for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: Mason.pier(m, x * (h - 0.05), z * (h - 0.05), 0.0, H, 0.46, 0.46, P.trim.lerp(st, 0.45))
	Mason.door(m, 0, 0.10, h + 0.04, 0.86, 1.9, P.wood, P.trim); arms(m, V(0, 2.32, h + 0.04), 0.26, P, c); lantern(m, bracket(m, V(0.78, 2.35, h + 0.05), V(0, 0, 1), 0.36), 1.0)
	m.box(T(V(0, H + 0.10, 0)), V(W, 0.14, W), st.darkened(0.15), Mason.HEWN)
	for x: float in [-1.0, 1.0]: for z: float in [-1.0, 1.0]: Mason.pier(m, x * (h - 0.16), z * (h - 0.16), H + 0.14, H + 1.95, 0.40, 0.40, st)
	for side in 4:
		m.at = T(Vector3.ZERO, V(0, side * PI / 2, 0)); var n := 9; var r := h - 0.36
		for k in n: var a := PI * (k + 0.5) / n; Mason.hewn(m, T(V(-cos(a) * r, H + 1.35 + sin(a) * r * 0.75, h - 0.14), V(0, 0, PI / 2 - a)), V(0.36, 0.26, 0.36), Mason.tone(m, P.trim, 0.2), 0.026)
		course(m, -h + 0.02, h - 0.02, H + 2.18, h - 0.14, 0.26, 0.40, st, 0.5); course(m, -h - 0.14, h + 0.14, H + 2.38, h - 0.06, 0.15, 0.44, P.trim, 0.5)
		for k in 6: m.tube([V(-0.85 + 0.34 * k, H + 0.15, h - 0.12), V(-0.85 + 0.34 * k, H + 0.58, h - 0.12)], [0.035, 0.035], P.trim, MB.STONE, 7)
		m.board(V(-h + 0.3, H + 0.62, h - 0.12), V(h - 0.3, H + 0.62, h - 0.12), 0.16, 0.08, P.trim, Vector3.UP, Mason.HEWN)
	m.at = Transform3D.IDENTITY; Mason.beam(m, V(-h + 0.1, H + 1.62, 0), V(h - 0.1, H + 1.62, 0), 0.22, 0.24, P.wood)
	if c == 1: for x: float in [-0.2, 0.2]: m.tube([V(x, H + 1.52, 0), V(x, H + 1.40, 0), V(x * 0.4, H + 1.34, 0)], [0.028, 0.028, 0.02], Props.IRON, MB.METAL, 6)
	else: bell(m, V(0, H + 1.44, 0), 0.88, P.metal, 0.9 if c == 0 else 0.0)
	if c == 1: m.tube([V(0.05, H + 1.34, 0), V(0.08, H + 0.9, 0.02), V(0.03, H + 0.35, 0.05)], [0.017, 0.017, 0.015], Props.ROPE, MB.STRAW, 5)
	if c == 2:
		var q := V(0, H + 0.46, 0); Wares.turned(m, q, [Vector2(0.02, 0.24), Vector2(0.10, 0.20), Vector2(0.19, 0.06), Vector2(0.20, -0.06), Vector2(0.12, -0.18), Vector2(0.16, -0.30), Vector2(0.02, -0.32)], Color("d8d2c4"), MB.CLOTH, 14, 0.05); for y: float in [0.10, -0.13]: var a := range(13).map(func(i: int): return q + V(cos(TAU * i / 12.0) * (0.19 if y > 0 else 0.15), y, sin(TAU * i / 12.0) * (0.19 if y > 0 else 0.15))); Wares.cord(m, a, 0.013)
	pyramid(m, W + 0.50, H + 2.46, 2.5, P.roof, P.metal)

# ---------------------------------------------------------------- the hall of the one who rules here
static func _hall(m: MB, l: MB, P: Dictionary, c: int) -> void:
	var st: Color = P.stone; var W := 8.2; var D := 4.0; var H := 4.7; var z := D / 2; var win := Color("ffb658"); var fl := 2.35
	var holes := []; for x: float in [1.0, 2.35, 5.85, 7.2]: holes.append([x, 0.75, 0.62, 1.20]); holes.append([x, 2.95, 0.62, 1.25])
	Mason.wall(m, V(-W / 2, 0, z), V(W / 2, 0, z), H, 0.42, st, 0.0, holes); for sg: float in [-1.0, 1.0]: Mason.wall(m, V(sg * W / 2, 0, -z), V(sg * W / 2, 0, z), H, 0.42, st, 0.0, [[D / 2, 2.95, 0.6, 1.2]]); Mason.pier(m, sg * W / 2, z, 0, H, 0.62, 0.62, P.trim); Mason.pier(m, sg * W / 2, -z, 0, H, 0.62, 0.62, P.trim)
	m.box(T(V(0, H / 2, -0.12)), V(W - 0.5, H, D - 0.3), Color("1a1411"), MB.LEATHER)
	for q in holes: Mason.glass(m, -W / 2 + q[0], q[1] + 0.02, z + 0.06, q[2], q[3] - 0.03, win, P.trim, 0.55, false)
	for sg: float in [-1.0, 1.0]: m.at = T(V(0, 0, 0), V(0, sg * PI / 2, 0)); Mason.glass(m, 0, 2.97, W / 2 + 0.06, 0.6, 1.17, win, P.trim, 0.5, false); m.at = Transform3D.IDENTITY
	course(m, -W / 2 - 0.1, W / 2 + 0.1, 0.18, z + 0.24, 0.46, 0.22, st.darkened(0.14), 0.7); course(m, -W / 2 - 0.12, W / 2 + 0.12, fl + 0.18, z + 0.20, 0.17, 0.28, P.trim, 0.55); course(m, -W / 2 - 0.12, W / 2 + 0.12, H + 0.02, z + 0.20, 0.20, 0.36, P.trim, 0.55)
	for k in 17: Mason.hewn(m, T(V(-W / 2 + W * k / 16.0, H - 0.18, z + 0.28)), V(0.17, 0.20, 0.24), Mason.tone(m, P.trim), 0.026)
	Mason.roof(m, W + 0.25, D + 0.35, H + 0.08, 1.95, P.roof); for sg: float in [-1.0, 1.0]: m.at = T(Vector3.ZERO, V(0, sg * PI / 2, 0)); Mason.gable(m, D + 0.1, W / 2 - 0.02, H, 1.85, 0.38, st); m.at = Transform3D.IDENTITY
	# the middle stands forward: a porch on four columns, a balcony over it, a gable with the arms
	var F := z + 1.10; for k in 4: Mason.hewn(m, T(V(0, 0.33 - 0.10 * k - 0.05, F - 0.42 + 0.21 * k)), V(3.5 + 0.34 * k, 0.11, 1.70 if k == 0 else 0.60), Mason.tone(m, P.trim, 0.2), 0.03)
	for x: float in [-1.42, -0.80, 0.80, 1.42]:
		Mason.hewn(m, T(V(x, 0.42, F)), V(0.46, 0.14, 0.46), P.trim, 0.03); Relics.drum(m, V(x, 0, F), 0.48, 2.12, 0.165, P.trim, 12); Relics.moulding(m, V(x, 0, F), [Vector2(0.165, 2.10), Vector2(0.20, 2.13), Vector2(0.18, 2.17), Vector2(0.26, 2.27), Vector2(0.26, 2.30)], P.trim, 20)
		for k in 6: Relics.acanthus(m, V(x, 2.09, F), TAU * k / 6, 0.165, 0.19, 0.06, P.trim)
	Mason.hewn(m, T(V(0, 2.41, F - 0.32)), V(3.60, 0.22, 1.36), P.trim, 0.04); course(m, -1.88, 1.88, 2.57, F + 0.18, 0.12, 0.42, P.trim, 0.6)
	for k in 13: var x := -1.68 + 0.28 * k; Relics.moulding(m, V(x, 2.62, F + 0.22), [Vector2(0.045, 0.0), Vector2(0.035, 0.05), Vector2(0.062, 0.17), Vector2(0.030, 0.33), Vector2(0.045, 0.40)], P.trim, 8)
	for sg: float in [-1.0, 1.0]: Mason.hewn(m, T(V(sg * 1.76, 2.85, F + 0.20)), V(0.24, 0.52, 0.24), P.trim, 0.03); m.ball(V(sg * 1.76, 3.22, F + 0.20), Vector3.ONE * 0.13, P.metal, MB.METAL, 12, 8); Mason.hewn(m, T(V(sg * 1.76, 3.06, F - 0.32)), V(0.16, 0.10, 0.90), P.trim, 0.02)
	Mason.hewn(m, T(V(0, 3.07, F + 0.22)), V(3.62, 0.10, 0.20), P.trim, 0.02)
	Mason.door(m, 0, 0.38, z + 0.20, 1.15, 1.80, P.wood, P.trim); Mason.glass(m, 0, 2.70, z + 0.24, 0.90, 1.55, win, P.trim, 0.55)
	Mason.gable(m, 3.4, z + 0.30, H + 0.08, 1.45, 0.40, st); arms(m, V(0, H + 0.62, z + 0.54), 0.44, P, c)
	for sg: float in [-1.0, 1.0]:
		var n := 7; for k in n: var t := (k + 0.5) / n; Mason.hewn(m, T(V(sg * 1.86 * (1 - t), H + 0.10 + 1.66 * t, z + 0.32), V(0, 0, -sg * atan2(1.66, 1.86))), V(2.49 / n, 0.13, 0.60), Mason.tone(m, P.trim, 0.2), 0.026)
		m.tube([V(sg * 2.62, 4.32, z + 0.30), V(sg * 2.62, 4.32, z + 0.86)], [0.026, 0.02], Props.IRON, MB.METAL, 6); Relics.banner(l, V(sg * 2.62 - 0.36, 4.34, z + 0.72), 0.72, 1.55, P.cloth, [0.1, 0.45, 0.03][c], P.sign)
		lantern(m, bracket(m, V(sg * 0.98, 2.02, z + 0.24), V(0, 0, 1), 0.34), 1.0); Haven._chimney(m, sg * 2.7, -0.6, H + 0.9, H + 2.45, 0.62)
	for z1: float in [-z]: m.box(T(V(0, H / 2, z1)), V(W, H, 0.40), st.darkened(0.1), Mason.HEWN)
	m.tube([V(0, H + 1.60, z + 0.32), V(0, H + 1.95, z + 0.32)], [0.07, 0.03], P.metal, MB.METAL, 8); m.ball(V(0, H + 1.98, z + 0.32), Vector3.ONE * 0.10, P.metal, MB.METAL, 10, 7)
	if c == 0: for sg: float in [-1.0, 1.0]: m.tube([V(sg * 4.42, H, z + 0.1), V(sg * 4.42, 0.3, z + 0.1), V(sg * 4.50, 0.12, z + 0.25)], [0.06, 0.06, 0.055], COPPER, MB.METAL, 8); for y: float in [0.9, 2.5, 4.0]: Wares.hoop(m, V(sg * 4.42, y, z + 0.1), 0.066, 0.05, P.metal)
	if c == 1: for q in [[-3.1, 1.4], [3.1, 1.4]]: for k in 3: m.board(V(q[0] - 0.45, q[1] - 0.45 + 0.42 * k + m.r(-0.03, 0.03), z + 0.30), V(q[0] + 0.45, q[1] - 0.45 + 0.42 * k + m.r(-0.08, 0.08), z + 0.30), 0.15, 0.03, Props.OLD, V(0, 0, 1))      # windows boarded up since the siege

# ---------------------------------------------------------------- on the squares
static func _fountain(m: MB, P: Dictionary, c: int) -> void:
	var n := 14; var blue := Color("5f95a0").lerp(P.roof, 0.25)
	for k in n: var a := TAU * k / n; var B := T(V(cos(a), 0, sin(a)) * 1.80, V(0, PI / 2 - a, 0)); Mason.hewn(m, B * T(V(0, 0.20, 0)), V(0.80, 0.46, 0.30), Mason.tone(m, P.stone), 0.03); Mason.hewn(m, B * T(V(0, 0.49, 0)), V(0.85, 0.13, 0.42), Mason.tone(m, P.trim, 0.2), 0.03); Mason.hewn(m, B * T(V(0, 0.01, 0.16)), V(0.86, 0.14, 0.44), Mason.tone(m, P.stone).darkened(0.1), 0.03)
	var pool := func(R: float, y: float) -> void: m.sheet(func(u: float, w: float) -> Vector3: var a := u * TAU; var r := R * w; return V(cos(a) * r, y + 0.012 * sin(r * 13.0) * (1.0 - w * 0.6) + 0.006 * sin(a * 7.0 + r * 9.0), sin(a) * r), 40, 12, func(u: float, w: float) -> Color: return Props.glow(blue.lerp(Color("d8ecec"), 0.55 * smoothstep(0.55, 1.0, sin(w * R * 13.0 + 0.6 * sin(u * TAU * 5.0)))).darkened(0.25 * w), 0.06), MB.LEATHER, Vector2(4, 4))
	pool.call(1.68, 0.36); Relics.moulding(m, Vector3.ZERO, [Vector2(0.42, 0.0), Vector2(0.44, 0.34), Vector2(0.36, 0.42), Vector2(0.20, 0.52), Vector2(0.17, 0.80), Vector2(0.24, 0.98), Vector2(0.20, 1.06), Vector2(0.44, 1.18), Vector2(0.76, 1.28), Vector2(0.82, 1.36), Vector2(0.78, 1.38), Vector2(0.72, 1.33), Vector2(0.10, 1.26)], P.trim, 32); pool.call(0.73, 1.335)
	for k in 8:      # it runs over the rim in eight threads, and in three jets from the middle
		var a := TAU * (k + 0.5) / 8; var d := V(cos(a), 0, sin(a)); m.tube(range(7).map(func(i: int): var t := i / 6.0; return d * (0.82 + 0.20 * t) + V(0, 1.36 - 0.99 * t * t, 0)), [0.020, 0.022, 0.020, 0.018, 0.020, 0.024, 0.030], Props.glow(Color("cfe6e8"), 0.10), MB.LEATHER, 6); m.ball(d * 1.02 + V(0, 0.37, 0), V(0.10, 0.03, 0.10), Props.glow(Color("eef8f8"), 0.12), MB.LEATHER, 9, 4)
	for k in 4: var a := TAU * k / 4 + 0.4; var d := V(cos(a), 0, sin(a)); m.tube(range(8).map(func(i: int): var t := i / 7.0; return d * (0.12 + 0.44 * t) + V(0, 1.70 + 0.75 * t - 1.10 * t * t, 0)), range(8).map(func(i: int): return 0.016 + 0.001 * i), Props.glow(Color("cfe6e8"), 0.10), MB.LEATHER, 6)
	var k0 := m.v.size()
	match c:
		0: Relics.moulding(m, Vector3.ZERO, [Vector2(0.13, 1.26), Vector2(0.10, 1.50), Vector2(0.15, 1.64), Vector2(0.08, 1.70)], P.trim, 16); cast(m, k0, P.metal, COPPER, 0.9); bell(m, V(0, 2.36, 0), 0.62, P.metal, 0.9)
		1: Mason.pier(m, 0, 0, 1.28, 1.74, 0.26, 0.26, P.trim); Relics.blade_(m, T(V(0, 1.62, 0)), 0.86, 0.05, Color("9a9ca0"), Color("4b3527"), P.metal)      # a sword that was driven in on the day the siege ended
		_: Relics.plinth(m, 0.30, 0.18, P.trim); Relics.figure(m, 1.62, 0.62, P.trim, true, false)
	for k in 7: var a := m.r(0, TAU); var r := m.r(0.5, 1.5); m.tube([V(cos(a) * r, 0.375, sin(a) * r), V(cos(a) * r, 0.385, sin(a) * r)], [0.035, 0.034], P.metal.lightened(0.2), MB.METAL, 9)      # coins of those who made a wish
	Relics.foot(m, 2.0, 12, false)

static func _statue(m: MB, P: Dictionary, c: int, i: int) -> void:
	Relics.plinth(m, 1.35, 1.05, P.trim if c != 0 else P.stone.lightened(0.08)); var y := 1.38; var k := m.v.size(); var g := P.trim as Color
	Relics.figure(m, y, 1.62, g, c == 2, c == 1, 0)
	if c == 0:      # the founder: his hammer on an anvil, a small bell in his arm
		m.box(T(V(0.62, y + 0.28, 0.10)), V(0.30, 0.56, 0.34), g, MB.STONE, 0.05); m.box(T(V(0.62, y + 0.63, 0.10)), V(0.66, 0.18, 0.30), g, MB.STONE, 0.04); m.tube([V(0.40, y + 0.80, 0.18), V(0.96, y + 0.76, 0.05)], [0.030, 0.026], g, MB.STONE, 7); m.box(T(V(0.42, y + 0.80, 0.18), V(0, 0.2, 0)), V(0.15, 0.17, 0.34), g, MB.STONE, 0.03); cast(m, k, P.metal, COPPER, 0.85)
	elif c == 1: Relics.shield(m, T(V(0.52, y + 0.46, 0.34), V(1.25, 0.25, 0)), 0.44, Color("d9d4c6")); for e in 5: m.tube([V(-0.4 + 0.2 * e, y + 0.03, 0.55), V(-0.36 + 0.2 * e, y + 0.05, 0.40)], [0.014, 0.010], Color("5b7038"), MB.STRAW, 5); m.ball(V(-0.4 + 0.2 * e, y + 0.05, 0.57), Vector3.ONE * 0.045, [Color("e8e2d2"), Color("b9443a"), Color("d8b04a")][e % 3], MB.CLOTH, 8, 5)
	else: for sg: float in [-1.0, 1.0]: m.tube(range(9).map(func(e): var a := lerpf(-1.2, 1.2, e / 8.0); return V(sin(a) * 0.30, y + 2.52 + 0.02 * sg, cos(a) * 0.30 - 0.05)), range(9).map(func(_e): return 0.014), P.metal, MB.METAL, 6)      # a circlet with nothing under it
	if i == 1: for e in 5: Relics.candle(m, V(-0.6 + 0.3 * e, 0.17, 0.90), m.r(0.09, 0.18), 0.036)

## The wall of merit: three slabs with the names of those the city thanks. On each some names have been struck off, always with the same chisel.
static func _honour(m: MB, P: Dictionary, c: int, i: int) -> void:
	Mason.hewn(m, T(V(0, 0.06, 0.05)), V(3.0, 0.24, 0.80), Mason.tone(m, P.stone), 0.04); Mason.hewn(m, T(V(0, 0.22, 0)), V(2.76, 0.14, 0.56), Mason.tone(m, P.trim), 0.03); Mason.wall(m, V(-1.32, 0.2, -0.08), V(1.32, 0.2, -0.08), 1.75, 0.34, P.stone); var ink: Color = P.trim.darkened(0.55)
	for s in 3:
		var x := -0.86 + 0.86 * s; var tall := 1.62 if s == 1 else 1.36; Mason.hewn(m, T(V(x, 0.32 + tall / 2, 0.14)), V(0.74, tall, 0.13), P.trim, 0.03, Mason.HEWN, 0.0); var rows := int(tall / 0.125) - 2; var gone := (s * 5 + i * 3 + 2) % (rows - 3) + 2
		for side: float in [-1.0, 1.0]: m.box(T(V(x + side * 0.33, 0.32 + tall / 2, 0.212)), V(0.018, tall - 0.12, 0.012), ink, MB.STONE, 0.003)
		for r in rows:
			var y := 0.32 + tall - 0.20 - r * 0.125
			if r in [gone, gone + 1] or (r * 7 + s * 3) % 11 == 0:      # struck off: a pale trough full of chisel marks
				m.sheet(func(u: float, w: float) -> Vector3: return V(x + lerpf(-0.27, 0.27, u), y + lerpf(0.045, -0.045, w), 0.209 + 0.006 * sin(u * 40.0 + w * 9.0) * sin(w * PI)), 14, 3, P.trim.lightened(0.30), MB.STONE, Vector2(1, 0.3), V(0, 0, 1)); for e in 7: var q := V(x + m.r(-0.26, 0.24), y + m.r(-0.03, 0.03), 0.218); m.tube([q, q + V(0.035, 0.03, 0)], [0.005, 0.002], ink, MB.STONE, 4)
			else:
				var px := x - 0.26; while px < x + 0.24:
					if m.rng.randf() < 0.82: var h := m.r(0.030, 0.052); m.box(T(V(px, y - 0.018 + h / 2, 0.207)), V(m.r(0.008, 0.026), h, 0.006), ink, MB.LEATHER, 0.001)
					px += 0.036
	course(m, -1.42, 1.42, 2.02, -0.02, 0.14, 0.52, P.trim, 0.55); Mason.gable(m, 1.5, -0.04, 2.08, 0.55, 0.30, P.trim); arms(m, V(0, 2.26, 0.14), 0.15, P, c)
	for e in 6: Relics.candle(m, V(-1.2 + 0.46 * e + m.r(-0.08, 0.08), 0.18, 0.30 + m.r(-0.04, 0.08)), m.r(0.07, 0.18), 0.034, e != 2)
	for q in [[-0.95, 0.34], [0.55, 0.33]]: for e in 6: var d := V(m.r(-0.10, 0.10), 0.09, m.r(-0.02, 0.10)); m.tube([V(q[0], 0.19, q[1]), V(q[0], 0.21, q[1]) + d], [0.007, 0.005], Color("5b7038"), MB.STRAW, 4); m.ball(V(q[0], 0.22, q[1]) + d, V(0.035, 0.026, 0.035), [Color("e8e2d2"), Color("c9a24e"), Color("8a4a5e")][e % 3], MB.CLOTH, 7, 5)

static func _sentry(m: MB, P: Dictionary, c: int, i: int) -> void:
	for k in 3: Mason.hewn(m, T(V(-0.48 + 0.48 * k, 0.05, 0)), V(0.47, 0.22, 1.5), Mason.tone(m, P.stone), 0.03)
	Mason.wall(m, V(-0.62, 0.1, -0.60), V(0.62, 0.1, -0.60), 0.95, 0.24, P.stone); for sg: float in [-1.0, 1.0]: Mason.wall(m, V(sg * 0.62, 0.1, -0.60), V(sg * 0.62, 0.1, 0.35), 0.95, 0.24, P.stone); Mason.hewn(m, T(V(sg * 0.62, 1.10, -0.12)), V(0.32, 0.10, 1.08), P.trim, 0.026)
	Mason.hewn(m, T(V(0, 1.10, -0.60)), V(1.0, 0.10, 0.32), P.trim, 0.026)
	for x: float in [-0.62, 0.62]: for z: float in [-0.62, 0.62]: Mason.beam(m, V(x, 0.1, z), V(x, 2.28, z), 0.13, 0.13, P.wood)
	for q in [[V(-0.75, 2.30, -0.62), V(0.75, 2.30, -0.62)], [V(-0.75, 2.30, 0.62), V(0.75, 2.30, 0.62)], [V(-0.62, 2.30, -0.75), V(-0.62, 2.30, 0.75)], [V(0.62, 2.30, -0.75), V(0.62, 2.30, 0.75)]]: Mason.beam(m, q[0], q[1], 0.12, 0.13, P.wood, Vector3.UP, true)
	for k in 6: Mason.hewn(m, T(V(-0.48 + 0.19 * k, 1.70, -0.62)), V(0.175, 1.12, 0.045), P.wood.lerp(Haven.GREYWOOD, m.r(0.1, 0.6)), 0.012, Mason.BEAM)
	for x: float in [-1.0, 1.0]: m.board(V(x * 0.62, 1.95, 0.60), V(x * 0.34, 2.24, 0.62), 0.07, 0.07, P.wood, V(0, 0, 1))
	pyramid(m, 1.85, 2.38, 1.25, P.roof, P.metal); lantern(m, bracket(m, V(0.62, 2.18, 0.68), V(0, 0, 1), 0.30), 0.95)
	m.board(V(-0.45, 0.62, -0.42), V(0.45, 0.62, -0.42), 0.26, 0.05, P.wood); var a := V(-0.42, 0.16, 0.48); var b := V(-0.56, 2.45, 0.80); m.tube([a, b], [0.020, 0.018], Props.OLD, MB.WOOD, 7); spear(m, b, (b - a).normalized(), 0.26)
	if i: Relics.shield(m, T(V(0.40, 0.46, 0.62), V(1.32, 0.0, 0)), 0.33, P.cloth.lerp(P.wood, 0.2), c == 1)
	if i and c == 1: Wares.bucket(m, V(-0.95, 0.0, 0.1), 0.9)
	elif i: m.ball(V(0.1, 0.71, -0.42), V(0.10, 0.07, 0.10), Color("b9824a"), MB.SKIN, 9, 6)
static func spear(m: MB, p: Vector3, d: Vector3, s: float) -> void:      # its head: a leaf of steel in a socket
	var x := d.cross(V(0, 0, 1)).normalized(); var z := x.cross(d); m.tube([p - d * s * 0.35, p + d * s * 0.05], [0.024, 0.017], Props.IRON, MB.METAL, 7)
	for f: float in [-1.0, 1.0]: for g: float in [-1.0, 1.0]: m.face([p, p + d * s * 0.30 + x * g * s * 0.20, p + d * s, p + d * s * 0.35 + z * f * 0.014], z * f + x * g * 0.3, Color("a9adb2").darkened(0.10 if g > 0 else 0.0), MB.METAL)

static func _rack(m: MB, P: Dictionary, i: int) -> void:
	var w: Color = P.wood; for sg: float in [-1.0, 1.0]: Mason.beam(m, V(sg * 0.92, -0.05, -0.10), V(sg * 0.92, 1.50, -0.16), 0.11, 0.11, w); Mason.beam(m, V(sg * 0.92, 0.05, -0.32), V(sg * 0.92, 0.05, 0.34), 0.12, 0.10, w); m.board(V(sg * 0.92, 0.42, -0.12), V(sg * 0.92, 0.10, 0.24), 0.06, 0.06, w, V(1, 0, 0)); Mason.hewn(m, T(V(sg * 0.92, 1.54, -0.16)), V(0.16, 0.06, 0.16), w, 0.015, Mason.BEAM)
	Mason.beam(m, V(-1.02, 1.28, -0.10), V(1.02, 1.28, -0.10), 0.10, 0.07, w, Vector3.UP, true); Mason.beam(m, V(-1.02, 0.20, 0.10), V(1.02, 0.20, 0.10), 0.16, 0.05, w)
	for k in 7: m.box(T(V(-0.78 + 0.26 * k, 1.31, -0.02)), V(0.035, 0.06, 0.12), w.darkened(0.2), MB.WOOD, 0.006)      # pegs between them
	var steel := Color("a4a8ae"); var set_: Array = [["spear", "spear", "axe", "sword", "sword", "spear"], ["bow", "bow", "spear", "axe", "spear", "sword"], ["sword", "hammer", "spear", "spear", "sword", "axe"]][i]
	for k in 6:
		var x := -0.65 + 0.26 * k; var a := V(x + m.r(-0.02, 0.02), 0.24, 0.10); var b := V(x + m.r(-0.05, 0.05), 1.95 + m.r(-0.08, 0.10), -0.14); var d := (b - a).normalized()
		match set_[k]:
			"spear": m.tube([a, b], [0.017, 0.016], Props.OLD, MB.WOOD, 7); spear(m, b, d, 0.28); m.tube([b - d * 0.14, b - d * 0.10, b - d * 0.02], [0.022, 0.03, 0.022], P.cloth, MB.CLOTH, 7)
			"axe", "hammer":
				b = a + d * 1.45; m.tube([a, b + d * 0.05], [0.020, 0.019], Props.OLD, MB.WOOD, 7)
				if set_[k] == "hammer": m.box(T(b - d * 0.03, V(0, 0.4, 0)), V(0.13, 0.13, 0.30), Props.IRON, MB.METAL, 0.02)
				else: var arc := range(7).map(func(e): var g := lerpf(-1.05, 1.05, e / 6.0); return b + V(cos(g) * 0.20, sin(g) * 0.17 - 0.04, 0.0)); for f: float in [-1.0, 1.0]: for e in 6: m.face([b + V(0.02, 0.03 - 0.02 * e, f * 0.016), arc[e], arc[e + 1], b + V(0.02, 0.01 - 0.02 * e, f * 0.016)], V(0, 0, f), steel, MB.METAL)
			"sword": Relics.blade_(m, T(V(x, 0.30, 0.09), V(-0.17, 0.3, 0)), 0.92, 0.042, steel, Color("4b3527"), P.metal)
			"bow": m.tube(range(9).map(func(e): var g := lerpf(-1.0, 1.0, e / 8.0); return V(x + 0.17 * (1.0 - g * g) - 0.08, 0.98 + g * 0.66, 0.0 - 0.10 * g)), [0.008, 0.012, 0.015, 0.017, 0.020, 0.017, 0.015, 0.012, 0.008], Color("6b4a2c"), MB.WOOD, 6); m.tube([V(x - 0.08, 0.33, 0.10), V(x - 0.08, 1.63, -0.10)], [0.003, 0.003], Color("d8ccb0"), MB.STRAW, 4)
	Relics.shield(m, T(V(-0.52 + 0.30 * i, 0.33, 0.30), V(1.22, 0.1, 0)), 0.31, P.cloth, false); if i != 1: Relics.shield(m, T(V(0.62, 0.31, 0.32), V(1.18, -0.15, 0)), 0.29, P.wood.lightened(0.1), i == 2)
	else: Wares.turned(m, V(0.62, 0.0, 0.32), [Vector2(0.10, 0.0), Vector2(0.12, 0.05), Vector2(0.11, 0.45), Vector2(0.12, 0.48), Vector2(0.10, 0.48)], Color("6a4a32"), MB.LEATHER, 10); for e in 7: var q := V(0.62 + m.r(-0.06, 0.06), 0.35, 0.32 + m.r(-0.06, 0.06)); m.tube([q, q + V(m.r(-0.04, 0.04), 0.36, m.r(-0.04, 0.04))], [0.006, 0.006], Props.OLD, MB.WOOD, 4); m.ball(q + V(0, 0.34, 0), V(0.018, 0.045, 0.018), Color("d8d2c2"), MB.CLOTH, 5, 4)

static func _flag(m: MB, l: MB, P: Dictionary, c: int, i: int) -> void:
	for k in 3: var w := 0.86 - 0.22 * k; Mason.hewn(m, T(V(0, 0.07 + 0.17 * k, 0), V(0, 0.02 * k, 0)), V(w, 0.18, w), Mason.tone(m, P.trim if k else P.stone), 0.035)
	var H: float = [5.0, 5.4, 4.7][i]; m.tube([V(0, 0.4, 0), V(0, H * 0.5, 0), V(0, H, 0)], [0.052, 0.045, 0.032], P.wood.lerp(Color("d8d2c2"), 0.3 if c else 0.0), MB.WOOD, 9); for y: float in [0.50, 1.10]: m.tube([V(0, y, 0), V(0, y + 0.07, 0)], [0.066, 0.064], P.metal, MB.METAL, 10)
	m.ball(V(0, H + 0.07, 0), Vector3.ONE * 0.085, P.metal, MB.METAL, 10, 7); spear(m, V(0, H + 0.16, 0), Vector3.UP, 0.26)
	Relics.banner(l, V(0.05, H - 0.10, 0), 1.75, 1.15, P.cloth, [0.18, 0.62, 0.05][c], P.sign if i != 2 else -1); m.tube([V(0.05, H - 0.10, 0.045), V(0.06, H * 0.55, 0.06), V(0.05, 1.3, 0.05)], [0.006, 0.006, 0.006], Props.ROPE, MB.STRAW, 4); for k in 3: m.tube([V(-0.05, 1.26 + 0.04 * k, 0.05), V(0.06, 1.28 + 0.04 * k, 0.05), V(0.06, 1.27 + 0.04 * k, -0.05), V(-0.05, 1.27 + 0.04 * k, -0.05), V(-0.05, 1.26 + 0.04 * k, 0.05)], [0.009, 0.009, 0.009, 0.009, 0.009], Props.ROPE, MB.STRAW, 4)

static func _lamp(m: MB, P: Dictionary, c: int, i: int) -> void:
	Mason.hewn(m, T(V(0, 0.06, 0)), V(0.54, 0.22, 0.54), Mason.tone(m, P.stone), 0.035); Mason.hewn(m, T(V(0, 0.22, 0)), V(0.42, 0.12, 0.42), P.trim, 0.03)
	Relics.drum(m, Vector3.ZERO, 0.27, 1.62, 0.125, P.trim, 8); Relics.moulding(m, Vector3.ZERO, [Vector2(0.12, 1.60), Vector2(0.17, 1.63), Vector2(0.14, 1.67), Vector2(0.13, 1.72), Vector2(0.25, 1.82), Vector2(0.27, 1.88), Vector2(0.27, 1.92)], P.trim, 20); Mason.hewn(m, T(V(0, 1.95, 0)), V(0.52, 0.09, 0.52), P.trim, 0.02)
	for x: float in [-0.19, 0.19]: for z: float in [-0.19, 0.19]: Mason.hewn(m, T(V(x, 2.20, z)), V(0.075, 0.42, 0.075), P.trim, 0.012)
	m.tube([V(0, 1.99, 0), V(0, 2.10, 0), V(0, 2.26, 0), V(0, 2.38, 0)], [0.07, 0.10, 0.065, 0.004], Props.glow(FIRE.lightened(0.15), 0.9), MB.SKIN, 9); m.tube([V(0, 1.98, 0), V(0, 2.03, 0)], [0.14, 0.15], P.metal, MB.METAL, 12)
	if i != 1: pyramid(m, 0.62, 2.42, 0.36, P.roof, P.metal)
	else: m.ball(V(0, 2.44, 0), V(0.32, 0.20, 0.32), P.roof, Mason.HEWN, 14, 8)
	Mason.foot(m, V(-0.25, 0, 0.28), V(0.25, 0, 0.28), V(0, 0, 1), P.stone, 0.8)
	if i == 2 and c != 1: m.tube(range(10).map(func(k: int): var a: float = k * 0.9; return V(cos(a) * 0.145, 0.35 + 0.13 * k, sin(a) * 0.145)), range(10).map(func(_k): return 0.009), Color("4c3b2b"), MB.BARK, 5); for k in 16: var a := k * 0.56; var d := V(cos(a), 0, sin(a)); Relics._ivy_leaf(m, d * 0.15 + V(0, 0.35 + 0.081 * k, 0), (d.cross(Vector3.UP) + V(0, m.r(-0.5, 0.5), 0)).normalized() * 0.10, V(0, 0.045, 0), d, Color("4f6a34").lerp(Color("8a7a3a"), m.r(0, 0.5)))

## The great furnace of the founders: a stack of stone and brick, its tap hole open to +z, bronze running along a gutter of sand into a mould.
static func _furnace(m: MB, P: Dictionary) -> void:
	var brick := Color("7a4a38"); var hot := Props.glow(Color("ff9a3a"), 0.9)
	Mason.wall(m, V(-1.45, 0, 0.62), V(1.45, 0, 0.62), 2.0, 0.44, P.stone, 0.0, [[1.1, -0.5, 0.86, 1.75]]); for sg: float in [-1.0, 1.0]: Mason.wall(m, V(sg * 1.45, 0, -1.1), V(sg * 1.45, 0, 0.62), 2.0, 0.44, P.stone); Mason.pier(m, sg * 1.45, 0.62, 0, 2.05, 0.56, 0.56, P.trim)
	m.box(T(V(0, 1.0, -1.0)), V(2.9, 2.0, 0.3), P.stone.darkened(0.1), Mason.HEWN); m.box(T(V(0.7, 1.0, -0.2)), V(1.2, 1.9, 1.4), Color("1a1411"), MB.LEATHER); course(m, -1.72, 1.72, 2.05, 0.66, 0.17, 0.62, P.trim, 0.5)
	m.sheet(func(u: float, w: float) -> Vector3: return V(-0.35 + lerpf(-0.62, 0.62, u), 0.55 * w * w + 0.10 + 0.05 * sin(u * 17.0) * sin(w * 13.0), lerpf(0.75, -0.75, w)), 14, 12, func(u: float, w: float) -> Color: return Props.glow(Color("ff6a1e").lerp(Color("ffd27a"), 0.5 + 0.5 * sin(u * 23.0 + w * 17.0)), 0.55 + 0.4 * w), MB.STONE, Vector2(2, 2)); m.box(T(V(-0.35, 1.1, -0.72)), V(1.2, 1.3, 0.05), Props.glow(Color("c8401a"), 0.5), MB.STONE)
	for q in range(16): m.stone(V(-0.35 + m.r(-0.45, 0.45), 0.16 + m.r(0, 0.10), m.r(-0.3, 0.55)), Vector3.ONE * m.r(0.05, 0.10), Color("231c1a") if q % 3 else hot, 7)
	# the shoulder and the stack, of brick
	for j in 8:
		var y := 2.14 + 0.16 * j; var half := lerpf(1.42, 0.52, smoothstep(0.0, 1.0, j / 7.0)); var x0 := lerpf(0.0, 0.75, j / 7.0); var d := lerpf(0.95, 0.50, j / 7.0)
		for side in 4: var long: float = half if side % 2 == 0 else d; var off: float = d if side % 2 == 0 else half; var n := maxi(2, int(long * 2 / 0.30)); for k in n: Mason.hewn(m, T(V(x0, y + 0.08, -0.30), V(0, side * PI / 2, 0)) * T(V(lerpf(-long, long, (k + 0.5) / n), 0, off - 0.09)), V(long * 2 / n - 0.012, 0.148, 0.20), brick.lerp(Mason.SOOT, m.r(0, 0.45)), 0.014, Mason.HEWN, 0.25, 21)
		m.box(T(V(x0, y + 0.08, -0.30)), V(half * 2 - 0.2, 0.16, d * 2 - 0.2), Mason.SOOT, MB.LEATHER, 0.01)
	m.at = T(V(0.75, 3.38, -0.30)); for j in 10: for side in 4: for k in 3: Mason.hewn(m, T(V(0, 0.08 + 0.16 * j, 0), V(0, side * PI / 2, 0)) * T(V(-0.30 + 0.30 * k + (0.05 if j % 2 else -0.05), 0, 0.42)), V(0.29, 0.148, 0.18), brick.lerp(Mason.SOOT, m.r(0, 0.3) + 0.05 * j), 0.014, Mason.HEWN, 0.25, 21)
	m.box(T(V(0, 0.8, 0)), V(0.68, 1.6, 0.68), Mason.SOOT, MB.LEATHER); for side in 4: m.at = T(V(0.75, 3.38, -0.30), V(0, side * PI / 2, 0)); course(m, -0.58, 0.58, 1.66, 0.46, 0.15, 0.26, P.trim, 0.4)
	m.at = Transform3D.IDENTITY; for y: float in [3.75, 4.55]: for side in 4: m.at = T(V(0.75, y, -0.30), V(0, side * PI / 2, 0)); m.box(T(V(0, 0, 0.525)), V(1.07, 0.06, 0.02), Props.IRON, MB.METAL, 0.004); m.at = Transform3D.IDENTITY
	# the gutter, the mould, the ladle on its chain
	for sg: float in [-1.0, 1.0]: m.tube([V(-0.35 + sg * 0.13, 0.17, 0.75), V(-0.28 + sg * 0.13, 0.12, 1.15), V(-0.10 + sg * 0.13, 0.10, 1.48)], [0.07, 0.065, 0.06], Color("8a6f4e"), MB.STONE, 7, 0.1)
	m.tube([V(-0.35, 0.17, 0.60), V(-0.28, 0.12, 1.15), V(-0.10, 0.10, 1.50)], [0.075, 0.07, 0.07], hot, MB.STONE, 7); Wares.turned(m, V(0.02, 0, 1.62), [Vector2(0.40, 0.0), Vector2(0.38, 0.14), Vector2(0.30, 0.30), Vector2(0.26, 0.46), Vector2(0.13, 0.52), Vector2(0.10, 0.50)], Color("8a6f4e"), MB.STONE, 16, 0.05); m.ball(V(0.02, 0.50, 1.62), V(0.10, 0.02, 0.10), hot, MB.STONE, 10, 4)
	bell(m, V(1.12, 0.62, 1.42), 0.58, P.metal.lightened(0.10), 0.0); m.tube([V(1.12, 0.78, 1.42), V(1.12, 1.62, 1.30)], [0.012, 0.012], Props.IRON, MB.METAL, 5); Mason.beam(m, V(1.12, 1.68, 0.60), V(1.12, 1.68, 1.55), 0.10, 0.12, P.wood)
	for k in 9: m.stone(V(-1.25 + m.r(-0.22, 0.28), 0.08 + 0.10 * int(k / 5.0), 1.25 + m.r(-0.22, 0.28)), V(0.14, 0.10, 0.12) * m.r(0.8, 1.2), [COPPER, Color("7d4a30"), Color("9c5a34")][k % 3], 8)
	Mason.foot(m, V(-1.6, 0, 0.92), V(-0.9, 0, 0.92), V(0, 0, 1), P.stone, 0.7)

static func _dummy(m: MB, i: int) -> void:      # a man of straw for sword practice
	var straw := Color("b09650"); Mason.beam(m, V(0, -0.1, 0), V(0, 1.72, 0), 0.10, 0.10, Props.OLD, V(0, 0, 1)); for sg: float in [-1.0, 1.0]: m.board(V(sg * 0.42, 0.05, 0), V(0, 0.42, 0), 0.07, 0.07, Props.OLD, V(0, 0, 1))
	m.board(V(-0.34, 0.04, 0), V(0.34, 0.04, 0), 0.12, 0.09, Props.OLD); m.board(V(-0.62, 1.32, 0), V(0.62, 1.34 + 0.03 * i, 0), 0.07, 0.07, Props.OLD, V(0, 0, 1))
	Wares.turned(m, V(0, 0.62, 0.0), [Vector2(0.05, 0.0), Vector2(0.17, 0.03), Vector2(0.21, 0.20), Vector2(0.18, 0.40), Vector2(0.23, 0.66), Vector2(0.17, 0.82), Vector2(0.06, 0.88)], straw, MB.STRAW, 14, 0.06); for y: float in [0.70, 0.98, 1.30]: Wares.cord(m, range(13).map(func(k: int): return V(cos(TAU * k / 12.0) * 0.215, y + 0.01 * sin(k * 2.0), sin(TAU * k / 12.0) * 0.215)), 0.014)
	for sg: float in [-1.0, 1.0]: m.tube([V(sg * 0.16, 1.36, 0), V(sg * 0.36, 1.34, 0), V(sg * 0.54, 1.34, 0)], [0.09, 0.075, 0.06], straw, MB.STRAW, 9, 0.08); for k in 9: m.blade(V(sg * 0.54, 1.34, 0), 0.0, V(sg * m.r(0.08, 0.2), m.r(-0.09, 0.07), m.r(-0.09, 0.09)), 0.010, straw.darkened(0.2), straw.lightened(0.2), 2, 0.0)
	m.ball(V(0, 1.66, 0), V(0.135, 0.16, 0.135), Color("bca574"), MB.CLOTH, 12, 8); Wares.cord(m, range(11).map(func(k: int): return V(cos(TAU * k / 10.0) * 0.085, 1.52, sin(TAU * k / 10.0) * 0.085)), 0.013)
	match i:
		0: Relics.shield(m, T(V(-0.52, 1.18, 0.10), V(1.5, 0, 0)), 0.27, Color("8a3a2a"), true)
		1: Wares.turned(m, V(0, 1.70, 0), [Vector2(0.01, 0.20), Vector2(0.09, 0.17), Vector2(0.155, 0.04), Vector2(0.165, -0.04), Vector2(0.15, -0.04)], Props.IRON.lightened(0.1), MB.METAL, 14, 0.05); m.tube([V(0, 1.62, 0.15), V(0, 1.78, 0.155)], [0.012, 0.014], Props.IRON, MB.METAL, 5)
		2: for q in [[0.05, 1.12, 0.2], [-0.08, 0.95, 0.3], [0.03, 1.66, -0.1]]: var a := V(q[0], q[1], 0.16); var d := V(q[2], 0.18, 1).normalized(); m.tube([a, a + d * 0.55], [0.008, 0.008], Props.OLD, MB.WOOD, 5); m.ball(a + d * 0.50, V(0.022, 0.022, 0.05), Color("d8d2c2"), MB.CLOTH, 6, 4)
	for q in 7: Mason.tuft(m, V(m.r(-0.45, 0.45), 0, m.r(-0.3, 0.35)), 0.12)

## The bar across the far end of a gate: nobody leaves the city except where the road goes on. Two posts, a painted pole, a weight of stone.
static func _bar(m: MB, P: Dictionary) -> void:
	for sg: float in [-1.0, 1.0]: Mason.beam(m, V(sg * 1.18, -0.1, 0), V(sg * 1.18, 1.08, 0), 0.15, 0.15, P.wood, V(0, 0, 1)); Mason.hewn(m, T(V(sg * 1.18, 0.06, 0)), V(0.40, 0.24, 0.40), Mason.tone(m, P.stone), 0.04)
	for k in 9: m.tube([V(-1.42 + 0.32 * k, 0.92, 0.10), V(-1.10 + 0.32 * k, 0.92, 0.10)], [0.050, 0.049], P.cloth if k % 2 else Color("ddd5c2"), MB.WOOD, 9)
	for k in 3: m.box(T(V(1.52, 0.80 + 0.11 * k, 0.10)), V(0.24, 0.10, 0.20), Mason.tone(m, P.stone), Mason.HEWN, 0.02)
	m.tube([V(-1.18, 0.92, 0.0), V(-1.18, 1.0, 0.18)], [0.02, 0.02], Props.IRON, MB.METAL, 6); lantern(m, V(0.0, 0.88, 0.10), 0.7)
