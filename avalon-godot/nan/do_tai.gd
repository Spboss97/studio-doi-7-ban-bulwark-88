extends SceneTree
## What one creature costs the processor, part by part, all of them near and seen: godot --headless --path . -s nan/do_tai.gd [-- KIND ...]
func _init() -> void: _go()
func _go() -> void:
	await process_frame; var Ca: GDScript = load("res://scripts/cast.gd"); var A: GDScript = load("res://scripts/actor.gd"); A.frugal = false; var kinds: Array = OS.get_cmdline_user_args() if OS.get_cmdline_user_args() else Ca.KINDS.keys(); var total := [0, 0, 0, 0, 0, 0]; print("%-12s %5s %5s %6s %7s %7s %7s %7s %7s   (microseconds a step)" % ["kind", "bones", "nodes", "live", "judge", "small", "tree", "skel", "limber"])
	for k: String in kinds:
		var l := []; for i in 6: var a: Node3D = Ca.beast(k, i); root.add_child(a); a.steady(); a.set_process(false); a.position = Vector3(i * 2, 0, 0); a.pace = 1.2; l.append(a)
		var t := [0, 0, 0, 0, 0, 0]; await process_frame
		for a in l: a._judge(1.0)
		for f in 90:
			for a in l:
				a.rotation.y += 0.02; var u := Time.get_ticks_usec(); a.live(1 / 60.0); var v := Time.get_ticks_usec(); t[0] += v - u; a._judge(1 / 60.0); u = Time.get_ticks_usec(); t[1] += u - v; a._small(1 / 60.0); v = Time.get_ticks_usec(); t[2] += v - u; a.tree.advance(1 / 60.0); u = Time.get_ticks_usec(); t[3] += u - v; a.skel.advance(1 / 60.0); v = Time.get_ticks_usec(); t[4] += v - u
			if f % 30 == 0: await process_frame
		if l[0].limber:
			for a in l: a.limber.active = false
			var w := 0
			for f in 60:
				for a in l: var u := Time.get_ticks_usec(); a.skel.advance(1 / 60.0); w += Time.get_ticks_usec() - u
			t[5] = t[4] - w * 90 / 60
		var n := 6.0 * 90; print("%-12s %5d %5d %6.0f %7.0f %7.0f %7.0f %7.0f %7.0f" % [k, l[0].skel.get_bone_count(), l[0].find_children("*", "", true, false).size(), t[0] / n, t[1] / n, t[2] / n, t[3] / n, t[4] / n, t[5] / n]); for q in 6: total[q] += t[q] / n
		for a in l: a.free()
	print("mean  live %.0f judge %.0f small %.0f tree %.0f skel %.0f of it limber %.0f" % total.map(func(q): return q / kinds.size())); quit()
