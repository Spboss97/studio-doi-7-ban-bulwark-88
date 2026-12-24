extends SceneTree
## How a boss comes in, as pictures: CHUP="DIR CHAPTER,CHAPTER" xvfb-run -a godot --fixed-fps 12 --path . -s nan/chup_vao.gd -- vao res://maps/c03-m01.json ; headless it only tests
const AT := [1.4, 2.5, 3.3, 4.9, 7.2]
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	root.size = Vector2i(960, 540); var a := OS.get_environment("CHUP").split(" "); var w: Node3D = load("res://main.tscn").instantiate(); root.add_child(w); current_scene = w; for i in 25: await process_frame
	var h: Hero = w.hero; var way: Way = w.roads; var bad := []; Spells.peace = false; h.safe = 999
	for c in a[1].split(","):
		var at := Vector2.ZERO; var most := -1.0      # the widest place of the map
		for x in range(-14, 15): for z in range(-7, 8): var r := way.room(Vector2(x, z)) - Vector2(x, z).length() * 0.02; if r > most: most = r; at = Vector2(x, z)
		var f := Foe.make(int(c), at, h, w.herd); w.story.add_child(f); w.story.foes.append(f); h.place(Vector3(at.x + 1.5, 0, at.y + 5.0)); var i := 0; await process_frame; await process_frame; await physics_frame; await physics_frame
		if w.film == null: bad.append(c + ": nothing begins"); continue
		var e: Entrance = w.film
		while is_instance_valid(e) and not e.over:
			if i < AT.size() and e.t >= AT[i] and DisplayServer.get_name() != "headless": await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/vao-%02d-%d.png" % [a[0], f.throne, i]); i += 1
			await process_frame
		if not f.awake or h.busy or f.body.position != Vector3.ZERO or not f.body.visible or w.cam.fov != 32 or Spells.peace: bad.append("%s: %s" % [c, [f.awake, h.busy, f.body.position, f.body.visible, w.cam.fov]])
		f.calm(); f._wake(); if w.film: bad.append(c + ": it begins again"); w.film.finish()
		print("vao ", c, " ", f.name, " tall ", f.tall, " wide ", f.wide); w.story.foes.erase(f); f.queue_free(); for k in 6: await process_frame
	print("VAO ", "OK" if bad.is_empty() else bad); quit()
