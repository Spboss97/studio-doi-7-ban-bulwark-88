class_name Yard
extends RefCounted
## The safe yard of a map with creatures: a wall of field stones, of bricks, or of stakes on a stone foot round the smith and the merchant, with gates to walk through.
## Creatures cannot see, shoot or walk into it (Way.bar); the wall stops feet like any other thing. Where the land has room a whole new yard is laid out, with the smith's
## corner on one side and a stall on the other; where they already have their places the wall goes round those, and leaves off where a house, a rock or the water stands in its stead.

const STEP := 0.45; const THICK := 0.42; const GATE := 1.0      # GATE: half the width of the way through
const STALL := Vector2(2.15, -1.75)
var seller := Vector2(2.15, -0.35); var smith := Vector2(-1.55, -0.75)
var world: Node3D; var smithy: Smithy; var c := Vector2.ZERO; var turn := 0.0; var half := Vector2.ZERO
var poly := PackedVector2Array(); var least := 0.42; var line := []; var gates := []      # line: [place, how it is there: 0 wall, 1 gate, 2 something else stands there]; gates: [middle, outwards]

func _init(w: Node3D, s: Smithy) -> void: world = w; smithy = s
func out_of(p: Vector2) -> Vector2: return c + Smithy.turned(p, turn)
func holds(p: Vector2, by := 0.0) -> bool: return Geometry2D.is_point_in_polygon(p, poly) and (by <= 0.0 or _edge(p) > by)
func _edge(p: Vector2) -> float:
	var d := 99.0; for i in poly.size(): d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, poly[i], poly[(i + 1) % poly.size()])))
	return d
func _shape(c_: Vector2, t: float, h: Vector2) -> void:
	c = c_; turn = t; half = h; const K := 0.8; poly = PackedVector2Array(); for q: Vector2 in [Vector2(-h.x + K, -h.y), Vector2(h.x - K, -h.y), Vector2(h.x, -h.y + K), Vector2(h.x, h.y - K), Vector2(h.x - K, h.y), Vector2(-h.x + K, h.y), Vector2(-h.x, h.y - K), Vector2(-h.x, -h.y + K)]: poly.append(out_of(q))

## How the wall would stand here: what it costs, INF: it cannot. loose: something may stand in its stead, and the way through the map may go through it.
func _lay(keep: Array, loose: bool) -> float:
	line = []; gates = []; var h := Land.h(c.x, c.y); var cost := 0.0; var n := 0; var gone := 0; var way_ := 0
	for i in poly.size():
		var a := poly[i]; var b := poly[(i + 1) % poly.size()]; var k := ceili(a.distance_to(b) / STEP)
		for j in k:
			var p := a.lerp(b, (j + 0.5) / k); n += 1; var how := 0; var off: float = world.off(p)
			if off < 0.95:
				if not loose: return INF
				how = 1; way_ += 1
			elif not Land.EDGE.grow(-0.3).has_point(p) or not Hero.dry(p) or Land.deck(p.x, p.y) > -9 or absf(Land.h(p.x, p.y) - h) > 1.0:
				if not loose: return INF
				how = 2; gone += 1
			elif world.roads.room(p) < 0.16: how = 2; gone += 1
			elif not keep.all(func(q): return p.distance_to(q[0]) > q[1]):
				if not loose: return INF
				how = 2; gone += 1
			line.append([p, how, (b - a).normalized()])
	if gone > n * (least if loose else 0.15) or way_ > 14: return INF
	return gone * 0.25 + way_ * 0.15 + cost

func _gate_at(at: Vector2, out: Vector2) -> bool:      # is there a free way through the wall here?
	for d: float in [-1.1, -0.6, 0.0, 0.6, 1.1, 1.5]: var p := at + out * d; if world.roads.room(p) < 0.47 or not Hero.dry(p): return false
	return world.walked[world.roads.cell(at + out * 1.5)] < Way.FAR
func _find_gates(most: int) -> void:
	var middle := []; for q in line: if q[1] == 1: middle.append(q[0])
	if middle:      # the way through the map goes through the wall: there it is open
		return
	var spots_ := []
	for q in [[Vector2(0.3, half.y), Vector2(0, 1)], [Vector2(half.x, half.y * 0.42), Vector2(1, 0)], [Vector2(-half.x, half.y * 0.42), Vector2(-1, 0)], [Vector2(-half.x * 0.45, half.y), Vector2(0, 1)], [Vector2(half.x * 0.45, half.y), Vector2(0, 1)], [Vector2(0.2, -half.y), Vector2(0, -1)], [Vector2(half.x, 0), Vector2(1, 0)], [Vector2(-half.x, 0), Vector2(-1, 0)]]:
		var at := out_of(q[0]); var out := Smithy.turned(q[1], turn); if _gate_at(at, out): spots_.append([float(world.off(at + out)), at, out])
	if spots_.is_empty():      # none of the usual places will do: anywhere along the wall
		for i in line.size():
			if [-2, -1, 0, 1, 2].any(func(k): var q: Array = line[posmod(i + k, line.size())]; return q[1] != 0 or (q[2] as Vector2).dot(line[i][2]) < 0.7): continue
			var out: Vector2 = -(line[i][2] as Vector2).orthogonal(); if holds(line[i][0] + out * 0.5): out = -out
			if _gate_at(line[i][0], out): spots_.append([float(world.off(line[i][0] + out)), line[i][0], out])
	spots_.sort_custom(func(a, b): return a[0] < b[0])
	for s in spots_:
		if gates.size() >= most: break
		if gates.all(func(g): return g[0].distance_to(s[1]) > 3.4): gates.append([s[1], s[2]])
	for q in line: if q[1] == 0 and gates.any(func(g): return q[0].distance_to(g[0]) < GATE + 0.12): q[1] = 1

func _keeps(others: Array, wide: float) -> Array:
	var plan: Dictionary = world.plan; var o := [[Vector2(plan.start[0], plan.start[1]), 1.9], [Vector2(plan.exit[0], plan.exit[1]), 3.0]]
	for q in plan.get("loot", []): o.append([Vector2(q[1], q[2]), 1.0])
	for q in plan.things: if q[0] in ["chest", "campfire"]: o.append([Vector2(q[1], q[2]), 1.3])
	if plan.get("boss"): o.append([Vector2(plan.boss[0], plan.boss[1]), 7.0])
	if plan.get("loi_an"): o.append([Vector2(plan.loi_an[0], plan.loi_an[1]), 2.0])
	for q in others: for p in [[q[1], q[2]]] + (q[5] if q.size() > 5 else []): o.append([Vector2(p[0], p[1]), wide])
	return o

## A whole new yard near at. True: smith and seller have their places in it (out_of(smith), out_of(seller)).
func fresh(at: Vector2, others: Array) -> bool:
	var r := RandomNumberGenerator.new(); r.seed = hash(str(world.key) + "san"); var keep := _keeps(others, 0.85); var start := Vector2(world.plan.start[0], world.plan.start[1])
	for size: Array in [[Vector2(4.0, 3.0), true, true], [Vector2(3.7, 2.8), false, true], [Vector2(3.55, 2.6), false, true], [Vector2(2.95, 2.6), false, false]]:
		var full: bool = size[1]; var booth: bool = size[2]; if not booth: smith = Vector2(-0.45, -0.75); seller = Vector2(1.7, 0.1)      # no room for a stall: he sells from his pack
		var found := []; var near: float = size[0].y - 0.5
		for k in 2600:
			var p := at + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.0, 2.0 + k * 0.006); if world.roads.room(p) < 0.35 or not Land.EDGE.grow(-2.6).has_point(p) or p.distance_to(start) < 4.0 or world.off(p) < near: continue
			var t := snappedf(r.randf_range(-1.0, 1.0), 0.1); _shape(p, t, size[0]); var side := -1.0; var h := Land.h(out_of(smith).x, out_of(smith).y)
			if not Smithy.feet(side, full).all(func(f): return smithy._stands(out_of(smith + f[0]), f[1], h, -0.3, keep)): continue
			if world.roads.room(out_of(smith)) < 0.5 or world.roads.room(out_of(seller)) < 0.5 or world.roads.room(out_of(Vector2(0.4, 1.2))) < 0.7: continue
			if booth and not [Vector2(-1.1, -0.4), Vector2(0, -0.4), Vector2(1.1, -0.4), Vector2(-1.1, 0.4), Vector2(0, 0.4), Vector2(1.1, 0.4)].all(func(d): var q := out_of(STALL + d); return world.roads.room(q) > 0.35 and absf(Land.h(q.x, q.y) - h) < 0.45): continue
			var bad := _lay(keep, false); if bad < INF: found.append([bad + p.distance_to(at) * 0.10 + absf(t) * 0.5 + smithy._hides(out_of(smith)) * 0.6 + smithy._hides(out_of(seller)) * 0.6, p, t])
		found.sort_custom(func(a, b): return a[0] < b[0])
		for f in found.slice(0, 14) + range(14, found.size(), maxi(1, found.size() / 20)).map(func(i): return found[i]):
			_shape(f[1], f[2], size[0]); _lay(keep, false); _find_gates(2); if gates.is_empty(): continue
			var feet := Smithy.feet(-1.0, full).map(func(q): return [out_of(smith + q[0]), q[1]]); if booth: for d: float in [-0.75, 0.0, 0.75]: feet.append([out_of(STALL + Vector2(d, 0.05)), 0.78])
			if _open(feet, keep + [[out_of(smith), 0.0], [out_of(seller), 0.0]]):
				smithy._build(out_of(smith), turn, -1.0, full); if booth: _stall()
				_build(); return true
	return false

## A wall round places that are already taken.
func round_(who: Array, others: Array, most := 0.42) -> bool:
	var r := RandomNumberGenerator.new(); r.seed = hash(str(world.key) + "rao"); var keep := _keeps(others, 0.62); var mid: Vector2 = who.reduce(func(a, b): return a + b) / who.size(); var found := []
	least = most
	for k in 1500:
		var t := snappedf(r.randf_range(-0.8, 0.8), 0.1); _shape(mid + Vector2(r.randf_range(-2.6, 2.6), r.randf_range(-2.2, 2.2)), t, Vector2(r.randf_range(2.6, 5.4), r.randf_range(2.4, 4.4)))
		if not who.all(func(p): return holds(p, 1.35)): continue
		var bad := _lay(keep, true); if bad < INF: found.append([bad + absf(half.x * half.y - 12.0) * 0.06 + absf(t) * 0.4, c, t, half])
	found.sort_custom(func(a, b): return a[0] < b[0])
	for f in found.slice(0, 14) + range(14, found.size(), maxi(1, found.size() / 30)).map(func(i): return found[i]):
		_shape(f[1], f[2], f[3]); _lay(keep, true); _find_gates(2); if gates.is_empty() and not line.any(func(q): return q[1] == 1): continue
		if _open([], keep + who.map(func(p): return [p, 0.0])): _build(); return true
	return false

func _open(feet: Array, keep: Array) -> bool:      # what could be walked to before still can
	var w: Way = world.roads; var land := w.land.duplicate(); var air := w.air.duplicate(); var from := Vector2(world.plan.start[0], world.plan.start[1]); var was := w.spread(from, Folk.ROOM); var was_ := w.spread(from, 0.34)
	for f in feet: w.block(f[0], f[1])
	for i in line.size(): if line[i][1] == 0: var end: bool = line[i - 1][1] != 0 or line[(i + 1) % line.size()][1] != 0; w.block(line[i][0], 0.40 if end else THICK / 2 + 0.03)      # where it ends there will be a post
	var far := w.spread(from, Folk.ROOM); var far_ := w.spread(from, 0.34)
	var near := func(m: PackedInt32Array, p: Vector2, own := true) -> bool: return range(24).any(func(i): var a := p + Vector2.from_angle(i * TAU / 12) * (0.9 if i < 12 else 1.4); return m[w.cell(a)] != Way.FAR and (not own or holds(a) == holds(p)))      # from his own side of the wall
	for q in keep + world.plan.get("spawns", []).map(func(s): return [Vector2(s[0], s[1]), 0.0]): if near.call(was, q[0], false) and not near.call(far, q[0]) or near.call(was_, q[0], false) and not near.call(far_, q[0]): w.land = land; w.air = air; return false
	world.walked = w.spread(Vector2(world.plan.exit[0], world.plan.exit[1]), Folk.ROOM); return true

# ---------------------------------------------------------------- how it looks
func _stall() -> void:
	var K: Array = world.known("stall"); var p := out_of(STALL); world.put([Props.stall(5 + absi(hash(str(world.key))) % 3).mesh(world.sm("thing", {"window": 1.0}))], p.x, p.y, turn, K[1], 1.0, INF, K[2])

func _build() -> void:
	var s: int = absi(hash(str(world.key) + "tuong")) % 1000; var m := MB.new(s); var y0 := Land.h(c.x, c.y); var land := int(world.plan.get("land", world.plan.get("chapter", 1))); var style: int = [0, 1, 0, 2, 0, 2, 1, 0, 2, 2][clampi(land, 1, 10) - 1]
	var at := func(p: Vector2, up := 0.0) -> Vector3: return Vector3(p.x - c.x, Land.h(p.x, p.y) - y0 + up, p.y - c.y)
	# runs of wall: neighbouring pieces on the same side
	var runs := []; var last := -1
	for i in line.size():
		var q: Array = line[i]; if q[1] != 0: last = -1; continue
		if last >= 0 and (line[last][2] as Vector2).dot(q[2]) > 0.99: runs[-1][1] = q[0] + q[2] * STEP * 0.5
		else: runs.append([q[0] - q[2] * STEP * 0.5, q[0] + q[2] * STEP * 0.5])
		last = i
	for r in runs:
		if r[0].distance_to(r[1]) < 0.3: continue
		[_stones, _stakes, _bricks][style].call(m, r[0], r[1], at)
		var L: float = r[0].distance_to(r[1]); var mid: Vector2 = (r[0] + r[1]) / 2; var d: Vector2 = (r[1] - r[0]) / L; world.solid(Vector3(mid.x, 0, mid.y), atan2(-d.y, d.x), Vector2(L, THICK))
	var ends := []      # a post at every corner and at both sides of a gate
	for i in poly.size(): if line.any(func(q): return q[1] == 0 and q[0].distance_to(poly[i]) < 0.6): ends.append([poly[i], false])
	for i in line.size():
		var a: Array = line[i]; var b: Array = line[(i + 1) % line.size()]
		if a[1] + b[1] == 1 and (a[1] == 0 or b[1] == 0): var p: Vector2 = a[0].lerp(b[0], 0.5) - (b[2] as Vector2) * 0.12 * (1.0 if a[1] == 0 else -1.0); ends = ends.filter(func(e): return e[0].distance_to(p) > 0.55); ends.append([p, true])
	for i in line.size():      # and a low one where the wall leaves off before a rock or a house
		var a: Array = line[i]; var b: Array = line[(i + 1) % line.size()]; if a[1] + b[1] != 2 or a[1] == b[1]: continue
		var p: Vector2 = a[0].lerp(b[0], 0.5) - (b[2] as Vector2) * 0.12 * (1.0 if a[1] == 0 else -1.0); if ends.all(func(e): return e[0].distance_to(p) > 0.55): ends.append([p, false])
	for e in ends: _post(m, e[0], e[1], at, style)
	for g in gates: _leaves(m, g, at)
	for k in 64:      # flat stones trodden into the ground
		var p := out_of(Vector2(m.r(-half.x, half.x) * 0.86, m.r(-half.y, half.y) * 0.86)); if world.roads.room(p) > 0.20 and Hero.dry(p): m.stone(at.call(p, -0.022), Vector3(m.r(0.18, 0.34), 0.035, m.r(0.16, 0.30)), Props.GREY.lerp(Color("6d6353"), m.r(0, 0.7)), 7)
	world.put([m.mesh(world.sm("thing", {"mossy": 0.30, "window": 1.0}))], c.x, c.y, 0.0, Vector2.ZERO, 1.0, y0); smithy.yards.append(self)

func _course(m: MB, a: Vector2, b: Vector2, at: Callable, y: float, hh: float, long: Vector2, deep: float, cols: Array, wear: float, shift: float) -> void:
	var L := a.distance_to(b); var d := (b - a) / L; var yaw := atan2(-d.y, d.x); var x := -shift
	while x < L - 0.02:
		var w := m.r(long.x, long.y); var x0 := maxf(x, 0.0); var x1 := minf(x + w, L); x += w; if L - x1 < 0.09: x1 = L; x = L
		if x1 - x0 < 0.05: continue
		var p := a + d * (x0 + x1) / 2; var g: Vector3 = at.call(p, y + hh / 2); var lean := atan2((at.call(a + d * x1) as Vector3).y - (at.call(a + d * x0) as Vector3).y, x1 - x0)
		Mason.hewn(m, Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.BACK, lean), g), Vector3(x1 - x0 - 0.012, hh - 0.012, deep + m.r(-0.03, 0.03)), (cols[0] as Color).lerp(cols[1], m.r(0, 1)), wear)
func _core(m: MB, a: Vector2, b: Vector2, at: Callable, tall: float, deep: float) -> void:
	var L := a.distance_to(b); var n := maxi(1, roundi(L / 0.5)); var d := (b - a) / L
	for i in n: var p := a.lerp(b, (i + 0.5) / n); m.box(Transform3D(Basis(Vector3.UP, atan2(-d.y, d.x)), at.call(p, tall / 2 - 0.12)), Vector3(L / n + 0.02, tall + 0.14, deep), Color("4a453d"), MB.STONE, 0.0)
func _stones(m: MB, a: Vector2, b: Vector2, at: Callable) -> void:
	var cols := [Props.GREY, Color("8b8375").lerp(Props.GREY, 0.3)]; _core(m, a, b, at, 1.0, 0.28); var y := -0.10
	for i in 4: var hh: float = [0.32, 0.29, 0.26, 0.24][i]; _course(m, a, b, at, y, hh, Vector2(0.30, 0.66), 0.42 - 0.02 * i, cols, 0.035, m.r(0, 0.4)); y += hh
	_course(m, a, b, at, y, 0.13, Vector2(0.45, 0.70), 0.50, [cols[0].lightened(0.08), cols[1].lightened(0.04)], 0.025, 0.2)
func _bricks(m: MB, a: Vector2, b: Vector2, at: Callable) -> void:
	_core(m, a, b, at, 1.05, 0.26); _course(m, a, b, at, -0.10, 0.28, Vector2(0.45, 0.7), 0.46, [Props.GREY, Props.DARKS], 0.03, 0.1)
	for i in 6: _course(m, a, b, at, 0.18 + i * 0.148, 0.148, Vector2(0.33, 0.35), 0.34, [Color("8a4f3a"), Color("6f4335")], 0.012, 0.17 * (i % 2))
	_course(m, a, b, at, 1.07, 0.12, Vector2(0.5, 0.7), 0.46, [Props.GREY.lightened(0.05), Props.GREY], 0.02, 0.3)
func _stakes(m: MB, a: Vector2, b: Vector2, at: Callable) -> void:
	var L := a.distance_to(b); var n := maxi(1, roundi(L / 0.185)); var d := (b - a) / L; var o := Vector3(-d.y, 0, d.x)
	for sg: float in [-1.0, 1.0]: _course(m, a + Vector2(o.x, o.z) * 0.15 * sg, b + Vector2(o.x, o.z) * 0.15 * sg, at, -0.10, 0.32, Vector2(0.28, 0.5), 0.20, [Props.GREY, Props.DARKS], 0.035, 0.2)
	for i in n:
		var p: Vector3 = at.call(a.lerp(b, (i + 0.5) / n)); var h := m.r(1.32, 1.52); var w := Props.OLD.lerp(Props.OAK, m.r(0, 0.8)); var lean := Vector3(m.r(-0.02, 0.02), 0, m.r(-0.02, 0.02))
		m.tube([p + Vector3(0, -0.2, 0), p + lean + Vector3(0, h - 0.18, 0), p + lean + Vector3(0, h, 0)], [0.095, 0.088, 0.012], w, MB.WOOD, 7, 0.05)
	for y: float in [0.52, 1.02]: for i in maxi(1, roundi(L / 1.4)): var k := maxi(1, roundi(L / 1.4)); m.board((at.call(a.lerp(b, float(i) / k), y) as Vector3) - o * 0.12, (at.call(a.lerp(b, (i + 1.0) / k), y) as Vector3) - o * 0.12, 0.10, 0.05, Props.OAK, o)
func _post(m: MB, p: Vector2, gate: bool, at: Callable, style: int) -> void:
	var tall := 1.95 if gate else 1.42; var wide := 0.56 if gate else 0.50; var y := -0.12; var yaw := -turn if false else turn; var cols := [Props.GREY, Color("8b8375")]; m.box(Transform3D(Basis(Vector3.UP, yaw), at.call(p, tall / 2 - 0.1)), Vector3(wide - 0.12, tall, wide - 0.12), Color("4a453d"), MB.STONE, 0.0)
	var i := 0
	while y < tall - 0.05:
		var hh := m.r(0.24, 0.34); var b := Basis(Vector3.UP, yaw + PI / 2 * (i % 2)); var cut := m.r(0.4, 0.6); i += 1
		var red := style == 2 and i > 1
		for sg: float in [-1.0, 1.0]: var w: float = wide * (cut if sg > 0 else 1.0 - cut); Mason.hewn(m, Transform3D(b, (at.call(p, y + hh / 2) as Vector3) + b * Vector3(sg * (wide - w) / 2, 0, 0)), Vector3(w - 0.01, hh - 0.01, wide), Color("7f4a38") if red and i % 2 else (cols[0] as Color).lerp(cols[1], m.r(0, 1)), 0.028)
		y += hh
	Mason.hewn(m, Transform3D(Basis(Vector3.UP, yaw), at.call(p, y + 0.05)), Vector3(wide + 0.14, 0.12, wide + 0.14), Props.GREY.lightened(0.07), 0.022); world.solid(Vector3(p.x, 0, p.y), 0.0, Vector2(wide * 0.52, 0))
	if not gate: return
	var top: Vector3 = at.call(p, y + 0.11)      # a lantern on it: four bars, a glowing heart, a roof
	for sx: float in [-1.0, 1.0]: for sz: float in [-1.0, 1.0]: m.tube([top + Vector3(sx * 0.10, 0, sz * 0.10), top + Vector3(sx * 0.09, 0.27, sz * 0.09)], [0.012, 0.012], Wares.IRON, MB.METAL, 5)
	m.box(Transform3D(Basis.IDENTITY, top + Vector3(0, 0.012, 0)), Vector3(0.25, 0.024, 0.25), Wares.IRON, MB.METAL, 0.005); m.ball(top + Vector3(0, 0.12, 0), Vector3(0.055, 0.085, 0.055), Wares.glow(Color("ffb050"), 0.9), MB.METAL, 8, 6); m.tube([top + Vector3(0, 0.27, 0), top + Vector3(0, 0.285, 0), top + Vector3(0, 0.39, 0)], [0.17, 0.15, 0.02], Wares.IRON, MB.METAL, 4)
	world.lamp(Vector3(p.x, Land.h(c.x, c.y) + top.y + 0.35, p.y), Color("ffa24a"), 1.1, 4.2, false)
func _leaves(m: MB, g: Array, at: Callable) -> void:      # the two leaves of the gate stand open, flat against the wall inside
	var out: Vector2 = g[1]; var d := out.orthogonal(); var o3 := Vector3(out.x, 0, out.y)
	for sg: float in [-1.0, 1.0]:
		if not line.any(func(q): return q[1] == 0 and q[0].distance_to(g[0] + d * sg * (GATE + 0.75)) < 0.4): continue
		var a: Vector2 = g[0] + d * sg * (GATE + 0.42) - out * 0.27; var b := a + d * sg * 0.92
		for i in 5: var p := a.lerp(b, (i + 0.5) / 5); m.board(at.call(p, 0.10), at.call(p, 1.38 + 0.05 * (i % 2)), 0.175, 0.045, Props.OAK.lerp(Props.OLD, m.r(0, 0.7)), o3)
		for y: float in [0.38, 1.08]: m.board((at.call(a, y) as Vector3) - o3 * 0.04, (at.call(b, y) as Vector3) - o3 * 0.04, 0.10, 0.035, Props.DARKW, o3); m.board((at.call(a, y) as Vector3) - o3 * 0.063, (at.call(a.lerp(b, 0.55), y) as Vector3) - o3 * 0.063, 0.045, 0.012, Wares.IRON, o3, MB.METAL)
