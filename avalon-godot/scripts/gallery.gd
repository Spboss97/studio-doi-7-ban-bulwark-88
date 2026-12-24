extends Node3D
## The gallery: the people, the 132 monsters and the ten side bosses on a stone stage, with all their moves and their bones.
## Mouse: drag turns, wheel nears. Arrows: up/down who, left/right clan or chapter. Space: next move. B: bones. K: weapons and skills (armory.gd). G or Esc: back to the camp.
## After "--": test [part/of] | shots DIR | herd [n]

var cam := Camera3D.new(); var turn := 0.45; var tilt := 0.10; var far := 5.0; var body: Actor; var wide := 1.7; var ids := []; var who := 0; var kind := 0; var moves := []; var move := 0; var bones := MeshInstance3D.new(); var show_bones := false; var spin := true
var list := ItemList.new(); var row := HFlowContainer.new(); var acts := HBoxContainer.new(); var title := Label.new(); var sub := Label.new(); var ui := CanvasLayer.new(); var stage: Node3D; var queued := -1.0

func _ready() -> void:
	Names.begin()
	ids = Cast.PEOPLE.keys() + Cast.KINDS.keys(); for i in 10: ids.append("phu_%02d" % (i + 1))
	_room(); _panel(); add_child(cam); cam.fov = 28; cam.make_current(); var a := OS.get_cmdline_user_args()
	if a and has_method("_do_" + a[0]): await get_tree().process_frame; call("_do_" + a[0], a[1] if a.size() > 1 else ""); return
	pick(0)

func beast(i: int) -> bool: return Cast.KINDS.has(ids[i])
func rival(i: int) -> int: return int(ids[i].right(2)) if ids[i].begins_with("phu_") else 0      # which of the ten side bosses, 0: none

# ---------------------------------------------------------------- the room
func _room() -> void:
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("1c2126"); var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color("536b84"); sm.sky_horizon_color = Color("b9a88e"); sm.ground_bottom_color = Color("26221f"); sm.ground_horizon_color = Color("80705e"); sky.sky_material = sm; v.sky = sky; v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; v.ambient_light_energy = 0.55; v.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.25; v.glow_enabled = true; v.glow_intensity = 0.5; v.ssao_enabled = true; v.ssao_radius = 0.4; v.ssao_intensity = 1.8; v.fog_enabled = true; v.fog_mode = Environment.FOG_MODE_DEPTH; v.fog_light_color = Color("1c2126"); v.fog_depth_begin = 9; v.fog_depth_end = 26; v.fog_density = 1.0; e.environment = v; add_child(e)
	for q in [[Vector3(-40, 36, 0), Color("ffe0b8"), 1.9, true], [Vector3(-22, -150, 0), Color("8fbcff"), 1.7, true], [Vector3(-8, -62, 0), Color("a8b8d0"), 0.35, false]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; l.shadow_enabled = q[3]; l.directional_shadow_max_distance = 16; l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; l.shadow_blur = 1.4; add_child(l)
	stage = Node3D.new(); add_child(stage); var st := ShaderMaterial.new(); st.shader = load("res://shaders/thing.gdshader"); st.set_shader_parameter("mossy", 0.25); st.set_shader_parameter("grounded", 0.0)
	var m := MB.new(8)   # a round stage of cut stones, two steps high
	for r in [[0.0, 0.62, 1, 0.0], [0.64, 1.22, 9, 0.0], [1.24, 1.86, 15, 0.0], [1.90, 2.30, 19, -0.14]]:
		for i in r[2]:
			var a0: float = TAU * i / r[2] + 0.012 / maxf(r[1], 0.3); var a1: float = TAU * (i + 1) / r[2] - 0.012 / maxf(r[1], 0.3); var y: float = r[3] + (m.r(-0.012, 0.0) if r[2] > 1 else 0.0); var c := Color("6d6a63").lerp(Color("8a8274"), m.r(0, 1)); var n := 40 if r[2] == 1 else 8
			m.sheet(func(u: float, w: float): var a := lerpf(a0, a1, u); return Vector3(sin(a), 0, cos(a)) * lerpf(maxf(r[0], 0.001), r[1], w) + Vector3(0, y, 0), n, 3, func(_u: float, _w: float): return c, MB.STONE, Vector2(0.7, 0.6), Vector3.UP)
			m.sheet(func(u: float, w: float): var a := lerpf(a0, a1, u); return Vector3(sin(a), 0, cos(a)) * r[1] + Vector3(0, y - w * 0.15, 0), n, 2, func(_u: float, w: float): return c.darkened(0.35 * w), MB.STONE, Vector2(0.7, 0.2), Vector3(sin((a0 + a1) / 2), 0, cos((a0 + a1) / 2)))
	var g := MeshInstance3D.new(); g.mesh = m.mesh(st); stage.add_child(g); var fl := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(80, 80); fl.mesh = pl; fl.position.y = -0.29; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("2a2d30"); fm.roughness = 0.75; fl.material_override = fm; stage.add_child(fl)
	bones.mesh = ImmediateMesh.new(); bones.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.vertex_color_use_as_albedo = true; bm.no_depth_test = true; bm.cull_mode = BaseMaterial3D.CULL_DISABLED; bm.render_priority = 100; bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; bones.material_override = bm; add_child(bones)

# ---------------------------------------------------------------- the panel
func _style(c: Color, line := Color(0, 0, 0, 0)) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = line; s.set_border_width_all(1 if line.a > 0 else 0); s.set_corner_radius_all(5); s.content_margin_left = 12; s.content_margin_right = 12; s.content_margin_top = 6; s.content_margin_bottom = 6; return s

func _button(t: String, on: bool, f: Callable) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_size_override("font_size", 17); b.add_theme_stylebox_override("normal", _style(Color("8a5f28") if on else Color(0.13, 0.14, 0.155, 0.9), Color("d8a858") if on else Color(1, 1, 1, 0.12))); b.add_theme_stylebox_override("hover", _style(Color("a87434") if on else Color(0.2, 0.215, 0.235, 0.95), Color("d8a858"))); b.add_theme_stylebox_override("pressed", _style(Color("8a5f28"), Color("ffd890"))); b.pressed.connect(f); return b

func _panel() -> void:
	add_child(ui); list.focus_mode = Control.FOCUS_NONE; list.add_theme_font_size_override("font_size", 18); list.add_theme_stylebox_override("panel", _style(Color(0.075, 0.085, 0.095, 0.88), Color(1, 1, 1, 0.08))); list.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE); list.offset_left = 20; list.offset_top = 20; list.offset_bottom = -20; list.offset_right = 290; ui.add_child(list)
	list.add_item("NHÂN VẬT (%d)" % Cast.PEOPLE.size(), null, false); list.set_item_custom_fg_color(0, Color("e8b860"))
	for i in ids.size():
		if i == Cast.PEOPLE.size(): var h := list.add_item("QUÁI (12 × 11 = 132)", null, false); list.set_item_custom_fg_color(h, Color("e8b860"))
		if rival(i) == 1: var h := list.add_item("TRÙM PHỤ (10)", null, false); list.set_item_custom_fg_color(h, Color("e8b860"))
		var k := list.add_item("  " + (Rival.WHO[rival(i) - 1][0] if rival(i) else Cast.KINDS[ids[i]][0] if beast(i) else Cast.PEOPLE[ids[i]][0])); list.set_item_metadata(k, i)
	list.item_selected.connect(func(k: int): if list.get_item_metadata(k) != null: pick(list.get_item_metadata(k)))
	title.position = Vector2(320, 22); title.add_theme_font_size_override("font_size", 34); title.add_theme_color_override("font_color", Color("f2e2c0")); sub.position = Vector2(322, 70); sub.add_theme_font_size_override("font_size", 18); sub.modulate = Color(1, 1, 1, 0.75)
	for l in [title, sub]: l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); ui.add_child(l)
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); row.offset_left = 320; row.offset_top = 104; row.offset_right = -20; row.add_theme_constant_override("h_separation", 8); ui.add_child(row)
	acts.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); acts.offset_left = 320; acts.offset_top = -62; acts.offset_bottom = -22; acts.offset_right = -20; acts.add_theme_constant_override("separation", 8); ui.add_child(acts)

func _fill() -> void:
	for c in row.get_children() + acts.get_children(): c.queue_free()
	var id: String = ids[who]; var n := 11 if beast(who) else 10 if id.begins_with("dan_") else 0
	for i in n: row.add_child(_button(Cast.CLANS[i] if n == 11 else "Hồi %d" % (i + 1), i == kind, pick.bind(who, i)))
	for i in moves.size(): acts.add_child(_button(Feats.NAMES[rival(who) - 1][int(moves[i].right(1)) - 1] if rival(who) and moves[i].begins_with("attack") else Cast.MOVES.get(moves[i], moves[i]), i == move, go.bind(i)))
	acts.add_child(_button("Xương (B)", show_bones, func(): show_bones = not show_bones; _fill())); acts.add_child(_button("Xoay", spin, func(): spin = not spin; _fill())); acts.add_child(_button("Kho vũ khí và kỹ năng (K)", false, func(): get_tree().change_scene_to_file("res://kho-do.tscn")))
	title.text = Rival.WHO[rival(who) - 1][0] if rival(who) else Cast.beast_name(id, kind) if beast(who) else Cast.PEOPLE[id][0]; sub.text = ("Trùm phụ chương %d" % rival(who) if rival(who) else Cast.KINDS[id][1] if beast(who) else Cast.PEOPLE[id][1]) + "    %d xương · %d động tác · %d dây vải, tóc" % [body.body.bones.size(), moves.size(), body.body.springs.size()]
	for k in list.item_count: if list.get_item_metadata(k) == who: list.select(k); list.ensure_current_is_visible()

func pick(i: int, k := 0) -> void:   # who stands on the stage
	var keep: String = moves[move] if moves and i == who else "idle"; who = i; kind = k; if body: body.queue_free()
	var id: String = ids[i]; body = Cast.beast(id, k) if beast(i) else Cast.villager(int(id.right(1)), k + 1) if id.begins_with("dan_") else Actor.make(id); stage.add_child(body); body.skel.skeleton_updated.connect(_bones); moves = Cast.MOVES.keys().filter(func(m): return body.player.has_animation(m)); wide = maxf(1.75, _reach()); move = maxi(0, moves.find(keep)); go(move)

func _reach() -> float: var a := body.body.mesh.get_aabb(); return maxf(a.end.y, maxf(a.size.x, a.size.z) * 0.62) * body.size

func go(i: int) -> void:   # shows a move; walking and running go on, a blow comes again and again
	move = i; var m: String = moves[i]; queued = -1.0
	if body.dead: body.rise()
	body.pace = body.speed_of(m) if m in ["walk", "run"] else 0.0; body.hold(m if m in ["talk", "work", "guard", "stun"] else "")
	if m == "die": body.die(false); queued = 3.2
	elif not m in ["idle", "walk", "run", "talk", "work", "guard", "stun"]: body.play(m); queued = body.player.get_animation(m).length + 0.7
	_fill()

func _process(dt: float) -> void:
	if body == null: return
	if queued > 0: queued -= dt; if queued <= 0: go(move)
	if spin: turn += dt * 0.25
	_look(1.0 - exp(-6.0 * dt))

var near := 5.0
func _look(k: float) -> void: near = lerpf(near, far * wide / 1.75, k); var h := wide * 0.50; cam.look_at_from_position(Vector3(sin(turn) * cos(tilt), sin(tilt), cos(turn) * cos(tilt)) * near + Vector3(0, h, 0), Vector3(0, h, 0)); cam.h_offset = -0.085 * near if ui.visible else 0.0

func _bones() -> void:   # called by the skeleton itself, when cloth and hair have found their places
	var im: ImmediateMesh = bones.mesh; im.clear_surfaces(); body.skin.transparency = 0.0
	if not show_bones: return
	var s := body.skel; var t := s.global_transform; im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in s.get_bone_count():
		var p := s.get_bone_parent(i)
		if p < 0 or s.get_bone_parent(p) < 0: continue
		var a := t * s.get_bone_global_pose(p).origin; var b := t * s.get_bone_global_pose(i).origin; var d := b - a
		if d.length() < 0.004: continue
		var x := d.cross(cam.global_position - a).normalized() * minf(d.length() * 0.10, 0.022); var mid := a + d * 0.16; var hang := false
		for q in body.body.springs: if String(body.body.bones[i]).begins_with(String(q.root).trim_suffix("a")): hang = true
		var c := Color(0.45, 0.85, 1.0, 0.85) if hang else Color(1.0, 0.82, 0.35, 0.9)
		for q in [a, mid + x, mid - x, mid + x, b, mid - x]: im.surface_set_color(c); im.surface_add_vertex(q)
	im.surface_end()

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: turn -= e.relative.x * 0.008; tilt = clampf(tilt + e.relative.y * 0.005, -0.08, 1.2); spin = false
	if e is InputEventMouseButton and e.pressed: far = clampf(far * (0.92 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.08 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else 1.0), 1.3, 9.0)
	if not (e is InputEventKey and e.pressed): return
	var n := 11 if beast(who) else 10 if String(ids[who]).begins_with("dan_") else 1
	match e.keycode:
		KEY_DOWN: pick((who + 1) % ids.size(), kind if beast(who) and beast((who + 1) % ids.size()) else 0)
		KEY_UP: pick(posmod(who - 1, ids.size()), kind if beast(who) and beast(posmod(who - 1, ids.size())) else 0)
		KEY_RIGHT: pick(who, (kind + 1) % n)
		KEY_LEFT: pick(who, posmod(kind - 1, n))
		KEY_SPACE: go((move + 1) % moves.size())
		KEY_B: show_bones = not show_bones; _fill()
		KEY_K: get_tree().change_scene_to_file("res://kho-do.tscn")
		KEY_G, KEY_ESCAPE: get_tree().change_scene_to_file("res://main.tscn")

# ---------------------------------------------------------------- pictures
func _snap(file: String, frames := 30) -> void:
	for i in frames: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(file); print("shot ", file.get_file())

func _do_shots(dir: String) -> void:   # the gallery as one sees it: people, monsters, bones
	spin = false; near = 4.0
	var only := Array(OS.get_cmdline_user_args()).slice(2)
	for q in [["cai", 0, "sweep", 0.45, 0.35, false], ["cai", 0, "thrust", 0.40, 0.35, false], ["cai", 0, "run", -1.0, 0.6, false], ["linh_khien", 1, "attack1", 0.45, 0.4, false], ["hon_lanh", 2, "run", -1.0, 0.7, false], ["soi", 6, "attack2", 0.5, 0.9, false], ["ky_si", 10, "run", -1.0, 0.8, true]]:
		if only and not only.has(q[0] + "-" + q[2]): continue
		pick(ids.find(q[0]), q[1]); go(moves.find(q[2])); turn = q[4]; show_bones = q[5]; _fill(); near = far * wide / 1.75
		if q[3] > 0: while body.acting != "" and body.act_t < body.player.get_animation(q[2]).length * q[3]: await get_tree().process_frame
		await _snap(dir + "/bo-suu-tap-%s-%s.png" % [q[0], q[2]], 2 if q[3] > 0 else 25)
	get_tree().quit()

func _do_herd(n: String) -> void:   # what many monsters cost: a full map of 132 at once
	ui.visible = false; var N := int(n) if n else 132; var all := []; var t0 := Time.get_ticks_msec()
	for i in N: var a := Cast.beast(Cast.KINDS.keys()[i % 12], (i / 12) % 11); a.position = Vector3((i % 12) * 3.2 - 17.6, 0, -(i / 12) * 3.6); a.pace = a.speed_of(["walk", "run"][i % 2]); stage.add_child(a); all.append(a)
	cam.look_at_from_position(Vector3(0, 13, 14), Vector3(0, 0, -10)); print("made %d in %d ms" % [N, Time.get_ticks_msec() - t0]); for i in 20: await get_tree().process_frame
	for k in [false, true]:
		Actor.frugal = k; await get_tree().create_timer(1.0).timeout; var f := Engine.get_process_frames(); var t := Time.get_ticks_usec(); await get_tree().create_timer(5.0).timeout
		print("ms a frame %.2f, %s" % [(Time.get_ticks_usec() - t) / 1000.0 / (Engine.get_process_frames() - f), "far and unseen ones spared" if k else "all of them moving in full"])
	get_tree().quit()

# ---------------------------------------------------------------- the test
func _do_test(part: String) -> void:   # test 2/4: the second of four parts
	var all := []; var bad := []; var clips := 0; var hashes := {}; ui.visible = false; var P := part.split("/"); var mine := int(P[0]) - 1 if part else 0; var of := int(P[1]) if part else 1
	# a side boss is up to twice as tall as a man and swings as much farther in the same time, so what counts as a jump grows with his height
	for id in Cast.PEOPLE: all.append([id, -1])
	for id in Cast.KINDS: for k in 11: all.append([id, k])
	for i in 10: all.append(["phu_%02d" % (i + 1), -1])
	if all.size() < 16 + 132 + 10: bad.append("the list has %d" % all.size())
	for i in all.size():
		if (i / 4) % of != mine: continue
		var id: String = all[i][0]; var k: int = all[i][1]; var nm := id if k < 0 else "%s-%02d" % [id, k]; var fail := func(t: String) -> void: bad.append(nm + ": " + t); print("FAIL ", bad.back())
		if not FileAccess.file_exists("res://nhan-vat/%s.res" % nm) and not ResourceLoader.exists("res://nhan-vat/%s.res" % nm): fail.call("no file"); continue
		var a := Actor.make(id, k); add_child(a); a.set_process(false); a.tree.active = false; var B := a.body; var N := B.bones.size()
		if N < 20: fail.call("only %d bones" % N)
		for m in ([a.skin] if k < 1 else []) + ([a.kit] if a.kit else []):   # every point hangs on bones that exist, with weights that make one
			for s in m.mesh.get_surface_count():
				var arr: Array = m.mesh.surface_get_arrays(s); var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]; var b: PackedInt32Array = arr[Mesh.ARRAY_BONES]; var w: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]; var per := b.size() / v.size() if v.size() else 0
				if v.size() < 100 or per < 4: fail.call("surface without skin"); continue
				var step := maxi(1, v.size() / 6000)
				for q in range(0, v.size(), step):
					var sum := 0.0
					for z in per: sum += w[q * per + z]; if b[q * per + z] >= N: fail.call("a point on bone %d of %d" % [b[q * per + z], N]); break
					if absf(sum - 1.0) > 0.02 or not v[q].is_finite(): fail.call("a point with weight %.3f" % sum); break
				if m == a.kit: var h := hash(v); if hashes.has(h): fail.call("the same shape as " + hashes[h]) ; hashes[h] = nm
		if k < 1:   # the moves belong to the family: smooth, whole, alive
			for need in (["idle", "walk", "run", "attack1", "attack2", "hit", "die"] if k == 0 else ["idle", "walk", "run", "attack1", "attack2", "attack3", "howl", "stun", "hit", "die"] if id.begins_with("phu_") else ["idle", "talk", "walk"]): if not a.player.has_animation(need): fail.call("cannot " + need)
			for m in a.player.get_animation_list():
				var an := a.player.get_animation(m); var last := []; var first := []; var moved := 0.0; var jump := 0.0; var who_ := ""; var n := roundi(an.length * 60); clips += 1; var most := 0.45 * maxf(1.0, float(B.meta.get("tall", 1.8)) / 1.8) if k < 0 and id.begins_with("phu_") else 0.45; a.player.play(m); a.player.speed_scale = 0
				for t in n + 1:
					a.player.seek(minf(t / 60.0, an.length), true); var now := []
					for q in N: now.append(a.skel.get_bone_global_pose(q).origin)
					for q in N:
						if B.bones[q] in B.meta.get("flies", []): continue   # an arrow is meant to leave
						if not (now[q] as Vector3).is_finite() or now[q].length() > 6: fail.call("%s throws %s away" % [m, B.bones[q]]); break
						if last:
							var d: float = now[q].distance_to(last[q])
							if d > jump: jump = d; who_ = "%s at %.2f" % [B.bones[q], t / 60.0 / an.length]
							moved = maxf(moved, now[q].distance_to(first[q]))
					if first.is_empty(): first = now
					last = now
				if moved < 0.01: fail.call("%s does not move" % m)
				if jump > most: fail.call("%s: %s jumps %.2f m in a frame" % [m, who_, jump])
				if an.loop_mode == Animation.LOOP_LINEAR: for q in N: if last[q].distance_to(first[q]) > 0.03: fail.call("%s does not close at %s: %.3f" % [m, B.bones[q], last[q].distance_to(first[q])]); break
				if m.begins_with("attack") and not an.has_marker("strike"): fail.call(m + " never lands")
			a.player.stop(); a.player.speed_scale = 1
		a.tree.active = true; a.set_process(false); a.tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; var blows := [0]; a.struck.connect(func(_m): blows[0] += 1); var hit_ := "attack1" if k >= 0 else "thrust" if id == "cai" else ""   # and now alive: walks, strikes, falls
		for t in 150:
			a.pace = a.speed_of("walk") if t < 30 else a.speed_of("run") if t < 60 and k >= 0 else 0.0
			if t == 62 and hit_: a.play(hit_)
			if t == 135: a.die(false)
			a.live(1 / 30.0); a.tree.advance(1 / 30.0)
			if t % 25 == 24:
				a.skel.advance(1 / 30.0) if a.skel.has_method("advance") else null
				for q in N: if not a.skel.get_bone_global_pose(q).is_finite(): fail.call("lost the bone %s while alive" % B.bones[q]); break
		var want := 0 if hit_ == "" else 2 if a.player.get_animation(hit_).has_marker("strike2") else 1
		if blows[0] != want: fail.call("%d blows landed, not %d" % [blows[0], want])
		a.queue_free()
		if i % 8 == 0: await get_tree().process_frame
	print("moves looked at: ", clips); print("RESULT ", "OK" if bad.is_empty() else "%d FAULTS" % bad.size()); get_tree().quit(int(not bad.is_empty()))
