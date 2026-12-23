extends SceneTree
## Turns the numbers written by the sculptor (nan/ra/*.bin) into bodies (nhan-vat/*.res) and things (vat-pham/*.res) Godot can load at once.
## godot --headless --path . -s nan/pack.gd -- [names]

func _init() -> void:
	var src := "res://nan/ra/"; var want := OS.get_cmdline_user_args(); for d in ["nhan-vat", "vat-pham"]: DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + d))
	for f in DirAccess.get_files_at(src):
		if f.ends_with(".bin") and (want.is_empty() or f.get_basename() in want): one(src + f, "res://%s/%s.res" % ["vat-pham" if f.left(3) in ["vk-", "tb-", "vp-", "hq-"] else "nhan-vat", f.get_basename()])
	quit()

func one(file: String, to: String) -> void:
	var b := FileAccess.get_file_as_bytes(file); var n := b.decode_u32(0); var h: Dictionary = JSON.parse_string(b.slice(4, 4 + n).get_string_from_utf8()); var o := 4 + n
	var get_ := func(r) -> PackedByteArray: return b.slice(o + int(r[0]), o + int(r[0]) + int(r[1]))
	var out := Resource.new(); out.set_script(load("res://scripts/body.gd"))
	var names := PackedStringArray(); var par := PackedInt32Array(); var off := PackedVector3Array()
	for q in h.bones: names.append(q[0]); par.append(int(q[1])); off.append(Vector3(q[2][0], q[2][1], q[2][2]))
	out.bones = names; out.parents = par; out.offsets = off; out.springs = h.springs; out.shields = h.shields; out.meta = h.meta
	if h.has("mesh"):
		var m: Dictionary = h.mesh; var N := int(m.n); var a := []; a.resize(Mesh.ARRAY_MAX); var V3 := func(r) -> PackedVector3Array: return get_.call(r).to_vector3_array()
		var c: PackedFloat32Array = get_.call(m.c).to_float32_array(); var cc := PackedColorArray(); cc.resize(N)
		for i in N: cc[i] = Color(c[i * 4], c[i * 4 + 1], c[i * 4 + 2], c[i * 4 + 3])
		a[Mesh.ARRAY_VERTEX] = V3.call(m.v); a[Mesh.ARRAY_NORMAL] = V3.call(m.nn); a[Mesh.ARRAY_COLOR] = cc; a[Mesh.ARRAY_TEX_UV] = get_.call(m.uv).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = get_.call(m.uv2).to_vector2_array(); a[Mesh.ARRAY_CUSTOM0] = get_.call(m.rest); a[Mesh.ARRAY_INDEX] = get_.call(m.ix).to_int32_array()
		if m.has("b"): a[Mesh.ARRAY_BONES] = get_.call(m.b).to_int32_array(); a[Mesh.ARRAY_WEIGHTS] = get_.call(m.w).to_float32_array()
		var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); im.generate_lods(60, 25, []); out.mesh = im.get_mesh()
	var lib := AnimationLibrary.new()
	for nm in h.clips:
		var q: Dictionary = h.clips[nm]; var an := Animation.new(); an.length = q.secs; an.loop_mode = Animation.LOOP_LINEAR if q.loop else Animation.LOOP_NONE
		for t in q.tracks:
			var pos := int(t[1]) == 1; var i := an.add_track(Animation.TYPE_POSITION_3D if pos else Animation.TYPE_ROTATION_3D); an.track_set_path(i, NodePath("Bones:" + names[int(t[0])])); an.track_set_interpolation_type(i, Animation.INTERPOLATION_LINEAR); var ts: PackedFloat32Array = get_.call(t[2]).to_float32_array(); var vs: PackedFloat32Array = get_.call(t[3]).to_float32_array()
			for k in ts.size():
				if pos: an.position_track_insert_key(i, ts[k], Vector3(vs[k * 3], vs[k * 3 + 1], vs[k * 3 + 2]))
				else: an.rotation_track_insert_key(i, ts[k], Quaternion(vs[k * 4], vs[k * 4 + 1], vs[k * 4 + 2], vs[k * 4 + 3]).normalized())
		for mk in q.marks: an.add_marker(mk, q.marks[mk])
		lib.add_animation(nm, an)
	if lib.get_animation_list(): out.moves = lib
	var e := ResourceSaver.save(out, to, ResourceSaver.FLAG_COMPRESS); print("packed ", to.get_file(), " ", error_string(e), " ", FileAccess.get_file_as_bytes(to).size() / 1024, " KB")
