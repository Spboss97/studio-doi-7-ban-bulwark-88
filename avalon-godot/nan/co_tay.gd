extends SceneTree
## How far the wrists of everybody bend in every move, in degrees away from the line of the forearm: godot --headless --path . -s nan/co_tay.gd -- [names] [chi-tiet]
## A real wrist bends about 60, holding something heavy 35. One line for each body: the worst standing pose, the worst moment of a blow, and what lies in the hand.

const REST := 35.0; const BLOW := 60.0
func _init() -> void: go()
func go() -> void:
	var want := Array(OS.get_cmdline_user_args()); var all := "chi-tiet" in want; want.erase("chi-tiet"); var bad := 0; var n_ := 0
	for f in DirAccess.get_files_at("res://nhan-vat"):
		var n := f.get_basename(); if not f.ends_with(".res") or n.contains("-") or (want and not n in want): continue
		var a := Actor.make(n); get_root().add_child(a); await process_frame
		var s := a.skel; var hands := range(s.get_bone_count()).filter(func(i): return s.get_bone_name(i).begins_with("hand") and s.get_bone_children(i).size() > 0)
		if hands.is_empty(): a.free(); continue
		n_ += 1; a.tree.active = false; var stand := [0.0, ""]; var blow := [0.0, ""]
		for c in a.player.get_animation_list():
			var an := a.player.get_animation(c); var calm: bool = String(c).get_slice("_", 0) in ["idle", "walk", "talk", "run", "rest"]; var out := []
			for h in hands:
				var worst := 0.0
				for k in 20:
					a.player.play(c); a.player.seek(an.length * k / 20.0, true); a.player.advance(0)
					var line := s.get_bone_rest(h).origin.normalized(); worst = maxf(worst, rad_to_deg((s.get_bone_pose_rotation(h) * line).angle_to(s.get_bone_rest(h).basis.get_rotation_quaternion() * line)))
				out.append("%s %.0f" % [s.get_bone_name(h).trim_prefix("hand"), worst]); var to := stand if calm else blow
				if worst > to[0]: to[0] = worst; to[1] = "%s %s" % [c, s.get_bone_name(h)]
			if all: print("  ", n, " ", c, " ", out)
		var ok: bool = stand[0] <= REST and blow[0] <= BLOW; bad += int(not ok); print("%s %-16s standing %3.0f (%s)   blow %3.0f (%s)" % ["ok  " if ok else "BAD ", n, stand[0], stand[1], blow[0], blow[1]]); a.free()
	print("CO-TAY %d bodies with hands, %d break their wrists" % [n_, bad]); quit(int(bad > 0))
