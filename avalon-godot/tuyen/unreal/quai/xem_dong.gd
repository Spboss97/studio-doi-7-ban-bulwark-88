extends SceneTree
## Moves of a skinned .glb as a sheet, one row a move.  godot --path GAME -s xem_dong.gd -- OUT.png A.glb idle walk ...
func _initialize() -> void: go()
func go() -> void:
	await process_frame; var args := OS.get_cmdline_user_args(); var P := 400; var moves := args.slice(2); var v := SubViewport.new(); v.size = Vector2i(P, P); v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var e := WorldEnvironment.new(); var q := Environment.new(); q.background_mode = Environment.BG_COLOR; q.background_color = Color("59616b"); q.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; q.ambient_light_color = Color("b8c4d8"); q.ambient_light_energy = .9; q.tonemap_mode = Environment.TONE_MAPPER_AGX; q.tonemap_exposure = 1.4; e.environment = q; v.add_child(e)
	var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-42, 55, 0); l.light_energy = 2.2; l.shadow_enabled = true; v.add_child(l); var cam := Camera3D.new(); cam.fov = 26; v.add_child(cam); cam.current = true
	var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_file(args[1], s); var n: Node3D = d.generate_scene(s); v.add_child(n); var p: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]; var m: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]; var box := m.mesh.get_aabb(); var big := maxf(box.size.z, box.size.x); var mid := box.get_center()
	var floor_ := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(9, 9); floor_.mesh = pl; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("6d6a60"); floor_.material_override = fm; v.add_child(floor_); var sheet := Image.create_empty(P * 6, P * moves.size(), false, Image.FORMAT_RGBA8)
	for r in moves.size():
		p.play(moves[r]); p.pause()
		for k in 6:
			p.seek(p.get_animation(moves[r]).length * [.0, .18, .36, .54, .72, .92][k], true); cam.look_at_from_position(mid + Vector3(.85, .25, .55).normalized() * big * 3.0, mid)
			for f in 4: await process_frame
			await RenderingServer.frame_post_draw; var im := v.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); sheet.blit_rect(im, Rect2i(0, 0, P, P), Vector2i(k * P, r * P))
	sheet.save_png(args[0]); print("sheet"); quit()
