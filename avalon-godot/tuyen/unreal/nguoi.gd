extends SceneTree
## People of the game for Unreal: skin, bones and moves as raw numbers, read only. godot --headless --path GAME -s nguoi.gd -- OUT_DIR   (nguoi_glb.py makes .glb of them)
const WHO := {"mari": ["mari", ["idle", "talk"]], "nesta": ["nesta", ["idle", "work"]], "carys": ["carys", ["idle", "work"]], "smith": ["tho_ren", ["idle", "work"]], "grocer": ["chu_tap_hoa", ["idle", "work"]], "herbalist": ["chu_duoc", ["idle", "work"]], "armourer": ["chu_giap", ["idle", "talk"]], "peddler": ["lai_buon", ["idle", "talk"]], "bram": ["bram", ["idle", "talk"]], "wenna": ["npc_01", ["idle", "work"]], "woman": ["dan_0", ["idle", "talk", "walk"]], "farmer": ["dan_1", ["idle", "walk"]], "granny": ["dan_2", ["idle", "talk", "walk"]]}
const FPS := 24.0
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[-1]; DirAccess.make_dir_recursive_absolute(out); var all := {}
	for who in WHO:
		var id: String = WHO[who][0]; var b: Resource = load("res://nhan-vat/%s.res" % id); var a: Array = b.mesh.surface_get_arrays(0); var f := FileAccess.open(out + "/%s.raw" % who, FileAccess.WRITE); var n: int = a[Mesh.ARRAY_VERTEX].size(); var info := {"n": n, "at": {}}
		var put := func(k: String, bytes: PackedByteArray): info.at[k] = [f.get_position(), bytes.size()]; f.store_buffer(bytes)
		var uv2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
		put.call("v", a[Mesh.ARRAY_VERTEX].to_byte_array()); put.call("nn", a[Mesh.ARRAY_NORMAL].to_byte_array()); put.call("c", a[Mesh.ARRAY_COLOR].to_byte_array()); put.call("u2", uv2.to_byte_array()); put.call("u", a[Mesh.ARRAY_TEX_UV].to_byte_array()); put.call("i", a[Mesh.ARRAY_INDEX].to_byte_array())
		if b.meta.has("face_map"): var im: Image = load("res://nhan-vat/" + String(b.meta.face_map)).get_image(); im.decompress(); im.clear_mipmaps(); im.convert(Image.FORMAT_RGBA8); info["face"] = [im.get_width(), im.get_height()]; put.call("face", im.get_data())
		put.call("b", PackedInt32Array(a[Mesh.ARRAY_BONES]).to_byte_array()); put.call("w", PackedFloat32Array(a[Mesh.ARRAY_WEIGHTS]).to_byte_array()); info["per"] = a[Mesh.ARRAY_BONES].size() / n
		var pal := PackedColorArray(); pal.resize(16); pal.fill(Color.WHITE); var p: Dictionary = b.meta.get("pal", {}).duplicate(); p.merge(b.meta.get("looks", {}).get("pal", {}), true)
		if id.begins_with("dan_"): var w := ["d8cdb8", "b5a68c", "6a5040", "a0452f", "3f3833"]; var wear: Array = [[0, 0, 2, 3], [4, 1, 2, 3], [0, 4, 2, 3]][int(id.right(1))]; for k in 4: p[str(k + 1)] = w[wear[k]]
		for k in p: pal[int(k)] = Color(p[k])
		info["pal"] = Array(pal).map(func(c): return [c.r, c.g, c.b]); info["bones"] = Array(b.bones); info["parents"] = Array(b.parents); info["off"] = Array(b.offsets).map(func(o): return [o.x, o.y, o.z]); info["tall"] = b.meta.get("tall", 1.7); info["speed"] = b.meta.get("speed", {}); info["moves"] = {}; info["hands"] = {}
		var skel := Skeleton3D.new(); skel.name = "Bones"; root.add_child(skel)
		for i in b.bones.size(): skel.add_bone(b.bones[i]); skel.set_bone_parent(i, b.parents[i]); skel.set_bone_rest(i, Transform3D(Basis.IDENTITY, b.offsets[i]))
		for m in WHO[who][1]:
			if not b.moves.has_animation(m): continue
			var an: Animation = b.moves.get_animation(m); var steps := maxi(2, roundi(an.length * FPS)); var buf := PackedFloat32Array(); var tracks := []
			for t in an.get_track_count(): var bone: int = skel.find_bone(String(an.track_get_path(t).get_concatenated_subnames())); if bone >= 0: tracks.append([t, bone, an.track_get_type(t)])
			for s in steps + 1:
				skel.reset_bone_poses(); var at := an.length * s / steps
				for q in tracks:
					if q[2] == Animation.TYPE_ROTATION_3D: skel.set_bone_pose_rotation(q[1], an.rotation_track_interpolate(q[0], at))
					elif q[2] == Animation.TYPE_POSITION_3D: skel.set_bone_pose_position(q[1], an.position_track_interpolate(q[0], at))
				for i in b.bones.size(): var r := skel.get_bone_pose_rotation(i); var o := skel.get_bone_pose_position(i); buf.append_array([r.x, r.y, r.z, r.w, o.x, o.y, o.z])
			put.call("m_" + m, buf.to_byte_array()); info.moves[m] = [steps + 1, an.length]
		all[who] = info; f.close(); skel.free(); print(who, " ", n, " ", info.per, " ", info.moves, " ", info.speed)
	var j := FileAccess.open(out + "/nguoi.json", FileAccess.WRITE); j.store_string(JSON.stringify(all)); j.close(); quit()
