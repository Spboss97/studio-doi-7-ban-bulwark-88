extends SceneTree
## The necks of the older bodies (nan/co.py): "ra DIR NAME ..." writes what is needed of a packed body, "vao DIR NAME ..." gives it the finer, shaped neck. All else stays as it was.
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var dir := a[1]
	for n in a.slice(2): (_out if a[0] == "ra" else _in).call(dir, n)
	quit()

func _out(dir: String, n: String) -> void:
	var b: Resource = load("res://nhan-vat/%s.res" % n); var g: Array = b.mesh.surface_get_arrays(0); var x := Actor.make(n); var sk: Skeleton3D = x.skel; var h := {"id": n, "points": (g[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(), "bones": {}}
	for i in sk.get_bone_count(): var o := sk.get_bone_global_rest(i).origin; h.bones[sk.get_bone_name(i)] = [o.x, o.y, o.z]
	var j := JSON.stringify(h).to_utf8_buffer(); var f := FileAccess.open("%s/%s.co" % [dir, n], FileAccess.WRITE); f.store_32(j.size()); f.store_buffer(j)
	for q in [g[Mesh.ARRAY_VERTEX].to_byte_array(), g[Mesh.ARRAY_NORMAL].to_byte_array(), g[Mesh.ARRAY_TEX_UV2].to_byte_array(), g[Mesh.ARRAY_INDEX].to_byte_array()]: f.store_buffer(q)
	f.close(); x.free(); print("RA ", n)

func _in(dir: String, n: String) -> void:      # NAME.cov: count of new points, of indices; three parents and their shares; all places; all normals; shade; indices
	var b: Resource = load("res://nhan-vat/%s.res" % n); var m: ArrayMesh = b.mesh; var g := m.surface_get_arrays(0); var f := FileAccess.open("%s/%s.cov" % [dir, n], FileAccess.READ); var N := (g[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var old := f.get_32(); var K := f.get_32(); var I := f.get_32(); if old != N: print("CO ", n, " WRONG SIZE"); return
	var pa := f.get_buffer(K * 12).to_int32_array(); var ba := f.get_buffer(K * 12).to_float32_array(); var T := N + K; var V := f.get_buffer(T * 12).to_vector3_array(); var R := f.get_buffer(T * 12).to_vector3_array(); var S := f.get_buffer(T * 4).to_float32_array(); var ix := f.get_buffer(I * 4).to_int32_array()
	for c in [Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
		if g[c] == null: continue
		var q = g[c]; var w: int = q.size() / N; var bytes: bool = q is PackedByteArray and w == 4
		if q is PackedByteArray and w == 8:      # four half floats
			var z: PackedByteArray = q; z.resize((N + K) * 8)
			for k in K: for i in 4: z.encode_half((N + k) * 8 + i * 2, z.decode_half(pa[3 * k] * 8 + i * 2) * ba[3 * k] + z.decode_half(pa[3 * k + 1] * 8 + i * 2) * ba[3 * k + 1] + z.decode_half(pa[3 * k + 2] * 8 + i * 2) * ba[3 * k + 2])
			g[c] = z; continue
		if q is PackedByteArray and not bytes: print("CO ", n, " channel ", c, " unknown ", w); return
		for k in K:
			for i in w: var x = q[pa[3 * k] * w + i] * ba[3 * k] + q[pa[3 * k + 1] * w + i] * ba[3 * k + 1] + q[pa[3 * k + 2] * w + i] * ba[3 * k + 2]; q.append(roundi(x) if bytes else x)
		if c == Mesh.ARRAY_COLOR: for i in T: if S[i] != 1.0: q[i] = Color(q[i].r * S[i], q[i].g * pow(S[i], 1.25), q[i].b * pow(S[i], 1.3), q[i].a)
		g[c] = q
	var B: PackedInt32Array = g[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = g[Mesh.ARRAY_WEIGHTS]; var p := B.size() / N
	for k in K:
		var d := {}
		for e in 3: for i in p: var o := pa[3 * k + e] * p + i; if W[o] * ba[3 * k + e] > 0: d[B[o]] = d.get(B[o], 0.0) + W[o] * ba[3 * k + e]
		var l := d.keys(); l.sort_custom(func(x, y): return d[x] > d[y]); l = l.slice(0, p); var s := 0.0; for x in l: s += d[x]
		for i in p: B.append(l[i] if i < l.size() else 0); W.append(d[l[i]] / s if i < l.size() else 0.0)
	g[Mesh.ARRAY_BONES] = B; g[Mesh.ARRAY_WEIGHTS] = W; g[Mesh.ARRAY_VERTEX] = V; g[Mesh.ARRAY_NORMAL] = R; g[Mesh.ARRAY_TANGENT] = null; g[Mesh.ARRAY_INDEX] = ix
	var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, g, [], {}, null, "", m.surface_get_format(0) & ((Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)); im.generate_lods(60, 25, []); b.mesh = im.get_mesh()
	print("CO ", n, " +", K, " points ", ResourceSaver.save(b, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS), " format ", m.surface_get_format(0) == b.mesh.surface_get_format(0))
