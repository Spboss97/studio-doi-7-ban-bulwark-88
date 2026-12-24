extends SceneTree
## Bodies in the weather, side by side: how far the wind carries what hangs loose (measured), and pictures. godot --path . -s nan/chup_gio.gd -- DIR [bodies]
const SKY := [["lang", 0.0, 0.0, 0.0], ["thuong", 1.0, 0.0, 0.0], ["dong", 2.1, 1.0, 0.0], ["bao_tuyet", 2.6, 0.0, 1.0]]
func _init() -> void: _go()
func _go() -> void:
	await process_frame
	var a := OS.get_cmdline_user_args(); var dir := a[0]; var ids := a[1].split(",") if a.size() > 1 else PackedStringArray(["cai", "soi", "nesta", "npc_10"])
	var root3 := Node3D.new(); root.add_child(root3); var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0.36, 0.42, 0.48); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.7, 0.78, 0.9); e.environment.ambient_light_energy = 0.7; e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC; root3.add_child(e)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, -35, 0); sun.light_energy = 1.5; sun.shadow_enabled = true; root3.add_child(sun)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(40, 40); g.mesh = pm; var gm := StandardMaterial3D.new(); gm.albedo_color = Color(0.30, 0.31, 0.28); g.material_override = gm; root3.add_child(g)
	var cam := Camera3D.new(); root3.add_child(cam); var wide := ids.size() * 2.4; cam.fov = 30; cam.look_at_from_position(Vector3(0, 1.5, 0.72 * wide + 1.2), Vector3(0, 0.95, 0)); cam.current = true
	var all: Array[Actor] = []; Actor.frugal = false
	for i in ids.size(): var x := Actor.make(ids[i]); root3.add_child(x); x.position = Vector3((i - (ids.size() - 1) * 0.5) * 2.4, 0, 0); x.rotation.y = 0.35; all.append(x)
	var bad := 0
	for s in SKY:
		if a.size() > 2 and a[2] != s[0]: continue
		Air.wind = s[1]; Air.rain = s[2]; Air.snow = s[3]; RenderingServer.global_shader_parameter_set("g_wind", s[1])
		for x in all: x.soak = s[2]; x.white = s[3]; x.line_ = 0.0
		for i in (60 if DisplayServer.get_name() == "headless" else 24): await process_frame
		var sum := {}; var ears := []      # the bones as the springs leave them can be read only while the skeleton says so
		for x in all:
			var ear := _note.bind(x, sum); x.skel.skeleton_updated.connect(ear); ears.append(ear)
		for i in (180 if DisplayServer.get_name() == "headless" else 1): await process_frame
		for i in all.size(): all[i].skel.skeleton_updated.disconnect(ears[i])
		var line := "%-10s" % s[0]
		for k in sum: line += "  %s %.0f" % [k, sum[k][0] / sum[k][1]]
		print(line); if s[0] == "lang": root.set_meta("calm", sum.duplicate(true))
		elif root.has_meta("calm"):
			for k in sum: if k.ends_with("scarf") or k.ends_with("cape"): if s[1] > 2.0 and sum[k][0] / sum[k][1] < root.get_meta("calm")[k][0] / root.get_meta("calm")[k][1] + 6.0: bad += 1; print("FAIL ", k, " does not follow the wind")
		if DisplayServer.get_name() != "headless": await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%s.png" % [dir, s[0]])
	print("RESULT air ", "OK" if bad == 0 else "%d FAULTS" % bad); quit(mini(bad, 1))

func _note(x: Actor, sum: Dictionary) -> void:
	for q in x.body.springs:
		var from := x.skel.get_bone_global_pose(x.skel.find_bone(q.root)).origin; var to := x.skel.get_bone_global_pose(x.skel.find_bone(q.end)).origin; var k := x.id + "." + String(q.get("kind", "tail")); if not sum.has(k): sum[k] = [0.0, 0.0]
		var d := (x.skel.global_transform.basis * (to - from)).normalized(); sum[k][0] += rad_to_deg(asin(clampf(Vector2(d.x, d.z).dot(Air.WAY.normalized()), -1, 1))); sum[k][1] += 1
