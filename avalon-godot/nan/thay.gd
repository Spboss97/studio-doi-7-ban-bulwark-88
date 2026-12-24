extends SceneTree
## New moves for a body that stays as it is: takes the clips of nan/ra/NAME.bin (sculpted roughly with THO=2.4) and puts them into nhan-vat/NAME.res. Mesh, colours and the light mesh are not touched.
## godot --headless --path . -s nan/thay.gd -- names      (FROM=dir: read the bodies from there)

func _init() -> void:
	var from := OS.get_environment("FROM") if OS.get_environment("FROM") else "res://nhan-vat"
	for n in OS.get_cmdline_user_args():
		var old: Body = load("%s/%s.res" % [from, n]); var b := FileAccess.get_file_as_bytes("res://nan/ra/%s.bin" % n); if old == null or b.is_empty(): print("FAIL ", n, " thiếu tệp"); continue
		var l := b.decode_u32(0); var h: Dictionary = JSON.parse_string(b.slice(4, 4 + l).get_string_from_utf8()); var o := 4 + l; var get_ := func(r) -> PackedByteArray: return b.slice(o + int(r[0]), o + int(r[0]) + int(r[1]))
		var same: bool = h.bones.size() == old.bones.size(); var off := 0.0
		for i in h.bones.size() if same else 0:
			var q: Array = h.bones[i]; same = same and q[0] == old.bones[i] and int(q[1]) == old.parents[i]; off = maxf(off, old.offsets[i].distance_to(Vector3(q[2][0], q[2][1], q[2][2])))
		if not same or off > .09: print("FAIL ", n, " bộ xương khác: ", old.bones.size(), " ", h.bones.size(), " lệch %.3f" % off); continue
		var lib := AnimationLibrary.new()
		for nm in h.clips:
			var q: Dictionary = h.clips[nm]; var an := Animation.new(); an.length = q.secs; an.loop_mode = Animation.LOOP_LINEAR if q.loop else Animation.LOOP_NONE
			for t in q.tracks:
				var pos := int(t[1]) == 1; var bi: Array = h.bones[int(t[0])]; var fix: Vector3 = old.offsets[int(t[0])] - Vector3(bi[2][0], bi[2][1], bi[2][2]); var i := an.add_track(Animation.TYPE_POSITION_3D if pos else Animation.TYPE_ROTATION_3D); an.track_set_path(i, NodePath("Bones:" + old.bones[int(t[0])])); an.track_set_interpolation_type(i, Animation.INTERPOLATION_LINEAR); var ts: PackedFloat32Array = get_.call(t[2]).to_float32_array(); var vs: PackedFloat32Array = get_.call(t[3]).to_float32_array()
				for k in ts.size():
					if pos: an.position_track_insert_key(i, ts[k], Vector3(vs[k * 3], vs[k * 3 + 1], vs[k * 3 + 2]) + fix)
					else: an.rotation_track_insert_key(i, ts[k], Quaternion(vs[k * 4], vs[k * 4 + 1], vs[k * 4 + 2], vs[k * 4 + 3]).normalized())
			for mk in q.marks: an.add_marker(mk, q.marks[mk])
			lib.add_animation(nm, an)
		for c in old.moves.get_animation_list() if OS.get_environment("CHI") else []:
			if not lib.has_animation(c): lib.add_animation(c, old.moves.get_animation(c))
		var lost := Array(old.moves.get_animation_list()).filter(func(c): return not lib.has_animation(c)); old.moves = lib
		for k in ["shield", "nam", "duo"]: if h.meta.has(k): old.meta[k] = h.meta[k]
		for k in h.meta.get("speed", {}): if not old.meta.get_or_add("speed", {}).has(k): old.meta.speed[k] = h.meta.speed[k]      # how fast the new gaits go
		var e := ResourceSaver.save(old, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS); print("thay ", n, " ", error_string(e), " ", h.clips.size(), " động tác, xương lệch %.4f" % off, " MẤT %s" % [lost] if lost else "")
	quit()
