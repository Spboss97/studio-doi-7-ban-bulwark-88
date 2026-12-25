extends SceneTree
## A sheet of a .glb from six sides and near.  godot --path GAME -s xem_glb.gd -- OUT.png A.glb [B.glb ...] [near=.35]   (one row each: four sides, from above, the head)
func _initialize() -> void: go()
func go() -> void:
	await process_frame; var args := OS.get_cmdline_user_args(); var files := Array(args.slice(1)).filter(func(a): return a.ends_with(".glb")); var P := 640
	var v := SubViewport.new(); v.size = Vector2i(P, P); v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var e := WorldEnvironment.new(); var q := Environment.new(); q.background_mode = Environment.BG_COLOR; q.background_color = Color("59616b"); q.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; q.ambient_light_color = Color("b8c4d8"); q.ambient_light_energy = .8; q.tonemap_mode = Environment.TONE_MAPPER_AGX; q.tonemap_exposure = 1.4; q.ssao_enabled = true; e.environment = q; v.add_child(e)
	for l_ in [[Vector3(-42, 35, 0), Color("fff0d8"), 2.4, true], [Vector3(-15, -150, 0), Color("a8ccff"), 1.6, false]]: var l := DirectionalLight3D.new(); l.rotation_degrees = l_[0]; l.light_color = l_[1]; l.light_energy = l_[2]; l.shadow_enabled = l_[3]; v.add_child(l)
	var cam := Camera3D.new(); cam.fov = 24; v.add_child(cam); cam.current = true; var sheet := Image.create_empty(P * 6, P * files.size(), false, Image.FORMAT_RGBA8)
	for r in files.size():
		var d := GLTFDocument.new(); var s := GLTFState.new(); print(files[r], " ", d.append_from_file(files[r], s)); var n: Node3D = d.generate_scene(s); v.add_child(n); var box := AABB(); var tris := 0
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): box = m.mesh.get_aabb() if box.size == Vector3.ZERO else box.merge(m.mesh.get_aabb()); tris += m.mesh.get_faces().size() / 3
		print(box, " triangles ", tris); var big := maxf(box.size.x, maxf(box.size.y, box.size.z)); var mid := box.get_center(); var head := Vector3(mid.x, box.position.y + box.size.y * .62, box.end.z - box.size.z * .16)
		for k in 6:
			var at: Vector3 = [Vector3(.15, .12, 1), Vector3(1, .12, .1), Vector3(.5, .2, .85), Vector3(-.3, .2, -.95), Vector3(.35, .9, .3), Vector3(.75, .15, .65)][k].normalized(); var to: Vector3 = head if k == 5 else mid; cam.look_at_from_position(to + at * big * (1.15 if k == 5 else 2.7), to)
			for f in 5: await process_frame
			await RenderingServer.frame_post_draw; var im := v.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); sheet.blit_rect(im, Rect2i(0, 0, P, P), Vector2i(k * P, r * P))
		n.free()
	sheet.save_png(args[0]); quit()
