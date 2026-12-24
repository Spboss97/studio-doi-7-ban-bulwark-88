extends SceneTree
## A handle that a hand can close round: every bare shaft of vat-pham/vk-*.res thicker than 17 mm (its radius) is drawn in to 17 mm where fists take it; rings, heads and blades stay as they are, and so do swords and knives (their handles are right). Once per thing (meta "vua_tay").
## godot --headless --path . -s nan/vua_tay.gd [-- vk-name ...]
const R := 0.017; const STEP := 0.01
const REACH := {"thuong": [-0.62, 0.62], "gay": [-0.62, 0.62], "nang": [-0.42, 0.14], "cung": [-0.075, 0.075]}      # how far from the fist other hands may take it

func _init() -> void:
	var want := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at("res://vat-pham/"):
		if f.begins_with("vk-") and f.ends_with(".res") and (want.is_empty() or f.get_basename() in want): one("res://vat-pham/" + f)
	quit()

func one(path: String) -> void:
	var b: Resource = load(path); var k: String = b.meta.get("kind", "thuong"); if b.meta.has("vua_tay") or not REACH.has(k): return
	var a: Array = b.mesh.surface_get_arrays(0); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var n := int(2.4 / STEP); var bins := []; bins.resize(n)
	for i in n: bins[i] = []
	for i in range(0, I.size(), 3):      # how thick it is at each height: points spread over every triangle
		var p := V[I[i]]; var q := V[I[i + 1]]; var r := V[I[i + 2]]; var m := clampi(int((maxf(p.y, maxf(q.y, r.y)) - minf(p.y, minf(q.y, r.y))) / STEP) + 1, 1, 60)
		for u in m + 1:
			for w in m + 1 - u: var x := p + (q - p) * (float(u) / m) + (r - p) * (float(w) / m); var c := int((x.y + 1.2) / STEP); if c >= 0 and c < n: bins[c].append(Vector2(x.x, x.z).length())
	var F := PackedFloat32Array(); F.resize(n); F.fill(1.0); var reach: Array = REACH[k]; var most := 0.0
	for i in n:
		var y := (i + 0.5) * STEP - 1.2; if y < reach[0] or y > reach[1] or bins[i].size() < 8: continue
		bins[i].sort(); var r: float = bins[i][int(bins[i].size() * 0.85)]
		if r > R and r < (0.040 if k == "cung" else 0.032): F[i] = R / r; most = maxf(most, r)
	if most == 0.0: return
	for pass_ in 3:      # soft from one height to the next, and never thicker at a fist than it should be
		var G := F.duplicate()
		for i in range(1, n - 1): G[i] = (F[i - 1] + 2.0 * F[i] + F[i + 1]) / 4.0
		F = G
	for i in V.size():
		var c := clampf((V[i].y + 1.2) / STEP - 0.5, 0.0, n - 1.001); var j := int(c); var s := lerpf(F[j], F[j + 1], c - j); if s > 0.999: continue
		V[i] = Vector3(V[i].x * s, V[i].y, V[i].z * s)
	a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TANGENT] = null if a[Mesh.ARRAY_TANGENT] == null else a[Mesh.ARRAY_TANGENT]
	var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, b.mesh.surface_get_material(0), b.mesh.surface_get_name(0), Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); im.generate_lods(60, 25, []); b.mesh = im.get_mesh(); b.meta.vua_tay = 1
	var e := ResourceSaver.save(b, path, ResourceSaver.FLAG_COMPRESS); print("%s: %.0f mm -> 17 mm %s" % [path.get_file(), most * 1000, "" if e == OK else "HỎNG %d" % e])
