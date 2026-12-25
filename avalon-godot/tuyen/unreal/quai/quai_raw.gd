extends SceneTree
## A creature of the game whole (body, colours, stuffs, bones, weights, moves) as raw numbers, read only.  godot --headless --path GAME -s quai_raw.gd -- OUT_DIR soi:0 coc_dam:0
const FPS := 30.0
func _initialize() -> void: go()
func go() -> void:
	await process_frame; var args := OS.get_cmdline_user_args(); var out := args[0]; DirAccess.make_dir_recursive_absolute(out)
	for a in args.slice(1):
		var kind := a.get_slice(":", 0); var clan := int(a.get_slice(":", 1)); var c: Node3D = load("res://scripts/actor.gd").make(kind, clan); root.add_child(c); await process_frame
		var b: Resource = c.body; var V := PackedVector3Array(); var N := PackedVector3Array(); var B := PackedInt32Array(); var W := PackedFloat32Array(); var I := PackedInt32Array(); var U := PackedVector2Array(); var U2 := PackedVector2Array(); var C := PackedColorArray(); var E := PackedByteArray(); var meshes: Array[Mesh] = [b.mesh]; if c.kit: meshes.append(c.kit.mesh)
		for m in meshes:
			for s in m.get_surface_count():
				var r: Array = m.surface_get_arrays(s); var n: int = r[Mesh.ARRAY_VERTEX].size(); var k: int = r[Mesh.ARRAY_BONES].size() / n; for x in r[Mesh.ARRAY_INDEX]: I.append(x + V.size())
				V.append_array(r[Mesh.ARRAY_VERTEX]); N.append_array(r[Mesh.ARRAY_NORMAL]); U.append_array(r[Mesh.ARRAY_TEX_UV]); U2.append_array(r[Mesh.ARRAY_TEX_UV2]); C.append_array(r[Mesh.ARRAY_COLOR]); E.append_array(r[Mesh.ARRAY_CUSTOM0])
				for i in n:
					for j in 8: B.append(r[Mesh.ARRAY_BONES][i * k + j] if j < k else 0); W.append(r[Mesh.ARRAY_WEIGHTS][i * k + j] if j < k else 0.0)
		var f := FileAccess.open("%s/%s-%d.raw" % [out, kind, maxi(clan, 0)], FileAccess.WRITE); var box: AABB = b.mesh.get_aabb(); var mid := box.get_center(); var info := {"at": {}, "mid": [mid.x, mid.y, mid.z], "big": maxf(box.size.x, maxf(box.size.y, box.size.z)), "bones": Array(b.bones), "parents": Array(b.parents), "off": Array(b.offsets).map(func(o): return [o.x, o.y, o.z]), "speed": b.meta.get("speed", {}), "moves": {}}
		var put := func(k: String, bytes: PackedByteArray): info.at[k] = [f.get_position(), bytes.size()]; f.store_buffer(bytes)
		put.call("v", V.to_byte_array()); put.call("n", N.to_byte_array()); put.call("b", B.to_byte_array()); put.call("w", W.to_byte_array()); put.call("i", I.to_byte_array()); put.call("uv", U.to_byte_array()); put.call("uv2", U2.to_byte_array()); put.call("c", C.to_byte_array()); put.call("e", E); info["pal"] = []; var mt: ShaderMaterial = c.mat; for q: Color in Array(mt.get_shader_parameter("pal")).map(func(x): return Color(x.x, x.y, x.z) if x is Vector3 else x): info.pal.append([q.r, q.g, q.b])
		var skel := Skeleton3D.new(); root.add_child(skel)
		for i in b.bones.size(): skel.add_bone(b.bones[i]); skel.set_bone_parent(i, b.parents[i]); skel.set_bone_rest(i, Transform3D(Basis.IDENTITY, b.offsets[i]))
		for m: String in b.moves.get_animation_list():
			var an: Animation = b.moves.get_animation(m); var steps := maxi(2, roundi(an.length * FPS)); var buf := PackedFloat32Array(); var tracks := []
			for t in an.get_track_count(): var bone: int = skel.find_bone(String(an.track_get_path(t).get_concatenated_subnames())); if bone >= 0: tracks.append([t, bone, an.track_get_type(t)])
			for s in steps + 1:
				skel.reset_bone_poses(); var at := an.length * s / steps
				for q in tracks:
					if q[2] == Animation.TYPE_ROTATION_3D: skel.set_bone_pose_rotation(q[1], an.rotation_track_interpolate(q[0], at))
					elif q[2] == Animation.TYPE_POSITION_3D: skel.set_bone_pose_position(q[1], an.position_track_interpolate(q[0], at))
				for i in b.bones.size(): var r := skel.get_bone_pose_rotation(i); var o := skel.get_bone_pose_position(i); buf.append_array([r.x, r.y, r.z, r.w, o.x, o.y, o.z])
			put.call("m_" + m, buf.to_byte_array()); info.moves[m] = [steps + 1, an.length, an.loop_mode]
		f.close(); var j := FileAccess.open("%s/%s-%d-xuong.json" % [out, kind, maxi(clan, 0)], FileAccess.WRITE); j.store_string(JSON.stringify(info)); j.close(); print("raw ", a, " points ", V.size(), " bones ", b.bones.size(), " ", info.moves); skel.free(); c.free()
	quit()
