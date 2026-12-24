class_name Castle
extends RefCounted
## The dark castle of the Nameless King, on a cliff over the sea: gate, towers, the keep that wears a crown, the court where he is fought, the cliff, the sea and the sky.
## Everything is sculpted here. A map asks for it with "castle": true, "isle": the outline of the cliff, "sea": how low the water lies. Its front looks to +z.

const BLOCKS: int = 0; const SLATE: int = 1; const CARVED: int = 2; const GOLD: int = 3; const GLASS: int = 4; const CLIFF: int = 5; const FLOOR: int = 6; const IRON: int = 7
const STONE := Color("43434a"); const DARK := Color("2f2f37"); const TRIM := Color("56555e"); const ROOF := Color("20222f"); const GILT := Color("c9a045"); const FIRE := Color("ff6a26"); const BLOOD := Color("ff2f1c"); const BLACK := Color("23222b"); const ROCK := Color("4a4650")
const HEART := Vector2(0, 2.5)      # the middle of the court
const BELFRY := Vector3(7.6, 37.16, -22.8)      # the floor of the open belfry on the right tower of the keep: Elen stands 0.9 before its middle and pulls the rope there
const SEAT := Vector3(0.0, 1.70, -10.68)      # where the king sits on the stairs, on what is left of a throne; he looks to +z. His feet, and so his body in the move phim_ngoi, belong 0.90 lower and 0.68 further ahead
const FRONT := -16.0                # where the face of the gatehouse stands

static func V(x: float, y: float, z: float) -> Vector3: return Vector3(x, y, z)

# ---------------------------------------------------------------- shapes, all with metres in their UV
static func quad(m: MB, a: Vector3, b: Vector3, c: Vector3, d: Vector3, out: Vector3, col: Color, stuff: int) -> void:   # a b below, d c above
	var w := a.distance_to(b); var w2 := d.distance_to(c); var h := a.distance_to(d); var u := a.dot((b - a).normalized()) if w > 0.01 else 0.0; var o := (w - w2) / 2; m.face([a, b, c, d], out, col, stuff, [Vector2(u, a.y), Vector2(u + w, a.y), Vector2(u + w - o, a.y + h), Vector2(u + o, a.y + h)])

## A block standing on p, turned by yaw. taper: how much narrower it is above.
static func block(m: MB, p: Vector3, size: Vector3, col: Color, stuff := BLOCKS, yaw := 0.0, taper := 0.0) -> void:
	var b := Basis(Vector3.UP, yaw); var x := size.x / 2; var z := size.z / 2; var k := 1.0 - taper; var q := []
	for e in [[-x, 0, z], [x, 0, z], [x, 0, -z], [-x, 0, -z]]: q.append(p + b * V(e[0], 0, e[2]))
	for e in [[-x, 0, z], [x, 0, z], [x, 0, -z], [-x, 0, -z]]: q.append(p + b * V(e[0] * k, size.y, e[2] * k))
	for i in 4: var j := (i + 1) % 4; quad(m, q[i], q[j], q[j + 4], q[i + 4], (q[i] + q[j]) / 2 - p, col, stuff)
	m.face([q[4], q[5], q[6], q[7]], Vector3.UP, col, stuff, [q[4], q[5], q[6], q[7]].map(func(e): return Vector2(e.x, e.z)))

## Turned on the wheel: rings [radius, height] round p. sides few and flat: eight-sided towers.
static func turned(m: MB, p: Vector3, rings: Array, col: Color, stuff := BLOCKS, sides := 28, flat := false, spin := 0.0) -> void:
	var run := 0.0
	for i in rings.size() - 1:
		var r0: float = rings[i][0]; var y0: float = rings[i][1]; var r1: float = rings[i + 1][0]; var y1: float = rings[i + 1][1]; var slope := Vector2(y1 - y0, r0 - r1); var long := slope.length(); if long < 0.001: continue
		slope /= long; var rr := maxf(r0, r1); var k := m.v.size(); var v0 := y0 if stuff == BLOCKS else run; var v1 := y1 if stuff == BLOCKS else run + long; run += long
		if flat:
			for s in sides: var a := spin + TAU * s / sides; var b := spin + TAU * (s + 1) / sides; var mid := (a + b) / 2; m.face([p + V(cos(a) * r0, y0, sin(a) * r0), p + V(cos(b) * r0, y0, sin(b) * r0), p + V(cos(b) * r1, y1, sin(b) * r1), p + V(cos(a) * r1, y1, sin(a) * r1)], V(cos(mid) * slope.x, slope.y, sin(mid) * slope.x), col, stuff, [Vector2(a * rr, v0), Vector2(b * rr, v0), Vector2(b * rr, v1), Vector2(a * rr, v1)])
			continue
		for s in sides + 1: var a := spin + TAU * s / sides; var n := V(cos(a) * slope.x, slope.y, sin(a) * slope.x); m.point(p + V(cos(a) * r0, y0, sin(a) * r0), n, col, Vector2(a * rr, v0), stuff); m.point(p + V(cos(a) * r1, y1, sin(a) * r1), n, col, Vector2(a * rr, v1), stuff)
		for s in sides: var a := k + s * 2; m.tri(a, a + 2, a + 1); m.tri(a + 2, a + 3, a + 1)

## The line of a pointed arch from the left foot over the point to the right foot.
static func arch(w: float, h: float, n := 9) -> Array:
	var up := h - w * 0.88; var out := [V(-w / 2, 0, 0)]
	for i in n + 1: var a := PI - acos(0.5) * i / n; out.append(V(w / 2 + cos(a) * w, up + sin(a) * w * 0.88 / sin(acos(0.5)), 0))
	for i in range(n - 1, -1, -1): var q: Vector3 = out[i + 1]; out.append(V(-q.x, q.y, 0))
	out.append(V(w / 2, 0, 0)); return out

## A window (gothic.gd): a slit when it is narrow, with cut stones and a hood when wider, with tracery when it is wide.
static func lancet(m: MB, t: Transform3D, w: float, h: float, lit: Color, _frame := 0.11, col := TRIM) -> void:
	Gothic.window(m, t, w, h, lit, col, 0 if w < 0.4 else 1 if w < 0.85 else 2)

## Rings [radius, how far out] round the middle of t, facing z: the deep frame of a round window.
static func turned_flat(m: MB, t: Transform3D, rings: Array, col: Color, n := 44) -> void:
	for j in rings.size() - 1:
		var a: Array = rings[j]; var b: Array = rings[j + 1]; var step := V2(b[0] - a[0], b[1] - a[1])
		for i in n:
			var e := TAU * i / n; var f := TAU * (i + 1) / n; var g := (e + f) / 2; var o := V(cos(g), sin(g), 0) * -step.y + V(0, 0, step.x)
			m.face([t * V(cos(e) * a[0], sin(e) * a[0], a[1]), t * V(cos(f) * a[0], sin(f) * a[0], a[1]), t * V(cos(f) * b[0], sin(f) * b[0], b[1]), t * V(cos(e) * b[0], sin(e) * b[0], b[1])], t.basis * o, col, Gothic.MOULD, [Vector2(e * 3.0, j), Vector2(f * 3.0, j), Vector2(f * 3.0, j + step.length()), Vector2(e * 3.0, j + step.length())])

static func _ring(m: MB, t: Transform3D, r: float, thick: float, col: Color, stuff: int, n := 24) -> void:
	var p := []; for i in n + 1: var a := TAU * i / n; p.append(t * V(cos(a) * r, sin(a) * r, 0))
	m.tube(p, p.map(func(_q): return thick), col, stuff, 6, 0.0, t.basis * Vector3.BACK, false)

## A wall with a pointed opening and a gable over it: [w, h] the opening, [W, H, G] wall and gable. depth: how thick.
static func portal(m: MB, t: Transform3D, w: float, h: float, W: float, H: float, G: float, depth: float, col: Color, stuff := BLOCKS) -> void:
	var l := arch(w, h, 12); var n := l.size(); var o := []; var up := h - w * 0.88; var long := H - up + Vector2(W / 2, G).length()
	for i in n:
		var q: Vector3 = l[i]; var half := i if i <= n / 2 else n - 1 - i; var sg := -1.0 if i <= n / 2 else 1.0
		if half == 0: o.append(V(sg * W / 2, 0, 0)); continue
		var s := long * float(half - 1) / (n / 2 - 1); o.append(V(sg * W / 2, up + s, 0) if s <= H - up else V(sg * W / 2, H, 0).lerp(V(0, H + G, 0), (s - H + up) / Vector2(W / 2, G).length()))
	var out := t.basis * Vector3.BACK
	for i in n - 1:
		m.face([t * l[i], t * l[i + 1], t * o[i + 1], t * o[i]], out, col, stuff, [l[i], l[i + 1], o[i + 1], o[i]].map(func(e): return Vector2(e.x, e.y)))
		for r in [[l, -1.0], [o, 1.0]]: var a: Vector3 = r[0][i]; var b: Vector3 = r[0][i + 1]; var mid := (a + b) / 2 - V(0, h * 0.5, 0); m.face([t * a, t * b, t * (b - V(0, 0, depth)), t * (a - V(0, 0, depth))], t.basis * (mid * r[1]), col, stuff, [Vector2(a.x + a.y, 0), Vector2(b.x + b.y, 0), Vector2(b.x + b.y, depth), Vector2(a.x + a.y, depth)])

static func spire(m: MB, p: Vector3, w: float, h: float, col := TRIM, gold := true) -> void:   # a little tower: shaft, four gables, point, knob
	block(m, p, V(w, h * 0.42, w), col, CARVED); block(m, p + V(0, h * 0.42, 0), V(w * 1.28, h * 0.05, w * 1.28), col, CARVED)
	turned(m, p, [[w * 0.80, h * 0.47], [w * 0.30, h * 0.76], [0.02, h]], col, CARVED, 4, true, PI / 4)
	for i in 3: for s in 4: var a := PI / 4 + s * PI / 2; var y := h * (0.54 + i * 0.13); var r := w * (0.80 - 0.23 * i); Gothic.crocket(m, p + V(cos(a) * r * 0.92, y, sin(a) * r * 0.92), V(cos(a), 0.25, sin(a)).normalized(), V(-sin(a), 0, cos(a)), w * 0.34)
	if gold: m.ball(p + V(0, h, 0), Vector3.ONE * w * 0.17, GILT, GOLD, 8, 6)

static func battlements(m: MB, a: Vector3, b: Vector3, thick: float, col: Color, tall := 1.0) -> void:   # brackets, a walk, teeth
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var out := V(-d.z, 0, d.x); var n := maxi(2, int(L / 1.7))
	block(m, (a + b) / 2, V(L, 0.55, thick + 0.9), col, CARVED, yaw); block(m, (a + b) / 2 + V(0, 0.5, 0), V(L, 0.45 * tall, thick + 0.7), col, BLOCKS, yaw)
	for i in int(L / 0.8): var p := a + d * (i + 0.5) * 0.8; for sg in [-1.0, 1.0]: block(m, p + out * sg * (thick / 2 + 0.2) - V(0, 0.5, 0), V(0.28, 0.52, 0.42), col, CARVED, yaw)
	for i in n:
		var p := a + d * L * (i + 0.5) / n + V(0, 0.5 + 0.45 * tall, 0)
		for sg in [-1.0, 1.0]: var q: Vector3 = p + out * sg * (thick / 2 + 0.15); var k := 1.0 if m.rng.randf() < 0.82 else m.r(0.35, 0.7); block(m, q, V(0.95, 0.95 * tall * k, 0.42), col, BLOCKS, yaw); if k == 1.0: block(m, q + V(0, 0.95 * tall, 0), V(1.07, 0.12, 0.54), TRIM, Gothic.MOULD, yaw); block(m, q + V(0, 0.95 * tall + 0.12, 0), V(1.0, 0.62, 0.46), TRIM, CARVED, yaw, 0.88)

## A round tower: a spreading foot, belts, windows, a crown of teeth on brackets, a slate roof that flares at its eaves.
static func tower(m: MB, p: Vector3, R: float, tall: float, roof: float, lit := FIRE, face := PI / 2, rows := 3) -> void:
	turned(m, p, [[R * 1.28, 0], [R * 1.22, 1.4], [R * 1.04, 3.2], [R, 3.6], [R * 0.97, tall]], STONE)
	for y in [3.4, tall * 0.42, tall * 0.70]:
		turned(m, p, [[R * 0.98, y - 0.30], [R * 1.04, y - 0.16], [R * 1.04, y - 0.08], [R * 1.10, y], [R * 1.10, y + 0.14], [R * 1.06, y + 0.20], [R * 0.98, y + 0.42]], TRIM, Gothic.MOULD)
		var k := int(R * 9); for i in k: var a := face + PI * (float(i) / (k - 1) - 0.5) * 1.3; Gothic.brick(m, Transform3D(Basis(Vector3.UP, PI / 2 - a), p + V(cos(a) * R * 1.02, y - 0.24, sin(a) * R * 1.02)), V(0.15, 0.20, 0.16), TRIM.darkened(0.15), 0.02)
	Gothic.proud_round(m, p, R * 0.985, 3.9, tall - 1.6, int(R * tall * 0.55), STONE.lightened(0.04), face)
	turned(m, p, [[R * 0.97, tall - 1.2], [R * 1.22, tall - 0.1], [R * 1.22, tall + 1.0]], DARK); var n := int(TAU * R * 1.2 / 1.55)
	turned(m, p, [[R * 1.20, tall - 0.08], [R * 1.27, tall - 0.02], [R * 1.27, tall + 0.12], [R * 1.21, tall + 0.20]], TRIM, Gothic.MOULD)
	for i in n if roof > 0 else 0:      # none round the belfry
		var a := TAU * i / n; var q := p + V(cos(a) * R * 1.15, 0, sin(a) * R * 1.15); var k := 1.0 if m.rng.randf() < 0.85 else m.r(0.3, 0.7); block(m, q + V(0, tall + 0.95, 0), V(0.85, 0.95 * k, 0.4), STONE, BLOCKS, PI / 2 - a)
		if k == 1.0: block(m, q + V(0, tall + 1.9, 0), V(0.98, 0.12, 0.54), TRIM, Gothic.MOULD, PI / 2 - a); block(m, q + V(0, tall + 2.02, 0), V(0.92, 0.60, 0.46), TRIM, CARVED, PI / 2 - a, 0.88)
	for i in n * 2:      # brackets in three steps, a small arch between each two
		var a := TAU * (i + 0.5) / (n * 2); var turn := Basis(Vector3.UP, PI / 2 - a); var o := V(cos(a), 0, sin(a)); for e in 3: Gothic.brick(m, Transform3D(turn, p + o * R * (1.02 + 0.055 * e) + V(0, tall - 1.05 + e * 0.31, 0)), V(0.25, 0.30, 0.30 + R * 0.07 * e), TRIM.darkened(0.10), 0.03)
	if roof > 0:
		var top := roof * 1.22; turned(m, p, [[R * 0.92, tall + 0.8], [R * 0.92, tall + 2.0]], DARK); turned(m, p, [[R * 1.16, tall + 1.70], [R * 0.84, tall + 2.7], [R * 0.56, tall + 2.0 + top * 0.32], [R * 0.28, tall + 2.0 + top * 0.64], [0.05, tall + 2.0 + top]], ROOF, SLATE, 32)
		turned(m, p, [[R * 1.15, tall + 1.60], [R * 1.19, tall + 1.72], [R * 1.12, tall + 1.86]], BLACK, IRON); finial(m, p + V(0, tall + 1.9 + top, 0), R * 0.16); var sharp := int(R * 7)
		for i in sharp: var a := TAU * i / sharp; var o := V(cos(a), 0, sin(a)); m.tube([p + o * R * 1.15 + V(0, tall + 1.72, 0), p + o * R * 1.24 + V(0, tall + 1.95, 0), p + o * R * 1.22 + V(0, tall + (2.55 if i % 2 else 2.25), 0)], [0.05, 0.04, 0.003], BLACK, IRON, 4)      # thorns along the eaves
		for i in 3:      # gables with a light in them, half way up the roof
			var a := face + (i - 1) * 1.15; var o := V(cos(a), 0, sin(a)); var t := Transform3D(Basis(Vector3.UP, PI / 2 - a), p + o * R * 0.86 + V(0, tall + 2.45, 0)); var w := R * 0.34; var h := R * 0.62; var y := h * 0.92; var back := V(0, 0, -R * 0.6)
			m.face([t * V(-w / 2, -0.3, 0), t * V(w / 2, -0.3, 0), t * V(w / 2, y, 0), t * V(0, y + w * 1.25, 0), t * V(-w / 2, y, 0)], o, STONE, Gothic.DRESSED, [Vector2(-w / 2, 0), Vector2(w / 2, 0), Vector2(w / 2, y), Vector2(0, y + w), Vector2(-w / 2, y)]); Gothic.pane(m, t, w * 0.46, h * 0.86, 0.04, lit); Gothic.sweep(m, t, w * 0.46, h * 0.86, [[0, 0.03], [0, 0.10], [0.05, 0.12], [0.06, 0.0]], TRIM, Gothic.MOULD, 4)
			for sg: float in [-1.0, 1.0]:
				quad(m, t * V(sg * w / 2, -0.3, 0), t * (V(sg * w / 2, -0.3, 0) + back), t * (V(sg * w / 2, y, 0) + back), t * V(sg * w / 2, y, 0), t.basis.x * sg, STONE, BLOCKS); quad(m, t * V(sg * w * 0.66, y - w * 0.36, 0.10), t * (V(sg * w * 0.66, y - w * 0.36, 0) + back), t * (V(0, y + w * 1.32, 0) + back), t * V(0, y + w * 1.32, 0.10), t.basis * V(sg, 0.6, 0), ROOF, SLATE)
			m.tube([t * V(0, y + w * 1.25, 0.08), t * V(0, y + w * 1.25 + 0.5, 0.08)], [0.05, 0.004], BLACK, IRON, 5)
	for j in rows:
		var y := lerpf(4.6, tall - 4.6, float(j) / maxi(1, rows - 1))
		for i in 3:
			var a := face + (i - 1) * 0.95 + (0.32 if j % 2 else 0.0); var o := V(cos(a), 0, sin(a)); var t := Transform3D(Basis(Vector3.UP, PI / 2 - a), p + o * R * 0.985 + V(0, y, 0))
			if m.rng.randf() < 0.30: Gothic.slit(m, t, 1.7)
			else: lancet(m, t, 0.60, 2.1, lit if m.rng.randf() < 0.85 else BLACK)

static func finial(m: MB, p: Vector3, s: float) -> void:   # a gold needle with a small crown
	m.tube([p, p + V(0, s * 6, 0)], [s * 0.35, 0.015], GILT, GOLD, 7); m.ball(p + V(0, s * 1.4, 0), V(s, s * 0.8, s), GILT, GOLD, 10, 7)
	for i in 6: var a := TAU * i / 6; var o := V(cos(a), 0, sin(a)); m.tube([p + V(0, s * 2.4, 0) + o * s * 0.5, p + V(0, s * 3.1, 0) + o * s * 1.15, p + V(0, s * 4.2, 0) + o * s * 1.05], [s * 0.16, s * 0.18, 0.01], GILT, GOLD, 5)

static func buttress(m: MB, p: Vector3, tall: float, wide := 1.3, deep := 1.6) -> void:   # leans against a wall behind it, in three steps, with a little tower on top
	for i in 3: var h: float = tall * [0.42, 0.32, 0.26][i]; var y: float = tall * [0.0, 0.42, 0.74][i]; var k: float = [1.0, 0.8, 0.6][i]; var size := V(wide * (1.0 - 0.1 * i), h, deep * k); block(m, p + V(0, y, deep * k / 2), size, STONE); Gothic.quoins(m, p + V(0, y, deep * k / 2), size, TRIM.darkened(0.08), false, 0.62); block(m, p + V(0, y + h, deep * k / 2), V(size.x * 1.12, 0.12, size.z * 1.10), TRIM, Gothic.MOULD); block(m, p + V(0, y + h + 0.12, deep * k / 2), V(size.x * 1.08, 0.55, size.z * 1.06), TRIM, CARVED, 0.0, 0.35)
	spire(m, p + V(0, tall + 0.2, deep * 0.32), wide * 0.62, 3.4)

# ---------------------------------------------------------------- the parts of the castle
static func gatehouse(s: int) -> MB:
	var m := MB.new(s); var z := FRONT; block(m, V(0, 0, z - 4.5), V(19, 17, 9), STONE); Gothic.quoins(m, V(0, 0, z - 4.5), V(19, 17, 9))
	# the gate: arch within arch, each deeper; then the grating and the glow of the hall behind it
	portal(m, Transform3D(Basis.IDENTITY, V(0, 2.9, z + 2.6)), 6.4, 9.0, 9.4, 8.6, 5.2, 2.7, STONE)
	for i in 5: var k := 1.0 - i * 0.085; var l := arch(6.4 * k, 9.0 * k, 12); m.tube(l.map(func(q): return q + V(0, 2.9, z + 2.62 - i * 0.44)), l.map(func(_q): return 0.24 if i % 2 == 0 else 0.15), GILT.darkened(0.35) if i == 1 else TRIM, GOLD if i == 1 else Gothic.MOULD, 8)
	Gothic.voussoirs(m, Transform3D(Basis.IDENTITY, V(0, 2.9, z + 2.58)), 6.4, 9.0, 0.22, 0.62, 0.16, TRIM.darkened(0.06)); Gothic.sweep(m, Transform3D(Basis.IDENTITY, V(0, 2.9, z + 2.6)), 6.4, 9.0, [[0.82, 0.05], [0.86, 0.34], [1.02, 0.40], [1.12, 0.26], [1.12, 0.0]], TRIM, Gothic.MOULD, 14, 0.04, 0.96)
	var hood := arch(6.4 + 2.24, 9.0 + 1.25, 14)
	for i in range(3, hood.size() - 3, 2):      # leaves of stone on the hood
		if i == hood.size() / 2: continue
		var e: Vector3 = hood[i] + V(0, 2.9, z + 2.72); var d: Vector3 = (hood[i + 1] - hood[i - 1]).normalized(); var o := V(-d.y, d.x, 0); Gothic.crocket(m, e, o, Vector3.BACK, 0.42)
	for sg in [-1.0, 1.0]:   # the edge of the gable, its crockets
		m.board(V(sg * 5.0, 11.2, z + 2.6), V(0, 16.9, z + 2.6), 0.55, 0.4, TRIM, Vector3.BACK, Gothic.MOULD, 0.10); for i in 6: var q := V(sg * 4.8, 11.6, z + 2.7).lerp(V(0, 17.1, z + 2.7), (i + 0.5) / 6); Gothic.crocket(m, q + V(sg * 0.16, 0.16, 0), V(sg * 0.72, 0.69, 0), Vector3.BACK, 0.46)
		block(m, V(sg * 5.4, 0, z + 1.6), V(1.5, 11.4, 2.6), STONE); spire(m, V(sg * 5.4, 11.4, z + 1.9), 1.0, 5.2)
		Gothic.quoins(m, V(sg * 5.4, 0, z + 1.6), V(1.5, 11.4, 2.6), TRIM.darkened(0.06), false, 0.7)
		for i in 2: figure(m, V(sg * 5.4, 4.1 + i * 4.0, z + 3.36), 1.25); Gothic.niche(m, V(sg * 5.4, 4.1 + i * 4.0, z + 3.32), 2.62, 0.52)
		Gothic.gargoyle(m, V(sg * 5.4, 11.5, z + 2.9), 0.0, 1.0)
	Gothic.pane(m, Transform3D(Basis.IDENTITY, V(0, 2.9, z + 0.2)), 5.2, 7.7, 0.0, Color("c3240f"), Gothic.HALL)      # the hall behind the grating
	for i in 9: var x := -2.2 + i * 0.55; m.board(V(x, 3.4 + absf(x) * 0.02, z + 0.55), V(x, 10.2 - absf(x) * 1.25, z + 0.55), 0.15, 0.15, BLACK, Vector3.BACK, IRON, 0.03); turned(m, V(x, 2.95, z + 0.55), [[0.01, 0], [0.13, 0.40], [0.09, 0.62]], BLACK, IRON, 4, true)
	for i in 10: var y := 3.9 + i * 0.6; var w := 2.45 if y < 6.6 else maxf(0.3, 2.45 - (y - 6.6) * 0.62); m.board(V(-w, y, z + 0.6), V(w, y, z + 0.6), 0.12, 0.08, BLACK, Vector3.UP, IRON); for e in 9: var x := -2.2 + e * 0.55; if absf(x) < w: m.ball(V(x, y, z + 0.68), V(0.075, 0.075, 0.05), BLACK.lightened(0.08), IRON, 7, 4)
	# the rose: a black disc with a burning rim, like the sun above it
	var c := Transform3D(Basis.IDENTITY, V(0, 13.4, z + 2.75)); m.ball(c * V(0, 0, 0), V(0.62, 0.62, 0.12), BLACK, IRON, 20, 6); _ring(m, c, 0.72, 0.09, GILT, GOLD, 28)
	for i in 10: var a := TAU * i / 10 + PI / 2; m.tube([c * V(cos(a) * 0.75, sin(a) * 0.75, 0), c * V(cos(a) * 1.35, sin(a) * 1.35, 0.02)], [0.09, 0.015], GILT, GOLD, 5)
	c = Transform3D(Basis.IDENTITY, V(0, 21.2, z + 0.12)); block(m, V(0, 17, z - 3), V(11.5, 7.4, 6), STONE); Gothic.quoins(m, V(0, 17, z - 3), V(11.5, 7.4, 6))   # the upper storey with the great window
	var k := m.v.size(); m.point(c.origin, Vector3.BACK, Color("ff6a2a"), Vector2.ZERO, Gothic.ROSE); for i in 41: var a := TAU * i / 40; m.point(c * V(cos(a) * 2.7, sin(a) * 2.7, 0), Vector3.BACK, BLOOD, Vector2(cos(a), sin(a)) * 2.7, Gothic.ROSE)
	for i in 40: m.tri(k, k + 1 + i, k + 2 + i)
	var W := V(0, 0, 0.14); turned_flat(m, c, [[2.66, 0.02], [2.66, 0.26], [2.80, 0.30], [2.84, 0.44], [2.98, 0.44], [3.06, 0.58], [3.22, 0.60], [3.34, 0.46], [3.34, 0.0]], TRIM)
	for i in 28: var a := TAU * (i + 0.5) / 28; m.box(c * Transform3D(Basis(Vector3.BACK, a), V(cos(a) * 3.58, sin(a) * 3.58, 0.12)), V(0.44, 0.76, 0.24 + m.r(0.0, 0.05)), TRIM.darkened(m.r(0.0, 0.2)), Gothic.DRESSED, 0.03)
	m.ball(c.origin + V(0, 0, 0.12), V(0.62, 0.62, 0.20), BLACK, IRON, 28, 8); _ring(m, c * Transform3D(Basis.IDENTITY, W), 0.74, 0.10, TRIM, CARVED, 28); _ring(m, c * Transform3D(Basis.IDENTITY, W), 1.52, 0.075, TRIM, CARVED, 36)
	for i in 10:      # ten petals round the black sun, ten smaller ones beyond, a trefoil between each two
		var a := TAU * i / 10 + PI / 2; var b := a + TAU / 20; var at := func(e: float, q: float) -> Vector3: return c * (V(cos(e) * q, sin(e) * q, 0) + W)
		m.tube([at.call(b, 0.78), at.call(b, 1.52)], [0.055, 0.055], TRIM, CARVED, 6); m.tube([at.call(b, 1.52), at.call(b, 2.66)], [0.07, 0.07], TRIM, CARVED, 6)
		m.tube([at.call(b, 1.30), at.call(a + 0.12, 1.44), at.call(a, 1.50), at.call(a - 0.12, 1.44), at.call(b - TAU / 10, 1.30)], [0.035, 0.035, 0.035, 0.035, 0.035], TRIM, CARVED, 5)
		m.tube([at.call(b, 2.10), at.call(a + 0.18, 2.42), at.call(a, 2.62), at.call(a - 0.18, 2.42), at.call(b - TAU / 10, 2.10)], [0.055, 0.055, 0.055, 0.055, 0.055], TRIM, CARVED, 6)
		Gothic.foil(m, Transform3D(Basis(Vector3.BACK, a), at.call(a, 2.06)), Vector3.ZERO, 0.30, 0.045, TRIM, 3 if i % 2 else 4)
	m.face([V(-5.75, 24.4, z), V(5.75, 24.4, z), V(0, 31.0, z)], Vector3.BACK, STONE, BLOCKS)
	for sg in [-1.0, 1.0]:   # its gable and roof
		m.board(V(sg * 6.1, 24.3, z + 0.1), V(0, 31.3, z + 0.1), 0.6, 0.6, TRIM, Vector3.BACK, Gothic.MOULD, 0.12); quad(m, V(sg * 6.2, 24.2, z), V(sg * 6.2, 24.2, z - 8), V(0, 31.2, z - 8), V(0, 31.2, z), V(sg, 0.8, 0), ROOF, SLATE); for i in 7: var q := V(sg * 5.9, 24.8, z + 0.15).lerp(V(0, 31.5, z + 0.15), (i + 0.5) / 7); Gothic.crocket(m, q + V(sg * 0.2, 0.18, 0), V(sg * 0.75, 0.65, 0), Vector3.BACK, 0.55)
		buttress(m, V(sg * 6.4, 17, z - 0.6), 8.0, 1.2, 1.3); lancet(m, Transform3D(Basis.IDENTITY, V(sg * 7.6, 6.0, z + 0.02)), 1.3, 5.2, FIRE, 0.14); lancet(m, Transform3D(Basis.IDENTITY, V(sg * 7.6, 12.6, z + 0.02)), 1.0, 2.8, FIRE, 0.12)
	for sg in [-1.0, 1.0]:      # stones that stand out, slits, chains of the old bridge, beasts on the corners
		Gothic.proud(m, Transform3D(Basis.IDENTITY, V(sg * 7.6, 0, z)), 3.6, 16.6, 26, STONE.lightened(0.05), [[0.0, 8.8, 1.2, 3.5], [0.0, 14.2, 1.0, 2.2]]); Gothic.proud(m, Transform3D(Basis.IDENTITY, V(0, 17, z)), 10.6, 7.2, 22, STONE.lightened(0.05), [[0.0, 4.2, 4.1, 4.2]])
		Gothic.chain(m, V(sg * 3.9, 10.4, z + 2.9), V(sg * 7.0, 2.3, z + 5.6), 0.8, 0.34, 0.040); Gothic._plate(m, V(sg * 3.9, 10.4, z + 2.76), 0.34)
		Gothic.gargoyle(m, V(sg * 9.0, 17.5, z + 0.25), sg * 0.35, 1.25); Gothic.gargoyle(m, V(sg * 5.75, 24.5, z + 0.5), sg * 0.5, 1.15); Gothic.briar(m, Transform3D(Basis.IDENTITY, V(sg * 8.6, 0.0, z + 0.02)), 13.0, 2.0, 5)
	Gothic.crest(m, V(0, 31.3, z), V(0, 31.3, z - 8), 1.1); finial(m, V(0, 31.3, z + 0.1), 0.42); lancet(m, Transform3D(Basis.IDENTITY, V(0, 25.2, z + 0.05)), 0.9, 3.0, FIRE, 0.12)
	battlements(m, V(-9.5, 17, z - 0.3), V(-6.9, 17, z - 0.3), 0.8, STONE); battlements(m, V(6.9, 17, z - 0.3), V(9.5, 17, z - 0.3), 0.8, STONE); return m

## A king of stone without a face: robe, crown, both hands on the pommel of a sword.
static func figure(m: MB, p: Vector3, k: float, yaw := 0.0) -> void:
	var was := m.at; m.at = Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * k), p); var c := TRIM.darkened(0.12)
	m.tube([V(0, 0, 0), V(0, 0.12, 0), V(0, 0.75, 0.01), V(0, 1.05, 0), V(0, 1.42, 0), V(0, 1.52, 0)], [V2(0.36, 0.33), V2(0.33, 0.30), V2(0.235, 0.20), V2(0.23, 0.17), V2(0.27, 0.15), V2(0.09, 0.09)], c, CARVED, 16)
	for i in 9: var a := PI * i / 8.0; m.tube([V(cos(a) * 0.35, 0.02, sin(a) * 0.32), V(cos(a) * 0.30, 0.45, sin(a) * 0.26), V(cos(a) * 0.23, 1.0, sin(a) * 0.17)], [0.045, 0.035, 0.018], c, CARVED, 5)      # folds
	m.tube([V(-0.30, 1.40, -0.06), V(-0.20, 1.52, -0.02), V(0, 1.55, 0.02), V(0.20, 1.52, -0.02), V(0.30, 1.40, -0.06)], [0.09, 0.10, 0.10, 0.10, 0.09], c, CARVED, 8)      # the collar
	m.sheet(func(u: float, w: float): var a := PI * (0.02 + 0.96 * u); return V(cos(a) * (0.30 + 0.16 * w), 1.48 - 1.46 * w, -sin(a) * (0.13 + 0.20 * w) - 0.02 + 0.012 * sin(u * 40.0) * w), 26, 6, c.darkened(0.1), CARVED, Vector2(1, 1), Vector3.FORWARD)
	m.ball(V(0, 1.70, 0.01), V(0.115, 0.155, 0.125), c.darkened(0.15), CARVED, 14, 9); m.ball(V(0, 1.69, 0.075), V(0.075, 0.115, 0.07), BLACK, IRON, 12, 8); m.tube([V(0, 1.76, 0), V(0, 1.84, 0)], [0.135, 0.145], GILT, GOLD, 16)
	for i in 8: var a := TAU * i / 8 + PI / 8; m.tube([V(cos(a) * 0.14, 1.82, sin(a) * 0.14), V(cos(a) * 0.17, 1.95 + 0.05 * (i % 2), sin(a) * 0.17)], [0.032, 0.004], GILT, GOLD, 5)
	for sg in [-1.0, 1.0]: m.tube([V(sg * 0.27, 1.40, 0), V(sg * 0.31, 1.12, 0.10), V(sg * 0.05, 1.02, 0.31)], [0.088, 0.074, 0.05], c, CARVED, 9); m.ball(V(sg * 0.03, 1.03, 0.33), V(0.05, 0.045, 0.05), c, CARVED, 8, 6)
	m.board(V(0, 0.02, 0.33), V(0, 0.90, 0.33), 0.085, 0.035, TRIM.lightened(0.1), Vector3.BACK, CARVED); m.board(V(-0.17, 0.91, 0.33), V(0.17, 0.91, 0.33), 0.05, 0.05, GILT, Vector3.UP, GOLD); m.ball(V(0, 1.06, 0.33), Vector3.ONE * 0.04, GILT, GOLD, 8, 6); m.at = was
static func V2(x: float, y: float) -> Vector2: return Vector2(x, y)

static func keep(s: int) -> MB:   # it stands behind everything and wears the crown
	var m := MB.new(s); var p := V(0, 0, -28); block(m, p, V(15, 33, 11), STONE, BLOCKS, 0.0, 0.03); Gothic.arcade(m, V(-6.0, 31.75, p.z + 5.42), V(6.0, 31.75, p.z + 5.42), 0.72, 1.15, Vector3.BACK)
	for y in [18.0, 26.0]: block(m, p + V(0, y, 0), V(15.3, 0.6, 11.3), TRIM, Gothic.MOULD)
	for i in 5: var x := -5.6 + i * 2.8; lancet(m, Transform3D(Basis.IDENTITY, V(x, 26.9, p.z + 5.33)), 1.15, 4.6, FIRE, 0.14)
	for sg in [-1.0, 1.0]:
		tower(m, V(sg * 7.6, 0, p.z + 5.2), 1.9, 36, 11.0 if sg < 0 else 0.0, FIRE, PI / 2, 4); tower(m, V(sg * 7.6, 0, p.z - 5.0), 1.9, 38, 11.0, FIRE, PI / 2, 2); buttress(m, V(sg * 4.2, 20, p.z + 5.2), 11.5, 1.1, 1.3)
		for j in 2: var a := V(sg * (3.4 + j * 2.6), 24.0 - j * 2, FRONT - 6); var b := V(sg * (3.4 + j * 2.2), 30.0 - j * 3, p.z + 5.6); m.tube(range(9).map(func(i): var t: float = i / 8.0; return a.lerp(b, t) + V(0, sin(PI * t) * 1.6, 0)), range(9).map(func(_i): return Vector2(0.35, 0.55)), TRIM, CARVED, 6)
	belfry(m, BELFRY)
	# the crown: a drum, a gold band with burning stones, ten long points that lean out and close again
	turned(m, p, [[6.9, 32.6], [7.3, 34.2], [7.3, 35.6]], DARK, BLOCKS, 40); turned(m, p, [[7.35, 35.2], [7.75, 35.5], [7.75, 37.3], [7.4, 37.7], [6.9, 37.7]], GILT, GOLD, 40); turned(m, p, [[7.80, 36.1], [7.92, 36.4], [7.80, 36.7]], BLACK, IRON, 40)
	for i in 10:
		var a := TAU * i / 10 + PI / 2; var o := V(cos(a), 0, sin(a)); var side := V(-sin(a), 0, cos(a)); var tall := 12.5 if i % 2 == 0 else 8.6
		m.tube([p + o * 7.1 + V(0, 37.2, 0), p + o * 8.2 + V(0, 37.2 + tall * 0.30, 0), p + o * 8.5 + V(0, 37.2 + tall * 0.55, 0), p + o * 7.7 + V(0, 37.2 + tall * 0.82, 0), p + o * 6.6 + V(0, 37.2 + tall, 0)], [Vector2(1.25, 0.60), Vector2(1.0, 0.52), Vector2(0.66, 0.38), Vector2(0.34, 0.22), 0.02], BLACK, IRON, 10, 0.0, side)
		m.tube([p + o * 7.8 + V(0, 37.4, 0), p + o * 8.75 + V(0, 37.2 + tall * 0.30, 0), p + o * 8.92 + V(0, 37.2 + tall * 0.55, 0), p + o * 7.95 + V(0, 37.2 + tall * 0.82, 0)], [0.13, 0.11, 0.08, 0.02], GILT, GOLD, 5)
		m.ball(p + o * 7.85 + V(0, 36.4, 0), Vector3.ONE * 0.52, BLOOD, Gothic.EMBER, 16, 10); var b := a + TAU / 20; m.ball(p + V(cos(b), 0, sin(b)) * 7.85 + V(0, 36.4, 0), Vector3.ONE * 0.26, GILT, GOLD, 8, 6)
	for i in 10: var a := TAU * (i + 0.5) / 10 + PI / 2; var o := V(cos(a), 0, sin(a)); m.tube([p + o * 7.4 + V(0, 37.4, 0), p + o * 8.0 + V(0, 38.6, 0), p + o * 7.9 + V(0, 40.6, 0)], [0.30, 0.22, 0.01], BLACK, IRON, 6)
	for sg in [-1.0, 1.0]: Gothic.gargoyle(m, p + V(sg * 5.6, 33.0, 5.6), sg * 0.4, 1.7); Gothic.gargoyle(m, p + V(sg * 2.4, 26.4, 5.9), 0.0, 1.0)
	turned(m, p, [[6.2, 37.6], [4.2, 41.5], [2.0, 47.0], [0.05, 56.0]], ROOF, SLATE, 10, true, PI / 2); finial(m, p + V(0, 55.7, 0), 0.7); return m

## An open belfry: eight posts with arches, a bell under a steep roof, its rope hanging down in front where one can stand.
static func belfry(m: MB, p: Vector3) -> void:
	turned(m, p, [[0, 0], [2.0, 0], [2.0, -0.5]], TRIM, Gothic.DRESSED, 24); var R := 1.78; var H := 4.6
	for i in 8:
		var a := TAU * i / 8 + PI / 8; var o := V(cos(a), 0, sin(a)); var q := p + o * R
		block(m, q, V(0.46, 0.5, 0.46), TRIM, Gothic.MOULD, PI / 2 - a); m.tube([q + V(0, 0.5, 0), q + V(0, 0.62, 0), q + V(0, 2.9, 0), q + V(0, 3.05, 0), q + V(0, 3.2, 0)], [0.21, 0.15, 0.14, 0.19, 0.25], TRIM, CARVED, 9)
		var b := a + PI / 8; var n := V(cos(b), 0, sin(b)); var w := 2.0 * R * sin(PI / 8); var t := Transform3D(Basis(Vector3.UP, PI / 2 - b), p + n * R * cos(PI / 8) + V(0, 3.2, 0.0)); var l := arch(w * 0.80, 1.05, 6)
		for j in l.size() - 1:      # the wall over each arch
			var c: Vector3 = l[j]; var d: Vector3 = l[j + 1]; for z: float in [0.17, -0.17]: m.face([t * (c + V(0, 0, z)), t * (d + V(0, 0, z)), t * V(d.x * 1.25, 1.42, z), t * V(c.x * 1.25, 1.42, z)], t.basis.z * signf(z), STONE, BLOCKS, [Vector2(c.x, c.y), Vector2(d.x, d.y), Vector2(d.x, 1.42), Vector2(c.x, 1.42)])
			if c.distance_to(d) > 0.01: m.face([t * (c + V(0, 0, 0.17)), t * (d + V(0, 0, 0.17)), t * (d - V(0, 0, 0.17)), t * (c - V(0, 0, 0.17))], t.basis * V(-c.x - d.x, -0.6, 0), TRIM, Gothic.DRESSED)
		m.tube(l.map(func(e): return t * (e + V(0, 0, 0.20))), l.map(func(_e): return 0.055), TRIM, Gothic.MOULD, 6)
		if i % 8 != 1: m.board(q + V(0, 0.95, 0), p + V(cos(a + PI / 4), 0, sin(a + PI / 4)) * R + V(0, 0.95, 0), 0.06, 0.06, BLACK, Vector3.UP, IRON); for e in 4: var k := p + (o * R).lerp(V(cos(a + PI / 4), 0, sin(a + PI / 4)) * R, (e + 1) / 5.0); m.tube([k, k + V(0, 0.95, 0), k + V(0, 1.12, 0)], [0.02, 0.02, 0.002], BLACK, IRON, 5)
		Gothic.crocket(m, q * V(1, 0, 1) + V(0, p.y + H + 0.2, 0) + o * 0.2, o, V(-o.z, 0, o.x), 0.6)
	turned(m, p, [[R * 1.02, H], [R * 1.20, H + 0.12], [R * 1.20, H + 0.30], [R * 1.02, H + 0.36]], TRIM, Gothic.MOULD, 24); turned(m, p, [[R * 1.24, H + 0.2], [R * 0.80, H + 1.5], [R * 0.42, H + 5.0], [0.04, H + 12.5]], ROOF, SLATE, 8, true, PI / 8); finial(m, p + V(0, H + 12.4, 0), 0.34)
	m.board(p + V(-R * 0.95, 4.15, 0), p + V(R * 0.95, 4.15, 0), 0.26, 0.26, Color("2a211c"), Vector3.UP, CARVED, 0.03); m.tube([p + V(-0.35, 4.0, 0), p + V(0.35, 4.0, 0)], [0.09, 0.09], BLACK, IRON, 8)
	turned(m, p, [[0.0, 3.98], [0.20, 3.94], [0.30, 3.80], [0.36, 3.40], [0.46, 3.00], [0.66, 2.66], [0.72, 2.56], [0.66, 2.54], [0.40, 3.00], [0.28, 3.60]], GILT.darkened(0.30), GOLD, 28); turned(m, p, [[0.375, 3.36], [0.40, 3.33], [0.395, 3.28]], GILT, GOLD, 28); m.tube([p + V(0, 3.6, 0), p + V(0, 2.62, 0)], [0.03, 0.04], BLACK, IRON, 6); m.ball(p + V(0, 2.54, 0), Vector3.ONE * 0.12, BLACK, IRON, 9, 6)
	m.tube([p + V(0, 4.1, 0.30), p + V(0, 3.6, 0.80), p + V(0, 2.4, 0.86), p + V(0, 0.9, 0.86)], [0.022, 0.022, 0.022, 0.026], Color("8d7a5a"), CARVED, 6); m.ball(p + V(0, 0.88, 0.86), V(0.045, 0.09, 0.045), Color("8d7a5a"), CARVED, 7, 5)

## What is left of a throne on the stairs: the seat is whole, the back broken off aslant, one arm gone.
static func throne(m: MB) -> void:
	var p := SEAT - V(0, 0.90, 0); var dark := BLACK.lightened(0.08)      # the slab under his feet, its edge broken
	for i in 5: m.box(Transform3D(Basis(Vector3.UP, m.r(-0.02, 0.02)), p + V(-1.26 + i * 0.63, -0.34, 0.42 + m.r(-0.06, 0.06))), V(0.62, 0.68, 2.3), TRIM.darkened(0.16 + 0.05 * (i % 2)), Gothic.DRESSED, 0.05)
	m.box(Transform3D(Basis.IDENTITY, p + V(0, 0.38, -0.12)), V(1.84, 0.80, 1.16), dark, Gothic.DRESSED, 0.05); m.box(Transform3D(Basis.IDENTITY, p + V(0, 0.83, -0.10)), V(2.00, 0.14, 1.30), TRIM.darkened(0.1), Gothic.DRESSED, 0.04)
	for sg in [-1.0, 1.0]: Gothic.head(m, p + V(sg * 0.62, 0.42, 0.47), 0.17, Basis.IDENTITY, TRIM.darkened(0.1))
	var top := [2.30, 2.85, 3.55, 3.10, 4.10, 4.70]
	for i in 6: var x := -0.85 + i * 0.34; m.box(Transform3D(Basis(Vector3.BACK, m.r(-0.02, 0.02)), p + V(x, top[i] / 2 - 0.2, -1.06)), V(0.33, top[i] + 0.4, 0.30), BLACK.lightened(0.05 + 0.03 * (i % 2)), Gothic.DRESSED, 0.05); m.tube([p + V(x, top[i] - 0.05, -1.06), p + V(x + 0.05, top[i] + 0.50, -1.08)], [0.17, 0.01], BLACK.lightened(0.06), Gothic.DRESSED, 4)
	m.box(Transform3D(Basis.IDENTITY, p + V(1.13, 1.38, -0.30)), V(0.24, 0.18, 1.40), TRIM.darkened(0.1), Gothic.DRESSED, 0.04); m.box(Transform3D(Basis.IDENTITY, p + V(1.13, 0.65, 0.22)), V(0.22, 1.34, 0.24), dark, Gothic.DRESSED, 0.04); Gothic.head(m, p + V(1.13, 1.40, 0.44), 0.19, Basis.IDENTITY, TRIM)
	m.box(Transform3D(Basis(Vector3.UP, 0.4) * Basis(Vector3.BACK, 0.5), p + V(-2.15, -0.30, 0.55)), V(0.26, 0.24, 1.3), TRIM.darkened(0.2), Gothic.DRESSED, 0.05)
	for i in 9: m.stone(p + V(-1.75 - m.r(0, 1.3), m.r(-0.55, -0.35), m.r(0.2, 1.5)), Vector3.ONE * m.r(0.07, 0.24), TRIM.darkened(0.3))

static func walls(s: int, sg: float) -> MB:   # one side: gate tower, long wall, corner tower, and what rises behind them
	var m := MB.new(s); var z := FRONT + 0.6; tower(m, V(sg * 11.6, 0, z), 3.0, 23, 11.5); block(m, V(sg * 20.5, 0, z), V(14, 11, 2.6), STONE); battlements(m, V(sg * 14, 11, z), V(sg * 26.5, 11, z), 2.4, STONE)
	Gothic.proud(m, Transform3D(Basis.IDENTITY, V(sg * 20.4, 0, z + 1.3)), 12.0, 9.0, 60, STONE.lightened(0.05), [[-sg * 2.2, 6.8, 1.4, 3.4], [sg * 1.8, 6.8, 1.4, 3.4]])
	var lo := minf(sg * 14.6, sg * 26.2); Gothic.arcade(m, V(lo, 9.55, z + 1.32), V(lo + 11.6, 9.55, z + 1.32), 0.56, 0.86, Vector3.BACK)
	Gothic.cage(m, V(sg * 25.6, 9.2, z + 1.35), V(0, 0, 1), 1.3); Gothic.briar(m, Transform3D(Basis.IDENTITY, V(sg * 22.2, 1.0, z + 1.34)), 7.5, 3.0, 6); Gothic.briar(m, Transform3D(Basis.IDENTITY, V(sg * 14.9, 1.0, z + 1.34)), 6.0, 1.2, 3)
	for x in [16.2, 20.2, 24.2]: Gothic.gargoyle(m, V(sg * x, 11.45, z + 1.75), 0.0, 0.85)
	for i in 3: var x := sg * (16.2 + i * 4.0); buttress(m, V(x, 0, z + 1.3), 9.6, 1.2, 1.7); if i < 2: lancet(m, Transform3D(Basis.IDENTITY, V(x + sg * 2.0, 4.4, z + 1.32)), 1.35, 4.6, FIRE, 0.15)
	block(m, V(sg * 20.5, 0.0, z + 1.4), V(14, 0.95, 0.8), STONE); block(m, V(sg * 20.5, 0.95, z + 1.4), V(14, 0.14, 0.9), TRIM, Gothic.MOULD); block(m, V(sg * 20.5, 1.09, z + 1.4), V(14, 0.22, 0.8), TRIM, CARVED, 0.0, 0.05); tower(m, V(sg * 29.0, 0, z + 0.8), 3.7, 17.5, 10.0); tower(m, V(sg * 17.0, 0, -25.5), 2.5, 29, 11.0); tower(m, V(sg * 24.0, 0, -28), 2.1, 24, 9.0)
	block(m, V(sg * 15.5, 0, -24), V(15, 19, 7), DARK); for q in [-1.0, 1.0]: quad(m, V(sg * 8, 19, -24 + q * 3.8), V(sg * 23, 19, -24 + q * 3.8), V(sg * 23, 24.5, -24), V(sg * 8, 24.5, -24), V(0, 0.6, q), ROOF, SLATE)
	Gothic.crest(m, V(sg * 8, 24.5, -24), V(sg * 23, 24.5, -24), 1.0)
	for i in 4: lancet(m, Transform3D(Basis.IDENTITY, V(sg * (10.0 + i * 3.1), 13.0, -20.47)), 1.0, 4.2, FIRE, 0.12)
	return m

static func court(s: int) -> MB:   # floor, stairs, the low wall at the edge of the cliff, stands for fire and kings
	var m := MB.new(s); m.face([V(-22.5, 0.13, 13.4), V(22.5, 0.13, 13.4), V(22.5, 0.13, -15.4), V(-22.5, 0.13, -15.4)], Vector3.UP, STONE.lightened(0.08), FLOOR)
	for i in 18: var y := 0.13 + i * 0.16; var z := -9.0 - i * 0.30; block(m, V(0, y - 0.03, (z + FRONT + 2.6) / 2 - 0.55), V(11.5 - i * 0.05, 0.18, z - FRONT - 2.1), TRIM.darkened(0.30), Gothic.DRESSED); _tread(m, 11.6 - i * 0.05, y + 0.07, z, i)
	for i in 26: var k := m.rng.randi() % 16; var sg := 1.0 if i % 2 else -1.0; var q := m.r(0.045, 0.13); m.stone(V(sg * m.r(2.2, 5.5), 0.31 + k * 0.16 + q * 0.4, -9.10 - k * 0.30 + m.r(-0.04, 0.05)), V(q, q * 0.7, q * 0.9), TRIM.darkened(m.r(0.15, 0.4)), 6)      # what has fallen on them
	for sg in [-1.0, 1.0]:
		for i in 3: var z := -8.6 - i * 2.2; block(m, V(sg * 6.9, 0, z), V(2.0, 1.2 + i * 1.0, 2.2), STONE); Gothic.quoins(m, V(sg * 6.9, 0, z), V(2.0, 1.2 + i * 1.0, 2.2), TRIM.darkened(0.08), true, 0.72); _slab(m, V(sg * 6.9, 1.2 + i * 1.0, z), V(2.25, 0.24, 2.3))
		figure(m, V(sg * 6.9, 1.44, -8.6), 2.0); brazier(m, V(sg * 6.9, 3.44, -13.0), 1.0)
		for q in [-6.2, 0.0, 6.2]: _slab(m, V(sg * 17.6, 0, q), V(2.3, 0.5, 2.3)); block(m, V(sg * 17.6, 0.5, q), V(1.8, 1.5, 1.8), STONE); Gothic.quoins(m, V(sg * 17.6, 0.5, q), V(1.8, 1.5, 1.8), TRIM.darkened(0.08), true, 0.6); _slab(m, V(sg * 17.6, 2.0, q), V(2.1, 0.28, 2.1)); figure(m, V(sg * 17.6, 2.28, q), 2.35, -sg * PI / 2)
		for q in [-3.1, 3.1, 9.6]: block(m, V(sg * 17.8, 0, q), V(1.0, 0.9, 1.0), STONE); Gothic.quoins(m, V(sg * 17.8, 0, q), V(1.0, 0.9, 1.0), TRIM.darkened(0.08), true, 0.42); brazier(m, V(sg * 17.8, 0.9, q), 0.9)
		parapet(m, V(sg * 19.6, 0, -12.4), V(sg * 19.6, 0, 11.4)); parapet(m, V(sg * 19.6, 0, 12.6), V(sg * 5.4, 0, 12.6))
		for i in 7: m.stone(V(sg * m.r(3.6, 5.4), 0.2, m.r(11.6, 13.4)), Vector3.ONE * m.r(0.16, 0.42), TRIM.darkened(0.3))      # here the wall has fallen into the sea
		block(m, V(sg * 4.9, 0, 12.6), V(0.8, 0.62, 0.55), STONE, BLOCKS, 0.1)
	throne(m); return m

## The front of one stair, its top at y and its lip at z: stones of unlike length, worn hollow in the middle where people walked, some with a corner gone, some sunk.
static func _tread(m: MB, W: float, y: float, z: float, row: int) -> void:
	var x := -W / 2
	while x < W / 2 - 0.02:
		var w := m.r(0.55, 1.45); if W / 2 - x - w < 0.45: w = W / 2 - x
		var mid := x + w / 2; x += w; var worn := exp(-mid * mid / 5.0); var c := TRIM.darkened(m.r(0.02, 0.20)).lightened(0.06 * worn)
		if absf(mid) > 2.0 and m.rng.randf() < 0.09:      # broken in two, the smaller half tipped forward
			var cut := m.r(0.3, 0.6); var a := w * cut; Mason.hewn(m, Transform3D(Basis(Vector3.UP, 0.03), V(mid - w / 2 + a / 2, y - 0.09, z - 0.24)), V(a - 0.03, 0.18, 0.50), c, 0.030, Mason.HEWN, 0.8); Mason.hewn(m, Transform3D(Basis.from_euler(V(m.r(0.04, 0.12), m.r(-0.08, 0.08), m.r(-0.05, 0.05))), V(mid + w / 2 - (w - a) / 2, y - 0.115, z - 0.21)), V(w - a - 0.05, 0.17, 0.48), c.darkened(0.08), 0.035, Mason.HEWN, 1.0); continue
		Mason.hewn(m, Transform3D(Basis.from_euler(V(m.r(-0.006, 0.010), m.r(-0.008, 0.008), m.r(-0.005, 0.005))), V(mid, y - 0.09 - 0.012 * worn, z - 0.25 + m.r(-0.02, 0.02))), V(w - 0.014, 0.18, 0.52), c, 0.020 + 0.010 * worn, Mason.HEWN, 0.35)
	if row % 3 == 1: for e: float in [-1.0, 1.0]: Mason.tuft(m, V(e * m.r(3.4, W / 2 - 0.3), y - 0.16, z + 0.02), m.r(0.08, 0.16))
## A slab of four unlike stones, its foot at p.
static func _slab(m: MB, p: Vector3, s: Vector3) -> void:
	var a := s.x * m.r(0.38, 0.62); var b := s.z * m.r(0.38, 0.62)
	for q in [[0.0, a, 0.0, b], [a, s.x, 0.0, s.z * 0.5], [a, s.x, s.z * 0.5, s.z], [0.0, a, b, s.z]]: Mason.hewn(m, Transform3D(Basis.IDENTITY, p + V((q[0] + q[1]) / 2 - s.x / 2, s.y / 2, (q[2] + q[3]) / 2 - s.z / 2)), V(q[1] - q[0] - 0.012, s.y + m.r(-0.008, 0.008), q[3] - q[2] - 0.012), TRIM.darkened(m.r(0, 0.12)), 0.038, Mason.HEWN, 0.6)
## A row of coping or footing stones from a to b, tall and deep; gone: how many are missing.
static func _row(m: MB, a: Vector3, b: Vector3, tall: float, deep: float, col: Color, gone := 0.0) -> void:
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var x := 0.0
	while x < L - 0.02:
		var w := m.r(0.62, 1.25); if L - x - w < 0.4: w = L - x
		var mid := a + d * (x + w / 2); x += w
		if m.rng.randf() < gone: m.stone(mid + V(-d.z, 0, d.x) * m.r(-0.7, 0.7) - V(0, a.y - 0.16, 0), V(0.26, 0.15, 0.20), col.darkened(0.1), 7); continue
		Mason.hewn(m, Transform3D(Basis.from_euler(V(m.r(-0.012, 0.012), yaw + m.r(-0.012, 0.012), m.r(-0.012, 0.012))), mid + V(0, tall / 2, 0)), V(w - 0.016, tall, deep + m.r(-0.025, 0.025)), col.darkened(m.r(0, 0.16)), 0.032, Mason.HEWN, 0.45)
static func parapet(m: MB, a: Vector3, b: Vector3) -> void:   # a low wall with an open pattern of small arches
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var n := int(L / 0.62); _row(m, a, b, 0.25, 0.70, STONE.lightened(0.05)); _row(m, a + V(0, 0.25, 0), b + V(0, 0.25, 0), 0.17, 0.60, TRIM); _row(m, a + V(0, 1.06, 0), b + V(0, 1.06, 0), 0.20, 0.64, TRIM.lightened(0.04), 0.05)
	for i in n: 
		var p := a + d * L * (i + 0.5) / n; Mason.hewn(m, Transform3D(Basis(Vector3.UP, yaw), p + V(0, 0.46, 0)), V(0.27, 0.09, 0.27), TRIM, 0.018)
		if m.rng.randf() < 0.10: m.tube([p + V(0, 0.48, 0), p + V(0, 0.56, 0), p + V(0.02, m.r(0.62, 0.75), 0)], [0.11, 0.115, 0.06], TRIM, CARVED, 9, 0.12); continue      # snapped off
		m.tube([0.50, 0.53, 0.56, 0.66, 0.74, 0.80, 0.90, 0.97, 1.00].map(func(y: float) -> Vector3: return p + V(0, y, 0)), [0.10, 0.10, 0.075, 0.118, 0.105, 0.070, 0.062, 0.085, 0.085], TRIM.darkened(m.r(0, 0.12)), CARVED, 10); Mason.hewn(m, Transform3D(Basis(Vector3.UP, yaw), p + V(0, 1.03, 0)), V(0.25, 0.07, 0.25), TRIM, 0.015)
	for i in int(L / 6.0) + 1:
		var p := a + d * minf(L, i * L / int(L / 6.0))
		for k in 4: Mason.hewn(m, Transform3D(Basis(Vector3.UP, yaw + m.r(-0.015, 0.015)), p + V(0, 0.18 + 0.3625 * k, 0)), V(0.94 if k == 0 else 0.86 - 0.03 * (k % 2), 0.355, 0.94 if k == 0 else 0.83 + 0.03 * (k % 2)), STONE.lightened(0.05).darkened(m.r(0, 0.14)), 0.035, Mason.HEWN, 0.6)
		Mason.hewn(m, Transform3D(Basis(Vector3.UP, yaw), p + V(0, 1.53, 0)), V(1.0, 0.16, 1.0), TRIM, 0.03, Mason.HEWN, 0.6)
		if m.rng.randf() < 0.25: m.stone(p + V(0, 1.72, 0), V(0.30, 0.20, 0.28), TRIM, 8)      # its point is broken off
		else: turned(m, p, [[0.62, 1.61], [0.50, 1.68], [0.44, 1.70], [0.02, 2.38]], TRIM, CARVED, 4, true, yaw + PI / 4); m.ball(p + V(0, 2.40, 0), Vector3.ONE * 0.075, TRIM, CARVED, 9, 6)

static func brazier(m: MB, p: Vector3, k: float) -> void:   # three legs, a basket, coals
	for i in 3: var a := TAU * i / 3 + 0.5; m.tube([p + V(cos(a) * 0.42, 0, sin(a) * 0.42) * k, p + V(cos(a) * 0.16, 0.6, sin(a) * 0.16) * k, p + V(cos(a) * 0.44, 1.12, sin(a) * 0.44) * k], [0.05 * k, 0.04 * k, 0.04 * k], BLACK, IRON, 6)
	turned(m, p, [[0.08 * k, 0.66 * k], [0.34 * k, 0.80 * k], [0.50 * k, 1.08 * k], [0.46 * k, 1.08 * k], [0.30 * k, 0.90 * k]], BLACK, IRON, 16); turned(m, p, [[0.52 * k, 1.05 * k], [0.52 * k, 1.12 * k]], GILT, GOLD, 16)
	for i in 8: var a := TAU * i / 8; m.tube([p + V(cos(a) * 0.5, 1.08, sin(a) * 0.5) * k, p + V(cos(a) * 0.60, 1.42, sin(a) * 0.60) * k], [0.035 * k, 0.005], BLACK, IRON, 5)
	for i in 9: m.ball(p + V(m.r(-0.25, 0.25), 1.0, m.r(-0.25, 0.25)) * k, Vector3.ONE * m.r(0.08, 0.15) * k, Color("ff5a18"), Gothic.EMBER, 6, 4)

# ---------------------------------------------------------------- cliff and sea
static func outline(isle: Array, step := 0.55) -> Array:   # the edge of the cliff as close points, softly rounded
	var q := []; var out := []
	for i in isle.size() - 1:
		var a := Vector2(isle[i][0], isle[i][1]); var b := Vector2(isle[i + 1][0], isle[i + 1][1]); var p0: Vector2 = a if i == 0 else Vector2(isle[i - 1][0], isle[i - 1][1]); var p3: Vector2 = b if i + 2 >= isle.size() else Vector2(isle[i + 2][0], isle[i + 2][1]); var n := maxi(1, int(a.distance_to(b) / step))
		for k in n: q.append(a.cubic_interpolate(b, p0, p3, float(k) / n))
	q.append(Vector2(isle[-1][0], isle[-1][1]))
	for i in q.size(): var d: Vector2 = (q[mini(i + 1, q.size() - 1)] - q[maxi(i - 1, 0)]).normalized(); out.append([q[i], Vector2(-d.y, d.x)])
	return out

static func cliff(s: int, isle: Array, low: float) -> MB:
	var m := MB.new(s); var l := outline(isle); var n := FastNoiseLite.new(); n.seed = s; n.frequency = 0.09; n.fractal_octaves = 4; var rows := 34; var k := m.v.size(); var g := []; var mid := V(0, 0, -8)
	for j in rows + 1:
		var t := float(j) / rows; var y := lerpf(0.16, low - 2.5, t)
		for i in l.size():
			var p: Vector2 = l[i][0]; var o: Vector2 = l[i][1]; if o.dot(p - Vector2(mid.x, mid.z)) < 0: o = -o
			var big := n.get_noise_3d(p.x * 0.8, y * 0.55, p.y * 0.8); var rib := 1.0 - absf(n.get_noise_3d(p.x * 2.6, y * 0.35, p.y * 2.6)) * 2.0; var ledge := absf(fposmod(y * 0.42 + big * 1.4, 1.0) - 0.5); var fine := n.get_noise_3d(p.x * 9.0, y * 7.0, p.y * 9.0)
			var far := (0.9 + big * 2.8 + rib * 1.5 * t + ledge * 1.3 + fine * 0.8 + t * t * 4.5) * smoothstep(0.0, 0.10, t); g.append(V(p.x + o.x * far, y + fine * 0.35 * smoothstep(0.0, 0.1, t), p.y + o.y * far))
	var w := l.size()
	for j in rows + 1:
		for i in w:
			var a: Vector3 = g[j * w + mini(i + 1, w - 1)] - g[j * w + maxi(i - 1, 0)]; var b: Vector3 = g[mini(j + 1, rows) * w + i] - g[maxi(j - 1, 0) * w + i]; var nn := a.cross(b).normalized(); var q: Vector3 = g[j * w + i]; if nn.dot(q - mid - V(0, q.y, 0)) < 0: nn = -nn;
			m.point(q, nn, ROCK, Vector2(i * 0.55, q.y), CLIFF)
	for j in rows: for i in w - 1: var a := k + j * w + i; m.tri(a, a + 1, a + w); m.tri(a + 1, a + w + 1, a + w)
	for i in 34:   # what has fallen off lies in the surf
		var q: Array = l[m.rng.randi() % l.size()]; var p: Vector2 = q[0]; if p.y < -8: continue
		var o: Vector2 = q[1]; if o.dot(p - Vector2(0, -8)) < 0: o = -o
		p += o * m.r(6.0, 11.0); var c := m.v.size(); m.stone(V(p.x, low + m.r(-0.4, 0.5), p.y), V(m.r(0.7, 2.2), m.r(0.9, 2.6), m.r(0.7, 2.2)), ROCK.darkened(0.2)); for e in range(c, m.v.size()): m.uv2[e] = Vector2(CLIFF, 0); m.uv[e] = Vector2(m.v[e].x + m.v[e].z, m.v[e].y)
	return m

static func shore(isle: Array) -> ImageTexture:   # metres from the cliff, for the foam
	var l := outline(isle, 2.0).map(func(q): return q[0]); var im := Image.create_empty(96, 96, false, Image.FORMAT_RF); var poly := PackedVector2Array(l)
	for y in 96: for x in 96:
		var p := Vector2(x - 47.5, y - 47.5); var d := 99.0
		if Geometry2D.is_point_in_polygon(p, poly): d = 0.0
		else: for i in l.size() - 1: d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, l[i], l[i + 1])))
		im.set_pixel(x, y, Color(clampf((d - 5.0) / 16.0, 0, 1), 0, 0))
	return ImageTexture.create_from_image(im)

# ---------------------------------------------------------------- into the world
const SUN := Vector3(0.0, 0.62, -0.78)      # seen from the court it stands behind the crown of the keep
static func build(w: Node3D) -> Dictionary:   # w: the world (world.gd). Gives back what the films want to move: stuff (the material), sky, sea
	var t0 := Time.get_ticks_msec(); var stuff: ShaderMaterial = w.sm("castle", {"heart": HEART}); var root := Node3D.new(); root.name = "lau-dai"; w.layer[4].add_child(root); var low: float = w.plan.sea; var isle: Array = w.plan.isle; var tris := 0
	for q in [["cong", gatehouse(5)], ["thap-chinh", keep(6)], ["canh-trai", walls(7, -1.0)], ["canh-phai", walls(8, 1.0)], ["san", court(9)], ["vach-da", cliff(10, isle, low)]]:
		var i := MeshInstance3D.new(); i.name = q[0]; i.mesh = q[1].mesh(stuff); tris += q[1].ix.size() / 3; root.add_child(i)
	var cloth := MB.new(12); var red := Color("4e0d17")
	for q in [-1, 1].map(func(sg): return [sg * 11.6, 21.6, FRONT + 4.02, 2.2, 11.0]) + [-1, 1].map(func(sg): return [sg * 29.0, 16.0, FRONT + 5.62, 2.2, 9.5]): banner(cloth, V(q[0], q[1], q[2]), q[3], q[4], red)
	var f := MeshInstance3D.new(); f.mesh = cloth.mesh(w.sm("plant", {"sway": 0.22, "push": 0.0, "lucent": 0.35})); root.add_child(f)
	var sky := MeshInstance3D.new(); var ball := SphereMesh.new(); ball.radius = 260; ball.height = 520; ball.radial_segments = 48; ball.rings = 24; sky.mesh = ball; sky.position.y = low; sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; sky.material_override = w.sm("castle_sky", {"sun_way": SUN}); root.add_child(sky)
	var sea := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(520, 520); pl.subdivide_width = 130; pl.subdivide_depth = 130; sea.mesh = pl; sea.position.y = low; sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; sea.material_override = w.sm("castle_sea", {"shore": shore(isle), "area": Vector4(-48, -48, 96, 96), "sun_way": SUN}); root.add_child(sea)
	# fires and the light that falls from the gate and the windows
	for sg in [-1.0, 1.0]:
		for q in [V(6.9, 4.5, -13.0), V(17.8, 1.85, -3.1), V(17.8, 1.85, 3.1), V(17.8, 1.85, 9.6)]:
			var p := V(sg * q.x, q.y, q.z); w.lamp(p + V(0, 0.75, 0), Color("ff7a34"), 3.4, 9.0, q.z > -4 and q.z < 0); for i in 2: var fl := MeshInstance3D.new(); var fm := QuadMesh.new(); fm.size = Vector2(0.95, 1.35) * (1.0 - 0.2 * i); fl.mesh = fm; fl.material_override = w.sm("flame", {"seed": i * 3.7 + p.x + p.z, "power": 2.2}); fl.position = p + V(0.05 * i, 0.50, 0.04 * i); fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; w.layer[6].add_child(fl)
		glow(root, V(sg * 11, 9, FRONT + 9), Color("ff7a40"), 3.2, 14); glow(root, V(sg * 22, 7, FRONT + 8), Color("ff6a34"), 3.6, 14); glow(root, V(sg * 6, 41, -20), Color("ff4a24"), 9.0, 18)
	glow(root, V(0, 6.0, FRONT + 4.0), Color("ff5424"), 4.2, 11); glow(root, V(0, 22, FRONT + 7), Color("ff6a34"), 5.0, 15); glow(root, V(0, 31, -17), Color("8a7cff"), 7.0, 22)
	glow(root, V(0, 7.0, 4.5), Color("b9b4ff"), 4.0, 14); glow(root, V(-5.5, 5.5, -7.5), Color("ff6a34"), 3.4, 10); glow(root, V(5.5, 5.5, -7.5), Color("ff6a34"), 3.4, 10)      # cold light on whoever stands in the ring, fire along his edges
	for sg in [-1.0, 1.0]:   # what stops feet
		w.solid(V(sg * 6.9, 0, -10.8), 0, Vector2(2.2, 6.6)); w.solid(V(sg * 19.6, 0, -0.5), 0, Vector2(0.8, 25)); w.solid(V(sg * 12.5, 0, 12.6), 0, Vector2(14.4, 0.7)); w.solid(V(sg * 14.0, 0, -13.0), 0, Vector2(14, 5))
		for q in [-6.2, 0.0, 6.2]: w.solid(V(sg * 17.6, 0, q), 0, Vector2(2.1, 2.1))
		for q in [-3.1, 3.1, 9.6]: w.solid(V(sg * 17.8, 0, q), 0, Vector2(1.0, 1.0))
	w.solid(V(0, 0, -12.0), 0, Vector2(12, 5.6)); w.solid(V(0, 0, 13.3), 0, Vector2(11, 0.5)); print("castle: ", tris, " triangles in ", Time.get_ticks_msec() - t0, " ms"); return {"stuff": stuff, "sky": sky.material_override, "sea": sea.material_override, "root": root}

static func glow(at: Node3D, p: Vector3, col: Color, power: float, reach: float) -> void: var l := OmniLight3D.new(); l.position = p; l.light_color = col; l.light_energy = power; l.omni_range = reach; l.omni_attenuation = 0.9; l.light_specular = 0.3; l.light_volumetric_fog_energy = 0.3; at.add_child(l)

## A long cloth with the crown of ten points in gold, forked below.
static func banner(l: MB, p: Vector3, wide: float, tall: float, col: Color) -> void:
	var ph := l.r(0, 6); l.board(p + V(-wide / 2 - 0.2, 0.05, 0), p + V(wide / 2 + 0.2, 0.05, 0), 0.1, 0.1, Color(GILT, 0))
	var hang := func(u: float, t: float) -> Vector3:
		var fork := absf(u - 0.5) * 2.0; return p + V((u - 0.5) * wide, -t * (tall - (1.0 - fork) * wide * 0.45 * smoothstep(0.6, 1.0, t)), 0.10 * sin(u * 9.0 + ph + t * 4.0) * t + 0.12) + V(0, (0.5 + 0.5 * sin(u * 31.0 + ph * 3.0)) * (0.5 + 0.5 * sin(u * 13.0 + ph)) * tall * 0.13 * smoothstep(0.75, 1.0, t), 0)
	var dye := func(u: float, t: float) -> Color:
		var c := col.darkened(0.25 * t); var x := (u - 0.5) * 2.0; var y := (t * tall - wide * 0.95) / wide * 1.7; var gold := absf(x) > 0.86 or t < 0.02
		if absf(x) < 0.56 and y > -0.55 and y < 0.42: var k := absf(fposmod((x + 0.56) / 1.12 * 5.0, 1.0) - 0.5) * 2.0; gold = gold or y > 0.16 or y > -0.5 + k * 0.62
		if gold: c = GILT.darkened(0.15 + 0.2 * t)
		c.a = clampf(t * 0.8, 0, 1); return c
	l.sheet(hang, 20, 36, dye, MB.CLOTH, Vector2(wide, tall), Vector3.BACK)
