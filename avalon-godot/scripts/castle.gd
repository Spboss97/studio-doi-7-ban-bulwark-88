class_name Castle
extends RefCounted
## The dark castle of the Nameless King, on a cliff over the sea: gate, towers, the keep that wears a crown, the court where he is fought, the cliff, the sea and the sky.
## Everything is sculpted here. A map asks for it with "castle": true, "isle": the outline of the cliff, "sea": how low the water lies. Its front looks to +z.

const BLOCKS: int = 0; const SLATE: int = 1; const CARVED: int = 2; const GOLD: int = 3; const GLASS: int = 4; const CLIFF: int = 5; const FLOOR: int = 6; const IRON: int = 7
const STONE := Color("47474f"); const DARK := Color("33333c"); const TRIM := Color("6a6a74"); const ROOF := Color("2a2c42"); const GILT := Color("c9a045"); const FIRE := Color("ff6a26"); const BLOOD := Color("ff2f1c"); const BLACK := Color("23222b"); const ROCK := Color("4a4650")
const HEART := Vector2(0, 2.5)      # the middle of the court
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

## A window: the light in it, a frame of carved stone, a post in the middle when it is wide.
static func lancet(m: MB, t: Transform3D, w: float, h: float, lit: Color, frame := 0.11, col := TRIM) -> void:
	var l := arch(w, h); var k := m.v.size(); var out := t.basis * Vector3.BACK
	m.point(t * V(0, h * 0.45, 0.03), out, lit, Vector2(0, h * 0.45), GLASS)
	for q in l: m.point(t * (q + V(0, 0, 0.03)), out, lit, Vector2(q.x, q.y), GLASS)
	for i in l.size() - 1: m.tri(k, k + 1 + i, k + 2 + i)
	m.tri(k, k + l.size(), k + 1); m.tube(l.map(func(q): return t * (q * V(1.0 + frame / w, 1.0, 1) + V(0, 0, 0.05))), l.map(func(_q): return Vector2(frame, frame * 1.4)), col, CARVED, 6, 0.0, Vector3.ZERO)
	m.board(t * V(-w / 2 - frame * 2, -frame * 0.6, 0.10), t * V(w / 2 + frame * 2, -frame * 0.6, 0.10), frame * 2.6, frame * 1.6, col, Vector3.UP, CARVED)
	if w > 0.8:
		m.tube([t * V(0, 0, 0.06), t * V(0, h - w * 0.62, 0.06)], [frame * 0.6, frame * 0.6], col, CARVED, 6)
		for sg in [-1.0, 1.0]: var a := arch(w / 2, h - w * 0.55, 6); m.tube(a.map(func(q): return t * (q + V(sg * w / 4, 0, 0.06))), a.map(func(_q): return frame * 0.5), col, CARVED, 5)
		_ring(m, t * Transform3D(Basis.IDENTITY, V(0, h - w * 0.50, 0.06)), w * 0.17, frame * 0.5, col, CARVED, 12)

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
	for i in 3: for s in 4: var a := PI / 4 + s * PI / 2; var y := h * (0.54 + i * 0.13); var r := w * (0.80 - 0.23 * i); m.ball(p + V(cos(a) * r, y, sin(a) * r), Vector3.ONE * w * 0.13, col, CARVED, 6, 4)
	if gold: m.ball(p + V(0, h, 0), Vector3.ONE * w * 0.17, GILT, GOLD, 8, 6)

static func battlements(m: MB, a: Vector3, b: Vector3, thick: float, col: Color, tall := 1.0) -> void:   # brackets, a walk, teeth
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var out := V(-d.z, 0, d.x); var n := maxi(2, int(L / 1.7))
	block(m, (a + b) / 2, V(L, 0.55, thick + 0.9), col, CARVED, yaw); block(m, (a + b) / 2 + V(0, 0.5, 0), V(L, 0.45 * tall, thick + 0.7), col, BLOCKS, yaw)
	for i in int(L / 0.8): var p := a + d * (i + 0.5) * 0.8; for sg in [-1.0, 1.0]: block(m, p + out * sg * (thick / 2 + 0.2) - V(0, 0.5, 0), V(0.28, 0.52, 0.42), col, CARVED, yaw)
	for i in n:
		var p := a + d * L * (i + 0.5) / n + V(0, 0.5 + 0.45 * tall, 0)
		for sg in [-1.0, 1.0]: var q: Vector3 = p + out * sg * (thick / 2 + 0.15); block(m, q, V(0.95, 0.95 * tall, 0.42), col, BLOCKS, yaw); block(m, q + V(0, 0.95 * tall, 0), V(1.05, 0.40, 0.52), col, CARVED, yaw, 0.75)

## A round tower: a spreading foot, belts, windows, a crown of teeth on brackets, a slate roof that flares at its eaves.
static func tower(m: MB, p: Vector3, R: float, tall: float, roof: float, lit := FIRE, face := PI / 2, rows := 3) -> void:
	turned(m, p, [[R * 1.28, 0], [R * 1.22, 1.4], [R * 1.04, 3.2], [R, 3.6], [R * 0.97, tall]], STONE)
	for y in [3.4, tall * 0.42, tall * 0.70]: turned(m, p, [[R * 1.0, y - 0.18], [R * 1.09, y], [R * 1.09, y + 0.22], [R * 0.98, y + 0.42]], TRIM, CARVED)
	turned(m, p, [[R * 0.97, tall - 1.2], [R * 1.22, tall - 0.1], [R * 1.22, tall + 1.0]], DARK); var n := int(TAU * R * 1.2 / 1.55)
	for i in n: var a := TAU * i / n; var q := p + V(cos(a) * R * 1.15, 0, sin(a) * R * 1.15); block(m, q + V(0, tall + 0.95, 0), V(0.85, 0.95, 0.4), STONE, BLOCKS, PI / 2 - a); block(m, q + V(0, tall + 1.9, 0), V(0.95, 0.36, 0.5), TRIM, CARVED, PI / 2 - a, 0.75)
	for i in n * 2: var a := TAU * (i + 0.5) / (n * 2); block(m, p + V(cos(a) * R * 1.08, tall - 1.15, sin(a) * R * 1.08), V(0.24, 0.95, 0.5), TRIM, CARVED, PI / 2 - a)
	if roof > 0:
		turned(m, p, [[R * 0.92, tall + 0.8], [R * 0.92, tall + 2.0]], DARK); turned(m, p, [[R * 1.12, tall + 1.75], [R * 0.86, tall + 2.5], [R * 0.60, tall + 2.0 + roof * 0.30], [R * 0.32, tall + 2.0 + roof * 0.62], [0.05, tall + 2.0 + roof]], ROOF, SLATE)
		turned(m, p, [[R * 1.13, tall + 1.66], [R * 1.15, tall + 1.80], [R * 1.08, tall + 1.92]], GILT, GOLD); finial(m, p + V(0, tall + 1.9 + roof, 0), R * 0.16)
		for i in 4: var a := face + (i - 1.5) * 0.9; var o := V(cos(a), 0, sin(a)); lancet(m, Transform3D(Basis(Vector3.UP, PI / 2 - a), p + o * R * 0.93 + V(0, tall + 0.95, 0)), 0.34, 0.95, lit, 0.05)
	for j in rows:
		var y := lerpf(4.6, tall - 4.6, float(j) / maxi(1, rows - 1))
		for i in 3: var a := face + (i - 1) * 0.95 + (0.32 if j % 2 else 0.0); var o := V(cos(a), 0, sin(a)); lancet(m, Transform3D(Basis(Vector3.UP, PI / 2 - a), p + o * R * 0.985 + V(0, y, 0)), 0.55, 2.0, lit if m.rng.randf() < 0.8 else BLACK, 0.10)

static func finial(m: MB, p: Vector3, s: float) -> void:   # a gold needle with a small crown
	m.tube([p, p + V(0, s * 6, 0)], [s * 0.35, 0.015], GILT, GOLD, 7); m.ball(p + V(0, s * 1.4, 0), V(s, s * 0.8, s), GILT, GOLD, 10, 7)
	for i in 6: var a := TAU * i / 6; var o := V(cos(a), 0, sin(a)); m.tube([p + V(0, s * 2.4, 0) + o * s * 0.5, p + V(0, s * 3.1, 0) + o * s * 1.15, p + V(0, s * 4.2, 0) + o * s * 1.05], [s * 0.16, s * 0.18, 0.01], GILT, GOLD, 5)

static func buttress(m: MB, p: Vector3, tall: float, wide := 1.3, deep := 1.6) -> void:   # leans against a wall behind it, in three steps, with a little tower on top
	for i in 3: var h: float = tall * [0.42, 0.32, 0.26][i]; var y: float = tall * [0.0, 0.42, 0.74][i]; var k: float = [1.0, 0.8, 0.6][i]; block(m, p + V(0, y, deep * k / 2), V(wide * (1.0 - 0.1 * i), h, deep * k), STONE); block(m, p + V(0, y + h, deep * k / 2), V(wide * (1.06 - 0.1 * i), 0.5, deep * k * 1.06), TRIM, CARVED, 0.0, 0.35)
	spire(m, p + V(0, tall + 0.2, deep * 0.32), wide * 0.62, 3.4)

# ---------------------------------------------------------------- the parts of the castle
static func gatehouse(s: int) -> MB:
	var m := MB.new(s); var z := FRONT; block(m, V(0, 0, z - 4.5), V(19, 17, 9), STONE)
	# the gate: arch within arch, each deeper; then the grating and the glow of the hall behind it
	portal(m, Transform3D(Basis.IDENTITY, V(0, 2.9, z + 2.6)), 6.4, 9.0, 9.4, 8.6, 5.2, 2.7, STONE)
	for i in 5: var k := 1.0 - i * 0.085; var l := arch(6.4 * k, 9.0 * k, 12); m.tube(l.map(func(q): return q + V(0, 2.9, z + 2.62 - i * 0.44)), l.map(func(_q): return 0.24 if i % 2 == 0 else 0.15), GILT if i == 1 else TRIM, GOLD if i == 1 else CARVED, 8)
	for sg in [-1.0, 1.0]:   # the edge of the gable, its crockets
		m.board(V(sg * 5.0, 11.2, z + 2.6), V(0, 16.9, z + 2.6), 0.55, 0.4, TRIM, Vector3.BACK, CARVED); for i in 6: var q := V(sg * 4.8, 11.6, z + 2.7).lerp(V(0, 17.1, z + 2.7), (i + 0.5) / 6); m.ball(q + V(sg * 0.12, 0.2, 0), V(0.2, 0.26, 0.2), TRIM, CARVED, 7, 5)
		block(m, V(sg * 5.4, 0, z + 1.6), V(1.5, 11.4, 2.6), STONE); spire(m, V(sg * 5.4, 11.4, z + 1.9), 1.0, 5.2)
		for i in 2: figure(m, V(sg * 5.4, 4.4 + i * 3.6, z + 3.0), 1.45)
	var k := m.v.size(); var l := arch(5.0, 7.4, 12); m.point(V(0, 5.6, z + 0.2), Vector3.BACK, Color("c3240f"), Vector2(0, 3), GLASS)
	for q in l: m.point(q + V(0, 2.9, z + 0.2), Vector3.BACK, Color("4a0d08"), Vector2(q.x, q.y), GLASS)
	for i in l.size() - 1: m.tri(k, k + 1 + i, k + 2 + i)
	for i in 9: var x := -2.2 + i * 0.55; m.board(V(x, 3.4 + absf(x) * 0.02, z + 0.55), V(x, 10.2 - absf(x) * 1.25, z + 0.55), 0.13, 0.13, BLACK, Vector3.BACK, IRON); turned(m, V(x, 2.95, z + 0.55), [[0.01, 0], [0.10, 0.45]], BLACK, IRON, 4, true)
	for i in 10: var y := 3.9 + i * 0.6; var w := 2.45 if y < 6.6 else maxf(0.3, 2.45 - (y - 6.6) * 0.62); m.board(V(-w, y, z + 0.6), V(w, y, z + 0.6), 0.12, 0.08, BLACK, Vector3.UP, IRON)
	# the rose: a black disc with a burning rim, like the sun above it
	var c := Transform3D(Basis.IDENTITY, V(0, 13.4, z + 2.75)); m.ball(c * V(0, 0, 0), V(0.62, 0.62, 0.12), BLACK, IRON, 20, 6); _ring(m, c, 0.72, 0.09, GILT, GOLD, 28)
	for i in 10: var a := TAU * i / 10 + PI / 2; m.tube([c * V(cos(a) * 0.75, sin(a) * 0.75, 0), c * V(cos(a) * 1.35, sin(a) * 1.35, 0.02)], [0.09, 0.015], GILT, GOLD, 5)
	c = Transform3D(Basis.IDENTITY, V(0, 21.2, z + 0.12)); block(m, V(0, 17, z - 3), V(11.5, 7.4, 6), STONE)   # the upper storey with the great window
	k = m.v.size(); m.point(c.origin, Vector3.BACK, Color("ff9a45"), Vector2.ZERO, GLASS); for i in 41: var a := TAU * i / 40; m.point(c * V(cos(a) * 2.7, sin(a) * 2.7, 0), Vector3.BACK, BLOOD, Vector2(cos(a), sin(a)) * 2.7, GLASS)
	for i in 40: m.tri(k, k + 1 + i, k + 2 + i)
	for q in [[2.8, 0.26, TRIM, CARVED], [2.35, 0.09, TRIM, CARVED], [1.25, 0.12, TRIM, CARVED]]: _ring(m, Transform3D(c.basis, c.origin + V(0, 0, 0.12)), q[0], q[1], q[2], q[3], 40)
	m.ball(c.origin + V(0, 0, 0.1), V(1.12, 1.12, 0.16), BLACK, IRON, 28, 6); for i in 20: var a := TAU * i / 20; m.tube([c * V(cos(a) * 1.25, sin(a) * 1.25, 0.12), c * V(cos(a) * 2.75, sin(a) * 2.75, 0.12)], [0.075, 0.075], TRIM, CARVED, 5)
	for i in 10: var a := TAU * (i + 0.5) / 10; _ring(m, Transform3D(Basis.IDENTITY, c * V(cos(a) * 1.95, sin(a) * 1.95, 0.12)), 0.33, 0.05, TRIM, CARVED, 10)
	m.face([V(-5.75, 24.4, z), V(5.75, 24.4, z), V(0, 31.0, z)], Vector3.BACK, STONE, BLOCKS)
	for sg in [-1.0, 1.0]:   # its gable and roof
		m.board(V(sg * 6.1, 24.3, z + 0.1), V(0, 31.3, z + 0.1), 0.6, 0.6, TRIM, Vector3.BACK, CARVED); quad(m, V(sg * 6.2, 24.2, z), V(sg * 6.2, 24.2, z - 8), V(0, 31.2, z - 8), V(0, 31.2, z), V(sg, 0.8, 0), ROOF, SLATE); for i in 7: var q := V(sg * 5.9, 24.8, z + 0.15).lerp(V(0, 31.5, z + 0.15), (i + 0.5) / 7); m.ball(q + V(sg * 0.15, 0.25, 0), V(0.24, 0.32, 0.24), TRIM, CARVED, 7, 5)
		buttress(m, V(sg * 6.4, 17, z - 0.6), 8.0, 1.2, 1.3); lancet(m, Transform3D(Basis.IDENTITY, V(sg * 7.6, 6.0, z + 0.02)), 1.3, 5.2, FIRE, 0.14); lancet(m, Transform3D(Basis.IDENTITY, V(sg * 7.6, 12.6, z + 0.02)), 1.0, 2.8, FIRE, 0.12)
	finial(m, V(0, 31.3, z + 0.1), 0.42); lancet(m, Transform3D(Basis.IDENTITY, V(0, 25.2, z + 0.05)), 0.9, 3.0, FIRE, 0.12)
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
	var m := MB.new(s); var p := V(0, 0, -28); block(m, p, V(15, 33, 11), STONE, BLOCKS, 0.0, 0.03)
	for y in [18.0, 26.0]: block(m, p + V(0, y, 0), V(15.3, 0.6, 11.3), TRIM, CARVED)
	for i in 5: var x := -5.6 + i * 2.8; lancet(m, Transform3D(Basis.IDENTITY, V(x, 26.9, p.z + 5.33)), 1.15, 4.6, FIRE, 0.14)
	for sg in [-1.0, 1.0]:
		tower(m, V(sg * 7.6, 0, p.z + 5.2), 1.9, 36, 11.0, FIRE, PI / 2, 4); tower(m, V(sg * 7.6, 0, p.z - 5.0), 1.9, 38, 11.0, FIRE, PI / 2, 2); buttress(m, V(sg * 4.2, 20, p.z + 5.2), 11.5, 1.1, 1.3)
		for j in 2: var a := V(sg * (3.4 + j * 2.6), 24.0 - j * 2, FRONT - 6); var b := V(sg * (3.4 + j * 2.2), 30.0 - j * 3, p.z + 5.6); m.tube(range(9).map(func(i): var t: float = i / 8.0; return a.lerp(b, t) + V(0, sin(PI * t) * 1.6, 0)), range(9).map(func(_i): return Vector2(0.35, 0.55)), TRIM, CARVED, 6)
	# the crown: a drum, a gold band with burning stones, ten long points that lean out and close again
	turned(m, p, [[6.9, 32.6], [7.3, 34.2], [7.3, 35.6]], DARK, BLOCKS, 40); turned(m, p, [[7.35, 35.2], [7.75, 35.5], [7.75, 37.3], [7.4, 37.7], [6.9, 37.7]], GILT, GOLD, 40); turned(m, p, [[7.80, 36.1], [7.92, 36.4], [7.80, 36.7]], BLACK, IRON, 40)
	for i in 10:
		var a := TAU * i / 10 + PI / 2; var o := V(cos(a), 0, sin(a)); var side := V(-sin(a), 0, cos(a)); var tall := 12.5 if i % 2 == 0 else 8.6
		m.tube([p + o * 7.1 + V(0, 37.2, 0), p + o * 8.2 + V(0, 37.2 + tall * 0.30, 0), p + o * 8.5 + V(0, 37.2 + tall * 0.55, 0), p + o * 7.7 + V(0, 37.2 + tall * 0.82, 0), p + o * 6.6 + V(0, 37.2 + tall, 0)], [Vector2(1.25, 0.60), Vector2(1.0, 0.52), Vector2(0.66, 0.38), Vector2(0.34, 0.22), 0.02], BLACK, IRON, 10, 0.0, side)
		m.tube([p + o * 7.8 + V(0, 37.4, 0), p + o * 8.75 + V(0, 37.2 + tall * 0.30, 0), p + o * 8.92 + V(0, 37.2 + tall * 0.55, 0), p + o * 7.95 + V(0, 37.2 + tall * 0.82, 0)], [0.13, 0.11, 0.08, 0.02], GILT, GOLD, 5)
		m.ball(p + o * 7.85 + V(0, 36.4, 0), Vector3.ONE * 0.52, BLOOD, GLASS, 12, 8); var b := a + TAU / 20; m.ball(p + V(cos(b), 0, sin(b)) * 7.85 + V(0, 36.4, 0), Vector3.ONE * 0.26, GILT, GOLD, 8, 6)
	turned(m, p, [[6.2, 37.6], [4.2, 41.5], [2.0, 47.0], [0.05, 56.0]], ROOF, SLATE, 10, true, PI / 2); finial(m, p + V(0, 55.7, 0), 0.7); return m

static func walls(s: int, sg: float) -> MB:   # one side: gate tower, long wall, corner tower, and what rises behind them
	var m := MB.new(s); var z := FRONT + 0.6; tower(m, V(sg * 11.6, 0, z), 3.0, 23, 11.5); block(m, V(sg * 20.5, 0, z), V(14, 11, 2.6), STONE); battlements(m, V(sg * 14, 11, z), V(sg * 26.5, 11, z), 2.4, STONE)
	for i in 3: var x := sg * (16.2 + i * 4.0); buttress(m, V(x, 0, z + 1.3), 9.6, 1.2, 1.7); if i < 2: lancet(m, Transform3D(Basis.IDENTITY, V(x + sg * 2.0, 4.4, z + 1.32)), 1.35, 4.6, FIRE, 0.15)
	block(m, V(sg * 20.5, 0.0, z + 1.4), V(14, 1.1, 0.7), TRIM, CARVED); tower(m, V(sg * 29.0, 0, z + 0.8), 3.7, 17.5, 10.0); tower(m, V(sg * 17.0, 0, -25.5), 2.5, 29, 11.0); tower(m, V(sg * 24.0, 0, -28), 2.1, 24, 9.0)
	block(m, V(sg * 15.5, 0, -24), V(15, 19, 7), DARK); for q in [-1.0, 1.0]: quad(m, V(sg * 8, 19, -24 + q * 3.8), V(sg * 23, 19, -24 + q * 3.8), V(sg * 23, 24.5, -24), V(sg * 8, 24.5, -24), V(0, 0.6, q), ROOF, SLATE)
	for i in 4: lancet(m, Transform3D(Basis.IDENTITY, V(sg * (10.0 + i * 3.1), 13.0, -20.47)), 1.0, 4.2, FIRE, 0.12)
	return m

static func court(s: int) -> MB:   # floor, stairs, the low wall at the edge of the cliff, stands for fire and kings
	var m := MB.new(s); m.face([V(-22.5, 0.13, 13.4), V(22.5, 0.13, 13.4), V(22.5, 0.13, -15.4), V(-22.5, 0.13, -15.4)], Vector3.UP, STONE.lightened(0.08), FLOOR)
	for i in 18: var y := 0.13 + i * 0.16; var z := -9.0 - i * 0.30; block(m, V(0, y - 0.02, (z + FRONT + 2.6) / 2 - 0.4), V(11.6 - i * 0.05, 0.18, z - FRONT - 1.8), TRIM.darkened(0.1 + 0.08 * (i % 2)), CARVED)
	for sg in [-1.0, 1.0]:
		for i in 3: var z := -8.6 - i * 2.2; block(m, V(sg * 6.9, 0, z), V(2.0, 1.2 + i * 1.0, 2.2), STONE); block(m, V(sg * 6.9, 1.2 + i * 1.0, z), V(2.25, 0.24, 2.3), TRIM, CARVED)
		figure(m, V(sg * 6.9, 1.44, -8.6), 2.0); brazier(m, V(sg * 6.9, 3.44, -13.0), 1.0)
		for q in [-6.2, 0.0, 6.2]: block(m, V(sg * 17.6, 0, q), V(2.3, 0.5, 2.3), TRIM, CARVED); block(m, V(sg * 17.6, 0.5, q), V(1.8, 1.5, 1.8), STONE); block(m, V(sg * 17.6, 2.0, q), V(2.1, 0.28, 2.1), TRIM, CARVED); figure(m, V(sg * 17.6, 2.28, q), 2.35, -sg * PI / 2)
		for q in [-3.1, 3.1, 9.6]: block(m, V(sg * 17.8, 0, q), V(1.0, 0.9, 1.0), STONE); brazier(m, V(sg * 17.8, 0.9, q), 0.9)
		parapet(m, V(sg * 19.6, 0, -12.4), V(sg * 19.6, 0, 11.4)); parapet(m, V(sg * 19.6, 0, 12.6), V(sg * 5.4, 0, 12.6))
		for i in 7: m.stone(V(sg * m.r(3.6, 5.4), 0.2, m.r(11.6, 13.4)), Vector3.ONE * m.r(0.16, 0.42), TRIM.darkened(0.3))      # here the wall has fallen into the sea
		block(m, V(sg * 4.9, 0, 12.6), V(0.8, 0.62, 0.55), STONE, BLOCKS, 0.1)
	return m

static func parapet(m: MB, a: Vector3, b: Vector3) -> void:   # a low wall with an open pattern of small arches
	var d := b - a; var L := d.length(); d /= L; var yaw := atan2(-d.z, d.x); var n := int(L / 0.62); block(m, (a + b) / 2, V(L, 0.42, 0.62), STONE, BLOCKS, yaw); block(m, (a + b) / 2 + V(0, 1.06, 0), V(L, 0.20, 0.62), TRIM, CARVED, yaw)
	for i in n: var p := a + d * L * (i + 0.5) / n; m.tube([p + V(0, 0.4, 0), p + V(0, 0.55, 0), p + V(0, 0.95, 0), p + V(0, 1.08, 0)], [0.14, 0.08, 0.08, 0.15], TRIM, CARVED, 7)
	for i in int(L / 6.0) + 1: var p := a + d * minf(L, i * L / int(L / 6.0)); block(m, p, V(0.85, 1.45, 0.85), STONE, BLOCKS, yaw); block(m, p + V(0, 1.45, 0), V(0.98, 0.16, 0.98), TRIM, CARVED, yaw); turned(m, p, [[0.62, 1.6], [0.02, 2.35]], TRIM, CARVED, 4, true, yaw + PI / 4)

static func brazier(m: MB, p: Vector3, k: float) -> void:   # three legs, a basket, coals
	for i in 3: var a := TAU * i / 3 + 0.5; m.tube([p + V(cos(a) * 0.42, 0, sin(a) * 0.42) * k, p + V(cos(a) * 0.16, 0.6, sin(a) * 0.16) * k, p + V(cos(a) * 0.44, 1.12, sin(a) * 0.44) * k], [0.05 * k, 0.04 * k, 0.04 * k], BLACK, IRON, 6)
	turned(m, p, [[0.08 * k, 0.66 * k], [0.34 * k, 0.80 * k], [0.50 * k, 1.08 * k], [0.46 * k, 1.08 * k], [0.30 * k, 0.90 * k]], BLACK, IRON, 16); turned(m, p, [[0.52 * k, 1.05 * k], [0.52 * k, 1.12 * k]], GILT, GOLD, 16)
	for i in 8: var a := TAU * i / 8; m.tube([p + V(cos(a) * 0.5, 1.08, sin(a) * 0.5) * k, p + V(cos(a) * 0.60, 1.42, sin(a) * 0.60) * k], [0.035 * k, 0.005], BLACK, IRON, 5)
	for i in 9: m.ball(p + V(m.r(-0.25, 0.25), 1.0, m.r(-0.25, 0.25)) * k, Vector3.ONE * m.r(0.08, 0.15) * k, Color("ff5a18"), GLASS, 6, 4)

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
	var cloth := MB.new(12); var red := Color("6e1420")
	for q in [[-7.6, 16.6, FRONT + 0.35, 2.3, 4.0], [7.6, 16.6, FRONT + 0.35, 2.3, 4.0]] + [-1, 1].map(func(sg): return [sg * 11.6, 21.6, FRONT + 3.75, 2.2, 11.0]) + [-1, 1].map(func(sg): return [sg * 18.2, 10.4, FRONT + 2.1, 1.9, 6.6]) + [-1, 1].map(func(sg): return [sg * 22.2, 10.4, FRONT + 2.1, 1.9, 6.6]): banner(cloth, V(q[0], q[1], q[2]), q[3], q[4], red)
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
		var fork := absf(u - 0.5) * 2.0; return p + V((u - 0.5) * wide, -t * (tall - (1.0 - fork) * wide * 0.45 * smoothstep(0.6, 1.0, t)), 0.10 * sin(u * 9.0 + ph + t * 4.0) * t + 0.12)
	var dye := func(u: float, t: float) -> Color:
		var c := col.darkened(0.25 * t); var x := (u - 0.5) * 2.0; var y := (t * tall - wide * 0.95) / wide * 1.7; var gold := absf(x) > 0.86 or t < 0.02
		if absf(x) < 0.56 and y > -0.55 and y < 0.42: var k := absf(fposmod((x + 0.56) / 1.12 * 5.0, 1.0) - 0.5) * 2.0; gold = gold or y > 0.16 or y > -0.5 + k * 0.62
		if gold: c = GILT.darkened(0.15 + 0.2 * t)
		c.a = clampf(t * 0.8, 0, 1); return c
	l.sheet(hang, 20, 36, dye, MB.CLOTH, Vector2(wide, tall), Vector3.BACK)
