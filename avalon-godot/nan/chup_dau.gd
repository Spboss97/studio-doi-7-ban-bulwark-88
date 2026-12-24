extends SceneTree
## His head for the map: godot --path . --resolution 256x256 -s nan/chup_dau.gd -- cai hinh/cai-dau.png (needs a screen). Again whenever his face changes.
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); Actor.frugal = false; root.transparent_bg = true; var x := Actor.make(a[0]); root.add_child(x); x.next_blink = 99; x.next_gaze = 99
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.85, 0.88, 1.0); e.environment.ambient_light_energy = 0.5; e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC; root.add_child(e)
	var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-30, 32, 0); s.light_energy = 1.1; root.add_child(s)
	for i in 6: await process_frame
	var h := (x.skel.global_transform * x.skel.get_bone_global_pose(x.skel.find_bone("head"))).origin + Vector3(0, 0.09, 0); var c := Camera3D.new(); root.add_child(c); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = 0.40; c.look_at_from_position(h + Vector3(0.12, 0.04, 2), h); c.current = true
	for i in 5: await process_frame
	await RenderingServer.frame_post_draw; var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); im.resize(128, 128, Image.INTERPOLATE_LANCZOS)
	for j in 128: for i in 128: var d := Vector2(i - 63.5, j - 63.5).length(); if d > 62.0: var q := im.get_pixel(i, j); q.a *= clampf(64.0 - d, 0.0, 1.0); im.set_pixel(i, j, q)
	im.save_png(a[1]); quit()
