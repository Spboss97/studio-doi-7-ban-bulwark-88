extends SceneTree
## The small pictures of the creatures that can hatch and of their eggs (Brood.picture), all on one sheet: godot --path . --resolution 224x224 -s nan/chup_thu.gd   -> nhan-vat/thu-hinh.res. To be made anew when one of the six kinds or the shells change.
func _init() -> void: _go()
func _go() -> void:
	await process_frame; var C := 112; var Pe: GDScript = load("res://scripts/pet.gd"); var Eg: GDScript = load("res://scripts/egg.gd"); var kinds: Array = Pe.KINDS; var im := Image.create_empty(12 * C, 11 * C, false, Image.FORMAT_RGBA8)
	var v := SubViewport.new(); v.size = Vector2i(320, 320); v.transparent_bg = true; v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_4X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
	var e := WorldEnvironment.new(); var q := Environment.new(); q.background_mode = Environment.BG_CLEAR_COLOR; q.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; q.ambient_light_color = Color("9fb0c8"); q.ambient_light_energy = 0.9; q.tonemap_mode = Environment.TONE_MAPPER_AGX; q.tonemap_exposure = 1.5; e.environment = q; v.add_child(e)
	for l_ in [[Vector3(-38, 32, 0), Color("ffe2bc"), 2.2], [Vector3(-20, -145, 0), Color("8fbcff"), 2.0]]: var l := DirectionalLight3D.new(); l.rotation_degrees = l_[0]; l.light_color = l_[1]; l.light_energy = l_[2]; v.add_child(l)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; v.add_child(cam); cam.current = true
	for i in 132:
		var k: String = kinds[i % 66 / 11]; var c := i % 11; var n: Node3D
		if i < 66:
			n = load("res://scripts/cast.gd").beast(k, c); v.add_child(n); n.rotation.y = 0.55; var t: float = float(n.body.meta.get("tall", 1.4)) * n.size; var W: float = {"soi": 1.9, "qua_sat": 2.2, "coc_dam": 1.6, "doi_do": 1.9, "dom_lua": 1.75, "nhen_dem": 1.9}[k]; var up := 0.0 if not k in ["qua_sat", "doi_do", "dom_lua"] else 0.45; cam.size = maxf(t * 1.12, W) * (1.35 if up == 0 else 1.7); cam.look_at_from_position(Vector3(0, t * 0.5 + 1.4 + up, 6), Vector3(0, t * 0.47 + up, 0))
		else: n = Eg.make(k, c, 0.5); v.add_child(n); var h: float = Eg.LOOK[k][1]; cam.size = h * 2.25; cam.look_at_from_position(Vector3(0, h + 1.0, 6), Vector3(0, h, 0))
		for f in 6: await process_frame
		await RenderingServer.frame_post_draw; var p := v.get_texture().get_image(); p.convert(Image.FORMAT_RGBA8); p = _fit(p); p.resize(C - 4, C - 4, Image.INTERPOLATE_LANCZOS); im.blit_rect(p, Rect2i(0, 0, C - 4, C - 4), Vector2i(i % 12 * C + 2, i / 12 * C + 2)); n.free()
	var t := PortableCompressedTexture2D.new(); t.keep_compressed_buffer = true; t.create_from_image(im, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.86); ResourceSaver.save(t, "res://nhan-vat/thu-hinh.res"); if OS.get_environment("CHUP"): im.save_png(OS.get_environment("CHUP"))
	quit()
## Cut to what is drawn, square, a little room round it.
func _fit(p: Image) -> Image:
	var a := Vector2i(p.get_width(), p.get_height()); var b := Vector2i.ZERO; for y in p.get_height(): for x in p.get_width(): if p.get_pixel(x, y).a > 0.25: a = a.min(Vector2i(x, y)); b = b.max(Vector2i(x, y))
	if b.x <= a.x: return p
	var n := maxi(b.x - a.x, b.y - a.y) + 9; var o := Image.create_empty(n, n, false, Image.FORMAT_RGBA8); var u := b - a + Vector2i.ONE; o.blit_rect(p, Rect2i(a, u), (Vector2i(n, n) - u) / 2); return o
