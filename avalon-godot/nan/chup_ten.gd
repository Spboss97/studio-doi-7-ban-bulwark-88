extends SceneTree
## Mari asks his name: the question, a name written, her answer, the map (M). CHUP="x DIR res://maps/mo-dau-song-ru.json NAME" xvfb-run -a godot --fixed-fps 4 --path . -s nan/chup_ten.gd
func _initialize() -> void: _go.call_deferred()
func _w(s: float) -> void: root.disable_3d = true; await create_timer(s, true).timeout      # drawing is slow without a card: only when a picture is taken
func _shot(f: String) -> void:
	root.disable_3d = false; for i in 3: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(f); print("shot ", f)
func _go() -> void:
	root.size = Vector2i(1600, 900); var a := OS.get_environment("CHUP").split(" "); Land.file = a[2]; var k := a[2].get_file().get_basename(); var w: Node3D = load("res://main.tscn").instantiate(); root.add_child(w); current_scene = w; await _w(4.0)
	var f: Folk = w.folk.filter(func(o): return o.id == "mari")[0]; w.hero.place(f.global_position + Vector3(0.5, 0, 1.2), PI); w.set_process(false); w.near_one = f; w.set_process(true); await _w(0.4)
	Called.now = ""; for i in 3: w.near_one = f; w.talk()
	await _w(0.8); await _shot(a[1] + "/ten-1.png")
	while not Called.me: w.near_one = f; w.talk()
	Called.me.field.text = a[3]; Called.me.field.text_changed.emit(a[3]); await _w(0.4); await _shot(a[1] + "/ten-2.png"); Called.me.accept(); await _w(0.5); await _shot(a[1] + "/ten-3.png"); quit()
