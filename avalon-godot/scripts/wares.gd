class_name Wares
extends RefCounted
## The things people of the camp made and use, close up: staves and hoops, nails, split wood, cords, charred ends. Props calls these; each kind has three shapes (seed % 3).

const IRON := Color("4b4d52"); const BRIGHT := Color("8d9198"); const RUST := Color("6e4a35"); const ROPE := Color("a08b60"); const CUT := Color("b3946a"); const GREYWOOD := Color("857b69"); const COAL := Color("1a1513")
const V := Vector3.ZERO
const THREE := ["anvil", "trough", "campfire", "bench", "crates", "barrels", "lantern", "ghost_lantern", "boat", "sign"]      # kinds of the map with three shapes
static var ICO := [_ico(0), _ico(1)]
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)
static func glow(c: Color, k: float) -> Color: c.a = 1.0 - k; return c
static func wood(m: MB, old := 0.4) -> Color: return Props.OAK.lerp(GREYWOOD, clampf(old + m.r(-0.25, 0.25), 0, 1)).darkened(m.r(0.0, 0.20))

static func _ico(step: int) -> Array:
	var f := (1 + sqrt(5.0)) / 2; var p: Array[Vector3] = []; var tt := []
	for q in [[-1, f, 0], [1, f, 0], [-1, -f, 0], [1, -f, 0], [0, -1, f], [0, 1, f], [0, -1, -f], [0, 1, -f], [f, 0, -1], [f, 0, 1], [-f, 0, -1], [-f, 0, 1]]: p.append(Vector3(q[0], q[1], q[2]).normalized())
	for q in [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]: tt.append([p[q[0]], p[q[1]], p[q[2]]])
	for k in step:
		var nx := []
		for q in tt: var a: Vector3 = ((q[0] + q[1]) / 2).normalized(); var b: Vector3 = ((q[1] + q[2]) / 2).normalized(); var d: Vector3 = ((q[2] + q[0]) / 2).normalized(); nx.append_array([[q[0], a, d], [a, q[1], b], [d, b, q[2]], [a, b, d]])
		tt = nx
	return tt

## A stone like MB.stone at a quarter of its faces (step 1), or a crumb (step 0).
static func rock(m: MB, p: Vector3, s: Vector3, col: Color, step := 1, stuff := MB.STONE) -> void:
	var pl := []; var turn := Basis(Vector3.UP, m.r(0, TAU)); var cc := m.shade(col, 0.12)
	for i in 7: pl.append([Vector3(m.r(-1, 1), m.r(-0.5, 1), m.r(-1, 1)).normalized(), m.r(0.60, 0.86)])
	for q in ICO[step]:
		var w := []
		for e in q:
			var u: Vector3 = e
			for g in pl: var over: float = u.dot(g[0]) - g[1]; if over > 0: u -= g[0] * over
			w.append(p + turn * (u * s))
		if (w[1] - w[0]).cross(w[2] - w[0]).length() > 1e-7: m.face(w, (w[0] + w[1] + w[2]) / 3 - p, cc, stuff)

## A skin over f(u, w) with one side out all over, so it may turn in on itself (a rim, the inside of a pot). mid: any point within.
static func shell(m: MB, f: Callable, nu: int, nv: int, col, stuff := MB.WOOD, size := Vector2.ONE, mid := V, along := true) -> void:      # along: the grain of wood and bark runs with w
	along = along and stuff in [MB.WOOD, MB.BARK]; var g: Array[Vector3] = []; var nn: Array[Vector3] = []; var sum := 0.0; var k := m.v.size(); var o := Vector2(m.r(0, 20), m.r(0, 20)); var W := nu + 1
	for j in nv + 1: for i in W: g.append(f.call(float(i) / nu, float(j) / nv))
	var ring := g[nv / 2 * W].distance_to(g[nv / 2 * W + nu]) < 1e-4
	for j in nv + 1:
		for i in W:
			var a: Vector3 = g[j * W + (i + 1 if i < nu else (1 if ring else nu))] - g[j * W + (i - 1 if i > 0 else (nu - 1 if ring else 0))]; var b: Vector3 = g[mini(j + 1, nv) * W + i] - g[maxi(j - 1, 0) * W + i]; var c := a.cross(b); nn.append(c.normalized()); sum += c.dot(g[j * W + i] - mid)
	var sg := 1.0 if sum >= 0 else -1.0
	for j in nv + 1:
		for i in W:
			var q := nn[j * W + i] * sg
			if q == V: q = Vector3.UP
			m.point(g[j * W + i], q, col.call(float(i) / nu, float(j) / nv) if col is Callable else col, o + (Vector2(size.y * j / nv, size.x * i / nu) if along else Vector2(size.x * i / nu, size.y * j / nv)), stuff)
	for j in nv: for i in nu: var a := k + j * W + i; var b := a + W; m.tri(a, a + 1, b); m.tri(a + 1, b + 1, b)

## Turned on a wheel: prof is a list of (radius, height).
static func turned(m: MB, p: Vector3, prof: Array, col, stuff: int, sides := 14, dent := 0.0) -> void:
	var k := prof.size() - 1; var ph := m.r(0, TAU); var top := 0.0
	for q in prof: top = maxf(top, q.y)
	shell(m, func(u: float, w: float) -> Vector3: var q: Vector2 = prof[roundi(w * k)]; var a := u * TAU; var r := q.x * (1 + dent * sin(a * 2 + ph + q.y * 3)); return p + Vector3(cos(a) * r, q.y, sin(a) * r), sides, k, col, stuff, Vector2(1.6, 0.6), p + Vector3(0, top / 2, 0))

## A stack of rounded squares: rows of [height, half x, half z, shift x].
static func block(m: MB, p: Vector3, rows: Array, col: Color, stuff: int, sides := 20, sq := 0.45) -> void:
	var k := rows.size() - 1
	shell(m, func(u: float, w: float) -> Vector3: var q: Array = rows[roundi(w * k)]; var a := u * TAU; var c := cos(a); var s := sin(a); return p + Vector3(signf(c) * pow(absf(c), sq) * q[1] + q[3], q[0], signf(s) * pow(absf(s), sq) * q[2]), sides, k, col, stuff, Vector2(3, 0.5), p + Vector3(0, rows[k / 2][0], 0), false)

## The cut end of a trunk: rings of the years. d: the way it looks.
static func ends(m: MB, p: Vector3, d: Vector3, r: float, col := CUT, sides := 12) -> void:
	d = d.normalized(); var x := (Vector3.UP if absf(d.y) < 0.8 else Vector3.RIGHT).cross(d).normalized(); var y := d.cross(x); var ph := m.r(0, TAU)
	shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; var q := r * (1.0 - w); return p + d * 0.010 * w + (x * cos(a) + y * sin(a)) * q * (1 + 0.04 * sin(a * 3 + ph)), sides, 5, func(_u: float, w: float) -> Color: return col.darkened(0.42 if w < 0.1 else 0.0 if int(w * 5 + 0.5) % 2 else 0.20), MB.WOOD, Vector2(0.2, 0.1), p - d)

## A trunk or pole with ridges of bark (or hewn faces) and a little crook.
static func trunk(m: MB, a: Vector3, b: Vector3, r0: float, r1: float, col, stuff := MB.BARK, sides := 12, ridge := 0.06, bend := 0.0) -> void:
	var d := (b - a).normalized(); var x := (Vector3.UP if absf(d.y) < 0.8 else Vector3.RIGHT).cross(d).normalized(); var y := d.cross(x); var ph := m.r(0, TAU); var L := a.distance_to(b); var n := clampi(int(L / 0.22), 3, 9)
	shell(m, func(u: float, w: float) -> Vector3: var t := u * TAU; var r := lerpf(r0, r1, w) * (1 + ridge * (sin(t * 5 + ph + w * 2) * 0.6 + sin(t * 3 - ph + w * 5) * 0.6)); return a.lerp(b, w) + (x * cos(ph) + y * sin(ph)) * bend * sin(w * 5.0 + ph) + (x * cos(t) + y * sin(t)) * r, sides, n, col, stuff, Vector2(TAU * r0, L), (a + b) / 2)

static func pip(m: MB, p: Vector3, d: Vector3, r := 0.013, col := IRON) -> void:      # the head of a nail
	d = d.normalized(); var x := (Vector3.UP if absf(d.y) < 0.8 else Vector3.RIGHT).cross(d).normalized() * r; var y := d.cross(x); var top := p + d * r * 0.7; var c := [p + x, p + y, p - x, p - y]
	for i in 4: m.face([c[i], c[(i + 1) % 4], top], c[i] + c[(i + 1) % 4] - p * 2 + d * r * 2, col, MB.METAL)
static func hoop(m: MB, p: Vector3, r: float, h: float, col := IRON, sides := 18, thick := 0.010) -> void:
	turned(m, p, [Vector2(r - thick, -h / 2 - 0.001), Vector2(r, -h / 2), Vector2(r, h / 2), Vector2(r - thick, h / 2 + 0.001)], m.shade(col), MB.METAL, sides)
static func cord(m: MB, pts: Array, r := 0.012, col := ROPE) -> void: m.tube(pts, pts.map(func(_q): return r), m.shade(col), MB.STRAW, 5, 0.0, V, false)
static func coil(m: MB, p: Vector3, r: float, turns := 3) -> void: for k in turns: var q := range(13).map(func(i): var a: float = TAU * i / 12.0; return p + Vector3(cos(a) * r * (1 - 0.12 * (k % 2)), 0.022 + 0.034 * k + 0.006 * sin(a * 3), sin(a) * r * (1 - 0.12 * (k % 2)))); cord(m, q, 0.020)

## A flat piece of any outline that its middle can see. poly in its own x y; t puts it.
static func plate(m: MB, t: Transform3D, poly: Array, thick: float, col: Color, stuff := MB.WOOD) -> void:
	col = m.shade(col); var mid := Vector2.ZERO; var o := Vector2(m.r(0, 30), m.r(0, 30)); var h := Vector3(0, 0, thick / 2); var e := 0.006
	for q in poly: mid += q / poly.size()
	for i in poly.size():
		var a: Vector2 = poly[i]; var b: Vector2 = poly[(i + 1) % poly.size()]; var a1 := a - (a - mid).normalized() * e; var b1 := b - (b - mid).normalized() * e
		var A := Vector3(a.x, a.y, 0); var B := Vector3(b.x, b.y, 0); var A1 := Vector3(a1.x, a1.y, 0); var B1 := Vector3(b1.x, b1.y, 0); var C := Vector3(mid.x, mid.y, 0); var out := t.basis * ((A + B) / 2 - C)
		for sg: float in [-1.0, 1.0]:
			m.face([t * (C + h * sg), t * (A1 + h * sg), t * (B1 + h * sg)], t.basis * h * sg, col, stuff, [o + mid, o + a1, o + b1])
			m.face([t * (A1 + h * sg), t * (B1 + h * sg), t * (B + h * sg * 0.6), t * (A + h * sg * 0.6)], out.normalized() + t.basis.z * sg, col.lightened(0.05), stuff, [o + a1, o + b1, o + b, o + a])
		m.face([t * (A + h * 0.6), t * (B + h * 0.6), t * (B - h * 0.6), t * (A - h * 0.6)], out, col.darkened(0.12), stuff, [o + a, o + b, o + b + Vector2(0, thick), o + a + Vector2(0, thick)])

## Dry grass and crumbs of stone where a thing meets the ground.
static func foot(m: MB, rx: float, rz: float, tufts := 5, crumbs := 5) -> void:
	for i in tufts:
		var a := m.r(0, TAU); var p := Vector3(cos(a) * rx, -0.02, sin(a) * rz)
		for k in 6: var d := Vector3(m.r(-1, 1), 0, m.r(-1, 1)).normalized(); var h := m.r(0.06, 0.15); var s := d.cross(Vector3.UP) * 0.007; var q := p + d * m.r(0, 0.03); m.face([q - s, q + s, q + Vector3(0, h, 0) + d * h * 0.5], Vector3.UP + d, m.shade((Props.PAL[1] as Color).lerp(Props.PAL[3], m.r(0, 0.8)).darkened(0.15), 0.2), MB.LEATHER)
	for i in crumbs: var a := m.r(0, TAU); var k := m.r(0.95, 1.15); var s := m.r(0.018, 0.045); rock(m, Vector3(cos(a) * rx * k, s * 0.2, sin(a) * rz * k), Vector3(s, s * 0.7, s), Props.GREY.lerp(Props.DARKS, m.r(0, 1)), 0)

# ---------------------------------------------------------------- pots and stores
static func jar(m: MB, p: Vector3, s: float, col: Color) -> void:
	var k := m.rng.randi() % 3; var L := [[.066, 0], [.075, .008], [.100, .05], [.128, .13], [.130, .18], [.100, .25], [.058, .295], [.056, .32], [.076, .350], [.078, .360], [.066, .360], [.050, .315], [.09, .22]] if k == 0 else [[.080, 0], [.090, .010], [.120, .07], [.130, .15], [.118, .22], [.096, .262], [.094, .28], [.108, .298], [.108, .308], [.092, .308], [.084, .27], [.10, .16]] if k == 1 else [[.055, 0], [.064, .01], [.072, .06], [.112, .15], [.122, .21], [.104, .26], [.045, .30], [.040, .335], [.056, .352], [.056, .360], [.044, .360], [.032, .32], [.07, .24]]
	var n := L.size() - 1; var ph := m.r(0, TAU); col = m.shade(col)
	turned(m, p, L.map(func(q): return Vector2(q[0], q[1]) * s), func(u: float, w: float) -> Color: var h: float = L[roundi(w * n)][1]; return col.darkened(0.75) if w > 0.86 else col.lerp(Color("d8c49a"), 0.55) if h > 0.215 + 0.035 * sin(u * TAU * 3 + ph) and k != 1 else col.darkened(0.12 if h < 0.06 else 0.0), MB.STONE, 14, 0.012)
	if k != 1:
		for sg: float in ([-1.0, 1.0] if k == 0 else [1.0]): var a := ph; var d := Vector3(cos(a), 0, sin(a)) * sg * s; m.tube([p + d * .060 + Vector3(0, .325, 0) * s, p + d * .112 + Vector3(0, .325, 0) * s, p + d * .128 + Vector3(0, .27, 0) * s, p + d * .108 + Vector3(0, .225, 0) * s], [.011 * s, .012 * s, .012 * s, .012 * s], col.darkened(0.08), MB.STONE, 5, 0.0, V, false)
	else: cord(m, range(11).map(func(i): var a: float = TAU * i / 10.0; return p + Vector3(cos(a) * .098, .272, sin(a) * .098) * s), 0.007 * s)

static func crate(m: MB, p: Vector3, s: float, turn: float, open := false) -> void:
	var b := Transform3D(Basis(Vector3.UP, turn), p); var h := s / 2; var c := wood(m, 0.35); var gone := m.rng.randi() % 14
	m.box(b * T(Vector3(0, h * 0.84 if open else h * 0.98, 0)), Vector3(s * 0.90, s * (0.82 if open else 0.94), s * 0.90), Color("2b221a"))
	for side in 4:
		var q := b * T(V, Vector3(0, PI / 2 * side, 0)); var z := h - 0.02
		for i in 4:
			var y := s * (0.135 + i * 0.243); var broken := side * 4 + i == gone; var x1 := s * 0.485
			if broken: var j := m.r(-0.1, 0.2) * s; plate(m, q * T(Vector3(0, y, z)), [Vector2(-x1, -s * 0.108), Vector2(j, -s * 0.108), Vector2(j + 0.05, -s * 0.03), Vector2(j - 0.01, 0), Vector2(j + 0.07, s * 0.05), Vector2(j + 0.02, s * 0.108), Vector2(-x1, s * 0.108)], 0.022, c)
			else: m.box(q * T(Vector3(0, y, z), Vector3(m.r(-0.02, 0.02), 0, m.r(-0.012, 0.012))), Vector3(x1 * 2, s * 0.222, 0.022), c.lerp(GREYWOOD, m.r(0, 0.35)).darkened(m.r(0, 0.14)), MB.WOOD, 0.007)
			for sg: float in [-1.0, 1.0]: if not (broken and sg > 0): pip(m, q * Vector3(sg * s * 0.445, y + m.r(-0.02, 0.02), h + 0.021), q.basis.z, 0.011)
		for sg: float in [-1.0, 1.0]: m.box(q * T(Vector3(sg * s * 0.445, h, h + 0.004), Vector3(0, 0, m.r(-0.008, 0.008))), Vector3(s * 0.105, s * 0.995, 0.030), c.darkened(0.16), MB.WOOD, 0.008)
		if side % 2 == 0: m.box(q * T(Vector3(0, h, h + 0.002), Vector3(0, 0, 0.80 if side else -0.80)), Vector3(s * 1.10, s * 0.095, 0.020), c.darkened(0.10), MB.WOOD, 0.006)
		else: cord(m, range(6).map(func(i): var t: float = i / 5.0; return q * Vector3(lerpf(-0.11, 0.11, t) * s, s * (0.66 - 0.12 * sin(t * PI)), h + 0.006 + 0.03 * sin(t * PI))), 0.011)
	if open:
		for i in 14: var a := m.r(0, TAU); var o := Vector3(m.r(-0.36, 0.36) * s, s * 0.86, m.r(-0.36, 0.36) * s); cord(m, [b * o, b * (o + Vector3(cos(a), 0.35, sin(a)) * 0.08), b * (o + Vector3(cos(a), 0.1, sin(a)) * 0.17)], 0.005, Color("b79f62"))
	else:
		for i in 4: m.box(b * T(Vector3((i - 1.5) * s * 0.252, s * 1.0, 0), Vector3(0, m.r(-0.012, 0.012), m.r(-0.012, 0.012))), Vector3(s * 0.240, 0.030, s * (1.03 + m.r(-0.015, 0.03))), c.lerp(GREYWOOD, m.r(0.1, 0.5)), MB.WOOD, 0.008)
		for sg: float in [-1.0, 1.0]:
			for i in 4: pip(m, b * Vector3((i - 1.5) * s * 0.252, s + 0.016, sg * s * 0.44), Vector3.UP, 0.011)

static func barrel(m: MB, p: Vector3, s := 1.0, col := Props.OAK) -> void:
	var n := 15; var R := func(y: float) -> float: return 0.25 + 0.07 * (1.0 - pow((y - 0.42) / 0.42, 2.0))
	var base := m.at; m.at = base * Transform3D(Basis(Vector3.UP, m.r(0, TAU)).scaled(Vector3.ONE * s), p); var ys := [0.0, 0.14, 0.28, 0.42, 0.56, 0.70, 0.835, 0.845, 0.845, 0.80]; var ins := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.006, 0.022, 0.026]; col = col.lerp(GREYWOOD, m.r(0.05, 0.45))
	for i in n:
		var c := col.darkened(m.r(0.0, 0.26)); var up := m.r(-0.006, 0.006)
		shell(m, func(u: float, w: float) -> Vector3: var k := roundi(w * 9); var e := roundi(u * 3); var a: float = TAU * (i + [0.0, 0.10, 0.90, 1.0][e]) / n; var r: float = R.call(ys[k]) - ins[k] - (0.009 if e in [0, 3] and k < 8 else 0.0); return Vector3(cos(a) * r, ys[k] + (up if k > 5 else 0.0), sin(a) * r), 3, 9, func(u: float, w: float) -> Color: return c.darkened(0.45 if w > 0.95 or u in [0.0, 1.0] else 0.22 if w < 0.05 else 0.0), MB.WOOD, Vector2(0.11, 0.9), Vector3(0, 0.42, 0))
	for i in 5: var x0 := -0.226 + i * 0.0904; var x1 := x0 + 0.088; var c := col.darkened(m.r(0.05, 0.28)); m.sheet(func(u: float, w: float) -> Vector3: var x := lerpf(x0, x1, u); return Vector3(x, 0.802, lerpf(-1, 1, w) * sqrt(maxf(0.0515 - x * x, 0.0004))), 2, 1, c, MB.WOOD, Vector2(0.09, 0.4))
	for y: float in [0.055, 0.225, 0.615, 0.785]:
		var r: float = R.call(y) + 0.007; hoop(m, Vector3(0, y, 0), r, 0.042, IRON.lerp(RUST, m.r(0.1, 0.7)), 20); var a := m.r(0, TAU)
		for k in 2: pip(m, Vector3(cos(a + k * 0.09) * r, y, sin(a + k * 0.09) * r), Vector3(cos(a), 0, sin(a)), 0.010, BRIGHT)
	m.tube([Vector3(0.31, 0.44, 0), Vector3(0.338, 0.44, 0)], [0.022, 0.018], col.darkened(0.35), MB.WOOD, 7); m.at = base

static func sack(m: MB, p: Vector3, s := 1.0, open := false) -> void:
	var L := [[.13, 0.0], [.23, .012], [.27, .08], [.275, .16], [.25, .27], [.19, .37], [.10, .45], [.052, .50], [.050, .52], [.085, .56], [.125, .62], [.115, .625], [.04, .54]] if not open else [[.14, 0.0], [.22, .012], [.25, .08], [.255, .18], [.24, .30], [.225, .38], [.235, .42], [.25, .40], [.255, .385], [.245, .425], [.215, .43], [.205, .37]]
	var n := L.size() - 1; var a0 := m.r(0, TAU); var b0 := m.r(0, TAU); var c := m.shade(Color("a08a63").lerp(Color("8b7a62"), m.r(0, 1)), 0.08); var lean := Vector3(cos(a0), 0, sin(a0)) * 0.05
	shell(m, func(u: float, w: float) -> Vector3: var q: Array = L[roundi(w * n)]; var a := u * TAU; var y: float = q[1]; var neck := smoothstep(0.24, 0.50, y) * (0.3 if open else 1.0); var r: float = q[0] * (1 + 0.055 * sin(a * 2 + a0) + 0.03 * sin(a * 5 + b0 + y * 9) + neck * 0.20 * sin(a * 9 + b0)); return p + (Vector3(cos(a) * r, y + 0.012 * neck * sin(a * 4), sin(a) * r) + lean * y * y * 3) * s, 27, n, func(_u: float, w: float) -> Color: return c.darkened(0.30 if w < 0.10 else 0.5 if w > 0.97 else 0.0), MB.CLOTH, Vector2(1.7, 0.8) * s, p + Vector3(0, 0.2, 0) * s)
	if open: 
		turned(m, p, [Vector2(0.21, 0.375) * s, Vector2(0.14, 0.415) * s, Vector2(0.06, 0.44) * s, Vector2(0.002, 0.445) * s], Color("b8954f"), MB.STRAW, 14, 0.05)
		for i in 10: var a := m.r(0, TAU); var q := m.r(0.03, 0.17) * s; rock(m, p + Vector3(cos(a) * q, 0.425 * s, sin(a) * q), Vector3.ONE * 0.016, Color("c7a55c"), 0, MB.LEATHER)
	else:
		for k in 2: var y := 0.500 + k * 0.018; cord(m, range(10).map(func(i): var a: float = TAU * i / 9.0; return p + (Vector3(cos(a) * .060, y, sin(a) * .060) + lean * y * y * 3) * s), 0.010 * s)
		var o := p + (Vector3(cos(b0) * .06, .505, sin(b0) * .06) + lean * 0.76) * s; cord(m, [o, o + Vector3(cos(b0) * .07, -.03, sin(b0) * .07) * s, o + Vector3(cos(b0) * .10, -.13, sin(b0) * .10) * s], 0.008 * s)
	var pt := a0 + 2.0; plate(m, T(p + Vector3(sin(pt) * .262, .17, cos(pt) * .262) * s, Vector3(-0.12, pt, m.r(-0.3, 0.3))), [Vector2(-.05, -.045) * s, Vector2(.05, -.05) * s, Vector2(.045, .045) * s, Vector2(-.05, .05) * s], 0.012, c.darkened(0.22), MB.CLOTH)

static func bucket(m: MB, p: Vector3, s := 1.0) -> void:
	var c := wood(m); turned(m, p, [Vector2(.10, 0) * s, Vector2(.105, .005) * s, Vector2(.135, .25) * s, Vector2(.135, .26) * s, Vector2(.120, .26) * s, Vector2(.112, .17) * s], c, MB.WOOD, 12); turned(m, p, [Vector2(.114, .19) * s, Vector2(.002, .191) * s], Color("2c4a4c"), MB.METAL, 12)
	hoop(m, p + Vector3(0, .06, 0) * s, .117 * s, .022 * s, IRON, 12); hoop(m, p + Vector3(0, .20, 0) * s, .134 * s, .022 * s, IRON, 12); cord(m, range(7).map(func(i): var t: float = i / 6.0 * PI; return p + Vector3(cos(t) * .135, .245 + sin(t) * .05, sin(t) * .11) * s), 0.008 * s)

static func bale(m: MB, t: Transform3D, L: float, r: float, col: Color) -> void:      # cloth rolled up and corded; along its x
	var c := m.shade(col); shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; var q := r * (1.0 - 0.06 * absf(sin(w * PI * 3)) + 0.02 * sin(a * 4)); return t * Vector3((w - 0.5) * L, sin(a) * q * 0.92, cos(a) * q), 14, 8, c, MB.CLOTH, Vector2(TAU * r, L), t.origin)
	for sg: float in [-1.0, 1.0]:
		shell(m, func(u: float, w: float) -> Vector3: var a := u * TAU; return t * Vector3(sg * (L / 2 - 0.012 * w), sin(a) * r * 0.92 * (1 - w), cos(a) * r * (1 - w)), 14, 5, func(_u: float, w: float) -> Color: return c.darkened(0.45 if int(w * 5 + 0.5) % 2 else 0.1), MB.CLOTH, Vector2(0.3, 0.2), t.origin)
		cord(m, range(11).map(func(i): var a: float = TAU * i / 10.0; return t * Vector3(sg * L / 6 * 1.0, sin(a) * r * 0.93, cos(a) * r * 1.01)), 0.009)

static func goods(s: int) -> MB:      # within x -0.77 to 0.77, z -0.45 to 0.69
	var m := MB.new(s)
	match s % 3:
		0: crate(m, Vector3(-0.40, 0, -0.04), 0.70, 0.12); crate(m, Vector3(-0.36, 0.72, -0.06), 0.48, -0.3); barrel(m, Vector3(0.40, 0, -0.06)); sack(m, Vector3(0.06, 0, 0.44), 0.85); sack(m, Vector3(0.50, 0, 0.46), 0.70, true)
		1:
			crate(m, Vector3(-0.42, 0, 0.02), 0.62, -0.10, true); crate(m, Vector3(0.36, 0, -0.10), 0.66, 0.16); bale(m, T(Vector3(0.35, 0.79, -0.18), Vector3(0, 0.16, 0)), 0.60, 0.11, Color("7a3f35")); bale(m, T(Vector3(0.37, 0.79, 0.06), Vector3(0, 0.10, 0)), 0.56, 0.11, Color("51657a")); bale(m, T(Vector3(0.36, 0.97, -0.06), Vector3(0, 0.2, 0)), 0.55, 0.10, Color("8f8255"))
			for i in 4: jar(m, Vector3(-0.56 + 0.27 * (i % 2), 0.44, -0.10 + 0.25 * (i / 2)), 0.85, [Color("a5603c"), Color("566b6b"), Color("8d7a55"), Color("6f4a3a")][i])
			sack(m, Vector3(-0.02, 0, 0.47), 0.72); coil(m, Vector3(0.47, 0, 0.47), 0.15, 4)
		2:
			crate(m, Vector3(-0.44, 0, -0.10), 0.56, 0.05); crate(m, Vector3(0.16, 0, -0.14), 0.52, -0.12); crate(m, Vector3(-0.14, 0.565, -0.12), 0.50, 0.22); barrel(m, Vector3(0.58, 0, 0.12), 0.62, Props.OLD); bucket(m, Vector3(-0.30, 0, 0.40)); sack(m, Vector3(0.14, 0, 0.44), 0.78); m.board(Vector3(-0.72, 0.02, 0.32), Vector3(-0.60, 1.05, 0.20), 0.15, 0.03, wood(m, 0.8), Vector3.FORWARD); m.board(Vector3(-0.60, 0.02, 0.36), Vector3(-0.50, 0.92, 0.20), 0.13, 0.03, wood(m, 0.8), Vector3.FORWARD)
	m.at = T(Vector3(0, 0, 0.10)); foot(m, 0.74, 0.54, 7, 5); m.at = Transform3D.IDENTITY; return m

static func barrels(s: int) -> MB:      # within x -0.57 to 0.73, z -0.35 to 0.65
	var m := MB.new(s)
	match s % 3:
		0: barrel(m, Vector3(-0.27, 0, 0)); barrel(m, Vector3(0.38, 0, -0.06), 0.92, Props.OLD); sack(m, Vector3(0.10, 0, 0.42), 0.82); sack(m, Vector3(0.52, 0, 0.42), 0.68, true)
		1:      # one lies on its chocks and is tapped into a bucket
			barrel(m, Vector3(-0.27, 0, 0.02)); m.at = T(Vector3(0.36, 0.42, -0.36), Vector3(PI / 2, 0, 0)); barrel(m, V, 0.95, Props.OLD); m.at = Transform3D.IDENTITY
			for z: float in [-0.18, 0.24]: m.box(T(Vector3(0.36, 0.05, z)), Vector3(0.62, 0.11, 0.10), wood(m, 0.7)); for sg: float in [-1.0, 1.0]: m.box(T(Vector3(0.36 + sg * 0.22, 0.14, z), Vector3(0, 0, sg * 0.7)), Vector3(0.18, 0.09, 0.09), wood(m, 0.7))
			m.tube([Vector3(0.36, 0.26, 0.40), Vector3(0.36, 0.25, 0.51)], [0.022, 0.018], CUT, MB.WOOD, 7); m.tube([Vector3(0.36, 0.24, 0.475), Vector3(0.36, 0.33, 0.475)], [0.012, 0.018], CUT, MB.WOOD, 6); bucket(m, Vector3(0.36, 0, 0.54), 0.8); sack(m, Vector3(-0.22, 0, 0.47), 0.66)
		2: barrel(m, Vector3(-0.27, 0, -0.02), 0.96, Props.OLD); barrel(m, Vector3(0.38, 0, -0.04)); barrel(m, Vector3(-0.24, 0.79, 0.0), 0.55); coil(m, Vector3(0.36, 0.84, -0.03), 0.15, 3); bucket(m, Vector3(0.08, 0, 0.44)); sack(m, Vector3(0.50, 0, 0.45), 0.75)
	m.at = T(Vector3(0.08, 0, 0.15)); foot(m, 0.62, 0.48, 6, 5); m.at = Transform3D.IDENTITY; return m

# ---------------------------------------------------------------- the smith and the fire
static func shoe(m: MB, t: Transform3D, r: float, col: Color) -> void: m.tube(range(10).map(func(i): var a: float = lerpf(-0.65, PI + 0.65, i / 9.0); return t * Vector3(cos(a) * r * 0.86, sin(a) * r, 0)), range(10).map(func(_i): return Vector2(0.020, 0.010)), col, MB.METAL, 6, 0.0, t.basis.x)
static func anvil(s: int) -> MB:
	var m := MB.new(s); var k := s % 3; trunk(m, Vector3(0, -0.08, 0), Vector3(0, 0.475, 0), 0.31, 0.262, Props.BARKC, MB.BARK, 16, 0.05); ends(m, Vector3(0, 0.474, 0), Vector3.UP, 0.262, CUT.darkened(0.12), 16); hoop(m, Vector3(0, 0.40, 0), 0.287, 0.045, IRON.lerp(RUST, 0.5), 18, 0.02)
	for i in 3: var a := i * 2.1 + 0.4; var x := Vector3(cos(a), 0, sin(a)); rock(m, x * 0.30 + Vector3(0, 0.02, 0), Vector3(0.07, 0.06, 0.06), Props.DARKS)
	block(m, V, [[.485, .172, .112, 0], [.515, .172, .112, 0], [.535, .155, .100, 0], [.565, .092, .070, 0], [.60, .072, .056, 0], [.64, .080, .060, 0], [.675, .115, .070, .01], [.700, .190, .080, .035], [.715, .215, .083, .040], [.785, .218, .083, .042]], IRON, MB.METAL)
	m.box(T(Vector3(0.042, 0.794, 0)), Vector3(0.432, 0.022, 0.166), BRIGHT, MB.METAL, 0.006); m.tube([Vector3(-0.16, 0.742, 0), Vector3(-0.24, 0.752, 0), Vector3(-0.32, 0.768, 0), Vector3(-0.39, 0.785, 0), Vector3(-0.445, 0.800, 0)], [Vector2(.055, .072), Vector2(.047, .060), Vector2(.034, .044), Vector2(.020, .025), Vector2(.007, .008)], [IRON, IRON.lightened(0.05), BRIGHT.darkened(0.25), BRIGHT.darkened(0.1), BRIGHT], MB.METAL, 10, 0.0, Vector3.UP)
	m.box(T(Vector3(0.215, 0.8045, 0.03)), Vector3(0.026, 0.004, 0.026), COAL, MB.LEATHER); for sg: float in [-1.0, 1.0]: pip(m, Vector3(sg * 0.14, 0.518, 0.085), Vector3.UP, 0.016, BRIGHT)
	var y := 0.806; var hammer := func(t: Transform3D) -> void: m.tube([t * Vector3(-0.02, 0, 0), t * Vector3(0.17, 0, 0), t * Vector3(0.34, 0, 0)], [0.012, 0.014, 0.018], Props.OAK, MB.WOOD, 7); m.box(t * T(V), Vector3(0.048, 0.050, 0.135), IRON, MB.METAL, 0.010); m.box(t * T(Vector3(0, 0, 0.071)), Vector3(0.040, 0.042, 0.012), BRIGHT, MB.METAL, 0.004)
	match k:
		0: hammer.call(T(Vector3(-0.06, y + 0.026, -0.01), Vector3(0, -0.35, 0))); shoe(m, T(Vector3(0.09, 0.27, 0.300), Vector3(-0.08, 0.3, 0.1)), 0.058, IRON.lerp(RUST, 0.3))
		1:      # a shoe still red from the fire, held by the tongs
			shoe(m, T(Vector3(-0.02, y + 0.012, 0.0), Vector3(-PI / 2, 0, 0.5)), 0.060, glow(Color("ff5a1e"), 0.55)); hammer.call(T(Vector3(0.19, 0.525, 0.16), Vector3(0, 1.9, 0)))
			for sg: float in [-1.0, 1.0]: m.tube([Vector3(0.03, y + 0.016, 0.02 * sg), Vector3(0.12, y + 0.022, 0.008 * sg), Vector3(0.20, y + 0.028, -0.014 * sg), Vector3(0.44, y + 0.012, -0.045 * sg)], [0.008, 0.012, 0.010, 0.008], IRON, MB.METAL, 5)
		2:      # a blade being straightened
			plate(m, T(Vector3(0.05, y + 0.008, 0.01), Vector3(-PI / 2, 0, 0.12)), [Vector2(-0.42, 0), Vector2(-0.34, -0.026), Vector2(0.26, -0.030), Vector2(0.27, -0.010), Vector2(0.40, -0.008), Vector2(0.40, 0.008), Vector2(0.27, 0.010), Vector2(0.26, 0.030), Vector2(-0.34, 0.026)], 0.010, BRIGHT, MB.METAL); hammer.call(T(Vector3(0.05, y + 0.040, 0.04), Vector3(0, 0.9, 0)))
	foot(m, 0.32, 0.32, 4, 6); return m

static func fire(s: int) -> MB:
	var m := MB.new(s); var k := s % 3; turned(m, V, [Vector2(.60, -.03), Vector2(.52, .015), Vector2(.36, .045), Vector2(.18, .070), Vector2(.002, .075)], func(_u: float, w: float) -> Color: return Color("3b3431").lerp(Color("8e8780"), w * 0.8), MB.STONE, 18, 0.05)
	for i in 12: var a := TAU * i / 12 + m.r(-0.08, 0.08); var d := Vector3(cos(a), 0, sin(a)); rock(m, d * 0.625 + Vector3(0, 0.055, 0), Vector3(0.155, 0.14, 0.15) * m.r(0.75, 1.15), Props.GREY.lerp(Props.DARKS, m.r(0, 1)).darkened(m.r(0, 0.25)))
	for i in 7: var a := TAU * i / 7 + 0.3 + m.r(-0.12, 0.12); var d := Vector3(cos(a), 0, sin(a)); var o := d * m.r(0.42, 0.50) + Vector3(0, 0.07, 0); var e := d * 0.04 + Vector3(m.r(-0.05, 0.05), m.r(0.30, 0.42), m.r(-0.05, 0.05)); var r := m.r(0.042, 0.066); trunk(m, o, e, r, r * 0.72, func(_u: float, w: float) -> Color: return Props.DARKW.lerp(COAL, smoothstep(0.15, 0.6, w)), MB.LEATHER, 8, 0.12); ends(m, o, o - e, r * 0.98, CUT.darkened(0.15), 8)
	for i in 2: var a := 1.1 + i * 2.6; var d := Vector3(cos(a), 0, sin(a)); trunk(m, d * 0.36 + Vector3(0, 0.10, 0), d * -0.30 + Vector3(0, 0.12, 0), 0.055, 0.05, func(u: float, w: float) -> Color: return glow(Color("c23a10"), 0.55) if sin(u * 19.0 + w * 14.0) > 0.72 else COAL, MB.LEATHER, 12, 0.12)
	for i in 60: var a := m.r(0, TAU); var q := m.r(0, 0.40); rock(m, Vector3(cos(a) * q, 0.07 + m.r(0, 0.03), sin(a) * q), Vector3.ONE * m.r(0.025, 0.055), COAL if i % 4 == 0 else glow(Color("ff5212").lerp(Color("ffa030"), m.r(0, 0.6)), m.r(0.3, 0.9)), 0)
	match k:
		0:      # a pot on three legs of wood
			for i in 3: var a := TAU * i / 3 + 0.5; var d := Vector3(cos(a), 0, sin(a)); trunk(m, d * 0.80 + Vector3(0, -0.05, 0), d * -0.07 + Vector3(0, 1.62, 0), 0.030, 0.020, wood(m, 0.7), MB.WOOD, 6, 0.10, 0.008)
			for y: float in [1.44, 1.465, 1.49]: cord(m, range(9).map(func(i): var a: float = TAU * i / 8.0; return Vector3(cos(a) * 0.056, y + 0.01 * sin(a), sin(a) * 0.056)), 0.012)
			for i in 6: m.tube(range(7).map(func(j): var a: float = TAU * j / 6.0; var q := Vector3(cos(a) * 0.013, sin(a) * 0.034, 0); return Vector3(0, 1.40 - i * 0.052, 0) + (q if i % 2 else Vector3(0, q.y, q.x))), range(7).map(func(_j): return 0.005), IRON, MB.METAL, 4, 0.0, V, false)
			turned(m, Vector3(0, 0.74, 0), [Vector2(.02, 0), Vector2(.10, .012), Vector2(.17, .06), Vector2(.205, .14), Vector2(.195, .215), Vector2(.180, .245), Vector2(.182, .262), Vector2(.212, .280), Vector2(.212, .290), Vector2(.186, .288), Vector2(.170, .24)], Color("2c2c30"), MB.METAL, 18); turned(m, Vector3(0, 0.74, 0), [Vector2(.180, .235), Vector2(.09, .240), Vector2(.002, .242)], Color("7a4a26"), MB.SKIN, 14)
			for i in 5: var a := m.r(0, TAU); rock(m, Vector3(cos(a) * 0.10, 0.982, sin(a) * 0.10), Vector3(0.03, 0.014, 0.026), Color("b8743a") if i % 2 else Color("6d8040"), 0, MB.LEATHER)
			m.tube(range(9).map(func(i): var t: float = PI * i / 8.0; return Vector3(cos(t) * 0.205, 1.00 + sin(t) * 0.105, 0)), range(9).map(func(_i): return 0.007), IRON, MB.METAL, 5); m.tube([Vector3(0.03, 0.93, 0.08), Vector3(0.10, 1.12, 0.17), Vector3(0.13, 1.20, 0.20)], [0.010, 0.010, 0.013], Props.OAK, MB.WOOD, 5)
		1:      # three fish on a spit between two forks
			for sg: float in [-1.0, 1.0]: trunk(m, Vector3(sg * 0.70, -0.06, 0), Vector3(sg * 0.68, 0.84, 0), 0.028, 0.022, wood(m, 0.6), MB.BARK, 7, 0.10, 0.006); for z: float in [-1.0, 1.0]: m.tube([Vector3(sg * 0.68, 0.80, 0), Vector3(sg * 0.68, 0.87, z * 0.030), Vector3(sg * 0.68, 0.96, z * 0.055)], [0.018, 0.015, 0.010], Props.BARKC, MB.BARK, 6)
			m.tube([Vector3(-0.84, 0.865, 0), Vector3(0, 0.855, 0), Vector3(0.80, 0.870, 0)], [0.013, 0.014, 0.012], wood(m, 0.3), MB.WOOD, 6)
			for i in 3: Shore.fish(m, T(Vector3(-0.32 + i * 0.32, 0.855, 0), Vector3(m.r(-0.3, 0.3), 0, 0)), 0.27, Color("a8703a").darkened(m.r(0, 0.3)))
		2:      # a kettle on an iron crook
			m.tube([Vector3(-0.70, -0.08, -0.10), Vector3(-0.70, 0.70, -0.10), Vector3(-0.68, 1.12, -0.10), Vector3(-0.58, 1.30, -0.085), Vector3(-0.40, 1.34, -0.06), Vector3(-0.02, 1.27, 0), Vector3(0.02, 1.22, 0), Vector3(0.0, 1.185, 0), Vector3(-0.03, 1.20, 0)], [0.018, 0.017, 0.016, 0.015, 0.014, 0.011, 0.009, 0.008, 0.005], IRON.lerp(RUST, 0.35), MB.METAL, 7)
			m.tube(range(9).map(func(i): var t: float = PI * i / 8.0; return Vector3(cos(t) * 0.115, 1.02 + sin(t) * 0.165, 0)), range(9).map(func(_i): return 0.007), IRON, MB.METAL, 5)
			turned(m, Vector3(0, 0.78, 0), [Vector2(.02, 0), Vector2(.12, .008), Vector2(.155, .05), Vector2(.150, .13), Vector2(.115, .20), Vector2(.085, .225), Vector2(.092, .235), Vector2(.060, .255), Vector2(.018, .270), Vector2(.014, .285), Vector2(.022, .300), Vector2(.002, .312)], Color("6b4632"), MB.METAL, 16); m.tube([Vector3(0.12, 0.87, 0), Vector3(0.20, 0.92, 0), Vector3(0.235, 1.01, 0)], [0.030, 0.020, 0.013], Color("6b4632"), MB.METAL, 7)
	return m

# ---------------------------------------------------------------- to sit on, to drink from
static func half_log(m: MB, L: float, r: float, y: float) -> void:      # along x; its flat side up at y
	var c := wood(m, 0.45); var low := func(u: float, w: float) -> Vector3: var a := PI + u * PI; var q := r * (1 + 0.05 * sin(a * 6 + w * 3) + 0.03 * sin(w * 11)); return Vector3((w - 0.5) * L, y - 0.012 + sin(a) * q * 0.95, cos(a) * q)
	shell(m, low, 12, 7, Props.BARKC, MB.BARK, Vector2(PI * r, L), Vector3(0, y, 0)); shell(m, func(u: float, w: float) -> Vector3: var z := lerpf(-1, 1, u); return Vector3((w - 0.5) * L, y - 0.012 * pow(absf(z), 6.0) - 0.006 * absf(sin(w * 9 + u * 4)), z * r * 1.0), 8, 8, c, MB.WOOD, Vector2(r * 2, L), Vector3(0, y - r, 0))
	for sg: float in [-1.0, 1.0]: shell(m, func(u: float, w: float) -> Vector3: var a := PI + u * PI; return Vector3(sg * (L / 2 + 0.004 * w), y - 0.010 + sin(a) * r * 0.95 * (1 - w), cos(a) * r * (1 - w)), 12, 5, func(_u: float, w: float) -> Color: return CUT.darkened(0.45 if w < 0.1 else 0.05 if int(w * 5 + 0.5) % 2 else 0.24), MB.WOOD, Vector2(0.2, 0.1), Vector3(0, y - r / 2, 0))
static func bench(s: int) -> MB:      # its seat 0.43 high
	var m := MB.new(s)
	match s % 3:
		0: half_log(m, 1.52, 0.185, 0.43); for x: float in [-0.48, 0.48]: trunk(m, Vector3(x, -0.05, -0.17), Vector3(x + m.r(-0.03, 0.03), 0.16, 0.19), 0.10, 0.10, Props.BARKC.darkened(0.1), MB.BARK, 10); trunk(m, Vector3(x, 0.10, -0.21), Vector3(x, 0.10, 0.21), 0.115, 0.11, Props.BARKC.darkened(0.1), MB.BARK, 10); ends(m, Vector3(x, 0.10, 0.21), Vector3.BACK, 0.108, CUT.darkened(0.15), 10); ends(m, Vector3(x, 0.10, -0.21), Vector3.FORWARD, 0.108, CUT.darkened(0.15), 10)
		1:      # two worn planks on four splayed legs
			for z: float in [-0.092, 0.092]: m.box(T(Vector3(m.r(-0.01, 0.01), 0.408, z), Vector3(0, m.r(-0.006, 0.006), m.r(-0.004, 0.004))), Vector3(1.50, 0.044, 0.176), wood(m, 0.5), MB.WOOD, 0.012)
			for x: float in [-0.55, 0.55]:
				m.box(T(Vector3(x, 0.362, 0)), Vector3(0.085, 0.052, 0.33), wood(m, 0.7), MB.WOOD, 0.010)
				for z: float in [-1.0, 1.0]: trunk(m, Vector3(x * 1.10, -0.04, z * 0.185), Vector3(x * 0.99, 0.36, z * 0.115), 0.028, 0.033, wood(m, 0.7), MB.WOOD, 7, 0.08); pip(m, Vector3(x, 0.431, z * 0.092), Vector3.UP, 0.013, IRON.lerp(RUST, 0.5))
			trunk(m, Vector3(-0.56, 0.17, 0), Vector3(0.56, 0.17, 0), 0.020, 0.020, wood(m, 0.8), MB.WOOD, 6); for x: float in [-0.57, 0.57]: trunk(m, Vector3(x, 0.17, -0.155), Vector3(x, 0.17, 0.155), 0.020, 0.020, wood(m, 0.8), MB.WOOD, 6)
		2:      # one thick slab over two flat stones, its bark still on the edges
			var c := wood(m, 0.65); block(m, V, [[.335, .73, .17, 0], [.345, .755, .195, 0], [.415, .765, .205, .005], [.430, .75, .195, .005]], c, MB.WOOD, 28, 0.32); turned(m, Vector3(0.2, 0.4305, 0.03), [Vector2(.020, 0), Vector2(.002, .001)], c.darkened(0.55), MB.WOOD, 8); for sg: float in [-1.0, 1.0]: m.tube([Vector3(-0.70, 0.385, sg * 0.198), Vector3(0, 0.385, sg * 0.204), Vector3(0.71, 0.385, sg * 0.198)], [Vector2(.030, .014), Vector2(.034, .014), Vector2(.030, .014)], Props.BARKC, MB.BARK, 6, 0.2, Vector3.UP)
			m.sheet(func(u: float, w: float) -> Vector3: var x := lerpf(-1, 1, u); var z := lerpf(-1, 1, w); return Vector3(x * 0.735, 0.432, z * 0.185), 2, 2, c, MB.WOOD, Vector2(1.5, 0.4))
			for x: float in [-0.45, 0.46]: rock(m, Vector3(x, 0.08, 0), Vector3(0.20, 0.17, 0.22), Props.DARKS); rock(m, Vector3(x + m.r(-0.03, 0.03), 0.27, 0), Vector3(0.18, 0.09, 0.19), Props.GREY)
	foot(m, 0.62, 0.20, 6, 5); return m

static func chair(s: int) -> MB:      # of split oak, a little crooked, its seat 0.44 high; he sits looking to +z
	var m := MB.new(s); var k := s % 3; var c := wood(m, 0.35)
	for x: float in [-0.19, 0.19]:
		m.tube([Vector3(x * 1.08, -0.04, 0.19), Vector3(x * 1.05, 0.12, 0.185), Vector3(x, 0.40, 0.17), Vector3(x, 0.435 if k != 2 else 0.47, 0.17)], [0.022, 0.028, 0.030, 0.026], c.darkened(0.12), MB.WOOD, 8, 0.05)
		m.tube([Vector3(x * 1.08, -0.04, -0.21), Vector3(x, 0.42, -0.17), Vector3(x * 0.98, 0.74, -0.21), Vector3(x * 0.96, 1.0, -0.27), Vector3(x * 0.96, 1.035, -0.278)], [0.024, 0.032, 0.026, 0.021, 0.010], c.darkened(0.12), MB.WOOD, 8, 0.05)
		for y: float in [0.13, 0.27]: m.tube([Vector3(x, y, -0.19), Vector3(x, y - 0.01, 0), Vector3(x, y - 0.01, 0.18)], [0.012, 0.016, 0.012], c.darkened(0.2), MB.WOOD, 6)
		for y: float in [0.36]: m.box(T(Vector3(x, y + 0.02, 0)), Vector3(0.026, 0.055, 0.34), c.darkened(0.16), MB.WOOD, 0.006)
	for z: float in [-0.175, 0.175]: m.box(T(Vector3(0, 0.38, z)), Vector3(0.36, 0.055, 0.026), c.darkened(0.16), MB.WOOD, 0.006)
	m.tube([Vector3(-0.19, 0.20, 0.18), Vector3(0, 0.195, 0.18), Vector3(0.19, 0.19, 0.18)], [0.012, 0.017, 0.012], c.darkened(0.2), MB.WOOD, 6)
	if k == 2:      # a seat of plaited rushes
		for q in 4: var t := T(Vector3(0, 0.425, 0), Vector3(0, PI / 2 * q, 0)); m.sheet(func(u: float, w: float) -> Vector3: var z := lerpf(0.015, 0.205, w); return t * Vector3(lerpf(-1, 1, u) * z, 0.010 + 0.006 * sin(w * PI * 9) - 0.012 * (1 - w), z), 6, 12, Color("a8935e").darkened(0.12 * (q % 2)), MB.STRAW, Vector2(0.4, 0.2))
	else:
		for i in 3: m.box(T(Vector3((i - 1) * 0.142, 0.425, 0.0), Vector3(m.r(-0.01, 0.01), m.r(-0.015, 0.015), 0)), Vector3(0.138, 0.032, 0.43 + m.r(-0.012, 0.012)), m.shade(c, 0.10), MB.WOOD, 0.009); for z: float in [-0.17, 0.17]: pip(m, Vector3((i - 1) * 0.142 + 0.03, 0.4415, z), Vector3.UP, 0.009)
	if k == 1:      # a back of one board, a heart cut into it
		plate(m, Transform3D(Basis.from_euler(Vector3(-0.17, 0, 0)), Vector3(0, 0.76, -0.217)), [Vector2(-0.17, -0.20), Vector2(0.17, -0.20), Vector2(0.175, 0.14), Vector2(0.13, 0.21), Vector2(0.05, 0.255), Vector2(-0.05, 0.255), Vector2(-0.13, 0.21), Vector2(-0.175, 0.14)], 0.022, c)
		plate(m, Transform3D(Basis.from_euler(Vector3(-0.17, 0, 0)), Vector3(0, 0.80, -0.223)), [Vector2(0, -0.055), Vector2(0.045, 0.0), Vector2(0.042, 0.032), Vector2(0.02, 0.042), Vector2(0, 0.026), Vector2(-0.02, 0.042), Vector2(-0.042, 0.032), Vector2(-0.045, 0.0)], 0.028, Color("2a1f16"), MB.LEATHER)
	elif k == 2:
		for y: float in [0.56, 0.95]: m.box(T(Vector3(0, y, -0.185 - (y - 0.6) * 0.18), Vector3(-0.16, 0, 0)), Vector3(0.38, 0.045 if y < 0.9 else 0.085, 0.024), c, MB.WOOD, 0.008)
		for i in 4: var x := (i - 1.5) * 0.085; m.tube([Vector3(x, 0.57, -0.180), Vector3(x, 0.74, -0.211), Vector3(x, 0.93, -0.245)], [0.009, 0.015, 0.009], c.darkened(0.08), MB.WOOD, 6)
	else: for y: float in [0.62, 0.78, 0.92]: m.box(T(Vector3(0, y, -0.19 - (y - 0.6) * 0.16), Vector3(-0.14, 0, m.r(-0.02, 0.02))), Vector3(0.40, 0.075 if y < 0.9 else 0.10, 0.020), m.shade(c, 0.10), MB.WOOD, 0.008)
	return m

static func trough(s: int) -> MB:
	var m := MB.new(s); var pool := func(x: float, z: float, y: float) -> void: m.box(T(Vector3(0, y - 0.01, 0)), Vector3(x, 0.02, z), Color("2c4a4c"), MB.METAL, 0.002); for i in 4: var a := m.r(0, TAU); var p := Vector3(m.r(-0.4, 0.4) * x, y + 0.004, m.r(-0.36, 0.36) * z); var d := Vector3(cos(a), 0, sin(a)) * 0.035; var e := d.cross(Vector3.UP) * 0.5; m.face([p - d, p + e, p + d, p - e], Vector3.UP, m.shade(Props.PAL[1 + i % 2]), MB.LEATHER)
	match s % 3:
		0:
			for z: float in [-0.225, 0.225]: for i in 2: m.box(T(Vector3(0, 0.20 + i * 0.196, z + signf(z) * 0.008 * i), Vector3(signf(z) * 0.05, 0, m.r(-0.005, 0.005))), Vector3(1.10, 0.19, 0.045), wood(m, 0.55), MB.WOOD, 0.010)
			for x: float in [-0.50, 0.50]:
				plate(m, T(Vector3(x, 0.27, 0), Vector3(0, PI / 2, 0)), [Vector2(-0.245, 0.22), Vector2(-0.20, -0.16), Vector2(-0.235, -0.30), Vector2(-0.12, -0.30), Vector2(-0.08, -0.20), Vector2(0.08, -0.20), Vector2(0.12, -0.30), Vector2(0.235, -0.30), Vector2(0.20, -0.16), Vector2(0.245, 0.22), Vector2(0, 0.24)], 0.050, wood(m, 0.7))
				for z: float in [-1.0, 1.0]: for y: float in [0.16, 0.24, 0.36, 0.44]: pip(m, Vector3(x, y, z * 0.254), Vector3(0, 0, z), 0.012, IRON.lerp(RUST, 0.6))
			for x: float in [-0.18, 0.20]: for z: float in [-1.0, 1.0]: m.box(T(Vector3(x, 0.29, z * 0.256), Vector3(z * 0.05, 0, 0)), Vector3(0.04, 0.40, 0.010), IRON.lerp(RUST, 0.5), MB.METAL, 0.003)
			m.box(T(Vector3(0, 0.12, 0)), Vector3(1.0, 0.04, 0.42), Props.DARKW); pool.call(0.98, 0.41, 0.41)
		1:      # a trunk hollowed out by fire and adze
			var r := 0.225; var ring := func(u: float, w: float) -> Vector3: var a := PI * 0.92 + u * PI * 1.16; var q := r * (1 + 0.05 * sin(a * 6 + w * 3)); return Vector3((w - 0.5) * 1.12, 0.40 + sin(a) * q * 1.05, cos(a) * q)
			shell(m, ring, 14, 7, Props.BARKC, MB.BARK, Vector2(0.8, 1.1), Vector3(0, 0.40, 0)); m.sheet(func(u: float, w: float) -> Vector3: var a := PI * 0.94 + u * PI * 1.12; return Vector3((w - 0.5) * 1.06, 0.42 + sin(a) * 0.185, cos(a) * 0.185), 12, 6, wood(m, 0.3).darkened(0.3), MB.WOOD, Vector2(0.6, 1.1))
			for sg: float in [-1.0, 1.0]:
				shell(m, func(u: float, w: float) -> Vector3: var a := PI * 0.90 + u * PI * 1.20; return Vector3(sg * (0.56 + 0.004 * w), 0.40 + sin(a) * r * 1.05 * (1 - w), cos(a) * r * (1 - w)), 14, 5, func(_u: float, w: float) -> Color: return CUT.darkened(0.45 if w < 0.1 else 0.10 if int(w * 5 + 0.5) % 2 else 0.28), MB.WOOD, Vector2(0.2, 0.1), Vector3(0, 0.40, 0)); m.box(T(Vector3(sg * 0.535, 0.37, 0)), Vector3(0.05, 0.10, 0.36), CUT.darkened(0.3)); m.tube([Vector3(-0.56, 0.46, sg * 0.205), Vector3(0, 0.462, sg * 0.207), Vector3(0.56, 0.46, sg * 0.205)], [Vector2(.020, .024), Vector2(.022, .024), Vector2(.020, .024)], CUT.darkened(0.2), MB.WOOD, 6, 0.1, Vector3.UP)
				trunk(m, Vector3(sg * 0.33, 0.09, -0.24), Vector3(sg * 0.33, 0.09, 0.24), 0.10, 0.095, Props.BARKC.darkened(0.15), MB.BARK, 10); ends(m, Vector3(sg * 0.33, 0.09, 0.24), Vector3.BACK, 0.094, CUT.darkened(0.2), 10); ends(m, Vector3(sg * 0.33, 0.09, -0.24), Vector3.FORWARD, 0.094, CUT.darkened(0.2), 10)
			pool.call(1.03, 0.35, 0.42)
		2:      # cut from one stone
			block(m, V, [[-.06, .54, .245, 0], [.05, .545, .25, 0], [.07, .52, .235, 0], [.36, .535, .245, 0], [.38, .55, .255, 0], [.455, .55, .255, 0], [.47, .535, .245, 0], [.47, .475, .185, 0], [.455, .465, .175, 0], [.36, .455, .170, 0]], Props.DARKS.lerp(Props.GREY, 0.35), MB.STONE, 40, 0.16); pool.call(0.92, 0.35, 0.42)
			for i in 3: rock(m, Vector3(-0.40 + i * 0.40, 0.02, 0.25 + m.r(-0.02, 0.02)), Vector3(0.06, 0.05, 0.05), Props.DARKS)
			for i in 4: rock(m, Vector3([-0.53, 0.53, -0.20, 0.36][i], [0.46, 0.05, 0.47, 0.47][i], [0.22, 0.22, 0.225, -0.225][i]), Vector3(0.055, 0.035, 0.040), Props.DARKS)      # chipped corners
	foot(m, 0.56, 0.27, 7, 6); return m

# ---------------------------------------------------------------- along the way
static func lantern(s: int, ghost := false) -> MB:   # the arm reaches to +x
	var m := MB.new(s); var k := s % 3; var c := wood(m, 0.65); var p := Vector3(0.6, 1.98, 0)
	m.tube([Vector3(0, -0.25, 0), Vector3(0.01, 0.25, 0.0), Vector3(0.02, 0.8, 0.01), Vector3(-0.01, 1.3, 0.005), Vector3(-0.03, 1.7, 0), Vector3(0.0, 2.2, 0), Vector3(0.02, 2.53, 0), Vector3(0.02, 2.58, 0)], [0.098, 0.086, 0.074, 0.070, 0.066, 0.060, 0.056, 0.036], c, MB.WOOD, 8, 0.06)
	for i in 5: var a := TAU * i / 5 + m.r(-0.2, 0.2); rock(m, Vector3(cos(a) * 0.15, 0.03, sin(a) * 0.15), Vector3(0.11, 0.10, 0.10) * m.r(0.7, 1.2), Props.GREY.lerp(Props.DARKS, m.r(0, 1)))
	if k == 1:      # an arm of wrought iron
		var ir := IRON.lerp(RUST, 0.35); m.tube([Vector3(0.02, 2.40, 0), Vector3(0.35, 2.43, 0), Vector3(0.60, 2.42, 0), Vector3(0.69, 2.45, 0), Vector3(0.71, 2.50, 0), Vector3(0.675, 2.525, 0), Vector3(0.65, 2.50, 0)], [0.016, 0.015, 0.014, 0.012, 0.010, 0.008, 0.006], ir, MB.METAL, 6)
		m.tube(range(12).map(func(i): var t: float = i / 11.0; return Vector3(0.03 + 0.43 * t, 2.02 + 0.40 * pow(t, 0.55), 0)), range(12).map(func(_i): return 0.011), ir, MB.METAL, 5); m.tube(range(12).map(func(i): var a: float = i * 0.62; var r: float = 0.085 * (1 - i / 14.0); return Vector3(0.155 + cos(a) * r, 2.325 + sin(a) * r, 0)), range(12).map(func(_i): return 0.008), ir, MB.METAL, 5); for y: float in [2.02, 2.40]: hoop(m, Vector3(0.012, y, 0), 0.068, 0.045, ir, 10)
	else:
		m.board(Vector3(-0.20, 2.38, 0), Vector3(0.70, 2.44, 0), 0.075, 0.085, c.darkened(0.08)); 
		if k == 0: m.tube([Vector3(0.02, 1.92, 0), Vector3(0.12, 2.12, 0), Vector3(0.26, 2.28, 0), Vector3(0.43, 2.39, 0)], [0.030, 0.034, 0.032, 0.026], c.darkened(0.15), MB.WOOD, 7, 0.06)
		else: for sg: float in [-1.0, 1.0]: m.board(Vector3(0.0, 2.02, sg * 0.05), Vector3(0.36, 2.38, sg * 0.05), 0.050, 0.028, c.darkened(0.12), Vector3.FORWARD)
		for q in [[2.36, 0.0], [2.395, 0.4], [2.43, -0.2]]: cord(m, range(9).map(func(i): var a: float = TAU * i / 8.0; return Vector3(cos(a) * 0.072, q[0] + 0.03 * sin(a + q[1]), sin(a) * 0.072)), 0.012)
		if k == 2: m.box(T(Vector3(0.105, 2.60, 0), Vector3(0, 0, -0.55)), Vector3(0.22, 0.022, 0.24), c.darkened(0.2), MB.WOOD, 0.006); m.box(T(Vector3(-0.065, 2.60, 0), Vector3(0, 0, 0.55)), Vector3(0.22, 0.022, 0.24), c.darkened(0.25), MB.WOOD, 0.006)
	for i in 4: m.tube(range(7).map(func(j): var a: float = TAU * j / 6.0; var q := Vector3(cos(a) * 0.010, sin(a) * 0.027, 0); return p + Vector3(0, 0.415 - i * 0.042, 0) + (q if i % 2 else Vector3(0, q.y, q.x))), range(7).map(func(_j): return 0.0042), IRON, MB.METAL, 4, 0.0, V, false)
	turned(m, p, [Vector2(.010, .272), Vector2(.022, .262), Vector2(.018, .245), Vector2(.050, .225), Vector2(.085, .185), Vector2(.150, .135), Vector2(.152, .122), Vector2(.115, .120)], IRON.lerp(RUST, 0.25), MB.METAL, 6); turned(m, p, [Vector2(.104, -.128), Vector2(.128, -.132), Vector2(.132, -.158), Vector2(.105, -.172), Vector2(.030, -.182), Vector2(.012, -.205), Vector2(.002, -.215)], IRON, MB.METAL, 6)
	for i in 6: var a := TAU * i / 6; var d := Vector3(cos(a), 0, sin(a)) * 0.112; m.tube([p + d + Vector3(0, -0.14, 0), p + d + Vector3(0, 0.13, 0)], [0.008, 0.008], IRON, MB.METAL, 4)
	hoop(m, p + Vector3(0, -0.01, 0), 0.119, 0.012, IRON, 6, 0.006)
	m.tube([p + Vector3(0, -0.13, 0), p + Vector3(0, 0.0, 0), p + Vector3(0, 0.12, 0)], [0.075, 0.092, 0.07], glow(Color("8fe6d2") if ghost else Color("ffa63c"), 0.85), MB.SKIN, 8)
	if ghost: for i in 3: var x := 0.16 + i * 0.13; var L := m.r(0.22, 0.42); m.sheet(func(u: float, w: float) -> Vector3: return Vector3(x + (u - 0.5) * 0.045 * (1 - 0.5 * w), 2.385 + 0.012 * i - w * L, 0.045 + 0.025 * sin(w * 5 + i)), 2, 6, Color("7f8f8c").darkened(0.15 * i), MB.CLOTH, Vector2(0.05, L), Vector3.BACK)
	foot(m, 0.16, 0.16, 4, 3); return m

static func arrow(m: MB, t: Transform3D, L: float, h: float, col: Color, way := 1.0) -> void:      # a board cut to a point, letters burnt in that nobody can read any more
	var j := h * 0.5; plate(m, t, [Vector2(-L / 2 * way, -j), Vector2(-(L / 2 - 0.02) * way, -j * 0.25), Vector2(-(L / 2 + 0.01) * way, j * 0.3), Vector2(-(L / 2 - 0.015) * way, j), Vector2(0, j * 1.02), Vector2((L / 2 - h * 0.45) * way, j), Vector2(L / 2 * way, 0), Vector2((L / 2 - h * 0.45) * way, -j), Vector2(0, -j * 0.98)], 0.036, col)
	var x := -L * 0.30
	while x < L * 0.24: var w := m.r(0.02, 0.05); m.box(t * T(Vector3(x, m.r(-0.05, 0.05) * h, 0.0185), Vector3(0, 0, 1.5)), Vector3(m.r(0.4, 0.55) * h, 0.011, 0.004), col.darkened(0.65), MB.WOOD, 0.001); m.box(t * T(Vector3(x + 0.015, m.r(-0.2, 0.2) * h, 0.0185), Vector3(0, 0, m.r(-1.0, 1.0))), Vector3(m.r(0.2, 0.4) * h, 0.011, 0.004), col.darkened(0.65), MB.WOOD, 0.001); x += w + 0.03
	for sg: float in [-1.0, 1.0]: pip(m, t * Vector3(0.012 * sg, h * 0.28 * sg, 0.019), t.basis.z, 0.014, IRON.lerp(RUST, 0.5))
static func sign_(s: int) -> MB:
	var m := MB.new(s); var k := s % 3; var c := wood(m, 0.6)
	m.tube([Vector3(0, -0.2, 0), Vector3(0.0, 0.3, 0), Vector3(0.015, 0.9, 0), Vector3(0.02, 1.58 if k < 2 else 1.72, 0), Vector3(0.02, 1.62 if k < 2 else 1.77, 0)], [0.080, 0.068, 0.062, 0.055, 0.030], c.darkened(0.15), MB.WOOD, 9, 0.06)
	for i in 5: var a := TAU * i / 5 + 0.4; rock(m, Vector3(cos(a) * 0.14, 0.03, sin(a) * 0.14), Vector3(0.10, 0.09, 0.09) * m.r(0.7, 1.2), Props.GREY.lerp(Props.DARKS, m.r(0, 1)))
	match k:
		0: arrow(m, T(Vector3(0.20, 1.36, 0.075), Vector3(0, 0.05, 0.05)), 1.02, 0.22, c.lightened(0.06)); arrow(m, T(Vector3(-0.14, 1.05, 0.078), Vector3(0, -0.05, -0.06)), 0.84, 0.19, wood(m, 0.8), -1.0)
		1:      # one broad board under its own little roof
			for i in 3: m.box(T(Vector3(0.03 + m.r(-0.01, 0.01), 1.12 + i * 0.142, 0.075), Vector3(0, 0, 0.02)), Vector3(0.86 + m.r(-0.03, 0.03), 0.138, 0.034), wood(m, 0.6), MB.WOOD, 0.008); for sg: float in [-1.0, 1.0]: pip(m, Vector3(0.03 + sg * 0.33, 1.12 + i * 0.142, 0.105), Vector3.BACK, 0.013, IRON.lerp(RUST, 0.5))
			for sg: float in [-1.0, 1.0]: m.box(T(Vector3(0.03 + sg * 0.33, 1.26, 0.050)), Vector3(0.06, 0.44, 0.024), c.darkened(0.2), MB.WOOD, 0.006); m.box(T(Vector3(0.03 + sg * 0.25, 1.60, 0.05), Vector3(0, 0, -sg * 0.36)), Vector3(0.60, 0.028, 0.24), c.darkened(0.18), MB.WOOD, 0.008)
			for r: int in 3: var x := -0.27; while x < 0.30: var w := m.r(0.03, 0.09); m.box(T(Vector3(x + w / 2, 1.125 + r * 0.142 + m.r(-0.01, 0.01), 0.0935)), Vector3(w, 0.013, 0.003), c.darkened(0.7), MB.WOOD, 0.001); x += w + 0.03
		2: arrow(m, T(Vector3(0.17, 1.50, 0.072), Vector3(0, 0.08, -0.07)), 0.80, 0.16, wood(m, 0.4)); arrow(m, T(Vector3(-0.15, 1.28, 0.074), Vector3(0, -0.12, 0.04)), 0.76, 0.17, wood(m, 0.7), -1.0); arrow(m, T(Vector3(0.12, 1.05, 0.076), Vector3(0.05, 0.02, -0.34)), 0.70, 0.16, wood(m, 0.9)); cord(m, range(9).map(func(i): var a: float = TAU * i / 8.0; return Vector3(0.015 + cos(a) * 0.066, 1.40 + 0.01 * sin(a), sin(a) * 0.066)), 0.012)
	foot(m, 0.17, 0.17, 5, 4); return m

static func boat(s: int) -> MB:   # along x; it floats
	var m := MB.new(s); var k := s % 3; Shore.hull(m, 2.75, 0.50, 0.40, [Color("5f6f52"), Color("7d4334"), Color("4f6670")][k], true, 5)
	Shore._oar(m, Vector3(-0.95, 0.40, 0.16), Vector3(0.62, 0.47, 0.04)); Shore._oar(m, Vector3(-0.90, 0.40, -0.20), Vector3(0.66, 0.46, -0.16))
	match k:
		0: coil(m, Vector3(0.80, 0.16, 0.0), 0.13, 3); bucket(m, Vector3(-0.40, 0.10, 0.02), 0.7)
		1: sack(m, Vector3(0.16, 0.10, 0.04), 0.55); crate(m, Vector3(-0.42, 0.10, 0.0), 0.30, 0.3)
		2: bale(m, T(Vector3(0.18, 0.20, 0.0), Vector3(0, 1.2, 0)), 0.52, 0.10, Color("8b7f66")); coil(m, Vector3(-0.42, 0.12, 0.05), 0.12, 2)
	return m

static func bridge(s: int, long: float, wide: float) -> MB:   # along +z from 0 to long; boards lie on two beams
	var m := MB.new(s); var k := int(long / 0.235); var moss := Color("4c5a34"); var wet := Props.DARKW.darkened(0.25); var bad := [k / 4 + m.rng.randi() % 2, k * 2 / 3 + m.rng.randi() % 3]
	for x: float in [-wide * 0.72, wide * 0.72]:
		var q := []; var rr := []; var cc := []
		for i in 11: var t := i / 10.0; q.append(Vector3(x, Land.deck_at(t) - 0.14, t * long)); rr.append(Vector2(0.105, 0.085)); cc.append(Props.DARKW.lerp(moss, 0.35 * absf(cos(t * PI)) + m.r(0, 0.15)))
		m.tube(q, rr, cc, MB.WOOD, 8, 0.05, Vector3.UP)
	for i in k:
		var t := (i + 0.5) / k; var y := Land.deck_at(t) - 0.03; var b := Transform3D(Basis.from_euler(Vector3(-0.34 * PI * cos(t * PI) / long, m.r(-0.025, 0.025), m.r(-0.014, 0.014))), Vector3(m.r(-0.05, 0.05), y, t * long)); var c := Props.OAK.lerp(GREYWOOD, m.r(0.2, 1)).darkened(m.r(0, 0.22)); var L := wide * 2 + m.r(-0.08, 0.14)
		if i in bad:      # snapped: a splintered end, and the gap where the rest fell into the water
			var sg := 1.0 if i == bad[0] else -1.0; var x0 := -sg * L / 2; var x1 := sg * wide * 0.55; plate(m, b * T(V, Vector3(-PI / 2, 0, 0)), [Vector2(x0, -0.105), Vector2(x1, -0.105), Vector2(x1 + sg * 0.10, -0.06), Vector2(x1 + sg * 0.02, -0.03), Vector2(x1 + sg * 0.16, 0.01), Vector2(x1 - sg * 0.02, 0.045), Vector2(x1 + sg * 0.07, 0.10), Vector2(x0, 0.105)], 0.058, c.darkened(0.1))
			m.box(b * T(Vector3(sg * wide * 0.80, -0.10, 0.02), Vector3(0.1, 0.25 * sg, -0.55 * sg)), Vector3(wide * 0.36, 0.05, 0.16), c.darkened(0.25), MB.WOOD, 0.014)
		else: m.box(b, Vector3(L, 0.06, 0.212), c, MB.WOOD, 0.016)
		for sg: float in [-1.0, 1.0]:
			if not (i in bad and sg == (1.0 if i == bad[0] else -1.0)): for z: float in [-0.05, 0.05]: pip(m, b * Vector3(sg * wide * 0.72, 0.031, z), b.basis.y, 0.014, IRON.lerp(RUST, m.r(0.3, 0.9)))
			if i % 3 == 0:      # moss hangs from the ends of the boards
				var o := b * Vector3(sg * (L / 2 - 0.02), -0.02, m.r(-0.06, 0.06))
				for j in 4: var h := m.r(0.06, 0.18); var z := m.r(-0.08, 0.08); m.face([o + Vector3(0, 0, z - 0.012), o + Vector3(0, 0, z + 0.012), o + Vector3(sg * 0.015, -h, z + m.r(-0.02, 0.02))], Vector3(sg, 0.2, 0), m.shade(moss, 0.25), MB.LEATHER)
	var pt: float = (bad[1] - 1.5) / k; m.box(Transform3D(Basis.from_euler(Vector3(-0.34 * PI * cos(pt * PI) / long, 0.06, 0)), Vector3(wide * 0.18, Land.deck_at(pt) + 0.018, pt * long)), Vector3(0.24, 0.032, 0.66), Props.OAK.lightened(0.06), MB.WOOD, 0.008)      # a new board nailed over the worst of it
	for x: float in [-wide - 0.02, wide + 0.02]:
		var tops := []
		for i in 5:
			var t := i / 4.0; var y := Land.deck_at(t); var z := lerpf(0.12, long - 0.12, t); var c := wood(m, 0.6)
			m.tube([Vector3(x, -1.5, z), Vector3(x, -0.45, z), Vector3(x, -0.12, z), Vector3(x, y + 0.10, z), Vector3(x + m.r(-0.02, 0.02), y + 0.63, z), Vector3(x, y + 0.67, z)], [0.098, 0.096, 0.092, 0.086, 0.076, 0.050], [wet, wet.lerp(moss, 0.5), moss.darkened(0.1), c.lerp(moss, 0.25), c, CUT.darkened(0.15)], MB.WOOD, 9, 0.05)
			for q: float in [0.45, 0.485, 0.52, 0.555]: cord(m, range(9).map(func(j): var a: float = TAU * j / 8.0; return Vector3(x + cos(a) * 0.092, y + q + 0.012 * sin(a + q * 9), z + sin(a) * 0.092)), 0.019)
			cord(m, [Vector3(x + signf(x) * 0.09, y + 0.47, z), Vector3(x + signf(x) * 0.12, y + 0.38, z + 0.02), Vector3(x + signf(x) * 0.11, y + 0.27, z + 0.03)], 0.013); rock(m, Vector3(x, -0.36, z), Vector3(0.12, 0.08, 0.12), Props.DARKS.lerp(moss, 0.4)); tops.append(Vector3(x, y + 0.5, z))
		for i in 4:
			var q := []; var sag := m.r(0.13, 0.22)
			for j in 9: var t := j / 8.0; q.append(tops[i].lerp(tops[i + 1], t) - Vector3(0, sag * sin(t * PI), 0))
			cord(m, q, 0.026)
	return m
