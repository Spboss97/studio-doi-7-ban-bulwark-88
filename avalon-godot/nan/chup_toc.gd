extends SceneTree
## A sheet of one kind in all its eleven clans (the twelfth place shows the last from behind): standing, then at the strike of each move asked for.
## CHUP=DIR xvfb-run -a godot --audio-driver Dummy --fixed-fps 30 --path . -s nan/chup_toc.gd -- KIND idle attack1 attack2 …
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var id := a[0]; var w := Node3D.new(); root.add_child(w); var L := DirectionalLight3D.new(); L.rotation_degrees = Vector3(-40, 30, 0); w.add_child(L); var E := WorldEnvironment.new(); E.environment = Environment.new(); E.environment.background_mode = Environment.BG_COLOR; E.environment.background_color = Color("59646a"); E.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; E.environment.ambient_light_color = Color.WHITE; E.environment.ambient_light_energy = 0.7; w.add_child(E)
	var b: Resource = load("res://nhan-vat/%s.res" % id); var box: AABB = b.mesh.get_aabb(); var t := maxf(box.size.y, maxf(box.size.x, box.size.z) * 0.8) * 1.12; var W := t * 0.95; var l: Array[Actor] = []
	var c := Camera3D.new(); w.add_child(c); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = W * 6 * 9 / 16.0; c.position = Vector3(W * 2.5, -t * 0.12, 30); c.look_at(Vector3(W * 2.5, -t * 0.32, 0)); c.make_current()
	for i in 12:
		var q := Actor.make(id, mini(i, 10)); w.add_child(q); q.position = Vector3(i % 6 * W, box.position.y - (i / 6) * t * 1.35, 0); q.rotation.y = 0.6 if i < 11 else 2.6; l.append(q)
	for m in a.slice(1):
		RenderingServer.render_loop_enabled = false      # only the picture itself is drawn
		if m == "idle": for i in 30: await process_frame
		elif not l[0].player.has_animation(m): print("no ", m, " have ", l[0].player.get_animation_list()); continue
		else:
			var at := l[0].mark_of(m); for q in l: q.play(m)
			for i in ceili(at * 30.0) + 1: await process_frame
		RenderingServer.render_loop_enabled = true; await process_frame; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%s-%s.jpg" % [OS.get_environment("CHUP"), id, m])
		RenderingServer.render_loop_enabled = false
		if m != "idle": for i in 50: await process_frame
	quit()
