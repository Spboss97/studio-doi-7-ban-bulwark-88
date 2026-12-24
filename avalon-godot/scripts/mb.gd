class_name MB
extends RefCounted
## A small sculptor: puts together one mesh out of bevelled boards, turned and bent tubes, chipped stones, sheets of cloth and leaves.

enum { WOOD, STONE, CLOTH, METAL, BARK, SKIN, STRAW, LEATHER, ROCK = 10, CAP = 11 }
var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()
var uv := PackedVector2Array()
var uv2 := PackedVector2Array()
var ix := PackedInt32Array()
var rng := RandomNumberGenerator.new()
var at := Transform3D.IDENTITY   # everything added is placed by this first

func _init(s := 1) -> void: rng.seed = s
func r(a: float, b: float) -> float: return rng.randf_range(a, b)

func point(p: Vector3, nn: Vector3, col: Color, u: Vector2, stuff: float) -> int:
	v.append(at * p); n.append((at.basis * nn).normalized()); c.append(col); uv.append(u); uv2.append(Vector2(stuff, 0)); return v.size() - 1

func tri(a: int, b: int, d: int) -> void:   # turned so that it is seen from the side its normals look to
	if (v[b] - v[a]).cross(v[d] - v[a]).dot(n[a] + n[b] + n[d]) > 0: ix.append_array([a, d, b])
	else: ix.append_array([a, b, d])

func face(pts: Array, out: Vector3, col: Color, stuff: int, us: Array = []) -> void:
	var nn: Vector3 = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
	if nn.dot(out) < 0: nn = -nn
	var k := v.size()
	for i in pts.size(): point(pts[i], nn, col, us[i] if us else Vector2(pts[i].x + pts[i].z, pts[i].y), stuff)
	for i in range(1, pts.size() - 1): tri(k, k + i, k + i + 1)

func shade(col: Color, d := 0.12) -> Color: var f := r(1 - d, 1 + d); return Color(col.r * f, col.g * f, col.b * f, col.a)

## A board or block with broken edges. t: its middle and turn.
func box(t: Transform3D, size: Vector3, col: Color, stuff := WOOD, bevel := 0.02) -> void:
	var s := size / 2; var b := minf(bevel, minf(s.x, minf(s.y, s.z)) * 0.8); var long := size.max_axis_index(); var o := Vector2(r(0, 40), r(0, 40)); col = shade(col)
	var P := func(ax: int, sg: Vector3) -> Vector3: var q := Vector3(sg.x * (s.x - b), sg.y * (s.y - b), sg.z * (s.z - b)); q[ax] = sg[ax] * s[ax]; return q
	var U := func(q: Vector3) -> Vector2: return o + Vector2(q[long], q[(long + 1) % 3] + q[(long + 2) % 3])
	var put := func(pts: Array, out: Vector3) -> void: face(pts.map(func(q): return t * q), t.basis * out, col, stuff, pts.map(U))
	for ax in 3:
		var a1 := (ax + 1) % 3; var a2 := (ax + 2) % 3
		for sg in [-1.0, 1.0]:
			var q := []
			for w in [[-1, -1], [1, -1], [1, 1], [-1, 1]]: var e := Vector3.ZERO; e[ax] = sg; e[a1] = w[0]; e[a2] = w[1]; q.append(P.call(ax, e))
			var out := Vector3.ZERO; out[ax] = sg; put.call(q, out)
			for sh in [-1.0, 1.0]:   # the edge between this face and the next axis
				var e0 := Vector3.ZERO; e0[ax] = sg; e0[a1] = sh; e0[a2] = -1; var e1 := e0; e1[a2] = 1; var oo := Vector3.ZERO; oo[ax] = sg; oo[a1] = sh
				put.call([P.call(ax, e0), P.call(ax, e1), P.call(a1, e1), P.call(a1, e0)], oo)
	for i in 8: var e := Vector3(-1 if i & 1 else 1, -1 if i & 2 else 1, -1 if i & 4 else 1); put.call([P.call(0, e), P.call(1, e), P.call(2, e)], e)

func board(a: Vector3, b: Vector3, wide: float, thick: float, col: Color, up := Vector3.UP, stuff := WOOD, bevel := 0.015) -> void:
	var z := (b - a).normalized(); var x := up.cross(z)
	if x.length() < 0.01: x = Vector3.RIGHT.cross(z)
	x = x.normalized(); box(Transform3D(Basis(x, z.cross(x), z), (a + b) / 2), Vector3(wide, thick, a.distance_to(b)), col, stuff, bevel)

## A tube through points, each with its own thickness (a number, or Vector2 for an oval). Smooth.
func tube(path: Array, radii: Array, col, stuff := WOOD, sides := 8, rough := 0.0, ref := Vector3.ZERO, caps := true) -> void:
	var m := path.size(); var x := ref; var rings := []; var len_ := 0.0; var o := r(0, 30); var lens := []
	for i in m:
		var d: Vector3 = (path[mini(i + 1, m - 1)] - path[maxi(i - 1, 0)]).normalized()
		if x == Vector3.ZERO: x = Vector3.RIGHT if absf(d.x) < 0.8 else Vector3.FORWARD
		x = (x - d * x.dot(d)).normalized(); var y := d.cross(x); var rr = radii[i]; var rx: float = rr.x if rr is Vector2 else rr; var ry: float = rr.y if rr is Vector2 else rr; var ring := []
		for s in sides:
			var a := TAU * s / sides; var k := 1.0 + (r(-rough, rough) if rough > 0 else 0.0); ring.append(path[i] + x * cos(a) * rx * k + y * sin(a) * ry * k)
		rings.append(ring)
		if i > 0: len_ += path[i].distance_to(path[i - 1])
		lens.append(len_)
	var k0 := v.size(); var girth := 0.0
	for rr in radii: girth = maxf(girth, TAU * (maxf(rr.x, rr.y) if rr is Vector2 else rr))
	for i in m:
		for s in sides + 1:
			var q: Vector3 = rings[i][s % sides]; var du: Vector3 = rings[i][(s + 1) % sides] - rings[i][(s - 1 + sides) % sides]; var dv: Vector3 = rings[mini(i + 1, m - 1)][s % sides] - rings[maxi(i - 1, 0)][s % sides]
			var nn := du.cross(dv).normalized(); var outw: Vector3 = q - path[i]
			if nn.length() < 0.5: nn = outw.normalized()
			if nn.dot(outw) < 0: nn = -nn
			point(q, nn, col[i] if col is Array else col, Vector2(o + lens[i], o + girth * s / sides), stuff)
	for i in m - 1:
		for s in sides: var a := k0 + i * (sides + 1) + s; var b := a + sides + 1; tri(a, a + 1, b); tri(a + 1, b + 1, b)
	if caps:
		for e in [0, m - 1]:
			var out: Vector3 = (path[0] - path[1]) if e == 0 else (path[m - 1] - path[m - 2]); var kk: Color = col[e] if col is Array else col; var mid := point(path[e], out, kk, Vector2(o, o), stuff); var f := v.size()
			for s in sides + 1: point(rings[e][s % sides], out, kk, Vector2(o + cos(TAU * s / sides) * 0.1, o + sin(TAU * s / sides) * 0.1), stuff)
			for s in sides: tri(mid, f + s, f + s + 1)

func ball(p: Vector3, s: Vector3, col: Color, stuff := SKIN, sides := 12, rows := 7, turn := Basis.IDENTITY) -> void:
	var path := []; var rad := []
	for i in rows + 1: var a := PI * i / rows; path.append(p + turn * Vector3(0, -cos(a) * s.y, 0)); rad.append(Vector2(maxf(sin(a), 0.02) * s.x, maxf(sin(a), 0.02) * s.z))
	tube(path, rad, col, stuff, sides, 0.0, turn * Vector3.RIGHT, false)

## A stone: a ball cut by a few planes, so it has true flat faces and sharp ridges.
func stone(p: Vector3, s: Vector3, col: Color, cuts := 11) -> void:
	var f := (1 + sqrt(5.0)) / 2; var pts: Array[Vector3] = []
	for q in [[-1, f, 0], [1, f, 0], [-1, -f, 0], [1, -f, 0], [0, -1, f], [0, 1, f], [0, -1, -f], [0, 1, -f], [f, 0, -1], [f, 0, 1], [-f, 0, -1], [-f, 0, 1]]: pts.append(Vector3(q[0], q[1], q[2]).normalized())
	var tr := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	var tt := []
	for q in tr: tt.append([pts[q[0]], pts[q[1]], pts[q[2]]])
	for step in 2:
		var nx := []
		for q in tt: var a: Vector3 = ((q[0] + q[1]) / 2).normalized(); var b: Vector3 = ((q[1] + q[2]) / 2).normalized(); var d: Vector3 = ((q[2] + q[0]) / 2).normalized(); nx.append_array([[q[0], a, d], [a, q[1], b], [d, b, q[2]], [a, b, d]])
		tt = nx
	var pl := []
	for i in cuts: pl.append([Vector3(r(-1, 1), r(-0.5, 1), r(-1, 1)).normalized(), r(0.62, 0.86)])
	var turn := Basis(Vector3.UP, r(0, TAU)); var cc := shade(col, 0.1)
	for q in tt:
		var w := []
		for e in q:
			var u: Vector3 = e
			for g in pl: var over: float = u.dot(g[0]) - g[1]; if over > 0: u -= g[0] * over
			w.append(p + turn * (u * s))
		var out: Vector3 = (w[0] + w[1] + w[2]) / 3 - p; var side: Vector3 = (w[1] - w[0]).cross(w[2] - w[0])
		if side.length() > 1e-6: face(w, out, cc, STONE)

## A living rock: broken faces with chipped, lighter edges, laid in beds if beds > 0. fine: how often its ball is halved (3 for the big ones, 1 for a pebble).
func rock(p: Vector3, s: Vector3, col: Color, cuts := 9, fine := 3, beds := 0.0, turn := Basis.IDENTITY) -> void:
	var tt := []; var at_ := {}; var pts: Array[Vector3] = []
	var put := func(q: Vector3) -> int:
		var key := Vector3i((q * 4096.0).round())
		if not at_.has(key): at_[key] = pts.size(); pts.append(q)
		return at_[key]
	for a: Vector3 in [Vector3(1, 1, 1), Vector3(-1, 1, 1), Vector3(1, -1, 1), Vector3(-1, -1, 1), Vector3(1, 1, -1), Vector3(-1, 1, -1), Vector3(1, -1, -1), Vector3(-1, -1, -1)]: tt.append([put.call(Vector3(a.x, 0, 0)), put.call(Vector3(0, a.y, 0)), put.call(Vector3(0, 0, a.z))])
	for step in fine + 1:
		var nx := []
		for q in tt: var a: int = put.call((pts[q[0]] + pts[q[1]]).normalized()); var b: int = put.call((pts[q[1]] + pts[q[2]]).normalized()); var d: int = put.call((pts[q[2]] + pts[q[0]]).normalized()); nx.append_array([[q[0], a, d], [a, q[1], b], [d, b, q[2]], [a, b, d]])
		tt = nx
	var pl := []; var cc := shade(col, 0.1); var k := v.size(); turn = turn * Basis(Vector3.UP, r(0, TAU))
	for i in cuts:   # planes well apart from each other, so that every one leaves a face to be seen
		var g := Vector3.UP
		for t in 12:
			g = Vector3(r(-1, 1), r(-0.45, 1), r(-1, 1)).normalized()
			if pl.all(func(o): return o[0].dot(g) < 0.80): break
		pl.append([g, r(0.52, 0.80)])
	var tip := Vector3(r(-0.25, 0.25), 1, r(-0.25, 0.25)).normalized(); var o := r(0, 9)
	for q in pts:
		var u: Vector3 = q
		for turn_ in 2: for g in pl: var over: float = u.dot(g[0]) - g[1]; if over > 0: u -= g[0] * over
		if beds > 0: var y := u.dot(tip) * beds + o; var f := y - floorf(y); u += Vector3(u.x, 0, u.z) * (0.07 * sin(floorf(y) * 7.3) - 0.05 * smoothstep(0.84, 1.0, f))
		u += q * 0.018 * sin(q.x * 9.0 + o) * sin(q.y * 11.0 + o * 2.0) * sin(q.z * 10.0)
		pts[at_[Vector3i((q * 4096.0).round())]] = u
	var sum := PackedVector3Array(); sum.resize(pts.size()); var sharp := PackedFloat32Array(); sharp.resize(pts.size()); sharp.fill(1.0); var fs := []
	for q in tt:
		var n_: Vector3 = ((pts[q[1]] - pts[q[0]]) * s).cross((pts[q[2]] - pts[q[0]]) * s)
		if n_.dot((pts[q[0]] + pts[q[1]] + pts[q[2]]) * s) < 0: n_ = -n_
		fs.append(n_.normalized()); for i in 3: sum[q[i]] += n_
	for i in tt.size(): for j in 3: sharp[tt[i][j]] = minf(sharp[tt[i][j]], fs[i].dot(sum[tt[i][j]].normalized()))
	for i in pts.size():   # where faces meet the edge is worn and pale; low down it is dark
		var edge := smoothstep(0.985, 0.90, sharp[i]); point(p + turn * (pts[i] * s), turn * sum[i].normalized(), cc.lightened(0.16 * edge), Vector2(edge, pts[i].y), ROCK)
	for q in tt: tri(k + q[0], k + q[1], k + q[2])

## A sawn or broken end of a trunk: rings, a little sunk towards the heart. out: which way it looks.
func rings(p: Vector3, out: Vector3, rad: float, col: Color, rough := 0.06, sides := 14) -> void:
	out = out.normalized(); var x := (Vector3.RIGHT if absf(out.x) < 0.8 else Vector3.UP); x = (x - out * x.dot(out)).normalized(); var y := out.cross(x); var o := r(0, 20); var k := v.size(); var wob := []
	for s in sides: wob.append(1.0 + r(-rough, rough))
	for j in 4:
		var t: float = [0.0, 0.45, 0.86, 1.0][j]
		for s in sides + 1: var a := TAU * s / sides; point(p + (x * cos(a) + y * sin(a)) * rad * t * lerpf(1.0, wob[s % sides], t) - out * (0.018 * (1.0 - t)), out, col.lerp(col.darkened(0.45), smoothstep(0.80, 1.0, t)), Vector2(o + 0.35 * sin(a), o + rad * t * 1.1), WOOD)
	for j in 3: for s in sides: var a := k + j * (sides + 1) + s; var b := a + sides + 1; tri(a, a + 1, b); tri(a + 1, b + 1, b)

## A sheet: f(u, v) gives the place. Seen from both sides.
func sheet(f: Callable, nu: int, nv: int, col, stuff := CLOTH, size := Vector2(1, 1), out := Vector3.UP) -> void:
	var g := []; var k := v.size(); var o := Vector2(r(0, 20), r(0, 20))
	for j in nv + 1:
		for i in nu + 1: g.append(f.call(float(i) / nu, float(j) / nv))
	for j in nv + 1:
		for i in nu + 1:
			var a: Vector3 = g[j * (nu + 1) + mini(i + 1, nu)] - g[j * (nu + 1) + maxi(i - 1, 0)]; var b: Vector3 = g[mini(j + 1, nv) * (nu + 1) + i] - g[maxi(j - 1, 0) * (nu + 1) + i]; var nn := a.cross(b).normalized()
			if nn.dot(out) < 0: nn = -nn
			var cc: Color = col.call(float(i) / nu, float(j) / nv) if col is Callable else col
			point(g[j * (nu + 1) + i], nn, cc, o + Vector2(size.x * i / nu, size.y * j / nv), stuff)
	for j in nv:
		for i in nu: var a := k + j * (nu + 1) + i; var b := a + nu + 1; tri(a, a + 1, b); tri(a + 1, b + 1, b)

## A blade: bends from its foot towards lean. Colour alpha grows from 0 to loose at the tip.
func blade(p: Vector3, tall: float, lean: Vector3, wide: float, low: Color, top: Color, segs := 3, loose := 1.0, nn := Vector3.ZERO) -> void:
	var side := lean.cross(Vector3.UP).normalized()
	if side.length() < 0.5: side = Vector3.RIGHT
	var k := v.size(); var nm := nn if nn != Vector3.ZERO else (Vector3.UP * 1.2 + lean).normalized()
	for i in segs + 1:
		var t := float(i) / segs; var q := p + Vector3.UP * tall * (t - 0.18 * t * t * lean.length() / maxf(tall, 0.1)) + lean * t * t; var w := wide * (1 - t * t) * (0.7 + 0.6 * t); var cc := low.lerp(top, t); cc.a = t * loose
		if i == segs: point(q, nm, cc, Vector2(0.5, 1), 0)
		else: point(q - side * w, nm, cc, Vector2(0, t), 0); point(q + side * w, nm, cc, Vector2(1, t), 0)
	for i in segs:
		var a := k + i * 2
		if i == segs - 1: ix.append_array([a, a + 1, a + 2])
		else: ix.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])

func leaf(p: Vector3, along: Vector3, side: Vector3, col: Color, loose: float, nn: Vector3) -> void:
	col.a = loose; var k := v.size(); var pale := col.lightened(0.10); pale.a = loose   # pointed at both ends, widest below the middle, lighter towards the tip
	point(p, nn, col.darkened(0.15) if loose == 0 else col, Vector2(0.5, 0), 0); point(p + along * 0.30 + side, nn, col, Vector2(0, 0.3), 0); point(p + along * 0.30 - side, nn, col, Vector2(1, 0.3), 0); point(p + along * 0.68 + side * 0.72, nn, pale, Vector2(0.1, 0.7), 0); point(p + along * 0.68 - side * 0.72, nn, pale, Vector2(0.9, 0.7), 0); point(p + along, nn, pale, Vector2(0.5, 1), 0)
	ix.append_array([k, k + 1, k + 2, k + 1, k + 3, k + 2, k + 2, k + 3, k + 4, k + 3, k + 5, k + 4])

func mesh(mat: Material) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.surface_set_material(0, mat); return m
