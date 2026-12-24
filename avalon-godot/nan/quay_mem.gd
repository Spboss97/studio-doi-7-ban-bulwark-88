extends SceneTree
## Six creatures side by side, filmed: stand, walk, run, strike, howl or strike again. CHUP="DIR soi coc_dam ..." xvfb-run -a godot --path . --resolution 960x540 --fixed-fps 30 -s nan/quay_mem.gd      CU=DIR: the bodies as they were (DIR/nhan-vat)
func _init() -> void: _go.call_deferred()
func _go() -> void:
	await process_frame
	Actor.frugal = false; var a := OS.get_environment("CHUP").split(" ", false); var ids := a.slice(1); var top := Node3D.new(); root.add_child(top); var old := OS.get_environment("CU")
	var w: WorldEnvironment = WorldEnvironment.new(); w.environment = Environment.new(); w.environment.background_mode = Environment.BG_COLOR; w.environment.background_color = Color(0.42, 0.47, 0.50); w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; w.environment.ambient_light_color = Color.WHITE; w.environment.ambient_light_energy = 0.55; top.add_child(w)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-46, -30, 0); sun.light_energy = 1.25; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 30; top.add_child(sun); var floor_ := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(60, 60); floor_.mesh = pl; var m := StandardMaterial3D.new(); m.albedo_color = Color(0.40, 0.42, 0.38); floor_.material_override = m; top.add_child(floor_)
	var all: Array[Actor] = []
	for i in ids.size():
		if old: var b: Body = load(old + "/nhan-vat/%s.res" % ids[i]); Actor.store[ids[i]] = b; Actor.lights[ids[i]] = null
		var x := Actor.make(ids[i]); top.add_child(x); x.steady(); x.position = Vector3((i % 3 - 1) * 3.6, 0, -(i / 3) * 3.4); x.rotation.y = 1.0; x.tempo = 1.0; all.append(x)
	var cam := Camera3D.new(); cam.fov = 27; top.add_child(cam); cam.look_at_from_position(Vector3(0, 4.2, 10.0), Vector3(0, 0.55, -1.5)); cam.current = true
	var part := OS.get_environment("PART").split("-", false); var from := int(part[0]) if part else 0; var till := int(part[1]) if part else 330      # a stretch only: PART=0-110
	for k in till:
		RenderingServer.render_loop_enabled = k >= from
		var t := k / 30.0
		for x in all:
			x.pace = 0.0 if t < 1.0 else x.speed_of("walk") if t < 3.0 else x.speed_of("run") if t < 5.5 else 0.0
			if k == 190: x.play("attack1", 0.8)
			if k == 245: x.play("attack2", 0.8)
			if t > 9.4 and not old: x.turn_to(1.0 - minf(t - 9.4, 0.9) * 2.6, 1.0 / 30)
			elif t > 9.4: x.rotation.y = 1.0 - minf(t - 9.4, 0.9) * 2.6
		await process_frame
		if k < from: continue
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [a[0], k], 0.9)
	quit()
