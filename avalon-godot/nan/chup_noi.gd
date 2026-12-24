extends SceneTree
## Pictures of a talk: one who asks and is answered, Cai's own line, a word in passing, somebody with a line to tell. CHUP="x DIR res://maps/tran-1.json CODE [a|b|c|d]" xvfb-run -a godot --fixed-fps 10 --path . -s nan/chup_noi.gd
const SHORT := "Cai: Ta thề."; const MID := "Anh gầy đi nửa đốt tay rồi đấy. Đường xa mà ăn uống thế à?"; const LONG := "Cai... cháu về rồi. Cháu không nhớ ta sao? Ta cũng chỉ còn nhớ được cái tên ấy thôi. Đây từng là Làng Tro. Bè lũ Quạ đốt làng đúng đêm quả chuông làng im bặt. Lửa cháy đỏ tới tận bờ biển."      # a word, a line half written and whole, the longest of the towns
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
	w.menu.open(f)
	if a.size() < 5: await _w(1.0); await _shot(a[1] + "/noi-1.png")
	for q in [["a", SHORT, 3.0], ["b", MID, 1.3], ["c", MID, 9.0], ["d", LONG, 2.0]].filter(func(o): return a.size() < 5 or o[0] in a[4]):
		w.menu.say([q[1]], w.menu.close); if q[0] == "d": w.menu.speech.finish()
		await _w(q[2]); await _shot(a[1] + "/noi-%s.png" % q[0]); w.menu.speech.finish()
	quit()
