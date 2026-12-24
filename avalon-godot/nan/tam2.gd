extends SceneTree
## Where a frame goes: the bodies' own thinking, the bones (threads), and the rest (what the renderer is told).
class Mark extends Node:
	var t := 0
	func _process(_d): t = Time.get_ticks_usec()
func _init() -> void: _go()
func _go() -> void:
	await process_frame; load("res://scripts/actor.gd").frugal = false; var Ca: GDScript = load("res://scripts/cast.gd"); var l := []; var ks: Array = Ca.KINDS.keys()
	for i in 48: var a: Node3D = Ca.beast(ks[i % 12], i % 11); root.add_child(a); a.steady(); a.position = Vector3(i % 8 * 2, 0, i / 8 * 2); a.pace = 1.4; l.append(a)
	OS.low_processor_usage_mode_sleep_usec = 1; var A := Mark.new(); A.process_priority = 9999; root.add_child(A); var B := Mark.new(); B.process_thread_group = Node.PROCESS_THREAD_GROUP_MAIN_THREAD; B.process_thread_group_order = 5; root.add_child(B)
	for i in 20: await process_frame
	for mode in ["all", "no springs, limber, hems", "bones hidden"]:
		if mode.begins_with("no"): for a in l: for m in a.skel.get_children(): if m is SkeletonModifier3D: m.active = false
		if mode.begins_with("bo"): for a in l: a.visible = false
		var s := [0, 0, 0]
		for i in 100:
			for a in l: a.due = 1.0; a.look_in = 999.0
			var t := Time.get_ticks_usec(); await process_frame; var e := Time.get_ticks_usec(); s[0] += maxi(A.t - t, 0); s[1] += B.t - A.t; s[2] += e - B.t
		print("%-26s own %5.2f  bones %5.2f  rest %5.2f ms" % [mode, s[0] / 1e5, s[1] / 1e5, s[2] / 1e5])
	quit()
