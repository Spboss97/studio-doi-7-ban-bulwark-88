extends SceneTree
## The clans' trimmings (nhan-vat/KIND-NN.res) carry only numbers of bones. When a body gets new bones in between, the numbers no longer fit and a cloak hangs on a bowstring.
## This hangs every trimming on the bones it was sculpted for, by their names, takes off what circles round the creature ("orbit"), and writes the names into the trimming (Body.bones), so that nan/ra_soat.gd can see when they differ again.
## godot --headless --path . -s nan/gan_bo.gd -- FROM names      FROM: a folder with KIND.res and KIND-NN.res of the time when they fitted together, "-" when they fit as they are
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for n in a.slice(1): _kind(n, a[0])
	quit()

func _rest(b: Resource) -> Dictionary:
	var g: Array[Vector3] = []; var o := {}
	for i in b.bones.size(): g.append((g[b.parents[i]] if b.parents[i] >= 0 else Vector3.ZERO) + b.offsets[i]); o[b.bones[i]] = g[i]
	return o

func _kind(n: String, from: String) -> void:
	var now: Resource = load("res://nhan-vat/%s.res" % n); var was: Resource = now if from == "-" else load("%s/%s.res" % [from, n]); var A := _rest(was); var B := _rest(now); var to := PackedInt32Array(); var orbit := -1
	for q in was.bones: to.append(now.bones.find(q))
	orbit = now.bones.find("orbit")
	for c in 11:
		if OS.get_environment("CHI") and not str(c) in OS.get_environment("CHI").split(","): continue      # CHI=6,10: only these clans
		var path := "res://nhan-vat/%s-%02d.res" % [n, c]; var k: Resource = load(path); var src: Mesh = k.mesh if from == "-" else load("%s/%s-%02d.res" % [from, n, c]).mesh; var out := ArrayMesh.new(); var gone := 0; var far_off := 0; var lost := {}; var far := 0.0; var far_ := ""
		var raw: Array = src.get("_surfaces")
		for s in src.get_surface_count():
			var piece := PackedInt32Array(); var r: Array = src.surface_get_arrays(s); var v: PackedVector3Array = r[Mesh.ARRAY_VERTEX]; var N := v.size(); var bo: PackedInt32Array = PackedInt32Array(r[Mesh.ARRAY_BONES]); var we: PackedFloat32Array = r[Mesh.ARRAY_WEIGHTS]; var m := bo.size() / N; var keep := PackedInt32Array(); keep.resize(N); keep.fill(1)
			for i in N:
				for j in m:
					var x := i * m + j
					if we[x] <= 0.0: bo[x] = 0; continue
					var q: String = was.bones[bo[x]]; var t := to[bo[x]]
					if t < 0: lost[q] = true; t = 0
					elif A[q].distance_to(B[q]) > far: far = A[q].distance_to(B[q]); far_ = q
					bo[x] = t
					if t == orbit and we[x] > 0.5: keep[i] = 0
			if c == 9: piece = _bolts(r, keep)
			r[Mesh.ARRAY_BONES] = bo; _fit(n, c, r, keep, now)
			var ix := PackedInt32Array(); var num := PackedInt32Array(); num.resize(N); num.fill(-1); var used := PackedInt32Array(); var all: Array = [r[Mesh.ARRAY_INDEX]]; var lods := {}; var L: Array = raw[s].get("lods", []); var wide := N > 65536
			for l in range(0, L.size(), 2):
				var by: PackedByteArray = L[l + 1]; var q := PackedInt32Array()
				if wide: q = by.to_int32_array()
				else:
					q.resize(by.size() / 2)
					for i in q.size(): q[i] = by.decode_u16(i * 2)
				all.append(q)
			for l in all.size():
				var q := PackedInt32Array(); var g: PackedInt32Array = all[l]
				for i in range(0, g.size(), 3):
					if keep[g[i]] + keep[g[i + 1]] + keep[g[i + 2]] < 3: gone += int(l == 0); continue
					if l > 0 and piece and (piece[g[i]] != piece[g[i + 1]] or piece[g[i]] != piece[g[i + 2]]): far_off += 1; continue      # seen from afar the two horns were joined by what is left of a stroke
					for j in 3:
						var p := g[i + j]
						if num[p] < 0: num[p] = used.size(); used.append(p)
						q.append(num[p])
				if l == 0: ix = q
				elif q.size() > 0: lods[float(L[(l - 1) * 2])] = q
			var o: Array = []; o.resize(Mesh.ARRAY_MAX); r[Mesh.ARRAY_BONES] = bo
			for t in Mesh.ARRAY_MAX:
				if r[t] == null or t == Mesh.ARRAY_INDEX: continue
				var w: int = r[t].size() / N; var z: Variant = r[t].slice(0, 0)
				if t == Mesh.ARRAY_CUSTOM0 and r[t] is PackedByteArray: for p in used: z.append_array(r[t].slice(p * w, (p + 1) * w))
				else: for p in used: for j in w: z.append(r[t][p * w + j])
				o[t] = z
			o[Mesh.ARRAY_INDEX] = ix; out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o, [], lods, src.surface_get_format(s) & ~((1 << Mesh.ARRAY_FORMAT_CUSTOM_BASE) - 1) | (src.surface_get_format(s) & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS))
		k.mesh = out; k.bones = now.bones; var e := ResourceSaver.save(k, path, ResourceSaver.FLAG_COMPRESS)
		print("gan %s-%02d %s points %d -> %d, rings: %d triangles off, bones moved at most %.3f %s%s" % [n, c, error_string(e), src.surface_get_array_len(0), out.surface_get_array_len(0), gone, far, far_, (" LOST %s" % [lost.keys()] if lost else "") + (" coarse: %d off" % far_off if far_off else "")])

## The strokes of lightning that leap round the clan of thunder: long thin pieces of light. The veins on its skin, its crystals and prongs stay.
func _bolts(r: Array, keep: PackedInt32Array) -> PackedInt32Array:
	var v: PackedVector3Array = r[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = r[Mesh.ARRAY_INDEX]; var uv: PackedVector2Array = r[Mesh.ARRAY_TEX_UV2]; var up := PackedInt32Array(); up.resize(v.size()); var first := {}
	for i in v.size(): up[i] = i
	var top := func(x: int) -> int:
		while up[x] != x: up[x] = up[up[x]]; x = up[x]
		return x
	for i in v.size():      # points that lie on one another belong together (seams)
		var q := [v[i], int(round(uv[i].x)) & 31]      # only what is of the same stuff: a stroke begins in the very tip of the prong
		if first.has(q): up[top.call(i)] = top.call(first[q])
		else: first[q] = i
	for i in range(0, ix.size(), 3): up[top.call(ix[i])] = top.call(ix[i + 1]); up[top.call(ix[i + 1])] = top.call(ix[i + 2])
	var box := {}; var area := {}; var light := {}
	for i in v.size():
		var t: int = top.call(i); box[t] = box[t].expand(v[i]) if box.has(t) else AABB(v[i], Vector3.ZERO); light[t] = light.get(t, true) and (int(round(uv[i].x)) & 31) == 9
	for i in range(0, ix.size(), 3): var t: int = top.call(ix[i]); area[t] = area.get(t, 0.0) + (v[ix[i + 1]] - v[ix[i]]).cross(v[ix[i + 2]] - v[ix[i]]).length() / 2
	for i in v.size():
		var t: int = top.call(i)
		if light[t] and area.get(t, 0.0) / maxf(box[t].size.length_squared(), 1e-9) < 0.85: keep[i] = 0
	var of := PackedInt32Array(); of.resize(v.size()); for i in v.size(): of[i] = top.call(i)
	return of

## What a body cannot wear comes off, and a cloak on four or eight legs lies on the back instead of standing out behind it like a board.
const LIES := ["coc_dam", "nhen_dem"]      # the wolves wear theirs well: long fur carries it
func _fit(n: String, c: int, r: Array, keep: PackedInt32Array, body: Resource) -> void:
	var v: PackedVector3Array = r[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = r[Mesh.ARRAY_INDEX]; var uv: PackedVector2Array = r[Mesh.ARRAY_TEX_UV2]; var bo: PackedInt32Array = r[Mesh.ARRAY_BONES]; var we: PackedFloat32Array = r[Mesh.ARRAY_WEIGHTS]; var N := v.size(); var m := bo.size() / N; var up := PackedInt32Array(range(N)); var first := {}
	var top := func(x: int) -> int:
		while up[x] != x: x = up[x]
		return x
	for i in N:
		if first.has(v[i]): var a: int = top.call(i); up[a] = top.call(first[v[i]])
		else: first[v[i]] = i
	for i in range(0, ix.size(), 3):
		for j in 2: var a: int = top.call(ix[i + j]); var b: int = top.call(ix[i + j + 1]); up[a] = b; up[ix[i + j]] = b
	var of := {}; for i in N: var t: int = top.call(i); (of.get_or_add(t, []) as Array).append(i)
	var main := func(i: int) -> String:
		var best := 0; for j in m: if we[i * m + j] > we[i * m + best]: best = j
		return body.bones[bo[i * m + best]]
	var cloth := []; var tufts := []; var off := 0
	for t in of:
		var l: Array = of[t]; var box := AABB(v[l[0]], Vector3.ZERO); var on := {}; for i in l: box = box.expand(v[i]); on[main.call(i)] = true
		var stuff := int(round(uv[l[0]].x)) & 31; var mid := box.get_center(); var flows: bool = on.keys().any(func(q): return String(q).begins_with("flow")); var bad := false
		if n == "dom_lua": bad = on.keys().all(func(q): return q in ["armL", "armR"])      # its hand flies beside it: there is no arm for a band
		if n in ["coc_dam", "ta_coc_dam"] and c in [5, 10] and on.has("chest") and stuff in [2, 8]: bad = maxf(box.size.x, box.size.y) > 0.45 or c == 5 and stuff == 2 and maxf(box.size.x, maxf(box.size.y, box.size.z)) < 0.06 or c == 10 and mid.y < 0.30      # a neck as wide as the whole toad: the ring hung round its belly and in the ground
		if n == "ta_coc_dam" and c in [6, 10] and (flows or stuff == 5 and on.has("chest")): bad = true      # it carries a temple there
		if bad:
			off += 1; for i in l: keep[i] = 0
		elif n in LIES and c in [6, 10]:
			if flows and stuff != 5: cloth.append(l)
			elif stuff == 5: tufts.append([l, mid])
	if off: print("   ", n, " ", c, ": ", off, " pieces taken off")
	if cloth.is_empty(): return
	const CELL := 0.02; var h := {}; var fur := []; var pts: Array[Vector3] = []; var wts := []
	for s in body.mesh.get_surface_count():
		var q: Array = body.mesh.surface_get_arrays(s); var bv: PackedVector3Array = q[Mesh.ARRAY_VERTEX]; var bi: PackedInt32Array = q[Mesh.ARRAY_INDEX]; var bb: PackedInt32Array = PackedInt32Array(q[Mesh.ARRAY_BONES]); var bw: PackedFloat32Array = q[Mesh.ARRAY_WEIGHTS]; var bu: PackedVector2Array = q[Mesh.ARRAY_TEX_UV2]; var bm := bb.size() / bv.size(); var trunk := PackedByteArray(); trunk.resize(bv.size())
		for i in bv.size():
			var w := {}; var sum := 0.0
			for j in bm: var nm: String = body.bones[bb[i * bm + j]]; if bw[i * bm + j] > 0 and _trunk(nm): w[bb[i * bm + j]] = bw[i * bm + j]; sum += bw[i * bm + j]
			if sum > 0.5: trunk[i] = 1; if i % 3 == 0 and (int(round(bu[i].x)) & 31) != 5: pts.append(bv[i]); wts.append(w)
		for i in range(0, bi.size(), 3):
			var a := bv[bi[i]]; var b := bv[bi[i + 1]]; var d := bv[bi[i + 2]]; if trunk[bi[i]] + trunk[bi[i + 1]] + trunk[bi[i + 2]] < 3: continue
			var hair := (int(round(bu[bi[i]].x)) & 31) == 5; var k := clampi(ceili(maxf(a.distance_to(b), maxf(b.distance_to(d), d.distance_to(a))) / CELL) + 1, 1, 12)
			for x in k + 1: for y in k + 1 - x:
				var p := a + (b - a) * x / k + (d - a) * y / k; var z := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
				if hair: fur.append([z, p.y])
				else: h[z] = maxf(h.get(z, -9.0), p.y)
	var over := []; for q in fur: if h.has(q[0]): over.append(q[1] - h[q[0]])
	over.sort(); var lift := 0.022 + (clampf(over[int(over.size() * 0.7)], 0.0, 0.055) if over else 0.0)
	var high := func(p: Vector3) -> float:      # the back under this spot, smoothed; past its edge it hangs down
		var sum := 0.0; var g := 0.0; var z := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
		for ring in [3, 7, 12, 20]:
			for x in range(-ring, ring + 1): for y in range(-ring, ring + 1): var q := z + Vector2i(x, y); if h.has(q): var e := exp(-(x * x + y * y) / (ring * ring * 0.35)); sum += h[q] * e; g += e
			if g > 0.8: return sum / g + lift - (0.0 if ring == 3 else (ring - 3) * CELL * 0.8)
		return p.y if g <= 0 else sum / g + lift - 0.3
	var no: PackedVector3Array = r[Mesh.ARRAY_NORMAL]; var moved := {}; var old := v.duplicate(); var far := 0.0; var known := {}
	for l in cloth:
		for i in l:
			var p := old[i]; var y: float = high.call(p); var up_ := no[i].y >= 0; var dx: float = high.call(p + Vector3(CELL, 0, 0)) - high.call(p - Vector3(CELL, 0, 0)); var dz: float = high.call(p + Vector3(0, 0, CELL)) - high.call(p - Vector3(0, 0, CELL)); var t := Vector3(-dx, 2 * CELL, -dz).normalized()
			v[i] = Vector3(p.x, y, p.z) + t * (0.0035 if up_ else -0.0035); no[i] = t if up_ else -t; far = maxf(far, absf(y - p.y)); moved[i] = [y - p.y, _near(v[i], pts, wts)]; _weigh(i, m, bo, we, moved[i][1])
	for q in tufts:
		var best := -1; var d := INF
		for i in moved: var e: float = old[i].distance_squared_to(q[1]); if e < d: d = e; best = i
		for i in q[0]: v[i].y += moved[best][0]; _weigh(i, m, bo, we, moved[best][1])
	r[Mesh.ARRAY_VERTEX] = v; r[Mesh.ARRAY_NORMAL] = no; r[Mesh.ARRAY_BONES] = bo; r[Mesh.ARRAY_WEIGHTS] = we; print("    ", n, " ", c, ": the cloak lies on the back, moved at most %.2f, lift %.3f" % [far, lift])

func _trunk(q: String) -> bool: q = q.trim_suffix("_nua"); return q.begins_with("spine") or q in ["bung_thit", "hips", "chest", "belly", "abdomen", "body", "root", "waist", "abd", "back"]
func _near(p: Vector3, pts: Array[Vector3], wts: Array) -> Dictionary:
	var out := {}; var sum := 0.0; var l := 0.05
	while sum <= 0.0 and l < 2.0:
		for i in pts.size():
			var d := pts[i].distance_squared_to(p); if d > l * l * 4: continue
			var e := exp(-d / (l * l)); for b in wts[i]: out[b] = out.get(b, 0.0) + wts[i][b] * e; sum += wts[i][b] * e
		l *= 2.0
	var ks := out.keys(); ks.sort_custom(func(a, b): return out[a] > out[b]); var top := {}; var s := 0.0
	for b in ks.slice(0, 4): s += out[b]
	for b in ks.slice(0, 4): top[b] = out[b] / s
	return top
func _weigh(i: int, m: int, bo: PackedInt32Array, we: PackedFloat32Array, w: Dictionary) -> void:
	var ks := w.keys(); for j in m: bo[i * m + j] = ks[j] if j < ks.size() else 0; we[i * m + j] = w[ks[j]] if j < ks.size() else 0.0
