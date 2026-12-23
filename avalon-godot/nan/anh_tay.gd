extends SceneTree
## Many bodies on one sheet: at rest, drawing back, at the strike, and the strike of the second move. godot --path . --resolution 2400x1500 -s nan/anh_tay.gd -- FILE name[:move1:move2] ...
func _init() -> void: go()
func go() -> void:
	await process_frame
	var a := Array(OS.get_cmdline_user_args()); var file: String = a.pop_front(); var top := Node3D.new(); get_root().add_child(top); var W := 2.3; var H := 2.35
	var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(0.2, 0.23, 0.27); env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color(0.75, 0.8, 0.9); env.environment.ambient_light_energy = 0.7; top.add_child(env)
	var sun := DirectionalLight3D.new(); top.add_child(sun); sun.rotation = Vector3(-0.7, 0.5, 0)
	for i in a.size():
		var w: PackedStringArray = a[i].split(":"); var tall := 1.6
		for row in 4:
			var b := Actor.make(w[0]); top.add_child(b); b.steady(); b.set_process(false); await process_frame; b.tree.advance(0.02); tall = float(b.body.meta.get("tall", 1.6)) * b.size
			b.scale = Vector3.ONE * (1.6 / tall); b.position = Vector3(i * W, -row * H, 0); b.rotation.y = 0.45
			var l := Array(b.player.get_animation_list()); var one := w[1] if w.size() > 1 else "attack1" if "attack1" in l else "work" if "work" in l else "talk"; var two := w[2] if w.size() > 2 else "attack2" if "attack2" in l else "skill" if "skill" in l else "walk"
			var c: String = ["", one, one, two][row]; var t := 0.5
			if c: b.play(c)
			if c: t = b.mark_of(c) if b.mark_of(c) > 0 and b.mark_of(c) < b.length_of(c) else b.length_of(c) * 0.5; if row == 1: t *= 0.6
			for k in int(t * 60): b.tree.advance(1 / 60.0); b.skel.advance(1 / 60.0)
	var cam := Camera3D.new(); top.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 4 * H + 0.1; cam.position = Vector3((a.size() - 1) * W / 2, -1.5 * H + 0.95, 12); cam.current = true
	for i in 12: await process_frame
	get_root().get_texture().get_image().save_png(file); quit()
