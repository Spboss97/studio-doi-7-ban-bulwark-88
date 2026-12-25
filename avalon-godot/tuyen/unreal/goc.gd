extends SceneTree
## The same views in the game as dung_ban.py takes in Unreal, and how many frames a second. godot --path GAME --resolution 1920x1080 -s goc.gd -- choi res://maps/X.json goc=DIR/goc out=DIR   (without .json: the game takes any argument that ends so for its map)
func _init() -> void: go.call_deferred()
func go() -> void:
	var out := ""; var file := ""; var views := []; var args := OS.get_cmdline_user_args(); var map := String(args[1]).get_file().get_basename()
	for a in args:
		if a.begins_with("out="): out = a.substr(4)
		if a.begins_with("goc="): views = JSON.parse_string(FileAccess.get_file_as_string(a.substr(4) + ".json"))[map]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	var m = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m)
	for i in 90: await process_frame
	root.canvas_cull_mask = 0; print("WEATHER ", m.heaven.kind, " ", m.heaven.hour)
	var c := Camera3D.new(); c.near = 0.1; c.far = 400.0; root.add_child(c); var rates := []
	for k in views.size():
		var v: Array = views[k]; c.fov = v[2]; c.look_at_from_position(Vector3(v[0][0], v[0][1], v[0][2]), Vector3(v[1][0], v[1][1], v[1][2]))
		m.far = Vector3(v[0][0], v[0][1], v[0][2]).distance_to(Vector3(v[1][0], v[1][1], v[1][2])); m.heaven.apply()      # its haze begins behind what the camera looks at, by the game's own rule
		for l in root.find_children("*", "DirectionalLight3D", true, false): l.directional_shadow_max_distance = 80.0
		for i in 60: c.make_current(); await process_frame
		var t := Time.get_ticks_usec(); var n := 0
		while Time.get_ticks_usec() - t < 3000000: c.make_current(); await process_frame; n += 1
		rates.append(roundi(n / 3.0)); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s-godot_%d.png" % [out, map, k]); print("VIEW ", k, " fps ", rates[-1])
	FileAccess.open("%s/fps-%s-godot.txt" % [out, map], FileAccess.WRITE).store_string(" ".join(rates.map(str))); quit()
