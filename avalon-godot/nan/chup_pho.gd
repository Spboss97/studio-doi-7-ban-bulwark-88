extends SceneTree
## Pictures of a town or a city in the game: the square, a talk, the shop, the quests. CHUP="x DIR res://maps/tran-1.json CODE_WITH_SHOP CODE_WITH_QUEST" xvfb-run -a godot --fixed-fps 4 --path . -s nan/chup_pho.gd
func _initialize() -> void: _go.call_deferred()
func _w(s: float) -> void: root.disable_3d = true; await create_timer(s, true).timeout      # drawing is slow without a card: only when a picture is taken
func _shot(f: String) -> void:
	root.disable_3d = false; for i in 3: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(f); print("shot ", f)
func _go() -> void:
	root.size = Vector2i(1600, 900); var a := OS.get_environment("CHUP").split(" "); Land.file = a[2]; var k := a[2].get_file().get_basename(); var w: Node3D = load("res://main.tscn").instantiate(); root.add_child(w); current_scene = w; await _w(4.0)
	var d := a[1] + "/" + k; var way: Way = w.roads
	var by := func(code: String) -> Folk:
		var f: Folk = w.folk.filter(func(o): return o.person.get("code", "") == code)[0]; var p := Vector2(f.position.x, f.position.z)
		for i in 24: var q := p + Vector2.from_angle(PI / 2 + i * TAU / 24.0) * 1.2; if way.room(q) > 0.36: w.hero.place(Vector3(q.x, 0, q.y)); break
		return f
	by.call("khach_1"); await _w(3.0); await _shot(d + "-1.png")
	if a.size() < 5: quit(); return
	w.story.bag.goods["vp-dong_vang"] = 640; Called.now = "Minh"
	var f: Folk = by.call(a[3]); await _w(2.5); await _shot(d + "-2.png"); w.menu.open(f); await _w(1.2); await _shot(d + "-3.png"); w.menu.close(); w.story.shop.open(f.person, k); await _w(1.0); await _shot(d + "-4.png"); w.story.shop.close(); await _w(0.5)
	f = by.call(a[4]); for id in Errand.all(): if Errand.all()[id].map == k: w.errand.take(id)
	await _w(4.5); await _shot(d + "-5.png"); w.errand.journal(); await _w(0.8); await _shot(d + "-6.png"); quit()
