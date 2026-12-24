extends RefCounted
## Things that only the ninth land has (the sleeping mountain of fire, where the ash dragon broods). world.gd finds them by their names: c09_NAME lives here.

# as in shore.gd: kind -> material, what stops feet (size.y = 0: round), its offset, lights, 0: stands on the ground / 1: floats
const KINDS := {
	"c09_nest": ["low", Vector2(1.36, 0), Vector2.ZERO, [[Vector3(0, 0.75, 0.1), Color("ff8a3c"), 1.7, 4.2, false]], 0],
	"c09_chain": ["clean", Vector2(1.25, 0.95), Vector2(-0.05, 0), [[Vector3(0.95, 0.55, 0.45), Color("ff6a24"), 0.9, 2.8, false]], 0],
	"c09_crown": ["clean", Vector2(1.02, 0), Vector2.ZERO, [[Vector3(0.35, 1.0, 1.05), Color("ff7a2c"), 1.6, 4.6, false]], 0]}
const BASALT := Color("3f3d42"); const CHAR := Color("2f2824"); const BONE := Color("bfb193"); const EGG := Color("4b3a3a"); const FIRE := Color("ff6a1e"); const HOT := Color("ffb14a"); const IRON := Color("4b484a"); const RUST := Color("6e4230"); const GOLD := Color("b98a3a"); const STONE := Color("6f6a68")
static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

static func make(kind: String, i: int) -> Array:
	var m := MB.new(960 + i * 29 + kind.length())
	match kind:
		"c09_nest": _nest(m, i)
		"c09_chain": _chain(m, i)
		"c09_crown": _crown(m, i)
	return [m]

static func _stones(m: MB, R: float, n: int) -> void:
	for i in n: var a := i * 2.4 + 0.3; m.stone(V(cos(a) * R, 0.02, sin(a) * R) * m.r(0.88, 1.14), V(0.16, 0.12, 0.14) * m.r(0.6, 1.5), BASALT, 8)

## A hollow body with a hole in it: f(d, k) gives its skin in the direction d (k: 1 outside, less within), gone(d) says where it has broken away. The broken edge has its thickness.
static func _husk(m: MB, rows: int, sides: int, f: Callable, gone: Callable, col: Callable, inside: Callable, thick: float, stuff := MB.STONE) -> void:
	var way := func(i: float, j: float) -> Vector3: var a := PI * i / rows; var b := TAU * j / sides; return V(sin(a) * sin(b), -cos(a), sin(a) * cos(b))
	var kept := []; var edges := {}      # triangles of [i, j]; an edge that only one of them has is where it broke
	for i in rows:
		for j in sides:
			for q in ([[[i, j], [i, j + 1], [i + 1, j]], [[i, j + 1], [i + 1, j + 1], [i + 1, j]]] if (i + j) % 2 else [[[i, j], [i, j + 1], [i + 1, j + 1]], [[i, j], [i + 1, j + 1], [i + 1, j]]]):
				if gone.call(way.call((q[0][0] + q[1][0] + q[2][0]) / 3.0, (q[0][1] + q[1][1] + q[2][1]) / 3.0)): continue
				kept.append(q)
				for e in 3: var u: Array = q[e]; var w: Array = q[(e + 1) % 3]; var x := Vector2i(u[0], u[1] % sides); var y := Vector2i(w[0], w[1] % sides); var key := [x, y] if x < y else [y, x]; edges[key] = [edges.get(key, [0])[0] + 1, u, w, q]
	for k: float in [1.0, thick]:
		var k0 := m.v.size(); var mid := V(0, 0, 0); for d in [V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1), V(0, 0, -1)]: mid += f.call(d, k) / 4.0
		for i in rows + 1:
			for j in sides + 1:
				var p: Vector3 = f.call(way.call(i, j), k); var n: Vector3 = ((f.call(way.call(i, j + 0.5), k) as Vector3) - f.call(way.call(i, j - 0.5), k)).cross((f.call(way.call(minf(i + 0.5, rows), j), k) as Vector3) - f.call(way.call(maxf(i - 0.5, 0), j), k)); n = n.normalized() if n.length_squared() > 1e-14 else (p - mid).normalized(); if n.dot(p - mid) < 0: n = -n
				m.point(p, n if k == 1.0 else -n, (col if k == 1.0 else inside).call(way.call(i, j)), Vector2(p.x + p.z, p.y), stuff)
		for q in kept: m.tri(k0 + q[0][0] * (sides + 1) + q[0][1], k0 + q[1][0] * (sides + 1) + q[1][1], k0 + q[2][0] * (sides + 1) + q[2][1])
	for key in edges:
		var e: Array = edges[key]; if e[0] > 1 or (e[1][0] == e[2][0] and e[1][0] in [0, rows]): continue
		var a: Vector3 = way.call(e[1][0], e[1][1]); var b: Vector3 = way.call(e[2][0], e[2][1]); var p: Vector3 = f.call(a, 1.0); var g: Vector3 = f.call(b, 1.0); var c := V(0, 0, 0); for q in e[3]: c += f.call(way.call(q[0], q[1]), 1.0) / 3.0
		m.face([p, g, f.call(b, thick), f.call(a, thick)], (p + g) * 0.5 - c, Relics.dim(col.call(a), 1.35), stuff)

## Where a dragon's scale lies: 0 at its edge, 1 on its middle. The rows are set off against each other.
static func _scale(d: Vector3, rows: float, round_: float) -> float:
	var y := acos(clampf(-d.y, -1, 1)) / PI * rows; var r := floorf(y); var x := (atan2(d.x, d.z) / TAU + 0.5) * round_ + (0.5 if int(r) % 2 else 0.0); var fx := absf(x - floorf(x) - 0.5) * 2.0; var fy := y - r; return clampf(1.0 - fx * fx * 0.9 - 0.55 * fy * fy, 0.0, 1.0)

static func _egg(m: MB, q: Transform3D, k: float, warm: float, broken: bool) -> void:
	var o := V(m.r(0, 60), m.r(0, 60), 0); var tint := EGG.lerp([Color("5c3a2a"), Color("39404a"), Color("4c4a3a")][m.rng.randi() % 3], 0.6)
	var f := func(d: Vector3, t: float) -> Vector3: var s := _scale(d, 11.0, 13.0) if t == 1.0 else 0.0; var r := t * (1.0 + 0.050 * s); return q * (V(d.x * 0.265 * (1.0 - 0.20 * d.y), 0.36 + d.y * 0.37, d.z * 0.265 * (1.0 - 0.20 * d.y)) * V(r, 1, r) * k + V(0, 0.37 * d.y * (t - 1.0) * k, 0))
	var crack := func(d: Vector3) -> float: return smoothstep(0.075, 0.0, absf(Relics.nz(d * 1.9 + o))) * smoothstep(-0.1, 0.35, Relics.nz(d * 1.2 - o) + 0.25) * warm
	var col := func(d: Vector3) -> Color: var s := _scale(d, 11.0, 13.0); var g: float = crack.call(d); return Props.glow(Relics.dim(tint.lerp(Color("a08468"), 0.30 * smoothstep(0.5, 1.0, s) * (0.5 + 0.5 * d.y)), 0.50 + 0.72 * s).lerp(FIRE.lerp(HOT, g * 0.5), g), 0.85 * g)
	if broken: _husk(m, 24, 34, f, func(d: Vector3) -> bool: return d.y + 0.34 * absf(sin(atan2(d.x, d.z) * 3.5 + o.x)) + 0.12 * Relics.nz(d * 5.0 + o) > 0.28, col, func(d: Vector3) -> Color: return Color("b59a80").lerp(Color("6a4436"), 0.5 - 0.5 * d.y), 0.90, MB.SKIN)
	else: Relics.skin(m, 30, 40, func(i: int, j: int) -> Vector3: var a := PI * i / 30.0; var b := TAU * j / 40.0; return f.call(V(sin(a) * sin(b), -cos(a), sin(a) * cos(b)), 1.0), func(i: int, j: int) -> Color: var a := PI * i / 30.0; var b := TAU * j / 40.0; return col.call(V(sin(a) * sin(b), -cos(a), sin(a) * cos(b))), MB.SKIN)

## A nest: burnt trunks and ribs woven in a ring, ash and embers within, and the eggs that the mountain keeps warm.
static func _nest(m: MB, s: int) -> void:
	m.sheet(func(u: float, v: float) -> Vector3: var a := u * TAU; var r := 1.12 * v; return V(cos(a) * r, 0.16 + 0.22 * v * v + 0.03 * Relics.nz(V(cos(a) * r * 3, 0, sin(a) * r * 3)), sin(a) * r), 40, 9, func(u: float, v: float) -> Color: var a := u * TAU; var n := Relics.nz(V(cos(a) * v * 4.0, 2.0 + s, sin(a) * v * 4.0)); var g := smoothstep(0.12, 0.0, absf(n)) * (1.0 - 0.7 * v); return Props.glow(Color("4a4340").lerp(Color("7d736d"), 0.5 + 0.5 * n).lerp(FIRE, g), 0.8 * g), MB.STONE, Vector2(3, 1))
	for row in 3:      # the ring: each branch leans along it, over the one before
		var n: int = [15, 13, 11][row]; var R: float = [1.22, 1.14, 1.05][row]; var y: float = [0.10, 0.27, 0.42][row]
		for i in n:
			var a := TAU * (i + 0.4 * row) / n + m.r(-0.08, 0.08); var da := 0.38 + m.r(-0.05, 0.12); var pts := []; for e in 4: var t := e / 3.0; var b := a + da * (t - 0.5) * 1.7; var r := R + (0.10 * (t - 0.5) if i % 2 else -0.10 * (t - 0.5)) + m.r(-0.02, 0.02); pts.append(V(cos(b) * r, y + 0.13 * (t - 0.4) + m.r(-0.02, 0.03), sin(b) * r))
			if (i + row) % 5 == 2: Relics.bone(m, pts[0], pts[3], 0.050, BONE)
			else:
				var w := m.r(0.052, 0.085) * (1.0 - 0.12 * row); var c := m.shade(CHAR.lerp(Color("4d4038"), m.r(0, 0.6)), 0.12); m.tube(pts, [w * 0.85, w, w * 0.88, w * 0.45], c, MB.BARK, 8, 0.12)
				if i % 3 == 0: var p: Vector3 = pts[2]; var out := V(p.x, 0, p.z).normalized(); m.tube([p, p + out * 0.14 + V(0, 0.12, 0), p + out * 0.20 + V(0, 0.30, 0)], [w * 0.5, w * 0.36, 0.006], c, MB.BARK, 6, 0.1)
	for i in 9: var a := TAU * i / 9.0 + 0.2; var d := V(cos(a), 0, sin(a)); var tall: float = [0.95, 0.6, 1.1, 0.7, 0.85, 1.2, 0.65, 0.9, 0.75][(i + s * 2) % 9] * (0.62 if d.z > 0.35 else 1.0); Relics.rib(m, [d * 1.22 - V(0, 0.1, 0), d * 1.42 + V(0, tall * 0.35, 0), d * 1.36 + V(0, tall * 0.75, 0), d * 1.08 + V(0, tall, 0)], 0.066, Relics.dim(BONE, m.r(0.75, 1.0)), i % 4 == 3)      # ribs of what she ate stand round it like a fence
	var spots := [[V(-0.36, 0.17, 0.20), 1.00, V(0.10, 0.4, 0.20)], [V(0.34, 0.16, 0.26), 0.92, V(0.14, 1.9, -0.24)], [V(0.05, 0.18, -0.40), 1.12, V(-0.12, 3.0, 0.06)], [V(-0.62, 0.25, -0.34), 0.80, V(-0.24, 0.9, 0.34)], [V(0.64, 0.25, -0.28), 0.84, V(-0.2, 2.2, -0.36)]]; var hatched := 1 if s % 2 == 0 else 2
	for i in spots.size(): _egg(m, T(spots[i][0], spots[i][2]), spots[i][1] * 1.08, [1.0, 0.9, 1.0, 0.35, 0.6][i], i == hatched)
	for i in 5: var a := i * 1.3 + 0.8; m.tube([V(cos(a) * 0.55, 0.26, sin(a) * 0.55 + 0.1), V(cos(a) * 0.55 + 0.05, 0.31, sin(a) * 0.55 + 0.14), V(cos(a) * 0.55 + 0.11, 0.27, sin(a) * 0.55 + 0.17)], [Vector2(0.02, 0.006), Vector2(0.075, 0.010), Vector2(0.01, 0.005)], Color("8f7660"), MB.SKIN, 6)      # bits of shell
	_stones(m, 1.42, 14)

static func _link(m: MB, p: Vector3, d: Vector3, up: Vector3, long: float, wide: float, w: float, c: Color) -> void:
	var x := (up - d * up.dot(d)).normalized(); var pts := []; for i in 17: var a := TAU * i / 16.0; pts.append(p + d * (cos(a) * wide + signf(cos(a)) * (long / 2 - wide) * minf(1.0, absf(cos(a)) * 6.0)) + x * sin(a) * wide)
	m.tube(pts, pts.map(func(_q): return w), c, MB.METAL, 8, 0.03, d.cross(x), false)

static func _pillar(m: MB, p: Vector3, R: float, tall: float) -> void:      # six flat sides, joints across it, a worn top
	var c := m.shade(BASALT.lightened(0.09), 0.12); var ys := [-0.15]; while ys[-1] < tall - 0.30: ys.append(ys[-1] + m.r(0.24, 0.46))
	ys.append(tall); var at := func(j: int, y: float, k: float) -> Vector3: var a := TAU * (j + 0.5) / 6.0; return p + V(sin(a) * R * k, y, cos(a) * R * k)
	for i in ys.size() - 1:
		var k := m.r(0.965, 1.0); var y0: float = ys[i]; var y1: float = ys[i + 1]; var top := i == ys.size() - 2; var tone := m.r(0.88, 1.12) * lerpf(0.72, 1.08, clampf(y0 / tall, 0, 1))
		for j in 6:
			var out: Vector3 = at.call(j, 0.0, 1.0) + at.call(j + 1, 0.0, 1.0) - p * 2.0; out.y = 0.0; var cut := 0.035 if top else 0.012
			m.face([at.call(j, y0 + 0.012, k), at.call(j + 1, y0 + 0.012, k), at.call(j + 1, y1 - cut, k), at.call(j, y1 - cut, k)], out, Relics.dim(c, tone), MB.STONE); m.face([at.call(j, y1 - cut, k), at.call(j + 1, y1 - cut, k), at.call(j + 1, y1, k * (0.86 if top else 0.95)), at.call(j, y1, k * (0.86 if top else 0.95))], out + V(0, out.length(), 0), Relics.dim(c, tone * (1.35 if top else 0.6)), MB.STONE)
			if not top: m.face([at.call(j, y1, k * 0.95), at.call(j + 1, y1, k * 0.95), at.call(j + 1, y1 + 0.012, 1.0), at.call(j, y1 + 0.012, 1.0)], out, Relics.dim(c, 0.5), MB.STONE)
	var cap := []; for j in 6: cap.append(at.call(j, tall, 0.86))
	Relics.face_(m, cap, V(0, 1, 0), Relics.dim(c, 1.2), 0.03, V(m.r(0, 50), 0, 0))

## A stone that once held a dragon. Its links are as thick as an arm, the last of them never cooled, and the shackle at the end is empty.
static func _chain(m: MB, s: int) -> void:
	m.at = T(V(-0.10, 0, 0), V(0.02, 0.15, [0.10, -0.05][s % 2])); var f := func(a: float, _h: float) -> Vector3: var k := 1.0 + 0.05 * cos(a * 6.0); return V(sin(a) * 0.575 * k, _h, cos(a) * 0.545 * k)
	for i in 7:      # seven pillars of basalt, as the mountain made them, bound into one
		var a := TAU * i / 6.0; var p := V(sin(a), 0, cos(a)) * 0.345 if i < 6 else V(0, 0, 0); _pillar(m, p, 0.206, [2.10, 2.42, 2.74, 2.52, 2.20, 1.92, 2.95][(i + s * 2) % 6 if i < 6 else 6])
	Relics.runes(m, func(a: float, h: float) -> Vector3: return V(sin(a) * 0.5, h, 0.345 + 0.180), 0.42, 1.24, 3, Props.glow(HOT.lerp(FIRE, 0.5), 0.75))
	for y: float in [1.58, 1.90]:
		var ring := []; for j in 33: var a := TAU * j / 32.0; var p: Vector3 = f.call(a, y); ring.append(p + V(sin(a), 0, cos(a)) * 0.022)
		m.tube(ring, ring.map(func(_p): return Vector2(0.036, 0.075)), RUST.lerp(IRON, 0.55), MB.METAL, 8, 0.03, V(1, 0, 0.1), false)
		for j in 12: var a := TAU * (j + 0.5) / 12.0; m.ball((f.call(a, y) as Vector3) + V(sin(a), 0, cos(a)) * 0.062, Vector3.ONE * 0.032, IRON.lightened(0.12), MB.METAL, 8, 5)
	for a: float in [PI / 2 - 0.35, PI * 1.5, PI]: m.tube([(f.call(a, 1.52) as Vector3) * V(1.09, 1, 1.09), (f.call(a, 1.96) as Vector3) * V(1.10, 1, 1.10)], [Vector2(0.03, 0.055), Vector2(0.03, 0.055)], IRON, MB.METAL, 7)
	var eye: Vector3 = m.at * (f.call(0.75, 1.74) as Vector3); m.at = Transform3D.IDENTITY; var side := V(sin(0.9), 0, cos(0.9)); m.tube([eye - side * 0.05, eye + side * 0.12], [0.10, 0.075], IRON, MB.METAL, 10)
	var ctl := [eye + side * 0.16, eye + side * 0.24 - V(0, 0.42, 0), V(0.80, 0.78, 0.62), V(0.98, 0.26, 0.82), V(1.30, 0.085, 0.86), V(1.72, 0.080, 0.62), V(2.06, 0.080, 0.30)]; var walk := []
	for i in 121: var x := i / 120.0 * (ctl.size() - 1); var j := mini(int(x), ctl.size() - 2); walk.append((ctl[j] as Vector3).cubic_interpolate(ctl[j + 1], ctl[maxi(j - 1, 0)], ctl[mini(j + 2, ctl.size() - 1)], x - j))
	var gone := 0.0; var at := 0.10; var n := 0
	for i in 120:
		var a: Vector3 = walk[i]; var b: Vector3 = walk[i + 1]; gone += a.distance_to(b)
		if gone < at: continue
		var d := (b - a).normalized(); var t := i / 120.0; var g := smoothstep(0.45, 0.80, t) * (1.0 - 0.5 * smoothstep(0.88, 1.0, t)); var flat := V(0, 1, 0) if n % 2 else V(0, 1, 0).cross(d) + V(0, 0.15, 0); _link(m, a + V(0, 0.02 if n % 2 else 0.0, 0), d, flat, 0.34, 0.098, 0.036, Props.glow(IRON.lerp(RUST, 0.4 + 0.3 * sin(n * 2.0)).lerp(FIRE, g), 0.62 * g)); at += 0.232; n += 1
	var hub: Vector3 = ctl[-1] + V(0.30, 0.0, -0.26)
	for h: float in [0.0, 1.0]:      # the shackle, its two halves sprung open
		var arc := []; for k in 13: var a := 2.45 + (k / 12.0) * 2.55 * (1.0 if h == 0.0 else -1.0) + (0.0 if h == 0.0 else 0.10); arc.append(hub + V(cos(a) * 0.34, 0.10 + 0.05 * h * k / 12.0, -sin(a) * 0.34 * (1.0 if h == 0.0 else 1.12)))
		m.tube(arc, arc.map(func(_p): return Vector2(0.034, 0.105)), IRON.lerp(RUST, 0.35), MB.METAL, 8, 0.03, V(1, 0, 0), true)
		for k: int in [2, 5, 8, 11]: var p: Vector3 = arc[k]; var inn := (hub - p) * V(1, 0, 1); m.tube([p, p + inn.normalized() * 0.13], [0.030, 0.003], IRON.lightened(0.1), MB.METAL, 6)
	for k in 5: var a := k * 1.35 + 0.2; var p := V(cos(a) * 0.56 - 0.1, 0, sin(a) * 0.44); m.tube([p + V(0, -0.1, 0), p + V(cos(a) * 0.05, m.r(0.16, 0.30), sin(a) * 0.05)], [0.050, 0.038], IRON, MB.METAL, 7); m.ball(p + V(cos(a) * 0.05, 0.27, sin(a) * 0.05), V(0.075, 0.035, 0.075), IRON.lightened(0.08), MB.METAL, 9, 5)      # stakes driven in round its foot
	for k in 9: var a := k * 0.7 + 0.1; m.stone(V(cos(a) * 0.62 - 0.1, 0.06, sin(a) * 0.52), V(0.20, 0.16, 0.18) * m.r(0.6, 1.3), BASALT, 9)

## The head of a king as tall as a man, thrown down from somewhere above. Half of its face is gone, and there is nobody under the crown: only the fire of the mountain.
static func _crown(m: MB, s: int) -> void:
	var o := V(m.r(0, 60), 3.0, 0); var sg := 1.0 if s % 2 == 0 else -1.0; m.at = T(V(0, -0.14, -0.08), V(-0.34, -0.22 * sg, 0.16 * sg)); var near := func(d: Vector3, to: Vector3, w: float) -> float: return exp(-d.distance_squared_to(to.normalized()) / (w * w))
	var pit := func(d: Vector3) -> float: var h := V(absf(d.x), d.y, d.z); return minf(1.0, 1.4 * near.call(h, V(0.40, 0.10, 0.90), 0.17)) + 0.55 * near.call(h, V(0.30, -0.44, 0.84), 0.12) * 0.0 + 0.55 * near.call(d, V(0, -0.40, 0.92), 0.10)
	var f := func(d: Vector3, k: float) -> Vector3:
		var h := V(absf(d.x), d.y, d.z); var low := smoothstep(0.0, -0.9, d.y); var q := 1.0
		if k == 1.0: q += -0.20 * pit.call(d) + 0.36 * exp(-pow(d.x / 0.13, 2.0)) * smoothstep(0.30, -0.12, d.y) * smoothstep(-0.27, -0.16, d.y) * smoothstep(0.6, 0.9, d.z) + 0.12 * near.call(h, V(0.36, 0.30, 0.88), 0.17) + 0.09 * near.call(h, V(0.60, -0.14, 0.78), 0.20) + 0.10 * near.call(d, V(0, -0.50, 0.86), 0.12) + 0.010 * Relics.nz(d * 6.0 + o) + (0.10 + 0.035 * sin(atan2(d.x, d.z) * 17.0 + d.y * 5.0)) * smoothstep(-0.42, -0.62, d.y)      # sockets, nose, brow, cheek, lip, and a beard in strands
		return V(d.x * 0.72 * (1.0 - 0.06 * low), 0.86 + d.y * 0.98, d.z * 0.78 * (1.0 - 0.08 * low)) * V(k, 1, k) * V(q, 1, q)
	var gone := func(d: Vector3) -> bool: return d.y > 0.80 or d.distance_to(V(0.80 * sg, 0.24, 0.62).normalized()) + 0.17 * Relics.nz(d * 3.4 + o) < 0.55
	var tone := func(d: Vector3) -> Color: var g := smoothstep(0.76, 0.57, d.distance_to(V(0.80 * sg, 0.24, 0.62).normalized()) + 0.10 * Relics.nz(d * 5.0 + o)) * smoothstep(0.10, 0.0, absf(Relics.nz(d * 2.6 - o))); var run := smoothstep(0.1, 0.6, Relics.nz(V(d.x * 5.0, d.y * 0.8, d.z * 5.0) + o)); return Props.glow(Relics.dim(STONE, (1.12 - 0.66 * minf(1.0, pit.call(d))) * (1.0 - 0.30 * run) * lerpf(0.62, 1.05, smoothstep(-0.9, 0.1, d.y))).lerp(FIRE, g), 0.75 * g)
	_husk(m, 40, 60, f, gone, tone, func(d: Vector3) -> Color: var g := smoothstep(0.35, -0.75, d.y); return Props.glow(Color("241c1b").lerp(Color("ff5a18"), 0.75 * g), 0.55 * g), 0.80)
	m.ball(V(0, 0.42, 0.0), V(0.50, 0.16, 0.54), Props.glow(HOT.lerp(FIRE, 0.5), 0.95), MB.STONE, 20, 6); for k in 5: var a := k * 1.26; m.stone(V(cos(a) * 0.30, 0.55, sin(a) * 0.32), V(0.16, 0.10, 0.14) * m.r(0.7, 1.2), Color("2a2224"), 8)
	var eye: Vector3 = f.call(V(-0.40 * sg, 0.08, 0.90).normalized(), 1.0); m.ball(eye + V(0, 0, 0.0), V(0.075, 0.05, 0.05), Props.glow(HOT, 0.95), MB.STONE, 10, 6)
	var tear := []; for k in 9: var t := k / 8.0; tear.append((f.call(V((-0.40 - 0.03 * sin(t * 5.0)) * sg, lerpf(0.02, -0.62, t), 0.90).normalized(), 1.0) as Vector3) + V(0, 0, 0.004))
	m.tube(tear, range(9).map(func(k): return Vector2(0.030 - 0.002 * k + (0.014 if k == 8 else 0.0), 0.016)), Props.glow(FIRE.lerp(HOT, 0.4), 0.92), MB.STONE, 7, 0.0, V(1, 0, 0))      # he weeps fire from the eye that is left
	var on := func(x: float, y: float, z: float, out: float) -> Vector3: var p: Vector3 = f.call(V(x, y, z).normalized(), 1.0); return p + V(p.x, 0, p.z).normalized() * out
	m.tube([on.call(0.0, 0.34, 0.94, 0.00), on.call(0.0, 0.16, 0.98, 0.05), on.call(0.0, -0.04, 1.0, 0.10), on.call(0.0, -0.17, 1.0, 0.13), on.call(0.0, -0.22, 1.0, 0.04)], [Vector2(0.050, 0.04), Vector2(0.056, 0.05), Vector2(0.066, 0.06), Vector2(0.100, 0.065), Vector2(0.075, 0.03)], [Relics.dim(STONE, 1.0), Relics.dim(STONE, 1.12), Relics.dim(STONE, 1.15), Relics.dim(STONE, 1.12), Relics.dim(STONE, 0.6)], MB.STONE, 10, 0.02, V(1, 0, 0))
	m.tube([on.call(-0.08 * sg, 0.22, 0.95, 0.02), on.call(-0.26 * sg, 0.27, 0.92, 0.045), on.call(-0.46 * sg, 0.25, 0.84, 0.03), on.call(-0.64 * sg, 0.12, 0.72, 0.0)], [0.045, 0.062, 0.055, 0.02], Relics.dim(STONE, 1.05), MB.STONE, 9, 0.03)
	for h: float in [-1.0, 1.0]: m.tube([on.call(0.02 * h, -0.27, 0.98, 0.06), on.call(0.17 * h, -0.32, 0.94, 0.07), on.call(0.34 * h, -0.46, 0.84, 0.05), on.call(0.40 * h, -0.64, 0.70, 0.03)], [0.050, 0.066, 0.052, 0.012], Relics.dim(STONE, 1.10), MB.STONE, 8, 0.05)      # his moustache
	m.tube([on.call(-0.13, -0.42, 0.9, 0.012), on.call(0.0, -0.415, 0.9, 0.018), on.call(0.13, -0.42, 0.9, 0.012)], [0.010, 0.020, 0.010], Relics.dim(STONE, 0.35), MB.STONE, 6)
	for k in 13: var x := (k - 6) / 6.0; var w := 0.02 * sin(k * 2.3); m.tube([on.call(x * 0.72, -0.46 - 0.10 * (1.0 - absf(x)) + 0.22 * x * x, 0.86 - 0.35 * absf(x), 0.01), on.call(x * 0.62 + w, -0.66 + 0.10 * absf(x), 0.72 - 0.2 * absf(x), 0.07), on.call(x * 0.50 - w, -0.84, 0.52, 0.10), on.call(x * 0.40, -0.93, 0.30, 0.12)], [0.040, 0.066, 0.060, 0.03], Relics.dim(STONE, 0.90 + 0.14 * float(k % 2)), MB.STONE, 7, 0.05)      # his beard goes down into the ash
	for hk in 10:
		var h := -1.0 if hk < 5 else 1.0; var k := hk % 5; var line := []
		for e in 6: var t := e / 5.0; line.append((f.call(V(h * (0.74 + 0.16 * sin(t * 2.4)), lerpf(0.52, -0.66, t), 0.42 - 0.20 * k + 0.05 * sin(t * 6.0 + k)).normalized(), 1.0) as Vector3) * V(1.03, 1, 1.03))
		if not (h == sg and k == 0): m.tube(line, [0.05, 0.070, 0.066, 0.072, 0.055, 0.02], Relics.dim(STONE, 0.86 + 0.06 * (k % 3)), MB.STONE, 7, 0.05)      # hair
	var cy := func(a: float, y: float, out: float) -> Vector3: var d := V(sin(a) * sqrt(1.0 - 0.36), 0.60, cos(a) * sqrt(1.0 - 0.36)); var p: Vector3 = f.call(d, 0.98); return V(p.x * (1.0 + out), 1.36 + y, p.z * (1.0 + out))
	for q in [[0.0, 0.050, 0.10], [0.27, 0.036, 0.12]]:
		var ring := []; for k in 49: ring.append(cy.call(TAU * k / 48.0, q[0], q[2]))
		m.tube(ring, ring.map(func(_p): return Vector2(q[1], q[1] * 0.9)), GOLD, MB.METAL, 8, 0.03, V(1, 0, 0.1), false)
	m.sheet(func(u: float, v: float) -> Vector3: return cy.call(u * TAU, 0.27 * v, 0.085 + 0.02 * v), 60, 4, func(u: float, _v: float) -> Color: return Relics.dim(GOLD.lerp(RUST, 0.65 * smoothstep(0.0, 0.5, Relics.nz(V(sin(u * TAU) * 3.0, 1, cos(u * TAU) * 3.0) + o))), 0.85), MB.METAL, Vector2(5, 0.4))
	for k in 12:
		var a := TAU * k / 12.0; var tall: float = 0.56 if k % 3 == 0 else 0.34; var hurt := (k * 5 + s) % 12 in [1, 8]; var p: Vector3 = cy.call(a, 0.24, 0.12); var top: Vector3 = cy.call(a, 0.27 + tall * (0.42 if hurt else 1.0), 0.12 + 0.10 * tall); var tang := V(cos(a), 0, -sin(a))
		m.tube([p, p.lerp(top, 0.35), p.lerp(top, 0.7), top], [Vector2(0.135, 0.036), Vector2(0.088, 0.034), Vector2(0.055, 0.028), Vector2(0.045, 0.02) if hurt else Vector2(0.006, 0.006)], [Relics.dim(GOLD, 0.8), GOLD, Relics.dim(GOLD, 1.1), Relics.dim(GOLD, 1.2)], MB.METAL, 8, 0.0, tang)
		if not hurt: m.ball(top, Vector3.ONE * (0.050 if k % 3 == 0 else 0.034), Relics.dim(GOLD, 1.15), MB.METAL, 8, 6)
		var gem: Vector3 = cy.call(a, 0.135, 0.125); if k % 2 == 0: m.ball(gem, V(0.062, 0.062, 0.062), Props.glow(Color("c2341c"), 0.45), MB.METAL, 8, 5)
		else: m.ball(gem, V(0.034, 0.034, 0.034), Relics.dim(GOLD, 1.2), MB.METAL, 7, 5)
	m.at = Transform3D.IDENTITY
	for k in 7: var a := 0.5 * sg + k * 0.42 * sg; m.rock(V(sin(a) * m.r(1.0, 1.3), 0.06, cos(a) * m.r(0.95, 1.25)), V(0.20, 0.13, 0.17) * m.r(0.6, 1.25), STONE, 8, 2)      # what was the other half of the face
	_stones(m, 1.02, 12)
