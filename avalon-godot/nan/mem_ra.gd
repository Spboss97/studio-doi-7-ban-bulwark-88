extends SceneTree
## Bodies made limber, first and last step. Between them runs mem.py. All in one go: python3 nan/mem.py NAMES
##   -- ra DIR NAMES     bones and moves of packed bodies, sixty pictures a second, to DIR/NAME.mem
##   -- vao DIR NAMES    puts DIR/NAME.moi back: new moves, new bones, and the skin shared out anew (also in the light mesh and the clans' trimmings)
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var bad := 0
	for n in a.slice(2): bad += (_out(a[1], n) if a[0] == "ra" else _back(a[1], n))
	quit(bad)

func _out(dir: String, n: String) -> int:
	var b: Resource = load("res://nhan-vat/%s.res" % n); var h := {bones = Array(b.bones), parents = Array(b.parents), offs = [], springs = b.springs, shields = b.shields, meta = b.meta, clips = {}}; var data := StreamPeerBuffer.new(); var B: int = b.bones.size(); var at := {}
	for i in B: h.offs.append([b.offsets[i].x, b.offsets[i].y, b.offsets[i].z]); at["Bones:" + b.bones[i]] = i
	for c: String in b.moves.get_animation_list():
		var an: Animation = b.moves.get_animation(c); var K := maxi(roundi(an.length * 60), 2) + 1; var q := PackedFloat32Array(); q.resize(K * B * 7); var marks := {}
		for m in an.get_marker_names(): marks[m] = an.get_marker_time(m)
		for k in K: for i in B: var o := (k * B + i) * 7; q[o + 3] = 1.0; q[o + 4] = b.offsets[i].x; q[o + 5] = b.offsets[i].y; q[o + 6] = b.offsets[i].z
		for t in an.get_track_count():
			var i: int = at[String(an.track_get_path(t))]; var pos := an.track_get_type(t) == Animation.TYPE_POSITION_3D
			if not pos and an.track_get_type(t) != Animation.TYPE_ROTATION_3D: print("KHAC LOAI ", n, " ", c); return 1
			for k in K:
				var x := an.length * k / (K - 1); var o := (k * B + i) * 7
				if pos: var v := an.position_track_interpolate(t, x); q[o + 4] = v.x; q[o + 5] = v.y; q[o + 6] = v.z
				else: var r := an.rotation_track_interpolate(t, x); q[o] = r.x; q[o + 1] = r.y; q[o + 2] = r.z; q[o + 3] = r.w
		h.clips[c] = {secs = an.length, loop = an.loop_mode != 0, K = K, at = data.get_position(), marks = marks}; data.put_data(q.to_byte_array())
	var f := FileAccess.open(dir + "/" + n + ".mem", FileAccess.WRITE); var j := JSON.stringify(h).to_utf8_buffer(); f.store_32(j.size()); f.store_buffer(j); f.store_buffer(data.data_array); return 0

func _back(dir: String, n: String) -> int:
	var f := FileAccess.get_file_as_bytes(dir + "/" + n + ".moi"); var l := f.decode_u32(0); var h: Dictionary = JSON.parse_string(f.slice(4, 4 + l).get_string_from_utf8()); var o := 4 + l; var path := "res://nhan-vat/%s.res" % n
	var b: Resource = load(path); var had: int = b.bones.size(); var many: int = b.moves.get_animation_list().size(); var num := func(r) -> PackedFloat32Array: return f.slice(o + int(r[0]), o + int(r[0]) + int(r[1])).to_float32_array()
	var names: PackedStringArray = b.bones.duplicate(); var par: PackedInt32Array = b.parents.duplicate(); var off: PackedVector3Array = b.offsets.duplicate()
	for q in h.more: names.append(q.name); par.append(int(q.parent)); off.append(Vector3(q.off[0], q.off[1], q.off[2]))
	var lib := AnimationLibrary.new()
	for c: String in h.clips:
		var q: Dictionary = h.clips[c]; var an := Animation.new(); an.length = q.secs; an.loop_mode = Animation.LOOP_LINEAR if q.loop else Animation.LOOP_NONE
		for t in q.tracks:
			var pos := int(t[1]) == 1; var i := an.add_track(Animation.TYPE_POSITION_3D if pos else Animation.TYPE_ROTATION_3D); an.track_set_path(i, NodePath("Bones:" + names[int(t[0])])); an.track_set_interpolation_type(i, Animation.INTERPOLATION_LINEAR); var ts: PackedFloat32Array = num.call(t[2]); var vs: PackedFloat32Array = num.call(t[3])
			for k in ts.size():
				if pos: an.position_track_insert_key(i, ts[k], Vector3(vs[k * 3], vs[k * 3 + 1], vs[k * 3 + 2]))
				else: an.rotation_track_insert_key(i, ts[k], Quaternion(vs[k * 4], vs[k * 4 + 1], vs[k * 4 + 2], vs[k * 4 + 3]).normalized())
		for m in q.marks: an.add_marker(m, q.marks[m])
		lib.add_animation(c, an)
	if lib.get_animation_list().size() != many: print("MAT DONG TAC ", n); return 1
	b.moves = lib; b.bones = names; b.parents = par; b.offsets = off; b.springs = h.springs; b.meta = b.meta.merged({mem = h.meta.mem}, true)
	if h.has("skin"):      # nan/lanh.py: points where the skin was pulled apart, shared out anew
		var S: Array = b.mesh.get("_surfaces"); var d: Dictionary = S[0].duplicate(true); var sk: PackedByteArray = d.skin_data; var ids: PackedFloat32Array = num.call(h.skin[0]); var bw: PackedFloat32Array = num.call(h.skin[1])
		if sk.size() != int(d.vertex_count) * 16: print("LA: skin ", n); return 1
		for p in ids.size():
			var at_ := int(ids[p]) * 16
			for i in 4: sk.encode_u16(at_ + i * 2, int(bw[p * 8 + i])); sk.encode_u16(at_ + 8 + i * 2, int(bw[p * 8 + 4 + i]))
		d.skin_data = sk; var all := S.duplicate(); all[0] = d; var m2 := ArrayMesh.new(); m2.set("_surfaces", all); m2.custom_aabb = b.mesh.custom_aabb; b.mesh = m2
	if h.more:
		b.mesh = _skin(b.mesh, h.more, had)
		var lp := "res://nhan-vat/xa/%s.res" % n
		if ResourceLoader.exists(lp): var m: ArrayMesh = load(lp); var of: Variant = m.get_meta("of", 0); var w := _skin(m, h.more, had); w.set_meta("of", of); ResourceSaver.save(w, lp, ResourceSaver.FLAG_COMPRESS)
		for i in 11:
			var cp := "res://nhan-vat/%s-%02d.res" % [n, i]
			if ResourceLoader.exists(cp): var k: Resource = load(cp); if k.mesh: k.mesh = _skin(k.mesh, h.more, had); ResourceSaver.save(k, cp, ResourceSaver.FLAG_COMPRESS)
	var e := ResourceSaver.save(b, path, ResourceSaver.FLAG_COMPRESS); print("mem ", n, " ", error_string(e), " bones ", had, " -> ", names.size(), " moves ", many); return e

## Shares the skin out anew and leaves all else in the mesh as it is, its levels of detail too.
## half: the points two bones pull at alike go to the bone that turns half way. flesh: what hangs under a line goes to a bone that swings.
func _skin(m: ArrayMesh, more: Array, had: int) -> ArrayMesh:
	var S: Array = m.get("_surfaces"); var out: Array = []
	for s in S.size():
		var d: Dictionary = S[s].duplicate(true); var sk: PackedByteArray = d.skin_data; var N := int(d.vertex_count); var v: PackedVector3Array = m.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]
		if sk.size() != N * 16: print("LA: skin ", sk.size(), " cho ", N); return m
		for p in N:
			var o := p * 16; var w := {}
			for i in 4: var x := sk.decode_u16(o + 8 + i * 2); if x > 0: var id := sk.decode_u16(o + i * 2); w[id] = float(w.get(id, 0.0)) + x / 65535.0
			var changed := false
			for i in more.size():
				var q: Dictionary = more[i]
				if q.kind == "half":
					var a: float = w.get(int(q.parent), 0.0); var c: float = w.get(int(q.of), 0.0); var x := minf(a, c)
					if x > 0.02: w[int(q.parent)] = a - x; w[int(q.of)] = c - x; w[had + i] = 2.0 * x; changed = true
				else:
					var x := 0.0; var u := v[p]; var k := smoothstep(float(q.y0), float(q.y1), u.y) * smoothstep(float(q.z0), float(q.z0) + float(q.soft), u.z) * (1.0 - smoothstep(float(q.z1) - float(q.soft), float(q.z1), u.z)) * float(q.k)
					if k > 0.02:
						for id in q.from: if w.has(int(id)): x += w[int(id)] * k; w[int(id)] *= 1.0 - k
						if x > 0.02: w[had + i] = x; changed = true
			if not changed: continue
			var ids := w.keys(); ids.sort_custom(func(a, c): return w[a] > w[c]); ids = ids.slice(0, 4); var sum := 0.0
			for id in ids: sum += w[id]
			var left := 65535
			for i in 4:
				var x := 0; var id := 0
				if i < ids.size(): id = ids[i]; x = mini(roundi(w[id] / sum * 65535.0), left); left -= x
				sk.encode_u16(o + i * 2, id); sk.encode_u16(o + 8 + i * 2, x)
			sk.encode_u16(o + 8, sk.decode_u16(o + 8) + left)
		d.skin_data = sk; var box: Array = d.get("bone_aabbs", [])
		if box.size() > 0:
			while box.size() < had: box.append(AABB(Vector3.ZERO, Vector3(-1, -1, -1)))
			for q in more: var i := int(q.of) if q.kind == "half" else int(q.parent); box.append((box[i] as AABB).merge(box[int(q.parent)]) if (box[i] as AABB).size.x >= 0 else box[int(q.parent)])
			d.bone_aabbs = box
		out.append(d)
	var r := ArrayMesh.new(); r.set("_surfaces", out); r.custom_aabb = m.custom_aabb; return r
