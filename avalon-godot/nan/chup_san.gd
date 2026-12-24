extends SceneTree
## Pictures of the safe yards: MAN="c01-m03" RA=/thu/muc godot --path . -s nan/chup_san.gd
func _init() -> void: go()
func go() -> void:
	await process_frame
	var L: Script = load("res://scripts/land.gd")
	for m in OS.get_environment("MAN").split(" ", false):
		L.set("file", "res://maps/%s.json" % m); change_scene_to_file("res://main.tscn"); for i in 5: await process_frame
		var w: Node = current_scene; var n := 0
		for y: Yard in w.smithy.yards:
			var cam := Camera3D.new(); w.add_child(cam); var o := Vector3(y.c.x, Land.h(y.c.x, y.c.y), y.c.y); w.hero.global_position = o + Vector3(0.4, 0.2, 1.2)
			for v: Array in [[Vector3(0, 7.5, 8.5), 45.0, "a"], [Vector3(5.5, 3.0, 6.5), 50.0, "b"]]:
				cam.position = o + v[0]; cam.fov = v[1]; cam.look_at(o + Vector3(0, 0.5, 0)); cam.make_current(); for i in 12:
					cam.make_current(); for l in root.find_children("*", "CanvasLayer", true, false): l.visible = false
					paused = false; await process_frame
				await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s_%d%s.png" % [OS.get_environment("RA"), m, n, v[2]])
			n += 1
	quit()
