extends SceneTree
## A creature on its way, picture by picture: it stands, runs, turns sharply, stops, turns on the spot, is struck, strikes. Rows of STEP frames apart.
## CHUP="OUT.png soi linh_xuong" xvfb-run -a godot --path . --resolution 200x190 --fixed-fps 60 -s nan/chup_mem.gd      DO=1: no pictures, only the test: nothing flies off, all comes to rest, feet step when it turns
func _init() -> void: _go.call_deferred()
func _go() -> void:
	await process_frame
	Actor.frugal = false; var a := OS.get_environment("CHUP").split(" ", false); var only := OS.has_environment("DO"); var ids := a.slice(1); var top := Node3D.new(); root.add_child(top); var bad := 0
	var e: WorldEnvironment = WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color(0.30, 0.36, 0.42); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color.WHITE; e.environment.ambient_light_energy = 0.5; top.add_child(e)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 32, 0); sun.light_energy = 1.2; top.add_child(sun); var cam := Camera3D.new(); top.add_child(cam); cam.current = true; var size := root.size
	const N := 14; const STEP := 17; var sheet := Image.create(size.x * N, size.y * ids.size(), false, Image.FORMAT_RGB8)
	for r in ids.size():
		var x := Actor.make(ids[r]); top.add_child(x); x.steady(); x.rotation.y = 0.0; var y := 0.0; var go := 0.0; var p := Vector3.ZERO; var head := x.skel.find_bone("head"); if head < 0: head = 1
		var tall := maxf(x.skel.get_bone_global_rest(head).origin.y, 1.2); var most := 0.0; var stepped := 0.0; var last: Array[Quaternion] = []; var jerk := 0.0; var where := ""
		for k in N * STEP:
			var t := k / 60.0; var run := x.speed_of("run"); var want := run if t > 0.35 and t < 1.9 else 0.0
			go = move_toward(go, want, 14.0 / 60.0); if t > 1.0 and t < 1.6: y += 3.6 / 60.0
			if t > 2.3 and t < 2.8: y -= 4.5 / 60.0
			if k == 185: x.jolt(p + Vector3(0.6, 0, 1), 1.0)
			if k == 200: x.play("attack1", 0.9)
			x.pace = go; x.turn_to(y, 1.0 / 60.0); p += Vector3(sin(y), 0, cos(y)) * go / 60.0; x.position = p; if t > 2.35 and t < 2.8: stepped = maxf(stepped, x.gait)
			cam.look_at_from_position(p + Vector3(tall * 2.6, tall * 1.3, tall * 1.2), p + Vector3(0, tall * 0.5, 0)); await process_frame
			var now: Array[Quaternion] = []
			for i in x.skel.get_bone_count(): now.append(x.skel.get_bone_pose_rotation(i))
			if last and k > 30:
				for i in now.size():
					var d := now[i].angle_to(last[i]); if not is_finite(d): bad += 1; print("HONG ", ids[r], " ", x.body.bones[i]); break
					if d > jerk and not String(x.body.bones[i]).begins_with("orbit"): jerk = d; where = "%s %.2f" % [x.body.bones[i], t]
			last = now; if x.limber: most = maxf(most, absf(x.limber.bend.x))
			if not only and k % STEP == STEP - 1: await RenderingServer.frame_post_draw; var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); sheet.blit_rect(im, Rect2i(Vector2i.ZERO, size), Vector2i(k / STEP * size.x, r * size.y))
		var rest := absf(x.limber.bend.x) + absf(x.limber.lean.x) + absf(x.limber.twist.x) if x.limber else 9.0; var ok := x.limber != null and rest < 0.05 and most > 0.1 and stepped > 0.4; bad += int(not ok)
		print("%s %s: bends %.2f, rests at %.3f, steps round %.2f, quickest bone %.2f rad a frame (%s)" % ["ok  " if ok else "FAIL", ids[r], most, rest, stepped, jerk, where]); x.free()
	if not only: sheet.save_png(a[0]); print("sheet ", a[0])
	print("RESULT mem ", "OK" if bad == 0 else "%d FAULTS" % bad); quit(bad)
