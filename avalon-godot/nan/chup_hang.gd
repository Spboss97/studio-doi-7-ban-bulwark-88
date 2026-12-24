extends SceneTree
## People of the towns side by side, each in his own colours (maps/pho/FILE.json): CHUP="OUT.png tran" xvfb-run -a godot --path . --resolution 1800x620 -s nan/chup_hang.gd (words after the file: only those bodies)
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_environment("CHUP").split(" "); var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://maps/pho/%s.json" % a[1])); var ps: Array = []
	for t in all: for c in all[t]:
		var p: Dictionary = all[t][c]; var b: String = p.get("body", "")
		if b != "" and ResourceLoader.exists("res://nhan-vat/%s.res" % b) and (a.size() < 3 or b in a.slice(2)): ps.append(p)
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color("39424a"); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.85, 0.88, 1.0); e.environment.ambient_light_energy = 0.55; e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC; root.add_child(e)
	var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-38, 34, 0); s.light_energy = 1.2; root.add_child(s); var n := ps.size(); var w := 1.45
	for i in n:
		var q: Dictionary = ps[i]; var x := Actor.make(q.body, -1, {"pal": q.pal}) if q.get("pal") else Actor.make(q.body); root.add_child(x); x.position.x = (i - (n - 1) / 2.0) * w; x.rotation.y = 0.35; x.next_blink = 99
	var c := Camera3D.new(); root.add_child(c); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.keep_aspect = Camera3D.KEEP_WIDTH; c.size = n * w + 0.6; c.look_at_from_position(Vector3(0, 1.5, 9), Vector3(0, 1.02, 0)); c.current = true
	for i in 12: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(a[0]); print("people ", n); quit()
