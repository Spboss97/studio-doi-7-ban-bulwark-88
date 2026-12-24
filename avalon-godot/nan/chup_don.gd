extends SceneTree
## Cai with one thing after another, in the moves of the game: whole, or near by a hand. xvfb-run -a godot --audio-driver Dummy --path . --resolution 420x420 -s nan/chup_don.gd -- DIR what id[+id]:move:share ...
## what: angle in degrees (45: from his left front), or R45 / L45: his right / left hand from there, 0.42 m off. share: 0 to 1 of the move, or sK: at its strike and K seconds later. Pictures DIR/000.png ...
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args(); var dir := a[0]; var l := a[1]; var near := l.left(1) if l.left(1) in ["R", "L"] else ""; var ang := deg_to_rad(float(l.trim_prefix(near)))
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; e.environment.background_color = Color("4a5560"); e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.environment.ambient_light_color = Color(0.85, 0.88, 1.0); e.environment.ambient_light_energy = 0.75; e.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC; root.add_child(e)
	var s := DirectionalLight3D.new(); s.rotation = Vector3(-0.7, ang + 0.6, 0); s.light_energy = 1.5; root.add_child(s); var s2 := DirectionalLight3D.new(); s2.rotation = Vector3(-0.3, ang - 1.1, 0); s2.light_energy = 0.5; root.add_child(s2)
	var g := MeshInstance3D.new(); g.mesh = PlaneMesh.new(); g.mesh.size = Vector2(8, 8); var gm := StandardMaterial3D.new(); gm.albedo_color = Color("596168"); g.material_override = gm; g.position.y = -0.002; root.add_child(g); g.visible = near == ""
	var x := Actor.make("cai"); root.add_child(x); x.next_blink = 99; x.next_gaze = 99; var c := Camera3D.new(); root.add_child(c); c.current = true; c.near = 0.02; var had := "-"; var n := 0
	for i in 3: await process_frame
	for q in a.slice(2):
		var w := q.split(":"); var ids := w[0].split("+", false)
		if w[0] != had: for p in ["mu", "giap", "gang", "ung", "choang", "khien", "phu"]: Gear.off(x, p)
		if w[0] != had: Gear.arm(x, "" if w[0] == "tay" or not w[0].begins_with("vk") else ids[0]); had = w[0]; Gear.fit(x, Array(ids).filter(func(id): return id.begins_with("tb")))
		x.tree.active = false; var m := x.clip(w[1]); var an := x.player.get_animation(m)
		if an == null: print("thiếu ", m); m = "idle"; an = x.player.get_animation(m)
		var t := (an.get_marker_time("strike") if an.has_marker("strike") else 0.4) + float(w[2].substr(1)) if w[2].begins_with("s") else an.length * float(w[2])
		if x.hung.has("bell"): Gear.lend(x, "")
		if w[1] == "drink": Gear.lend(x, "vp-thuoc_mau")
		if w[1] == "bell" and not Gear.kind_of(ids[0] if ids[0].begins_with("vk") else "") in ["thuong", "gay"]: Gear.lend(x, "vp-chuong_tay")
		x.player.play(m); x.player.speed_scale = 0
		for k in 4: x.player.seek(clampf(t, 0, an.length), true); await process_frame
		if near: var h := x.skel.global_transform * x.skel.get_bone_global_pose(x.skel.find_bone("item" + near)).origin; c.projection = Camera3D.PROJECTION_PERSPECTIVE; c.fov = 34; c.look_at_from_position(h + Vector3(sin(ang), 0.25, cos(ang)) * 0.46, h)
		else: c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = 2.9; c.look_at_from_position(Vector3(sin(ang) * 5, 1.9, cos(ang) * 5), Vector3(0, 1.12, 0))
		await process_frame; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s/%03d.png" % [dir, n]); n += 1
	print("anh ", n); quit()
