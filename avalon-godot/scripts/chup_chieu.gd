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
		var more := []; if get_node_or_null("phu"): get_node("phu").free()
		if n[0] == "phu":      # phu:chapter:skill
			var c := int(n[1]); var act := "attack%d" % (int(n[2]) + 1); var r := Actor.make("phu_%02d" % c); r.name = "phu"; add_child(r); from = Vector3(-2.6, 0, 0.4); to = Vector3(1.6, 0, -0.2); hero.position = to; r.position = from; r.rotation.y = Fx.yaw(to - from) + (PI / 2 if c == 3 and n[2] == "2" else 0.0); var wn: float = Rival.WHO[c - 1][3]; var rate := clampf(r.mark_of(act) / wn, 0.45, 2.2); wn = r.mark_of(act) / rate; var bs := []; var an := r.player.get_animation(act)
			for z in ["strike", "strike2", "strike3", "strike4"]: if an.has_marker(z): bs.append(an.get_marker_time(z) / rate)
			more = Feats.whole(c, int(n[2]), from, to, wn, bs); s = more.pop_front()[1]; r.set_process(false); r.tree.active = false; r.player.play(act); r.player.seek(minf(float(q[1]) * rate, an.length - 0.02), true); r.player.pause()
		if n[0] == "vua":      # vua:decree[:rage] of the Nameless King
			var act: String = King.MOVE.get(n[1], n[1]); var r := Actor.make(King.shape_for(2 if n[1] == "day" and float(q[1]) >= 2.85 else int(King.DECREES.get(n[1], [0, 0, 0, 1])[3]))); r.name = "phu"; add_child(r); from = Vector3(-3.0, 0, 0.6); to = Vector3(1.6, 0, -0.3); if n[1] in ["vanh", "dam", "tuoc", "goi", "luong"]: from.x = -4.6; to.x = 1.0
			hero.position = to; r.position = from; r.rotation.y = Fx.yaw(to - from); if n[1] == "roi": var kk := King.new(); kk.sky = float(q[1]); r.position.y = kk.height(); kk.free()
			var bs := []; var an := r.player.get_animation(act)
			for z in ["strike", "strike2", "strike3", "strike4"]: if an.has_marker(z): bs.append(an.get_marker_time(z))
			more = [[0.0, Spells.king(n[1], from, to)]] if King.MOVE.has(n[1]) else Decree.all_of(n[1], from, to, bs, int(n[2]) if n.size() > 2 else 0); s = Spells.new(); r.set_process(false); r.tree.active = false; r.player.play(act); r.player.seek(minf(float(q[1]), an.length - 0.02), true); r.player.pause()
		for z in more: z[1].stay = true; add_child(z[1]); z[1].scrub(float(q[1]) - float(z[0])); z[1].set_process(false)
		match n[0]:
			"phu", "vua": pass
			"mob": s = Spells.mob(n[1], from, to, Color(Spells.CLANS[int(n[2])]) if n.size() > 2 else Color.WHITE)
			"king":      # his own body, in the move that belongs to the spell
				from -= Vector3(2.6, 0, 0); s = Spells.king(n[1], from, to); var c := Spells.THRONES.find_custom(func(l): return n[1] in l); var k: int = Spells.THRONES[c].find(n[1]); var id := "trum_gac" if c == 10 else "trum_%02d" % (c + 1); if k > 3 and ResourceLoader.exists(Actor.DIR + id + "_2.res"): id += "_2"
				if ResourceLoader.exists(Actor.DIR + id + ".res"):
					foe.visible = false; var r := Actor.make(id); r.name = "phu"; add_child(r); r.position = from; r.rotation.y = Fx.yaw(to - from); if k > 3: Foe.enraged(r, c + 1)
					var act := "great%d" % (k + 1) if r.player.has_animation("great%d" % (k + 1)) else "attack%d" % (k % 2 + 1)
					r.set_process(false); r.tree.active = false; r.player.play(act); r.player.seek(minf(float(q[1]) * clampf(r.mark_of(act) / Spells.W, 0.35, 1.8), r.player.get_animation(act).length - 0.02), true); r.player.pause()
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
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); sheet.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(i % cols * w, i / cols * im.get_height())); s.queue_free(); for z in more: z[1].queue_free()
	sheet.save_png(a[0]); get_tree().quit()
