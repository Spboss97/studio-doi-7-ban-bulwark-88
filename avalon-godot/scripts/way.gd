class_name Way
extends RefCounted
## Where a creature can be. For every spot of the map: how far the nearest thing, deep water or edge is (below 0: inside it).
## One picture for those who walk, one for those who fly (they may cross water). Also the way round things to a place (spread, then lead).

const CELL := 0.3; const CAP := 1.5; const FAR := 1 << 20
var x0: float; var z0: float; var nx: int; var nz: int
var land := PackedFloat32Array(); var air := PackedFloat32Array()

## solids: the body that holds all shapes which stop feet. safe: [middle, radius] of places creatures keep out of.
func build(solids: Node, safe := []) -> Way:
	var E := Land.EDGE; x0 = E.position.x; z0 = E.position.y; nx = int(E.size.x / CELL) + 2; nz = int(E.size.y / CELL) + 2; air.resize(nx * nz); land.resize(nx * nz); var wet := PackedFloat32Array(); wet.resize(nx * nz)
	for j in nz: for i in nx:
		var x := x0 + i * CELL; var z := z0 + j * CELL; var k := j * nx + i; air[k] = minf(CAP, minf(minf(x - x0, E.end.x - x), minf(z - z0, E.end.y - z))); wet[k] = 9.0 if Land.open(clampf(x, x0 + 0.01, E.end.x - 0.01), clampf(z, z0 + 0.01, E.end.y - 0.01)) else 0.0
	var shapes := []
	for c in solids.get_children(): if c is CollisionShape3D: shapes.append([Vector2(c.position.x, c.position.z), c.rotation.y, Vector2(c.shape.radius, 0) if c.shape is CylinderShape3D else Vector2(c.shape.size.x, c.shape.size.z) / 2])
	for s in safe: shapes.append([s[0], 0.0, Vector2(s[1], 0)])
	for s in shapes:
		var c: Vector2 = s[0]; var size: Vector2 = s[2]; var reach := size.length() + CAP; var sn := sin(s[1] as float); var cs := cos(s[1] as float)
		for j in range(maxi(0, int((c.y - reach - z0) / CELL)), mini(nz, int((c.y + reach - z0) / CELL) + 2)): for i in range(maxi(0, int((c.x - reach - x0) / CELL)), mini(nx, int((c.x + reach - x0) / CELL) + 2)):
			var p := Vector2(x0 + i * CELL, z0 + j * CELL) - c; var d: float
			if size.y == 0.0: d = p.length() - size.x
			else: var q := Vector2(absf(p.x * cs - p.y * sn), absf(p.x * sn + p.y * cs)) - size; d = Vector2(maxf(q.x, 0), maxf(q.y, 0)).length() + minf(maxf(q.x, q.y), 0.0)
			if d < air[j * nx + i]: air[j * nx + i] = d
	var D := CELL * 1.4142
	for j in nz: for i in nx:   # the distance to the water spreads over the picture, first down, then up
		var k := j * nx + i; var d := wet[k]; if i > 0: d = minf(d, wet[k - 1] + CELL)
		if j > 0: d = minf(d, wet[k - nx] + CELL); if i > 0: d = minf(d, wet[k - nx - 1] + D)
		if j > 0 and i < nx - 1: d = minf(d, wet[k - nx + 1] + D)
		wet[k] = d
	for j in range(nz - 1, -1, -1): for i in range(nx - 1, -1, -1):
		var k := j * nx + i; var d := wet[k]; if i < nx - 1: d = minf(d, wet[k + 1] + CELL)
		if j < nz - 1: d = minf(d, wet[k + nx] + CELL); if i < nx - 1: d = minf(d, wet[k + nx + 1] + D)
		if j < nz - 1 and i > 0: d = minf(d, wet[k + nx - 1] + D)
		wet[k] = d; land[k] = minf(air[k], d - CELL / 2)
		if Land.VALE: air[k] = minf(air[k], 1.0 - Land.outside(spot(k)))      # on a hidden map nobody flies over the rim, where he cannot follow
	return self

## Something was set down here later: a round foot of this radius.
func block(c: Vector2, r: float) -> void:
	var n := int((r + CAP) / CELL) + 2; var o := cell(c); var cx := o % nx; var cz := o / nx
	for j in range(maxi(cz - n, 0), mini(cz + n + 1, nz)): for i in range(maxi(cx - n, 0), mini(cx + n + 1, nx)):
		var k := j * nx + i; var d := spot(k).distance_to(c) - r; if d < air[k]: air[k] = d
		if d < land[k]: land[k] = d

## Creatures keep out of this place, on foot and in the air: inside it there is less than no room.
func bar(poly: PackedVector2Array) -> void:
	var box := Rect2(poly[0], Vector2.ZERO); for p in poly: box = box.expand(p)
	box = box.grow(CAP); var a := cell(box.position); var b := cell(box.end)
	for j in range(a / nx, b / nx + 1): for i in range(a % nx, b % nx + 1):
		var k := j * nx + i; var p := spot(k); var d := CAP; for n in poly.size(): d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, poly[n], poly[(n + 1) % poly.size()])))
		if Geometry2D.is_point_in_polygon(p, poly): d = -d
		air[k] = minf(air[k], d); land[k] = minf(land[k], d)

## How much room there is around this spot.
## The same land for those who stay inside these circles [middle, radius], and wherever also says so: the border is a wall to them, and ways lead along it.
func within(circles: Array, also: Callable) -> Way:
	var w := Way.new(); w.x0 = x0; w.z0 = z0; w.nx = nx; w.nz = nz; w.air = air; w.land = land.duplicate()
	for k in land.size():
		if land[k] <= 0.0: continue
		var p := spot(k); var d := -INF; for q in circles: d = maxf(d, q[1] - p.distance_to(q[0]))
		if d < land[k] and not also.call(p): w.land[k] = maxf(d, -1.0)
	return w

func room(p: Vector2, fly := false) -> float:
	var a := air if fly else land; var u := clampf((p.x - x0) / CELL, 0, nx - 1.001); var v := clampf((p.y - z0) / CELL, 0, nz - 1.001); var i := int(u); var j := int(v); u -= i; v -= j; var k := j * nx + i
	return lerpf(lerpf(a[k], a[k + 1], u), lerpf(a[k + nx], a[k + nx + 1], u), v)

## The direction in which the room grows: away from what is nearest.
func out(p: Vector2, fly := false) -> Vector2:
	const H := 0.2; return Vector2(room(p + Vector2(H, 0), fly) - room(p - Vector2(H, 0), fly), room(p + Vector2(0, H), fly) - room(p - Vector2(0, H), fly)).normalized()

## Can a body of this radius go straight from a to b?
func straight(a: Vector2, b: Vector2, r: float, fly := false) -> bool:
	var l := a.distance_to(b); var d := (b - a) / maxf(l, 0.001); var t := 0.0
	while t < l:
		var c := room(a + d * t, fly)
		if c < r: return false
		t += maxf(c - r, 0.15)
	return true

func cell(p: Vector2) -> int: return clampi(roundi((p.y - z0) / CELL), 0, nz - 1) * nx + clampi(roundi((p.x - x0) / CELL), 0, nx - 1)
func spot(k: int) -> Vector2: return Vector2(x0 + (k % nx) * CELL, z0 + (k / nx) * CELL)

## Steps from every cell to this place for a body of this radius. Slow (it looks at the whole map): in the game it runs beside, in a thread.
func spread(to: Vector2, r: float, fly := false, most := FAR) -> PackedInt32Array:
	var a := air if fly else land; var far := PackedInt32Array(); far.resize(nx * nz); far.fill(FAR); var q := PackedInt32Array(); q.resize(nx * nz); var n := 0; var at := 0; var c := cell(to); var cx := c % nx; var cz := c / nx
	for j in range(maxi(cz - 2, 0), mini(cz + 3, nz)): for i in range(maxi(cx - 2, 0), mini(cx + 3, nx)):   # he may stand closer to a wall than the big ones can
		var k := j * nx + i; if k == c or a[k] >= r: far[k] = 0; q[n] = k; n += 1
	var steps := [1, -1, nx, -nx, nx + 1, nx - 1, -nx + 1, -nx - 1]
	while at < n:
		var k := q[at]; at += 1; var d := far[k] + 1; if d > most: break
		var i := k % nx; if i == 0 or i == nx - 1 or k < nx or k >= nx * (nz - 1): continue
		for s: int in steps:
			var m := k + s; if far[m] > d and a[m] >= r: far[m] = d; q[n] = m; n += 1
	return far

## Where to go next from p on the way that spread has found; p itself when there is none.
func lead(p: Vector2, far: PackedInt32Array, r: float, fly := false) -> Vector2:
	var k := cell(p); var best := p
	if far[k] == FAR: for s: int in [1, -1, nx, -nx, nx + 1, nx - 1, -nx + 1, -nx - 1]: if k + s >= 0 and k + s < far.size() and far[k + s] < far[k]: k = k + s
	if far[k] == FAR: return p
	for n in 7:
		var i := k % nx; if i == 0 or i == nx - 1 or k < nx or k >= nx * (nz - 1): break
		var m := k; for s: int in [1, -1, nx, -nx, nx + 1, nx - 1, -nx + 1, -nx - 1]: if far[k + s] < far[m]: m = k + s
		if m == k: break
		k = m; var q := spot(k)
		if n > 1 and not straight(p, q, r - 0.05, fly): break
		best = q
	return best
