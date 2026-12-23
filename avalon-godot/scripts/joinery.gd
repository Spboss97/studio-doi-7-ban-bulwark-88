class_name Joinery
extends RefCounted
## What a cooper and a joiner make: casks of bent staves, boxes of nailed slats, tables, benches, chairs. Used in Sóng Ru; any map may set them down.
## SEATS says where one can sit (E): Hero.sit() goes there, Seated bends the bones.

# kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground
const KINDS := {
	"wood_bench": ["low", Vector2(1.72, 0.40), Vector2.ZERO, [], 0], "settle": ["low", Vector2(1.60, 0.58), Vector2(0, -0.04), [], 0], "stool": ["low", Vector2(0.20, 0), Vector2.ZERO, [], 0], "wood_chair": ["low", Vector2(0.48, 0.48), Vector2.ZERO, [], 0],
	"feast_table": ["low", Vector2(2.10, 1.70), Vector2.ZERO, [[Vector3(0.12, 1.12, 0), Color("ffb45e"), 1.1, 3.4, true]], 0], "round_table": ["low", Vector2(0.50, 0), Vector2.ZERO, [], 0], "work_bench": ["low", Vector2(1.95, 0.85), Vector2.ZERO, [], 0], "saw_horse": ["low", Vector2(1.90, 0.55), Vector2.ZERO, [], 0],
	"casks": ["low", Vector2(1.35, 0.95), Vector2.ZERO, [], 0], "cask_pile": ["low", Vector2(1.55, 0.95), Vector2.ZERO, [], 0], "box_pile": ["low", Vector2(1.55, 1.05), Vector2.ZERO, [], 0], "wash_tub": ["low", Vector2(0.48, 0), Vector2.ZERO, [], 0]}
## kind -> [x, z, which way one looks (radians, 0: +z), how high the seat is]
const SEATS := {"bench": [[-0.36, 0.0, 0.0, 0.43], [0.36, 0.0, 0.0, 0.43]], "wood_bench": [[-0.42, 0.0, 0.0, 0.44], [0.42, 0.0, 0.0, 0.44]], "settle": [[-0.35, 0.03, 0.0, 0.43], [0.35, 0.03, 0.0, 0.43]], "stool": [[0.0, 0.0, 0.0, 0.43]], "wood_chair": [[0.0, 0.02, 0.0, 0.45]],
	"feast_table": [[-0.50, 0.68, PI, 0.44], [0.50, 0.68, PI, 0.44], [-0.50, -0.68, 0.0, 0.44], [0.50, -0.68, 0.0, 0.44]], "long_house": [[1.25, 1.90, 0.0, 0.45]]}
const PINE := Color("a98d66"); const GREY := Color("8f897c"); const OAK := Color("86653f"); const DARK := Color("5b4632"); const IRON := Color("4a4c50"); const CLAY := Color("a5633f")
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(1700 + i * 31 + kind.length() * 7)
	match kind:
		"wood_bench": bench(m, Transform3D.IDENTITY, 1.66, [PINE, GREY][i])
		"settle": _settle(m, i)
		"stool": _stool(m, [OAK, PINE][i])
		"wood_chair": _chair(m, [Color("6d8a8c"), PINE][i])
		"feast_table": _feast(m, i)
		"round_table": _round_table(m, i)
		"work_bench": _work_bench(m)
		"saw_horse": _saw_horse(m)
		"casks":
			cask(m, T(V(-0.34, 0, -0.08), V(0, 0.4, 0)), 1.05, [OAK, PINE][i]); cask(m, T(V(0.33, 0, -0.16), V(0, 1.9, 0)), 0.92, GREY); cask(m, T(V(0.06, 0, 0.36), V(0, 2.6, 0)), 0.66, PINE, 1 + i); Haven._bucket(m, V(-0.50, 0, 0.42), 0.85)
			m.tube([V(0.33, 0.795, -0.16), V(0.33, 0.80, -0.16)], [0.05, 0.05], DARK, MB.WOOD, 8); mug(m, V(0.42, 0.775, -0.06)); mug(m, V(0.24, 0.775, -0.24))
		"cask_pile": _cask_pile(m, i)
		"box_pile": _box_pile(m, i)
		"wash_tub": _wash_tub(m, i)
	return [m]

static func _outward(m: MB, k0: int, at: Transform3D) -> void:      # a sheet that goes all the way round: its skin looks away from the middle line
	var b := m.at * at; var up := b.basis.y.normalized()
	for k in range(k0, m.v.size()): var d := m.v[k] - b.origin; d -= up * d.dot(up); if m.n[k].dot(d) < 0: m.n[k] = -m.n[k]

## A cask on its end, 0.84 m high at size 1. Each stave has its own tone and stands a little proud; the heads lie sunk between them; six hoops with rivets. lid: 0 closed, 1 open with herring in salt, 2 open with apples.
static func cask(m: MB, at: Transform3D, s: float, col: Color, lid := 0, tap := false) -> void:
	var was := m.at; m.at = was * at; var n := 18; var h := 0.84 * s; var tone := []; var proud := []
	for k in n: tone.append(col.lerp([GREY, OAK, PINE][m.rng.randi() % 3], m.r(0.0, 0.45)).darkened(m.r(0.0, 0.16))); proud.append(m.r(-0.003, 0.004) * s)
	var wide := func(t: float) -> float: return s * (0.325 - 0.075 * pow(absf(t - 0.5) * 2.0, 2.0))
	var k0 := m.v.size()
	for k in n:      # u runs up the stave, so that its grain does
		m.sheet(func(u: float, v: float) -> Vector3: var a := (k + 0.02 + 0.96 * v) * TAU / n; var e := absf(v - 0.5) * 2.0; var q: float = wide.call(u) + proud[k] - 0.007 * s * pow(e, 8.0); return V(cos(a) * q, h * u, sin(a) * q), 9, 4, func(u: float, v: float) -> Color: return (tone[k] as Color).darkened(0.35 * pow(absf(v - 0.5) * 2.0, 6.0) + 0.22 * smoothstep(0.16, 0.0, u)), MB.WOOD, Vector2(h, 0.12 * s))
	_outward(m, k0, Transform3D.IDENTITY); m.tube([V(0, 0.03 * s, 0), V(0, h * 0.5, 0), V(0, h - (0.17 if lid else 0.05) * s, 0)], [0.235 * s, 0.31 * s, 0.24 * s], Color("2a2119"), MB.WOOD, 18)
	for y: float in [0.0, 1.0]:      # the chime: the thick end of the staves
		if y == 0.0: continue
		for k in n: var a := (k + 0.5) * TAU / n; var q: float = wide.call(y); m.box(T(V(cos(a) * (q - 0.014 * s), h - 0.028 * s, sin(a) * (q - 0.014 * s)), V(0, -a + PI / 2, 0)), V(q * TAU / n * 0.95, 0.060 * s, 0.026 * s), (tone[k] as Color).lightened(0.04), MB.WOOD, 0.006 * s)
	for t: float in [0.045, 0.16, 0.33, 0.67, 0.84, 0.955]:
		var q: float = wide.call(t) + 0.007 * s; var w := 0.020 * s; var lean: float = (float(wide.call(t + 0.02)) - float(wide.call(t - 0.02))) * 0.5; m.tube([V(0, h * t - w, 0), V(0, h * t - w * 0.8, 0), V(0, h * t + w * 0.8, 0), V(0, h * t + w, 0)], [q - lean - 0.004 * s, q - lean, q + lean, q + lean - 0.004 * s], IRON.lerp(Color("7a4a30"), m.r(0.1, 0.45)), MB.METAL, 22, 0.0, Vector3.ZERO, false); var a := m.r(0, TAU)
		for e: float in [-0.05, 0.05]: m.ball(V(cos(a + e) * (q + 0.002), h * t, sin(a + e) * (q + 0.002)), V(0.008, 0.008, 0.008) * s, IRON.lightened(0.25), MB.METAL, 6, 4)
	if lid == 0:
		var r := 0.236 * s; for k in 5:      # the head: five boards cut to a round
			var x0 := lerpf(-r, r, k / 5.0) + 0.002; var x1 := lerpf(-r, r, (k + 1) / 5.0) - 0.002; var q := []; for j in 5: var x := lerpf(x0, x1, j / 4.0); q.append(V(x, h - 0.045 * s, sqrt(maxf(r * r - x * x, 0.0))))
			for j in 5: var x := lerpf(x1, x0, j / 4.0); q.append(V(x, h - 0.045 * s, -sqrt(maxf(r * r - x * x, 0.0))))
			m.face(q, Vector3.UP, col.lerp(GREY, m.r(0.1, 0.6)).darkened(m.r(0, 0.12)), MB.WOOD, q.map(func(p): return Vector2(p.z, p.x)))
		m.board(V(-r * 0.93, h - 0.038 * s, 0), V(r * 0.93, h - 0.038 * s, 0), 0.055 * s, 0.018 * s, col.darkened(0.15)); m.tube([V(0.07 * s, h - 0.045 * s, 0.09 * s), V(0.07 * s, h - 0.012 * s, 0.09 * s)], [0.022 * s, 0.026 * s], DARK, MB.WOOD, 8)
	elif lid == 1:
		m.tube([V(0, h - 0.13 * s, 0), V(0, h - 0.12 * s, 0)], [0.235 * s, 0.235 * s], Color("cfc8b8"), MB.STONE, 16)
		for k in 14: var a := m.r(0, TAU); var d := m.r(0.0, 0.12) * s; Shore.fish(m, T(V(cos(a) * d, h - 0.10 * s + 0.004 * k, sin(a) * d - 0.10 * s), V(PI / 2 + m.r(-0.12, 0.12), 0, 0)) * T(Vector3.ZERO, V(0, m.r(-0.6, 0.6), 0)), 0.22 * s, Shore.FISH.lerp(Color("6f8aa0"), m.r(0, 0.8)))
		m.at = was * at * T(V(0.36 * s, 0.17 * s, 0.10 * s), V(0.0, 0.2, -1.25)); m.tube([V(0, 0, 0), V(0, 0.022 * s, 0)], [0.235 * s, 0.235 * s], col.lerp(GREY, 0.4), MB.WOOD, 18)      # its lid leans against it
	else: for k in 26: var a := k * 2.4; var d := 0.030 * sqrt(k * 1.6) * s; m.ball(V(cos(a) * d, h - (0.05 + 0.10 * d / s * 2.0) * s, sin(a) * d), V(0.040, 0.036, 0.040) * s, [Color("a8392c"), Color("b8923a"), Color("8a9a44"), Color("b0502f")][k % 4], MB.SKIN, 9, 6)
	m.at = was * at
	if tap: m.tube([V(0, 0.14 * s, 0.27 * s), V(0, 0.14 * s, 0.42 * s)], [0.022 * s, 0.018 * s], OAK, MB.WOOD, 8); m.tube([V(0, 0.10 * s, 0.38 * s), V(0, 0.21 * s, 0.38 * s)], [0.012 * s, 0.014 * s], DARK, MB.WOOD, 7); m.board(V(-0.035 * s, 0.215 * s, 0.38 * s), V(0.035 * s, 0.215 * s, 0.38 * s), 0.018 * s, 0.018 * s, DARK)
	m.at = was

## A box of slats: corner posts within, boards with gaps, battens across the ends, nails. what: "" closed, or "net", "cork", "jars", "fish" with the lid off.
static func box(m: MB, at: Transform3D, size: Vector3, col: Color, what := "") -> void:
	var was := m.at; m.at = was * at; var W := size.x; var H := size.y; var D := size.z; var n := maxi(2, roundi(H / 0.13)); var t := 0.022
	m.box(T(V(0, H * 0.48, 0)), V(W - 0.07, H * 0.90, D - 0.07), Color("2a2119")) if what == "" else m.box(T(V(0, H * 0.30, 0)), V(W - 0.07, H * 0.55, D - 0.07), Color("2a2119"))
	for side in 4:
		var b := T(Vector3.ZERO, V(0, PI / 2 * side, 0)); var w := W if side % 2 == 0 else D; var d := (D if side % 2 == 0 else W) / 2
		for k in n:
			var c := col.lerp(GREY, m.r(0.0, 0.6)).darkened(m.r(0, 0.16) + (0.10 if k == 0 else 0.0)); var y := H * (k + 0.5) / n; m.box(b * T(V(m.r(-0.004, 0.004), y, d - t / 2), V(0, 0, m.r(-0.008, 0.008))), V(w - (0.0 if side % 2 == 0 else 2 * t), H / n - 0.014, t), c, MB.WOOD, 0.005)
			for e: float in [-1.0, 1.0]: for q: float in [-0.25, 0.25]: m.ball(b * V(e * (w / 2 - 0.045), y + q * H / n, d + 0.013), V(0.0065, 0.0065, 0.005), IRON.lightened(0.15), MB.METAL, 5, 3)
		for e: float in [-1.0, 1.0]: m.box(b * T(V(e * (w / 2 - 0.045), H / 2, d + 0.006)), V(0.075, H - 0.01, 0.016), col.lerp(GREY, m.r(0.2, 0.5)).darkened(0.08), MB.WOOD, 0.004)
	if what == "":
		var k := maxi(3, roundi(D / 0.13)); for j in k: m.box(T(V(m.r(-0.004, 0.004), H + 0.010, D * ((j + 0.5) / k - 0.5)), V(0, m.r(-0.008, 0.008), 0)), V(W + 0.02, 0.022, D / k - 0.010), col.lerp(GREY, m.r(0.0, 0.6)).darkened(m.r(0, 0.14)), MB.WOOD, 0.005)
		for e: float in [-1.0, 1.0]: m.box(T(V(e * W * 0.36, H + 0.028, 0)), V(0.07, 0.018, D - 0.02), col.lerp(GREY, 0.4).darkened(0.1), MB.WOOD, 0.004)
	match what:
		"net": m.sheet(func(u: float, v: float) -> Vector3: return V((u - 0.5) * (W - 0.07), H * 0.80 + 0.10 * sin(u * PI) * sin(v * PI) + 0.022 * sin(u * 17.0) * cos(v * 14.0), (v - 0.5) * (D - 0.07)), 18, 14, func(u: float, v: float) -> Color: return Shore.NET.darkened(0.30 * absf(sin(u * 23.0 + v * 9.0))), MB.STRAW, Vector2(W, D)); Shore.net(m, func(u: float, v: float) -> Vector3: return V(lerpf(-0.3, 0.35, u) * W, H * 0.98 - (0.0 if v < 0.25 else (v - 0.25) * H * 0.9), D / 2 - 0.10 + 0.14 * minf(v * 4.0, 1.0) + 0.012 * sin(u * 15.0)), 9, 7, Shore.NET, 0.007); for k in 4: Shore._float(m, V((-0.28 + 0.2 * k) * W, H * 0.95, m.r(-0.12, 0.1)), 0.05, Shore.CORK if k % 2 else Shore.SAIL)
		"cork": for k in 26: m.ball(V(m.r(-0.40, 0.40) * W, H * m.r(0.72, 0.98), m.r(-0.38, 0.38) * D), V(0.055, 0.036, 0.055), Shore.CORK.darkened(m.r(0, 0.25)), MB.BARK, 9, 5, Basis.from_euler(V(m.r(-0.6, 0.6), 0, m.r(-0.6, 0.6))))
		"jars": m.sheet(func(u: float, v: float) -> Vector3: return V((u - 0.5) * (W - 0.07), H * 0.62 + 0.03 * sin(u * 19.0) * cos(v * 16.0), (v - 0.5) * (D - 0.07)), 12, 10, Haven.DRY, MB.STRAW, Vector2(W, D)); for k in 6: jug(m, V((-0.28 + 0.28 * (k % 3)) * W, H * 0.60, (-0.20 + 0.40 * (k / 3)) * D), 0.75, [CLAY, Color("6f7f78"), Color("b79a70")][k % 3])
		"fish": for k in 16: Shore.fish(m, T(V(m.r(-0.30, 0.30) * W, H * 0.78 + 0.010 * k, -0.16 + m.r(-0.03, 0.03)), V(PI / 2 + m.r(-0.10, 0.10), 0, 0)) * T(Vector3.ZERO, V(0, m.r(-0.35, 0.35), 0)), 0.30, Shore.FISH.lerp(Color("6f8aa0"), m.r(0, 0.8)))
	m.at = was

static func bench(m: MB, at: Transform3D, L: float, col: Color) -> void:      # 0.44 high: two boards, splayed legs pinned through, a rail
	var was := m.at; m.at = was * at
	for z: float in [-0.092, 0.092]: m.board(V(-L / 2 + m.r(0, 0.006), 0.418, z), V(L / 2 - m.r(0, 0.006), 0.418, z), 0.178, 0.044, col.lerp(GREY, m.r(0.1, 0.5)).darkened(m.r(0, 0.10)), Vector3.UP, MB.WOOD, 0.009)
	for x: float in [-1.0, 1.0]:
		m.board(V(x * (L / 2 - 0.20), 0.375, -0.17), V(x * (L / 2 - 0.20), 0.375, 0.17), 0.09, 0.05, col.darkened(0.2))
		for z: float in [-1.0, 1.0]: m.tube([V(x * (L / 2 - 0.13), 0.0, z * 0.185), V(x * (L / 2 - 0.17), 0.22, z * 0.145), V(x * (L / 2 - 0.20), 0.43, z * 0.10)], [0.026, 0.030, 0.026], col.lerp(OAK, 0.4), MB.WOOD, 8, 0.01); m.tube([V(x * (L / 2 - 0.20), 0.436, z * 0.10), V(x * (L / 2 - 0.20), 0.4405, z * 0.10)], [0.025, 0.024], DARK, MB.WOOD, 8)
		m.tube([V(x * (L / 2 - 0.155), 0.15, -0.16), V(x * (L / 2 - 0.155), 0.15, 0.16)], [0.015, 0.015], col.darkened(0.15), MB.WOOD, 6)
	m.tube([V(-L / 2 + 0.16, 0.155, 0), V(L / 2 - 0.16, 0.155, 0)], [0.016, 0.016], col.darkened(0.15), MB.WOOD, 6); m.at = was

static func _settle(m: MB, i: int) -> void:      # a bench with a back, painted once
	var col: Color = [Color("6a8a86"), Color("9a5a44")][i]; bench(m, T(V(0, -0.01, 0.03)), 1.50, PINE)
	for x: float in [-1.0, 1.0]:
		m.board(V(x * 0.73, 0.0, -0.22), V(x * 0.73, 0.50, -0.20), 0.07, 0.06, col.darkened(0.15), V(0, 0, 1)); m.board(V(x * 0.73, 0.49, -0.20), V(x * 0.73, 1.02, -0.31), 0.07, 0.055, col.darkened(0.12), V(0, 0, 1)); m.board(V(x * 0.73, 0.0, 0.24), V(x * 0.73, 0.68, 0.24), 0.06, 0.06, col.darkened(0.15), V(0, 0, 1))
		m.board(V(x * 0.73, 0.69, -0.26), V(x * 0.73, 0.69, 0.30), 0.09, 0.035, col); m.ball(V(x * 0.73, 1.045, -0.315), V(0.042, 0.042, 0.042), col.darkened(0.1), MB.WOOD, 9, 6)
	for q in [[0.98, 0.10, -0.300], [0.56, 0.07, -0.213]]: m.board(V(-0.73, q[0], q[2]), V(0.73, q[0], q[2]), q[1], 0.032, col.lerp(GREY, 0.2), V(0, 1, -0.2))
	for k in 9: var x := -0.62 + 0.155 * k; var c := col.lerp(GREY, m.r(0.1, 0.5)); m.board(V(x, 0.57, -0.213), V(x, 0.95, -0.296), 0.075, 0.018, c, V(0, 0, 1), MB.WOOD, 0.005); if k == 4: m.ball(V(x, 0.77, -0.243), V(0.030, 0.034, 0.008), col.darkened(0.5), MB.WOOD, 10, 5)

static func _stool(m: MB, col: Color) -> void:
	m.tube([V(0, 0.385, 0), V(0, 0.395, 0), V(0, 0.42, 0), V(0, 0.432, 0)], [0.165, 0.182, 0.184, 0.172], col.lerp(GREY, 0.25), MB.WOOD, 20, 0.006); for k in 3: var a := k * TAU / 3 + 0.5; m.tube([V(cos(a) * 0.205, 0, sin(a) * 0.205), V(cos(a) * 0.155, 0.2, sin(a) * 0.155), V(cos(a) * 0.105, 0.40, sin(a) * 0.105)], [0.020, 0.026, 0.022], col.darkened(0.15), MB.WOOD, 8, 0.01); m.tube([V(cos(a) * 0.105, 0.431, sin(a) * 0.105), V(cos(a) * 0.105, 0.434, sin(a) * 0.105)], [0.021, 0.020], DARK, MB.WOOD, 8)
	for k in 3: var a := k * TAU / 3 + 0.5; var b := a + TAU / 3; m.tube([V(cos(a) * 0.168, 0.15, sin(a) * 0.168), V(cos(b) * 0.168, 0.15, sin(b) * 0.168)], [0.012, 0.012], col.darkened(0.1), MB.WOOD, 6)

static func _chair(m: MB, col: Color) -> void:      # a ladder back and a seat of twisted rush
	for x: float in [-1.0, 1.0]:
		m.tube([V(x * 0.205, 0, 0.195), V(x * 0.205, 0.25, 0.195), V(x * 0.205, 0.465, 0.195)], [0.020, 0.024, 0.022], col.darkened(0.1), MB.WOOD, 8, 0.008); m.tube([V(x * 0.190, 0, -0.20), V(x * 0.190, 0.45, -0.185), V(x * 0.185, 0.80, -0.225), V(x * 0.180, 1.02, -0.265)], [0.020, 0.024, 0.022, 0.017], col.darkened(0.1), MB.WOOD, 8, 0.008); m.ball(V(x * 0.180, 1.04, -0.268), V(0.024, 0.030, 0.024), col, MB.WOOD, 8, 6)
		for y: float in [0.14, 0.27]: m.tube([V(x * 0.200, y, 0.195), V(x * 0.192, y, -0.195)], [0.012, 0.012], col, MB.WOOD, 6)
	for y: float in [0.18, 0.31]: m.tube([V(-0.205, y, 0.195), V(0.205, y, 0.195)], [0.013, 0.013], col, MB.WOOD, 6)
	for q in [[0.62, -0.203], [0.77, -0.222], [0.92, -0.246]]: m.sheet(func(u: float, v: float) -> Vector3: return V((u - 0.5) * 0.37, q[0] + (v - 0.5) * (0.055 + 0.03 * sin(u * PI)), q[1] - 0.022 * sin(u * PI) + 0.010), 10, 2, col.lerp(GREY, 0.2), MB.WOOD, Vector2(0.37, 0.08), V(0, 0, 1)); m.sheet(func(u: float, v: float) -> Vector3: return V((u - 0.5) * 0.37, q[0] + (v - 0.5) * (0.055 + 0.03 * sin(u * PI)), q[1] - 0.022 * sin(u * PI) - 0.010), 10, 2, col.lerp(GREY, 0.2), MB.WOOD, Vector2(0.37, 0.08), V(0, 0, -1))
	for side in 4:      # four fields of rush that meet in the middle
		var b := Basis(Vector3.UP, PI / 2 * side); for k in 9: var z := 0.018 + 0.0215 * k; m.tube([b * V(-z * 1.02, 0.452 - 0.012 * (1.0 - k / 9.0), z), b * V(z * 1.02, 0.452 - 0.012 * (1.0 - k / 9.0), z)], [0.0125, 0.0125], Color("b99a5c").lerp(Color("8a7440"), m.r(0, 0.7)), MB.STRAW, 6, 0.08)
	m.box(T(V(0, 0.432, 0)), V(0.38, 0.02, 0.38), Color("7a6238"), MB.STRAW)

# ---------------------------------------------------------------- tables and what stands on them
static func mug(m: MB, p: Vector3, col := OAK) -> void:
	m.tube([p, p + V(0, 0.115, 0)], [0.044, 0.038], col, MB.WOOD, 11, 0.02); m.tube([p + V(0, 0.112, 0), p + V(0, 0.117, 0)], [0.031, 0.031], Color("c9a25a"), MB.CLOTH, 9); for y: float in [0.025, 0.088]: m.tube([p + V(0, y - 0.006, 0), p + V(0, y + 0.006, 0)], [0.0455 - 0.05 * y, 0.0452 - 0.05 * y], IRON, MB.METAL, 11)
	m.tube([p + V(0.036, 0.095, 0), p + V(0.078, 0.090, 0), p + V(0.080, 0.040, 0), p + V(0.040, 0.030, 0)], [0.008, 0.009, 0.009, 0.008], col.darkened(0.15), MB.WOOD, 6)
static func jug(m: MB, p: Vector3, s := 1.0, col := CLAY) -> void:
	m.tube([p, p + V(0, 0.02, 0) * s, p + V(0, 0.10, 0) * s, p + V(0, 0.17, 0) * s, p + V(0, 0.22, 0) * s, p + V(0, 0.25, 0) * s], [0.055 * s, 0.070 * s, 0.092 * s, 0.070 * s, 0.040 * s, 0.050 * s], [col.darkened(0.15), col.darkened(0.1), col, col, col.lightened(0.1), col.lightened(0.12)], MB.STONE, 14); m.tube([p + V(0, 0.249, 0) * s, p + V(0, 0.251, 0) * s], [0.040 * s, 0.040 * s], Color("1d1612"), MB.STONE, 10); m.tube([p + V(0.045, 0.235, 0) * s, p + V(0.105, 0.22, 0) * s, p + V(0.110, 0.15, 0) * s, p + V(0.082, 0.11, 0) * s], [0.011 * s, 0.012 * s, 0.012 * s, 0.010 * s], col, MB.STONE, 7)
static func bowl(m: MB, p: Vector3, r: float, col: Color, soup := Color("b98a52")) -> void: m.tube([p, p + V(0, 0.012, 0), p + V(0, 0.055, 0), p + V(0, 0.062, 0)], [r * 0.5, r * 0.62, r, r * 0.96], col, MB.WOOD, 14); m.tube([p + V(0, 0.056, 0), p + V(0, 0.063, 0)], [r * 0.86, r * 0.86], soup, MB.SKIN, 12)
static func plate(m: MB, p: Vector3, r: float, col := Color("8f8d88")) -> void: m.tube([p, p + V(0, 0.006, 0), p + V(0, 0.016, 0)], [r * 0.6, r * 0.75, r], col, MB.METAL, 16); m.tube([p + V(0, 0.012, 0), p + V(0, 0.017, 0)], [r * 0.80, r * 0.94], col.darkened(0.12), MB.METAL, 16)
static func bread(m: MB, p: Vector3, turn: float) -> void:
	var b := Basis(Vector3.UP, turn); m.tube([p + b * V(-0.15, 0.035, 0), p + b * V(-0.08, 0.045, 0), p + b * V(0.06, 0.045, 0), p + b * V(0.13, 0.035, 0)], [Vector2(0.03, 0.03), Vector2(0.052, 0.062), Vector2(0.052, 0.062), Vector2(0.03, 0.03)], [Color("a8713a"), Color("bf8747"), Color("bf8747"), Color("a8713a")], MB.STONE, 11, 0.03); for k in 3: m.board(p + b * V(-0.07 + 0.055 * k, 0.091, -0.035), p + b * V(-0.045 + 0.055 * k, 0.091, 0.035), 0.012, 0.006, Color("e3c48e"), Vector3.UP, MB.STONE, 0.002)
static func candle(m: MB, p: Vector3) -> void:
	m.tube([p, p + V(0, 0.012, 0)], [0.065, 0.07], IRON, MB.METAL, 12); m.tube([p + V(0, 0.01, 0), p + V(0, 0.13, 0)], [0.022, 0.019], Props.glow(Color("efe0bb"), 0.25), MB.SKIN, 9); m.tube([p + V(0, 0.13, 0), p + V(0, 0.155, 0), p + V(0.002, 0.195, 0)], [0.006, 0.012, 0.001], Props.glow(Color("ffc46a"), 0.95), MB.SKIN, 7); m.tube([p + V(0.017, 0.11, 0.008), p + V(0.022, 0.06, 0.010)], [0.006, 0.008], Color("e8d8b0"), MB.SKIN, 5)
static func _top(m: MB, L: float, D: float, y: float, col: Color) -> void:      # planks, breadboard ends, pegs
	var n := roundi(D / 0.16); for k in n: m.board(V(-L / 2 + 0.07 + m.r(-0.002, 0.002), y - 0.022 + m.r(-0.002, 0.002), D * ((k + 0.5) / n - 0.5)), V(L / 2 - 0.07, y - 0.022 + m.r(-0.002, 0.002), D * ((k + 0.5) / n - 0.5)), D / n - 0.007, 0.044, col.lerp(GREY, m.r(0.05, 0.5)).darkened(m.r(0, 0.14)), Vector3.UP, MB.WOOD, 0.007)
	for e: float in [-1.0, 1.0]: m.board(V(e * (L / 2 - 0.035), y - 0.022, -D / 2 - 0.01), V(e * (L / 2 - 0.035), y - 0.022, D / 2 + 0.01), 0.075, 0.050, col.darkened(0.10), Vector3.UP, MB.WOOD, 0.008); for k in 4: m.tube([V(e * (L / 2 - 0.035), y + 0.0025, D * (k / 3.0 - 0.5) * 0.85), V(e * (L / 2 - 0.035), y + 0.0045, D * (k / 3.0 - 0.5) * 0.85)], [0.011, 0.010], DARK, MB.WOOD, 7)
static func _feast(m: MB, i: int) -> void:      # the long table of the village with a bench on each side
	var y := 0.78; _top(m, 1.98, 0.80, y, [PINE, OAK][i])
	for e: float in [-1.0, 1.0]:      # sawn trestles and a wedge that holds the rail
		m.board(V(e * 0.68, y - 0.075, -0.33), V(e * 0.68, y - 0.075, 0.33), 0.09, 0.06, DARK.lerp(GREY, 0.3)); m.board(V(e * 0.68, 0.03, -0.32), V(e * 0.68, 0.03, 0.32), 0.10, 0.06, DARK.lerp(GREY, 0.3)); for z: float in [-1.0, 1.0]: m.board(V(e * 0.68, 0.05, z * 0.25), V(e * 0.68, y - 0.09, -z * 0.20), 0.09, 0.05, OAK.lerp(GREY, 0.3), V(1, 0, 0))
		m.board(V(e * 0.78, 0.31, 0), V(e * 0.78, 0.47, 0), 0.05, 0.022, OAK, V(1, 0, 0))
	m.board(V(-0.86, 0.39, 0), V(0.86, 0.39, 0), 0.04, 0.11, DARK.lerp(GREY, 0.3)); for z: float in [-0.68, 0.68]: bench(m, T(V(0, 0, z)), 1.80, [PINE, GREY][i])
	candle(m, V(0.12, y, 0.0)); jug(m, V(-0.18, y, 0.10), 1.05, CLAY); jug(m, V(0.52, y, -0.06), 0.8, Color("6f7f78")); bread(m, V(-0.50, y, -0.02), 0.5); m.board(V(-0.68, y + 0.004, 0.0), V(-0.32, y + 0.004, -0.02), 0.20, 0.014, OAK)
	for q in [[-0.52, 0.27, 0], [0.48, 0.27, 1], [-0.46, -0.27, 1], [0.54, -0.27, 0]]:
		if q[2]: bowl(m, V(q[0], y, q[1]), 0.085, OAK.lightened(0.1)); m.tube([V(q[0] + 0.04, y + 0.06, q[1]), V(q[0] + 0.15, y + 0.10, q[1] + 0.03)], [0.012, 0.006], PINE, MB.WOOD, 5)
		else: plate(m, V(q[0], y, q[1]), 0.115); Shore.fish(m, T(V(q[0], y + 0.030, q[1] - 0.10), V(PI / 2, 0, 0)), 0.20, Color("b98a4c"))
		mug(m, V(q[0] + 0.19, y, q[1] - 0.05 * signf(q[1]))); m.board(V(q[0] - 0.15, y + 0.004, q[1] - 0.08), V(q[0] - 0.15, y + 0.004, q[1] + 0.05), 0.014, 0.003, Color("a7a9ac"), Vector3.UP, MB.METAL, 0.001); m.board(V(q[0] - 0.15, y + 0.007, q[1] + 0.05), V(q[0] - 0.15, y + 0.007, q[1] + 0.13), 0.018, 0.012, DARK)
	for k in 5: m.ball(V(0.80 + 0.035 * (k % 2), y + 0.025, -0.08 + 0.06 * k), V(0.034, 0.031, 0.034), [Color("a8392c"), Color("b8923a")][k % 2], MB.SKIN, 9, 6)
static func _round_table(m: MB, i: int) -> void:      # a ship's cable drum turned into a table, or boards on a cask
	var y := 0.76; var R := 0.50; var n := 6
	for k in n: var x0 := lerpf(-R, R, float(k) / n) + 0.003; var x1 := lerpf(-R, R, (k + 1.0) / n) - 0.003; var q := []; for j in 5: var x := lerpf(x0, x1, j / 4.0); q.append(V(x, y, sqrt(maxf(R * R - x * x, 0.0)))); if j == 4: for l in 5: var z := lerpf(x1, x0, l / 4.0); q.append(V(z, y, -sqrt(maxf(R * R - z * z, 0.0)))); if l == 4: m.face(q, Vector3.UP, PINE.lerp(GREY, m.r(0.1, 0.6)).darkened(m.r(0, 0.12)), MB.WOOD, q.map(func(p): return Vector2(p.z, p.x)))
	m.tube([V(0, y - 0.045, 0), V(0, y - 0.040, 0), V(0, y - 0.004, 0), V(0, y - 0.001, 0)], [R - 0.01, R, R, R - 0.004], PINE.lerp(GREY, 0.4).darkened(0.1), MB.WOOD, 32, 0.0, Vector3.ZERO, false); m.tube([V(0, y - 0.047, 0), V(0, y - 0.044, 0)], [R - 0.01, R - 0.01], DARK, MB.WOOD, 24)
	if i == 0: cask(m, Transform3D.IDENTITY, 0.86, OAK)
	else: m.tube([V(0, 0.05, 0), V(0, 0.35, 0), V(0, 0.72, 0)], [0.09, 0.065, 0.085], OAK, MB.WOOD, 10, 0.01); for k in 4: var a := k * PI / 2 + 0.4; m.board(V(0, 0.16, 0), V(cos(a) * 0.36, 0.03, sin(a) * 0.36), 0.07, 0.08, OAK.darkened(0.1)); m.board(V(0, y - 0.07, 0), V(cos(a) * 0.40, y - 0.07, sin(a) * 0.40), 0.06, 0.05, OAK.darkened(0.1))
	mug(m, V(0.22, y, 0.16)); mug(m, V(-0.24, y, -0.12)); jug(m, V(0.05, y, -0.20), 0.95, [Color("6f7f78"), CLAY][i]); candle(m, V(-0.06, y, 0.06)) if i else bowl(m, V(-0.10, y, 0.18), 0.09, OAK, Color("8f3a2a"))
	for k in 2: m.box(T(V(0.10 + 0.05 * k, y + 0.011, 0.02 + 0.05 * k), V(0, 0.4 + k, 0)), V(0.022, 0.022, 0.022), Color("e6dcc4"), MB.STONE, 0.004)      # dice
	for k in 4: m.tube([V(-0.30 + 0.04 * k, y, 0.05 + 0.03 * (k % 2)), V(-0.30 + 0.04 * k, y + 0.004, 0.05 + 0.03 * (k % 2))], [0.014, 0.014], Color("b08a48"), MB.METAL, 9)
static func _work_bench(m: MB) -> void:      # where oars, blocks and stools are made
	var y := 0.84; _top(m, 1.80, 0.60, y, OAK); m.board(V(-0.83, y - 0.10, 0.27), V(0.83, y - 0.10, 0.27), 0.03, 0.13, OAK.darkened(0.12)); m.board(V(-0.78, 0.20, 0), V(0.78, 0.20, 0), 0.42, 0.03, PINE.lerp(GREY, 0.5))
	for x: float in [-0.76, 0.76]: for z: float in [-0.22, 0.22]: m.board(V(x, 0, z), V(x, y - 0.04, z), 0.09, 0.09, OAK.lerp(GREY, 0.3), V(0, 0, 1))
	m.box(T(V(-0.55, y - 0.10, 0.36)), V(0.26, 0.20, 0.05), OAK.darkened(0.05)); m.tube([V(-0.55, y - 0.11, 0.28), V(-0.55, y - 0.11, 0.50)], [0.022, 0.022], IRON, MB.METAL, 9); m.tube([V(-0.55, y - 0.22, 0.47), V(-0.55, y, 0.47)], [0.011, 0.011], OAK, MB.WOOD, 6)      # the vice
	m.at = T(V(0.10, y, 0.05), V(0, 0.35, 0)); m.box(T(V(0, 0.035, 0)), V(0.24, 0.07, 0.065), PINE); m.tube([V(-0.06, 0.07, 0), V(-0.09, 0.14, 0)], [0.018, 0.022], PINE.darkened(0.1), MB.WOOD, 7); m.box(T(V(0.02, 0.10, 0), V(0, 0, 0.7)), V(0.018, 0.10, 0.045), Color("a7a9ac"), MB.METAL, 0.003)      # a plane
	m.at = T(V(0.50, y, -0.10), V(0, -0.5, 0)); m.board(V(-0.05, 0.006, 0), V(0.42, 0.006, 0), 0.10, 0.004, Color("9a9ca0"), Vector3.UP, MB.METAL, 0.001); m.tube([V(-0.16, 0.014, 0.0), V(-0.05, 0.014, 0)], [Vector2(0.05, 0.012), Vector2(0.045, 0.012)], OAK, MB.WOOD, 8)      # a saw
	m.at = T(V(-0.30, y, -0.12), V(0, 0.9, 0)); m.tube([V(0, 0.022, 0), V(0.30, 0.022, 0)], [0.014, 0.016], PINE, MB.WOOD, 7); m.box(T(V(0.0, 0.03, 0)), V(0.05, 0.05, 0.13), IRON, MB.METAL, 0.006); m.at = Transform3D.IDENTITY
	for k in 5: m.tube([V(0.68, y, -0.20 + 0.05 * k), V(0.68, y + 0.02, -0.02 + 0.05 * k)], [0.009, 0.005], IRON.lightened(0.2) if k % 2 else PINE, MB.METAL if k % 2 else MB.WOOD, 6)
	for k in 26: var a := m.r(0, TAU); var p := V(m.r(-0.9, 0.9), 0.012, m.r(0.2, 0.75)) if k % 3 else V(m.r(-0.5, 0.5), y + 0.010, m.r(-0.2, 0.2)); var o := V(cos(a), 0, sin(a)); m.sheet(func(u: float, v: float) -> Vector3: var w := u * 5.0; return p + o * (0.02 * cos(w) + 0.012 * u) + V(0, 0.018 + 0.018 * sin(w), 0) + o.cross(Vector3.UP) * (v - 0.5) * 0.03, 8, 1, Color("dcbc84").darkened(m.r(0, 0.15)), MB.WOOD, Vector2(0.1, 0.03), o)      # shavings, still curled
	cask(m, T(V(0.52, 0.215, 0.0)), 0.38, PINE); box(m, T(V(-0.30, 0.215, 0.0), V(0, 0.2, 0)), V(0.46, 0.22, 0.30), PINE, "cork")
static func _saw_horse(m: MB) -> void:
	for x: float in [-0.55, 0.55]:
		m.board(V(x, 0.58, -0.26), V(x, 0.58, 0.26), 0.10, 0.09, OAK.lerp(GREY, 0.3)); for z: float in [-1.0, 1.0]: for e: float in [-1.0, 1.0]: m.board(V(x + e * 0.17, 0, z * 0.24), V(x + e * 0.03, 0.57, z * 0.18), 0.07, 0.045, PINE.lerp(GREY, m.r(0.2, 0.5)), V(0, 0, 1))
		for z: float in [-0.215, 0.215]: m.board(V(x - 0.13, 0.20, z), V(x + 0.13, 0.20, z), 0.03, 0.07, PINE.lerp(GREY, 0.4))
	for k in 3: m.board(V(-0.95 + 0.05 * k, 0.645, -0.15 + 0.155 * k), V(0.95 + 0.04 * k, 0.645, -0.14 + 0.15 * k), 0.145, 0.035, Color("cda874").darkened(m.r(0, 0.14)))
	m.board(V(-0.70, 0.682, 0.05), V(0.80, 0.682, -0.05), 0.13, 0.035, Color("cda874")); m.at = T(V(0.20, 0.70, 0.02), V(0, 1.2, 0)); m.board(V(-0.05, 0.006, 0), V(0.42, 0.006, 0), 0.10, 0.004, Color("9a9ca0"), Vector3.UP, MB.METAL, 0.001); m.tube([V(-0.16, 0.014, 0), V(-0.05, 0.014, 0)], [Vector2(0.05, 0.012), Vector2(0.045, 0.012)], OAK, MB.WOOD, 8); m.at = Transform3D.IDENTITY
	for k in 30: m.ball(V(m.r(-0.8, 0.9), 0.006, m.r(-0.35, 0.35)), V(m.r(0.02, 0.06), 0.006, m.r(0.02, 0.05)), Color("d8b680").darkened(m.r(0, 0.15)), MB.STONE, 6, 3)
static func _cask_pile(m: MB, i: int) -> void:      # three on their sides on a cradle, one with a tap
	for z: float in [-0.24, 0.24]: m.board(V(-0.75, 0.05, z), V(0.75, 0.05, z), 0.09, 0.10, DARK.lerp(GREY, 0.3)); for x: float in [-0.70, 0.0, 0.70]: m.box(T(V(x, 0.13, z), V(0, 0, 0.0)), V(0.08, 0.09, 0.08), DARK)
	for q in [[-0.35, 0.40, 0], [0.35, 0.40, 1], [0.0, 0.985, 2]]: cask(m, T(V(q[0], q[1], -0.44), V(PI / 2, 0, 0)) * T(Vector3.ZERO, V(0, q[2] * 1.3 + i, 0)), 1.02, [OAK, GREY, PINE][q[2]])
	m.at = T(V(-0.35, 0.26, 0.40)); m.tube([V(0, 0, 0), V(0, 0, 0.14)], [0.022, 0.018], OAK, MB.WOOD, 8); m.tube([V(0, -0.045, 0.10), V(0, 0.06, 0.10)], [0.012, 0.014], DARK, MB.WOOD, 7); m.board(V(-0.04, 0.065, 0.10), V(0.04, 0.065, 0.10), 0.018, 0.018, DARK); m.at = Transform3D.IDENTITY; Haven._bucket(m, V(-0.35, 0, 0.56), 0.62)
static func _box_pile(m: MB, i: int) -> void:
	box(m, T(V(-0.38, 0, -0.10), V(0, 0.06, 0)), V(0.74, 0.50, 0.56), PINE, ""); box(m, T(V(0.42, 0, -0.14), V(0, -0.10, 0)), V(0.66, 0.42, 0.52), GREY, ["net", "jars"][i]); box(m, T(V(-0.34, 0.54, -0.12), V(0, -0.22, 0)), V(0.56, 0.36, 0.44), OAK.lerp(PINE, 0.5), ["cork", ""][i]); box(m, T(V(0.12, 0, 0.42), V(0, 0.35, 0)), V(0.52, 0.24, 0.36), PINE, "fish")
	m.at = T(V(0.70, 0.0, 0.32), V(-0.30, 0.5, 0)); for k in 4: m.box(T(V(-0.21 + 0.14 * k, 0.24, 0)), V(0.13, 0.48, 0.02), PINE.lerp(GREY, m.r(0, 0.6)), MB.WOOD, 0.005); m.at = T(V(0.70, 0.0, 0.32), V(-0.30, 0.5, 0)); for y: float in [0.10, 0.38]: m.box(T(V(0, y, 0.018)), V(0.54, 0.06, 0.016), PINE.darkened(0.1), MB.WOOD, 0.004)      # the lid
	m.at = Transform3D.IDENTITY
static func _wash_tub(m: MB, i: int) -> void:      # half a cask with water, and what is washed in it
	var n := 20; var h := 0.40; var tone := []; for k in n: tone.append(OAK.lerp([GREY, PINE][k % 2], m.r(0.0, 0.6)).darkened(m.r(0, 0.15)))
	for side: float in [1.0, -1.0]:
		var k0 := m.v.size(); for k in n: m.sheet(func(u: float, v: float) -> Vector3: var a := (k + 0.02 + 0.96 * v) * TAU / n; var q := 0.36 + 0.09 * u - (0.0 if side > 0 else 0.026) - 0.006 * pow(absf(v - 0.5) * 2.0, 8.0) * side; return V(cos(a) * q, h * u, sin(a) * q), 5, 3, func(_u: float, v: float) -> Color: return (tone[k] as Color).darkened(0.35 * pow(absf(v - 0.5) * 2.0, 6.0) + (0.0 if side > 0 else 0.2)), MB.WOOD, Vector2(h, 0.12))
		_outward(m, k0, Transform3D.IDENTITY); if side < 0: for k in range(k0, m.v.size()): m.n[k] = -m.n[k]
	for k in n: var a := (k + 0.5) * TAU / n; m.box(T(V(cos(a) * 0.436, h, sin(a) * 0.436), V(0, -a + PI / 2, 0)), V(0.132, 0.012, 0.030), (tone[k] as Color).lightened(0.05), MB.WOOD, 0.003)
	for y: float in [0.07, 0.30]: m.tube([V(0, y - 0.018, 0), V(0, y - 0.014, 0), V(0, y + 0.014, 0), V(0, y + 0.018, 0)], [0.362 + 0.225 * y, 0.370 + 0.225 * y, 0.374 + 0.225 * y, 0.366 + 0.225 * y], IRON.lerp(Color("7a4a30"), 0.3), MB.METAL, 24, 0.0, Vector3.ZERO, false)
	for e: float in [-1.0, 1.0]: m.board(V(e * 0.445, h * 0.6, 0), V(e * 0.465, h + 0.12, 0), 0.13, 0.03, OAK, V(1, 0, 0)); m.ball(V(e * 0.466, h + 0.06, 0), V(0.020, 0.022, 0.032), DARK, MB.WOOD, 8, 5)
	m.tube([V(0, h - 0.10, 0), V(0, h - 0.09, 0)], [0.40, 0.40], Color("55707a") if i == 0 else Color("a9bcc0"), MB.METAL, 22)
	if i == 0: for k in 30: var a := m.r(0, TAU); var d := m.r(0, 0.28); m.ball(V(cos(a) * d, h - 0.085, sin(a) * d), V(0.040, 0.018, 0.026), Color("2c3444").lightened(m.r(0, 0.14)), MB.METAL, 7, 4, Basis.from_euler(V(m.r(-0.6, 0.6), m.r(0, 6), m.r(-0.6, 0.6))))
	else:
		m.sheet(func(u: float, v: float) -> Vector3: var x := (u - 0.5) * 0.34; return V(x + 0.10, h - 0.08 + (0.10 * sin(minf(v * 1.6, 1.0) * PI) if v < 0.62 else 0.10 - (v - 0.62) * 0.95) + 0.015 * sin(u * 14.0), lerpf(-0.12, 0.47, minf(v * 1.55, 1.0)) + 0.02 * sin(u * 9.0 + v * 6.0)), 12, 14, Color("c9c2b0"), MB.CLOTH, Vector2(0.34, 0.8), V(0, 0.6, 1)); for k in 24: var a := m.r(0, TAU); var d := m.r(0.1, 0.36); var s := m.r(0.015, 0.04); m.ball(V(cos(a) * d, h - 0.085, sin(a) * d), V(s, s * 0.6, s), Color("eef2f0"), MB.SKIN, 7, 4)
		m.at = T(V(-0.16, h - 0.16, -0.12), V(-0.45, 0.5, 0)); m.box(T(V(0, 0.18, 0)), V(0.26, 0.42, 0.022), PINE); for k in 9: m.tube([V(-0.10, 0.04 + 0.033 * k, 0.013), V(0.10, 0.04 + 0.033 * k, 0.013)], [0.010, 0.010], PINE.darkened(0.1), MB.WOOD, 6); m.at = Transform3D.IDENTITY
