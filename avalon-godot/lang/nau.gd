extends SceneTree
## Oakheart for Godot, second step: cooks what chuan_bi.py wrote into res://lang/vat/ (meshes that thin out by themselves with distance, the grain, the lie of the land).
## godot --headless --path GAME -s res://lang/nau.gd -- RAW_DIR [PART OF]   (several at once: 0 4, 1 4, 2 4, 3 4)
func _initialize() -> void:
	var src: String = OS.get_cmdline_user_args()[0]; var out := "res://lang/vat"; DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out)); var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "/oak.json")); var t0 := Time.get_ticks_msec()
	var a := OS.get_cmdline_user_args(); var part := int(a[1]) if a.size() > 2 else 0; var of := int(a[2]) if a.size() > 2 else 1
	for i in j.meshes.size(): if i % of == part: _cook(src, out, j.meshes[i])
	if part > 0: print("PART ", part, " ", (Time.get_ticks_msec() - t0) / 1000, " s"); quit(); return
	for f in ["dat.bin", "hat.bin"]: FileAccess.open(out + "/" + f, FileAccess.WRITE).store_buffer(FileAccess.get_file_as_bytes(src + "/" + f))
	j.meshes = j.meshes.map(func(m): return [m.name, m.variants.size()]); FileAccess.open(out + "/oak.json", FileAccess.WRITE).store_string(JSON.stringify(j))
	print("COOKED ", j.meshes.size(), " in ", (Time.get_ticks_msec() - t0) / 1000, " s"); quit()
func _cook(src: String, out: String, m: Dictionary) -> void:
	var f := FileAccess.open("%s/%s.raw" % [src, m.name], FileAccess.READ)
	for v in m.variants.size():
		var im := ImporterMesh.new(); var kinds := []
		for s in m.variants[v]:
			var get_ := func(k: int) -> PackedByteArray: f.seek(int(s.at[k][0])); return f.get_buffer(int(s.at[k][1]))
			var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = get_.call(0).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = get_.call(1).to_vector3_array(); a[Mesh.ARRAY_COLOR] = get_.call(2).to_color_array(); a[Mesh.ARRAY_TEX_UV] = get_.call(3).to_vector2_array(); a[Mesh.ARRAY_INDEX] = get_.call(4).to_int32_array(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, s.stuff); kinds.append(s.stuff)
		var tree: bool = m.variants.size() > 1
		if not tree and not m.name.begins_with("ground") and not m.name.begins_with("smoke") and m.name != "falling" or tree and v > 0: im.generate_lods(30, 60, [])
		var r := ArrayMesh.new()      # the lighter trees: their wood is one of the thin ones for good
		for s in im.get_surface_count():
			var a := im.get_surface_arrays(s); var l := {}; var n: int = a[Mesh.ARRAY_INDEX].size()
			if tree and v > 0 and not kinds[s] in ["leaf", "grass"]:
				for k in im.get_surface_lod_count(s): if im.get_surface_lod_indices(s, k).size() >= n * (0.18 if v == 1 else 0.05): a[Mesh.ARRAY_INDEX] = im.get_surface_lod_indices(s, k)
			elif not tree: for k in im.get_surface_lod_count(s): l[im.get_surface_lod_size(s, k)] = im.get_surface_lod_indices(s, k)
			r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], l); r.surface_set_name(r.get_surface_count() - 1, kinds[s])
		ResourceSaver.save(r, "%s/%s_%d.res" % [out, m.name, v], ResourceSaver.FLAG_COMPRESS)
