extends SceneTree
## Pictures of the first menu: godot --path . -s nan/chup_menu.gd -- OUT.png [chapter, from 0]
func _init() -> void: _go()
func _go() -> void:      # CHUP="OUT.png 0"
	await process_frame; change_scene_to_file("res://menu.tscn"); for i in 5: await process_frame
	var a := OS.get_environment("CHUP").split(" "); if a.size() > 1 and current_scene.has_method("show_land"): current_scene.show_land(int(a[1]))
	for i in 5: await process_frame
	root.get_texture().get_image().save_png(a[0]); quit()
