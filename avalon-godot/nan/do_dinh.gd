extends SceneTree
## Writes the skin of a body as the game shows it (cloth, hair and hems swinging) at some moments of every move, for nan/soat_dinh_het.py.
## godot --headless --path . -s nan/do_dinh.gd -- DIR PICTURES NAME ...      (PICTURES below 0: so many a second, bones only, nothing swings: for go_dinh.py)
var got: Array[Transform3D] = []; var sk: Skeleton3D
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); for n in a.slice(2): await _one(a[0], int(a[1]), n)
	quit()
func _step() -> void: sk.advance(1 / 30.0); sk.notification(Skeleton3D.NOTIFICATION_UPDATE_SKELETON)      # the update is put off to the end of the frame otherwise
func _grab() -> void:
	got.clear(); for i in sk.get_bone_count(): got.append(sk.get_bone_global_pose(i))
func _put(out: PackedFloat32Array, back: Array[Transform3D]) -> void:
	for i in got.size(): var t := got[i] * back[i]; out.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
func _one(dir: String, so: int, id: String) -> void:
	var a := Actor.make(id); root.add_child(a); a.steady(); a.set_process(false); a.tree.active = false; sk = a.skel; var last: SkeletonModifier3D = null
	for q in sk.get_children(): if q is SkeletonModifier3D and q.active: last = q
	if last: last.modification_processed.connect(_grab)      # what the bones are after the last of what swings
	var g: Array = a.body.mesh.surface_get_arrays(0); var V: PackedVector3Array = g[Mesh.ARRAY_VERTEX]; var n := sk.get_bone_count()
	var head := {"id": id, "bones": [], "points": V.size(), "parent": [], "rest": [], "per": (g[Mesh.ARRAY_BONES] as PackedInt32Array).size() / V.size(), "clips": []}; var back: Array[Transform3D] = []; var out := PackedFloat32Array()
	for i in n: head.bones.append(sk.get_bone_name(i)); var ro := sk.get_bone_global_rest(i).origin; head.rest.append([ro.x, ro.y, ro.z]); head.parent.append(sk.get_bone_parent(i)); back.append(sk.get_bone_global_rest(i).affine_inverse())
	for c in a.player.get_animation_list():
		var len_: float = a.player.get_animation(c).length; a.player.play(c); a.player.speed_scale = 0; a.player.seek(0.0, true)
		if so < 0:
			var many := maxi(roundi(len_ * -so), 1)
			for k in many + 1:
				var at := minf(float(k) / many, 1.0) * len_; a.player.seek(minf(at, len_ - 1e-4), true); _grab(); head.clips.append([c, at, a.player.get_animation(c).loop_mode != 0]); _put(out, back)
			continue
		for k in 24: _step()
		var steps := maxi(ceili(len_ * 30.0), 1); var next := 0
		for k in steps:
			a.player.seek(minf(k / 30.0, len_ - 1e-3), true); _step()
			if k == roundi(next * (steps - 1.0) / maxi(so - 1, 1)) or k == steps - 1:
				next += 1; head.clips.append([c, snappedf(k / 30.0, 0.01), snappedf(k / 30.0 / len_, 0.01)])
				if last == null: _grab()
				_put(out, back)
	var j := JSON.stringify(head).to_utf8_buffer(); var f := FileAccess.open(dir + "/" + id + ".bin", FileAccess.WRITE); f.store_32(j.size()); f.store_buffer(j)
	for q in [V.to_byte_array(), (g[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array(), (g[Mesh.ARRAY_TEX_UV2] as PackedVector2Array).to_byte_array(), (g[Mesh.ARRAY_BONES] as PackedInt32Array).to_byte_array(), (g[Mesh.ARRAY_WEIGHTS] as PackedFloat32Array).to_byte_array()]: f.store_buffer(q)
	var ix: PackedInt32Array = g[Mesh.ARRAY_INDEX]; f.store_32(ix.size()); f.store_buffer(ix.to_byte_array()); f.store_buffer(out.to_byte_array()); f.close(); a.free(); print("DO ", id); await process_frame
