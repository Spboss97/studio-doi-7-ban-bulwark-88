extends Node3D
## Pictures of things. -- OUTFILE columns tall wide id[:forge] ...  (all in one picture, each in a field of tall x wide metres)
## -- icons DIR [id ...]: one small picture of each for the bag
var cam := Camera3D.new()

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); _light(); add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.make_current()
	if a[0] == "icons": await _icons(a[1], a.slice(2)); get_tree().quit(); return
	if a[0] == "sheet": _sheet(a[1], a[2]); get_tree().quit(); return
	if a[0] == "patch": _patch(a[1], a.slice(2)); get_tree().quit(); return
	if a[0] == "dress": await _dress(a[1], a.slice(2)); get_tree().quit(); return
	var cols := int(a[1]); var H := float(a[2]); var W := float(a[3]); var n := a.size() - 4; var rows := ceili(float(n) / cols)
	for i in n:
		var q := a[i + 4].split(":"); var t := Thing.make(q[0], int(q[1]) if q.size() > 1 else 0); var p := Node3D.new(); add_child(p); p.position = Vector3((i % cols - (cols - 1) / 2.0) * W, ((rows - 1) / 2.0 - i / cols) * H, 0); p.add_child(t); t.rotation = Vector3(0, deg_to_rad(float(q[2]) if q.size() > 2 else 66.0), 0); t.position = -(t.basis * t.middle())
	cam.position = Vector3(0, 0, 8); cam.size = rows * H; var tall := int(OS.get_environment("TALL")) if OS.get_environment("TALL") else 1000; get_window().size = Vector2i(int(tall * cols * W / (rows * H)), tall)
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()

func _icons(dir: String, ids: PackedStringArray) -> void:
	get_viewport().transparent_bg = true; get_window().size = Vector2i(192, 192); cam.position = Vector3(0, 0, 8)
	if ids.is_empty(): for f in DirAccess.get_files_at(Thing.DIR): if f.ends_with(".res"): ids.append(f.get_basename())
	for id in ids:
		var t := Thing.make(id, 1); add_child(t); if t.lamp: t.lamp.visible = false
		var k := id.left(3); var b := Basis.IDENTITY
		if k == "vk-": b = Basis(Vector3.BACK, -PI / 4 if not id.contains("cung_") else -PI / 4) * Basis(Vector3.UP, deg_to_rad(68 if not id.contains("cung_") else 90))
		else: b = Basis(Vector3.RIGHT, 0.22) * Basis(Vector3.UP, PI + 0.45 if id.contains("choang_") else float(t.body.meta.get("turn", 0.5)))
		t.basis = b; var box := AABB(); var first := true; var v: PackedVector3Array = t.look.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]; var cut := -0.25 if k == "vk-" and float(t.body.meta.get("root", 0)) > 0.75 else -99.0   # of a long pole only its head
		for i in range(0, v.size(), 3):
			if cut > -9 and v[i].y < 0.62 or id.contains("gang_") and not id.contains("phu") and v[i].x < 0: continue      # one glove is enough
			if first: box = AABB(b * v[i], Vector3.ZERO); first = false
			else: box = box.expand(b * v[i])
		t.position = -box.get_center(); cam.size = maxf(box.size.x, box.size.y) * 1.08
		for i in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_webp(dir + "/" + id + ".webp", true, 0.86); t.queue_free()
	print("icons ", ids.size())

## sheet DIR OUT.res: all the small pictures on one (Items.picture cuts them out again)
func _sheet(dir: String, out: String) -> void:
	var l := Items.pictured(); var C := Items.CELL; var im := Image.create_empty(Items.WIDE * C, ceili(float(l.size()) / Items.WIDE) * C, false, Image.FORMAT_RGBA8)
	for i in l.size(): var p := Image.load_from_file("%s/%s.webp" % [dir, l[i]]); p.convert(Image.FORMAT_RGBA8); p.resize(C - 4, C - 4, Image.INTERPOLATE_LANCZOS); im.blit_rect(p, Rect2i(0, 0, C - 4, C - 4), Vector2i(i % Items.WIDE * C + 2, i / Items.WIDE * C + 2))
	var t := PortableCompressedTexture2D.new(); t.keep_compressed_buffer = true; t.create_from_image(im, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.88); print("sheet ", im.get_size(), " ", error_string(ResourceSaver.save(t, out)))

## patch DIR id ...: only these pictures anew, on the sheet there is
func _patch(dir: String, ids: PackedStringArray) -> void:
	var l := Items.pictured(); var C := Items.CELL; var im: Image = load("res://vat-pham/hinh.res").get_image(); if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8); var tall := ceili(float(l.size()) / Items.WIDE) * C; if im.get_height() < tall: im.crop(im.get_width(), tall)
	for id in ids: var i := l.find(id); var p := Image.load_from_file("%s/%s.webp" % [dir, id]); p.convert(Image.FORMAT_RGBA8); p.resize(C - 4, C - 4, Image.INTERPOLATE_LANCZOS); im.blit_rect(p, Rect2i(0, 0, C - 4, C - 4), Vector2i(i % Items.WIDE * C + 2, i / Items.WIDE * C + 2))
	var t := PortableCompressedTexture2D.new(); t.keep_compressed_buffer = true; t.create_from_image(im, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.92); print("sheet ", im.get_size(), " ", l.size(), " ", error_string(ResourceSaver.save(t, "res://vat-pham/hinh.res")))

## dress OUT cols spec ... ; spec: weapon+helm+mail+...[/clip/share of the clip/turn/zoom/height]
func _dress(out: String, specs: PackedStringArray) -> void:
	var cols := int(specs[0]); specs = specs.slice(1); var n := specs.size(); var rows := ceili(float(n) / cols); var W := 1.35; var H := 2.35; var i := 0
	for s in specs:
		var q := s.split("/"); var z := float(q[4]) if q.size() > 4 else 1.0; var p := Node3D.new(); add_child(p); p.position = Vector3((i % cols - (cols - 1) / 2.0) * W, ((rows - 1) / 2.0 - i / cols) * H, 0); p.scale = Vector3.ONE * z; var c := Actor.make("cai"); Gear.own(c, not "kiem_muoi" in s); c.tempo = 1.0; c.position.y = -(float(q[5]) if q.size() > 5 else 1.0); p.add_child(c); c.rotation.y = deg_to_rad(float(q[3]) if q.size() > 3 else 20.0); Gear.fit(c, q[0].split("+", false))
		if q.size() > 1 and q[1] != "": c.hold(q[1], 0.01); c.set_meta("at", float(q[2]) if q.size() > 2 else 0.3); c.set_meta("clip", q[1])
		c.set_process(false); i += 1
	cam.position = Vector3(0, 0, 8); cam.size = rows * H; var tall := int(OS.get_environment("TALL")) if OS.get_environment("TALL") else 1000; get_window().size = Vector2i(int(tall * cols * W / (rows * H)), tall); await get_tree().process_frame
	for p in get_children(): for c in p.get_children(): if c is Actor:
		c.live(0.01); var clip: String = c.clip(c.get_meta("clip", "idle")); _shooting(c, clip); c.tree.set("parameters/hold/blend_amount", 1.0); c.tree.tree_root.get_node("still").animation = clip; c.tree.set("parameters/still_seek/seek_request", c.player.get_animation(clip).length * float(c.get_meta("at", 0.3))); c.tree.advance(0.0); c.tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	RenderingServer.render_loop_enabled = false      # cloth comes to rest unseen
	for k in 60: await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for k in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out)

func _shooting(c: Actor, clip: String) -> void:
	if c.get_meta("clip", "idle") in ["shoot", "shoot2", "volley"]: c.acting = c.get_meta("clip"); c.act_t = c.player.get_animation(clip).length * float(c.get_meta("at"))

func _light() -> void:
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("2b3138"); v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color("6b85a0"); sm.sky_horizon_color = Color("d4c8b4"); sm.ground_bottom_color = Color("2a2724"); sm.ground_horizon_color = Color("8b7f70"); sky.sky_material = sm; v.sky = sky; v.ambient_light_energy = 0.9; v.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.3; v.glow_enabled = true; v.glow_intensity = 0.5; e.environment = v; add_child(e)
	for q in [[Vector3(-38, 38, 0), Color("ffe3bd"), 2.0], [Vector3(-20, -145, 0), Color("9cc4ff"), 1.9], [Vector3(-10, -60, 0), Color("a8b8d0"), 0.5]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; add_child(l)
