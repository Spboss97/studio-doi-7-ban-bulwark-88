class_name Shore
extends RefCounted
## The things of a fishing village by the sea: low houses under roped thatch, boats on the sand and on the water, nets and fish hung out to dry, the bell, the light of the pier, and a grave dug for somebody who did not need it.

# kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"fisher_house": ["tall", Vector2(4.1, 3.1), Vector2.ZERO, [[Vector3(1.05, 1.0, 2.1), Color("ffb866"), 1.5, 4.8, false]], 0],
	"smack": ["tall", Vector2(5.2, 1.7), Vector2.ZERO, [], 0], "smack_afloat": ["tall", Vector2(5.0, 1.6), Vector2.ZERO, [[Vector3(-2.2, 1.35, 0), Color("ffb052"), 1.6, 5.0, false]], 1],
	"rowboat": ["low", Vector2(2.7, 1.0), Vector2.ZERO, [], 1], "rowboat_ashore": ["low", Vector2(2.7, 1.0), Vector2.ZERO, [], 0], "upturned_boat": ["low", Vector2(2.9, 1.2), Vector2.ZERO, [], 0],
	"net_rack": ["tall", Vector2(3.3, 0.5), Vector2.ZERO, [], 0], "fish_rack": ["tall", Vector2(2.5, 0.8), Vector2.ZERO, [], 0], "fish_table": ["low", Vector2(1.6, 0.8), Vector2.ZERO, [], 0],
	"pots": ["low", Vector2(0.72, 0), Vector2.ZERO, [], 0], "net_heap": ["low", Vector2(0.62, 0), Vector2.ZERO, [], 0], "anchor": ["low", Vector2(0.45, 0), Vector2.ZERO, [], 0],
	"bell_frame": ["tall", Vector2(1.7, 0.7), Vector2.ZERO, [], 0], "beacon": ["tall", Vector2(0.95, 0), Vector2.ZERO, [[Vector3(0, 4.35, 0.5), Color("ff9a3c"), 3.4, 9.0, false]], 0],
	"empty_grave": ["low", Vector2(1.5, 2.6), Vector2(0, 0.25), [], 0], "driftwood": ["low", Vector2(1.9, 0.4), Vector2.ZERO, [], 0], "shells": ["clean", Vector2.ZERO, Vector2.ZERO, [], 0], "oars": ["tall", Vector2(0.35, 0), Vector2.ZERO, [], 0]}

const GREYWOOD := Color("8a8579"); const TARRED := Color("3d352e"); const THATCH := Color("a8935e"); const NET := Color("6f6a4e"); const CORK := Color("b98a54"); const SEA := Color("3f6f7c"); const SAIL := Color("8e3f2a"); const LIME := Color("d2c8b2"); const FISH := Color("93a3ab")
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(400 + i * 17 + kind.length())
	match kind:
		"fisher_house": _house(m, i)
		"smack": _smack(m, true)
		"smack_afloat": m.at = T(V(0, -0.05, 0)); _smack(m, false)
		"rowboat", "rowboat_ashore": m.at = T(V(0, 0.02, 0), V(0.10 if kind == "rowboat_ashore" else 0.0, 0, 0)); hull(m, 2.9, 0.62, 0.46, [Color("7d9a94"), Color("a8593c")][i], true); _oars_in(m)
		"upturned_boat": _upturned(m)
		"net_rack": _net_rack(m)
		"fish_rack": _fish_rack(m)
		"fish_table": _table(m)
		"pots":
			for q in [[-0.30, 0, 0.12, 0.2], [0.34, 0, 0.02, 1.2], [0.0, 0.40, 0.06, 0.6]]: _pot(m, T(V(q[0], q[1], q[2]), V(0, q[3], 0)))
			_float(m, V(-0.1, 0.12, 0.55), 0.13, SAIL)
		"net_heap": _heap(m)
		"anchor": _anchor(m)
		"bell_frame": _bell(m)
		"beacon": _beacon(m)
		"empty_grave": _grave(m)
		"driftwood": _drift(m)
		"shells": _shells(m)
		"oars":
			for q: float in [-0.16, 0.02, 0.2]: m.at = T(V(q, 0, 0), V(-0.16 + q * 0.4, q * 3.0, q * 0.5)); _oar(m, V(0, 0, 0), V(0, 2.5, 0))
	return [m]

# ---------------------------------------------------------------- boats
## A clinker hull along x: n strakes, each lapping over the one below; its bow (+x) stands higher.
static func hull(m: MB, L: float, W: float, H: float, paint: Color, thwarts: bool, rows := 6) -> void:
	var at := func(t: float, u: float, sg: float) -> Vector3:      # t: 0 stern to 1 bow; u: 0 keel to 1 rim
		var fat := pow(maxf(1.0 - pow(absf(t * 2.0 - 0.92) / 1.10, 2.7), 0.0), 0.62); var rise := pow(t, 4.0) * H * 0.75 + pow(1.0 - t, 5.0) * H * 0.30
		return V((t - 0.5) * L * (1.0 - 0.10 * (1.0 - u)), 0.03 + H * pow(u, 1.25) + rise * (0.25 + 0.75 * u), sg * W * fat * (0.16 + 0.84 * pow(u, 0.62)))
	for sg: float in [-1.0, 1.0]:
		for r in rows:
			var u0 := float(r) / rows; var u1 := (r + 1.0) / rows; var col := GREYWOOD.lerp(Props.OAK, 0.35).darkened(m.r(0.02, 0.16)) if r < rows - 2 else (paint if r == rows - 2 else LIME.darkened(0.08))
			m.sheet(func(a: float, b: float) -> Vector3: return at.call(a, lerpf(u0, u1, b), sg) + V(0, 0, sg * (0.030 - 0.026 * b)), 16, 2, col, MB.WOOD, Vector2(L, H / rows), V(0, -0.25, sg))
			m.sheet(func(a: float, b: float) -> Vector3: return at.call(a, lerpf(u0, u1, b), sg) - V(0, 0, sg * 0.035), 16, 1, Props.OLD.darkened(0.15), MB.WOOD, Vector2(L, H / rows), V(0, 0.4, -sg))
		var rim := []; for k in 15: rim.append(at.call(k / 14.0, 1.0, sg))
		m.tube(rim, range(15).map(func(_k): return Vector2(0.040, 0.030)), Props.DARKW, MB.WOOD, 6)
		for k in 5 if thwarts else 0:
			var q := range(5).map(func(j): return at.call(0.18 + 0.15 * k, j / 4.0, sg) - V(0, 0, sg * 0.045))
			m.tube(q, [0.022, 0.022, 0.022, 0.022, 0.022], Props.OLD.darkened(0.3), MB.WOOD, 5)
	var keel := []; for k in 9: keel.append(at.call(k / 8.0, 0.0, 0.0) - V(0, 0.03, 0))
	keel.append(at.call(1.0, 1.0, 0.0) + V(0.05, 0.14, 0)); m.tube(keel, range(10).map(func(_k): return Vector2(0.045, 0.05)), Props.DARKW, MB.WOOD, 6); m.tube([at.call(0.0, 0.0, 0.0), at.call(0.0, 1.0, 0.0) + V(-0.03, 0.08, 0)], [0.05, 0.045], Props.DARKW, MB.WOOD, 6)
	m.sheet(func(a: float, b: float) -> Vector3: return at.call(lerpf(0.10, 0.88, a), 0.20, lerpf(-1.0, 1.0, b)) , 10, 2, Props.OLD.darkened(0.25), MB.WOOD, Vector2(L, W), Vector3.UP)
	if thwarts: for t: float in [0.27, 0.50, 0.72]: var a: Vector3 = at.call(t, 0.72, -1.0); var b: Vector3 = at.call(t, 0.72, 1.0); m.board(a, b, 0.20, 0.035, GREYWOOD)

static func _oar(m: MB, a: Vector3, b: Vector3) -> void: var d := (b - a).normalized(); m.tube([a, a.lerp(b, 0.5), b], [0.022, 0.026, 0.020], GREYWOOD, MB.WOOD, 6); m.board(b - d * 0.05, b + d * 0.52, 0.14, 0.022, GREYWOOD.lightened(0.05), V(0, 0, 1) if absf(d.y) > 0.8 else Vector3.UP)
static func _oars_in(m: MB) -> void: _oar(m, V(-1.0, 0.42, 0.12), V(0.75, 0.50, 0.24)); _oar(m, V(-0.9, 0.42, -0.16), V(0.80, 0.50, -0.22)); _coil(m, V(-0.05, 0.16, 0.02), 0.17); _float(m, V(0.55, 0.22, 0.05), 0.09, SAIL)

static func _smack(m: MB, ashore: bool) -> void:      # a fishing boat for five, along x
	var base := m.at; m.at = base * T(V(0, 0.10 if ashore else -0.18, 0), V(0.13 if ashore else 0.0, 0, 0.02)); hull(m, 5.6, 0.98, 0.92, SEA, true, 8)
	m.sheet(func(a: float, b: float) -> Vector3: return V(lerpf(1.25, 2.35, a), 0.93 + 0.22 * a * a, lerpf(-0.62, 0.62, b) * (1.0 - 0.62 * a)), 4, 4, GREYWOOD, MB.WOOD, Vector2(1.1, 1.2), Vector3.UP)      # the little deck in the bow
	var top := V(0.55, 5.3, 0); m.tube([V(0.55, 0.12, 0), V(0.55, 2.6, 0), top], [0.095, 0.080, 0.045], Props.OAK, MB.WOOD, 9)
	var y0 := V(-2.35, 1.75, 0); var y1 := V(0.45, 2.05, 0); m.tube([y0, y1], [0.05, 0.06], Props.OAK, MB.WOOD, 7)      # the boom, and the sail furled along it
	var roll := []; var rr := []; for k in 15: var t := k / 14.0; roll.append(y0.lerp(y1, t) + V(0, 0.13 + 0.02 * sin(k * 2.1), 0.03 * sin(k * 1.7))); rr.append(Vector2(0.10 + 0.05 * sin(t * PI) + 0.018 * sin(k * 2.6), 0.13 + 0.05 * sin(t * PI)))
	m.tube(roll, rr, SAIL, MB.CLOTH, 10, 0.05)
	for k in 6: var q := y0.lerp(y1, (k + 0.6) / 6.4) + V(0, 0.08, 0); m.tube([q + V(-0.015, 0, 0), q + V(0.015, 0, 0)], [Vector2(0.205, 0.175), Vector2(0.205, 0.175)], Props.ROPE, MB.STRAW, 10)
	m.sheet(func(a: float, b: float) -> Vector3: return V(lerpf(0.42, -0.75 * (1.0 - b) + 0.40 * b, a), lerpf(2.25, 4.55, b), 0.10 * sin(a * 5.0 + b * 4.0) + 0.05), 6, 10, func(_a: float, b: float) -> Color: return SAIL.lerp(SAIL.darkened(0.3), 0.5 + 0.5 * sin(b * 24.0)), MB.CLOTH, Vector2(1.1, 2.3), V(0, 0, 1))      # its last fold, still hauled half way
	for q in [[V(2.72, 1.55, 0), top], [V(-2.6, 1.15, 0), top], [V(0.35, 1.0, 0.95), top - V(0, 0.4, 0)], [V(0.35, 1.0, -0.95), top - V(0, 0.4, 0)], [y0, top - V(0, 0.1, 0)]]: m.tube([q[0], (q[0] as Vector3).lerp(q[1], 0.5) - V(0, 0.04, 0), q[1]], [0.014, 0.014, 0.014], Props.ROPE.darkened(0.3), MB.STRAW, 4, 0.0, Vector3.ZERO, false)
	for sg: float in [-1.0, 1.0]: m.ball(V(2.02, 0.98, sg * 0.50), V(0.085, 0.085, 0.030), LIME, MB.WOOD, 10, 6, Basis(Vector3.UP, -sg * 0.62)); m.ball(V(2.03, 0.98, sg * 0.522), V(0.042, 0.042, 0.022), TARRED, MB.WOOD, 8, 5, Basis(Vector3.UP, -sg * 0.62))      # eyes, so that she finds her way home
	_pot(m, T(V(-1.5, 0.42, 0.1), V(0, 0.4, 0))); _coil(m, V(-0.7, 0.36, -0.2), 0.24)
	if not ashore: m.tube([V(-2.2, 1.0, 0), V(-2.2, 1.5, 0)], [0.03, 0.03], Props.DARKW, MB.WOOD, 6); m.box(T(V(-2.2, 1.38, 0)), V(0.17, 0.22, 0.17), Props.glow(Color("ffb14e"), 0.8), MB.SKIN); m.box(T(V(-2.2, 1.52, 0)), V(0.24, 0.05, 0.24), Props.IRON, MB.METAL)
	m.at = base
	if ashore:      # held upright by props, rollers under the keel
		for q in [[-1.3, 1.0], [1.1, 1.0], [-0.2, -1.0]]: m.tube([V(q[0], -0.1, q[1] * 1.45), V(q[0], 0.86, q[1] * 0.92)], [0.06, 0.055], Props.OLD, MB.WOOD, 6, 0.05)
		for x in [-1.9, 0.0, 1.9]: m.tube([V(x, 0.06, -0.8), V(x + 0.05, 0.06, 0.8)], [0.10, 0.10], Props.DARKW, MB.WOOD, 8, 0.06)

static func _upturned(m: MB) -> void:      # turned over on two trestles, its bottom freshly tarred
	for x: float in [-0.85, 0.85]:
		m.board(V(x, 0.42, -0.62), V(x, 0.42, 0.62), 0.12, 0.10, Props.OLD)
		for sg: float in [-1.0, 1.0]: for k: float in [-0.14, 0.14]: m.tube([V(x + k * 1.6, -0.05, sg * 0.56), V(x, 0.42, sg * 0.46)], [0.045, 0.04], Props.OLD, MB.WOOD, 6)
	m.at = T(V(0, 1.02, 0), V(PI, 0, 0)); hull(m, 3.0, 0.66, 0.50, Color("a8593c"), true); m.at = Transform3D.IDENTITY; Props.barrel(m, V(1.75, 0, 0.55), 0.55, TARRED); m.tube([V(1.75, 0.35, 0.55), V(1.88, 0.95, 0.62)], [0.02, 0.018], Props.OAK, MB.WOOD, 5)

# ---------------------------------------------------------------- nets, floats, ropes
static func _float(m: MB, p: Vector3, s: float, col := CORK) -> void: m.ball(p, V(s, s * 0.86, s), col, MB.WOOD, 9, 6); m.tube([p + V(0, s * 0.7, 0), p + V(0, s * 1.15, 0)], [s * 0.2, s * 0.16], Props.ROPE, MB.STRAW, 5)
static func _coil(m: MB, p: Vector3, r: float) -> void:
	var q := []; var rr := []
	for k in 40: var a := k * TAU / 11.0; var w := r * (1.0 - 0.10 * (k / 11)) ; q.append(p + V(cos(a) * w, 0.02 + 0.030 * (k / 11.0), sin(a) * w)); rr.append(0.022)
	m.tube(q, rr, Props.ROPE, MB.STRAW, 5)
## A net between four corners: threads both ways, sagging. f(u, v) gives the place.
static func net(m: MB, f: Callable, nu: int, nv: int, col := NET, thick := 0.0085, slant := true) -> void:
	for sg in [1, -1]:
		for k in range(-nv, nu + 1) if slant else range(0, nu + 1):
			var q := []; var rr := []
			for j in nv + 1:
				var u := float(k + j) / nu if sg > 0 else float(k + nv - j) / nu
				if u < -0.001 or u > 1.001:
					if q.size() > 1: m.tube(q, rr, col, MB.STRAW, 3, 0.0, Vector3.ZERO, false)
					q = []; rr = []; continue
				q.append(f.call(clampf(u, 0, 1), float(j) / nv)); rr.append(thick)
			if q.size() > 1: m.tube(q, rr, col, MB.STRAW, 3, 0.0, Vector3.ZERO, false)

static func _net_rack(m: MB) -> void:
	var W := 1.6
	for x: float in [-W, 0.0, W]:
		for sg: float in [-1.0, 1.0]: m.tube([V(x + m.r(-0.03, 0.03), -0.2, sg * 0.42), V(x, 1.98, -sg * 0.05)], [0.055, 0.042], GREYWOOD.darkened(m.r(0, 0.25)), MB.WOOD, 7, 0.05)
		m.tube([V(x - 0.05, 1.86, 0), V(x + 0.05, 1.86, 0)], [0.085, 0.085], Props.ROPE, MB.STRAW, 7, 0.08)
	m.tube([V(-W - 0.25, 1.90, 0), V(0, 1.88, 0), V(W + 0.25, 1.91, 0)], [0.05, 0.055, 0.045], GREYWOOD, MB.WOOD, 7, 0.04)
	var hang := func(u: float, v: float) -> Vector3: return V(lerpf(-W, W, u), 1.92 - v * (1.34 + 0.20 * sin(u * 9.0) - 0.16 * cos(u * TAU)), 0.07 + 0.14 * sin(v * PI) + 0.10 * sin(u * 14.0) * v + 0.22 * v)
	net(m, hang, 26, 12)
	var edge := []; var er := []; for k in 25: edge.append(hang.call(k / 24.0, 1.0)); er.append(0.020)
	m.tube(edge, er, Props.ROPE, MB.STRAW, 5)
	for k in 9: m.ball(hang.call((k + 0.5) / 9.0, 1.0), V(0.055, 0.075, 0.055), CORK if k % 3 else SAIL, MB.WOOD, 8, 5)
	var back := func(u: float, v: float) -> Vector3: return V(lerpf(-W * 0.9, W * 0.35, u), 1.92 - v * (0.85 + 0.12 * sin(u * 8.0)), -0.07 - 0.20 * v - 0.05 * sin(u * 15.0) * v)
	net(m, back, 16, 8, NET.lerp(SEA, 0.45)); _float(m, V(W + 0.1, 1.45, 0.1), 0.12, Color("5f8f86")); _float(m, V(W + 0.16, 1.25, -0.02), 0.10, SAIL)

static func _heap(m: MB) -> void:
	for k in 5: var q := []; var rr := []; for j in 13: var a := j * TAU / 12.0; var w := 0.46 - 0.075 * k; q.append(V(cos(a) * w * (1 + 0.15 * sin(a * 3 + k)), 0.05 + 0.095 * k + 0.02 * sin(a * 5 + k), sin(a) * w * 0.85)); rr.append(0.085 - 0.006 * k); if j == 12: m.tube(q, rr, NET.darkened(m.r(0.0, 0.25)), MB.STRAW, 7, 0.22)
	net(m, func(u: float, v: float) -> Vector3: return V(cos(u * TAU) * (0.12 + 0.48 * v), 0.57 - 0.50 * v * v + 0.02 * sin(u * TAU * 7), sin(u * TAU) * (0.12 + 0.48 * v) * 0.88), 22, 7, NET.lightened(0.12), 0.010)
	for k in 6: var a := k * 1.1; _float(m, V(cos(a) * 0.50, 0.12 + 0.05 * (k % 3), sin(a) * 0.44), 0.065, CORK if k % 2 else SAIL)

static func _pot(m: MB, t: Transform3D) -> void:      # a lobster pot: half a barrel of withies on a board
	var was := m.at; m.at = was * t; m.box(T(V(0, 0.025, 0)), V(0.62, 0.04, 0.42), GREYWOOD.darkened(0.2))
	for x: float in [-0.29, 0.0, 0.29]: m.tube(range(8).map(func(k): return V(x, 0.04 + sin(PI * k / 7.0) * 0.36, cos(PI * k / 7.0) * 0.20)), [0.018, 0.018, 0.018, 0.018, 0.018, 0.018, 0.018, 0.018], Props.OAK, MB.WOOD, 5)
	for k in 7: var a := PI * (k + 0.5) / 7.0; m.tube([V(-0.31, 0.04 + sin(a) * 0.36, cos(a) * 0.20), V(0.31, 0.04 + sin(a) * 0.36, cos(a) * 0.20)], [0.012, 0.012], Props.OLD, MB.WOOD, 4)
	net(m, func(u: float, v: float) -> Vector3: return V(lerpf(-0.29, 0.29, u), 0.04 + sin(PI * v) * 0.345, cos(PI * v) * 0.19), 8, 8, NET, 0.006); m.at = was

# ---------------------------------------------------------------- fish
static func fish(m: MB, t: Transform3D, L: float, col := FISH) -> void:      # its head up, its tail down; split and flat when it dries
	var was := m.at; m.at = was * t; m.tube([V(0, 0, 0), V(0, -L * 0.10, 0), V(0, -L * 0.34, 0), V(0, -L * 0.62, 0), V(0, -L * 0.82, 0)], [Vector2(0.012, 0.010), Vector2(L * 0.105, L * 0.055), Vector2(L * 0.150, L * 0.065), Vector2(L * 0.085, L * 0.040), Vector2(L * 0.028, L * 0.018)], [col.darkened(0.2), col.darkened(0.1), col, col.lightened(0.12), col], MB.SKIN, 8)
	m.face([V(0, -L * 0.78, 0), V(L * 0.13, -L, 0), V(0, -L * 0.92, 0), V(-L * 0.13, -L, 0)], V(0, 0, 1), col.darkened(0.15), MB.SKIN); m.face([V(0, -L * 0.78, -0.004), V(-L * 0.13, -L, -0.004), V(0, -L * 0.92, -0.004), V(L * 0.13, -L, -0.004)], V(0, 0, -1), col.darkened(0.15), MB.SKIN)
	for sg: float in [-1.0, 1.0]: m.ball(V(0.0, -L * 0.085, sg * L * 0.048), V(L * 0.020, L * 0.020, L * 0.012), Color("1c1c1a"), MB.SKIN, 6, 4)
	m.at = was

static func _fish_rack(m: MB) -> void:
	for x: float in [-1.2, 1.2]:
		for sg: float in [-1.0, 1.0]: m.tube([V(x, -0.2, sg * 0.50), V(x, 1.72, sg * 0.40)], [0.055, 0.045], GREYWOOD.darkened(m.r(0, 0.2)), MB.WOOD, 7, 0.05)
		for y: float in [0.95, 1.62]: m.board(V(x, y, -0.52), V(x, y, 0.52), 0.07, 0.06, Props.OLD)
	for q in [[1.68, 0.40], [1.70, 0.0], [1.68, -0.40], [1.02, 0.30], [1.02, -0.25]]:
		m.tube([V(-1.35, q[0], q[1]), V(1.35, q[0] - 0.02, q[1])], [0.028, 0.026], Props.OLD, MB.WOOD, 6)
		var n := 9 if q[0] > 1.5 else 7
		for k in n:
			if m.rng.randf() < 0.10: continue
			var x := lerpf(-1.08, 1.08, k / (n - 1.0)) + m.r(-0.03, 0.03); var L := m.r(0.34, 0.50); m.tube([V(x, q[0] + 0.02, q[1]), V(x, q[0] - 0.05, q[1])], [0.007, 0.007], Props.ROPE, MB.STRAW, 4); fish(m, T(V(x, q[0] - 0.04, q[1]), V(m.r(-0.05, 0.05), m.r(-0.5, 0.5), m.r(-0.08, 0.08))), L, [FISH, Color("a8937a"), Color("8a9a8c"), Color("b59a78")][m.rng.randi() % 4])

static func _table(m: MB) -> void:
	for x: float in [-0.68, 0.68]: for z: float in [-0.28, 0.28]: m.tube([V(x * 1.05, -0.05, z * 1.1), V(x, 0.72, z)], [0.05, 0.045], Props.OLD, MB.WOOD, 6)
	for k in 4: m.board(V(-0.85, 0.75, -0.30 + 0.20 * k), V(0.85, 0.75, -0.30 + 0.20 * k), 0.19, 0.05, GREYWOOD)
	for k in 7: fish(m, T(V(-0.70 + 0.155 * k, 0.81, m.r(-0.20, -0.12)), V(PI / 2, m.r(-0.15, 0.15), 0)) * T(Vector3.ZERO, V(0, PI / 2, 0)).affine_inverse(), m.r(0.34, 0.44), FISH.lerp(Color("c98a6a"), 0.8 if k in [2, 5] else 0.0))
	m.tube([V(0.58, 0.78, 0.02), V(0.58, 0.86, 0.02), V(0.58, 0.97, 0.02)], [0.16, 0.20, 0.23], CORK.darkened(0.2), MB.STRAW, 12, 0.04); for k in 5: m.ball(V(0.58 + m.r(-0.12, 0.12), 0.98, 0.02 + m.r(-0.1, 0.1)), V(0.055, 0.03, 0.045), Color("3b4252").lerp(LIME, 0.6 if k % 2 else 0.0), MB.STONE, 7, 4)
	m.box(T(V(-0.05, 0.79, 0.25), V(0, 0.5, 0)), V(0.24, 0.012, 0.035), Props.IRON.lightened(0.3), MB.METAL, 0.004); m.box(T(V(0.11, 0.80, 0.16), V(0, 0.5, 0)), V(0.12, 0.03, 0.035), Props.DARKW); _coil(m, V(-0.3, 0.0, 0.62), 0.2)

# ---------------------------------------------------------------- the house
static func _house(m: MB, i: int) -> void:      # its door to +z; low walls, a deep roof of thatch held down by ropes with stones
	var W := 3.6; var D := 2.6; var H := 1.62; var R := 1.72; var paint: Color = [SEA, Color("7c8f5e")][i]; var side: float = [1.0, -1.0][i]
	Props2.wall(m, V(-W / 2, 0, D / 2), V(W / 2, 0, D / 2), 0.62, 0.30, Color("a9a294"), 0.0, [[W / 2 - 0.35 * side, -1, 0.95, 3]]); Props2.wall(m, V(-W / 2, 0, -D / 2), V(W / 2, 0, -D / 2), 0.62, 0.30, Color("a9a294"))
	for x: float in [-W / 2, W / 2]: Props2.wall(m, V(x, 0, -D / 2), V(x, 0, D / 2), 0.62, 0.30, Color("a9a294"))
	m.box(T(V(0, 0.9, 0)), V(W - 0.35, 1.5, D - 0.35), TARRED.darkened(0.3))
	for z: float in [-D / 2, D / 2]:      # upright planks, silver from the salt
		var n := 17
		for k in n:
			var x := lerpf(-W / 2 + 0.1, W / 2 - 0.1, (k + 0.5) / n); if z > 0 and absf(x + 0.35 * side) < 0.46: continue
			var win := z > 0 and absf(x - 1.05 * side) < 0.36
			var c := GREYWOOD.lerp(LIME, m.r(0.0, 0.35)).darkened(m.r(0, 0.22))
			if win: m.box(T(V(x, H - 0.13, z)), V(0.205, 0.26, 0.06), c); m.box(T(V(x, 0.68, z)), V(0.205, 0.20, 0.06), c)
			else: m.box(T(V(x, 0.58 + (H - 0.58) / 2, z + m.r(-0.012, 0.012))), V(0.205, H - 0.56, 0.06), c)
		m.board(V(-W / 2 - 0.1, H, z), V(W / 2 + 0.1, H, z), 0.15, 0.15, Props.DARKW)
	for x: float in [-W / 2, W / 2]:
		for k in 13: var z := lerpf(-D / 2, D / 2, (k + 0.5) / 13.0); var top := H + R * (1.0 - absf(z) / (D / 2)) * 0.92; m.box(T(V(x, (0.58 + top) / 2, z)), V(0.06, top - 0.58, 0.195), GREYWOOD.lerp(LIME, m.r(0, 0.35)).darkened(m.r(0, 0.25)))
		for z: float in [-D / 2, D / 2]: m.board(V(x, 0.3, z), V(x, H + 0.05, z), 0.17, 0.17, Props.DARKW, V(0, 0, 1))
	# door and window
	var dx := -0.35 * side; m.box(T(V(dx, 0.76, D / 2 + 0.02)), V(0.80, 1.50, 0.06), paint); for k in 4: m.box(T(V(dx - 0.30 + 0.20 * k, 0.76, D / 2 + 0.055)), V(0.185, 1.46, 0.03), paint.lightened(m.r(0, 0.12)))
	for y: float in [0.35, 1.2]: m.box(T(V(dx, y, D / 2 + 0.08)), V(0.76, 0.10, 0.03), paint.darkened(0.25))
	for q in [[-0.47, 0.8, 0.12, 1.62], [0.47, 0.8, 0.12, 1.62]]: m.box(T(V(dx + q[0], q[1], D / 2 + 0.05)), V(q[2], q[3], 0.13), Props.DARKW)
	m.tube([V(dx + 0.26, 0.74, D / 2 + 0.08), V(dx + 0.26, 0.86, D / 2 + 0.12)], [0.018, 0.018], Props.IRON, MB.METAL, 5); m.box(T(V(dx, 0.03, D / 2 + 0.42)), V(1.05, 0.14, 0.50), Props.GREY, MB.STONE, 0.04)
	var wx := 1.05 * side; m.box(T(V(wx, 1.06, D / 2 + 0.01)), V(0.66, 0.58, 0.03), Props.glow(Color("ffb866"), 0.62), MB.SKIN)
	for q in [[0, 0.30, 0.76, 0.06], [0, -0.30, 0.80, 0.08], [0, 0, 0.66, 0.035]]: m.box(T(V(wx + q[0], 1.06 + q[1], D / 2 + 0.06)), V(q[2], q[3], 0.07), Props.DARKW)
	for x: float in [-0.35, 0.0, 0.35]: m.box(T(V(wx + x, 1.06, D / 2 + 0.055)), V(0.05 if x else 0.032, 0.62, 0.06), Props.DARKW)
	for sg: float in [-1.0, 1.0]: m.box(T(V(wx + sg * 0.52, 1.06, D / 2 + 0.08), V(0, sg * 0.25, 0)), V(0.28, 0.60, 0.035), paint)
	# the thatch: bundles in rows, thick at the eaves, with a rolled ridge
	for sg: float in [-1.0, 1.0]:
		var N := 13; var M := 38
		for r in N:
			for k in M:
				var t := r / (N - 0.6); var bow := 0.13 * sin(t * PI); var y := lerpf(H - 0.10, H + R, t) - bow; var z := sg * lerpf(D / 2 + 0.52, 0.05, t); var x := lerpf(-W / 2 - 0.44, W / 2 + 0.44, (k + 0.5 * (r % 2)) / (M - 0.5)) + m.r(-0.025, 0.025)
				var age := 0.5 + 0.28 * sin(x * 2.1 + r * 0.45 + i * 2.0) + 0.22 * sin(x * 5.3 - r * 1.1); var c := THATCH.lerp(GREYWOOD, clampf(0.25 + 0.45 * age + m.r(-0.08, 0.08), 0.0, 1.0)).darkened(m.r(0, 0.13) + (0.14 if r == 0 else 0.0)); var d := m.r(-0.05, 0.05)      # old and new straw lie in patches, not bundle by bundle
				m.tube([V(x, y + 0.24, z - sg * 0.19), V(x + d * 0.3, y + 0.07, z), V(x + d, y - 0.14 + m.r(-0.05, 0.02), z + sg * 0.13)], [Vector2(0.062, 0.05), Vector2(0.076, 0.062), Vector2(0.066, 0.028)], c, MB.STRAW, 5, 0.10, Vector3.RIGHT)
		m.sheet(func(a: float, b: float) -> Vector3: return V(lerpf(-W / 2 - 0.38, W / 2 + 0.38, a), lerpf(H - 0.12, H + R, b) - 0.13 * sin(b * PI) - 0.03, sg * lerpf(D / 2 + 0.46, 0.0, b)), 2, 6, TARRED, MB.STRAW, Vector2(W, R), V(0, -1, -sg))
	m.tube([V(-W / 2 - 0.5, H + R + 0.09, 0), V(0, H + R + 0.05, 0), V(W / 2 + 0.5, H + R + 0.10, 0)], [0.17, 0.18, 0.17], THATCH.darkened(0.18), MB.STRAW, 9, 0.12)
	for k in 5:      # ropes over it, a stone at each end
		var x := lerpf(-W / 2 - 0.1, W / 2 + 0.1, k / 4.0)
		for sg: float in [-1.0, 1.0]:
			var q := []; var rr := []
			for j in 7: var t := j / 6.0; q.append(V(x, lerpf(H + R + 0.27, H - 0.06, t) - 0.13 * sin(t * PI) + 0.12 * sin(t * PI * 0.8), sg * lerpf(0.02, D / 2 + 0.68, t))); rr.append(0.020)
			q.append(V(x, H - 0.42, sg * (D / 2 + 0.70))); rr.append(0.020); m.tube(q, rr, Props.ROPE, MB.STRAW, 5); m.stone(V(x, H - 0.50, sg * (D / 2 + 0.70)), V(0.095, 0.12, 0.095), Color("9a958a"), 7)
	# chimney of beach stones
	Props2.wall(m, V(-1.45 * side - 0.28, H + 0.2, -0.45), V(-1.45 * side + 0.28, H + 0.2, -0.45), 1.95, 0.50, Color("a9a294")); m.box(T(V(-1.45 * side, H + 2.18, -0.45)), V(0.72, 0.10, 0.62), Props.GREY, MB.STONE, 0.03)
	# what hangs at the wall: a net with corks, a string of fish, floats, an oar
	net(m, func(u: float, v: float) -> Vector3: return V(-side * lerpf(0.95, 1.72, u), 1.50 - v * (0.72 + 0.16 * sin(u * PI)) - 0.10 * sin(u * PI), D / 2 + 0.10 + 0.05 * sin(u * 11.0) * v + 0.04), 9, 8)
	for k in 4: _float(m, V(-side * (1.02 + 0.21 * k), 0.68 - 0.12 * sin((k + 0.5) / 4.0 * PI), D / 2 + 0.17), 0.055, CORK if k % 2 else SAIL)
	for k in 3: _float(m, V(side * (W / 2 - 0.06), 1.30 - 0.16 * k, D / 2 + 0.20), 0.085 + 0.012 * k, [SAIL, Color("d9b25c"), Color("5f8f86")][k])
	m.at = T(V(side * (W / 2 + 0.22), 0, D / 2 - 0.5), V(0.0, 0.4, side * 0.10)); _oar(m, V(0, 0, 0), V(0, 1.95, 0)); m.at = Transform3D.IDENTITY; Props.barrel(m, V(side * (W / 2 - 0.25), 0, D / 2 + 0.55), 0.72)

# ---------------------------------------------------------------- the bell, the light, the grave
static func _bell(m: MB) -> void:
	for sg: float in [-1.0, 1.0]:
		m.board(V(sg * 0.72, -0.15, 0), V(sg * 0.66, 2.45, 0), 0.20, 0.20, Props.OLD, V(0, 0, 1)); m.board(V(sg * 0.70, 0.05, 0.45), V(sg * 0.70, 0.95, 0.02), 0.11, 0.11, Props.OLD, V(1, 0, 0)); m.board(V(sg * 0.70, 0.05, -0.45), V(sg * 0.70, 0.95, -0.02), 0.11, 0.11, Props.OLD, V(1, 0, 0)); m.stone(V(sg * 0.74, 0.02, 0.0), V(0.34, 0.20, 0.36), Color("9a958a"), 9)
		m.board(V(sg * 0.62, 1.85, 0), V(sg * 0.22, 2.36, 0), 0.10, 0.10, Props.OLD, V(0, 0, 1))
	m.board(V(-0.95, 2.45, 0), V(0.95, 2.45, 0), 0.22, 0.20, Props.DARKW); Props2.roof(m, 1.7, 1.0, 2.62, 0.48, GREYWOOD.darkened(0.1))
	var BR := Color("9a7a3c"); m.tube([V(0, 2.36, 0), V(0, 2.22, 0)], [0.05, 0.05], Props.IRON, MB.METAL, 7)
	m.tube([V(0, 2.24, 0), V(0, 2.20, 0), V(0, 2.12, 0), V(0, 1.92, 0), V(0, 1.72, 0), V(0, 1.62, 0), V(0, 1.58, 0)], [0.05, 0.15, 0.20, 0.235, 0.285, 0.36, 0.35], BR, MB.METAL, 20); m.tube([V(0, 1.60, 0), V(0, 1.585, 0)], [0.31, 0.31], Color("17130c"), MB.METAL, 16)
	for y: float in [2.06, 1.76]: m.tube([V(0, y + 0.012, 0), V(0, y - 0.012, 0)], [0.225 if y > 2 else 0.29, 0.228 if y > 2 else 0.295], BR.lightened(0.2), MB.METAL, 20)
	m.ball(V(0, 1.54, 0), V(0.07, 0.08, 0.07), Props.IRON, MB.METAL, 9, 6); m.tube([V(0, 1.50, 0), V(0.02, 1.2, 0.02), V(0.0, 0.85, 0.0)], [0.018, 0.018, 0.022], Props.ROPE, MB.STRAW, 5); m.ball(V(0, 0.82, 0), V(0.045, 0.06, 0.045), Props.ROPE, MB.STRAW, 7, 5)
	m.tube([V(-0.5, 2.3, 0.16), V(-0.25, 2.14, 0.2), V(0.25, 2.14, 0.2), V(0.5, 2.3, 0.16)], [0.010, 0.010, 0.010, 0.010], Props.ROPE, MB.STRAW, 4)
	for k in 9: var x := -0.42 + 0.105 * k; m.tube([V(x, 2.17 + 0.4 * x * x, 0.2), V(x, 2.08 + 0.4 * x * x, 0.205), V(x, 2.02 + 0.4 * x * x, 0.2)], [0.012, 0.038, 0.010], [LIME, Color("d8a08a"), Color("e8dcc6")][k % 3], MB.STONE, 7)      # a garland of shells

static func _beacon(m: MB) -> void:      # the light of the pier: three legs, a platform, an iron basket of fire
	for k in 3: var a := k * TAU / 3 + 0.5; m.tube([V(cos(a) * 0.95, -0.3, sin(a) * 0.95), V(cos(a) * 0.30, 3.7, sin(a) * 0.30)], [0.11, 0.085], GREYWOOD.darkened(0.15), MB.WOOD, 8, 0.04)
	for y: float in [1.0, 2.2, 3.2]: for k in 3: var w := lerpf(0.95, 0.30, (y + 0.3) / 4.0); var a := k * TAU / 3 + 0.5; var b := a + TAU / 3; m.board(V(cos(a) * w, y, sin(a) * w), V(cos(b) * w, y + 0.12, sin(b) * w), 0.09, 0.07, Props.OLD)
	for k in 12: var y := 0.3 + 0.28 * k; var w := lerpf(0.95, 0.30, (y + 0.3) / 4.0) + 0.05; m.board(V(-0.19, y, w * 0.86), V(0.19, y, w * 0.86), 0.055, 0.045, Props.OAK)
	for sg: float in [-0.2, 0.2]: m.tube([V(sg, -0.1, 0.92), V(sg, 3.75, 0.30)], [0.035, 0.03], Props.OAK, MB.WOOD, 6)
	m.tube([V(0, 3.68, 0), V(0, 3.78, 0)], [0.55, 0.58], GREYWOOD, MB.WOOD, 12); m.tube([V(0, 3.78, 0), V(0, 3.95, 0)], [0.10, 0.12], Props.IRON, MB.METAL, 8)
	for k in 9: var a := k * TAU / 9; m.tube([V(cos(a) * 0.12, 3.95, sin(a) * 0.12), V(cos(a) * 0.30, 4.12, sin(a) * 0.30), V(cos(a) * 0.36, 4.42, sin(a) * 0.36), V(cos(a) * 0.42, 4.50, sin(a) * 0.42)], [0.018, 0.018, 0.016, 0.008], Props.IRON, MB.METAL, 5)
	for y: float in [4.14, 4.38]: var q := []; for k in 15: q.append(V(cos(k * TAU / 14) * (0.31 if y < 4.2 else 0.36), y, sin(k * TAU / 14) * (0.31 if y < 4.2 else 0.36))); if k == 14: m.tube(q, range(15).map(func(_j): return 0.016), Props.IRON, MB.METAL, 5)
	for k in 8: var a := k * 2.4; m.tube([V(cos(a) * 0.20, 4.10, sin(a) * 0.20), V(-cos(a) * 0.12, 4.30, -sin(a) * 0.12)], [0.05, 0.045], Color("2a211b"), MB.BARK, 6, 0.1)
	for k in 9: var a := k * 2.1; var h := m.r(0.28, 0.62); var w := 0.17 * (k % 3) / 2.0; m.tube([V(cos(a) * w, 4.18, sin(a) * w), V(cos(a) * w * 1.1, 4.18 + h * 0.4, sin(a) * w * 1.1), V(cos(a) * w * 0.4, 4.18 + h, sin(a) * w * 0.4)], [0.05, 0.075, 0.004], Props.glow(Color("ff8a2c").lerp(Color("ffd070"), m.r(0, 1)), 0.95), MB.SKIN, 7)

static func _grave(m: MB) -> void:      # head to -z. An open pit, the sand beside it, a stone with no name
	m.box(T(V(0, 0.012, 0.25)), V(0.86, 0.03, 1.95), Color("15110e"), MB.STONE, 0.01)
	for k in 26: var a := k * TAU / 26; var p := V(cos(a) * 0.56, 0.03, 0.25 + sin(a) * 1.10); m.stone(p, V(m.r(0.12, 0.20), m.r(0.05, 0.10), m.r(0.12, 0.20)), Color("b59f78").darkened(m.r(0, 0.2)), 8)
	for k in 12: m.stone(V(1.02 + m.r(-0.22, 0.22), m.r(0.02, 0.22), 0.25 + m.r(-0.85, 0.85)), V(m.r(0.22, 0.40), m.r(0.14, 0.24), m.r(0.22, 0.42)), Color("c2ab82").darkened(m.r(0, 0.15)), 7)
	var g := Color("a4a198"); m.box(T(V(0, 0.42, -1.10), V(-0.05, 0.02, 0.03)), V(0.72, 0.92, 0.15), g, MB.STONE, 0.05); m.tube([V(0, 0.87, -1.06), V(0, 0.87, -1.20)], [Vector2(0.36, 0.25), Vector2(0.36, 0.25)], g, MB.STONE, 18, 0.01, V(1, 0, 0)); m.box(T(V(0, 0.52, -1.015), V(-0.05, 0.02, 0.03)), V(0.50, 0.46, 0.012), g.lightened(0.14), MB.STONE, 0.01)
	m.tube([V(1.22, 0.10, 0.62), V(1.05, 1.28, 0.42)], [0.022, 0.020], Props.OAK, MB.WOOD, 6); m.tube([V(0.95, 1.29, 0.44), V(1.15, 1.27, 0.40)], [0.022, 0.022], Props.OAK, MB.WOOD, 6)      # the spade is still there
	for k in 7: var a := k * 0.9; m.ball(V(0.34 * cos(a) , 0.07, -0.93 + 0.08 * sin(a * 2.0)), V(0.05, 0.022, 0.04), [LIME, Color("d8a08a"), Color("e8dcc6")][k % 3], MB.STONE, 7, 4)
	m.sheet(func(a: float, b: float) -> Vector3: return V(-0.95 + 0.42 * a + 0.03 * sin(b * 9), 0.10 + 0.045 * sin(a * 7 + b * 3) + 0.05 * (1 - absf(a * 2 - 1)), 0.1 + 0.75 * b), 6, 8, LIME, MB.CLOTH, Vector2(0.5, 0.8), Vector3.UP)      # and the shroud, folded

static func _drift(m: MB) -> void:
	var c := Color("b3aa98"); m.tube([V(-1.05, 0.10, 0.05), V(-0.4, 0.17, -0.04), V(0.3, 0.13, 0.04), V(0.95, 0.22, -0.06), V(1.25, 0.36, -0.12)], [0.13, 0.15, 0.13, 0.08, 0.03], c, MB.BARK, 9, 0.10); m.tube([V(-0.35, 0.18, -0.02), V(-0.15, 0.48, 0.16), V(0.02, 0.66, 0.20), V(0.05, 0.86, 0.14)], [0.07, 0.055, 0.035, 0.010], c.lightened(0.06), MB.BARK, 7, 0.10); m.tube([V(0.42, 0.15, 0.02), V(0.60, 0.40, -0.18), V(0.86, 0.52, -0.30)], [0.05, 0.035, 0.008], c, MB.BARK, 6, 0.10)
	for k in 6: var a := k * 1.05; m.tube([V(-1.0, 0.12, 0.05), V(-1.22 - 0.05 * (k % 2), 0.14 + 0.16 * sin(a), 0.05 + 0.20 * cos(a))], [0.055, 0.010], c.darkened(0.1), MB.BARK, 5, 0.10)

static func _shells(m: MB) -> void:
	for k in 9: var p := V(m.r(-0.6, 0.6), 0.015, m.r(-0.45, 0.45)); m.ball(p, V(m.r(0.03, 0.06), 0.018, m.r(0.03, 0.05)), [LIME, Color("d8a08a"), Color("c9b7a4"), Color("8d97a0")][k % 4], MB.STONE, 7, 4, Basis(Vector3.UP, m.r(0, 3)))
	var o := V(0.12, 0.02, 0.1); for k in 5: var a := k * TAU / 5; m.tube([o, o + V(cos(a), 0.05, sin(a)) * 0.08, o + V(cos(a), 0.0, sin(a)) * 0.15], [0.035, 0.026, 0.008], Color("c4603a"), MB.SKIN, 6)
	for k in 5: var q := []; var x := m.r(-0.7, 0.7); var z := m.r(-0.5, 0.5); for j in 5: q.append(V(x + 0.11 * j, 0.012, z + 0.05 * sin(j * 1.9 + k))); if j == 4: m.tube(q, [0.018, 0.022, 0.022, 0.018, 0.006], Color("4c5a34"), MB.SKIN, 4)

static func _anchor(m: MB) -> void:
	var c := Props.IRON.darkened(0.1).lerp(Color("7a4a30"), 0.35); m.at = T(V(0, 0.12, 0), V(-0.42, 0.3, 0.16)); m.tube([V(0, 0.05, 0), V(0, 1.18, 0)], [0.055, 0.045], c, MB.METAL, 8); m.tube([V(-0.42, 0.98, 0), V(0.42, 0.98, 0)], [0.05, 0.05], Props.OLD, MB.WOOD, 7)
	m.tube([V(-0.46, 0.40, 0), V(-0.34, 0.14, 0), V(0, 0.02, 0), V(0.34, 0.14, 0), V(0.46, 0.40, 0)], [0.02, 0.05, 0.065, 0.05, 0.02], c, MB.METAL, 8)
	for sg: float in [-1.0, 1.0]: m.box(T(V(sg * 0.40, 0.36, 0), V(0, 0, -sg * 0.5)), V(0.16, 0.20, 0.03), c, MB.METAL)
	var q := []; for k in 13: q.append(V(cos(k * TAU / 12) * 0.10, 1.28 + sin(k * TAU / 12) * 0.10, 0)); if k == 12: m.tube(q, range(13).map(func(_j): return 0.022), c, MB.METAL, 6)
	m.at = Transform3D.IDENTITY; _coil(m, V(0.36, 0.0, 0.32), 0.22)
