extends Node3D
## Photographs skills: godot res://chup_chieu.tscn -- OUT cols wide "mob:rend[:clan]@0.7" "king:throne@1.6" "counter:3@.9" "bell:7@.3" "finish:nang:lua@.1" "spark:bang@.05" ...
var cam := Camera3D.new(); var env := Environment.new()

func _ready() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var cols := int(a[1]); var wide := float(a[2]); var list := a.slice(3); var we := WorldEnvironment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("1a2126"); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("7f90a8"); env.ambient_light_energy = 0.55; env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.12; env.tonemap_white = 5.0; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; env.glow_enabled = true; env.glow_intensity = 0.5; env.glow_bloom = 0.0; env.glow_hdr_threshold = 1.1; we.environment = env; add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation = Vector3(-0.9, 0.6, 0); sun.light_energy = 0.8; sun.light_color = Color("dfe6ff"); sun.shadow_enabled = true; add_child(sun); var f := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 60); f.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("4a4a42"); fm.roughness = 0.95; f.material_override = fm; add_child(f)
	var w := int(OS.get_environment("WIDE")) if OS.get_environment("WIDE") else 520; get_window().size = Vector2i(w, int(w * 0.72)); add_child(cam); cam.current = true; cam.fov = 38; var rows := ceili(float(list.size()) / cols); var sheet := Image.create(w * cols, get_window().size.y * rows, false, Image.FORMAT_RGB8); var hero := Actor.make("cai"); add_child(hero); Gear.fit(hero, ["vk-thuong_cu"]); var foe := Actor.make("soi", 3); add_child(foe)
	for i in list.size():
		var q := list[i].split("@"); var n := q[0].split(":"); var from := Vector3(-1.9, 0, 0.4); var to := Vector3(1.5, 0, -0.2); var s: Spells; hero.position = to; foe.position = from; foe.visible = n[0] in ["mob", "king", "counter", "clan"]; hero.rotation.y = -PI / 2
		match n[0]:
			"mob": s = Spells.mob(n[1], from, to, Color(Spells.CLANS[int(n[2])]) if n.size() > 2 else Color.WHITE)
			"king": s = Spells.king(n[1], from - Vector3(1.5, 0, 0), to)
			"counter": s = Spells.counter(int(n[1]), from, to)
			"clan": s = Spells.clan(int(n[1]), from, to)
			"bell": hero.position = Vector3.ZERO; s = Spells.bell(Vector3.ZERO, int(n[1]))
			"finish": hero.position = from; hero.rotation.y = PI / 2; s = Spells.finish(n[1], n[2], from, PI / 2)
			"bolt": hero.position = from; hero.rotation.y = PI / 2; s = Spells.bolt(n[1], n[2], from + Vector3(0, 1.3, 0), PI / 2, int(n[3]) if n.size() > 3 else 1, 0.5)
			"spark": s = Spells.spark(Vector3(0.6, 1.1, 0), n[1])
			"dash": hero.position = Vector3(1.0, 0, 0); s = Spells.dash(from + Vector3(0.6, 0, 0), PI / 2)
			"drink": hero.position = Vector3.ZERO; s = Spells.drink(Vector3.ZERO)
			_: s = Spells.shine(Vector3.ZERO, Color(n[1])); hero.position = Vector3(1.4, 0, 0)
		s.stay = true; add_child(s); foe.rotation.y = Fx.yaw(to - from); cam.position = Vector3(0, wide * 0.78, wide * 1.02); cam.look_at(Vector3(0.1, 0.55, 0)); s.scrub(float(q[1])); s.set_process(false)
		for k in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); sheet.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(i % cols * w, i / cols * im.get_height())); s.queue_free()
	sheet.save_png(a[0]); get_tree().quit()
