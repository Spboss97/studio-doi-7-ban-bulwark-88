extends SceneTree
## Writes down where every bone of a body is in every move, 60 times a second, for tuyen/thu-chuyen-dong.py to look at.
## godot --headless --path . -s nan/do_chuyen_dong.gd -- DIR NAME ...

const DT := 1 / 60.0

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	for n in a.slice(1): await _one(a[0], n)
	quit()

func _one(dir: String, id: String) -> void:
	var a := Actor.make(id); root.add_child(a); a.steady(); a.set_process(false); a.tree.active = false; var s := a.skel; var n := s.get_bone_count(); var g := a.body.mesh.surface_get_arrays(0); var V: PackedVector3Array = g[Mesh.ARRAY_VERTEX]
	var head := {"id": id, "tall": a.body.meta.get("tall", 1.6), "size": a.size, "feet": a.body.meta.get("feet", []), "bones": [], "parent": [], "rest": [], "loose": [], "clips": [], "points": V.size(), "per": (g[Mesh.ARRAY_BONES] as PackedInt32Array).size() / V.size(), "live": []}; var back: Array[Transform3D] = []
	for i in n: var r := s.get_bone_global_rest(i); head.bones.append(s.get_bone_name(i)); head.parent.append(s.get_bone_parent(i)); head.rest.append([r.origin.x, r.origin.y, r.origin.z]); back.append(r.affine_inverse())
	var loose := {}
	for q in a.body.springs:
		var i := s.find_bone(q.end); var r := s.find_bone(q.root)
		while i >= 0:
			loose[i] = true
			if i == r: break
			i = s.get_bone_parent(i)
	head.loose = loose.keys(); var out := PackedFloat32Array(); var f := FileAccess.open(dir + "/" + id + ".bin", FileAccess.WRITE)
	for c in a.player.get_animation_list():
		var an := a.player.get_animation(c); var loop := an.loop_mode != Animation.LOOP_NONE; var dt := DT if an.length <= 8.0 else DT * 2.0; var steps := roundi(an.length / dt); s.reset_bone_poses(); a.player.play(c); a.player.speed_scale = 0
		for k in steps + (0 if loop else 1):
			a.player.seek(minf(k * dt, an.length - (1e-4 if loop else 0.0)), true)
			for i in n: var t := s.get_bone_global_pose(i) * back[i]; out.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
		var marks := []; for m in an.get_marker_names(): marks.append([m, an.get_marker_time(m)])
		head.clips.append({"name": c, "secs": an.length, "loop": loop, "dt": dt, "frames": steps + (0 if loop else 1), "speed": a.speed_of(c if a.body.meta.get("speed", {}).has(c) else c.get_slice("_", 0)), "marks": marks})
	var swing := PackedFloat32Array(); a.free()
	if not loose.is_empty():      # as in the game: moves blended into each other, cloth, hair and chains swinging
		a = Actor.make(id); root.add_child(a); a.steady(); a.set_process(false); s = a.skel; var list: Array = head.loose
		for m: String in ["idle", "walk", "run", "attack1", "attack2", "attack3", "skill", "howl", "hit", "idle ", "die"]:
			var c := m.strip_edges(); if not a.player.has_animation(c): continue
			a.pace = a.speed_of(c) if c in ["walk", "run"] else 0.0
			if c == "die": a.die(false)
			elif not c in ["idle", "walk", "run"]: a.play(c)
			var k_ := roundi((3.0 if c in ["idle", "walk", "run"] else a.length_of(c) + 0.2) * 60)
			for k in k_:
				a.live(DT); a.tree.advance(DT); s.advance(DT)
				for i: int in list: var o := s.get_bone_global_pose(i).origin; var q := s.get_bone_global_pose(s.get_bone_parent(i)); var l := q.affine_inverse() * o; swing.append_array([o.x, o.y, o.z, l.x, l.y, l.z])
				if k % 60 == 0: await process_frame
			head.live.append([c, k_])
		a.free()
	var j := JSON.stringify(head).to_utf8_buffer(); f.store_32(j.size()); f.store_buffer(j); f.store_buffer(V.to_byte_array()); f.store_buffer((g[Mesh.ARRAY_BONES] as PackedInt32Array).to_byte_array()); f.store_buffer((g[Mesh.ARRAY_WEIGHTS] as PackedFloat32Array).to_byte_array())
	var ix: PackedInt32Array = g[Mesh.ARRAY_INDEX]; f.store_32(ix.size()); f.store_buffer(ix.to_byte_array()); f.store_32(out.size()); f.store_buffer(out.to_byte_array()); f.store_buffer(swing.to_byte_array()); f.close(); print("DO ", id)
