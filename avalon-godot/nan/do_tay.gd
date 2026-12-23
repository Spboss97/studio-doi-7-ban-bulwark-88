extends SceneTree
## Every arm in every move against what a human arm can do: godot --headless --path . -s nan/do_tay.gd -- [names | cai+vk-kiem_linh] [chi-tiet]
## khuyu: how far the elbow swings away from where it hangs by itself (degrees). chim: forearm or hand inside the body (cm). vu khi: the thing in the hand inside the body (cm).
## van: the hand twisted round the forearm (degrees). roi: the helping hand beside the shaft but not on it (cm). giat: the quickest turn of a limb (degrees in 1/60 s). dam: forearm bent back to the upper arm (degrees between them)

const CALM := ["idle", "walk", "talk", "run", "rest", "listen"]
const LIMIT := {"khuyu": [66.0, 92.0], "chim": [2.5, 4.0], "vukhi": [3.0, 5.0], "van": [118.0, 124.0], "roi": [2.6, 3.2], "giat": [20.0, 42.0], "gap": [152.0, 156.0]}
const BODY := ["hips", "spine", "chest", "neck", "head"]
var a: Actor; var s: Skeleton3D; var caps := {}

func _init() -> void: go()

func cap_deep(p: Vector3, slim: float, who: Array) -> Array:      # how deep a point lies in the trunk, and in which bone
	var best := 0.0; var where := ""
	for b in who:
		if not caps.has(b): continue
		var q: Dictionary = caps[b]; var l: Vector3 = (q.g as Transform3D).affine_inverse() * p; var d: Vector3 = q.b - q.a; var t := clampf((l - q.a).dot(d) / maxf(d.length_squared(), 1e-9), 0, 1); var e: float = q.r * slim - (l - q.a - d * t).length()
		if e > best: best = e; where = b
	return [best, where]

func stuff_of(side: String) -> PackedVector3Array:      # points of what lies in that hand, as seen from its bone
	var out := PackedVector3Array(); var i := s.find_bone("item" + side); if i < 0: return out
	for h in ["vk", "vk2"]:
		if a.hung.has(h) and a.hung[h].bone_name == "item" + side:
			var t: Thing = a.hung[h].get_child(0); var v: PackedVector3Array = t.look.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			for k in range(0, v.size(), maxi(1, v.size() / 300)): out.append(t.transform * v[k])
	if out.is_empty() and a.body.mesh:
		var ar := a.body.mesh.surface_get_arrays(0); var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; var bo: PackedInt32Array = ar[Mesh.ARRAY_BONES]; var we: PackedFloat32Array = ar[Mesh.ARRAY_WEIGHTS]; var n := bo.size() / v.size(); var all := PackedVector3Array(); var r := s.get_bone_global_rest(i).affine_inverse()
		for k in v.size():
			if bo[k * n] == i and we[k * n] > .9: all.append(r * v[k])
		for k in range(0, all.size(), maxi(1, all.size() / 300)): out.append(all[k])
	return out

func go() -> void:
	var want := Array(OS.get_cmdline_user_args()); var all := "chi-tiet" in want; want.erase("chi-tiet"); var bad := 0; var n_ := 0
	if want.is_empty():
		for f in DirAccess.get_files_at("res://nhan-vat"): if f.ends_with(".res") and not f.contains("-"): want.append(f.get_basename())
	for name_ in want:
		var id: PackedStringArray = String(name_).split("+"); a = Actor.make(id[0]); get_root().add_child(a); if a.skel.find_bone("foreL") < 0 or a.skel.find_bone("handL") < 0: a.free(); continue
		if id.size() > 1: Gear.fit(a, Array(id).slice(1))
		await process_frame; a.set_process(false); a.tree.active = false; s = a.skel; n_ += 1; caps.clear(); var k_: float = s.get_bone_global_rest(s.find_bone("head")).origin.distance_to(s.get_bone_global_rest(s.find_bone("hips")).origin) / 0.55; var worst := {}; var held := {"L": stuff_of("L"), "R": stuff_of("R")}; var ext := {}
		for S in ["L", "R"]:
			var lo := 9.0; var hi := -9.0
			for p in held[S]: lo = minf(lo, p.z); hi = maxf(hi, p.z)
			ext[S] = [lo, hi] if hi - lo > .30 * k_ else []
		for q in a.body.shields: if q.bone in BODY + ["thighL", "thighR"]: caps[q.bone] = {"a": Vector3(q.a[0], q.a[1], q.a[2]), "b": Vector3(q.b[0], q.b[1], q.b[2]), "r": float(q.r)}
		var moves := {}
		for c in a.player.get_animation_list():
			if id.size() < 2 or a.clip(String(c)) == String(c): moves[c] = 1
		for c in moves.keys() if id.size() > 1 else []:
			if a.stance != "" and String(c).contains("_") and not String(c).ends_with("_" + a.stance): moves.erase(c)
		for c in moves:
			var an := a.player.get_animation(c); var calm: bool = String(c).get_slice("_", 0) in CALM; var n := maxi(2, roundi(an.length * 30)); var was := {}; var roi := {"L": [], "R": []}; var got := {}
			if c == "die" or c == "rise": continue
			for f in n + 1:
				s.reset_bone_poses(); a.player.play(c); a.player.seek(an.length * f / n, true); a.player.advance(0)
				for b in caps: caps[b].g = s.get_bone_global_pose(s.find_bone(b))
				var ch := s.get_bone_global_pose(s.find_bone("chest"))
				for S in ["L", "R"]:
					var g := 1.0 if S == "L" else -1.0; var A_ := s.get_bone_global_pose(s.find_bone("arm" + S)); var F := s.get_bone_global_pose(s.find_bone("fore" + S)); var H := s.get_bone_global_pose(s.find_bone("hand" + S)); var I := s.get_bone_global_pose(s.find_bone("item" + S)); var iv := ch.basis.inverse(); var sh: Vector3 = iv * A_.origin; var el: Vector3 = iv * F.origin; var wr: Vector3 = iv * H.origin; var ax := (wr - sh).normalized(); var e := el - sh; e -= ax * e.dot(ax); var La := (el - sh).length()
					var note := func(k: String, v: float, x := "") -> void: if not got.has(k) or v > got[k][0]: got[k] = [v, "%s %.2fs %s%s" % [c, an.length * f / n, S, x]]
					if e.length() > .20 * La:      # the elbow of a hand held low hangs down and back; of a hand held high it goes out and forward
						var up := smoothstep(.0, .8, ax.y); var h := Vector3(g * lerpf(.40, .9, up), lerpf(-1, -.5, up), lerpf(-.45, .35, up)); h -= ax * h.dot(ax); if h.length() > .2: note.call("khuyu", rad_to_deg(h.angle_to(e)))
					note.call("gap", 180.0 - rad_to_deg((sh - el).angle_to(wr - el)))
					for t in [.35, .7, 1.0, 1.25]:
						var d := cap_deep(F.origin.lerp(H.origin, t), .86, BODY); if d[0] > 0: note.call("chim", d[0] * 100 / k_, ">" + d[1])
					var ln := s.get_bone_rest(s.find_bone("hand" + S)).origin.normalized(); var tw := 0.0
					for b in ["fore", "hand"]: var q := s.get_bone_pose_rotation(s.find_bone(b + S)); tw += wrapf(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(ln), q.w), -PI, PI)
					note.call("van", absf(rad_to_deg(tw)))
					for p in range(0, held[S].size(), 2):
						var d := cap_deep(I * held[S][p], .80, BODY + ["thighL", "thighR"]); if d[0] > 0: note.call("vukhi", d[0] * 100 / k_, ">" + d[1])
					for b in ["arm", "fore", "hand"]:
						var G: Basis = {"arm": A_, "fore": F, "hand": H}[b].basis
						if was.has(b + S): note.call("giat", rad_to_deg((was[b + S] as Basis).get_rotation_quaternion().angle_to(G.get_rotation_quaternion())) / (an.length / n * 60.0), b)
						was[b + S] = G
					var O := "R" if S == "L" else "L"      # is this hand on the other one's shaft?
					if ext[O] and not ext[S]:
						var J := s.get_bone_global_pose(s.find_bone("item" + O)); var l := J.affine_inverse() * I.origin
						if l.z > ext[O][0] and l.z < ext[O][1] and s.get_bone_pose_rotation(s.find_bone("fing" + S)).get_angle() > .95: roi[S].append(Vector2(l.x, l.y).length() * 100 / k_)
			for S in roi:
				if roi[S].size() <= n * .3: continue
				roi[S].sort(); var m: float = roi[S][int(roi[S].size() * .7)]
				if m < 13 and (not got.has("roi") or m > got.roi[0]): got["roi"] = [m, "%s %s" % [c, S]]
			var line := []
			for k in got:
				var over: float = got[k][0] / LIMIT[k][0 if calm and not (k == "khuyu" and String(c).begins_with("run")) else 1]; if over > 1: line.append("%s %.0f (%s)" % [k, got[k][0], got[k][1]])
				if not worst.has(k) or over > worst[k][0]: worst[k] = [over, got[k][0], got[k][1]]
			if all and line: print("     ", name_, " ", c, ": ", "; ".join(line))
		var w := []
		for k in LIMIT: if worst.has(k) and worst[k][0] > 1: w.append("%s %.0f (%s)" % [k, worst[k][1], worst[k][2]])
		bad += int(w.size() > 0); print("%s %-26s %s" % ["BAD " if w else "ok  ", name_, "; ".join(w)]); a.free()
	print("KHOP %d bodies, %d with arms no human could have" % [n_, bad]); quit(int(bad > 0))
