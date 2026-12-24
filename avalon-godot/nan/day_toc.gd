extends SceneTree
## Gives a packed body new places for its points (DIR/NAME.v, written by nan/day_toc.py), all else as it was. -- DIR NAME ...
func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for n in a.slice(1):
		var b: Resource = load("res://nhan-vat/%s.res" % n); var m: ArrayMesh = b.mesh; var g := m.surface_get_arrays(0); var v := FileAccess.get_file_as_bytes("%s/%s.v" % [a[0], n]).to_vector3_array()
		if v.size() != (g[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(): print("toc ", n, " WRONG SIZE"); continue
		g[Mesh.ARRAY_VERTEX] = v; g[Mesh.ARRAY_TANGENT] = null
		var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, g, [], {}, null, "", m.surface_get_format(0) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)); im.generate_lods(60, 25, []); b.mesh = im.get_mesh()
		print("toc ", n, " ", ResourceSaver.save(b, "res://nhan-vat/%s.res" % n, ResourceSaver.FLAG_COMPRESS), " format ", m.surface_get_format(0) == b.mesh.surface_get_format(0))
	quit()
