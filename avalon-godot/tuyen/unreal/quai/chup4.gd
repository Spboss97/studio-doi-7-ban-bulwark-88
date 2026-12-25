extends SceneTree
## Four pictures of a creature standing at rest, framed as Pixal3D wants them (20 degrees, its longest side 1/1.1 of the picture), on nothing.
## godot --path GAME -s chup4.gd -- OUT_DIR soi:0 coc_dam:3   (kind:clan)   also writes OUT_DIR/<kind>-<clan>.json: middle and size of the box
func _initialize() -> void: go()
func go() -> void:
	await process_frame; var args := OS.get_cmdline_user_args(); var dir := args[0]; DirAccess.make_dir_recursive_absolute(dir)
	var v := SubViewport.new(); v.size = Vector2i(1024, 1024); v.transparent_bg = true; v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var e := WorldEnvironment.new(); var q := Environment.new(); q.background_mode = Environment.BG_CLEAR_COLOR; q.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; q.ambient_light_color = Color("dfe4ee"); q.ambient_light_energy = 1.1; q.tonemap_mode = Environment.TONE_MAPPER_AGX; q.tonemap_exposure = 1.5; e.environment = q; v.add_child(e)
	var cam := Camera3D.new(); cam.fov = 20.0; v.add_child(cam); cam.current = true; var sun := DirectionalLight3D.new(); sun.light_energy = 1.3; cam.add_child(sun); sun.rotation_degrees = Vector3(-35, 25, 0)
	for a in args.slice(1):
		var kind := a.get_slice(":", 0); var clan := int(a.get_slice(":", 1)); var c: Node3D = load("res://scripts/cast.gd").beast(kind, clan); v.add_child(c); await process_frame
		c.set_process(false); c.tree.active = false; c.player.active = false
		for m in c.skel.get_children(): if m is SkeletonModifier3D: m.active = false
		c.skel.reset_bone_poses(); c.rotation = Vector3.ZERO; var box: AABB = c.body.mesh.get_aabb(); var mid := box.get_center(); var big := maxf(box.size.x, maxf(box.size.y, box.size.z)); var s: float = c.size; var far := 1.1 * .5 / tan(deg_to_rad(10.0)) * big * s
		for k in 4:
			var t := k * PI / 2; cam.look_at_from_position(mid * s + Vector3(sin(t), 0, cos(t)) * far, mid * s)
			for f in 6: await process_frame
			c.skel.reset_bone_poses(); await process_frame; await RenderingServer.frame_post_draw
			v.get_texture().get_image().save_png("%s/%s-%d-%s.png" % [dir, kind, clan, ["front", "left", "back", "right"][k]])
		var j := FileAccess.open("%s/%s-%d.json" % [dir, kind, clan], FileAccess.WRITE); j.store_string(JSON.stringify({"mid": [mid.x, mid.y, mid.z], "big": big, "size": s, "tall": c.body.meta.get("tall", 0), "moves": Array(c.body.moves.get_animation_list()), "bones": Array(c.body.bones)})); j.close(); print("shot ", a, " ", box.size, " x", s); c.free()
	quit()
