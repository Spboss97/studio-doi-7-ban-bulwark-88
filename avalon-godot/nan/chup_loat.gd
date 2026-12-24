extends SceneTree
## Many people looked at quickly: for each body a row of small pictures, all in one sheet.
## CHUP="OUT.png VIEW,MOVE,SECONDS;VIEW,MOVE,SECONDS body body ..." xvfb-run -a godot --path . --resolution 340x400 -s nan/chup_loat.gd
## VIEW: matN (the head, N degrees round), nguoiN (the whole body), tayN (chest and hands), gocN (a frame that does not follow the head). A move the body lacks is left out.
func _init() -> void: _go.call_deferred()
func _go() -> void:
	await process_frame
	var a := OS.get_environment("CHUP").split(" ", false); var jobs := a[1].split(";"); var out := a[0]; var ids := a.slice(2)
	var top := Node3D.new(); root.add_child(top); var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0.30, 0.36, 0.42); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.62, 0.66, 0.74); e.environment.ambient_light_energy = 0.55; e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC; top.add_child(e)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 32, 0); sun.light_energy = 1.15; sun.shadow_enabled = true; top.add_child(sun)
	var cam := Camera3D.new(); top.add_child(cam); cam.current = true; var size := root.size; var sheet := Image.create(size.x * jobs.size(), size.y * ids.size(), false, Image.FORMAT_RGB8)
	for r in ids.size():
		if not OS.has_environment("NHE"): Actor.lights[ids[r]] = null      # the fine mesh; NHE=1 shows the light one
		var x := Actor.make(ids[r]); top.add_child(x); x.process_mode = Node.PROCESS_MODE_DISABLED
		for c in jobs.size():
			var j := jobs[c].split(","); if not x.player.has_animation(j[1]): continue
			x.player.play(j[1]); x.player.seek(minf(float(j[2]), x.player.get_animation(j[1]).length - 0.01), true); x.player.pause(); x.skel.force_update_all_bone_transforms()
			var v := j[0].rstrip("0123456789-"); var turn := deg_to_rad(float(j[0].substr(v.length()))); var h := x.skel.global_transform * x.skel.get_bone_global_pose(x.skel.find_bone("head")).origin; var way := Vector3(sin(turn), 0.04, cos(turn)); var at := h + Vector3(0, 0.07, 0); var far := 1.05; cam.fov = 26
			if v == "nguoi": at = Vector3(h.x, h.y * 0.53, h.z); far = h.y * 2.9
			elif v == "goc": var u := maxf(x.skel.get_bone_global_rest(x.skel.find_bone("head")).origin.y, 1.6) * x.skel.global_transform.basis.y.length(); var wide_ := float(OS.get_environment("RONG")) if OS.has_environment("RONG") else 1.0; at = Vector3(0, u * 0.42 * wide_, 0); far = u * 3.6 * wide_      # a fixed frame, for falls and kneeling
			elif v == "tay": at = Vector3(h.x, h.y * 0.68, h.z); far = 2.1
			cam.look_at_from_position(at + way * far, at)
			for i in 2: await process_frame
			await RenderingServer.frame_post_draw; var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); sheet.blit_rect(im, Rect2i(Vector2i.ZERO, size), Vector2i(c * size.x, r * size.y))
		x.free()
	sheet.save_png(out); print("sheet ", out); quit()
