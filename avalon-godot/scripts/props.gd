class_name Props
extends RefCounted
## Every made thing and every tree of the camp, built from boards, tubes, stones and cloth. Each stands on its own foot at (0,0,0).

const OAK := Color("8a6844"); const OLD := Color("75614a"); const DARKW := Color("54412f"); const GREY := Color("7f7d78"); const DARKS := Color("5c5b5c")
const CANVAS := Color("cdb88e"); const CANVAS2 := Color("93765a"); const IRON := Color("55585e"); const ROPE := Color("b09a6c"); const RED := Color("9c3a2c")
static var BARKC := Color("6b5746"); static var PAL := [Color("4a3a22"), Color("a07a3a"), Color("8f4a2c"), Color("66703a")]   # leaves: dark side, light side, warm turn, green turn
static func glow(c: Color, k: float) -> Color: c.a = 1.0 - k; return c
static func T(p: Vector3, e := Vector3.ZERO) -> Transform3D: return Transform3D(Basis.from_euler(e), p)

# ---------------------------------------------------------------- trees
static func _limb(m: MB, l: MB, p: Vector3, d: Vector3, rad: float, len_: float, deep: int, kind: String) -> void:
	var path := [p]; var rr := [rad]; var q := p; var segs := 5 if deep > 1 else 4
	for i in range(1, segs + 1):
		d = (d + Vector3(m.r(-0.3, 0.3), m.r(-0.12, 0.26) - (0.10 if kind == "willow" and deep < 2 else 0.0), m.r(-0.3, 0.3))).normalized(); q += d * len_ / segs; path.append(q); rr.append(rad * lerpf(1.0, 0.5 if deep > 0 else 0.15, float(i) / segs))
	m.tube(path, rr, BARKC, MB.BARK, [4, 5, 7, 9][mini(deep, 3)], 0.10)
	if kind == "willow" and deep <= 1:
		for i in range(1, path.size()):
			for k in 2: _strand(l, path[i] + Vector3(m.r(-0.2, 0.2), 0, m.r(-0.2, 0.2)), m.r(0.9, 2.3))
	if kind == "crown" and deep == 0: _clump(l, q, m.r(0.6, 0.95), 210)
	if kind == "snag" and deep == 0 and m.rng.randf() < 0.22: _strand(l, path[2], m.r(0.4, 0.9))
	if deep == 0: return
	var kids := m.rng.randi_range(2, 3) + (1 if deep > 1 else 0)
	for i in kids:
		var t := m.r(0.45, 1.0) if i else 1.0; var j := clampi(int(round(t * segs)), 1, segs); var a := m.r(0, TAU); var nd := (d + Vector3(cos(a), m.r(-0.1, 0.5), sin(a)) * m.r(0.7, 1.15)).normalized()
		_limb(m, l, path[j], nd, rr[j] * 0.78, len_ * m.r(0.58, 0.8), deep - 1, kind)

static func _strand(l: MB, p: Vector3, tall: float) -> void:   # a hanging twig with narrow leaves
	var q := p; var k := int(tall / 0.12); var drift := Vector3(l.r(-0.25, 0.25), 0, l.r(-0.25, 0.25)); var hue := l.r(0, 1)
	for i in k:
		var t := float(i) / k; q += Vector3(0, -0.12, 0) + drift * 0.07 * (1 - t); var s := 1.0 if i % 2 else -1.0; var col := Color("3f5033").lerp(Color("7d8b50"), clampf(t * 0.8 + hue * 0.35, 0, 1))
		l.leaf(q, Vector3(s * l.r(0.04, 0.10), -0.15, l.r(-0.08, 0.08)), Vector3(0.031, 0, 0.031 * s), l.shade(col), 0.25 + 0.75 * t, (Vector3(p.x, 0, p.z).normalized() * 0.7 + Vector3(0, 0.7, 0)).normalized())

static func _clump(l: MB, p: Vector3, s: float, k: int) -> void:   # a cushion of leaves; their light follows the cushion, so it reads as one soft mass
	var warm := l.r(0, 1)
	for i in k:
		var d := Vector3(l.r(-1, 1), l.r(-0.7, 1), l.r(-1, 1)).normalized(); var q := p + d * Vector3(s, s * 0.66, s) * l.r(0.55, 1.05); var t := clampf(d.y * 0.5 + 0.5, 0, 1); var a := Vector3(l.r(-1, 1), l.r(-0.5, 0.4), l.r(-1, 1)).normalized() * l.r(0.12, 0.19)
		var col: Color = PAL[0].lerp(PAL[1], t).lerp(PAL[2], warm * 0.5).lerp(PAL[3], 0.35 * (1 - warm)); l.leaf(q, a, a.cross(d).normalized() * 0.042, l.shade(col, 0.18), 0.35, (d + Vector3.UP * 0.35).normalized())

static func tree(kind: String, s: int) -> Array:
	var m := MB.new(s); var l := MB.new(s + 7); var tall := 2.7 if kind != "snag" else 3.4; var lean := Vector3(m.r(-0.3, 0.3), 0, m.r(-0.2, 0.2)); var rad := 0.40 if kind == "willow" else 0.30 if kind == "crown" else 0.27
	var path := []; var rr := []
	for i in 7: var t := i / 6.0; path.append(Vector3(sin(t * 3.0 + s) * 0.13, -0.25 + t * (tall + 0.25), cos(t * 2.4 + s) * 0.10) + lean * t * t); rr.append(rad * (1.0 + 0.95 * pow(1 - t, 5)) * lerpf(1.0, 0.62, t))
	m.tube(path, rr, BARKC, MB.BARK, 13, 0.09)
	for i in 7:   # roots that grip the ground
		var a := TAU * i / 7 + m.r(-0.3, 0.3); var d := Vector3(cos(a), 0, sin(a)); var far := rad * m.r(2.6, 4.2); var bend := d.cross(Vector3.UP) * m.r(-0.3, 0.3)
		m.tube([d * rad * 0.7 + Vector3(0, 0.55, 0), d * rad * 1.35 + Vector3(0, 0.22, 0), d * far * 0.66 + bend * 0.5 + Vector3(0, 0.05, 0), d * far + bend + Vector3(0, -0.12, 0)], [rad * 0.42, rad * 0.36, rad * 0.22, 0.03], BARKC, MB.BARK, 7, 0.08)
	var top: Vector3 = path[6]; var k := 5 if kind == "willow" else 4
	for i in k: var a := TAU * i / k + m.r(-0.4, 0.4); _limb(m, l, path[6 if i < 3 else 5], Vector3(cos(a), m.r(0.45, 0.95), sin(a)).normalized(), rad * 0.55, m.r(1.1, 1.6), 2, kind)
	if kind == "snag": _limb(m, l, top, Vector3.UP, rad * 0.6, 1.5, 2, kind)
	if kind == "crown": _clump(l, top + Vector3(0, 1.3, 0), 1.0, 330)
	return [m, l]

static func stump(s: int) -> MB:
	var m := MB.new(s); m.tube([Vector3(0, -0.15, 0), Vector3(0, 0.1, 0), Vector3(0.02, 0.42, 0)], [0.50, 0.36, 0.31], BARKC, MB.BARK, 12, 0.10, Vector3.RIGHT, false); m.tube([Vector3(0.02, 0.36, 0), Vector3(0.02, 0.43, 0)], [0.30, 0.29], Color("a98a5f"), MB.WOOD, 12, 0.05)
	for i in 5: var a := TAU * i / 5 + 0.4; var d := Vector3(cos(a), 0, sin(a)); m.tube([d * 0.25 + Vector3(0, 0.22, 0), d * 0.5 + Vector3(0, 0.06, 0), d * 0.85 + Vector3(0, -0.1, 0)], [0.14, 0.11, 0.03], BARKC, MB.BARK, 6, 0.1)
	return m
static func fallen(s: int) -> MB:
	var m := MB.new(s); m.tube([Vector3(-1.5, 0.22, 0), Vector3(-0.5, 0.24, 0.06), Vector3(0.6, 0.22, 0), Vector3(1.5, 0.2, 0.1)], [0.29, 0.27, 0.25, 0.2], BARKC, MB.BARK, 11, 0.09); m.tube([Vector3(-1.46, 0.22, 0), Vector3(-1.52, 0.22, 0)], [0.24, 0.23], Color("a98a5f"), MB.WOOD, 11, 0.04)
	m.tube([Vector3(0.4, 0.35, 0), Vector3(0.6, 0.7, 0.1), Vector3(0.95, 0.95, 0.05)], [0.1, 0.07, 0.03], BARKC, MB.BARK, 6, 0.1); m.tube([Vector3(-0.6, 0.35, 0.1), Vector3(-0.8, 0.6, 0.3)], [0.08, 0.04], BARKC, MB.BARK, 6, 0.1); return m
static func rocks(s: int, big := 1.0) -> MB:
	var m := MB.new(s); m.stone(Vector3(0, 0.28, 0) * big, Vector3(0.62, 0.62, 0.5) * big, GREY); m.stone(Vector3(0.62, 0.14, 0.18) * big, Vector3(0.38, 0.34, 0.34) * big, GREY); m.stone(Vector3(-0.5, 0.1, 0.32) * big, Vector3(0.32, 0.26, 0.28) * big, DARKS); m.stone(Vector3(0.15, 0.04, 0.55) * big, Vector3(0.2, 0.15, 0.17) * big, GREY); return m

# ---------------------------------------------------------------- camp
static func tent(s: int, lit := false) -> MB: return Booth.tent(s, lit)   # ridge tent, its door to +z

static func yurt(s: int) -> MB: return Booth.yurt(s)   # round tent, its door to +z

static func jar(m: MB, p: Vector3, s: float, col: Color) -> void: Wares.jar(m, p, s, col)

static func stall(s: int) -> MB: return Booth.stall(s)   # goods to +z

static func forge(s: int) -> MB: return Mason.forge(s)   # its mouth to +z
static func anvil(s: int) -> MB: return Wares.anvil(s)
static func fire(s: int) -> MB: return Wares.fire(s)
static func bench(s: int) -> MB: return Wares.bench(s)
static func chair(s: int) -> MB: return Wares.chair(s)      # its seat 0.44 high; he sits looking to +z
static func crate(m: MB, p: Vector3, s: float, turn: float) -> void: Wares.crate(m, p, s, turn)
static func barrel(m: MB, p: Vector3, s := 1.0, col := OAK) -> void: Wares.barrel(m, p, s, col)
static func sack(m: MB, p: Vector3, s := 1.0) -> void: Wares.sack(m, p, s)
static func goods(s: int) -> MB: return Wares.goods(s)
static func barrels(s: int) -> MB: return Wares.barrels(s)
static func trough(s: int) -> MB: return Wares.trough(s)
static func lantern(s: int, ghost := false) -> MB: return Wares.lantern(s, ghost)   # the arm reaches to +x
static func bridge(s: int, long: float, wide: float) -> MB: return Wares.bridge(s, long, wide)   # along +z from 0 to long
static func hut(s: int) -> MB: return Booth.hut(s)   # on stilts in the lake
static func pillar(s: int, tall: float, arch: float) -> MB:   # an old stone gatepost; arch: which way a piece of the broken arch still reaches
	var m := MB.new(s); var GREEN := GREY.lerp(Color("6f7560"), 0.35); Relics.block(m, T(Vector3(0, 0.02, 0)), Vector3(1.05, 0.28, 1.05), DARKS, 5, 0.02, 0.05, 3); Relics.block(m, T(Vector3(0, 0.22, 0)), Vector3(0.94, 0.14, 0.94), GREY, 3, 0.012, 0.05, 3); var y := 0.28; var low := y; var n := 0
	while y < tall:
		var hh := m.r(0.3, 0.46); var turn := PI / 2 * (n % 2); var cut := m.r(-0.12, 0.12); var last := y + hh >= tall and arch == 0; n += 1
		for sg in [-1.0, 1.0]:
			var w: float = 0.40 + sg * cut; var h2 := hh * (m.r(0.45, 0.6) if last and sg > 0 else 1.0); if last and sg > 0 and s % 3 == 1: continue      # one stone of the last course is gone
			Relics.block(m, T(Vector3(0, y + h2 / 2, 0), Vector3(0, turn, 0)) * T(Vector3(sg * (0.40 - w / 2), 0, m.r(-0.025, 0.025)), Vector3(0, m.r(-0.03, 0.03), 0)), Vector3(w * 0.975, h2 * 0.965, 0.80), GREY.lerp(DARKS, m.r(0, 0.8)).lerp(GREEN, m.r(0, 0.5)), 2 + (4 if last else 0), 0.014, 0.032)
		y += hh
	m.box(T(Vector3(0, (y + low) / 2 - (0.16 if arch == 0 else 0.0), 0)), Vector3(0.67, y - low - (0.32 if arch == 0 else 0.0), 0.67), Color("37342f"), MB.STONE, 0.01)      # the dark of the joints
	if arch != 0:
		Relics.block(m, T(Vector3(0, y + 0.05, 0)), Vector3(0.90, 0.12, 0.90), GREY, 2); Relics.block(m, T(Vector3(0, y + 0.14, 0)), Vector3(1.02, 0.10, 1.02), GREY.lightened(0.06), 4)
		for i in 3: var a := 0.22 + i * 0.36; Relics.block(m, T(Vector3(0, y + 0.3 + sin(a) * 1.0 - 0.1, arch * (1.15 - cos(a) * 1.15)), Vector3(arch * (a - 0.1), 0, 0)), Vector3(0.62, 0.42, 0.44), GREY.lerp(DARKS, m.r(0, 0.6)), [2, 3, 7][i], 0.014, 0.04)
	else:
		for i in 4: m.stone(Vector3(m.r(-0.22, 0.22), y - 0.02, m.r(-0.22, 0.22)), Vector3(0.17, 0.12, 0.15) * m.r(0.7, 1.1), GREY, 9)
	for i in 5: var a := i * 2.4 + s; Relics.block(m, T(Vector3(cos(a), 0, sin(a)) * m.r(0.62, 0.80) + Vector3(0, 0.03, 0), Vector3(m.r(-0.4, 0.4), a, m.r(-0.4, 0.4))), Vector3(0.24, 0.15, 0.18) * m.r(0.6, 1.2), GREY.lerp(DARKS, m.r(0, 1)), 4, 0.01, 0.03, 1)
	var wall := func(a: float, h: float) -> Vector3: var d := Vector3(cos(a), 0, sin(a)); return d * (minf(0.415 / maxf(absf(d.x), absf(d.z)), 0.555)) + Vector3(0, 0.25 + h, 0)
	Relics.ivy(m, wall, s * 1.7, tall * 0.92, 1.5, 150); Relics.ivy(m, wall, s * 1.7 + 2.6, tall * 0.55, -1.1, 80); Relics.foot(m, 0.53, 16); return m
static func sign_(s: int) -> MB: return Wares.sign_(s)
static func boat(s: int) -> MB: return Wares.boat(s)   # along x

# ---------------------------------------------------------------- small plants (each one tuft; thousands are set out by the world)
static func grass(s: int) -> MB:
	var m := MB.new(s)
	for i in 8: var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); m.blade(d * m.r(0.01, 0.13), m.r(0.17, 0.40), d * m.r(0.04, 0.17), m.r(0.011, 0.019), Color(0.5, 0.5, 0.5), Color(0.5, 0.5, 0.5), 3, 1.0, Vector3(d.x * 0.25, 1, d.z * 0.25).normalized())
	return m
static func reed(s: int) -> MB:
	var m := MB.new(s)
	for i in 11: var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); m.blade(d * m.r(0.02, 0.18), m.r(0.75, 1.45), d * m.r(0.1, 0.5), m.r(0.016, 0.028), Color("3a4426"), Color("8b9150").lerp(Color("b39a58"), m.r(0, 0.7)), 5, 1.0, Vector3(d.x * 0.6, 0.8, d.z * 0.6).normalized())
	for i in 3:
		var a := m.r(0, TAU); var d := Vector3(cos(a), 0, sin(a)); var h := m.r(1.2, 1.6); var top := d * m.r(0.12, 0.25) + Vector3(0, h, 0); m.tube([d * 0.05, top * 0.6 + d * 0.0, top], [0.009, 0.008, 0.006], [Color("4d5a30", 0.0), Color("7b8348", 0.5), Color("8a8a50", 1.0)], MB.WOOD, 4); m.tube([top - Vector3(0, 0.02, 0), top + Vector3(0, 0.02, 0), top + Vector3(0, 0.17, 0), top + Vector3(0, 0.2, 0)], [0.01, 0.03, 0.03, 0.008], Color("6b4023"), MB.WOOD, 7)
	return m
static func fern(s: int) -> MB:
	var m := MB.new(s)
	for i in 9:
		var a := TAU * i / 9 + m.r(-0.3, 0.3); var d := Vector3(cos(a), 0, sin(a)); var L := m.r(0.42, 0.68); var side := d.cross(Vector3.UP)
		for j in 11:
			var t := (j + 1) / 11.0; var p := d * L * t + Vector3(0, L * 0.95 * sin(t * 2.2) * 0.62, 0); var w := 0.17 * sin(PI * minf(t * 0.85 + 0.15, 1.0)) + 0.015; var col := Color("2f4a2b").lerp(Color("6f9145"), t)
			for sg in [-1.0, 1.0]: m.leaf(p, side * sg * w + d * w * 0.35 - Vector3(0, w * 0.2, 0), d * 0.022, col, t * 0.8, (Vector3.UP + d * 0.4).normalized())
	return m
static func lily(s: int) -> MB:
	var m := MB.new(s)
	for i in 5:
		var a := TAU * i / 5 + m.r(-0.4, 0.4); var p := Vector3(cos(a), 0, sin(a)) * (m.r(0.25, 0.5) if i else 0.0); var R := m.r(0.14, 0.25); var turn := m.r(0, TAU); var col := m.shade(Color("4d7440").lerp(Color("7c8c45"), m.r(0, 0.6)), 0.1); col.a = 0.0; var k := m.v.size(); m.point(p + Vector3(0, 0.012, 0), Vector3.UP, col.darkened(0.12), Vector2.ZERO, 0); var rim := col.lightened(0.10); rim.a = 0
		for j in 15: var b := turn + 0.22 + (TAU - 0.44) * j / 14; m.point(p + Vector3(cos(b) * R, 0.018 + 0.012 * sin(b * 3), sin(b) * R), Vector3(cos(b) * 0.15, 1, sin(b) * 0.15), rim, Vector2.ZERO, 0)
		for j in 14: m.tri(k, k + 1 + j, k + 2 + j)
	if s % 2:
		for ring in 2:
			for i in 7: var a := TAU * i / 7 + ring * 0.4; var d := Vector3(cos(a), 0, sin(a)); m.leaf(Vector3(0.05, 0.03 + ring * 0.02, 0.05), d * (0.13 - ring * 0.04) + Vector3(0, 0.06 + ring * 0.05, 0), d.cross(Vector3.UP) * 0.035, Color("e9d3d6").lerp(Color("d98fa6"), ring * 0.5), 0.0, (d * 0.5 + Vector3.UP).normalized())
	return m
static func litter(s: int, col := ["", ""]) -> MB:   # one fallen leaf
	var m := MB.new(s); m.leaf(Vector3(0, 0.012, 0), Vector3(0.10, 0.02, 0), Vector3(0, 0.012, 0.028), Color(col[s % 2]) if col[0] else Color("7d4f2a") if s % 2 else Color("5f4a2a"), 0.0, Vector3.UP); return m
