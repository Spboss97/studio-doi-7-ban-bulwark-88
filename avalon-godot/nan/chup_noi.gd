extends SceneTree
## Pictures of a talk: one who asks and is answered, Cai's own line, a word in passing, somebody with a line to tell. CHUP="x DIR res://maps/tran-1.json CODE" xvfb-run -a godot --fixed-fps 10 --path . -s nan/chup_noi.gd
func _initialize() -> void: _go.call_deferred()
func _w(s: float) -> void: root.disable_3d = true; await create_timer(s, true).timeout      # drawing is slow without a card: only when a picture is taken
func _shot(f: String) -> void:
	root.disable_3d = false; for i in 3: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(f); print("shot ", f)
func _go() -> void:
	root.size = Vector2i(1600, 900); var a := OS.get_environment("CHUP").split(" "); Land.file = a[2]; var w: Node3D = load("res://main.tscn").instantiate(); root.add_child(w); current_scene = w; await _w(3.0); Called.now = "Minh"; var way: Way = w.roads
	var f: Folk = w.folk.filter(func(o): return o.person.get("code", o.id) == a[3])[0]; var p := Vector2(f.position.x, f.position.z)
	for i in 24: var q := p + Vector2.from_angle(PI / 2 + i * TAU / 24.0) * 1.2; if way.room(q) > 0.36: w.hero.place(Vector3(q.x, 0, q.y)); break
	await _w(2.0)
	if f.person: w.menu.open(f); await _w(0.9); await _shot(a[1] + "/noi-1.png"); await _w(4.0); await _shot(a[1] + "/noi-2.png"); w.menu.say(["Cai: Ta không nhớ mình là ai. Chỉ nhớ có tiếng một cô bé đếm chuông, đến chín thì ngừng."], w.menu.close); await _w(4.0); await _shot(a[1] + "/noi-3.png"); w.menu.close(); await _w(0.5); w.aside("Cai: Lại một quả chuông không có lưỡi."); await _w(2.0); await _shot(a[1] + "/noi-4.png")
	else: w.near_one = f; w.talk(); await _w(4.0); await _shot(a[1] + "/noi-5.png")
	quit()
