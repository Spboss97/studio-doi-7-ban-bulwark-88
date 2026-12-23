extends Node3D
## Takes pictures of bodies for checking. -- OUTFILE id[:variant] move time[,time..] angle distance height [id ...]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var i := 0; _light()
	var cam := Camera3D.new(); add_child(cam); cam.fov = 26; cam.make_current()
	while i + 6 < a.size():
		var file := a[i]; var who := a[i + 1].split(":"); var act := Actor.make(who[0], int(who[1]) if who.size() > 1 else -1); add_child(act); var mv := a[i + 2]; act.tempo = 1.0; act.rng.seed = 5; act.next_blink = 99; act.next_gaze = 99
		act.tree.active = false; act.player.play(mv if act.player.has_animation(mv) else "idle"); act.player.speed_scale = 0
		var ang := deg_to_rad(float(a[i + 4])); var dist := float(a[i + 5]); var hh := float(a[i + 6]); cam.look_at_from_position(Vector3(sin(ang) * dist, hh + dist * 0.10, cos(ang) * dist), Vector3(0, hh, 0)); var n := 0
		for t in a[i + 3].split(","):
			for k in 5: act.player.seek(act.player.current_animation_length * float(t), true); await get_tree().process_frame
			await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.save_png(file + ("-%d" % n if a[i + 3].contains(",") else "") + ".png"); n += 1
		act.queue_free(); await get_tree().process_frame; i += 7
	get_tree().quit()

func _light() -> void:
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("2b3138"); v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color("5b7590"); sm.sky_horizon_color = Color("c4b8a4"); sm.ground_bottom_color = Color("2a2724"); sm.ground_horizon_color = Color("8b7f70"); sky.sky_material = sm; v.sky = sky; v.ambient_light_energy = 0.75; v.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.25; v.glow_enabled = true; v.glow_intensity = 0.5; v.ssao_enabled = true; v.ssao_radius = 0.35; v.ssao_intensity = 1.6; e.environment = v; add_child(e)
	for q in [[Vector3(-38, 38, 0), Color("ffe3bd"), 1.8, true], [Vector3(-20, -145, 0), Color("9cc4ff"), 1.9, false], [Vector3(-10, -60, 0), Color("a8b8d0"), 0.35, false]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; l.shadow_enabled = q[3]; l.directional_shadow_max_distance = 12; l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; add_child(l)
	var g := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 1.4; c.bottom_radius = 1.45; c.height = 0.08; c.radial_segments = 64; g.mesh = c; g.position.y = -0.04; var m := StandardMaterial3D.new(); m.albedo_color = Color("4a4a4a"); m.roughness = 0.9; g.material_override = m; add_child(g)
