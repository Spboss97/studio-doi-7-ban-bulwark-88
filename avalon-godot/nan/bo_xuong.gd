extends SceneTree
## Does a person carry the 159 bones of BO-XUONG-NGUOI.md? godot --headless --path . -s nan/bo_xuong.gd -- [names] [thieu]
## Every name is there under the right parent, every bone pulls skin, no point hangs on more than four bones, the fingers close with three joints and the thumb the other way,
## and from afar no point hangs on the face or the finger joints. Without names: everybody who has the bones; "thieu" also lists the people who do not have them yet.

const OLD := {"spine": "hips", "spine.001": "spine", "spine.003": "chest", "spine.004": "neck", "spine.006": "head", "jaw": "jaw", "shoulder": "clavi", "upper_arm": "arm", "forearm": "fore", "hand": "hand", "thigh": "thigh", "shin": "shin", "foot": "foot", "toe": "toe", "eye": "eye", "thumb.01": "thumb", "f_middle.01": "fing", "f_middle.02": "fing2", "lid.T": "lid"}
const NAKED := ["cai"]      # looked over one by one: here every one of the 159 must pull skin. Add a name when that person is done

func game(n: String) -> String:
	if OLD.has(n): return OLD[n]
	var s := n.right(1); if n.ends_with("." + s) and s in ["L", "R"] and OLD.has(n.trim_suffix("." + s)) and not n.begins_with("jaw"): return OLD[n.trim_suffix("." + s)] + s
	return n.replace(".", "_")

func _init() -> void:
	var want := Array(OS.get_cmdline_user_args()); var lack := "thieu" in want; want.erase("thieu"); var rig: Array = JSON.parse_string(FileAccess.get_file_as_string("res://nan/rigify_human.json")); var bad := 0; var n_ := 0; var none := []
	for f in DirAccess.get_files_at("res://nhan-vat"):
		var n := f.get_basename(); if not f.ends_with(".res") or n.contains("-") or (want and not n in want): continue
		var b: Resource = load("res://nhan-vat/" + f)
		if not b.bones.has("palm_01_L"): none.append(n); if n in want: bad += 1
		if not b.bones.has("palm_01_L"): continue
		n_ += 1; var out := look(b, rig, n); bad += int(not out.is_empty()); print("%s %-16s %d bones%s" % ["ok  " if out.is_empty() else "BAD ", n, b.bones.size(), "" if out.is_empty() else ": " + "; ".join(out)])
	if lack or want: if none: print("without them: ", ", ".join(none))
	print("BO-XUONG %d people with the 159 bones, %d at fault" % [n_, bad]); quit(int(bad > 0))

func look(b: Resource, rig: Array, n: String) -> PackedStringArray:
	var out := PackedStringArray(); var pull := {}; var count := {}
	if rig.size() != 159: out.append("the list has %d bones" % rig.size())
	for q in rig:
		var i: int = b.bones.find(game(q[0])); if i < 0: out.append("no " + game(q[0])); continue
		var p: String = b.bones[b.parents[i]] if b.parents[i] >= 0 else ""; var should: String = game(q[1]) if q[1] else "root"
		if p != should: out.append("%s hangs on %s, not on %s" % [game(q[0]), p, should])
	var a: Array = b.mesh.surface_get_arrays(0); var bi: PackedInt32Array = PackedInt32Array(Array(a[Mesh.ARRAY_BONES])); var w: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]; var per: int = bi.size() / a[Mesh.ARRAY_VERTEX].size()
	if per != 4: out.append("%d bones to a point" % per)
	for i in bi.size(): if w[i] > 0.05: count[bi[i]] = count.get(bi[i], 0) + 1; pull[bi[i]] = maxf(pull.get(bi[i], 0.0), w[i])
	var bare := PackedStringArray()      # under a helmet, a robe or a wooden leg there is nothing to pull: told, but no fault, except for those in NAKED
	for q in rig:
		var i: int = b.bones.find(game(q[0])); if i < 0 or (pull.get(i, 0.0) >= 0.25 and count.get(i, 0) >= 6): continue
		if n in NAKED: out.append("%s pulls no skin (%d points, %.2f)" % [game(q[0]), count.get(i, 0), pull.get(i, 0.0)])
		else: bare.append(game(q[0]))
	if bare: print("     %s: %d bones with little or no skin of their own, look whether clothes hide the place: %s" % [n, bare.size(), ", ".join(bare).left(300)])
	# fists: in every move where a middle finger closes far, all its joints and those of its neighbours turn the same way, and the thumb against them
	for c in b.moves.get_animation_list() if b.moves else []:
		var an: Animation = b.moves.get_animation(c)
		for s in ["L", "R"]:
			for t in [0.0, an.length * 0.5]:
				var m: Vector3 = turn(an, "fing2" + s, t); if m.length() < 1.2: continue
				for j in ["f_index_", "f_middle_", "f_ring_", "f_pinky_"]:      # the first joint may lie still when the shaft is aslant and touches there already
					var all: Array = ["01_", "02_", "03_"].map(func(e): return turn(an, ("fing" + s) if j + e == "f_middle_01_" else ("fing2" + s) if j + e == "f_middle_02_" else j + e + s, t).dot(m.normalized())); if all[0] + all[1] + all[2] < 1.1 or all[1] < 0.12 or all[2] < 0.12: out.append("%s: %s%s stays open %s" % [c, j, s, all])
	if b.moves and b.moves.has_animation("idle"):      # what stands in the fist while he waits: the thumb lies across the shaft from the knuckles, and the last joints lie close to it
		var an: Animation = b.moves.get_animation("idle")
		for s in ["L", "R"]:
			var k := an.find_track(NodePath("Bones:fing2" + s), Animation.TYPE_ROTATION_3D); if k < 0 or an.rotation_track_interpolate(k, 0).get_angle() < 1.2 or an.find_track(NodePath("Bones:item" + s), Animation.TYPE_ROTATION_3D) < 0: continue
			var it := place(b, an, "item" + s); var side := func(j: String) -> Vector3: var p := place(b, an, j + s).origin - it.origin; return p - it.basis.z * p.dot(it.basis.z)
			var kn: Vector3 = side.call("f_index_01_"); var th: Vector3 = side.call("thumb_03_"); if rad_to_deg(kn.angle_to(th)) < 70: out.append("thumb%s lies on the side of the knuckles (%.0f degrees)" % [s, rad_to_deg(kn.angle_to(th))])
			for j in ["f_index_03_", "f_middle_03_", "f_ring_03_", "f_pinky_03_", "thumb_03_"]: var d: float = side.call(j).length(); if d > 0.040 * b.meta.get("k", 1.0): out.append("%s%s is %.0f mm from the shaft" % [j, s, d * 1000])
	var far := "res://nhan-vat/xa/%s.res" % n
	if ResourceLoader.exists(far):
		var m: ArrayMesh = load(far); var fa := m.surface_get_arrays(0); var fb := PackedInt32Array(Array(fa[Mesh.ARRAY_BONES])); var fw: PackedFloat32Array = fa[Mesh.ARRAY_WEIGHTS]; var fine := {}
		for q in b.meta.get("far", []): fine[int(q[0])] = true
		for i in fb.size(): if fw[i] > 0.01 and fine.has(fb[i]): out.append("from afar %s still pulls skin" % b.bones[fb[i]]); break
	return out

func place(b: Resource, an: Animation, name_: String) -> Transform3D:
	var i: int = b.bones.find(name_); var r := Transform3D.IDENTITY
	while i >= 0:
		var q := Quaternion.IDENTITY; var p: Vector3 = b.offsets[i]; var k := an.find_track(NodePath("Bones:" + b.bones[i]), Animation.TYPE_ROTATION_3D); if k >= 0: q = an.rotation_track_interpolate(k, 0)
		k = an.find_track(NodePath("Bones:" + b.bones[i]), Animation.TYPE_POSITION_3D); if k >= 0: p = an.position_track_interpolate(k, 0)
		r = Transform3D(Basis(q), p) * r; i = b.parents[i]
	return r

func turn(an: Animation, name_: String, t: float) -> Vector3:
	var k := an.find_track(NodePath("Bones:" + name_), Animation.TYPE_ROTATION_3D)
	if k < 0: return Vector3.ZERO
	var q := an.rotation_track_interpolate(k, t); return q.get_axis() * q.get_angle() if q.get_angle() > 0.001 else Vector3.ZERO
