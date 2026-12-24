extends SceneTree
## where what they hold comes down in "work": every point of the mesh that hangs on itemR/itemL
func _init() -> void: _go()
func _go() -> void:
	await process_frame
	for id in "tho_ren npc_01 npc_02 npc_03 npc_04 npc_05 npc_06 npc_07 npc_08 npc_09 npc_10 lunet linh_ma hien_gia lai_buon nesta bram odo maud gunnar anselm pip edric chu_giap chu_vu_khi chu_duoc chu_tap_hoa chu_tro".split(" "):
		if not ResourceLoader.exists("res://nhan-vat/%s.res" % id): print(id, " no body"); continue
		var a = load("res://scripts/actor.gd").make(id, 0); root.add_child(a); await process_frame
		if not a.player.has_animation("work"): print(id, " no work"); a.queue_free(); continue
		var an: Animation = a.player.get_animation("work"); a.tree.active = false; a.set_process(false); a.player.play("work"); var line := ""
		for bn in ["itemR", "itemL", "handR", "handL"]:
			var b: int = a.skel.find_bone(bn); if b < 0: continue
			var sum := AABB(); var pts := PackedVector3Array(); var inv: Transform3D = a.skel.get_bone_global_rest(b).affine_inverse()
			for su in a.body.mesh.get_surface_count():
				var ar: Array = a.body.mesh.surface_get_arrays(su); var V: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; var B = ar[Mesh.ARRAY_BONES]; var W = ar[Mesh.ARRAY_WEIGHTS]; if B == null or V.is_empty(): continue
				var k: int = B.size() / V.size(); for i in range(0, V.size(), 3): for j in k: if W[i * k + j] > 0.6 and a.skel.find_bone(a.skel.get_bone_name(B[i * k + j])) == b: pts.append(inv * V[i])
			if pts.is_empty(): continue
			var lo := 9.0; var at := Vector3.ZERO; var hi := -9.0; var when := 0.0
			for i in 40:
				a.player.seek(an.length * i / 40.0, true); await process_frame; var T: Transform3D = a.skel.get_bone_global_pose(b); var m := 9.0; var mp := Vector3.ZERO
				for p in pts: var q: Vector3 = T * p; if q.y < m: m = q.y; mp = q
				if m < lo: lo = m; at = mp; when = an.length * i / 40.0
				hi = maxf(hi, m)
			line += "  %s low (%.2f %.2f %.2f) at %.2fs, highest %.2f" % [bn, at.x, at.y, at.z, when, hi]
		print("AT ", id, " %.2fs" % an.length, line); a.queue_free()
	quit()
