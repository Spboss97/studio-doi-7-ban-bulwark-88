extends SceneTree
## The frost monk's book hung a forearm away from him, on a chain that held on to nothing. This lays it against his robe, at the belt: the points of the book (bones sach1..3) and their bones go sideways by as much as is missing.
## Runs over the body and all its clans; a second run finds nothing left to do.   godot --headless --path . -s nan/dai_sach.gd
func _init() -> void:
	for kind in ["tu_si_suong", "ta_tu_si_suong"]: _one(kind)
	quit()

func _one(kind: String) -> void:
	var path := "res://nhan-vat/%s.res" % kind; var b: Resource = load(path); var mine := {}; var trunk := {}
	for i in b.bones.size(): if b.bones[i] in ["hips", "spine"] or String(b.bones[i]).begins_with("sk"): trunk[i] = true
	for i in b.bones.size(): if String(b.bones[i]).begins_with("sach"): mine[i] = true
	var a: Array = b.mesh.surface_get_arrays(0); var v: PackedVector3Array = a[0]; var bo := PackedInt32Array(a[10]); var we: PackedFloat32Array = a[11]; var n := bo.size() / v.size(); var book := AABB(); var got := false; var robe := 0.0
	for i in v.size(): if _of(i, n, bo, we, mine): book = book.expand(v[i]) if got else AABB(v[i], Vector3.ZERO); got = true
	if not got: print(kind, ": carries none"); return
	var low := book.position; var high := book.end
	for i in v.size(): if _of(i, n, bo, we, trunk) and v[i].y > low.y and v[i].y < high.y and v[i].z > low.z - 0.03 and v[i].z < high.z + 0.03: robe = minf(robe, v[i].x)
	var d := robe - 0.012 - high.x
	print("%s: book %s to %s, robe reaches %.3f, goes %.3f" % [kind, low.snapped(Vector3.ONE * 0.001), high.snapped(Vector3.ONE * 0.001), robe, d]); if absf(d) < 0.02: return
	_move(b, mine, d); var o: PackedVector3Array = b.offsets; o[b.bones.find("sach1")].x += d; b.offsets = o; print("  body ", error_string(ResourceSaver.save(b, path, ResourceSaver.FLAG_COMPRESS)))
	for c in 11: var p := "res://nhan-vat/%s-%02d.res" % [kind, c]; var k: Resource = load(p); var m := _move(k, mine, d); if m: print("  clan %d: %d points %s" % [c, m, error_string(ResourceSaver.save(k, p, ResourceSaver.FLAG_COMPRESS))])

func _of(i: int, n: int, bo: PackedInt32Array, we: PackedFloat32Array, mine: Dictionary) -> bool:
	var w := 0.0
	for k in n: if mine.has(bo[i * n + k]): w += we[i * n + k]
	return w > 0.5

func _move(k: Resource, mine: Dictionary, d: float) -> int:      # the points are changed where they lie, so that everything else about the mesh stays as it was made
	var raw: Array = k.mesh.get("_surfaces"); var moved := 0
	for s in raw.size():
		var a: Array = k.mesh.surface_get_arrays(s); var bo := PackedInt32Array(a[10]); var we: PackedFloat32Array = a[11]; var N: int = a[0].size(); var n := bo.size() / N; var by: PackedByteArray = raw[s].vertex_data; var tight: bool = raw[s].format & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES; var box: AABB = raw[s].aabb
		for i in N:
			if not _of(i, n, bo, we, mine): continue
			moved += 1
			if tight: by.encode_u16(i * 8, clampi(by.decode_u16(i * 8) + roundi(d / box.size.x * 65535.0), 0, 65535))
			else: by.encode_float(i * 12, by.decode_float(i * 12) + d)
		raw[s].vertex_data = by
	if moved: var out := ArrayMesh.new(); out.set("_surfaces", raw); k.mesh = out
	return moved
