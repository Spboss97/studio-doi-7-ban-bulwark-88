extends Node3D
## The swamp camp, put together layer by layer: 1 land, 2 low plants, 3 water, 4 bridges, 5 standing things, 6 hero, 7 light and mist.
## Keys 1 to 7 in the game show the picture up to that layer. After "--": test | shots DIR | layers DIR | fps

const LAYERS := ["1-nen-dat", "2-co-va-cay-thap", "3-nuoc", "4-cau", "5-cay-va-do-vat", "6-nhan-vat", "7-anh-sang-va-suong"]
var layer: Array[Node3D] = []
var hero := Hero.new(); var cam := Camera3D.new(); var far := 15.5; var aim := Vector3.ZERO; var free_cam := false
var sun := DirectionalLight3D.new(); var env := Environment.new(); var plain := Environment.new(); var we := WorldEnvironment.new()
var ground_mat: ShaderMaterial; var taken := []; var lamps := []; var rng := RandomNumberGenerator.new(); var solids := StaticBody3D.new(); var hint := Label.new()
var things := {}

func sm(file: String, set_ := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % file)
	for k in set_: m.set_shader_parameter(k, set_[k])
	return m

func _ready() -> void:
	var t0 := Time.get_ticks_msec(); rng.seed = 2100
	for a in [["left", KEY_A, KEY_LEFT], ["right", KEY_D, KEY_RIGHT], ["up", KEY_W, KEY_UP], ["down", KEY_S, KEY_DOWN], ["run", KEY_SHIFT, KEY_SHIFT], ["hit", KEY_SPACE, KEY_J]]:
		InputMap.add_action(a[0])
		for k in [a[1], a[2]]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a[0], e)
	for nm in LAYERS: var q := Node3D.new(); q.name = nm; add_child(q); layer.append(q)
	layer[4].add_child(solids); Land.make(); _light(); _land(); _bridges(); _things(); _plants(); _air()
	hero.build(); layer[5].add_child(hero); hero.place(Vector3(-10.4, 0, 1.0), 0.45)
	cam.fov = 32; cam.near = 0.5; cam.far = 120; add_child(cam); cam.make_current(); aim = hero.global_position; _camera(1.0)
	var ui := CanvasLayer.new(); add_child(ui); hint.text = "WASD / mũi tên: đi    Shift: chạy    Space: đâm thương    Lăn chuột: phóng to    1–7: xem từng lớp"; hint.position = Vector2(24, 860); hint.add_theme_font_size_override("font_size", 18); hint.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); hint.modulate = Color(1, 1, 1, 0.75); ui.add_child(hint)
	print("built in ", Time.get_ticks_msec() - t0, " ms")
	var args := OS.get_cmdline_user_args()
	if args: await get_tree().process_frame; call("_do_" + args[0], args[1] if args.size() > 1 else "")

func show_layers(n: int) -> void:
	for i in 7: layer[i].visible = i < n
	ground_mat.set_shader_parameter("grass_on", 1.0 if n > 1 else 0.0); we.environment = env if n > 6 else plain; sun.shadow_enabled = n > 6; sun.light_energy = 1.9 if n > 6 else 0.55; sun.light_color = Color("ffd2a0") if n > 6 else Color.WHITE

# ---------------------------------------------------------------- light
func _light() -> void:
	sun.light_color = Color("ffd2a0"); sun.light_energy = 1.9; sun.shadow_enabled = true; sun.shadow_blur = 1.3; sun.shadow_bias = 0.03; sun.shadow_normal_bias = 1.2; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 48; sun.light_angular_distance = 0.6; sun.light_volumetric_fog_energy = 1.3
	add_child(sun); sun.look_at_from_position(Vector3.ZERO, Vector3(0.66, -0.70, -0.30))   # one sun: from the upper left, a little before the picture
	var sky := Sky.new(); var pm := ProceduralSkyMaterial.new(); pm.sky_top_color = Color("5b7484"); pm.sky_horizon_color = Color("c9b08c"); pm.ground_bottom_color = Color("37413c"); pm.ground_horizon_color = Color("8d8470"); pm.sun_angle_max = 12; sky.sky_material = pm
	env.background_mode = Environment.BG_COLOR; env.background_color = Color("8fa09c"); env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("8fa8b8"); env.ambient_light_energy = 0.55; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.12; env.tonemap_white = 5.0; env.ssao_enabled = true; env.ssao_radius = 0.9; env.ssao_intensity = 2.4; env.ssao_power = 1.4; env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_bloom = 0.03; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true; env.adjustment_saturation = 1.08; env.adjustment_contrast = 1.05
	env.fog_enabled = true; env.fog_light_color = Color("93a7a4"); env.fog_light_energy = 0.85; env.fog_density = 0.0; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_depth_begin = 17.0; env.fog_depth_end = 46.0; env.fog_depth_curve = 1.25; env.fog_density = 0.9; env.fog_sun_scatter = 0.1
	env.volumetric_fog_enabled = true; env.volumetric_fog_density = 0.006; env.volumetric_fog_albedo = Color("c4d2cf"); env.volumetric_fog_length = 46; env.volumetric_fog_anisotropy = 0.25; env.volumetric_fog_ambient_inject = 0.35
	plain.background_mode = Environment.BG_COLOR; plain.background_color = Color("b9bfbb"); plain.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; plain.ambient_light_color = Color.WHITE; plain.ambient_light_energy = 0.75; plain.tonemap_mode = Environment.TONE_MAPPER_FILMIC; plain.sky = sky; plain.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	we.environment = env; add_child(we)

func lamp(p: Vector3, col: Color, energy: float, reach: float, shadow := true) -> void:
	var l := OmniLight3D.new(); l.position = p; l.light_color = col; l.light_energy = energy; l.omni_range = reach; l.omni_attenuation = 1.25; l.shadow_enabled = shadow; l.shadow_bias = 0.04; l.shadow_blur = 1.6; l.light_size = 0.08; l.light_volumetric_fog_energy = 1.6; l.distance_fade_enabled = true; l.distance_fade_begin = 34; l.distance_fade_length = 6; layer[6].add_child(l); lamps.append([l, energy, rng.randf() * 10, p])

# ---------------------------------------------------------------- land, water, bridges
func _land() -> void:
	ground_mat = sm("ground"); var g := MeshInstance3D.new(); var m := Land.mesh(); m.surface_set_material(0, ground_mat); g.mesh = m; layer[0].add_child(g)
	var w := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2((Land.NX - 1) * Land.STEP, (Land.NZ - 1) * Land.STEP); w.mesh = pl; w.position = Vector3(Land.X0 + pl.size.x / 2, Land.WATER, Land.Z0 + pl.size.y / 2); w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	w.material_override = sm("water", {"land": Land.picture(), "area": Vector4(Land.X0 - Land.STEP / 2, Land.Z0 - Land.STEP / 2, Land.NX * Land.STEP, Land.NZ * Land.STEP), "level": Land.WATER}); layer[2].add_child(w)

func solid(p: Vector3, turn: float, size: Vector2) -> void:   # what stops feet: a round foot (size.y = 0) or a square one
	var c := CollisionShape3D.new()
	if size.y == 0: var s := CylinderShape3D.new(); s.radius = size.x; s.height = 5; c.shape = s
	else: var s := BoxShape3D.new(); s.size = Vector3(size.x, 5, size.y); c.shape = s
	c.position = p + Vector3(0, 0.8, 0); c.rotation.y = turn; solids.add_child(c); taken.append([Vector2(p.x, p.z), maxf(size.x, size.x / 2 if size.y else 0.0) * (0.62 if size.y else 1.0) + 0.05])

func _bridges() -> void:
	var mt := sm("thing", {"mossy": 0.45, "grounded": 0.0})
	for b in Land.BRIDGES:
		var a: Vector2 = b[0]; var e: Vector2 = b[1]; var q := MeshInstance3D.new(); var turn := atan2(e.x - a.x, e.y - a.y); q.mesh = Props.bridge(31 + int(a.x), a.distance_to(e), b[2]).mesh(mt); q.position = Vector3(a.x, 0, a.y); q.rotation.y = turn; layer[3].add_child(q)
		var d := (e - a).normalized(); var mid := (a + e) / 2
		for sg in [-1.0, 1.0]: var o: Vector2 = mid + d.orthogonal() * sg * (b[2] + 0.02); solid(Vector3(o.x, 0, o.y), turn, Vector2(0.16, a.distance_to(e) - 0.1))
		for i in 6: taken.append([a.lerp(e, i / 5.0), b[2] + 0.35])

# ---------------------------------------------------------------- standing things
func put(m: Array, x: float, z: float, turn := 0.0, size := Vector2.ZERO, scale_ := 1.0, y := INF, off := Vector2.ZERO) -> Node3D:
	var q := Node3D.new(); q.position = Vector3(x, Land.h(x, z) if y == INF else y, z); q.rotation.y = turn; q.scale = Vector3.ONE * scale_; layer[4].add_child(q)
	for me in m: var i := MeshInstance3D.new(); i.mesh = me; q.add_child(i)
	if size != Vector2.ZERO: var o := off.rotated(-turn); solid(Vector3(x + o.x, 0, z + o.y), turn, size * scale_)
	return q

func _things() -> void:
	var low := sm("thing", {"mossy": 0.35}); var tall := sm("thing", {"mossy": 0.30, "window": 1.0}); var old := sm("thing", {"mossy": 1.0, "window": 1.0}); var stone := sm("thing", {"mossy": 1.0}); var leaves := sm("plant", {"sway": 0.30, "push": 0.0, "window": 1.0, "lucent": 0.55}); var clean := sm("thing", {"mossy": 0.0, "window": 1.0})
	put([Props.tent(3, true).mesh(clean)], -15.9, -3.6, 0.42, Vector2(2.75, 3.1)); lamp(Vector3(-15.4, 0.95, -3.0), Color("ffac55"), 0.9, 3.6, false)
	put([Props.yurt(4).mesh(clean)], -17.0, 2.6, 0.95, Vector2(1.72, 0)); lamp(Vector3(-16.2, 0.9, 3.0), Color("ffa04a"), 0.8, 3.4, false)
	put([Props.stall(5).mesh(clean)], -11.0, -4.0, 0.04, Vector2(2.75, 1.5), 1.0, INF, Vector2(0, 0.05))
	put([Props.forge(6).mesh(tall)], -7.5, -3.9, 0.12, Vector2(1.85, 1.45)); lamp(Vector3(-7.35, 0.95, -2.95), Color("ff7a2c"), 3.0, 6.0)
	put([Props.anvil(7).mesh(low)], -6.8, -2.15, 0.5, Vector2(0.33, 0)); put([Props.trough(8).mesh(low)], -8.9, -2.75, 1.35, Vector2(1.1, 0.5))
	put([Props.fire(9).mesh(low)], -12.9, -0.9, 0, Vector2(0.74, 0)); lamp(Vector3(-12.9, 0.85, -0.9), Color("ff8a35"), 4.2, 8.5)
	put([Props.bench(10).mesh(low)], -14.6, -1.05, 1.35, Vector2(1.5, 0.42)); put([Props.bench(11).mesh(low)], -13.2, -2.6, 0.12, Vector2(1.5, 0.42))
	put([Props.goods(12).mesh(low)], -18.3, -1.5, 0.35, Vector2(1.55, 1.15), 1.0, INF, Vector2(0, 0.12)); put([Props.barrels(13).mesh(low)], -10.2, 2.7, -0.3, Vector2(1.3, 1.0), 1.0, INF, Vector2(0.08, 0.15)); put([Props.goods(14).mesh(low)], -13.1, -4.5, -0.25, Vector2(1.5, 1.1), 0.9, INF, Vector2(0, 0.1))
	for q in [[-8.9, 1.75, -0.35, false], [-1.7, -1.75, 0.3, false], [-15.9, 4.6, 0.2, false], [-0.9, 8.0, 2.6, true], [7.6, -1.5, 0.2, true], [17.0, 2.35, 2.9, true]]:
		put([Props.lantern(20 + int(q[0]), q[3]).mesh(tall)], q[0], q[1], q[2], Vector2(0.17, 0)); var o := Vector2(0.6, 0).rotated(-q[2]); lamp(Vector3(q[0] + o.x, Land.h(q[0], q[1]) + 1.93, q[1] + o.y), Color("6fd8c4") if q[3] else Color("ffa24a"), 2.3, 6.2)
	put([Props.hut(15).mesh(tall)], 9.4, -13.0, -0.22, Vector2.ZERO, 1.15, -0.35); lamp(Vector3(10.0, 1.4, -11.0), Color("ffb052"), 2.0, 5.5, false)
	put([Props.boat(16).mesh(low)], 3.3, -8.6, 0.5, Vector2(2.6, 0.8), 1.0, -0.36)
	put([Props.pillar(17, 2.7, 1.0).mesh(old)], 18.1, -2.05, 0, Vector2(1.05, 1.05)); put([Props.pillar(18, 1.6, 0.0).mesh(old)], 18.2, 2.15 + 1.5, 0.05, Vector2(1.05, 1.05)); put([Props.sign_(19).mesh(low)], 15.4, 1.75, -0.12, Vector2(0.14, 0))
	# trees: seven shapes, turned and sized each time
	var tr := {}
	for q in [["w1", "willow", 41], ["w2", "willow", 45], ["c1", "crown", 52], ["c2", "crown", 57], ["s1", "snag", 63], ["s2", "snag", 68]]: var t: Array = Props.tree(q[1], q[2]); tr[q[0]] = [t[0].mesh(old), t[1].mesh(leaves)] if t[1].v.size() else [t[0].mesh(old)]
	for q in [["w1", -18.5, -6.3, 1.0], ["c1", -13.6, -6.9, 0.95], ["s1", -9.2, -6.9, 0.95], ["w2", 0.6, -6.6, 1.0], ["c2", 5.3, -6.7, 0.95], ["s2", 11.4, -6.3, 1.0], ["w1", 14.6, -6.6, 1.05], ["c1", 18.7, -5.8, 1.0], ["s1", 3.9, 3.4, 0.85], ["w2", 17.6, 6.9, 0.95], ["c2", 7.8, 10.8, 0.9], ["s2", -6.0, 11.2, 0.9], ["w1", 14.6, 11.5, 0.95], ["c1", -18.2, 11.4, 0.9], ["c2", -7.6, 7.9, 0.8]]: put(tr[q[0]], q[1], q[2], rng.randf() * TAU, Vector2(0.62 if q[0][0] == "w" else 0.48, 0), q[3])
	for q in [["w2", -22.5, -4.0], ["c1", -23.5, 1.0], ["s1", -22, 5.5], ["w1", -25, 10], ["c2", -27.5, -2], ["w2", 23.8, -4.2], ["s2", 22.4, 4.4], ["c2", 25.8, 5.2], ["w1", 24.5, 9.8], ["c1", 28.6, -2.8], ["s1", 29, 3], ["s1", -9.5, -14.5], ["s2", 2.4, -15.6], ["s1", -16.5, -15.5], ["w2", 17.5, -15], ["w1", -22, -13.5], ["s2", 24, -13], ["c1", -4.4, -20], ["w2", 9, -23], ["s1", 17, -22]]: put(tr[q[0]], q[1], q[2], rng.randf() * TAU, Vector2.ZERO, rng.randf_range(0.9, 1.15), maxf(Land.h(q[1], q[2]), -0.75))
	for q in [[2.9, -3.3, 1.0], [10.9, 2.6, 0.9], [-3.6, 5.9, 0.85], [16.8, -3.9, 1.1], [8.2, 8.5, 0.8], [-17.6, 9.9, 0.8], [0.6, 11.3, 1.0]]: put([Props.rocks(int(q[0] * 7) + 90).mesh(stone)], q[0], q[1], rng.randf() * TAU, Vector2(0.78, 0), q[2])
	for q in [[6.4, 3.5], [-11.7, 7.9 + 3.3], [13.4, -3.6]]: put([Props.stump(int(q[0]) + 60).mesh(stone)], q[0], q[1], rng.randf() * TAU, Vector2(0.44, 0))
	put([Props.fallen(71).mesh(stone)], 12.8, 9.6, 0.25, Vector2(3.0, 0.55)); put([Props.fallen(72).mesh(stone)], 5.4, -4.4, -0.3, Vector2(3.0, 0.55))

# ---------------------------------------------------------------- plants
func free_at(p: Vector2, r := 0.0) -> bool:
	for q in taken: if p.distance_squared_to(q[0]) < (q[1] + r) * (q[1] + r): return false
	return true

func scatter(kinds: Array, where: Dictionary, holder: Node3D, shadow: bool, sees := 0.0) -> void:   # where: chunk -> list of [kind, Transform3D]
	for ch in where:
		for k in kinds.size():
			var l: Array = where[ch].filter(func(q): return q[0] == k)
			if l.is_empty(): continue
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = kinds[k]; mm.instance_count = l.size()
			for i in l.size(): mm.set_instance_transform(i, l[i][1])
			var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 0.6; holder.add_child(n)

func _plants() -> void:
	var gm := sm("plant", {"grassy": 1.0, "sway": 0.13, "lucent": 0.35}); var rm := sm("plant", {"sway": 0.34, "lucent": 0.4}); var fm := sm("plant", {"sway": 0.12, "lucent": 0.35}); var lm := sm("plant", {"sway": 0.0, "push": 0.0, "lucent": 0.1})
	var sets := {"g": {}, "r": {}, "f": {}, "l": {}, "d": {}}
	var add := func(s: String, k: int, x: float, z: float, y: float, sc: float) -> void:
		var ch := Vector2i(floori(x / 9.0), floori(z / 9.0))
		if not sets[s].has(ch): sets[s][ch] = []
		sets[s][ch].append([k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc * rng.randf_range(0.85, 1.2), sc)), Vector3(x, y, z))])
	for i in 78000:
		var x := rng.randf_range(-27, 27); var z := rng.randf_range(-10, 17); var g := Land.grassiness(x, z)
		if g * 1.15 - 0.12 > rng.randf() and free_at(Vector2(x, z)): add.call("g", rng.randi() % 4, x, z, Land.h(x, z), rng.randf_range(0.75, 1.25) * (0.7 + 0.45 * g))
	for i in 7000:   # reeds stand along the banks, in groups
		var x := rng.randf_range(-27, 27); var z := rng.randf_range(-12.5, 18); var d := Land.depth(x, z); var gr := Land._n.get_noise_2d(x * 2.2 + 90, z * 2.2)
		if d > -0.13 and d < 0.42 and gr > 0.05 and rng.randf() < 0.62 and Land.trodden(x, z) < 0.1 and free_at(Vector2(x, z), 0.15): add.call("r", rng.randi() % 3, x, z, Land.h(x, z), rng.randf_range(0.65, 1.05))
	for i in 1500:
		var x := rng.randf_range(-26, 26); var z := rng.randf_range(-8, 14)
		if Land.grassiness(x, z) > 0.55 and Land._n.get_noise_2d(x * 1.7 - 70, z * 1.7) > 0.12 and rng.randf() < 0.5 and free_at(Vector2(x, z), 0.05): add.call("f", rng.randi() % 3, x, z, Land.h(x, z), rng.randf_range(0.6, 1.1))
	var pads := []
	for i in 5000:
		var x := rng.randf_range(-26, 26); var z := rng.randf_range(-19, 19); var d := Land.depth(x, z)
		if d > 0.45 and Land._n.get_noise_2d(x * 1.5 + 300, z * 1.5) > 0.16 and Land.deck(x, z) < -9 and pads.all(func(q): return q.distance_to(Vector2(x, z)) > 0.85) and pads.size() < 130: pads.append(Vector2(x, z)); add.call("l", rng.randi() % 4, x, z, Land.WATER + 0.005, rng.randf_range(0.8, 1.25))
	for i in 5200:
		var x := rng.randf_range(-24, 24); var z := rng.randf_range(-9, 15)
		if Land.depth(x, z) < 0 and Land.deck(x, z) < -9 and Land._n.get_noise_2d(x * 1.2 + 30, z * 1.2) > -0.05: add.call("d", rng.randi() % 2, x, z, Land.h(x, z), rng.randf_range(0.7, 1.3))
	scatter([1, 2, 3, 4].map(func(i): return Props.grass(i).mesh(gm)), sets.g, layer[1], false); scatter([1, 2, 3].map(func(i): return Props.reed(i).mesh(rm)), sets.r, layer[1], true); scatter([1, 2, 3].map(func(i): return Props.fern(i).mesh(fm)), sets.f, layer[1], true); scatter([1, 2, 3, 4].map(func(i): return Props.lily(i).mesh(lm)), sets.l, layer[2], false); scatter([1, 2].map(func(i): return Props.litter(i).mesh(lm)), sets.d, layer[1], false)
	for s in sets: var n := 0; for ch in sets[s]: n += sets[s][ch].size(); things[s] = n
	print("plants ", things)

# ---------------------------------------------------------------- fire, smoke, sparks, mist
func _soft(c: Color) -> GradientTexture2D: var g := Gradient.new(); g.colors = PackedColorArray([c, Color(c, c.a * 0.45), Color(c, 0)]); g.offsets = PackedFloat32Array([0, 0.45, 1]); var t := GradientTexture2D.new(); t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1.0, 0.5); return t

func puffs(p: Vector3, n: int, life: float, size: float, rise: float, col: Color, add_ := false, box := Vector3(0.08, 0.02, 0.08), wind := 0.45, turb := 0.0, grow := true) -> void:
	var g := GPUParticles3D.new(); g.position = p; g.amount = n; g.lifetime = life; g.preprocess = life; g.visibility_aabb = AABB(Vector3(-9, -3, -9), Vector3(18, 14, 18)); var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = box; m.direction = Vector3.UP; m.spread = 12; m.initial_velocity_min = rise * 0.7; m.initial_velocity_max = rise; m.gravity = Vector3(wind, 0, wind * 0.25); m.angle_min = 0; m.angle_max = 360; m.scale_min = 0.7; m.scale_max = 1.3
	if grow: var c := Curve.new(); c.add_point(Vector2(0, 0.25)); c.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = c; m.scale_curve = ct
	var gr := Gradient.new(); gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); gr.offsets = PackedFloat32Array([0, 0.18, 1]); var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt
	if turb > 0: m.turbulence_enabled = true; m.turbulence_noise_strength = turb; m.turbulence_noise_scale = 2.5
	var q := QuadMesh.new(); q.size = Vector2.ONE * size; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.albedo_texture = _soft(Color.WHITE); mt.albedo_color = col; mt.vertex_color_use_as_albedo = true; mt.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if add_ else BaseMaterial3D.BLEND_MODE_MIX
	q.material = mt; g.process_material = m; g.draw_pass_1 = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(g)

func _air() -> void:
	for q in [[Vector3(-12.9, 0.46, -0.9), Vector2(0.95, 1.05), 3], [Vector3(-7.38, 0.80, -3.35), Vector2(0.75, 0.5), 2]]:
		for i in q[2]: var f := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = q[1] * (1.0 - 0.18 * i); f.mesh = m; f.material_override = sm("flame", {"seed": i * 3.7 + q[0].x, "power": 2.0}); f.position = q[0] + Vector3((i - 1) * 0.10, 0, 0.05 * i); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(f)
	puffs(Vector3(-7.5, 3.6, -3.9), 34, 5.5, 1.5, 0.75, Color(0.36, 0.38, 0.40, 0.34)); puffs(Vector3(-12.9, 1.5, -0.9), 16, 3.6, 0.9, 0.65, Color(0.45, 0.45, 0.45, 0.13)); puffs(Vector3(-12.9, 0.6, -0.9), 22, 1.7, 0.045, 1.3, Color(1.0, 0.55, 0.15), true, Vector3(0.25, 0.1, 0.25), 0.3, 0.8, false); puffs(Vector3(-7.35, 0.9, -3.1), 9, 1.1, 0.035, 0.9, Color(1.0, 0.6, 0.2), true, Vector3(0.3, 0.1, 0.1), 0.2, 0.9, false)
	for q in [Vector3(11.8, 0.5, 6.7), Vector3(-4.5, 0.5, 3.0), Vector3(2, 0.6, -8.2), Vector3(-16, 0.6, 8), Vector3(5, 0.6, 12.5)]: puffs(q, 16, 7.0, 0.075, 0.12, Color(0.78, 0.95, 0.45), true, Vector3(3.2, 0.5, 1.8), 0.0, 0.35, false)
	var nt := NoiseTexture3D.new(); nt.width = 48; nt.height = 24; nt.depth = 48; nt.seamless = true; var n := FastNoiseLite.new(); n.frequency = 0.05; nt.noise = n
	for q in [[Vector3(0, -0.1, -15), Vector3(74, 2.6, 17), 0.16], [Vector3(0, -0.2, 18), Vector3(74, 1.5, 9), 0.10], [Vector3(11.8, -0.15, 6.7), Vector3(8, 1.0, 6), 0.10]]: var f := FogVolume.new(); f.size = q[1]; f.position = q[0]; f.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID if q[2] == 0.10 and q[1].x < 20 else RenderingServer.FOG_VOLUME_SHAPE_BOX; var m := FogMaterial.new(); m.density = q[2]; m.albedo = Color("c7d6d3"); m.height_falloff = 1.1; m.edge_fade = 0.35; m.density_texture = nt; f.material = m; layer[6].add_child(f)

# ---------------------------------------------------------------- every frame
func _camera(k: float) -> void:
	if not free_cam: aim = aim.lerp(hero.global_position + Vector3(0, 0.7, 0), k); aim.x = clampf(aim.x, -17, 17)
	cam.global_position = aim + Vector3(0, sin(deg_to_rad(43)), cos(deg_to_rad(43))) * far; cam.look_at(aim)
	RenderingServer.global_shader_parameter_set("hero_pos", hero.global_position); RenderingServer.global_shader_parameter_set("cam_pos", cam.global_position)

func _process(dt: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	for l in lamps: var o: float = l[2]; var w := sin(t * 9.1 + o) * 0.5 + sin(t * 15.7 + o * 3) * 0.3 + sin(t * 4.3 + o * 7) * 0.4; l[0].light_energy = l[1] * (1 + 0.10 * w); l[0].position = l[3] + Vector3(w * 0.012, 0, sin(t * 7 + o) * 0.012)
	_camera(1 - exp(-7.0 * dt))

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: far = maxf(4.0, far * 0.92)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: far = minf(24.0, far * 1.08)
		if e.button_index == MOUSE_BUTTON_LEFT: hero.hit()
	if e is InputEventKey and e.pressed and e.keycode >= KEY_1 and e.keycode <= KEY_7: show_layers(e.keycode - KEY_0)

# ---------------------------------------------------------------- pictures and tests
func snap(file: String, frames := 40) -> void:
	for i in frames: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(file); print("shot ", file.get_file())

func _do_layers(dir: String) -> void:
	hint.visible = false; hero.place(Vector3(-5.2, 0, 0.1), 0.9); far = 21; aim = hero.global_position
	for i in 7: show_layers(i + 1); await snap(dir + "/lop-%s.png" % LAYERS[i], 60 if i == 6 else 12)
	get_tree().quit()

func _do_shots(dir: String) -> void:
	hint.visible = false
	var only := OS.get_cmdline_user_args().slice(2)
	for q in [["trai", -11.6, 0.9, 0.5, 15.5], ["cau", -5.3, 0.0, 1.4, 14.0], ["bai-dat", 8.5, 0.6, 1.2, 15.5], ["ao", 9.4, 4.0, 2.6, 15.5], ["cong", 16.6, 0.1, 1.57, 15.5], ["ho", 2.0, -5.2, 3.0, 15.5], ["bo-nam", -12.0, 10.0, -1.57, 15.5], ["sau-cay", 14.7, -7.6 + 0.1, 0.3, 15.5], ["nhan-vat", -11.2, 1.5, 0.35, 4.2], ["nhan-vat-lung", -11.2, 1.5, 2.6, 4.2]]:
		if only and not q[0] in only: continue
		hero.place(Vector3(q[1], 0, q[2]), q[3]); far = q[4]; aim = hero.global_position + Vector3(0, 0.7, 0); await snap(dir + "/%s.png" % q[0])
	for q in [["chay", 4.6], ["dam", 4.6]]:   # moving: he runs, he strikes
		if only and not q[0] in only: continue
		hero.place(Vector3(-13.0, 0, 1.6), 1.2); hero.driven = true; far = q[1]
		for i in 34: hero.step(Vector2(0.93, 0.30), true, 1 / 60.0); await get_tree().physics_frame
		if q[0] == "dam":
			hero.velocity = Vector3.ZERO; hero.speed = 0; hero.hit()
			while hero.strike >= 0 and hero.strike < 0.50: await get_tree().process_frame
		aim = hero.global_position + Vector3(0, 0.7, 0); _camera(1.0); await snap(dir + "/%s.png" % q[0], 1); hero.driven = false
	get_tree().quit()

func _do_fps(_d: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	for q in [["trai", -11.6, 0.9], ["cau", -5.3, 0.0], ["bai-dat", 8.5, 0.6], ["ho", 2.0, -5.2]]:
		hero.place(Vector3(q[1], 0, q[2])); aim = hero.global_position; await get_tree().create_timer(1.5).timeout; var f := Engine.get_frames_drawn(); var t := Time.get_ticks_usec(); await get_tree().create_timer(4).timeout; print("fps ", q[0], " ", snappedf((Engine.get_frames_drawn() - f) * 1e6 / (Time.get_ticks_usec() - t), 0.1))
	get_tree().quit()

func _do_test(_d: String) -> void:
	hero.driven = true; await get_tree().physics_frame; await get_tree().physics_frame; var bad := 0; var dt := 1 / 60.0; var space := get_world_3d().direct_space_state; var probe := PhysicsShapeQueryParameters3D.new(); var cy := CylinderShape3D.new(); cy.radius = 0.22; cy.height = 1.2; probe.shape = cy; probe.exclude = [hero.get_rid()]
	var wrong := func() -> String:
		var p := hero.global_position; probe.transform = Transform3D(Basis.IDENTITY, p + Vector3(0, 1.0, 0))
		if space.intersect_shape(probe, 1): return "inside a thing at %s" % p
		if not Hero.dry(Vector2(p.x, p.z)): return "in deep water at %s" % p
		return ""
	var walk := func(nm: String, pts: Array) -> int:   # follows a road; every stretch must be done in time
		hero.place(Vector3(pts[0].x, 0, pts[0].y)); var steps := 0
		for q in pts.slice(1):
			var n := 0
			while Vector2(hero.global_position.x, hero.global_position.z).distance_to(q) > 0.3:
				hero.step((q - Vector2(hero.global_position.x, hero.global_position.z)).normalized(), true, dt); n += 1; steps += 1
				var w: String = wrong.call()
				if w: print("FAIL ", nm, " ", w); return 1
				if n > 900: print("FAIL ", nm, " stuck at ", hero.global_position, " on the way to ", q); return 1
		print("ok   ", nm, " in ", snappedf(steps * dt, 0.1), " s"); return 0
	bad += walk.call("camp - bridge - gate", [Vector2(-11, 1.2), Vector2(-8.6, 0.1), Vector2(-2.3, 0), Vector2(5, 0.7), Vector2(13, -0.2), Vector2(19.0, 0.2)]); bad += walk.call("gate - bridge - camp", [Vector2(19.0, 0.2), Vector2(13, -0.2), Vector2(5, 0.7), Vector2(-2.3, 0), Vector2(-8.6, 0.1), Vector2(-11, 1.2)]); bad += walk.call("south road and small bridge", [Vector2(1.4, 0.4), Vector2(2.2, 4.2), Vector2(-2.4, 8.7), Vector2(-10.5, 9.9), Vector2(-14.4, 9.9), Vector2(-14.4, 4.6), Vector2(-14.0, 1.2)])
	var n := 0; var seen := {}; rng.seed = 5
	for k in 140:   # wander: thrown in anywhere dry, pushing in changing directions
		var p := Vector2(rng.randf_range(-19, 19), rng.randf_range(-8, 13)); hero.place(Vector3(p.x, 0, p.y))
		if not Hero.dry(p) or Land.deck(p.x, p.y) > -9 or space.intersect_shape(probe, 1).size() < 0: continue
		probe.transform = Transform3D(Basis.IDENTITY, hero.global_position + Vector3(0, 1, 0)); cy.radius = 0.4; var inside := space.intersect_shape(probe, 1).size() > 0; cy.radius = 0.22
		if inside: continue
		var d := Vector2.RIGHT.rotated(rng.randf() * TAU)
		for i in 420:
			if i % 45 == 0: d = Vector2.RIGHT.rotated(rng.randf() * TAU)
			hero.step(d, true, dt); n += 1; var w: String = wrong.call()
			if w and not seen.has(w.left(40)): seen[w.left(40)] = 1; print("FAIL wander ", w); bad += 1; break
	print("wandered ", n, " steps"); print("things that stop feet: ", solids.get_child_count())
	if solids.get_child_count() < 40: print("FAIL too few things"); bad += 1
	var passed := 0   # walk straight at every thing from the four sides: he must never come out on the other side in a straight line
	for c in solids.get_children():
		for a in 4:
			var d := Vector2.RIGHT.rotated(a * PI / 2 + 0.2); var o := Vector2(c.position.x, c.position.z); var from := o - d * 2.6
			if not Hero.dry(from): continue
			probe.transform = Transform3D(Basis.IDENTITY, Vector3(from.x, 1.0, from.y)); cy.radius = 0.4; var full := space.intersect_shape(probe, 1).size() > 0; cy.radius = 0.22
			if full: continue
			hero.place(Vector3(from.x, 0, from.y))
			for i in 90: hero.step(d, true, dt); if Vector2(hero.global_position.x, hero.global_position.z).distance_to(o) < 0.12: passed += 1; print("FAIL walked into the middle of ", c.position); break
	print("walked at every thing, passed through ", passed); bad += passed
	var slow := 0.0; hero.place(Vector3(8.6, 0, -2.9)); for i in 30: hero.step(Vector2.RIGHT, false, dt)
	slow = hero.speed; print("ok   puddle slows him: ", snappedf(slow, 0.01)) if slow < 1.6 and slow > 0.8 else print("FAIL puddle speed ", slow); bad += int(slow >= 1.6 or slow <= 0.8)
	print("RESULT ", "OK" if bad == 0 else "%d FAULTS" % bad); get_tree().quit(0 if bad == 0 else 1)
