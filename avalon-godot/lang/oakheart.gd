extends Node3D
## Oakheart Village, the one made for Unreal, in Godot: Cai can walk about in it. A scene of its own, beside the hundred maps; nothing of the game is changed by it.
## godot --path . lang/oakheart.tscn    -- chup=DIR : takes the seven pictures of Unreal's cameras and one behind Cai, says how many frames a second, and leaves.  -- thu : walks about by itself and says whether he ever stood in a wall
const OakStuff := preload("res://lang/chat.gd"); const V := "res://lang/vat/"
var J: Dictionary; var high: PackedFloat32Array; var wall: PackedByteArray; var top: PackedFloat32Array; var H: Dictionary; var B: Dictionary
var cam := Camera3D.new(); var hero := Hero.new(); var sun := DirectionalLight3D.new(); var env := Environment.new(); var sails: Node3D; var walkers := []; var woods := []; var sort_in := 0.0; var fires := []; var clock := 0.0; var note := Label.new()
var yaw := 0.6; var pitch := 0.62; var far := 11.0; var far_to := 11.0; var free := false; var auto := Vector2.ZERO
func _ready() -> void:
	J = JSON.parse_string(FileAccess.get_file_as_string(V + "oak.json")); H = J.high; B = J.wall; var f := FileAccess.open(V + "dat.bin", FileAccess.READ); high = f.get_buffer(int(H.nx) * int(H.nz) * 4).to_float32_array(); wall = f.get_buffer(int(B.nx) * int(B.nz)); top = f.get_buffer(int(B.nx) / 5 * (int(B.nz) / 5) * 4).to_float32_array()
	_light(); var many := {}; for m in J.meshes: many[m[0]] = int(m[1])
	for n: String in J.places:
		var at: Array = J.places[n]
		if many[n] == 3: _wood(n, at)
		elif many[n] == 2: _low(n, at)
		else: _plain(n, at)
	sails = _one("mill_sails", Vector3(J.sails.eye[0], J.sails.eye[1], J.sails.eye[2])); sails.rotation.y = -deg_to_rad(J.sails.yaw)
	for s in J.smoke: var q := _one("smoke_strong" if s[3] > 0.7 else "smoke_thin", Vector3(s[0], s[1], s[2])); q.custom_aabb = AABB(Vector3(-8, -1, -8), Vector3(24, 20, 20)); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for p in J.lamps: _lamp(p, 1.6, 8.0)
	for p in J.hearth: _lamp(p, 4.0, 8.0); fires.append(get_child(-1))
	_people(); hero.driven = true; hero.build(); add_child(hero); hero.set_physics_process(false); var s := _open(Vector2(1.5, -7.0)); hero.position = Vector3(s.x, height(s.x, s.y), s.y); hero.facing = 0.3
	for a in watch: a.look_to(hero, .6)
	cam.fov = 45; cam.near = 0.08; cam.far = 420; add_child(cam); cam.make_current(); RenderingServer.global_shader_parameter_set("hero_pos", hero.position)
	var ui := CanvasLayer.new(); add_child(ui); note.position = Vector2(18, 12); note.add_theme_font_size_override("font_size", 17); note.add_theme_color_override("font_outline_color", Color.BLACK); note.add_theme_constant_override("outline_size", 5); ui.add_child(note)
	for a in OS.get_cmdline_user_args(): if a.begins_with("chup="): _pictures.call_deferred(a.substr(5))
	if "thu" in OS.get_cmdline_user_args(): _trial.call_deferred()
	_sort()

# ---------------------------------------------------------------- the land
func height(x: float, z: float) -> float:
	var g := clampf((x - H.x0) / H.step, 0, H.nx - 1.001); var k := clampf((H.z0 - z) / H.step, 0, H.nz - 1.001); var i := int(g); var j := int(k); var n := int(H.nz); var a := g - i; var b := k - j
	return lerpf(lerpf(high[i * n + j], high[(i + 1) * n + j], a), lerpf(high[i * n + j + 1], high[(i + 1) * n + j + 1], a), b)
func shut(x: float, z: float) -> bool: var i := int((x - B.x0) / B.cell); var j := int((z - B.z0) / B.cell); return i < 20 or j < 20 or i > B.nx - 20 or j > B.nz - 20 or wall[i * int(B.nz) + j] > 0
func _open(p: Vector2) -> Vector2:
	for r in 60: for k in 16: var q := p + Vector2.from_angle(k * TAU / 16) * r * 0.1; if not shut(q.x, q.y): return q
	return p
func roof(p: Vector3) -> bool: var i := int((p.x - B.x0) / B.cell) / 5; var j := int((p.z - B.z0) / B.cell) / 5; return i >= 0 and j >= 0 and i < int(B.nx) / 5 and j < int(B.nz) / 5 and p.y < top[i * (int(B.nz) / 5) + j] + 0.15

# ---------------------------------------------------------------- what stands there
func _mesh(n: String, v := 0) -> ArrayMesh:
	var m: ArrayMesh = load(V + "%s_%d.res" % [n, v])
	for i in m.get_surface_count(): m.surface_set_material(i, OakStuff.of("leafnear" if v == 0 and m.surface_get_name(i) == "leaf" and not n.begins_with("leaves") else m.surface_get_name(i)))
	return m
func _one(n: String, at: Vector3) -> MeshInstance3D: var q := MeshInstance3D.new(); q.mesh = _mesh(n); q.position = at; add_child(q); return q
func _at(a: Array) -> Transform3D: return Transform3D(Basis(Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]), Vector3(a[6], a[7], a[8])), Vector3(a[9], a[10], a[11]))
func _many(m: Mesh, l: Array) -> MultiMeshInstance3D:
	var q := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m; mm.instance_count = l.size(); var o := Vector3.ZERO
	for t in l: o += t.origin / l.size()
	q.position = o; for i in l.size(): var t: Transform3D = l[i]; t.origin -= o; mm.set_instance_transform(i, t)
	q.multimesh = mm; add_child(q); return q
func _plain(n: String, at: Array) -> void:
	var m := _mesh(n); var still := n.begins_with("ground") or n.begins_with("cobble") or n in ["falling", "embers"]
	if at.size() == 1: var q := MeshInstance3D.new(); q.mesh = m; q.transform = _at(at[0]); add_child(q); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if still else GeometryInstance3D.SHADOW_CASTING_SETTING_ON; (q.set("custom_aabb", AABB(Vector3(-60, -1, -65), Vector3(130, 16, 120))) if n == "falling" else null); return
	for l in _cells(at, 26.0): var q := _many(m, l); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if still else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
func _cells(at: Array, wide: float) -> Array:
	var c := {}
	for a in at: c.get_or_add(Vector2i(floori(a[9] / wide), floori(a[11] / wide)), []).append(_at(a))
	return c.values()
func _low(n: String, at: Array) -> void:      # grass and fallen leaves: fine near by, coarse farther, nothing far away
	var grass := n.begins_with("tuft"); var k := int(n.right(1)) % 2
	if not low.has([grass, k]): low[[grass, k]] = []
	low[[grass, k]].append_array(at); done += 1
	if done < 9: return
	for g in low:
		var a := _mesh("%s_%d" % ["tuft" if g[0] else "leaves", g[1]]); var b := _mesh("%s_%d" % ["tuft" if g[0] else "leaves", g[1]], 1)
		for l in _cells(low[g], 14.0):
			for v in 2: var q := _many([a, b][v], l); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.visibility_range_begin = 0.0 if v == 0 else 26.0; q.visibility_range_end = 26.0 if v == 0 else 95.0; q.visibility_range_begin_margin = 0.0 if v == 0 else 1.5; q.visibility_range_end_margin = 1.5
var low := {}; var done := 0
func _wood(n: String, at: Array) -> void:      # trees and bushes: every one wears the body fit for its distance (_sort)
	var o := {"at": at.map(_at), "of": [], "r": 7.5 if not n.begins_with("shrub") else 1.2}
	for v in 3: var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _mesh(n, v); mm.instance_count = at.size(); mm.visible_instance_count = 0; mm.custom_aabb = AABB(Vector3(-160, -5, -175), Vector3(340, 40, 330)); var q := MultiMeshInstance3D.new(); q.multimesh = mm; add_child(q); o.of.append(mm); (q.set("cast_shadow", GeometryInstance3D.SHADOW_CASTING_SETTING_OFF) if v == 2 and o.r < 2 else null)
	woods.append(o)
func _sort() -> void:
	var e := cam.global_position; var fr := cam.get_frustum()
	for w in woods:
		var n := [0, 0, 0]; var near_ := 24.0 if w.r > 2 else 14.0; var mid := 62.0 if w.r > 2 else 40.0
		for t: Transform3D in w.at:
			var d: float = e.distance_to(t.origin); var c := t.origin + Vector3(0, 3.5, 0)
			if w.r < 2 and d > 110: continue
			var out := false
			if d > 22: for p in fr: if p.distance_to(c) > w.r + (18.0 if d < 110 else 3.0): out = true; break      # those beside the picture still throw their shadows into it
			if out: continue
			var v := 0 if d < near_ else 1 if d < mid else 2; w.of[v].set_instance_transform(n[v], t); n[v] += 1
		for v in 3: w.of[v].visible_instance_count = n[v]
func _lamp(p: Array, power: float, wide: float) -> void: var l := OmniLight3D.new(); l.position = Vector3(p[0], p[1], p[2]); l.light_color = Color(1, .62, .30); l.light_energy = power; l.omni_range = wide; l.omni_attenuation = 1.4; l.distance_fade_enabled = true; l.distance_fade_begin = 60; add_child(l)

# ---------------------------------------------------------------- light
func _light() -> void:
	sun.look_at_from_position(Vector3(.66, .56, .42), Vector3.ZERO); sun.light_color = Color(1.0, .86, .68); sun.light_energy = 2.9; sun.shadow_enabled = true; sun.light_angular_distance = 0.5; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 110; sun.directional_shadow_split_1 = .08; sun.directional_shadow_split_2 = .22; sun.directional_shadow_split_3 = .5; sun.shadow_bias = .03; sun.shadow_normal_bias = 1.2; sun.directional_shadow_blend_splits = false; add_child(sun)
	var s := Shader.new(); s.code = OakStuff.SKY; var m := ShaderMaterial.new(); m.shader = s; m.set_shader_parameter("vol", OakStuff.noise()); var sky := Sky.new(); sky.sky_material = m; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 1.0; env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_white = 6.0; env.tonemap_exposure = .86
	env.ssao_enabled = true; env.ssao_radius = 1.4; env.ssao_intensity = 2.2; env.ssao_light_affect = .15; env.ssil_enabled = true; env.ssil_radius = 4.0; env.ssil_intensity = .8; env.glow_enabled = true; env.glow_intensity = .5; env.glow_bloom = .02; env.glow_hdr_threshold = 1.3
	env.fog_enabled = true; env.fog_light_color = Color(.60, .58, .54); env.fog_density = .0013; env.fog_aerial_perspective = .15; env.fog_sun_scatter = .15; env.fog_sky_affect = .0; env.adjustment_enabled = true; env.adjustment_saturation = .96; env.adjustment_contrast = 1.02
	var w := WorldEnvironment.new(); w.environment = env; add_child(w); get_viewport().positional_shadow_atlas_size = 0; RenderingServer.directional_shadow_atlas_set_size(4096, true)

# ---------------------------------------------------------------- people
const WHO := {"smith": "tho_ren", "grocer": "chu_tap_hoa", "herbalist": "chu_duoc", "armourer": "chu_giap", "peddler": "lai_buon", "bram": "bram", "wenna": "npc_01"}
func _people() -> void:
	for p in J.people:
		var a: Actor = Actor.make(WHO[p.who]) if WHO.has(p.who) else Cast.villager({"woman": 0, "farmer": 1, "granny": 2}[p.who], 3); add_child(a); a.position = Vector3(p.eye[0], p.eye[1], p.eye[2]); a.rotation.y = -deg_to_rad(p.yaw)
		if p.has("way"): walkers.append([a, p.way, 0.0])
		elif p.clip != "idle": a.hold(p.clip, 0.0)
		if not p.has("way"): crowd.append(Vector2(p.eye[0], p.eye[2]))
	for g in J.gates:      # where a road goes through the palisade there is a gate, and two of the watch before it; at the great gates a third on the stand
		var c := Vector3(g[0], g[1], g[2]); var u := Vector3(g[3], 0, g[5]); var x := Vector3(-u.z, 0, u.x); var half: float = g[6]; var big: bool = g[7]; var post := half + (.24 if big else .19); var face := atan2(u.x, u.z)
		for s in [-1.0, 1.0]: var o: Vector3 = c + x * s * (half - .15) + u * 1.75; _watch(o, face - s * .22); var l: Vector3 = c + x * s * post + u * (1.14 if big else .54); _lamp([l.x, c.y + 2.5, l.z], .5, 5.0)
		if big: var o := c + x * (post + 1.75) - u * 1.5; guards.append(_watch(o, face)); guards[-1].position.y = c.y + 3.02; crowd.pop_back()
		if big: var n := Label3D.new(); n.text = "Oakheart"; n.font = load("res://giao-dien/chu/GrenzeGotisch.ttf"); n.font_size = 128; n.pixel_size = .0034; n.modulate = Color(.09, .055, .03); n.outline_size = 0; n.shaded = true; n.double_sided = false; n.position = c + u * .815 + Vector3(0, 4.23, 0); n.rotation.y = face; add_child(n)
var guards := []; var watch := []
func _watch(o: Vector3, face: float) -> Actor: var a: Actor = Actor.make("linh_gac"); add_child(a); a.position = Vector3(o.x, height(o.x, o.z), o.z); a.rotation.y = face; watch.append(a); crowd.append(Vector2(o.x, o.z)); return a
var crowd := []
func _walk(dt: float) -> void:
	for w in walkers:      # one place a second, round and round; who meets Cai waits
		var a: Actor = w[0]; var stop := a.position.distance_to(hero.position) < 1.3 and (hero.position - a.position).dot(a.basis.z) > -0.2
		if not stop: w[2] = fmod(w[2] + dt, w[1].size() - 1.0)
		var i := int(w[2]); var p: Array = w[1][i]; var q: Array = w[1][i + 1]; var k: float = w[2] - i; var to := Vector3(lerpf(p[0], q[0], k), 0, lerpf(p[2], q[2], k)); to.y = height(to.x, to.z); a.pace = 0.0 if stop else Vector2(q[0] - p[0], q[2] - p[2]).length(); a.position = to; a.rotation.y = -deg_to_rad(lerpf(p[3], q[3], k))

# ---------------------------------------------------------------- Cai and the camera
func _process(dt: float) -> void:
	clock += dt; sails.rotate_object_local(Vector3.RIGHT, dt * TAU * 11.0 / float(J.long)); for l in fires: l.light_energy = 4.0 + sin(clock * 11.0) * .5 + sin(clock * 17.3) * .4
	_walk(dt); if not free: _go(dt); _look(dt)
	sort_in -= dt; if sort_in < 0: sort_in = 0.2; _sort(); note.text = "Oakheart    WASD walk   Shift run   Mouse drag turn   Wheel nearer, farther   1-7 views   0 Cai   Esc leave        %d fps" % Engine.get_frames_per_second()
func _go(dt: float) -> void:
	var d := Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)), float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP))).limit_length(1.0).rotated(-yaw)
	if auto != Vector2.ZERO: d = auto
	var v := d * (Hero.RUN if Input.is_physical_key_pressed(KEY_SHIFT) or auto != Vector2.ZERO else Hero.WALK); var was := Vector2(hero.position.x, hero.position.z); vel = vel.move_toward(v, 17.0 * dt); var p := was
	for ax in 2:      # each way alone, so that he slides along a wall
		var q := p; q[ax] += vel[ax] * dt
		if not _taken(q): p = q
		else: vel[ax] = 0
	hero.position = Vector3(p.x, lerpf(hero.position.y, height(p.x, p.y), 1.0 - exp(-22.0 * dt)), p.y); hero.speed = (p - was).length() / maxf(dt, .0001); hero.velocity = Vector3(vel.x, 0, vel.y)
	if d.length() > .1: hero.facing = lerp_angle(hero.facing, atan2(d.x, d.y), 1.0 - exp(-13.0 * dt))
	RenderingServer.global_shader_parameter_set("hero_pos", hero.position)
var vel := Vector2.ZERO
func _taken(q: Vector2) -> bool:
	if shut(q.x, q.y): return true
	for c: Vector2 in crowd: if c.distance_squared_to(q) < .36: return true
	return walkers.any(func(w): return Vector2(w[0].position.x, w[0].position.z).distance_squared_to(q) < .30 and Vector2(w[0].position.x, w[0].position.z).distance_to(q) < Vector2(w[0].position.x, w[0].position.z).distance_to(Vector2(hero.position.x, hero.position.z)))
func _look(dt: float) -> void:
	far = lerpf(far, far_to, 1.0 - exp(-8.0 * dt)); var o := hero.position + Vector3(0, 1.35, 0); var d := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)); var l := .6
	while l < far:
		var q := o + d * (l + .25)
		if roof(q) or q.y < height(q.x, q.z) + .2: break
		l += .15
	seen = minf(lerpf(seen, l, 1.0 - exp(-6.0 * dt)), l + .4); cam.fov = 45; cam.look_at_from_position(o + d * seen, o)
var seen := 11.0
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT): yaw -= e.relative.x * .005; pitch = clampf(pitch + e.relative.y * .004, -.15, 1.35)
	if e is InputEventMouseButton and e.pressed: far_to = clampf(far_to * (0.88 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.14 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else 1.0), 2.2, 45.0)
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_ESCAPE: get_tree().quit()
		if e.physical_keycode >= KEY_0 and e.physical_keycode <= KEY_7: view(e.physical_keycode - KEY_1)
func view(k: int) -> void:
	free = k >= 0; sun.directional_shadow_max_distance = 110; if not free: return
	var c: Dictionary = J.cams[k]; var o := Vector3(c.eye[0], c.eye[1], c.eye[2]); cam.fov = rad_to_deg(2 * atan(tan(deg_to_rad(c.fov / 2)) * 9 / 16)); cam.look_at_from_position(o, o + Vector3(c.fw[0], c.fw[1], c.fw[2])); sun.directional_shadow_max_distance = 260.0 if o.y - height(o.x, o.z) > 25 else 110.0; _sort()

# ---------------------------------------------------------------- pictures and trials
func _pictures(dir: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; DirAccess.make_dir_recursive_absolute(dir); note.hide(); var only := Array(OS.get_cmdline_user_args()).filter(func(a): return a.begins_with("goc=")); var l: Array = Array(only[0].substr(4).split(",")).map(func(s): return int(s)) if only else range(13); var secs := 0.0 if "nhanh" in OS.get_cmdline_user_args() else 3.0
	for k in l:
		if k < 8: view(k if k < 7 else -1)
		else: _before(k - 8); var from := Time.get_ticks_msec()
		for i in (6 if secs == 0.0 else 60): await get_tree().process_frame
		var t := Time.get_ticks_usec(); var n := 0
		while Time.get_ticks_usec() - t < secs * 1e6: await get_tree().process_frame; n += 1
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/lang_%d.png" % [dir, k]); print("VIEW ", k, " fps ", roundi(n / maxf(secs, .001)), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
func _before(k: int) -> void:      # from the road, looking in through a gate
	free = true; var g: Array = J.gates[k]; var c := Vector3(g[0], g[1], g[2]); var u := Vector3(g[3], 0, g[5]); var x := Vector3(-u.z, 0, u.x); var o := c + u * 11.0 + x * 3.0; cam.fov = 45; cam.look_at_from_position(Vector3(o.x, height(o.x, o.z) + 2.0, o.z), c + Vector3(0, 2.3, 0)); _sort()
func _trial() -> void:
	set_process(false); var bad := 0; var went := 0.0; var stuck := 0; var seen_ := {}; var r := RandomNumberGenerator.new(); r.seed = 5
	for i in 60000:      # a thousand seconds of running about, in steps of a sixtieth
		if i % 90 == 0: auto = Vector2.from_angle(r.randf() * TAU) if i % 360 else (Vector2(8, -12) - Vector2(hero.position.x, hero.position.z)).normalized()
		var was := hero.position; _walk(1.0 / 60); _go(1.0 / 60); went += Vector2(was.x - hero.position.x, was.z - hero.position.z).length(); seen_[Vector2i(int(hero.position.x / 4), int(hero.position.z / 4))] = true
		if shut(hero.position.x, hero.position.z): bad += 1
		if absf(hero.position.y - height(hero.position.x, hero.position.z)) > .5: stuck += 1
	print("TRIAL ran ", roundi(went), " m over ", seen_.size(), " squares of 4 m, in a wall ", bad, " times, off the ground ", stuck, " times"); get_tree().quit()
