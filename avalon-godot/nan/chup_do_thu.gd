extends SceneTree
## Pictures of the gear of the creatures. Without anything: the sheet of small pictures, nhan-vat/thu-do-hinh.res. CHUP=DIR: each kind in each of the four sets (NHUNG="soi" only these, DONG=run CLAN=3).
func _init() -> void: _go()
func _go() -> void:
	await process_frame; var Ta: GDScript = load("res://scripts/tack.gd"); var dir := OS.get_environment("CHUP"); var v := SubViewport.new(); v.size = Vector2i(480, 420) if dir else Vector2i(320, 320); v.transparent_bg = dir == ""; v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var e := WorldEnvironment.new(); var q := Environment.new(); q.background_mode = Environment.BG_COLOR if dir else Environment.BG_CLEAR_COLOR; q.background_color = Color("6a7684"); q.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; q.ambient_light_color = Color("9fb0c8"); q.ambient_light_energy = 0.9; q.tonemap_mode = Environment.TONE_MAPPER_AGX; q.tonemap_exposure = 1.5; e.environment = q; v.add_child(e)
	for l_ in [[Vector3(-38, 32, 0), Color("ffe2bc"), 2.2], [Vector3(-20, -145, 0), Color("8fbcff"), 2.0]]: var l := DirectionalLight3D.new(); l.rotation_degrees = l_[0]; l.light_color = l_[1]; l.light_energy = l_[2]; v.add_child(l)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; v.add_child(cam); cam.current = true
	if dir:
		var some := OS.get_environment("NHUNG").split(" ", false); var move := OS.get_environment("DONG"); var clan := int(OS.get_environment("CLAN")); var sets := [["da", "vai", "go"], ["gai", "da", "lua"], ["chuong", "vay", "trang"], ["rong", "vua", "sao"]]
		for k: String in load("res://scripts/pet.gd").KINDS:
			if some and not k in some: continue
			var im := Image.create_empty(480 * 4, 420 * 2, false, Image.FORMAT_RGBA8)
			for i in 4:
				var a: Node3D = load("res://scripts/cast.gd").beast(k, clan); v.add_child(a); Ta.dress(a, {"co": "yp-co_" + sets[i][0], "lung": "yp-lung_" + sets[i][1], "bua": "yp-bua_" + sets[i][2]}); if move: a.pace = a.speed_of(move) if move in ["walk", "run"] else 0.0; if not move in ["walk", "run"]: a.play(move)
				for turn in 2:
					a.rotation.y = [0.75, 2.2][turn]; var t: float = float(a.body.meta.get("tall", 1.4)) * a.size; var up: float = {"qua_sat": .5, "doi_do": .55, "dom_lua": .35}.get(k, 0.0); var w: float = {"soi": 1.45, "qua_sat": 1.15, "coc_dam": 1.15, "doi_do": .95, "dom_lua": 1.15, "nhen_dem": 1.35}[k] * a.size; cam.size = w; cam.look_at_from_position(Vector3(0, t * .5 + up + 2.2, 6), Vector3(0, t * .5 + up, 0))
					for f in 9: await process_frame
					await RenderingServer.frame_post_draw; var p := v.get_texture().get_image(); p.convert(Image.FORMAT_RGBA8); im.blit_rect(p, Rect2i(0, 0, 480, 420), Vector2i(i * 480, turn * 420))
				a.free()
			im.save_png(dir + "/do-%s.png" % k); print("shot ", k)
		quit(); return
	var sheet := Image.create_empty(4 * 112, 3 * 112, false, Image.FORMAT_RGBA8); var n := 0
	for id: String in Ta.ALL:
		var g := MeshInstance3D.new(); var b: Resource = load("res://vat-pham/%s.res" % id); g.mesh = b.mesh; g.material_override = load("res://scripts/thing.gd").paint(b, 1.4); v.add_child(g); g.rotation = Vector3(.42, .75, 0) if not "bua" in id else Vector3(.1, .25, 0); cam.size = .56; cam.look_at_from_position(Vector3(0, 0, 3), Vector3.ZERO)
		for f in 5: await process_frame
		await RenderingServer.frame_post_draw; var p := v.get_texture().get_image(); p.convert(Image.FORMAT_RGBA8); p = p.get_region(p.get_used_rect()); var s := maxi(p.get_width(), p.get_height()) + 6; var o := Image.create_empty(s, s, false, Image.FORMAT_RGBA8); o.blit_rect(p, Rect2i(Vector2i.ZERO, p.get_size()), (Vector2i(s, s) - p.get_size()) / 2); o.resize(108, 108, Image.INTERPOLATE_LANCZOS); sheet.blit_rect(o, Rect2i(0, 0, 108, 108), Vector2i(n % 4 * 112 + 2, n / 4 * 112 + 2)); n += 1; g.free()
	var t := PortableCompressedTexture2D.new(); t.keep_compressed_buffer = true; t.create_from_image(sheet, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.9); ResourceSaver.save(t, "res://nhan-vat/thu-do-hinh.res"); if OS.get_environment("XEM"): sheet.save_png(OS.get_environment("XEM"))
	quit()
