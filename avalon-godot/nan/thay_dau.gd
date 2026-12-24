extends SceneTree
## Gives a finished body the head of a newly sculpted one, and keeps its clothes, hands and mended moves as they are.
## godot --headless --path . -s nan/thay_dau.gd -- DIR NAME ...      DIR/NAME.res: the newly packed body; nhan-vat/NAME.res is changed. Run co.gd and xa.gd afterwards.
const CH := [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS]
func _init() -> void:
	var a := OS.get_cmdline_user_args(); for n in a.slice(1): one(a[0], n)
	quit()

func under(b: Resource) -> Dictionary:      # the head and all that hangs on it (not the hair chains that hang on the chest)
	var o := {}; var h: int = b.bones.find("head"); o[h] = 1
	for i in b.bones.size(): if o.has(b.parents[i]): o[i] = 1
	return o

func rest(b: Resource, name: String) -> Vector3:
	var i: int = b.bones.find(name); var p := Vector3.ZERO
	while i >= 0: p += b.offsets[i]; i = b.parents[i]
	return p

func heads(b: Resource, g: Array) -> PackedByteArray:      # 1: this point belongs to the head
	var V: PackedVector3Array = g[Mesh.ARRAY_VERTEX]; var N := V.size(); var ix: PackedInt32Array = g[Mesh.ARRAY_INDEX]; var up := PackedInt32Array(); up.resize(N); for i in N: up[i] = i
	var at := {}      # points in one place are one
	for i in N:
		var k := Vector3i((V[i] * 20000.0).round())
		if at.has(k): up[i] = at[k]
		else: at[k] = i
	for t in range(0, ix.size(), 3):
		var r := [ix[t], ix[t + 1], ix[t + 2]]
		for j in 3:
			var x: int = r[j]
			while up[x] != x: up[x] = up[up[x]]; x = up[x]
			r[j] = x
		var m := mini(r[0], mini(r[1], r[2])); for j in 3: up[r[j]] = m
	var hd := under(b); var B: PackedInt32Array = g[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = g[Mesh.ARRAY_WEIGHTS]; var p := B.size() / N; var U: PackedVector2Array = g[Mesh.ARRAY_TEX_UV2]; var all := {}; var mine := {}; var skin := {}; var y := {}; var root := PackedInt32Array(); root.resize(N)
	for i in N:
		var x := i
		while up[x] != x: x = up[x]
		root[i] = x; var s := 0.0; for j in p: if hd.has(B[i * p + j]): s += W[i * p + j]
		all[x] = all.get(x, 0) + 1; mine[x] = mine.get(x, 0.0) + s; y[x] = y.get(x, 0.0) + V[i].y; skin[x] = skin.get(x, 0) + int(roundi(U[i].x) % 32 == 4)
	var neck := rest(b, "neck").y; var o := PackedByteArray(); o.resize(N)
	for i in N: var x := root[i]; o[i] = int(mine[x] > 0.55 * all[x] or (skin[x] > 0.5 * all[x] and y[x] / all[x] > neck - 0.01 and absf(V[i].x) < 0.12))
	return o

func one(dir: String, n: String) -> void:
	var a: Resource = load("res://nhan-vat/%s.res" % n); var b: Resource = load("%s/%s.res" % [dir, n]); if a.bones != b.bones: print("DAU ", n, " BONES DIFFER ", a.bones.size(), " ", b.bones.size()); return
	var ga: Array = a.mesh.surface_get_arrays(0); var gb: Array = b.mesh.surface_get_arrays(0); var out := []; out.resize(Mesh.ARRAY_MAX); var put := PackedInt32Array(); var took := []; var cut := []
	for w in 2:
		var g: Array = [ga, gb][w]; var h := heads([a, b][w], g); var N := h.size(); var to := PackedInt32Array(); to.resize(N); to.fill(-1); var ix: PackedInt32Array = g[Mesh.ARRAY_INDEX]; var base: int = 0 if out[Mesh.ARRAY_VERTEX] == null else out[Mesh.ARRAY_VERTEX].size(); var k := 0; var keep := PackedInt32Array()
		for t in range(0, ix.size(), 3):
			if h[ix[t]] != w: continue
			for j in 3:
				var q := ix[t + j]; if to[q] < 0: to[q] = base + k; k += 1; keep.append(q)
				put.append(to[q])
		took.append(k); cut.append(N - k)
		for c in CH:
			var s = g[c]; var z: int = s.size() / N; var d = s.duplicate(); d.resize(k * z)
			for i in k:
				for j in z: d[i * z + j] = s[keep[i] * z + j]
			if out[c] == null: out[c] = d
			else: out[c].append_array(d)
	out[Mesh.ARRAY_INDEX] = put; var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, out, [], {}, null, "", a.mesh.surface_get_format(0) & ((Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)); im.generate_lods(60, 25, []); a.mesh = im.get_mesh()
	var hd := under(a); var off: PackedVector3Array = a.offsets; var moved := 0
	for i in hd:
		if a.bones[i] != "head" and off[i].distance_to(b.offsets[i]) > 1e-5: off[i] = b.offsets[i]; moved += 1
	a.offsets = off; var tr := 0      # the moves of the face come from the new body
	for c in a.moves.get_animation_list():
		if not b.moves.has_animation(c): continue
		var x: Animation = a.moves.get_animation(c); var z: Animation = b.moves.get_animation(c)
		for i in range(x.get_track_count() - 1, -1, -1): var j: int = a.bones.find(str(x.track_get_path(i)).get_slice(":", 1)); if hd.has(j) and a.bones[j] != "head": x.remove_track(i)
		for i in z.get_track_count(): var j: int = a.bones.find(str(z.track_get_path(i)).get_slice(":", 1)); if hd.has(j) and a.bones[j] != "head": z.copy_track(i, x); tr += 1
	var me: Dictionary = a.meta; for k in ["face_map", "face_bump"]: if b.meta.has(k): me[k] = b.meta[k]
	a.meta = me; print("DAU ", n, " ", error_string(ResourceSaver.save(a, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS)), " kept ", took[0], " new ", took[1], " cut ", cut[0], " bones moved ", moved, " tracks ", tr, " tris ", put.size() / 3)
