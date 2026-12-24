extends SceneTree
## What a whole frame costs the processor with N creatures near and in motion, and which of their parts costs it: godot --headless --path . -s nan/do_khung.gd
func _init() -> void: _go()
func _go() -> void:
	await process_frame; load("res://scripts/actor.gd").frugal = false; var Ca: GDScript = load("res://scripts/cast.gd"); var l := []; var ks: Array = Ca.KINDS.keys()
	for i in 48: var a: Node3D = Ca.beast(ks[i % 12], i % 11); root.add_child(a); a.steady(); a.position = Vector3(i % 8 * 2, 0, i / 8 * 2); a.pace = 1.4; l.append(a)
	Engine.max_fps = 0; OS.low_processor_usage_mode_sleep_usec = 1; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); for i in 20: await process_frame
	var off := {"all": func(): pass, "no limber": func(): for a in l: if a.limber: a.limber.active = false, "nor springs": func(): for a in l: if a.springs: a.springs.active = false, "nor manes": func(): for a in l: if a.mane: a.mane.active = false, "nor hems": func(): for a in l: for h in a.hems: h.active = false, "nor any modifier": func(): for a in l: for m in a.skel.get_children(): if m is SkeletonModifier3D: m.active = false, "nor trees": func(): for a in l: a.tree.active = false, "nothing": func(): for a in l: a.set_process(false)}
	for k in off:
		off[k].call(); for i in 5: await process_frame
		for a in l: a.look_in = 999.0
		var u := Time.get_ticks_usec(); for i in 60:
			for a in l: a.due = 1.0
			await process_frame
		print("%-18s %6.2f ms a frame for 48" % [k, (Time.get_ticks_usec() - u) / 60000.0])
	var m := {}; for a in l: for c in a.skel.get_children(): if c is SkeletonModifier3D: var n: String = c.get_class() + (" " + c.get_script().get_global_name() if c.get_script() else ""); m[n] = m.get(n, 0) + 1
	print(m); quit()
