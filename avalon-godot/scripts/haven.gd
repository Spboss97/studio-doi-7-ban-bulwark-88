class_name Haven
extends RefCounted
## The houses of Sóng Ru and what lies between them. Fieldstone, limewash, silver boards, straw laid in courses, shingles with moss: built the way such a village is built, so that no two walls look the same.
## Boats, nets, fish and the bell are in shore.gd.

# kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const LAMP := Color("ffb866")
const KINDS := {
	"fisher_house": ["tall", Vector2(4.7, 3.5), Vector2.ZERO, [[Vector3(1.15, 1.1, 2.4), LAMP, 1.5, 4.8, false]], 0],
	"long_house": ["tall", Vector2(6.3, 3.6), Vector2.ZERO, [[Vector3(1.5, 1.5, 2.5), LAMP, 1.7, 5.4, false]], 0],
	"net_loft": ["tall", Vector2(4.6, 3.6), Vector2(0.2, 0), [[Vector3(-1.2, 1.7, 2.6), LAMP, 1.7, 5.2, false]], 0],
	"boat_shed": ["tall", Vector2(3.7, 4.6), Vector2.ZERO, [], 0], "smokehouse": ["tall", Vector2(1.15, 0), Vector2.ZERO, [[Vector3(0, 0.7, 1.4), Color("ff8a3c"), 1.2, 3.2, true]], 0],
	"sea_house": ["tall", Vector2(4.4, 3.8), Vector2.ZERO, [[Vector3(0.9, 2.4, 2.4), LAMP, 1.7, 5.6, false]], 1], "lighthouse": ["tall", Vector2(1.9, 0), Vector2.ZERO, [[Vector3(0, 6.6, 0), Color("ffc070"), 3.2, 11.0, false]], 0],
	"fish_stall": ["tall", Vector2(2.6, 1.3), Vector2.ZERO, [], 0], "clothesline": ["tall", Vector2(3.5, 0.3), Vector2.ZERO, [], 0], "sea_garden": ["low", Vector2(2.7, 1.9), Vector2.ZERO, [], 0],
	"wattle": ["low", Vector2(2.5, 0.22), Vector2.ZERO, [], 0], "hen_coop": ["low", Vector2(1.3, 0.9), Vector2.ZERO, [], 0], "hens": ["clean", Vector2.ZERO, Vector2.ZERO, [], 0], "gulls": ["clean", Vector2.ZERO, Vector2.ZERO, [], 0],
	"firewood": ["low", Vector2(1.7, 0.6), Vector2.ZERO, [], 0], "cauldron": ["low", Vector2(0.6, 0), Vector2.ZERO, [[Vector3(0, 0.5, 0.3), Color("ff8a3c"), 1.8, 4.2, true]], 0], "fish_baskets": ["low", Vector2(0.75, 0), Vector2.ZERO, [], 0],
	"buoys": ["low", Vector2.ZERO, Vector2.ZERO, [], 1], "mooring": ["low", Vector2(0.18, 0), Vector2.ZERO, [], 1], "boardwalk": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "flagstones": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "wrack": ["clean", Vector2.ZERO, Vector2.ZERO, [], 0],
	"lamp_post": ["tall", Vector2(0.15, 0), Vector2.ZERO, [[Vector3(0.48, 2.05, 0), LAMP, 2.0, 5.6, true]], 0], "handcart": ["low", Vector2(1.9, 1.0), Vector2.ZERO, [], 0], "rope_works": ["low", Vector2(0.7, 0), Vector2.ZERO, [], 0], "sail_loft": ["tall", Vector2(3.2, 0.5), Vector2.ZERO, [], 0], "sea_wall": ["old", Vector2(2.6, 0.55), Vector2.ZERO, [], 0], "pebbles": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "tar_barrel": ["low", Vector2(0.55, 0), Vector2.ZERO, [], 0]}
## where smoke comes out: place, how much
const SMOKE := {"fisher_house": [Vector3(-1.62, 4.15, -0.5), 0.8], "long_house": [Vector3(1.9, 4.6, -0.5), 1.0], "net_loft": [Vector3(1.5, 6.2, -0.7), 0.7], "smokehouse": [Vector3(0, 3.0, 0), 1.6], "cauldron": [Vector3(0, 1.1, 0), 0.45], "sea_house": [Vector3(-1.2, 5.0, -0.6), 0.6]}

const STONE := Color("a39c8c"); const SHINGLE := Color("7b7468"); const WASH := Color("ddd3bd"); const DRY := Color("b7a16a"); const GREYWOOD := Color("8f897c"); const MOSS := Color("6f7a42")
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func waves(x: float, y: float) -> float: return 0.5 + 0.22 * sin(x * 2.3 + y * 1.1) + 0.16 * sin(x * 5.1 - y * 2.7 + 1.0) + 0.12 * sin(x * 0.9 + y * 6.1 + 2.0)      # 0 to 1, in patches

static func make(kind: String, i: int) -> Array:
	var m := MB.new(900 + i * 23 + kind.length())
	match kind:
		"fisher_house": _cottage(m, i)
		"long_house": _long_house(m, i)
		"net_loft": _net_loft(m)
		"boat_shed": _boat_shed(m)
		"smokehouse": _smokehouse(m)
		"sea_house": _sea_house(m)
		"lighthouse": _lighthouse(m)
		"fish_stall": _fish_stall(m, i)
		"clothesline": _clothesline(m, i)
		"sea_garden": _garden(m)
		"wattle": _wattle(m, V(-1.25, 0, 0), V(1.25, 0, 0), 0.78); if i: Shore.net(m, func(u: float, v: float) -> Vector3: return V(lerpf(-0.9, 0.7, u), 0.84 - 0.55 * v - 0.08 * sin(u * 9.0), 0.09 + 0.05 * sin(u * 12.0) * v), 12, 5); for k in 3: Shore._float(m, V(-0.7 + 0.6 * k, 0.30, 0.13), 0.06, [Shore.CORK, Shore.SAIL, Color("5f8f86")][k])
		"hen_coop": _coop(m)
		"hens": for q in [[-0.35, 0.1, 0.5, 0], [0.30, -0.15, 2.4, 1], [0.12, 0.42, -1.2, 2]]: _hen(m, T(V(q[0], 0, q[1]), V(0, q[2], 0)), [Color("b5673a"), Color("e4dccb"), Color("6a4a36")][(q[3] + i) % 3], q[3] == 1)
		"gulls": for q in [[-0.5, 0.0, 0.4], [0.25, 0.35, -0.7], [0.55, -0.4, 2.2]]: _gull(m, T(V(q[0], 0, q[1]), V(0, q[2] + i, 0)))
		"firewood": _firewood(m)
		"cauldron": _cauldron(m)
		"fish_baskets": _basket(m, V(-0.30, 0, 0.05), 0.30, 1); _basket(m, V(0.34, 0, 0.16), 0.26, 2); _basket(m, V(0.05, 0, -0.36), 0.28, 0); _basket(m, V(-0.1, 0.02, 0.55), 0.2, 3)
		"buoys": for q in [[-0.7, 0.2, 0.17, 0], [0.1, -0.3, 0.14, 1], [0.8, 0.3, 0.15, 2], [0.3, 0.8, 0.12, 0]]: Shore._float(m, V(q[0], 0.36, q[1]), q[2], [Shore.SAIL, Color("d9b25c"), Color("5f8f86")][q[3]]); if q[3] != 1: m.tube([V(q[0], 0.40, q[1]), V(q[0] + 0.03, 0.95, q[1])], [0.016, 0.012], Props.OAK, MB.WOOD, 5); m.face([V(q[0] + 0.03, 0.94, q[1]), V(q[0] + 0.28, 0.88, q[1] + 0.03), V(q[0] + 0.03, 0.78, q[1])], V(0, 0, 1), Shore.SAIL, MB.CLOTH); m.face([V(q[0] + 0.03, 0.94, q[1]), V(q[0] + 0.28, 0.88, q[1] + 0.03), V(q[0] + 0.03, 0.78, q[1])], V(0, 0, -1), Shore.SAIL, MB.CLOTH)
		"mooring": m.tube([V(0, -1.4, 0), V(0, 0.6, 0), V(0.02, 1.25, 0)], [0.13, 0.12, 0.11], GREYWOOD.darkened(0.25), MB.BARK, 9, 0.06); m.tube([V(0.02, 1.25, 0), V(0.02, 1.30, 0)], [0.125, 0.10], Props.IRON, MB.METAL, 9); for k in 3: m.tube([V(0, 0.86 + 0.05 * k, 0), V(0, 0.90 + 0.05 * k, 0)], [0.15, 0.15], Props.ROPE, MB.STRAW, 9, 0.06); _weed(m, V(0, 0.42, 0), 0.13)
		"boardwalk": for k in 9: m.board(V(-1.35 + 0.335 * k + m.r(-0.02, 0.02), 0.035, m.r(-0.78, -0.62)), V(-1.35 + 0.335 * k + m.r(-0.03, 0.03), 0.04, m.r(0.62, 0.78)), 0.29, 0.05, GREYWOOD.darkened(m.r(0.0, 0.3)))
		"flagstones": _flags(m)
		"wrack": _wrack(m)
		"lamp_post": _lamp_post(m)
		"handcart": _handcart(m)
		"rope_works": _drum(m)
		"sail_loft": _sail(m, i)
		"sea_wall": _rubble(m, V(-1.3, 0, 0), V(1.3, 0, 0), 0.80, 0.50, STONE); for k in 7: m.stone(V(-1.15 + 0.38 * k, 0.86, m.r(-0.05, 0.05)), V(m.r(0.19, 0.26), 0.13, 0.27), STONE.darkened(m.r(0, 0.2)), 8)
		"pebbles": for k in 26: var a := m.r(0, TAU); var d := sqrt(m.r(0, 1)) * 0.95; var s := m.r(0.03, 0.10) * (1.25 - 0.5 * d); m.ball(V(cos(a) * d, s * 0.25, sin(a) * d * 0.7), V(s, s * 0.55, s * m.r(0.7, 1.0)), [Color("8f8d86"), Color("b2a692"), Color("6e6f70"), Color("a8887a")][k % 4], MB.STONE, 7, 4)
		"tar_barrel": Props.barrel(m, V(0, 0, 0), 0.95, Color("4a4038")); m.tube([V(0, 0.79, 0), V(0, 0.80, 0)], [0.21, 0.21], Color("0f0d0c"), MB.METAL, 14); m.tube([V(0.1, 0.72, 0.05), V(0.34, 1.32, 0.12)], [0.022, 0.018], Props.OAK, MB.WOOD, 6); _bucket(m, V(0.46, 0, 0.30), 0.8); for k in 4: m.ball(V(m.r(-0.4, 0.5), 0.01, m.r(0.3, 0.6)), V(m.r(0.05, 0.12), 0.012, m.r(0.05, 0.10)), Color("17130f"), MB.METAL, 8, 3)
	return [m]

# ---------------------------------------------------------------- walls
## Fieldstones, no two alike, in crooked courses with mortar behind them. holes: (along, up, width, height)
static func _rubble(m: MB, a: Vector3, b: Vector3, tall: float, thick: float, col: Color, holes := []) -> void:
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var y := -0.10; var hollow := func(x: float, up: float, w: float) -> bool: return holes.any(func(q): return absf(x - q[0]) < q[2] / 2 + w * 0.3 and up > q[1] and up < q[1] + q[3])
	while y < tall - 0.04:
		var hh := minf(m.r(0.15, 0.27), tall - y); var x := -m.r(0, 0.2)
		if tall - y - hh < 0.07: hh = tall - y
		while x < L + 0.02:
			var w := m.r(0.18, 0.46); var x0 := maxf(x, -0.03); var x1 := minf(x + w, L + 0.03); x += w; var mid := (x0 + x1) / 2
			if x1 - x0 < 0.07 or hollow.call(mid, y + hh / 2, x1 - x0): continue
			var c := col.lerp([Color("8b8578"), Color("b3a68e"), Color("7d7f7e"), Color("a48f78")][m.rng.randi() % 4], m.r(0.2, 0.9)).darkened(m.r(0, 0.18) + (0.16 if y < 0.05 else 0.0))
			m.box(T(a + d * mid + V(0, y + hh / 2, 0), V(m.r(-0.05, 0.05), yaw + m.r(-0.05, 0.05), m.r(-0.06, 0.06))), V(x1 - x0 - 0.022, hh - 0.020, thick + m.r(-0.05, 0.07)), c, MB.STONE, 0.05)
		y += hh
	var parts := [[0.0, L]]      # the mortar, left out where a door is
	for q in holes:
		var nx := []
		for p in parts: nx.append([p[0], minf(p[1], q[0] - q[2] / 2)]); nx.append([maxf(p[0], q[0] + q[2] / 2), p[1]])
		parts = nx.filter(func(p): return p[1] - p[0] > 0.05)
	for p in parts: m.box(T(a + d * (p[0] + p[1]) / 2 + V(0, tall / 2 - 0.03, 0), V(0, yaw, 0)), V(p[1] - p[0], tall - 0.02, thick * 0.80), Color("6b655a"), MB.STONE, 0.01)
## Limewash over clay: a wall that bulges, stained from below, with a few places where the wattle shows. Along x from x0 to x1 at depth z, seen from +z.
static func _wash(m: MB, x0: float, x1: float, y0: float, y1: Callable, z: float, seed_: float, holes := []) -> void:
	var nx := int((x1 - x0) / 0.10); var ny := 14
	for i in nx:
		var a := lerpf(x0, x1, float(i) / nx); var b := lerpf(x0, x1, (i + 1.0) / nx); var mid := (a + b) / 2; var spans := [[y0, y1.call(mid)]]
		for q in holes:
			if absf(mid - q[0]) > q[2] / 2: continue
			var s2 := []; for s in spans: s2.append([s[0], minf(s[1], q[1])]); s2.append([maxf(s[0], q[1] + q[3]), s[1]])
			spans = s2.filter(func(s): return s[1] - s[0] > 0.02)
		for s in spans:
			var at := func(x: float, y: float) -> Vector3: return V(x, y, z + 0.030 * sin(x * 3.1 + seed_) * sin(y * 3.7) + 0.012 * sin(x * 11.0 + y * 7.0))
			var tone := func(x: float, y: float) -> Color: var low := clampf(1.0 - (y - y0) / 0.55, 0.0, 1.0); var p := waves(x * 1.3 + seed_, y * 1.6); return WASH.lerp(Color("a48c68"), clampf(low * 0.75 * p + maxf(p - 0.74, 0.0) * 2.2, 0.0, 0.85)).lerp(MOSS, clampf(low * low * (p - 0.35), 0.0, 0.5))
			var k := m.v.size(); var n := maxi(2, int(ny * (s[1] - s[0]) / 1.4))
			for j in n + 1:
				var y := lerpf(s[0], s[1], float(j) / n)
				for x: float in [a, b]: var p: Vector3 = at.call(x, y); var nn: Vector3 = ((at.call(x + 0.03, y) as Vector3) - (at.call(x - 0.03, y) as Vector3)).cross((at.call(x, y + 0.03) as Vector3) - (at.call(x, y - 0.03) as Vector3)).normalized(); m.point(p, nn, tone.call(x, y), Vector2(x, y), MB.STONE)
			for j in n: var c := k + j * 2; m.tri(c, c + 1, c + 2); m.tri(c + 1, c + 3, c + 2)
## Upright boards with cover strips, silver from the salt, from x0 to x1 at depth z.
static func _planks(m: MB, x0: float, x1: float, y0: float, y1: Callable, z: float, col: Color, holes := []) -> void:
	var n := int((x1 - x0) / 0.17)
	for i in n:
		var x := lerpf(x0, x1, (i + 0.5) / n); var w := (x1 - x0) / n; var spans := [[y0 - m.r(0, 0.05), y1.call(x)]]
		for q in holes:
			if absf(x - q[0]) > q[2] / 2 + w * 0.25: continue
			var s2 := []; for s in spans: s2.append([s[0], minf(s[1], q[1])]); s2.append([maxf(s[0], q[1] + q[3]), s[1]])
			spans = s2.filter(func(s): return s[1] - s[0] > 0.04)
		var c := col.lerp(Shore.LIME, m.r(0.0, 0.25)).darkened(m.r(0, 0.30))
		for s in spans:
			m.box(T(V(x, (s[0] + s[1]) / 2, z + m.r(-0.008, 0.008)), V(0, m.r(-0.03, 0.03), 0)), V(w * 0.95, s[1] - s[0], 0.045), c, MB.WOOD, 0.010)
			if i % 2 and s[1] - s[0] > 0.5: m.box(T(V(x + w / 2, (s[0] + s[1]) / 2, z + 0.032)), V(0.045, s[1] - s[0], 0.03), c.darkened(0.16), MB.WOOD, 0.008)

# ---------------------------------------------------------------- doors and windows, all seen from +z of m.at
static func _door(m: MB, x: float, z: float, w: float, h: float, col: Color) -> void:
	m.box(T(V(x, h / 2 + 0.05, z - 0.02)), V(w, h, 0.05), col.darkened(0.45))
	for k in 5: m.box(T(V(x + w * (-0.4 + 0.2 * k), h / 2 + 0.05, z + 0.018)), V(w * 0.19, h - 0.03, 0.035), col.lerp(GREYWOOD, m.r(0.05, 0.35)).lightened(m.r(0, 0.08)), MB.WOOD, 0.008)
	for y: float in [0.22, 0.80]:
		m.box(T(V(x - w * 0.08, h * y + 0.05, z + 0.045)), V(w * 0.74, 0.055, 0.018), Props.IRON, MB.METAL, 0.006); m.ball(V(x + w * 0.31, h * y + 0.05, z + 0.048), V(0.04, 0.04, 0.012), Props.IRON, MB.METAL, 8, 5)      # strap hinges
		for k in 3: m.ball(V(x - w * 0.36 + w * 0.26 * k, h * y + 0.05, z + 0.058), V(0.016, 0.016, 0.012), Props.IRON.lightened(0.2), MB.METAL, 6, 4)
	for sg: float in [-1.0, 1.0]: m.box(T(V(x + sg * (w / 2 + 0.055), h / 2 + 0.03, z + 0.02)), V(0.13, h + 0.12, 0.15), Props.DARKW.lerp(GREYWOOD, 0.3))
	m.box(T(V(x, h + 0.11, z + 0.03), V(0, 0, 0.012)), V(w + 0.42, 0.15, 0.19), Props.DARKW.lerp(GREYWOOD, 0.3)); var q := []; for k in 9: q.append(V(x + w * 0.33 + cos(k * TAU / 8) * 0.045, h * 0.47 + sin(k * TAU / 8) * 0.045, z + 0.06)); if k == 8: m.tube(q, range(9).map(func(_j): return 0.010), Props.IRON, MB.METAL, 5)
	m.stone(V(x, -0.01, z + 0.32), V(w * 0.72, 0.13, 0.34), STONE, 9); m.stone(V(x + 0.05, -0.05, z + 0.66), V(w * 0.62, 0.10, 0.26), STONE.darkened(0.1), 9)
	var hs := []; var hr := []; for k in 9: var a := PI * (-0.15 + 1.3 * k / 8.0); hs.append(V(x + cos(a) * 0.075, h * 0.80 + 0.16 - sin(a) * 0.085, z + 0.05)); hr.append(0.013)
	m.tube(hs, hr, Props.IRON.lightened(0.15), MB.METAL, 5)      # a horseshoe
static func _window(m: MB, x: float, y: float, z: float, w: float, h: float, col: Color, box := true, shut := true, lit := 0.40) -> void:      # y: its middle
	m.box(T(V(x, y, z - 0.05)), V(w, h, 0.03), Props.glow(LAMP, lit) if lit > 0 else Color("2c3236"), MB.SKIN)
	for k in 3: m.box(T(V(x - w / 3 + w / 3 * k, y, z - 0.028)), V(0.012 if k == 1 else 0.012, h, 0.02), Color("2a231c"), MB.METAL, 0.003)      # lead between small panes
	for k in 3: m.box(T(V(x, y - h / 3 + h / 3 * k, z - 0.028)), V(w, 0.012, 0.02), Color("2a231c"), MB.METAL, 0.003)
	var f := Props.DARKW.lerp(GREYWOOD, 0.35); m.box(T(V(x, y, z - 0.005)), V(0.045, h, 0.05), f)
	for sg: float in [-1.0, 1.0]:
		m.box(T(V(x + sg * (w / 2 + 0.035), y, z + 0.01)), V(0.085, h + 0.14, 0.12), f)
		if shut:
			var b := T(V(x + sg * (w / 2 + 0.08), y, z + 0.05), V(0, -sg * 0.35, 0)); for k in 3: m.box(b * T(V(sg * (0.055 + w * 0.145 * k), 0, 0)), V(w * 0.14, h + 0.06, 0.028), col.lerp(GREYWOOD, m.r(0.0, 0.3)), MB.WOOD, 0.007)
			for e: float in [-0.32, 0.32]: m.box(b * T(V(sg * w * 0.22, h * e, 0.022)), V(w * 0.42, 0.055, 0.020), col.darkened(0.2), MB.WOOD, 0.006)
	m.box(T(V(x, y + h / 2 + 0.05, z + 0.02)), V(w + 0.24, 0.10, 0.15), f); m.box(T(V(x, y - h / 2 - 0.05, z + 0.05)), V(w + 0.28, 0.07, 0.22), f)
	if box:
		m.box(T(V(x, y - h / 2 - 0.17, z + 0.17)), V(w + 0.12, 0.17, 0.20), Props.OLD); m.box(T(V(x, y - h / 2 - 0.09, z + 0.17)), V(w + 0.04, 0.03, 0.14), Color("3a2c20"), MB.STONE)
		for k in 16: var p := V(x + m.r(-w, w) * 0.5, y - h / 2 - 0.09, z + m.r(0.11, 0.24)); var t := m.r(0.08, 0.20); var c := Color("5f7a3c").lerp(Color("8a9a50"), m.r(0, 1)); m.tube([p, p + V(m.r(-0.03, 0.03), t * 0.6, m.r(0, 0.04)), p + V(m.r(-0.05, 0.05), t, m.r(0.01, 0.07))], [0.007, 0.014, 0.004], c, MB.SKIN, 4, 0.0, Vector3.ZERO, false); if k % 2: m.ball(p + V(m.r(-0.04, 0.04), t + 0.01, m.r(0.02, 0.07)), V(0.026, 0.018, 0.026), [Color("d8607a"), Color("e8c45a"), Color("e9e2d2"), Color("8a6ac0")][(k / 2) % 4], MB.SKIN, 6, 4)

# ---------------------------------------------------------------- roofs
## Straw in courses, the ridge along x, middle at x 0. Each course is thick at its lower lip and ragged; moss in patches; hazel rods hold the ridge. up(x): how much the eave gives way (over a dormer, a porch).
static func _thatch(m: MB, W: float, D: float, y0: float, rise: float, over := 0.42, seed_ := 0.0, col := DRY, front := 0.0, fall := 0.0) -> void:
	var L := W / 2 + 0.34
	for sg: float in [-1.0, 1.0]:
		var run := D / 2 + over + (front if sg > 0 else 0.0); var drop := rise * (D / 2 + over) / (D / 2) ; if fall > 0 and sg > 0: drop = fall
		var N := 9
		var on := func(t: float, x: float) -> Vector3: return V(x, y0 + rise - drop * t - 0.10 * sin(t * PI) + 0.035 * sin(x * 1.7 + seed_) * t - 0.05 * (1.0 - pow(absf(x) / L, 6.0)) * (1.0 - t), sg * (0.02 + run * t))      # t: 0 ridge, 1 eave
		var out := V(0, run, sg * drop).normalized()
		var hue := func(x: float, t: float) -> Color: var p := waves(x * 1.1 + seed_, t * 4.0 + sg); return col.lerp(GREYWOOD, clampf(0.10 + 0.75 * p * (0.5 + 0.6 * t), 0.0, 0.8)).lerp(MOSS, clampf((waves(x * 0.9 - 3.0 * sg + seed_, t * 2.6 + 4.0) - 0.60) * 2.4, 0.0, 0.7) if sg < 0 or t > 0.45 else 0.0)
		for r in range(N - 1, -1, -1):
			var t0 := maxf(float(r) / N - 0.05, 0.0); var t1 := (r + 1.0) / N; var lip := 0.045 if r < N - 1 else 0.13; var nx := 72; var rag := []; for k in nx + 1: rag.append(m.r(-0.007, 0.007) + 0.010 * sin(k * 0.55 + r * 2.0))
			var f := func(u: float, v: float) -> Vector3: var x := lerpf(-L, L, v); return on.call(lerpf(t0, t1 + rag[int(v * nx + 0.5)] * u, u), x) + out * (0.03 + lip * pow(u, 0.7) + 0.007 * sin(v * nx * 1.9 + r))
			m.sheet(f, 4, nx, func(u: float, v: float) -> Color: return hue.call(lerpf(-L, L, v), lerpf(t0, t1, u)).darkened(0.02 + 0.20 * (1.0 - u)), MB.STRAW, Vector2((t1 - t0) * run * 1.3, L * 2), out)
			var g := func(u: float, v: float) -> Vector3: return (f.call(1.0, v) as Vector3) - out * (lip + 0.02) * u + V(0, -0.012 * u, -sg * 0.05 * u)
			m.sheet(g, 1, nx, func(_u: float, v: float) -> Color: return hue.call(lerpf(-L, L, v), t1).darkened(0.30), MB.STRAW, Vector2(0.1, L * 2), V(0, -0.5, sg))
			for k in int((420 if r < N - 1 else 620) * (1.0 if sg > 0 else 0.35)):      # the ends of the straws
				var v := m.r(0, 1); var a: Vector3 = f.call(1.0, v) - out * m.r(0.0, lip * 0.7); var l := m.r(0.05, 0.13) * (1.0 if r < N - 1 else 1.5); var e: Vector3 = a + ((on.call(1.0, a.x) as Vector3) - (on.call(0.7, a.x) as Vector3)).normalized() * l + V(m.r(-0.02, 0.02), -0.2 * l, 0) - out * 0.25 * l; var w := m.r(0.007, 0.015); var c: Color = (hue.call(a.x, t1) as Color).lightened(m.r(-0.18, 0.16)); m.face([a - V(w, 0, 0) + out * 0.012, a + V(w, 0, 0) + out * 0.012, e], out, c, MB.SKIN if k % 7 == 0 else MB.STRAW, [Vector2(0, k), Vector2(0, k + 0.02), Vector2(0.2, k)])
			for k in 90 if sg > 0 else 25:      # and those that lie loose on top
				var u := m.r(0.1, 0.9); var v := m.r(0.01, 0.98); var a: Vector3 = f.call(u, v) + out * 0.012; var e: Vector3 = f.call(minf(u + m.r(0.25, 0.7), 1.0), clampf(v + m.r(-0.006, 0.006), 0, 1)) + out * 0.016; var w := m.r(0.004, 0.009); m.face([a - V(w, 0, 0), a + V(w, 0, 0), e], out, (hue.call(a.x, t0) as Color).lightened(m.r(-0.10, 0.22)), MB.STRAW, [Vector2(0, k), Vector2(0, k + 0.02), Vector2(0.3, k)])
		for e: float in [-1.0, 1.0]:      # the verge: a roll along each gable
			var q := []; var rr := []; for j in 9: q.append(on.call(j / 8.0 * 1.01, e * L) + out * 0.03); rr.append(Vector2(0.085, 0.10))
			m.tube(q, rr, hue.call(e * L, 0.6).darkened(0.22), MB.STRAW, 9, 0.10)
		m.sheet(func(a: float, b: float) -> Vector3: return on.call(b, lerpf(-L + 0.04, L - 0.04, a)) - out * 0.05, 2, 4, Color("4a3d2a"), MB.STRAW, Vector2(W, rise), -out)
		# the ridge cap: its hem cut in scallops, held by rods crossed over it
		var hem := func(x: float) -> float: return 0.155 + 0.035 * absf(sin(x * PI / 0.62))
		m.sheet(func(u: float, v: float) -> Vector3: var x := lerpf(-L - 0.03, L + 0.03, v); return on.call(u * (hem.call(x) as float), x) + out * (0.100 + 0.02 * sin(u * PI)) + V(0, 0.07 * (1.0 - u), 0), 4, 72, func(_u: float, v: float) -> Color: return col.lerp(GREYWOOD, 0.28 + 0.2 * waves(v * 9.0, sg)), MB.STRAW, Vector2(0.4, L * 2), out)
		m.sheet(func(u: float, v: float) -> Vector3: var x := lerpf(-L - 0.03, L + 0.03, v); return on.call(hem.call(x) as float, x) + out * lerpf(0.100, 0.03, u), 1, 72, col.darkened(0.45), MB.STRAW, Vector2(0.1, L * 2), V(0, -0.4, sg))
		for t: float in [0.035, 0.125]: m.tube([on.call(t, -L) + out * 0.135, on.call(t, 0.0) + out * 0.135, on.call(t, L) + out * 0.135], [0.013, 0.013, 0.013], Props.OAK.darkened(0.2), MB.WOOD, 5)
		var n := int(L * 2 / 0.36); for k in n: var x0 := lerpf(-L + 0.05, L - 0.05, float(k) / n); var x1 := lerpf(-L + 0.05, L - 0.05, (k + 1.0) / n); m.tube([on.call(0.035 if k % 2 else 0.125, x0) + out * 0.140, on.call(0.125 if k % 2 else 0.035, x1) + out * 0.140], [0.010, 0.010], Props.OAK, MB.WOOD, 4)
	var top := []; var tr := []; for k in 13: top.append(V(lerpf(-L - 0.05, L + 0.05, k / 12.0), y0 + rise + 0.14 - 0.05 * (1.0 - pow(absf(k / 6.0 - 1.0), 6.0)), 0)); tr.append(Vector2(0.085, 0.10))
	m.tube(top, tr, col.lerp(GREYWOOD, 0.35), MB.STRAW, 10, 0.06)
static func _weights(m: MB, W: float, D: float, y0: float, rise: float, over: float, n: int) -> void:      # ropes across the straw, a stone at each end: the wind from the sea is strong
	for k in n:
		var x := lerpf(-W / 2, W / 2, (k + 0.5) / n)
		for sg: float in [-1.0, 1.0]:
			var q := []; var rr := []; for j in 9: var t := j / 8.0; q.append(V(x + 0.02 * sin(j * 2.0), y0 + rise + 0.29 - (rise * (D / 2 + over) / (D / 2)) * t - 0.06 * sin(t * PI), sg * (0.02 + (D / 2 + over + 0.12) * t))); rr.append(0.016)
			q.append(V(x, y0 - rise * over / (D / 2) - 0.16, sg * (D / 2 + over + 0.14))); rr.append(0.016); m.tube(q, rr, Props.ROPE, MB.STRAW, 5); m.stone(q[-1] - V(0, 0.09, 0), V(0.09, 0.12, 0.09), STONE, 8)
## One shingle: its face, the lower end and the two edges; what lies under the next one is left out.
static func _shake(m: MB, t: Transform3D, size: Vector3, col: Color, sg: float) -> void:
	var s := size / 2; var b := 0.006; var c := m.shade(col); var o := Vector2(m.r(0, 40), m.r(0, 40)); var up := s.y
	var put := func(q: Array, out: Vector3, d: float) -> void: m.face(q.map(func(p): return t * (p as Vector3)), t.basis * out, c.darkened(d), MB.WOOD, q.map(func(p): return o + Vector2(p.z, p.x + p.y)))
	put.call([V(-s.x + b, up, -sg * s.z), V(s.x - b, up, -sg * s.z), V(s.x - b, up, sg * (s.z - b)), V(-s.x + b, up, sg * (s.z - b))], Vector3.UP, 0.0); put.call([V(-s.x + b, up, sg * (s.z - b)), V(s.x - b, up, sg * (s.z - b)), V(s.x, up - b, sg * s.z), V(-s.x, up - b, sg * s.z)], V(0, 1, sg), 0.0)
	put.call([V(-s.x, up - b, sg * s.z), V(s.x, up - b, sg * s.z), V(s.x, -up - 0.02, sg * s.z), V(-s.x, -up - 0.02, sg * s.z)], V(0, 0, sg), 0.10)
	for e: float in [-1.0, 1.0]: put.call([V(e * (s.x - b), up, -sg * s.z), V(e * (s.x - b), up, sg * (s.z - b)), V(e * s.x, up - 0.02, sg * s.z), V(e * s.x, up - 0.02, -sg * s.z)], V(e, 0.3, 0), 0.12)
## Shingles split by hand: each its own length, tone and tilt, some slipped, moss where the sun does not come.
static func _shingles(m: MB, W: float, D: float, y0: float, rise: float, over := 0.30, col := SHINGLE, seed_ := 0.0, sides := [-1.0, 1.0]) -> void:
	var a := atan2(rise, D / 2); var long := Vector2(D / 2 + over, rise * (D / 2 + over) / (D / 2)).length(); var rows := int(long / 0.19); var L := W / 2 + 0.24
	for sg: float in sides:
		for j in rows:
			var x := -L - m.r(0, 0.1)
			while x < L:
				var w := m.r(0.10, 0.21); var mid := clampf(x + w / 2, -L + 0.04, L - 0.04); x += w; var t := (j + 0.5) / rows; var slip := m.r(0.0, 0.035) + (0.07 if m.rng.randf() < 0.03 else 0.0); var d := long * t + slip; var c := col.lerp(Color("a39a88"), m.r(0, 0.55)).lerp(Color("5d4c3a"), m.r(0, 0.45)).darkened(m.r(0, 0.18)); c = c.lerp(MOSS, clampf((waves(mid * 1.2 + seed_, t * 5.0 + sg) - 0.60) * 2.6, 0.0, 0.75) if sg < 0 or t > 0.5 else 0.0)
				_shake(m, T(V(mid, y0 + rise - sin(a) * d + 0.055, sg * cos(a) * d), V(sg * (a - 0.075 + m.r(-0.02, 0.03)), m.r(-0.03, 0.03), m.r(-0.02, 0.02))), V(w * 0.94, 0.026, long / rows * 1.75), c, sg)
		m.sheet(func(u: float, v: float) -> Vector3: return V(lerpf(-L + 0.03, L - 0.03, u), y0 + rise - sin(a) * long * v - 0.02, sg * cos(a) * long * v), 1, 1, Color("3c3228"), MB.WOOD, Vector2(W, long), V(0, -1, -sg))
		for e: float in [-1.0, 1.0]: m.board(V(e * L, y0 + rise + 0.0, 0), V(e * L, y0 + rise - sin(a) * long, sg * cos(a) * long), 0.05, 0.17, GREYWOOD.darkened(0.2), V(0, 1, 0))      # barge boards
		for k in int(W / 0.55) + 1: var x := lerpf(-W / 2 + 0.1, W / 2 - 0.1, float(k) / int(W / 0.55)); m.board(V(x, y0 - 0.06, sg * D / 2 * 0.9), V(x, y0 + rise - sin(a) * (long - 0.04) - 0.06, sg * cos(a) * (long - 0.04)), 0.07, 0.09, Props.DARKW)      # rafter ends
	for sg: float in [-1.0, 1.0]: m.board(V(-L - 0.03, y0 + rise + 0.06, sg * 0.06), V(L + 0.03, y0 + rise + 0.06, sg * 0.06), 0.16, 0.035, GREYWOOD.darkened(0.12), V(0, 1, sg * 0.9))
## A chimney of beach stones with a lead skirt, a slate on four stones, and soot at the top.
static func _chimney(m: MB, x: float, z: float, y0: float, y1: float, w := 0.52) -> void:
	var y := y0
	while y < y1:
		var hh := minf(m.r(0.13, 0.20), y1 - y + 0.03); var k := (y - y0) / (y1 - y0); var ww := w * (1.12 - 0.16 * k)
		for side in 4:
			var b := T(V(x, y + hh / 2, z), V(0, PI / 2 * side, 0)); var a := -ww / 2 + (0.06 if side % 2 else -0.02)
			while a < ww / 2 - 0.05: var l := minf(m.r(0.14, 0.27), ww / 2 + 0.02 - a); m.box(b * T(V(a + l / 2, 0, ww / 2 - 0.07), V(0, m.r(-0.06, 0.06), m.r(-0.04, 0.04))), V(l - 0.015, hh - 0.014, 0.17), STONE.lerp([Color("8b8578"), Color("b3a68e"), Color("7d7f7e")][m.rng.randi() % 3], m.r(0.2, 0.9)).darkened(m.r(0, 0.15) + 0.45 * smoothstep(0.75, 1.0, k)), MB.STONE, 0.035); a += l
		y += hh
	m.box(T(V(x, (y0 + y1) / 2, z)), V(w * 0.72, y1 - y0, w * 0.72), Color("48433b"), MB.STONE, 0.01); m.box(T(V(x, y1 - 0.02, z)), V(w * 0.45, 0.10, w * 0.45), Color("0d0b0a"), MB.STONE, 0.01)
	for sx: float in [-1.0, 1.0]: for sz: float in [-1.0, 1.0]: m.stone(V(x + sx * w * 0.36, y1 + 0.07, z + sz * w * 0.36), V(0.075, 0.09, 0.075), STONE.darkened(0.3), 6)
	m.box(T(V(x, y1 + 0.17, z), V(0.03, 0.12, 0.02)), V(w * 1.16, 0.045, w * 1.16), Color("5f646a"), MB.STONE, 0.015)
static func _lantern(m: MB, p: Vector3) -> void:      # hangs from p
	var i := Props.IRON.darkened(0.15); m.tube([p, p - V(0, 0.10, 0)], [0.008, 0.008], i, MB.METAL, 4); m.tube([p - V(0, 0.09, 0), p - V(0, 0.16, 0)], [0.02, 0.10], i, MB.METAL, 6); m.tube([p - V(0, 0.17, 0), p - V(0, 0.35, 0)], [0.068, 0.068], Props.glow(LAMP, 0.85), MB.SKIN, 6)
	for k in 6: var a := k * TAU / 6; m.tube([p + V(cos(a) * 0.075, -0.16, sin(a) * 0.075), p + V(cos(a) * 0.075, -0.36, sin(a) * 0.075)], [0.008, 0.008], i, MB.METAL, 4)
	m.tube([p - V(0, 0.35, 0), p - V(0, 0.39, 0)], [0.09, 0.08], i, MB.METAL, 6)
static func _bucket(m: MB, p: Vector3, s := 1.0) -> void:
	m.tube([p, p + V(0, 0.30, 0) * s], [0.13 * s, 0.17 * s], Props.OLD, MB.WOOD, 12, 0.01); m.tube([p + V(0, 0.29, 0) * s, p + V(0, 0.295, 0) * s], [0.15 * s, 0.15 * s], Color("22303a"), MB.METAL, 12); for y: float in [0.07, 0.23]: m.tube([p + V(0, y - 0.012, 0) * s, p + V(0, y + 0.012, 0) * s], [(0.142 + 0.13 * y) * s, (0.144 + 0.13 * y) * s], Props.IRON, MB.METAL, 12)
	m.tube(range(9).map(func(k): var a: float = PI * k / 8.0; return p + V(cos(a) * 0.17, 0.29 + sin(a) * 0.17, 0.02) * s), range(9).map(func(_k): return 0.009 * s), Props.ROPE, MB.STRAW, 4)

# ---------------------------------------------------------------- the houses
static func _cottage(m: MB, i: int) -> void:      # its door to +z. One limewashed under straw, one of boards under shingles
	var W := 4.1; var D := 2.9; var H := 1.86; var R := 1.75; var side: float = [1.0, -1.0][i]; var paint: Color = [Shore.SEA, Color("8a5a3c")][i]; var z := D / 2; var dx := -0.42 * side; var wx := 1.15 * side; var holes := [[dx, 0.0, 0.95, 1.62], [wx, 0.86, 0.66, 0.60]]; var flat := func(_x: float) -> float: return H
	var gable := func(x: float) -> float: return H + 0.07 + R * (1.0 - absf(x) / (D / 2)) * 0.96
	_rubble(m, V(-W / 2, 0, z), V(W / 2, 0, z), 0.56, 0.32, STONE, [[W / 2 + dx, -1, 0.95, 3]]); _rubble(m, V(-W / 2, 0, -z), V(W / 2, 0, -z), 0.56, 0.32, STONE)
	for x: float in [-W / 2, W / 2]: _rubble(m, V(x, 0, -z), V(x, 0, z), 0.56, 0.32, STONE)
	m.box(T(V(0, 0.95, 0)), V(W - 0.40, 1.7, D - 0.40), Color("2b231c"))
	for turn in 4:
		m.at = T(Vector3.ZERO, V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var top: Callable = flat if turn % 2 == 0 else gable; var hs := holes if turn == 0 else ([[0.0, 0.92, 0.50, 0.50]] if turn == (1 if i else 3) else [])
		if i == 0: _wash(m, -w / 2, w / 2, 0.52, top, d + 0.02, turn * 2.0, hs)
		else: _planks(m, -w / 2, w / 2, 0.54, top, d + 0.03, GREYWOOD, hs)
		if turn != 0 and hs: _window(m, 0.0, 1.17, d + 0.05, 0.46, 0.46, paint, false, true)
		for e: float in [-1.0, 1.0]: m.board(V(e * (w / 2 - 0.02), 0.45, d + 0.02), V(e * (w / 2 - 0.02), H - 0.06, d + 0.02), 0.17, 0.15, Props.DARKW.lerp(GREYWOOD, 0.25), V(0, 0, 1))
		if turn % 2 == 0: m.board(V(-w / 2 - 0.12, H - 0.17, d + 0.02), V(w / 2 + 0.12, H - 0.17, d + 0.02), 0.15, 0.15, Props.DARKW.lerp(GREYWOOD, 0.25))
		else:
			m.board(V(-w / 2, H, d + 0.05), V(w / 2, H, d + 0.05), 0.12, 0.13, Props.DARKW.lerp(GREYWOOD, 0.25)); m.board(V(0, H, d + 0.05), V(0, H + R * 0.9, d + 0.05), 0.12, 0.10, Props.DARKW, V(0, 0, 1))
			if i == 0: for e: float in [-1.0, 1.0]: m.board(V(e * D * 0.30, H, d + 0.05), V(e * 0.06, H + R * 0.55, d + 0.05), 0.10, 0.10, Props.DARKW, V(0, 0, 1))
	m.at = Transform3D.IDENTITY; _door(m, dx, z + 0.03, 0.80, 1.50, paint); _window(m, wx, 1.16, z + 0.07, 0.62, 0.56, paint)
	if i == 0: _thatch(m, W, D, H + 0.13, R, 0.40, 1.0); _weights(m, W, D, H + 0.15, R, 0.40, 4)
	else: _shingles(m, W, D, H + 0.08, R, 0.36, SHINGLE, 3.0)
	_chimney(m, -1.62 * side, -0.5, H + 0.5, H + R + 0.62)
	# at the wall: a net on pegs with corks, floats, an oar, a barrel under the eave, baskets, firewood
	Shore.net(m, func(u: float, v: float) -> Vector3: return V(-side * lerpf(1.02, 1.92, u), 1.50 - v * (0.76 + 0.16 * sin(u * PI)) - 0.10 * sin(u * PI), z + 0.16 + 0.05 * sin(u * 11.0) * v), 11, 10, Shore.NET, 0.007)
	for k in 3: m.tube([V(-side * (1.02 + 0.45 * k), 1.50, z), V(-side * (1.02 + 0.45 * k), 1.53, z + 0.20)], [0.018, 0.014], Props.OAK, MB.WOOD, 5)
	for k in 4: Shore._float(m, V(-side * (1.10 + 0.23 * k), 0.70 - 0.10 * sin((k + 0.5) / 4.0 * PI), z + 0.24), 0.055, Shore.CORK if k % 2 else Shore.SAIL)
	for k in 3: Shore._float(m, V(side * (W / 2 - 0.10), 1.28 - 0.18 * k, z + 0.22), 0.085 + 0.012 * k, [Shore.SAIL, Color("d9b25c"), Color("5f8f86")][k])
	m.at = T(V(side * (W / 2 + 0.24), 0, z - 0.5), V(0.0, 0.4, side * 0.10)); Shore._oar(m, V(0, 0, 0), V(0, 1.18, 0)); m.at = Transform3D.IDENTITY; Props.barrel(m, V(side * (W / 2 - 0.28), 0, z + 0.52), 0.76); _basket(m, V(-side * 1.15, 0, z + 0.55), 0.24, 1 + i); _lantern(m, V(dx + 0.60 * side, 1.50, z + 0.24)); m.tube([V(dx + 0.60 * side, 1.54, z + 0.05), V(dx + 0.60 * side, 1.51, z + 0.27)], [0.014, 0.012], Props.IRON, MB.METAL, 5)
	for k in 3: Shore.fish(m, T(V(side * (1.66 + 0.10 * k), 1.50, z + 0.15), V(0, 0.3 * k, 0.0)), 0.30)

static func _long_house(m: MB, i: int) -> void:      # the big house: a deep porch where the nets are mended, straw down to a man's head
	var W := 5.7; var D := 2.9; var H := 2.02; var R := 1.95; var z := D / 2; var side: float = [1.0, -1.0][i]; var paint: Color = [Color("7c8f5e"), Color("a8593c")][i]; var dx := -0.30 * side; var w1 := 1.50 * side; var w2 := -1.75 * side
	var gable := func(x: float) -> float: return H + 0.06 + R * (1.0 - absf(x) / (D / 2)) * 0.96
	var lee := func(z_: float) -> float: return H + R - 0.02 - 2.22 * z_ / 2.45 if z_ > 0 else gable.call(z_)
	_rubble(m, V(-W / 2, 0, z), V(W / 2, 0, z), 0.72, 0.34, STONE, [[W / 2 + dx, -1, 1.02, 3]]); _rubble(m, V(-W / 2, 0, -z), V(W / 2, 0, -z), 0.72, 0.34, STONE)
	for x: float in [-W / 2, W / 2]: _rubble(m, V(x, 0, -z), V(x, 0, z), 0.72, 0.34, STONE)
	m.box(T(V(0, 1.0, 0)), V(W - 0.4, 1.8, D - 0.4), Color("2b231c"))
	for turn in 4:
		m.at = T(Vector3.ZERO, V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var hs := [[dx, 0.0, 1.02, 1.72], [w1, 0.96, 0.78, 0.62], [w2, 0.96, 0.78, 0.62]] if turn == 0 else [[0.0, 1.0, 0.50, 0.54]] if turn % 2 else []
		if turn % 2 == 0: _wash(m, -w / 2, w / 2, 0.68, func(_x: float) -> float: return H + (0.42 if turn == 0 else 0.0), d + 0.02, turn + 5.0, hs)
		else: _wash(m, -w / 2, w / 2, 0.68, func(_x: float) -> float: return H, d + 0.02, turn + 5.0, hs); _planks(m, -w / 2 + 0.02, w / 2 - 0.02, H + 0.05, func(x: float) -> float: return lee.call(x if turn == 3 else -x), d + 0.06, GREYWOOD); _window(m, 0.0, 1.27, d + 0.06, 0.46, 0.50, paint, false)
		var n := 5 if turn % 2 == 0 else 3
		for k in n: var x := lerpf(-w / 2 + 0.03, w / 2 - 0.03, k / (n - 1.0)); if turn == 0 and k == 2 or (turn % 2 and k == 1): continue; m.board(V(x, 0.66, d + 0.03), V(x, H, d + 0.03), 0.15, 0.12, Props.DARKW.lerp(GREYWOOD, 0.2), V(0, 0, 1))
		m.board(V(-w / 2 - 0.1, H - (0.0 if turn % 2 else 0.16), d + 0.05), V(w / 2 + 0.1, H - (0.0 if turn % 2 else 0.16), d + 0.05), 0.15, 0.15, Props.DARKW.lerp(GREYWOOD, 0.2))
	m.at = Transform3D.IDENTITY; _door(m, dx, z + 0.03, 0.88, 1.60, paint); _window(m, w1, 1.27, z + 0.07, 0.72, 0.58, paint); _window(m, w2, 1.27, z + 0.07, 0.72, 0.58, paint, false)
	_thatch(m, W, D, H + 0.10, R, 0.40, 4.0 + i, DRY, 0.60, 2.22); _chimney(m, 1.9, -0.5, H + 0.6, H + R + 0.70, 0.60)
	for x: float in [-W / 2 + 0.05, -W / 6.0, W / 6.0, W / 2 - 0.05]:      # the porch
		m.stone(V(x, 0.02, z + 0.78), V(0.17, 0.13, 0.17), STONE, 8); m.tube([V(x, 0.08, z + 0.78), V(x + 0.01, 0.9, z + 0.78), V(x, 1.66, z + 0.78)], [0.075, 0.065, 0.06], Props.OAK.lerp(GREYWOOD, 0.6), MB.BARK, 8, 0.05)
		m.board(V(x, 1.30, z + 0.78), V(x + 0.28 * (-1.0 if x > 0 else 1.0), 1.62, z + 0.78), 0.07, 0.07, Props.OLD, V(0, 0, 1))
	m.board(V(-W / 2 - 0.15, 1.68, z + 0.78), V(W / 2 + 0.15, 1.68, z + 0.78), 0.12, 0.13, Props.OLD)
	Shore.net(m, func(u: float, v: float) -> Vector3: return V(-side * lerpf(1.05, 2.70, u), 1.62 - v * (0.95 + 0.14 * sin(u * 8.0)), z + 0.84 + 0.08 * sin(u * 13.0) * v), 18, 11, Shore.NET, 0.007); for k in 7: Shore._float(m, V(-side * (1.15 + 0.24 * k), 0.66 - 0.12 * sin(k * 1.9), z + 0.90), 0.052, Shore.CORK if k % 3 else Shore.SAIL)
	for q in [[w1, 0.42, 1.25]]: m.board(V(q[0] - q[2] / 2, q[1], z + 0.42), V(q[0] + q[2] / 2, q[1], z + 0.42), 0.30, 0.06, GREYWOOD); for e: float in [-0.45, 0.45]: m.board(V(q[0] + e, 0, z + 0.42), V(q[0] + e, q[1], z + 0.42), 0.24, 0.07, Props.OLD, V(1, 0, 0))
	_basket(m, V(w1 + 0.35 * side, 0.45, z + 0.42), 0.17, 0); Props.barrel(m, V(side * (W / 2 - 0.2), 0, z + 0.45), 0.8); _bucket(m, V(dx + 0.75 * side, 0, z + 0.45)); _lantern(m, V(w1, 1.62, z + 0.78))
	for k in 6: Shore.fish(m, T(V(side * (0.75 + 0.13 * k), 1.60, z + 0.80), V(0, m.r(-0.5, 0.5), 0)), m.r(0.28, 0.38), [Shore.FISH, Color("a8937a"), Color("8a9a8c")][k % 3])

static func _net_loft(m: MB) -> void:      # two floors: stone below for salt and barrels, boards above where the nets hang; stairs outside, a hoist under the gable that looks to +z
	var W := 3.4; var D := 3.3; var H := 1.95; var U := 1.75; var R := 1.70; var z := D / 2; var X := W / 2; var Y := H + 0.16; var dark := Props.DARKW.lerp(GREYWOOD, 0.25)
	_rubble(m, V(-X, 0, z), V(X, 0, z), H, 0.36, STONE, [[X, -1, 1.35, 2.70]]); _rubble(m, V(-X, 0, -z), V(X, 0, -z), H, 0.36, STONE)
	for x: float in [-X, X]: _rubble(m, V(x, 0, -z), V(x, 0, z), H, 0.36, STONE)
	m.box(T(V(0, 0.95, -0.2)), V(W - 0.5, 1.8, D - 0.8), Color("1d1713")); _double(m, 0.0, z + 0.10, 1.30, 1.62, Color("4f6f72"))
	for k in 6: var x := lerpf(-X + 0.1, X - 0.1, k / 5.0); m.board(V(x, H + 0.04, -z - 0.25), V(x, H + 0.04, z + 0.38), 0.13, 0.15, dark)      # beams that carry the upper floor out over the street
	m.at = T(V(0, 0, 0)); m.box(T(V(0, H + 0.15, 0.06)), V(W + 0.25, 0.08, D + 0.55), GREYWOOD.darkened(0.2)); m.box(T(V(0, Y + U / 2, 0.05)), V(W - 0.2, U, D + 0.1), Color("2b231c"))
	var tip := func(x: float) -> float: return Y + U + R * (1.0 - absf(x) / X) * 0.95 - 0.02      # the ridge runs along z here
	var zf := z + 0.26; var hs := [[0.0, Y + 0.10, 0.92, 1.40], [-1.12, Y + 0.62, 0.46, 0.60], [1.12, Y + 0.62, 0.46, 0.60]]; _planks(m, -X, X, Y, tip, zf, GREYWOOD.lerp(Color("7f8f8c"), 0.35), hs)
	m.box(T(V(0, Y + 0.80, zf - 0.10)), V(0.90, 1.38, 0.03), Color("3a2c20")); Shore.net(m, func(u: float, v: float) -> Vector3: return V(lerpf(-0.44, 0.10, u), Y + 1.44 - v * (0.95 + 0.12 * sin(u * 6.0)), zf - 0.04 + 0.03 * sin(u * 14.0)), 8, 11, Shore.NET, 0.007); for k in 3: Shore._float(m, V(0.20 + 0.10 * k, Y + 1.10 - 0.16 * k, zf - 0.02), 0.07, [Shore.SAIL, Color("d9b25c"), Shore.CORK][k])
	for e: float in [-1.0, 1.0]: m.box(T(V(e * 0.74, Y + 0.80, zf + 0.10), V(0, -e * 0.5, 0)), V(0.48, 1.36, 0.045), Color("4f6f72")); m.box(T(V(e * 0.50, Y + 0.80, zf + 0.03)), V(0.10, 1.50, 0.12), dark); _window(m, e * 1.12, Y + 0.92, zf + 0.05, 0.42, 0.54, Color("4f6f72"), false, false)
	m.box(T(V(0, Y + 1.58, zf + 0.03)), V(1.20, 0.12, 0.14), dark); m.board(V(-X - 0.05, Y + U, zf + 0.05), V(X + 0.05, Y + U, zf + 0.05), 0.12, 0.13, dark)
	for turn in [1, 3]: m.at = T(V(0, 0, 0), V(0, PI / 2 * turn, 0)); _planks(m, -z - 0.24, z + 0.24, Y, func(_x: float) -> float: return Y + U, X + 0.02, GREYWOOD.lerp(Color("7f8f8c"), 0.35), [[-0.9 if turn == 1 else 0.9, Y + 0.62, 0.46, 0.60]] if turn == 3 else []); if turn == 3: _window(m, 0.9, Y + 0.92, X + 0.05, 0.42, 0.54, Color("4f6f72"), false)
	m.at = T(V(0, 0, 0), V(0, PI, 0)); _planks(m, -X, X, Y, tip, z + 0.2, GREYWOOD)
	m.at = T(Vector3.ZERO, V(0, PI / 2, 0)); _shingles(m, D + 0.5, W, Y + U, R, 0.34, Color("6f6a62"), 6.0); m.at = Transform3D.IDENTITY; _chimney(m, 1.15, -0.95, Y + U + 0.2, Y + U + R + 0.35, 0.50)
	# the hoist
	var top := Y + U + R * 0.60; m.board(V(0, top, z - 0.3), V(0, top, zf + 0.95), 0.13, 0.15, dark); var q := []; for k in 11: q.append(V(0, top - 0.16 + cos(k * TAU / 10) * 0.10, zf + 0.80 + sin(k * TAU / 10) * 0.10)); if k == 10: m.tube(q, range(11).map(func(_j): return 0.022), Props.OAK, MB.WOOD, 6)
	m.tube([V(0, top - 0.10, zf + 0.90), V(0, 2.6, zf + 0.90), V(0, 1.75, zf + 0.90)], [0.014, 0.014, 0.014], Props.ROPE, MB.STRAW, 5); for a in 4: m.tube([V(0, 1.78, zf + 0.90), V(cos(a * PI / 2 + 0.7) * 0.25, 1.38, zf + 0.90 + sin(a * PI / 2 + 0.7) * 0.25)], [0.010, 0.010], Props.ROPE, MB.STRAW, 4)
	_basket(m, V(0, 1.08, zf + 0.90), 0.27, 1)
	# the stairs up the side at +x
	for k in 9: var y := 0.20 + 0.21 * k; var zz := z + 0.55 - 0.27 * k; m.board(V(X + 0.20, y, zz), V(X + 0.88, y, zz), 0.27, 0.05, GREYWOOD.darkened(m.r(0, 0.2)))
	for x: float in [X + 0.22, X + 0.86]: m.board(V(x, 0.0, z + 0.85), V(x, H + 0.05, z - 1.82), 0.06, 0.20, dark, V(0, 1, 0))
	for k in 4: m.tube([V(X + 0.90, 0.15 + 0.62 * k, z + 0.55 - 0.80 * k), V(X + 0.90, 1.05 + 0.62 * k, z + 0.55 - 0.80 * k)], [0.035, 0.03], dark, MB.WOOD, 6)
	m.tube([V(X + 0.90, 1.02, z + 0.60), V(X + 0.90, 2.90, z - 1.88)], [0.035, 0.035], Props.OAK, MB.WOOD, 6); m.board(V(X + 0.55, H + 0.08, -z + 0.1), V(X + 0.55, H + 0.08, -z + 1.3), 0.80, 0.07, GREYWOOD); m.board(V(X + 0.85, 0, -z + 0.2), V(X + 0.85, H + 0.05, -z + 0.2), 0.12, 0.12, dark, V(1, 0, 0))
	# a big net hung out of the upper window to dry, and what stands below
	Shore.net(m, func(u: float, v: float) -> Vector3: return V(lerpf(-1.62, -0.62, u), Y + 0.35 - v * (1.35 + 0.16 * sin(u * 7.0)), zf + 0.18 + 0.12 * sin(v * PI) + 0.05 * sin(u * 12.0)), 13, 15, Shore.NET.lerp(Shore.SEA, 0.3), 0.007); for k in 5: Shore._float(m, V(-1.55 + 0.21 * k, Y - 1.05 - 0.08 * sin(k * 2.0), zf + 0.25), 0.055, Shore.SAIL if k % 2 else Shore.CORK)
	Props.barrel(m, V(1.20, 0, z + 0.55), 0.85); Props.barrel(m, V(1.52, 0, z + 1.00), 0.7, Props.OLD); Props.crate(m, V(-1.30, 0, z + 0.60), 0.52, 0.2); Props.crate(m, V(-1.26, 0.52, z + 0.58), 0.40, 0.5); _lantern(m, V(-0.95, 1.92, z + 0.40)); Shore._coil(m, V(-0.75, 0, z + 1.0), 0.22)
static func _double(m: MB, x: float, z: float, w: float, h: float, col: Color) -> void:      # a wide door of two leaves, one ajar
	var f := Props.DARKW.lerp(GREYWOOD, 0.3)
	for e: float in [-1.0, 1.0]:
		var b := T(V(x + e * w / 2, h / 2 + 0.04, z), V(0, -e * (0.85 if e > 0 else 0.04), 0)); for k in 4: m.box(b * T(V(-e * (w * 0.065 + w * 0.125 * k), 0, 0)), V(w * 0.12, h - 0.03, 0.045), col.lerp(GREYWOOD, m.r(0.05, 0.4)), MB.WOOD, 0.008)
		for y: float in [-0.36, 0.0, 0.36]: m.box(b * T(V(-e * w * 0.25, h * y, 0.035)), V(w * 0.47, 0.08, 0.03), col.darkened(0.25)); m.box(b * T(V(-e * w * 0.12, h * y, 0.055)), V(w * 0.22, 0.045, 0.014), Props.IRON, MB.METAL, 0.004)
		m.box(T(V(x + e * (w / 2 + 0.07), h / 2, z - 0.02)), V(0.15, h + 0.1, 0.22), f)
	m.box(T(V(x, h + 0.14, z)), V(w + 0.55, 0.20, 0.26), f)

static func _boat_shed(m: MB) -> void:      # open to +z: posts, a straw roof, a boat on the stocks with half her planks
	var W := 3.3; var D := 4.2; var H := 1.75; var dark := Props.OLD.lerp(GREYWOOD, 0.4)
	for x: float in [-W / 2, W / 2]:
		for k in 4: var zz := lerpf(-D / 2 + 0.1, D / 2 - 0.1, k / 3.0); m.stone(V(x, 0.0, zz), V(0.2, 0.14, 0.2), STONE, 8); m.tube([V(x, 0.05, zz), V(x + m.r(-0.03, 0.03), 0.9, zz), V(x, H + 0.05, zz)], [0.10, 0.085, 0.08], dark, MB.BARK, 9, 0.05); m.board(V(x, H - 0.45, zz), V(x * 0.62, H + 0.18, zz), 0.09, 0.08, dark, V(0, 0, 1))
		m.board(V(x, H, -D / 2 - 0.15), V(x, H, D / 2 + 0.15), 0.15, 0.15, dark)
		m.at = T(Vector3.ZERO, V(0, PI / 2 * signf(x), 0)); _planks(m, -D / 2 + 0.1, D / 2 - 0.1 , 0.10, func(_x: float) -> float: return 1.12, W / 2 + 0.02, GREYWOOD); m.at = Transform3D.IDENTITY
	for k in 4: var zz := lerpf(-D / 2 + 0.1, D / 2 - 0.1, k / 3.0); m.board(V(-W / 2, H + 0.08, zz), V(W / 2, H + 0.08, zz), 0.12, 0.13, dark)
	m.at = T(Vector3.ZERO, V(0, PI, 0)); _planks(m, -W / 2, W / 2, 0.05, func(x: float) -> float: return H + 1.5 * (1.0 - absf(x) / (W / 2)) * 0.95, D / 2 - 0.02, GREYWOOD.darkened(0.1)); m.at = Transform3D.IDENTITY
	m.at = T(Vector3.ZERO, V(0, PI / 2, 0)); _thatch(m, D, W, H + 0.24, 1.42, 0.40, 8.0, DRY.lerp(GREYWOOD, 0.25)); m.at = Transform3D.IDENTITY
	m.at = T(V(0.12, 0.46, 0.15), V(0, -PI / 2, 0)); Shore.hull(m, 3.5, 0.72, 0.62, Color("c98a3c"), true, 6); m.at = Transform3D.IDENTITY
	for zz: float in [-1.0, 0.2, 1.3]: m.board(V(-0.55, 0.36, zz), V(0.80, 0.36, zz), 0.14, 0.13, Props.OAK); for e: float in [-0.42, 0.66]: m.board(V(e, 0, zz), V(e, 0.36, zz), 0.13, 0.13, Props.OLD, V(0, 0, 1))
	for k in 5: m.board(V(-1.30 + 0.05 * k, 0.12 + 0.05 * k, -1.7), V(-1.28 + 0.05 * k, 0.12 + 0.05 * k, 1.5 - 0.2 * k), 0.20, 0.04, Color("b98f5c").darkened(m.r(0, 0.2)))      # new planks, still yellow
	for k in 22: m.ball(V(m.r(-1.0, 1.1), 0.015, m.r(0.6, 2.3)), V(0.055, 0.012, 0.03), Color("d0ac74").darkened(m.r(0, 0.2)), MB.STRAW, 6, 3, Basis(Vector3.UP, m.r(0, TAU)))      # shavings
	m.tube([V(1.28, 1.35, 1.9), V(1.28, 0.95, 1.9)], [0.02, 0.018], Props.OAK, MB.WOOD, 5); m.box(T(V(1.28, 1.36, 1.93)), V(0.08, 0.10, 0.24), Props.IRON, MB.METAL); _bucket(m, V(-1.0, 0, 1.95)); Props.barrel(m, V(1.15, 0, 1.75), 0.7, Color("4a4038"))

static func _smokehouse(m: MB) -> void:      # round, of stone, with a tall straw hat; herring over the smoke
	var R := 1.0; var n := 0.0; var y := -0.08
	while y < 1.62:
		var hh := m.r(0.15, 0.24); var rr := R * (1.0 - 0.10 * y / 1.6); var a := m.r(0, 0.4); var end := a + TAU
		while a < end - 0.05:
			var w := minf(m.r(0.20, 0.42) / rr, end - a); var mid := a + w / 2; a += w; n = absf(wrapf(mid - PI / 2, -PI, PI))
			if n < 0.36 and y < 1.18: continue
			m.box(T(V(cos(mid) * rr, y + hh / 2, sin(mid) * rr), V(0, -mid + PI / 2 + m.r(-0.05, 0.05), m.r(-0.05, 0.05))), V(w * rr * 0.97, hh - 0.018, 0.30), STONE.lerp([Color("8b8578"), Color("b3a68e"), Color("7d7f7e"), Color("a48f78")][m.rng.randi() % 4], m.r(0.2, 0.9)).darkened(m.r(0, 0.2) + 0.25 * smoothstep(1.0, 1.6, y)), MB.STONE, 0.045)
		y += hh
	m.tube([V(0, 0, 0), V(0, 1.6, 0)], [0.80, 0.74], Color("1a1310"), MB.STONE, 16); m.box(T(V(0, 1.24, 0.93)), V(0.92, 0.15, 0.30), Props.DARKW); m.box(T(V(0.40, 0.62, 1.10), V(0, -0.95, 0)), V(0.62, 1.14, 0.05), Props.OLD); for yy: float in [0.3, 0.95]: m.box(T(V(0.42, yy, 1.14), V(0, -0.95, 0)), V(0.60, 0.07, 0.04), Props.DARKW)
	m.box(T(V(0, 0.12, 0.62)), V(0.5, 0.06, 0.3), Props.glow(Color("ff6a22"), 0.9), MB.SKIN); for k in 5: Shore.fish(m, T(V(-0.24 + 0.11 * k, 1.14, 0.80), V(0, m.r(-0.3, 0.3), 0)), 0.34, Color("b07a3c").darkened(m.r(0, 0.25)))
	for j in range(6, -1, -1):      # the hat
		var t0 := j / 7.0; var t1 := (j + 1) / 7.0; var f := func(u: float, v: float) -> Vector3: var t := lerpf(maxf(t0 - 0.05, 0.0), t1, u); var a := v * TAU; var r := 0.16 + 1.22 * t + 0.05 * u + 0.006 * sin(v * 220.0 + j); return V(cos(a) * r, 2.95 - 1.55 * t - 0.05 * sin(t * PI) + 0.035 * u - 0.008 * u * sin(v * 97.0 + j * 2), sin(a) * r)
		var k0 := m.v.size(); m.sheet(f, 3, 60, func(u: float, v: float) -> Color: return DRY.lerp(GREYWOOD, 0.25 + 0.55 * waves(v * 7.0, j)).darkened(0.12 * (1.0 - u) + 0.25 * smoothstep(3.0, 0.0, j)), MB.STRAW, Vector2(0.4, 6.0))
		for k in range(k0, m.v.size()): var p := m.v[k]; var o := V(p.x, 0.75, p.z).normalized(); if m.n[k].dot(o) < 0: m.n[k] = -m.n[k]
		for k in 90 + 34 * j: var v := m.r(0, 1); var a: Vector3 = f.call(1.0, v); var o := V(a.x, 0, a.z).normalized(); var w := o.cross(Vector3.UP) * m.r(0.006, 0.013); m.face([a - w + o * 0.01, a + w + o * 0.01, a + o * m.r(0.02, 0.07) - V(0, m.r(0.05, 0.14), 0)], o + V(0, 0.4, 0), DRY.lerp(GREYWOOD, m.r(0.1, 0.7)).darkened(m.r(0, 0.25)), MB.STRAW, [Vector2(0, k), Vector2(0, k + 0.02), Vector2(0.2, k)])
	m.tube([V(0, 2.80, 0), V(0, 2.95, 0), V(0, 3.05, 0)], [0.19, 0.16, 0.05], Props.ROPE, MB.STRAW, 10, 0.08); _firewood(m, V(-1.45, 0, 0.35), 0.8, 0.55)

static func _sea_house(m: MB) -> void:      # over the water on piles, a gangway to +z
	var F := 1.75; var W := 2.9; var D := 2.3; var H := 1.60; var R := 1.45
	for x: float in [-2.0, -0.7, 0.7, 2.0]:
		for z: float in [-1.6, 0.1, 1.75]: m.tube([V(x * 1.03 + m.r(-0.04, 0.04), -2.2, z * 1.03), V(x, F * 0.5, z), V(x, F + (0.85 if z > 1.0 and absf(x) > 1.0 else 0.0), z)], [0.13, 0.115, 0.10], GREYWOOD.darkened(0.3), MB.BARK, 9, 0.06); _weed(m, V(x * 1.01, 0.50, z), 0.125)
	for z: float in [-1.6, 0.1, 1.75]: m.board(V(-2.15, F - 0.16, z), V(2.15, F - 0.16, z), 0.14, 0.16, Props.DARKW)
	for x: float in [-2.0, -0.7, 0.7]: m.board(V(x, 0.45, 1.75), V(x + 1.3, F - 0.25, 1.75), 0.08, 0.08, Props.OLD, V(0, 0, 1)); m.board(V(x + 1.3, 0.45, -1.6), V(x, F - 0.25, -1.6), 0.08, 0.08, Props.OLD, V(0, 0, 1))
	for k in 18: var x := -2.13 + 0.25 * k; m.board(V(x, F - 0.03, -1.85 + m.r(-0.05, 0.05)), V(x + m.r(-0.01, 0.01), F - 0.03, 2.02 + m.r(-0.08, 0.05)), 0.235, 0.055, GREYWOOD.darkened(m.r(0, 0.3)))
	var base := m.at; m.at = T(V(-0.15, F, -0.45)); var gable := func(x: float) -> float: return H + R * (1.0 - absf(x) / (D / 2)) * 0.95
	m.box(T(V(0, 0.8, 0)), V(W - 0.2, 1.55, D - 0.2), Color("2b231c"))
	for turn in 4:
		m.at = T(V(-0.15, F, -0.45), V(0, PI / 2 * turn, 0)); var w := W if turn % 2 == 0 else D; var d := (D if turn % 2 == 0 else W) / 2; var hs := [[-0.55, 0.0, 0.80, 1.40], [0.72, 0.62, 0.62, 0.52]] if turn == 0 else [[0.0, 0.66, 0.46, 0.46]] if turn % 2 else []
		_planks(m, -w / 2, w / 2, 0.02, (func(_x: float) -> float: return H) if turn % 2 == 0 else gable, d, Color("7f9690").lerp(GREYWOOD, 0.35), hs)
		for e: float in [-1.0, 1.0]: m.board(V(e * w / 2, 0, d), V(e * w / 2, H, d), 0.13, 0.13, Props.DARKW, V(0, 0, 1))
		if turn % 2: _window(m, 0.0, 0.89, d + 0.03, 0.42, 0.42, Shore.LIME, false)
	m.at = T(V(-0.15, F, -0.45)); _door(m, -0.55, D / 2 + 0.01, 0.68, 1.30, Shore.SAIL); _window(m, 0.72, 0.88, D / 2 + 0.04, 0.58, 0.48, Shore.LIME); _thatch(m, W, D, H - 0.02, R, 0.40, 11.0); _weights(m, W, D, H, R, 0.40, 3)
	m.tube([V(-1.05, H + 0.7, -0.15), V(-1.05, H + R + 0.45, -0.15)], [0.10, 0.10], Props.IRON, MB.METAL, 9); m.tube([V(-1.05, H + R + 0.47, -0.15), V(-1.05, H + R + 0.62, -0.15)], [0.20, 0.03], Props.IRON, MB.METAL, 9); m.at = base
	for x0: float in [-2.0, 2.0]: for zz: float in [-0.75, 0.75]: m.tube([V(x0, F, zz), V(x0, F + 0.85, zz)], [0.05, 0.045], Props.OLD, MB.WOOD, 6)
	for x0: float in [-2.0, 2.0]: m.tube([V(x0, F + 0.80, -0.8), V(x0 * 1.01, F + 0.72, 0.4), V(x0, F + 0.80, 1.75)], [0.02, 0.02, 0.02], Props.ROPE, MB.STRAW, 5)
	m.tube([V(-2.0, F + 0.80, 1.75), V(-1.3, F + 0.70, 1.77), V(-0.7, F + 0.80, 1.75)], [0.02, 0.02, 0.02], Props.ROPE, MB.STRAW, 5); m.tube([V(-0.7, F - 0.1, 1.75), V(-0.7, F + 0.85, 1.75)], [0.06, 0.055], Props.OLD, MB.WOOD, 7)
	for k in 9: m.board(V(0.05, F - 0.10 - 0.155 * k, 2.12 + 0.235 * k), V(0.95, F - 0.10 - 0.155 * k, 2.12 + 0.235 * k), 0.22, 0.045, GREYWOOD.darkened(m.r(0, 0.25)))      # the gangway down
	for x: float in [0.10, 0.90]: m.board(V(x, F - 0.14, 1.95), V(x, F - 1.52, 4.10), 0.07, 0.10, Props.DARKW)
	Shore._pot(m, T(V(1.55, F, 1.1), V(0, 0.4, 0))); Shore._pot(m, T(V(1.62, F + 0.40, 1.1), V(0, 0.7, 0))); Shore._pot(m, T(V(1.60, F, 0.45), V(0, 0.2, 0))); Shore._coil(m, V(-1.45, F, 1.25), 0.22); _lantern(m, V(0.12, F + 1.30, 0.92)); m.tube([V(0.12, F + 1.33, 0.70), V(0.12, F + 1.31, 0.94)], [0.013, 0.011], Props.IRON, MB.METAL, 5); for k in 4: Shore._float(m, V(2.06, F + 0.45 - 0.17 * (k % 2), -0.3 + 0.35 * k), 0.10, [Shore.SAIL, Color("d9b25c"), Color("5f8f86"), Shore.CORK][k])
	Shore.net(m, func(u: float, v: float) -> Vector3: return V(-2.06 - 0.08 * sin(v * PI), F + 0.76 - 1.15 * v - 0.06 * sin(u * 9.0), lerpf(-0.7, 1.6, u) + 0.03 * sin(v * 9.0)), 22, 11, Shore.NET, 0.007)

static func _lighthouse(m: MB) -> void:      # the old light on the cliff
	Props2.round_tower(m, 1.35, 5.4, Color("c9c1ae"), 0.0, 0.42)
	for y: float in [1.75, 3.45]: m.box(T(V(0, y, 1.30 - 0.075 * y)), V(0.34, 0.62, 0.30), Color("1b1714"), MB.STONE); m.box(T(V(0, y + 0.36, 1.36 - 0.075 * y)), V(0.60, 0.16, 0.30), STONE.lightened(0.1), MB.STONE, 0.03)
	m.at = T(V(0, 0, 1.12)); _door(m, 0.0, 0.16, 0.80, 1.55, Shore.SAIL); m.at = Transform3D.IDENTITY; m.tube([V(0, 5.30, 0), V(0, 5.42, 0), V(0, 5.52, 0)], [1.05, 1.38, 1.38], STONE, MB.STONE, 20)
	for k in 14: var a := k * TAU / 14; m.tube([V(cos(a) * 1.28, 5.5, sin(a) * 1.28), V(cos(a) * 1.28, 5.98, sin(a) * 1.28)], [0.02, 0.02], Props.IRON, MB.METAL, 5)
	for y: float in [5.75, 5.98]: m.tube(range(25).map(func(k): return V(cos(k * TAU / 24) * 1.28, y, sin(k * TAU / 24) * 1.28)), range(25).map(func(_k): return 0.018), Props.IRON, MB.METAL, 5)
	m.tube([V(0, 5.5, 0), V(0, 5.85, 0)], [0.80, 0.78], STONE.darkened(0.1), MB.STONE, 16); m.tube([V(0, 5.88, 0), V(0, 6.75, 0)], [0.60, 0.60], Props.glow(Color("ffc878"), 0.9), MB.SKIN, 12); for k in 8: var a := k * TAU / 8; m.tube([V(cos(a) * 0.74, 5.8, sin(a) * 0.74), V(cos(a) * 0.74, 6.85, sin(a) * 0.74)], [0.035, 0.035], Props.IRON, MB.METAL, 6)
	Props2.cone(m, 1.0, 6.80, 0.95, Color("8e4a34"))
	for k in 5: m.stone(V(cos(k * 1.4) * 1.55, 0.05, sin(k * 1.4) * 1.55), V(0.35, 0.25, 0.3), STONE, 9)

# ---------------------------------------------------------------- what stands about
static func _basket(m: MB, p: Vector3, r: float, what: int) -> void:      # what: 0 empty, 1 herring, 2 mussels, 3 crabs
	var h := r * 0.95; for k in 6: var t := k / 5.0; var q := []; for j in 15: var a := j * TAU / 14; var w := r * (0.78 + 0.24 * t) + 0.008 * sin(j * PI + k * PI); q.append(p + V(cos(a) * w, 0.02 + h * t, sin(a) * w)); if j == 14: m.tube(q, range(15).map(func(_j): return h * 0.105 if k < 5 else h * 0.12), Color("9a7848").darkened(m.r(0, 0.25)), MB.STRAW, 5, 0.10)
	for j in 14: var a := j * TAU / 14; m.tube([p + V(cos(a) * r * 0.79, 0.0, sin(a) * r * 0.79), p + V(cos(a) * r * 1.05, h, sin(a) * r * 1.05)], [0.012, 0.012], Color("7d5f38"), MB.WOOD, 4, 0.0, Vector3.ZERO, false)
	for sg: float in [-1.0, 1.0]: m.tube(range(7).map(func(k): var a: float = PI * k / 6.0; return p + V(sg * r * 1.03, h + sin(a) * r * 0.38, cos(a) * r * 0.36)), range(7).map(func(_k): return 0.018), Color("8a6a3e"), MB.STRAW, 5)
	m.tube([p + V(0, h * 0.70, 0), p + V(0, h * 0.72, 0)], [r * 0.95, r * 0.95], Color("4a3a26"), MB.STRAW, 12)
	match what:
		1: for k in 13: Shore.fish(m, T(p + V(m.r(-0.5, 0.5) * r, h * 0.86 + 0.018 * (k % 4), m.r(-0.62, 0.1) * r), V(PI / 2 + m.r(-0.18, 0.18), 0, 0)) * T(Vector3.ZERO, V(0, m.r(-0.7, 0.7), 0)), r * m.r(0.85, 1.1), Shore.FISH.lerp(Color("6f8aa0"), m.r(0, 0.8)))
		2: for k in 34: m.ball(p + V(m.r(-0.7, 0.7) * r, h * 0.82 + 0.05 * m.r(0, 1), m.r(-0.7, 0.7) * r), V(0.040, 0.020, 0.026), Color("2c3444").lightened(m.r(0, 0.14)), MB.METAL, 6, 4, Basis.from_euler(V(m.r(-1, 1), m.r(0, 6), m.r(-1, 1))))
		3: for k in 4: _crab(m, T(p + V(cos(k * 1.7) * r * 0.42, h * 0.84 + 0.03 * k, sin(k * 1.7) * r * 0.42), V(m.r(-0.3, 0.3), m.r(0, 6), m.r(-0.3, 0.3))), r * 0.42)
static func _crab(m: MB, t: Transform3D, s: float) -> void:
	var was := m.at; m.at = was * t; var c := Color("b4532e"); m.ball(V(0, 0, 0), V(s, s * 0.36, s * 0.7), c, MB.SKIN, 10, 6)
	for sg: float in [-1.0, 1.0]:
		for k in 3: m.tube([V(sg * s * 0.8, 0, (k - 1) * s * 0.35), V(sg * s * 1.35, s * 0.25, (k - 1) * s * 0.5), V(sg * s * 1.65, -s * 0.25, (k - 1) * s * 0.62)], [s * 0.09, s * 0.07, s * 0.02], c.darkened(0.1), MB.SKIN, 5)
		m.tube([V(sg * s * 0.7, 0, s * 0.5), V(sg * s * 1.1, s * 0.12, s * 0.95), V(sg * s * 0.75, s * 0.12, s * 1.3)], [s * 0.12, s * 0.14, s * 0.24], c, MB.SKIN, 7); m.ball(V(sg * s * 0.62, s * 0.14, s * 1.5), V(s * 0.2, s * 0.13, s * 0.26), c.lightened(0.08), MB.SKIN, 7, 5)
	m.at = was
static func _weed(m: MB, p: Vector3, r: float) -> void:      # what grows where the tide stands
	for k in 14: var a := k * TAU / 14 + m.r(-0.2, 0.2); var q := p + V(cos(a), 0, sin(a)) * r * 1.02; var l := m.r(0.12, 0.34); m.tube([q, q + V(cos(a) * 0.03, -l * 0.5, sin(a) * 0.03), q + V(cos(a) * 0.02, -l, sin(a) * 0.02)], [0.018, 0.026, 0.008], Color("4c5a30").lerp(Color("2f3a26"), m.r(0, 1)), MB.SKIN, 4)
	for k in 9: var a := m.r(0, TAU); m.ball(p + V(cos(a) * r, m.r(-0.35, 0.05), sin(a) * r), V(0.028, 0.028, 0.028), Color("d4cdbb"), MB.STONE, 6, 4)
static func _fish_stall(m: MB, i: int) -> void:      # Sóng Ru sells what it does not eat
	var A: Color = [Color("b5503a"), Color("3f7480")][i]; var W := 1.25
	for x: float in [-W, W]: for z: float in [-0.55, 0.62]: m.tube([V(x, -0.1, z), V(x, 2.15 if z < 0 else 1.78, z)], [0.055, 0.045], GREYWOOD, MB.WOOD, 7, 0.04)
	for x: float in [-W, W]: m.board(V(x, 2.12, -0.62), V(x, 1.72, 0.85), 0.07, 0.07, Props.OLD)
	m.sheet(func(u: float, v: float) -> Vector3: return V(lerpf(-W - 0.15, W + 0.15, u), 2.20 - 0.44 * v - 0.055 * sin(u * PI * 4.0) * sin(u * PI * 4.0) - 0.07 * sin(v * PI), lerpf(-0.70, 0.95, v)), 32, 8, func(u: float, _v: float) -> Color: return A if int(u * 11.0) % 2 == 0 else Shore.LIME, MB.CLOTH, Vector2(2.8, 1.7))
	m.sheet(func(u: float, v: float) -> Vector3: return V(lerpf(-W - 0.15, W + 0.15, u), 1.76 - 0.055 * pow(sin(u * PI * 4.0), 2) - v * (0.13 + 0.09 * absf(sin(u * PI * 11.0))), 0.95 + 0.02 * v), 66, 2, func(u: float, _v: float) -> Color: return A if int(u * 11.0) % 2 == 0 else Shore.LIME, MB.CLOTH, Vector2(2.8, 0.2), V(0, 0, 1))
	for k in 4: m.board(V(-W - 0.05, 0.86 - 0.035 * k, -0.28 + 0.24 * k), V(W + 0.05, 0.86 - 0.035 * k, -0.28 + 0.24 * k), 0.23, 0.045, GREYWOOD.darkened(m.r(0, 0.2)))
	m.at = T(V(0, 0, 0)); _planks(m, -W, W, 0.05, func(_x: float) -> float: return 0.74, 0.54, Color("7f9690").lerp(GREYWOOD, 0.3)); for k in 9: for r in 2: Shore.fish(m, T(V(-1.12 + 0.15 * k, 0.905 - 0.05 * r, -0.10 + 0.34 * r), V(PI / 2 + 0.12, 0, 0)) * T(Vector3.ZERO, V(0, PI / 2 + m.r(-0.1, 0.1), 0)), m.r(0.26, 0.32), [Shore.FISH, Color("c98a6a"), Color("6f8aa0")][(k / 3 + r) % 3])
	_basket(m, V(0.52, 0.86, 0.10), 0.19, 2); _basket(m, V(0.98, 0.86, 0.02), 0.19, 3); for k in 4: Shore.fish(m, T(V(0.35 + 0.22 * k, 1.74, 0.72), V(0, m.r(-0.4, 0.4), 0)), 0.42, Color("a8937a")); _basket(m, V(-1.05, 0, 0.98), 0.28, 1); _bucket(m, V(-0.55, 0, 0.92)); Props.barrel(m, V(1.45, 0, 0.70), 0.7)
	m.tube([V(-0.85, 1.92, 0.3), V(-0.85, 1.55, 0.3)], [0.008, 0.008], Props.IRON, MB.METAL, 4); m.board(V(-1.05, 1.55, 0.3), V(-0.65, 1.55, 0.3), 0.03, 0.03, Props.OAK); for e: float in [-0.2, 0.2]: m.tube([V(-0.85 + e, 1.54, 0.3), V(-0.85 + e, 1.33, 0.3)], [0.005, 0.005], Props.ROPE, MB.STRAW, 3); m.tube([V(-0.85 + e, 1.31, 0.3), V(-0.85 + e, 1.34, 0.3)], [0.05, 0.10], Color("9a7a3c"), MB.METAL, 10)      # the scales
static func _clothesline(m: MB, i: int) -> void:
	for x: float in [-1.7, 1.7]: m.tube([V(x * 1.03, -0.15, 0), V(x, 1.95, 0)], [0.055, 0.04], GREYWOOD.darkened(0.15), MB.WOOD, 7, 0.05); m.board(V(x, 1.85, -0.18), V(x, 1.85, 0.18), 0.05, 0.05, Props.OLD)
	var on := func(x: float, z := 0.0) -> Vector3: return V(x, 1.86 - 0.10 * (1.0 - pow(x / 1.7, 2)), z)
	for z: float in [-0.14, 0.14]: m.tube(range(9).map(func(k): return on.call(-1.7 + 0.425 * k, z)), range(9).map(func(_k): return 0.010), Props.ROPE, MB.STRAW, 4)
	var list: Array = [[[-1.45, 0.72, 0.95, Shore.LIME], [-0.60, 0.42, 0.62, Color("7d97a6")], [-0.05, 0.60, 0.80, Color("b86a4c")], [0.72, 0.75, 1.05, Shore.LIME]], [[-1.40, 0.45, 0.70, Color("c9a45c")], [-0.85, 0.95, 1.10, Shore.LIME], [0.25, 0.40, 0.60, Color("6f8a70")], [0.80, 0.60, 0.85, Color("8f5a50")]]][i]
	for q in list: var ph: float = q[0] * 3.0; m.sheet(func(u: float, v: float) -> Vector3: return on.call(q[0] + q[1] * u, 0.14) + V(0.02 * sin(v * 5.0 + ph), -q[2] * v, 0.09 * v * sin(u * 6.0 + ph) + 0.12 * v * v), 9, 8, func(u: float, v: float) -> Color: return (q[3] as Color).darkened(0.22 if absf(v - 0.9) < 0.04 or absf(u - 0.5) > 0.47 else 0.0), MB.CLOTH, Vector2(q[1], q[2]), V(0, 0, 1)); for e: float in [0.05, 0.95]: m.box(T(on.call(q[0] + q[1] * e, 0.14) + V(0, 0.01, 0)), V(0.02, 0.09, 0.03), Props.OAK)
	var x1 := -0.9 if i else 0.4; m.sheet(func(u: float, v: float) -> Vector3: var w := 0.24 + 0.05 * v + (0.17 * float(v < 0.35)); return on.call(x1 + (u - 0.5) * 2.0 * w, -0.14) + V(0, -0.72 * v, 0.05 * sin(u * 5.0 + v * 4.0)), 8, 8, Color("a7b0a4"), MB.CLOTH, Vector2(0.6, 0.7), V(0, 0, 1)); _basket(m, V(1.25, 0, 0.45), 0.25, 0); m.sheet(func(u: float, v: float) -> Vector3: return V(1.25 + (u - 0.5) * 0.4, 0.22 + 0.06 * sin(u * 7.0) * cos(v * 6.0) + 0.05, 0.45 + (v - 0.5) * 0.4), 6, 6, Shore.LIME, MB.CLOTH, Vector2(0.4, 0.4))
static func _wattle(m: MB, a: Vector3, b: Vector3, h: float) -> void:
	var L := a.distance_to(b); var d := (b - a) / L; var o := d.cross(Vector3.UP); var n := int(L / 0.32) + 1
	for k in n + 1: var p := a.lerp(b, float(k) / n); m.tube([p - V(0, 0.15, 0), p + V(m.r(-0.02, 0.02), h + m.r(0.02, 0.14), 0)], [0.030, 0.022], Props.OAK.lerp(GREYWOOD, 0.6), MB.BARK, 6, 0.06)
	for r in int(h / 0.065): var q := []; var rr := []; for j in n * 2 + 1: var t := float(j) / (n * 2); q.append(a.lerp(b, t) + V(0, 0.05 + 0.065 * r + m.r(-0.008, 0.008), 0) + o * 0.042 * (cos(j * PI / 2.0 + (PI if r % 2 else 0.0)) if j % 2 == 0 else 0.0)); rr.append(m.r(0.020, 0.029)); if j == n * 2: m.tube(q, rr, Color("8f7a58").lerp(GREYWOOD, m.r(0.1, 0.8)).darkened(m.r(0, 0.2)), MB.BARK, 5)
static func _garden(m: MB) -> void:      # kale and onions behind wattle: the only green thing the salt leaves alone
	var W := 1.30; var D := 0.90; _wattle(m, V(-W, 0, -D), V(W, 0, -D), 0.50); _wattle(m, V(-W, 0, -D), V(-W, 0, D), 0.50); _wattle(m, V(W, 0, -D), V(W, 0, D), 0.50); _wattle(m, V(-W, 0, D), V(0.45, 0, D), 0.50)
	m.sheet(func(u: float, v: float) -> Vector3: return V(lerpf(-W + 0.05, W - 0.05, u), 0.05 + 0.055 * sin(v * PI * 6.0 - 0.6), lerpf(-D + 0.05, D - 0.05, v)), 14, 36, func(u: float, v: float) -> Color: return Color("5a4430").darkened(0.25 * waves(u * 6.0, v * 9.0)), MB.STONE, Vector2(2.6, 1.8))
	for r in 3:
		for k in 6:
			var p := V(-1.02 + 0.41 * k + m.r(-0.04, 0.04), 0.09, -0.58 + 0.58 * r)
			if r == 1: for j in 6: var a := j * 1.05; m.tube([p, p + V(cos(a) * 0.04, 0.17, sin(a) * 0.04), p + V(cos(a) * 0.12, 0.30 + m.r(0, 0.06), sin(a) * 0.12)], [0.014, 0.012, 0.003], Color("7f9a58"), MB.SKIN, 5)
			else:
				var c := Color("5f8a4e") if r == 0 else Color("6a7f86"); m.ball(p + V(0, 0.06, 0), V(0.085, 0.08, 0.085), c.lightened(0.18), MB.SKIN, 9, 6)
				for j in 9: var a := j * TAU / 9 + r; var o := V(cos(a), 0, sin(a)); var s := V(-sin(a), 0, cos(a)); m.sheet(func(u: float, v: float) -> Vector3: return p + o * (0.03 + 0.17 * v) + s * (u - 0.5) * 0.17 * sin(PI * clampf(v * 0.85 + 0.12, 0, 1)) + V(0, 0.02 + 0.13 * sin(v * 2.2) + 0.03 * absf(u - 0.5) * 2.0 + 0.010 * sin(u * 12.0) * v, 0), 4, 4, c.darkened(m.r(0, 0.18)), MB.SKIN, Vector2(0.1, 0.1))
	m.at = T(V(0.9, 0, 1.12), V(0, 0.3, 0.12)); m.tube([V(0, 0, 0), V(0, 1.25, 0)], [0.018, 0.016], Props.OAK, MB.WOOD, 5); for k in 6: m.tube([V(-0.13 + 0.052 * k, 0.02, 0.0), V(-0.13 + 0.052 * k, 0.03, 0.09)], [0.007, 0.004], Props.IRON, MB.METAL, 4); if k == 0: m.board(V(-0.15, 0.03, 0), V(0.15, 0.03, 0), 0.03, 0.03, Props.OLD)
	m.at = Transform3D.IDENTITY; _bucket(m, V(0.62, 0, 1.05), 0.85)
static func _hen(m: MB, t: Transform3D, col: Color, pecks: bool) -> void:      # looks to +z
	var was := m.at; m.at = was * t; m.tube([V(0, 0.20, -0.17), V(0, 0.19, -0.08), V(0, 0.18, 0.03), V(0, 0.22, 0.12), V(0, 0.15 if pecks else 0.31, 0.20 if pecks else 0.15), V(0, 0.09 if pecks else 0.37, 0.25 if pecks else 0.17)], [Vector2(0.03, 0.05), Vector2(0.085, 0.09), Vector2(0.10, 0.105), Vector2(0.065, 0.075), Vector2(0.036, 0.038), Vector2(0.030, 0.034)], [col.darkened(0.3), col, col, col.lightened(0.05), col.lightened(0.1), col], MB.SKIN, 10)
	var h := V(0, 0.09, 0.25) if pecks else V(0, 0.38, 0.18); m.ball(h, V(0.034, 0.036, 0.042), col, MB.SKIN, 8, 5); m.tube([h + V(0, -0.005, 0.03), h + V(0, -0.02 - 0.02 * float(pecks), 0.075)], [0.014, 0.003], Color("d8a040"), MB.SKIN, 5); for k in 3: m.ball(h + V(0, 0.040 - 0.006 * k, 0.018 - 0.022 * k), V(0.007, 0.018, 0.013), Color("b8302a"), MB.SKIN, 5, 4)
	for k in 5: m.tube([V((k - 2) * 0.012, 0.22, -0.15), V((k - 2) * 0.030, 0.33 - 0.012 * absf(k - 2), -0.24), V((k - 2) * 0.040, 0.36 - 0.03 * absf(k - 2), -0.31)], [0.02, 0.026, 0.008], col.darkened(0.35), MB.SKIN, 5)
	for sg: float in [-1.0, 1.0]: m.ball(V(sg * 0.088, 0.20, -0.02), V(0.025, 0.062, 0.115), col.darkened(0.18), MB.SKIN, 8, 5); m.tube([V(sg * 0.035, 0.10, 0.02), V(sg * 0.035, 0.005, 0.03)], [0.010, 0.008], Color("c9953c"), MB.SKIN, 4); for a: float in [-0.5, 0.0, 0.5]: m.tube([V(sg * 0.035, 0.008, 0.03), V(sg * 0.035 + sin(a) * 0.045, 0.004, 0.03 + cos(a) * 0.045)], [0.006, 0.003], Color("c9953c"), MB.SKIN, 4)
	m.at = was
static func _gull(m: MB, t: Transform3D) -> void:
	var was := m.at; m.at = was * t; var w := Color("efece4"); var g := Color("9aa6ae"); m.tube([V(0, 0.20, -0.22), V(0, 0.19, -0.12), V(0, 0.18, 0.0), V(0, 0.21, 0.09), V(0, 0.29, 0.13), V(0, 0.33, 0.15)], [Vector2(0.02, 0.012), Vector2(0.055, 0.05), Vector2(0.075, 0.078), Vector2(0.055, 0.06), Vector2(0.032, 0.034), Vector2(0.030, 0.030)], w, MB.SKIN, 10); m.ball(V(0, 0.34, 0.16), V(0.036, 0.036, 0.044), w, MB.SKIN, 9, 6); m.tube([V(0, 0.335, 0.195), V(0, 0.325, 0.26)], [0.012, 0.004], Color("e0a030"), MB.SKIN, 5)
	for sg: float in [-1.0, 1.0]: m.tube([V(sg * 0.055, 0.23, 0.06), V(sg * 0.072, 0.21, -0.06), V(sg * 0.045, 0.20, -0.20), V(sg * 0.012, 0.20, -0.32)], [Vector2(0.018, 0.03), Vector2(0.018, 0.055), Vector2(0.014, 0.035), Vector2(0.005, 0.008)], [g, g, g.darkened(0.2), Color("25282c")], MB.SKIN, 7); m.ball(V(sg * 0.026, 0.35, 0.18), V(0.006, 0.007, 0.007), Color("17150f"), MB.SKIN, 5, 4); m.tube([V(sg * 0.025, 0.11, 0.01), V(sg * 0.025, 0.004, 0.02)], [0.008, 0.007], Color("d88a50"), MB.SKIN, 4); m.ball(V(sg * 0.025, 0.005, 0.04), V(0.02, 0.005, 0.03), Color("d88a50"), MB.SKIN, 6, 3)
	m.at = was
static func _coop(m: MB) -> void:
	for x: float in [-0.55, 0.55]: for z: float in [-0.33, 0.33]: m.tube([V(x, -0.05, z), V(x, 0.95 if z < 0 else 0.80, z)], [0.04, 0.035], Props.OLD, MB.WOOD, 6)
	m.at = T(V(0, 0, 0)); _planks(m, -0.58, 0.58, 0.30, func(_x: float) -> float: return 0.80, 0.34, GREYWOOD, [[-0.2, 0.32, 0.30, 0.36]]); m.at = T(V(0, 0, 0), V(0, PI, 0)); _planks(m, -0.58, 0.58, 0.30, func(_x: float) -> float: return 0.95, 0.34, GREYWOOD)
	for e in [1, 3]: m.at = T(V(0, 0, 0), V(0, PI / 2 * e, 0)); _planks(m, -0.34, 0.34, 0.30, func(_x: float) -> float: return 0.84, 0.58, GREYWOOD)
	m.at = Transform3D.IDENTITY; m.box(T(V(0, 0.55, 0)), V(1.05, 0.48, 0.58), Color("1f1813")); for r in 4: for k in 7: m.box(T(V(-0.63 + 0.21 * k + m.r(-0.01, 0.01), 1.06 - 0.055 * r, -0.36 + 0.25 * r), V(0.22, m.r(-0.03, 0.03), 0)), V(0.20, 0.028, 0.34), SHINGLE.lerp(MOSS, m.r(0, 0.5)).darkened(m.r(0, 0.25)), MB.WOOD, 0.007)
	m.board(V(-0.2, 0.30, 0.38), V(-0.25, 0.0, 0.95), 0.22, 0.03, Props.OAK); for k in 5: m.board(V(-0.31 - 0.008 * k, 0.27 - 0.052 * k, 0.46 + 0.10 * k), V(-0.10 - 0.008 * k, 0.27 - 0.052 * k, 0.46 + 0.10 * k), 0.022, 0.02, Props.OLD); m.sheet(func(u: float, v: float) -> Vector3: return V(-0.36 + 0.32 * u, 0.33 + 0.05 * sin(u * 9.0) * v, 0.28 + 0.10 * v), 5, 2, DRY, MB.STRAW, Vector2(0.3, 0.1))
static func _firewood(m: MB, p := Vector3.ZERO, w := 1.5, h := 0.85) -> void:
	for sg: float in [-1.0, 1.0]: for z: float in [-0.17, 0.17]: m.tube([p + V(sg * (w / 2 + 0.05), -0.1, z), p + V(sg * (w / 2 + 0.07), h + 0.12, z)], [0.035, 0.03], Props.OLD, MB.WOOD, 6)
	var y := 0.07; var row := 0
	while y < h:
		var x := -w / 2 + (0.05 if row % 2 else 0.0); while x < w / 2 - 0.04:
			var r := m.r(0.045, 0.080); var c := Props.BARKC.lerp(GREYWOOD, m.r(0.1, 0.6)); var a := p + V(x + r, y, -0.27 + m.r(-0.03, 0.03)); var b := p + V(x + r, y, 0.27 + m.r(-0.03, 0.03)); m.tube([a, b], [r, r], c, MB.BARK, 7, 0.10); m.tube([b, b + V(0, 0, 0.004)], [r * 0.86, r * 0.84], Color("c09a68").darkened(m.r(0, 0.2)), MB.WOOD, 7); x += r * 2.0
		y += 0.125; row += 1
static func _cauldron(m: MB) -> void:      # soup for whoever comes in from the sea
	for k in 8: var a := k * TAU / 8; m.stone(V(cos(a) * 0.46, 0.05, sin(a) * 0.46), V(0.14, 0.11, 0.13), STONE.darkened(m.r(0.1, 0.35)), 8)
	for k in 3: var a := k * TAU / 3 + 0.5; m.tube([V(cos(a) * 0.68, -0.05, sin(a) * 0.68), V(-cos(a) * 0.05, 1.55, -sin(a) * 0.05)], [0.035, 0.03], Props.OLD, MB.BARK, 6, 0.05)
	for k in 6: var a := k * 1.1; m.tube([V(cos(a) * 0.34, 0.04, sin(a) * 0.34), V(-cos(a) * 0.05, 0.16, -sin(a) * 0.05)], [0.05, 0.045], Color("2a211b"), MB.BARK, 6, 0.1); var h := m.r(0.16, 0.34); m.tube([V(cos(a) * 0.12, 0.10, sin(a) * 0.12), V(cos(a) * 0.16, 0.10 + h * 0.45, sin(a) * 0.16), V(cos(a) * 0.08, 0.10 + h, sin(a) * 0.08)], [0.05, 0.065, 0.004], Props.glow(Color("ff7a24").lerp(Color("ffcf6a"), m.r(0, 1)), 0.95), MB.SKIN, 7)
	m.tube([V(0, 1.45, 0), V(0, 0.98, 0)], [0.012, 0.012], Props.IRON, MB.METAL, 5); var I := Color("2e2f33"); m.tube([V(0, 0.42, 0), V(0, 0.46, 0), V(0, 0.60, 0), V(0, 0.76, 0), V(0, 0.80, 0)], [0.12, 0.23, 0.29, 0.25, 0.28], I, MB.METAL, 16); m.tube([V(0, 0.785, 0), V(0, 0.79, 0)], [0.24, 0.24], Color("b07a48"), MB.SKIN, 14); m.tube(range(9).map(func(k): var a: float = PI * k / 8.0; return V(cos(a) * 0.27, 0.78 + sin(a) * 0.22, 0)), range(9).map(func(_k): return 0.012), I, MB.METAL, 5)
	for k in 5: m.ball(V(m.r(-0.15, 0.15), 0.80, m.r(-0.15, 0.15)), V(0.035, 0.015, 0.03), [Color("e8dcc0"), Color("c8643c"), Color("6f8a4a")][k % 3], MB.SKIN, 6, 4)
	m.tube([V(0.12, 0.74, 0.08), V(0.34, 1.16, 0.20)], [0.014, 0.012], Props.OAK, MB.WOOD, 5); for k in 3: var a := 2.2 + k * 1.3; m.tube([V(cos(a) * 1.05, 0, sin(a) * 1.05), V(cos(a) * 1.05, 0.30, sin(a) * 1.05)], [0.17, 0.16], Props.BARKC, MB.BARK, 9, 0.05); m.tube([V(cos(a) * 1.05, 0.30, sin(a) * 1.05), V(cos(a) * 1.05, 0.305, sin(a) * 1.05)], [0.15, 0.15], Color("b8966a"), MB.WOOD, 9)
static func _flags(m: MB) -> void:      # flat stones trodden into the sand, small ones in the gaps
	var spots := []
	for k in 260:
		var big := k < 90; var r := m.r(0.19, 0.31) if big else m.r(0.07, 0.13); var p := V(m.r(-1.15, 1.15), 0, m.r(-0.92, 0.92)); if Vector2(p.x / 1.25, p.z).length() > 1.0 or spots.any(func(q): return p.distance_to(q[0]) < (r + q[1]) * 0.90): continue
		spots.append([p, r])
	for w in spots:
		var p: Vector3 = w[0]; var r: float = w[1]; var n := 9; var ph := m.r(0, TAU); var long := m.r(0.80, 1.0); var turn := m.r(0, PI); var tilt := V(m.r(-0.03, 0.03), 0, m.r(-0.03, 0.03)); var q := []
		for k in n: var a := ph + (k + m.r(-0.22, 0.22)) * TAU / n; var o := V(cos(a) * r * m.r(0.90, 1.06), 0, sin(a) * r * long * m.r(0.90, 1.06)).rotated(Vector3.UP, turn); q.append(p + o + V(0, 0.020 + o.dot(tilt), 0))
		var c := STONE.lerp([Color("8b8578"), Color("b3a68e"), Color("8f9290"), Color("a08c76")][m.rng.randi() % 4], m.r(0.2, 0.9)).darkened(m.r(0, 0.16)); var top := q.map(func(e): return p + (e - p) * V(0.90, 1.0, 0.90) + V(0, 0.010, 0)); m.face(top, Vector3.UP, c, MB.STONE)
		for k in n: var a: Vector3 = q[k]; var b: Vector3 = q[(k + 1) % n]; m.face([a, b, top[(k + 1) % n], top[k]], (a + b) / 2 - p + V(0, r, 0), c.darkened(0.06), MB.STONE); m.face([a - V(0, 0.10, 0), b - V(0, 0.10, 0), b, a], (a + b) / 2 - p, c.darkened(0.30), MB.STONE)
static func _wrack(m: MB) -> void:      # the line the tide has left: weed, shells, a cork, a splinter
	for k in 70: var x := m.r(-1.3, 1.3); var z := 0.16 * sin(x * 2.4) + m.r(-0.13, 0.13); var a := m.r(-0.7, 0.7); var l := m.r(0.10, 0.26); m.tube([V(x, 0.012, z), V(x + cos(a) * l * 0.5, 0.030 + m.r(0, 0.025), z + sin(a) * l * 0.5 + 0.02), V(x + cos(a) * l, 0.010, z + sin(a) * l)], [0.012, 0.017, 0.005], [Color("4c4a2a"), Color("39422a"), Color("6a5a30"), Color("55302a")][k % 4], MB.SKIN, 4, 0.0, Vector3.ZERO, false)
	for k in 7: m.ball(V(m.r(-1.2, 1.2), 0.015, m.r(-0.2, 0.25)), V(0.035, 0.014, 0.03), [Shore.LIME, Color("d8a08a"), Color("8d97a0")][k % 3], MB.STONE, 7, 4); m.board(V(-0.6, 0.03, 0.22), V(-0.1, 0.05, 0.10), 0.09, 0.03, GREYWOOD); Shore._float(m, V(0.7, 0.05, -0.1), 0.055)
static func _lamp_post(m: MB) -> void:
	m.tube([V(0, -0.2, 0), V(0.02, 1.2, 0), V(0, 2.40, 0)], [0.085, 0.07, 0.06], GREYWOOD.darkened(0.15), MB.BARK, 8, 0.05); m.board(V(-0.12, 2.22, 0), V(0.58, 2.28, 0), 0.07, 0.08, Props.OLD); m.board(V(0.04, 1.85, 0), V(0.38, 2.22, 0), 0.05, 0.05, Props.OLD, V(0, 0, 1)); _lantern(m, V(0.48, 2.24, 0)); m.stone(V(0.05, 0, 0.05), V(0.22, 0.12, 0.20), STONE, 8)
	for k in 2: Shore._float(m, V(-0.09, 1.75 - 0.22 * k, 0.05), 0.085, [Shore.SAIL, Color("5f8f86")][k]); m.tube([V(0, 1.9, 0), V(-0.09, 1.8, 0.05)], [0.01, 0.01], Props.ROPE, MB.STRAW, 4)
static func _handcart(m: MB) -> void:      # along x, its shafts to +x
	for z: float in [-0.34, 0.34]: m.board(V(-0.85, 0.52, z), V(1.45, 0.42, z), 0.07, 0.08, Props.OAK)
	for k in 6: m.board(V(-0.80 + 0.27 * k, 0.58, -0.45), V(-0.80 + 0.27 * k, 0.58, 0.45), 0.25, 0.04, GREYWOOD.darkened(m.r(0, 0.2)))
	for z: float in [-0.46, 0.46]: for y: float in [0.70, 0.86]: m.board(V(-0.93, y, z), V(0.68, y, z), 0.035, 0.12, Color("5f7f86").lerp(GREYWOOD, 0.4), V(0, 1, 0))
	for x: float in [-0.92, 0.66]: m.board(V(x, 0.78, -0.46), V(x, 0.78, 0.46), 0.035, 0.28, Color("5f7f86").lerp(GREYWOOD, 0.4))
	for z: float in [-0.60, 0.60]:
		m.tube(range(21).map(func(k): return V(-0.15 + cos(k * TAU / 20) * 0.40, 0.42 + sin(k * TAU / 20) * 0.40, z)), range(21).map(func(_k): return Vector2(0.045, 0.040)), Props.OAK, MB.WOOD, 7); m.tube(range(21).map(func(k): return V(-0.15 + cos(k * TAU / 20) * 0.445, 0.42 + sin(k * TAU / 20) * 0.445, z)), range(21).map(func(_k): return Vector2(0.012, 0.042)), Props.IRON, MB.METAL, 6)
		for k in 8: m.tube([V(-0.15, 0.42, z), V(-0.15 + cos(k * TAU / 8) * 0.38, 0.42 + sin(k * TAU / 8) * 0.38, z)], [0.022, 0.018], Props.OLD, MB.WOOD, 5)
		m.tube([V(-0.15, 0.42, z - 0.07), V(-0.15, 0.42, z + 0.07)], [0.075, 0.07], Props.DARKW, MB.WOOD, 9)
	m.tube([V(-0.15, 0.42, -0.6), V(-0.15, 0.42, 0.6)], [0.035, 0.035], Props.IRON, MB.METAL, 7); m.board(V(1.35, 0, 0.0), V(1.30, 0.42, 0.0), 0.07, 0.07, Props.OLD, V(0, 0, 1)); m.board(V(1.36, 0.43, -0.4), V(1.36, 0.43, 0.4), 0.05, 0.05, Props.OAK)
	_basket(m, V(-0.55, 0.60, 0.0), 0.27, 1); _basket(m, V(0.05, 0.60, -0.14), 0.24, 1); Props.sack(m, V(0.38, 0.60, 0.16), 0.75); Shore._coil(m, V(0.02, 0.60, 0.25), 0.14)
static func _drum(m: MB) -> void:      # rope on a great spool, and a coil beside it
	for x: float in [-0.34, 0.34]: m.tube([V(x - 0.025, 0.50, 0), V(x + 0.025, 0.50, 0)], [0.48, 0.48], GREYWOOD.darkened(0.1), MB.WOOD, 20); for k in 4: m.board(V(x + 0.035 * signf(x), 0.50 + cos(k * PI / 4) * 0.44, sin(k * PI / 4) * 0.44), V(x + 0.035 * signf(x), 0.50 - cos(k * PI / 4) * 0.44, -sin(k * PI / 4) * 0.44), 0.07, 0.03, Props.OLD, V(1, 0, 0))
	for k in 13: var x := -0.30 + 0.05 * k; m.tube(range(17).map(func(j): return V(x, 0.50 + cos(j * TAU / 16) * (0.33 - 0.012 * (k % 2)), sin(j * TAU / 16) * (0.33 - 0.012 * (k % 2)))), range(17).map(func(_j): return 0.028), Props.ROPE.darkened(m.r(0, 0.18)), MB.STRAW, 6)
	m.tube([V(-0.1, 0.18, 0.12), V(-0.1, 0.05, 0.42), V(0.05, 0.025, 0.75), V(0.35, 0.025, 0.85)], [0.026, 0.026, 0.026, 0.026], Props.ROPE, MB.STRAW, 6); for r in 3: Shore._coil(m, V(0.55, 0.03 + 0.10 * r, 0.62), 0.22 - 0.02 * r)
static func _sail(m: MB, i: int) -> void:      # a sail hung up to be mended, its patches in another red
	for x: float in [-1.55, 1.55]: m.tube([V(x, -0.2, 0), V(x, 2.45, 0)], [0.07, 0.05], GREYWOOD.darkened(0.1), MB.WOOD, 7, 0.05); m.tube([V(x, 1.4, 0), V(x, 0, 0.75)], [0.012, 0.012], Props.ROPE, MB.STRAW, 4)
	m.tube([V(-1.7, 2.36, 0), V(0, 2.33, 0), V(1.7, 2.36, 0)], [0.05, 0.055, 0.05], Props.OAK, MB.WOOD, 7); var c: Color = [Shore.SAIL, Color("c2a878")][i]
	m.sheet(func(u: float, v: float) -> Vector3: return V(lerpf(-1.35, 1.35 - 0.75 * v, u), 2.28 - 1.85 * v - 0.05 * sin(u * PI), 0.06 + 0.20 * sin(v * PI) * sin(u * PI) + 0.04 * sin(u * 9.0 + v * 5.0)), 24, 18, func(u: float, v: float) -> Color: return c.lightened(0.16) if Rect2(0.18, 0.45, 0.17, 0.2).has_point(Vector2(u, v)) or Rect2(0.62, 0.2, 0.14, 0.16).has_point(Vector2(u, v)) else c.darkened(0.16 if absf(fposmod(u * 5.0, 1.0) - 0.5) > 0.47 else 0.10 * waves(u * 5.0, v * 5.0)), MB.CLOTH, Vector2(2.7, 1.85), V(0, 0, 1))
	for k in 10: var x := -1.3 + 0.288 * k; m.tube([V(x, 2.39, -0.05), V(x, 2.30, 0.09), V(x, 2.24, 0.05)], [0.012, 0.012, 0.012], Props.ROPE, MB.STRAW, 4)
	m.board(V(0.75, 0.40, 0.75), V(1.45, 0.40, 0.75), 0.28, 0.05, GREYWOOD); for x: float in [0.85, 1.35]: m.board(V(x, 0, 0.75), V(x, 0.40, 0.75), 0.22, 0.05, Props.OLD, V(1, 0, 0)); Shore._coil(m, V(1.0, 0.43, 0.75), 0.11)
