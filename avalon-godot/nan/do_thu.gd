extends SceneTree
## Makes what the creatures that go with Cai can wear (scripts/tack.gd): godot --headless --path . -s nan/do_thu.gd [-- soi qua_sat]   -> nhan-vat/thu-do-KIND.res, vat-pham/yp-*.res
## Nothing is placed by hand: the body is measured in slices along its neck and its trunk, so a collar and a cover lie on it as on a real one, and take the bones of the skin below them. To be run again when one of the six bodies is made anew.
enum { CLOTH, LEATHER, METAL, WOOD, BONE = 7, STONE = 8, LIGHT = 9, MAIL = 14, SCALE = 15, SILK = 17 }
# neck, trunk: from, to (in the pose of rest); of: whose skin counts; back: how far the cover goes down each side; q: which share of the skin lies below it; hang: where the charm hangs, as an angle round the neck (PI is below)
const FIT := {
	"soi": {"neck": [Vector3(0, .86, .36), Vector3(0, 1.0, .54)], "trunk": [Vector3(0, .80, -.44), Vector3(0, .80, .20)], "nof": ["neck", "neck2"], "tof": ["hips", "spine", "chest", "bung_thit"], "back": 1.85, "q": .72, "k": 1.0},
	"qua_sat": {"neck": [Vector3(0, 1.29, .19), Vector3(0, 1.40, .34)], "trunk": [Vector3(0, 1.255, -.18), Vector3(0, 1.27, .10)], "nof": ["neck", "chest", "head"], "tof": ["hips", "chest", "bung_thit"], "back": 1.30, "q": .80, "k": .50},
	"coc_dam": {"neck": [Vector3(0, .37, .08), Vector3(0, .37, .22)], "trunk": [Vector3(0, .34, -.36), Vector3(0, .36, .06)], "nof": ["chest", "head", "throat"], "tof": ["hips", "chest", "bung_thit"], "back": 1.15, "q": .66, "k": 1.05},
	"doi_do": {"neck": [Vector3(0, 1.345, .13), Vector3(0, 1.40, .24)], "trunk": [Vector3(0, 1.27, -.16), Vector3(0, 1.32, .08)], "nof": ["neck", "chest", "head"], "tof": ["hips", "chest", "bung_thit"], "back": 1.10, "q": .72, "k": .42},
	"dom_lua": {"neck": [Vector3(0, 1.12, -.01), Vector3(0, 1.20, .0)], "trunk": [Vector3(0, .99, -.03), Vector3(0, 1.12, -.02)], "nof": ["chest", "head"], "tof": ["hips", "chest"], "back": 2.6, "q": .70, "k": .42},
	"nhen_dem": {"neck": [Vector3(0, .50, -.02), Vector3(0, .50, .06)], "trunk": [Vector3(0, .55, -.58), Vector3(0, .53, -.16)], "nof": ["hips", "abdomen"], "tof": ["abdomen"], "back": 1.35, "q": .70, "k": .62, "nq": .30}}
const GOLD := Color("c79a3e"); const IRON := Color("565b63"); const STEEL := Color("a3abb5"); const HIDE := Color("6b4526"); const DARK := Color("33241a")

var vs: PackedVector3Array; var bi: PackedInt32Array; var bw: PackedFloat32Array; var bones: PackedStringArray
var P := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var U := PackedVector2Array(); var K := PackedVector2Array(); var Q := PackedFloat32Array(); var B := PackedInt32Array(); var W := PackedFloat32Array(); var I := PackedInt32Array(); var held := []      # held: [bones, weights] all that is put down now hangs on, else what the skin below has

func _initialize() -> void:
	var only := OS.get_cmdline_user_args(); var Ta: GDScript = load("res://scripts/tack.gd")
	for kind: String in FIT:
		if only and not kind in only: continue
		var b: Body = load("res://nhan-vat/%s.res" % kind); var a := b.mesh.surface_get_arrays(0); vs = a[0]; bi = a[10]; bw = a[11]; bones = b.bones; var f: Dictionary = FIT[kind]
		var neck := Tube.new(self, f.neck, f.nof, f.get("nq", f.q), 10); var trunk := Tube.new(self, f.trunk, f.tof, f.q, 22); var out := Body.new(); var all := {}
		for id: String in Ta.ALL: _clear(); _build(id, neck, trunk, f); all[id] = _mesh(true)
		out.meta = {"things": all}; ResourceSaver.save(out, "res://nhan-vat/thu-do-%s.res" % kind, ResourceSaver.FLAG_COMPRESS); print(kind, " neck %.3f trunk %.3f" % [neck.at(.5, PI / 2).distance_to(neck.mid(.5)), trunk.at(.5, 0).distance_to(trunk.mid(.5))], " triangles ", all.values().map(func(m): return m.surface_get_array_index_len(0) / 3))
		if kind == "soi":      # what lies on the ground, or on a shelf, is the wolf's
			for id: String in Ta.ALL:
				_clear(); _build(id, neck, trunk, f); var box := AABB(P[0], Vector3.ZERO); for p in P: box = box.expand(p)
				var s := 0.45 / maxf(box.size.x, maxf(box.size.y, box.size.z)); for i in P.size(): P[i] = (P[i] - box.get_center()) * s
				var g := Body.new(); g.mesh = _mesh(false); g.meta = {"pal": Ta.PAL}; ResourceSaver.save(g, "res://vat-pham/%s.res" % id, ResourceSaver.FLAG_COMPRESS)
	quit()

func _clear() -> void: P = []; N = []; C = []; U = []; K = []; Q = []; B = []; W = []; I = []; held = []
func _mesh(skinned: bool) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[0] = P; a[1] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = K; a[Mesh.ARRAY_CUSTOM0] = Q; a[Mesh.ARRAY_INDEX] = I
	if skinned: a[Mesh.ARRAY_BONES] = B; a[Mesh.ARRAY_WEIGHTS] = W
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); return m

## A trunk or a neck, measured: how far its skin stands from the line through its middle, for every slice and every side. s: 0 behind, 1 before; a: 0 above, PI/2 left, PI below.
class Tube:
	const M := 28
	var o; var a: Vector3; var d: Vector3; var up: Vector3; var side: Vector3; var L: float; var n: int; var r := []; var near := PackedInt32Array(); var keep := {}
	func _init(o_, line: Array, names: Array, q: float, n_: int) -> void:
		o = o_; a = line[0]; L = line[0].distance_to(line[1]); d = (line[1] - line[0]) / L; up = Vector3.UP if absf(d.y) < .8 else Vector3.BACK; up = (up - d * up.dot(d)).normalized(); side = up.cross(d); n = n_
		for i in o.bones.size(): if String(o.bones[i]).trim_suffix("_nua") in names: keep[i] = 1
		var bins := []; for i in (n + 1) * M: bins.append([])
		for v in o.vs.size():
			var best := 0; for j in 4: if o.bw[v * 4 + j] > o.bw[v * 4 + best]: best = j
			if not keep.has(o.bi[v * 4 + best]): continue
			near.append(v); var p: Vector3 = o.vs[v] - a; var s := p.dot(d) / L * n; var x := p.dot(side); var y := p.dot(up); var i := roundi(s)
			if i < 0 or i > n or absf(s - i) > .75: continue
			bins[i * M + posmod(roundi(atan2(x, y) / TAU * M), M)].append(Vector2(x, y).length())
		for b in bins: b.sort(); r.append(b[int((b.size() - 1) * q)] if b.size() > 2 else -1.0)
		for i in n + 1:      # where nothing was measured, what lies on both sides of it
			var row: Array = r.slice(i * M, i * M + M); var some := row.filter(func(x): return x > 0); if some.is_empty(): continue
			for j in M: if row[j] < 0:
				var l := 1; while row[posmod(j - l, M)] < 0: l += 1
				var g := 1; while row[posmod(j + g, M)] < 0: g += 1
				r[i * M + j] = lerpf(row[posmod(j - l, M)], row[posmod(j + g, M)], float(l) / (l + g))
		for i in n + 1:
			if r[i * M] >= 0: continue
			for k in range(1, n + 1):
				var other := i - k if i - k >= 0 and r[(i - k) * M] >= 0 else i + k if i + k <= n and r[(i + k) * M] >= 0 else -1
				if other >= 0: for j in M: r[i * M + j] = r[other * M + j]
				if other >= 0: break
		for t in 3:      # smooth: a strap spans the hollows
			var c := r.duplicate(); for i in n + 1: for j in M:
				var sum := 0.0; for e in [[0, 0, 2.0], [0, 1, 1.0], [0, -1, 1.0], [1, 0, 1.0], [-1, 0, 1.0]]: sum += c[clampi(i + e[0], 0, n) * M + posmod(j + e[1], M)] * e[2]
				r[i * M + j] = maxf(sum / 6.0, c[i * M + j] * .93)
	func mid(s: float) -> Vector3: return a + d * L * s
	func out(w: float) -> Vector3: return up * cos(w) + side * sin(w)
	func wide(s: float, w: float) -> float:
		var x := clampf(s, 0, 1) * n; var y := fposmod(w / TAU * M, M); var i := mini(int(x), n - 1); var j := int(y); var u := x - i; var v := y - j
		return lerpf(lerpf(r[i * M + j % M], r[i * M + (j + 1) % M], v), lerpf(r[(i + 1) * M + j % M], r[(i + 1) * M + (j + 1) % M], v), u)
	func at(s: float, w: float, lift := 0.0) -> Vector3: return mid(s) + out(w) * (wide(s, w) + lift)
	func hold(p: Vector3) -> Array:      # the bones of the skin that lies nearest, smoothed over a few
		var l := []; var worst := INF
		for v in near:
			var q: float = o.vs[v].distance_squared_to(p); if q >= worst: continue
			l.append([q, v]); l.sort_custom(func(x, y): return x[0] < y[0]); l = l.slice(0, 6); worst = l[-1][0] if l.size() == 6 else INF
		var sum := {}; for e in l: for j in 4: var b: int = o.bi[e[1] * 4 + j]; if keep.has(b): sum[b] = sum.get(b, 0.0) + o.bw[e[1] * 4 + j]
		var ks := sum.keys(); ks.sort_custom(func(x, y): return sum[x] > sum[y]); ks = ks.slice(0, 4); var all := 0.0; for k in ks: all += sum[k]
		var bb := []; var ww := []; for j in 4: bb.append(ks[j] if j < ks.size() else 0); ww.append(sum[ks[j]] / all if j < ks.size() else 0.0)
		return [bb, ww]

func _dot(p: Vector3, nn: Vector3, col: Color, stuff: int, uv: Vector2, h: Array, edge := 0.0, slot := 0) -> int:
	P.append(p); N.append(nn.normalized()); C.append(Color(col.r * .5, col.g * .5, col.b * .5, 1.0)); U.append(uv); K.append(Vector2(slot * 32 + stuff, 0)); Q.append_array([p.x, p.y, p.z, edge]); B.append_array(h[0]); W.append_array(h[1]); return P.size() - 1
func _tri(a: int, b: int, c: int) -> void:
	if (P[b] - P[a]).cross(P[c] - P[a]).dot(N[a] + N[b] + N[c]) > 0: I.append_array([a, c, b])
	else: I.append_array([a, b, c])
func _net(g: Array, nu: int, nv: int, mid: Callable, col, stuff: int, holds: Array, edge := Callable(), slot := 0) -> void:      # a sheet of points; mid(i, j): a point below its skin
	var k := P.size()
	for j in nv + 1: for i in nu + 1:
		var p: Vector3 = g[j * (nu + 1) + i]; var x: Vector3 = g[j * (nu + 1) + mini(i + 1, nu)] - g[j * (nu + 1) + maxi(i - 1, 0)]; var y: Vector3 = g[mini(j + 1, nv) * (nu + 1) + i] - g[maxi(j - 1, 0) * (nu + 1) + i]
		if nu > 2 and g[j * (nu + 1)].distance_to(g[j * (nu + 1) + nu]) < 1e-5 and (i == 0 or i == nu): x = g[j * (nu + 1) + 1] - g[j * (nu + 1) + nu - 1]
		var c := x.cross(y); if c.dot(p - mid.call(i, j)) < 0: c = -c
		_dot(p, c, col.call(i, j) if col is Callable else col, stuff, Vector2(p.x + p.z, p.y), holds[j * (nu + 1) + i], edge.call(i, j) if edge.is_valid() else 0.0, slot)
	for j in nv: for i in nu: var a := k + j * (nu + 1) + i; _tri(a, a + 1, a + nu + 1); _tri(a + 1, a + nu + 2, a + nu + 1)

## A cord or a strap along points: wide by thick, its broad side to `out`.
func _cord(path: Array, outs: Array, wide: float, thick: float, col, stuff: int, t: Tube, closed := false, ring := 8, slot := 0) -> void:
	var g := []; var h := []; var n := path.size(); var m := n if closed else n - 1; var mids := []
	for i in n:
		var a: Vector3 = path[posmod(i - 1, n) if closed else maxi(i - 1, 0)]; var b: Vector3 = path[posmod(i + 1, n) if closed else mini(i + 1, n - 1)]; var d := (b - a).normalized(); var o: Vector3 = (outs[i] - d * outs[i].dot(d)).normalized(); var s := d.cross(o); var hold := held if held else t.hold(path[i]); mids.append(path[i])
		for k in ring + 1: var w := TAU * k / ring; var c := cos(w); var z := sin(w); g.append(path[i] + s * signf(c) * pow(absf(c), .55) * wide * .5 + o * signf(z) * pow(absf(z), .55) * thick * .5); h.append(hold)
	if closed: g.append_array(g.slice(0, ring + 1)); h.append_array(h.slice(0, ring + 1)); mids.append(mids[0])
	_net(g, ring, m, func(_i, j): return mids[j], col, stuff, h, func(i, _j): return .8 if absf(cos(TAU * i / ring)) > .8 else 0.0, slot)
func _band(t: Tube, s: float, wide: float, thick: float, col: Color, stuff: int, lift := 0.0, from := -PI, to := PI, tilt := 0.0) -> void:
	var path := []; var outs := []; var closed := to - from > TAU - .01; var n := 40 if closed else 26
	for i in n if closed else n + 1: var w := lerpf(from, to, float(i) / n); path.append(t.at(s + tilt * cos(w), w, thick * .5 + lift)); outs.append(t.out(w))
	_cord(path, outs, wide, thick, col, stuff, t, closed)
func _lathe(p: Vector3, up_: Vector3, prof: Array, col: Color, stuff: int, h: Array, sides := 10, slot := 0) -> void:      # prof: [how wide, how high]
	var x := up_.cross(Vector3.RIGHT if absf(up_.x) < .8 else Vector3.UP).normalized(); var z := up_.cross(x); var g := []; var hs := []; var lo: float = prof[0][1]; var hi: float = prof[-1][1]
	for q in prof: for i in sides + 1: var w := TAU * i / sides; g.append(p + up_ * q[1] + (x * cos(w) + z * sin(w)) * maxf(q[0], .0002)); hs.append(h)
	_net(g, sides, prof.size() - 1, func(_i, j): return p + up_ * lerpf(prof[j][1], (lo + hi) * .5, .5), col, stuff, hs, func(_i, _j): return .4, slot)
func _ball(p: Vector3, r: float, col: Color, stuff: int, h: Array, slot := 0) -> void:
	var l := []; for i in 7: var w := PI * i / 6; l.append([sin(w) * r, -cos(w) * r])
	_lathe(p, Vector3.UP, l, col, stuff, h, 9, slot)
func _thorn(p: Vector3, o: Vector3, r: float, long: float, col: Color, stuff: int, h: Array) -> void: _lathe(p, o, [[r * 1.25, -r * .3], [r * 1.2, r * .25], [r * .8, r * .5], [r * .5, long * .55], [r * .02, long]], col, stuff, h, 8)

## A plate or a blanket that lies over the back from s0 to s1; lift(u, v) how high above the skin (u along, v across), trim: a cord round its rim.
func _cover(t: Tube, s0: float, s1: float, half: float, lift: Callable, col, stuff: int, nu: int, nv: int, rim := Callable()) -> Array:
	var g := []; var h := []; var under := []; var mids := []
	for j in nv + 1: for i in nu + 1:
		var u := float(i) / nu; var v := float(j) / nv; var w := lerpf(-half, half, v); var s := lerpf(s0, s1, u); if rim.is_valid(): s = rim.call(u, w, s)
		var p := t.at(s, w, lift.call(u, v)); g.append(p); h.append(t.hold(p)); under.append(t.at(s, w, -.004)); mids.append(t.mid(s))
	_net(g, nu, nv, func(i, j): return mids[j * (nu + 1) + i], col, stuff, h)
	var edge := []; for i in nu + 1: edge.append(i)      # its rim goes down to the skin, so that it has a body
	for j in range(1, nv + 1): edge.append(j * (nu + 1) + nu)
	for i in range(nu - 1, -1, -1): edge.append(nv * (nu + 1) + i)
	for j in range(nv - 1, -1, -1): edge.append(j * (nu + 1))
	var sg := []; var sh := []; var c: Vector3 = g[nv / 2 * (nu + 1) + nu / 2]
	for e in edge: sg.append(g[e]); sh.append(h[e])
	for e in edge: sg.append(under[e]); sh.append(h[e])
	_net(sg, edge.size() - 1, 1, func(i, _j): return c.lerp(sg[i], .6), col.call(0, 0) if col is Callable else col, stuff, sh); return edge.map(func(e): return g[e])
func _trim(l: Array, t: Tube, wide: float, thick: float, col: Color, stuff: int) -> void:
	var p := []; for x in l: if p.is_empty() or x.distance_to(p[-1]) > .001: p.append(x)
	if p[0].distance_to(p[-1]) < .001: p.pop_back()
	_cord(p, p.map(func(x): var m: Vector3 = x - t.a; return (m - t.d * m.dot(t.d)).normalized()), wide, thick, col, stuff, t, true, 6)

func _build(id: String, n: Tube, t: Tube, f: Dictionary) -> void:
	var k: float = f.k; var half: float = f.back
	match id:
		"yp-co_da":
			_band(n, .5, .062 * k, .012 * k, HIDE, LEATHER); for s in [.5 - .026 * k / n.L, .5 + .026 * k / n.L]: _band(n, s, .008 * k, .015 * k, DARK, LEATHER)
			for i in 14: var w := TAU * i / 14; var p := n.at(.5, w, .013 * k); _ball(p, .0085 * k, GOLD, METAL, n.hold(p))
			_ring(n, k, GOLD)
		"yp-co_gai":
			_band(n, .5, .072 * k, .014 * k, DARK, LEATHER); for s in [.5 - .032 * k / n.L, .5 + .032 * k / n.L]: _band(n, s, .012 * k, .018 * k, IRON, METAL)
			for i in 12: var w := TAU * (i + .5) / 12; var p := n.at(.5, w, .013 * k); _thorn(p, n.out(w), .013 * k, .068 * k, STEEL, METAL, n.hold(p))
			_ring(n, k, IRON)
		"yp-co_chuong":
			_band(n, .5, .050 * k, .013 * k, Color("7a2c28"), CLOTH); for s in [.5 - .025 * k / n.L, .5 + .025 * k / n.L]: _band(n, s, .010 * k, .017 * k, GOLD, METAL)
			for i in 9: var w := PI + (i - 4) * .40; var p := n.at(.5, w, .016 * k); var h := n.hold(p); var dn := (n.out(w) * .5 + Vector3.DOWN).normalized() if absf(n.d.y) < .9 else (n.out(w) + Vector3.DOWN * .6).normalized(); var z := k * (1.25 if i == 4 else .85); _lathe(p, dn, [[.005 * z, -.004 * z], [.012 * z, .004 * z], [.017 * z, .016 * z], [.020 * z, .032 * z], [.028 * z, .044 * z], [.026 * z, .047 * z], [.015 * z, .036 * z]], GOLD, METAL, h, 12); _ball(p + dn * .046 * z, .008 * z, IRON, METAL, h)
		"yp-co_rong":
			_band(n, .5, .080 * k, .016 * k, Color("2c2f38"), SCALE); for s in [.5 - .038 * k / n.L, .5 + .038 * k / n.L]: _band(n, s, .013 * k, .021 * k, GOLD, METAL)
			for i in 10: var w := TAU * (i + .5) / 10; var p := n.at(.5, w, .014 * k); var h := n.hold(p); var o := (n.out(w) - n.d * .55).normalized(); _lathe(p, n.out(w), [[.018 * k, -.004 * k], [.018 * k, .008 * k], [.012 * k, .013 * k]], GOLD, METAL, h); _thorn(p + n.out(w) * .006 * k, o, .013 * k, .088 * k, Color("e6dcc2"), BONE, h)
			var q := n.at(.5, 0.0, .016 * k); _gem(q, n.out(0.0), .022 * k, n.hold(q))
		"yp-lung_vai":
			var e := _cover(t, .02, .98, half, func(u, v): var a := absf(fposmod(u * 6 + v * 8, 1.0) - .5) * 2; var b := absf(fposmod(u * 6 - v * 8 + 40, 1.0) - .5) * 2; return (.010 + .011 * minf(sqrt(1 - a * a * .98), sqrt(1 - b * b * .98))) * maxf(k, .55), func(i, j): return Color("3f6a7c") if (i / 6 + j / 7) % 2 else Color("4a788a"), CLOTH, 44, 56)
			_trim(e, t, .022 * k, .016 * k, Color("c8a764"), CLOTH); _girth(t, half, k, HIDE)
			for i in 9: for sd in [-1, 1]: var p := t.at(lerpf(.06, .94, i / 8.0), half * sd, .012 * k); var h := t.hold(p); var dn = (t.out(half * sd) * .25 + t.out(half * sd).cross(t.d) * -sd * .0 + (Vector3.DOWN if absf(t.d.y) < .8 else -t.d)).normalized(); _lathe(p, dn, [[.003 * k, 0], [.009 * k, .008 * k], [.007 * k, .016 * k], [.012 * k, .040 * k], [.011 * k, .046 * k]], Color("c8a764"), CLOTH, h, 7)
		"yp-lung_da":
			_girth(t, half, k, DARK)
			for i in 3: var a := .02 + i * .31; var e := _cover(t, a, a + .36, half * [.86, 1.0, .92][i], func(u, _v): return (.010 + .016 * u) * k, func(_i, _j): return HIDE.lightened(.05 * i), LEATHER, 12, 34, func(u, w, s): return s - (.05 * (absf(w) / half) if i == 0 else 0.0)); _trim(e, t, .014 * k, .013 * k, DARK, LEATHER)
			for i in 3: for j in 7: var w := lerpf(-half, half, (j + .5) / 7) * .84; var p := t.at(.02 + i * .31 + .31, w, .028 * k); _ball(p, .0085 * k, GOLD, METAL, t.hold(p))
		"yp-lung_vay":
			_girth(t, half, k, HIDE); _cover(t, .02, .98, half * .97, func(_u, _v): return .006 * k, DARK, LEATHER, 16, 30); var rows := 9; var many := clampi(roundi(half * 2 * t.wide(.5, half * .5) / (t.L / rows * .95)), 5, 30)
			for i in rows: for j in many + i % 2:      # small plates, each over the two behind it
				var s := lerpf(.06, .97, float(i) / (rows - 1)); var w := lerpf(-half, half, (j + (.0 if i % 2 else .5)) / many) * .97; var p := t.at(s, w, .012 * k); _plate(p, t.out(w), -t.d, half * t.wide(s, w) / many * 1.18, t.L / rows * 1.75, .004 * k, STEEL.darkened(.12 * ((i * 7 + j * 3) % 3)), t.hold(p))
			for sd in [-1, 1]: _strip(t, .02, .99, half * .985 * sd, .016 * k, .020 * k, GOLD, METAL)
			_band(t, .99, .020 * k, .022 * k, GOLD, METAL, 0.0, -half, half)
		"yp-lung_vua":
			_girth(t, half, k, Color("5a1f22")); var m := 5
			for i in m: var a := .0 + i * .19; var e := _cover(t, a, a + .235, half * (.80 + .06 * i if i < 3 else .95), func(u, v): return (.010 + .018 * u + .012 * pow(maxf(0.0, 1.0 - absf(v - .5) * 9.0), 2.0)) * k, Color("8d2f2c") if i % 2 else Color("9aa3ae"), METAL, 10, 44, func(u, w, s): return s - .035 * cos(w * PI / half) * (1.0 - u)); _trim(e, t, .013 * k, .013 * k, GOLD, METAL)
			for i in m: var s := .0 + i * .19 + .20; var p := t.at(s, 0, .038 * k); var h := t.hold(p); _thorn(p, (t.up - t.d * .7).normalized(), .016 * k, (.055 + .012 * (2 - absi(i - 2))) * k, GOLD, METAL, h); for sd in [-1, 1]: var q := t.at(s, .55 * half * sd, .030 * k); _gem(q, t.out(.55 * half * sd), .013 * k, t.hold(q))
		"yp-bua_go", "yp-bua_lua", "yp-bua_trang", "yp-bua_sao": _charm(id, n, k)

func _ring(n: Tube, k: float, col: Color) -> void:      # the ring below, for a charm
	var p := n.at(.5, PI, .014 * k); _lathe(p, n.out(PI), [[.013 * k, -.002 * k], [.013 * k, .008 * k], [.007 * k, .012 * k]], col, METAL, n.hold(p))
func _girth(t: Tube, _half: float, k: float, col: Color) -> void: for s in [.24, .74]: _band(t, s, .034 * k, .011 * k, col, LEATHER, -.002 * k); var p := t.at(s, PI, .010 * k); _lathe(p, t.out(PI), [[.017 * k, -.002 * k], [.017 * k, .007 * k], [.012 * k, .009 * k]], GOLD, METAL, t.hold(p), 4)
func _strip(t: Tube, s0: float, s1: float, w: float, wide: float, thick: float, col: Color, stuff: int) -> void:
	var p := []; var o := []; for i in 21: p.append(t.at(lerpf(s0, s1, i / 20.0), w, thick * .4)); o.append(t.out(w))
	_cord(p, o, wide, thick, col, stuff, t)
func _gem(p: Vector3, o: Vector3, r: float, h: Array) -> void: _lathe(p, o, [[r * 1.4, -r * .3], [r * 1.4, r * .25], [r * 1.05, r * .4]], GOLD, METAL, h, 12); _lathe(p + o * r * .3, o, [[r, 0], [r * .92, r * .35], [r * .5, r * .75], [0, r * .85]], Color(1.5, 1.5, 1.5), LIGHT, h, 8, 5)
func _plate(p: Vector3, o: Vector3, down: Vector3, wide: float, long: float, thick: float, col: Color, h: Array) -> void:      # a scale: round at its end, bent, lifted there
	var x := o.cross(down).normalized(); var g := []; var hs := []; var nu := 6; var nv := 5
	for j in nv + 1: for i in nu + 1: var v := float(j) / nv; var u := float(i) / nu * 2 - 1; var w := wide * .5 * (sqrt(maxf(0.02, 1 - pow(maxf(v - .45, 0) / .55, 2.0))) if v > .45 else 1.0); g.append(p + x * u * w + down * long * (v - .35) + o * (thick * (1 + 3.0 * v) - u * u * wide * .10)); hs.append(h)
	_net(g, nu, nv, func(i, j): return g[j * (nu + 1) + i] - o * .02, col, METAL, hs, func(i, j): return .7 if j >= nv - 1 or i in [0, nu] else 0.0)
func _charm(id: String, n: Tube, k: float) -> void:
	var up_ := absf(n.d.y) > .8; var w := PI if not up_ else 0.0; var o := n.out(w); var p := n.at(.5, w, .010 * k); var h := n.hold(p); held = h; var dn := (Vector3.DOWN + o * (.45 if not up_ else .30)).normalized(); var fr := n.d if not up_ else o; fr = (fr - dn * fr.dot(dn)).normalized(); var x := dn.cross(fr)
	_band_cord(n, k)
	var a := p + dn * .030 * k; _cord([p, p + dn * .015 * k, a], [fr, fr, fr], .006 * k, .006 * k, GOLD, METAL, n, false, 6)
	match id:
		"yp-bua_go":
			_slab(a + dn * .045 * k, x, dn, fr, Vector3(.058, .080, .012) * k, Color("8a6238"), WOOD, h); for i in 4: _slab(a + dn * (.022 + .015 * i) * k + fr * .0065 * k, x, dn, fr, Vector3([.030, .022, .034, .018][i], .004, .003) * k, DARK, WOOD, h)
		"yp-bua_lua":
			_lathe(a, dn, [[.005 * k, 0], [.024 * k, .010 * k], [.026 * k, .015 * k]], IRON, METAL, h, 12); _lathe(a + dn * .066 * k, dn, [[.026 * k, 0], [.026 * k, .006 * k], [.012 * k, .013 * k]], IRON, METAL, h, 12)
			for i in 5: var e := (x * cos(TAU * i / 5) + fr * sin(TAU * i / 5)) * .023 * k; _cord([a + dn * .013 * k + e, a + dn * .068 * k + e], [e, e], .004 * k, .004 * k, IRON, METAL, n, false, 5)
			_lathe(a + dn * .062 * k, -dn, [[.004 * k, 0], [.015 * k, .010 * k], [.011 * k, .024 * k], [.003 * k, .042 * k]], Color(1.6, 1.0, .45), LIGHT, h, 9)
		"yp-bua_trang":
			var c := a + dn * .040 * k; var l := []; var os := []; for i in 17: var q := lerpf(.62, TAU - .62, i / 16.0); l.append(c + (-dn * cos(q) + x * sin(q)) * .036 * k); os.append(fr)
			var g := P.size(); _cord(l, os, .020 * k, .012 * k, Color("cfd8e6"), METAL, n, false, 8); for i in range(g, P.size()): var q := P[i] - c; var s := clampf((-q.normalized().dot(-dn) + 1.0) * .62, .12, 1.0); var on := c + q.normalized() * .036 * k; P[i] = on + (P[i] - on) * s; Q[(i) * 4] = P[i].x; Q[i * 4 + 1] = P[i].y; Q[i * 4 + 2] = P[i].z
			_ball(c + fr * .001, .010 * k, Color(1.3, 1.4, 1.6), LIGHT, h, 0)
		"yp-bua_sao":
			var c := a + dn * .040 * k; for i in 8: var q := TAU * i / 8; _lathe(c, (-dn * cos(q) + x * sin(q)).normalized(), [[.010 * k, 0], [.007 * k, .016 * k], [0, (.046 if i % 2 == 0 else .030) * k]], GOLD if i % 2 else Color("f0e2b0"), METAL, h, 6)
			_ball(c + fr * .006 * k, .014 * k, Color(1.5, 1.45, 1.2), LIGHT, h, 0)
	held = []
func _band_cord(n: Tube, k: float) -> void: var was := held; held = []; _band(n, .5, .012 * k, .010 * k, DARK, LEATHER); held = was      # a thong of its own: it hangs also where there is no collar
func _slab(c: Vector3, x: Vector3, y: Vector3, z: Vector3, s: Vector3, col: Color, stuff: int, h: Array) -> void:
	for q in [[x, y, z, s.x, s.y, s.z], [x, y, -z, s.x, s.y, s.z], [y, z, x, s.y, s.z, s.x], [y, z, -x, s.y, s.z, s.x], [x, z, y, s.x, s.z, s.y], [x, z, -y, s.x, s.z, s.y]]:
		var k := P.size(); for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]: _dot(c + q[2] * q[5] * .5 + q[0] * q[3] * .5 * e[0] + q[1] * q[4] * .5 * e[1], q[2], col, stuff, Vector2(e[0] * q[3], e[1] * q[4]), h, .5)
		_tri(k, k + 1, k + 2); _tri(k, k + 2, k + 3)
