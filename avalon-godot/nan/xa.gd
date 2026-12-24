extends SceneTree
## Makes the light bodies that are worn at the camp's distance: nhan-vat/xa/NAME.res. Same shape as nhan-vat/NAME.res, but it begins at the level of detail that is
## seen from there and carries no point that this level does not use, so the graphics card need not bend them all in every frame. Run it after pack.gd:
## godot --headless --path . -s nan/xa.gd -- [names]

const SEEN := {   # how far (metres) the light body may stray from the true one
	"beast": 0.042,
	"person": 0.0225,
	"cai": 0.03,      # his locks do not melt into one another: at 0.0225 half of all his triangles would stay
	"qua_sat": 0.065,
	"linh_khien": 0.055,
	"thanh_nien": 0.008,      # a young face without a beard: at 0.0225 his mouth melts
	"dan_0": 0.012,
	"npc_04": 0.012,
	"npc_05": 0.012,
	"npc_07": 0.012,
	"npc_10": 0.018,
	"trum_10": 0.034,
	"trum_01": 0.036,
	"trum_01_2": 0.038,
	"trum_04_2": 0.025,
	"trum_03": 0.036,
	"trum_03_2": 0.036,
	"trum_10_2": 0.034,
	"trum_02": 0.036,
	"trum_02_2": 0.040,
	"trum_05": 0.036,
	"trum_05_2": 0.036,
	"trum_07": 0.036,
	"trum_07_2": 0.036,
	"trum_gac": 0.034,
	"trum_gac_2": 0.032,
	"trum_08": 0.070,
	"trum_08_2": 0.072,
	"trum_09": 0.041,
	"trum_09_2": 0.050,
	"phu_04": 0.072,
	"phu_05": 0.040,
	"phu_06": 0.030,
	"phu_07": 0.012,
	"phu_08": 0.03,
	"ta_tu_si_suong": 0.05,
	"doi_do": 0.03,
	"dom_lua": 0.02,
	"trum_06": 0.070,
	"trum_06_2": 0.090,
}
const PLUMED := {   # bodies of thousands of loose feathers or locks, of which the engine can thin none: their own levels leap from too much to too little. These get so many triangles instead (_thin)
	"ta_qua_sat": 21000,
	"ta_doi_do": 22000,
}
const LEAST := 4500                                # triangles

func _init() -> void:
	var want := OS.get_cmdline_user_args(); DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://nhan-vat/xa")); var sum := [0, 0]
	for f in DirAccess.get_files_at("res://nhan-vat"):
		var n := f.get_basename()
		if not f.ends_with(".res") or (want.is_empty() and n.contains("-")) or (want and not n in want): continue   # the clans' trimmings are light already
		var b: Resource = load("res://nhan-vat/" + f)
		if b.mesh: one(n, b, b.mesh, SEEN.get(n, 0.06 if n.begins_with("ta_") else 0.045 if n.begins_with("phu_") else SEEN["beast" if n in Beast.KIN else "person"]), sum)
	print("points in all: %d before, %d now" % sum); quit()

func one(n: String, body: Resource, mesh: ArrayMesh, seen: float, sum: Array) -> void:
	var d := RenderingServer.mesh_get_surface(mesh.get_rid(), 0); var two := 2 if d.vertex_count < 65536 else 4; var levels := []
	for q in d.lods:
		var ix := PackedInt32Array(); var raw: PackedByteArray = q.index_data; var k := raw.size() / two; ix.resize(k)
		for i in k: ix[i] = raw.decode_u16(i * 2) if two == 2 else raw.decode_u32(i * 4)
		levels.append([q.edge_length, ix])
	var first := -1
	for i in levels.size(): if levels[i][0] <= seen and levels[i][1].size() / 3 >= LEAST: first = i
	var a := mesh.surface_get_arrays(0); var whole: PackedInt32Array = a[Mesh.ARRAY_INDEX] if first < 0 else levels[first][1]; var count: int = a[Mesh.ARRAY_VERTEX].size()
	if n in PLUMED:
		whole = _thin(mesh, a, PLUMED[n]); first = -1
		for i in levels.size(): if levels[i][1].size() >= whole.size() * 0.8: first = i
	var to := PackedInt32Array(); to.resize(count); to.fill(-1); var from := PackedInt32Array(); var coarser := {}; var lists := [whole]
	for i in range(first + 1, levels.size()): lists.append(levels[i][1])
	for l: PackedInt32Array in lists:   # every level is made of points of the finest one; a few have points of their own
		for i in l: if to[i] < 0: to[i] = from.size(); from.append(i)
	var out := []; out.resize(Mesh.ARRAY_MAX)
	for k in Mesh.ARRAY_MAX:
		if a[k] == null or k == Mesh.ARRAY_INDEX: continue
		var src = a[k]; var per: int = src.size() / count; var dst = src.duplicate(); dst.resize(from.size() * per)
		for i in from.size(): for j in per: dst[i * per + j] = src[from[i] * per + j]
		out[k] = dst
	var far := {}; for q in body.meta.get("far", []): far[int(q[0])] = int(q[1])      # from afar nobody sees the bones of the face and the finger joints: their skin goes back to the old bones (nan/nguoi159.py)
	if far: out[Mesh.ARRAY_BONES] = _near(out[Mesh.ARRAY_BONES], far)
	out[Mesh.ARRAY_INDEX] = _turn(whole, to)
	for i in range(first + 1, levels.size()): coarser[levels[i][0]] = _turn(levels[i][1], to)
	var custom := mesh.surface_get_format(0) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out, [], coarser, custom); m.custom_aabb = mesh.get_aabb(); m.set_meta("of", count)   # of: the body it was made from; Actor wears it only with that one
	var e := ResourceSaver.save(m, "res://nhan-vat/xa/%s.res" % n, ResourceSaver.FLAG_COMPRESS); sum[0] += count; sum[1] += from.size()
	print("%-12s %s  points %6d -> %6d  triangles %6d -> %6d  %d KB" % [n, error_string(e), count, from.size(), a[Mesh.ARRAY_INDEX].size() / 3, whole.size() / 3, FileAccess.get_file_as_bytes("res://nhan-vat/xa/%s.res" % n).size() / 1024])

## Small islands first: a feather (16 triangles) keeps 4, a lock of hair (18 to 32) becomes a ribbon of 3. Everything else gives way by the engine's own thinning; most: triangles in all.
func _thin(mesh: ArrayMesh, a: Array, most: int) -> PackedInt32Array:
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]; var uv2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]; var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var up := PackedInt32Array(); up.resize(v.size()); for i in v.size(): up[i] = i
	var top := func(i: int) -> int:
		while up[i] != i: up[i] = up[up[i]]; i = up[i]
		return i
	for t in range(0, ix.size(), 3):
		var r: int = top.call(ix[t]); for j in [1, 2]: up[top.call(ix[t + j])] = r
	var isle := {}
	for t in range(0, ix.size(), 3):
		if not int(fmod(uv2[ix[t]].x, 32.0) + 0.5) in [5, 10]: continue
		var r: int = top.call(ix[t]); var l: Array = isle.get_or_add(r, []); l.append(t)
	var out := PackedInt32Array(); var rest := PackedInt32Array(); var gone := {}
	for r in isle:
		var hair := int(fmod(uv2[r].x, 32.0) + 0.5) == 5; if not isle[r].size() in ([18, 24, 32] if hair else [16]): continue
		var rows := {}      # points that lie equally far from the root
		for t in isle[r]: for j in 3: var i := ix[t + j]; var row: Array = rows.get_or_add(roundi(uv[i].x * 20000.0), []); if not i in row: row.append(i)
		var at := rows.keys(); at.sort(); if at.size() != (isle[r].size() / (8 if isle[r].size() == 32 else 6) + 1 if hair else 5): continue
		var ends := []      # of every other row the two points farthest apart
		for k in ([0, at.size() / 2, at.size() - 1] if hair else [0, 2, 4]):
			var row: Array = rows[at[k]]; var e: Array = [row[0], row[-1]]
			for x in row: for y in row: if v[x].distance_squared_to(v[y]) > v[e[0]].distance_squared_to(v[e[1]]): e = [x, y]
			ends.append(e)
		for k in [1, 2]: if v[ends[k][0]].distance_squared_to(v[ends[k - 1][0]]) + v[ends[k][1]].distance_squared_to(v[ends[k - 1][1]]) > v[ends[k][1]].distance_squared_to(v[ends[k - 1][0]]) + v[ends[k][0]].distance_squared_to(v[ends[k - 1][1]]): ends[k].reverse()
		gone[r] = 1
		for k in 2:
			for q in ([[ends[k][0], ends[k][1], ends[k + 1][0]]] if hair and k == 1 else [[ends[k][0], ends[k][1], ends[k + 1][0]], [ends[k][1], ends[k + 1][1], ends[k + 1][0]]]):
				if (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).dot(nn[q[0]] + nn[q[1]] + nn[q[2]]) > 0: q.reverse()      # the engine sees the front of what turns clockwise
				out.append_array(PackedInt32Array(q))
	for t in range(0, ix.size(), 3): if not gone.has(top.call(ix[t])): rest.append_array(ix.slice(t, t + 3))
	var b := a.duplicate(); b[Mesh.ARRAY_INDEX] = rest; b[Mesh.ARRAY_CUSTOM0] = null; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b)
	var st := SurfaceTool.new(); st.create_from(m, 0); var few := st.generate_lod(1.0, maxi(most * 3 - out.size(), 3000)); print("   feathers and locks ", gone.size(), ": ", out.size() / 3, " triangles, the rest ", rest.size() / 3, " -> ", few.size() / 3); out.append_array(few); return out

func _turn(l: PackedInt32Array, to: PackedInt32Array) -> PackedInt32Array:
	var r := PackedInt32Array(); r.resize(l.size())
	for i in l.size(): r[i] = to[l[i]]
	return r

func _near(b, far: Dictionary) -> PackedInt32Array:
	var r := PackedInt32Array(Array(b)); for i in r.size(): r[i] = far.get(r[i], r[i])
	return r
