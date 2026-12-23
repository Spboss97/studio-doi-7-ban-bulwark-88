extends Node3D
## The swamp camp, put together layer by layer: 1 land, 2 low plants, 3 water, 4 bridges, 5 standing things, 6 hero, 7 light and mist.
## Keys 1 to 7 in the game show the picture up to that layer. After "--": test | quest [part] | shots DIR | layers DIR | play DIR | bag DIR | fps

const LAYERS := ["1-nen-dat", "2-co-va-cay-thap", "3-nuoc", "4-cau", "5-cay-va-do-vat", "6-nhan-vat", "7-anh-sang-va-suong"]
var layer: Array[Node3D] = []
var hero := Hero.new(); var cam := Camera3D.new(); var far := 15.5; var aim := Vector3.ZERO; var free_cam := false
var sun := DirectionalLight3D.new(); var env := Environment.new(); var plain := Environment.new(); var we := WorldEnvironment.new()
var ground_mat: ShaderMaterial; var taken := []; var lamps := []; var rng := RandomNumberGenerator.new(); var solids := StaticBody3D.new(); var hint := Label.new()
var things := {}; var plan := {}; var fires := []; var smokes := []
var folk: Array[Folk] = []; var partner: Folk; var near_one: Folk; var close := 0.0; var ask := Label.new(); var box := PanelContainer.new(); var says := Label.new(); var speaker := Label.new()
var story := Adventure.new()                   # monsters, chests, the bag (scripts/adventure.gd)

const AMBER := Color("ffa24a"); const GHOST := Color("6fd8c4")
# kind -> stuff, foot (radius, 0) or (width, depth), middle of the foot, lamps [place, colour, strength, reach, shadow], where: 0 dry land, 1 water
const KINDS := {
	"tent": ["clean", Vector2(2.75, 3.1), Vector2.ZERO, [[Vector3(0.2, 0.95, 0.7), Color("ffac55"), 0.9, 3.6, false]], 0], "round_tent": ["clean", Vector2(1.72, 0), Vector2.ZERO, [[Vector3(0.2, 0.9, 0.9), Color("ffa04a"), 0.8, 3.4, false]], 0], "stall": ["clean", Vector2(2.75, 1.5), Vector2(0, 0.05), [], 0], "forge": ["tall", Vector2(1.85, 1.45), Vector2.ZERO, [[Vector3(0.05, 0.95, 0.95), Color("ff7a2c"), 2.2, 5.6, true]], 0],
	"anvil": ["low", Vector2(0.33, 0), Vector2.ZERO, [], 0], "trough": ["low", Vector2(1.1, 0.5), Vector2.ZERO, [], 0], "campfire": ["low", Vector2(0.74, 0), Vector2.ZERO, [[Vector3(0, 0.85, 0), Color("ff8a35"), 4.2, 8.5, true]], 0], "bench": ["low", Vector2(1.5, 0.42), Vector2.ZERO, [], 0], "crates": ["low", Vector2(1.55, 1.15), Vector2(0, 0.12), [], 0], "barrels": ["low", Vector2(1.3, 1.0), Vector2(0.08, 0.15), [], 0],
	"lantern": ["tall", Vector2(0.17, 0), Vector2.ZERO, [[Vector3(0.6, 1.93, 0), AMBER, 2.3, 6.2, true]], 0], "ghost_lantern": ["tall", Vector2(0.17, 0), Vector2.ZERO, [[Vector3(0.6, 1.93, 0), GHOST, 2.3, 6.2, true]], 0], "stilt_hut": ["tall", Vector2(3.6, 3.2), Vector2.ZERO, [[Vector3(0.7, 1.75, 2.2), Color("ffb052"), 2.0, 5.5, false]], 1], "boat": ["low", Vector2(2.6, 0.8), Vector2.ZERO, [], 1],
	"gate_tall": ["old", Vector2(1.05, 1.05), Vector2.ZERO, [], 0], "gate_broken": ["old", Vector2(1.05, 1.05), Vector2.ZERO, [], 0], "sign": ["low", Vector2(0.14, 0), Vector2.ZERO, [], 0], "willow": ["old", Vector2(0.62, 0), Vector2.ZERO, [], 0], "autumn_tree": ["old", Vector2(0.48, 0), Vector2.ZERO, [], 0], "dead_tree": ["old", Vector2(0.48, 0), Vector2.ZERO, [], 0],
	"rocks": ["stone", Vector2(0.78, 0), Vector2.ZERO, [], 0], "stump": ["stone", Vector2(0.44, 0), Vector2.ZERO, [], 0], "fallen_log": ["stone", Vector2(3.0, 0.55), Vector2.ZERO, [], 0]}

func sm(file: String, set_ := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % file)
	for k in set_: m.set_shader_parameter(k, set_[k])
	return m

func _ready() -> void:
	var t0 := Time.get_ticks_msec(); rng.seed = 2100
	for a in [["left", KEY_A, KEY_LEFT], ["right", KEY_D, KEY_RIGHT], ["up", KEY_W, KEY_UP], ["down", KEY_S, KEY_DOWN], ["run", KEY_SHIFT, KEY_SHIFT], ["hit", KEY_SPACE, KEY_J], ["bell", KEY_Q, KEY_K], ["dash", KEY_C, KEY_L], ["talk", KEY_E, KEY_F], ["drink", KEY_R, KEY_H], ["bag", KEY_I, KEY_B], ["dialogic_default_action", KEY_ENTER, KEY_E]]:
		if InputMap.has_action(a[0]): continue   # already there when he comes back from the gallery
		InputMap.add_action(a[0])
		for k in [a[1], a[2]]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a[0], e)
	for nm in LAYERS: var q := Node3D.new(); q.name = nm; add_child(q); layer.append(q)
	layer[4].add_child(solids)
	var args := OS.get_cmdline_user_args(); var file := "res://maps/trai-dam-lay.json"
	for a in args: if a.ends_with(".json"): file = a
	args = PackedStringArray(Array(args).filter(func(a): return not a.ends_with(".json"))); plan = JSON.parse_string(FileAccess.get_file_as_string(file)); Land.read(plan); Land.make()
	if args and args[0] == "grade": _grade(); return
	_light(); _land(); _bridges(); _things(); _folk(); _plants(); _air()
	hero.build(); layer[5].add_child(hero); hero.place(Vector3(plan.start[0], 0, plan.start[1]), 0.45)
	cam.fov = 32; cam.near = 0.5; cam.far = 120; add_child(cam); cam.make_current(); aim = hero.global_position; _camera(1.0); layer[5].add_child(story); story.begin(self, hero, plan, args.is_empty() or args[0] in ["play", "quest"])
	var ui := CanvasLayer.new(); add_child(ui); hint.text = "WASD: đi    Shift: chạy    Space: đánh    Q: chuông    C: lướt    R: uống    E: nhặt, mở, nói chuyện    I: túi đồ    G: bộ sưu tập    Lăn chuột: phóng to    1–7: từng lớp"; hint.position = Vector2(24, 872); hint.add_theme_font_size_override("font_size", 15); hint.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); hint.modulate = Color(1, 1, 1, 0.75); ui.add_child(hint); _talk_ui(ui)
	print("built in ", Time.get_ticks_msec() - t0, " ms")
	if args and args[0] == "quest": await get_tree().process_frame; await Trial.new().run(self, args[1] if args.size() > 1 else ""); return
	if args: await get_tree().process_frame; call("_do_" + args[0], args[1] if args.size() > 1 else "")

func show_layers(n: int) -> void:
	for i in 7: layer[i].visible = i < n
	ground_mat.set_shader_parameter("grass_on", 1.0 if n > 1 else 0.0); we.environment = env if n > 6 else plain; sun.shadow_enabled = n > 6; sun.light_energy = 2.0 if n > 6 else 0.55; sun.light_color = Color("ffdcb4") if n > 6 else Color.WHITE

# ---------------------------------------------------------------- light
func _light() -> void:
	sun.light_color = Color("ffdcb4"); sun.light_energy = 2.0; sun.shadow_enabled = true; sun.shadow_blur = 1.3; sun.shadow_bias = 0.03; sun.shadow_normal_bias = 1.2; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 48; sun.light_angular_distance = 0.6; sun.light_volumetric_fog_energy = 1.3
	add_child(sun); sun.look_at_from_position(Vector3.ZERO, Vector3(0.66, -0.70, -0.30))   # one sun: from the upper left, a little before the picture
	var sky := Sky.new(); var pm := ProceduralSkyMaterial.new(); pm.sky_top_color = Color("5b7484"); pm.sky_horizon_color = Color("c9b08c"); pm.ground_bottom_color = Color("37413c"); pm.ground_horizon_color = Color("8d8470"); pm.sun_angle_max = 12; sky.sky_material = pm
	env.background_mode = Environment.BG_COLOR; env.background_color = Color("8fa09c"); env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("8aa6b6"); env.ambient_light_energy = 0.62; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.12; env.tonemap_white = 5.0; env.ssao_enabled = true; env.ssao_radius = 0.9; env.ssao_intensity = 2.4; env.ssao_power = 1.4; env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_bloom = 0.03; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true; env.adjustment_saturation = 0.98; env.adjustment_contrast = 1.06
	env.fog_enabled = true; env.fog_light_color = Color("9fb3b2"); env.fog_light_energy = 0.95; env.fog_density = 0.0; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_depth_begin = 16.5; env.fog_depth_end = 43.0; env.fog_depth_curve = 1.05; env.fog_density = 0.9; env.fog_sun_scatter = 0.1
	env.volumetric_fog_enabled = true; env.volumetric_fog_density = 0.010; env.volumetric_fog_albedo = Color("c4d2cf"); env.volumetric_fog_length = 46; env.volumetric_fog_anisotropy = 0.25; env.volumetric_fog_ambient_inject = 0.35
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

func _make(kind: String, i: int) -> Array:   # the bodies of one thing
	match kind:
		"tent": return [Props.tent(3 + i, true)]
		"round_tent": return [Props.yurt(4 + i)]
		"stall": return [Props.stall(5 + i)]
		"forge": return [Props.forge(6 + i)]
		"anvil": return [Props.anvil(7 + i)]
		"trough": return [Props.trough(8 + i)]
		"campfire": return [Props.fire(9 + i)]
		"bench": return [Props.bench(10 + i)]
		"crates": return [Props.goods(12 + i)]
		"barrels": return [Props.barrels(13 + i)]
		"lantern": return [Props.lantern(20 + i, false)]
		"ghost_lantern": return [Props.lantern(24 + i, true)]
		"stilt_hut": return [Props.hut(15 + i)]
		"boat": return [Props.boat(16 + i)]
		"gate_tall": return [Props.pillar(17 + i, 2.7, 1.0)]
		"gate_broken": return [Props.pillar(18 + i, 1.6, 0.0)]
		"sign": return [Props.sign_(19 + i)]
		"rocks": return [Props.rocks(90 + i)]
		"stump": return [Props.stump(60 + i)]
		"fallen_log": return [Props.fallen(71 + i)]
		"willow": return Props.tree("willow", [41, 45][i])
		"autumn_tree": return Props.tree("crown", [52, 57][i])
		_: return Props.tree("snag", [63, 68][i])

func _things() -> void:
	var stuff := {"low": sm("thing", {"mossy": 0.35}), "tall": sm("thing", {"mossy": 0.30, "window": 1.0}), "old": sm("thing", {"mossy": 1.0, "window": 1.0}), "stone": sm("thing", {"mossy": 1.0}), "clean": sm("thing", {"mossy": 0.0, "window": 1.0})}; var leaves := sm("plant", {"sway": 0.30, "push": 0.0, "window": 1.0, "lucent": 0.55}); var made := {}; var count := {}
	var bodies := func(kind: String) -> Array:   # at most two shapes of a kind are built, then turned and sized
		var i: int = count.get(kind, 0) % 2; count[kind] = i + 1; var key := kind + str(i)
		if not made.has(key): var b := _make(kind, i); made[key] = [b[0].mesh(stuff[KINDS[kind][0]])] + ([b[1].mesh(leaves)] if b.size() > 1 and b[1].v.size() else [])
		return made[key]
	for q in plan.things:   # [kind, x, z, turn in degrees, size]
		var kind: String = q[0]; var K: Array = KINDS[kind]; var tree := kind in ["willow", "autumn_tree", "dead_tree", "rocks", "stump"]; var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else (rng.randf() * TAU if tree else 0.0); var sc: float = q[4] if q.size() > 4 else 1.0; var y := INF if K[4] == 0 else (-0.35 if kind == "stilt_hut" else -0.36)
		put(bodies.call(kind), q[1], q[2], turn, K[1], sc, y, K[2]); var y0: float = Land.h(q[1], q[2]) if y == INF else y
		for l in K[3]: lamp(Vector3(q[1], y0, q[2]) + (l[0] * sc).rotated(Vector3.UP, turn), l[1], l[2], l[3], l[4])
		if kind == "campfire" or kind == "forge": fires.append([kind, Vector3(q[1], y0, q[2]), turn])
	var out: Array = plan.get("border", [])
	if out.is_empty():   # what stands beyond the part one can walk in
		for i in 400:
			var p := Vector2(rng.randf_range(-31, 31), rng.randf_range(-24, 20)); var e := Land.EDGE.grow(1.6)
			if e.has_point(p) or p.y > Land.EDGE.end.y + 0.5 or not out.all(func(q): return p.distance_to(Vector2(q[1], q[2])) > 3.4) or not free_at(p, 1.0): continue
			var d := Land.depth(p.x, p.y)
			if d < 0.1 or i % 4 == 0: out.append([["willow", "autumn_tree", "dead_tree"][rng.randi() % 3] if d < 0.1 else "dead_tree", p.x, p.y])
	for q in out: put(bodies.call(q[0]), q[1], q[2], rng.randf() * TAU, Vector2.ZERO, rng.randf_range(0.9, 1.15), maxf(Land.h(q[1], q[2]), -0.75))

# ---------------------------------------------------------------- the people of the camp
func _folk() -> void:   # plan.folk: [who, x, z, turn in degrees, what they do, places to stroll between]
	for q in plan.get("folk", []):
		var who: String = q[0]; var vil := who.begins_with("dan_"); var a := Cast.villager(int(who.right(1)), int(plan.get("chapter", 1))) if vil else Actor.make(who); var lines: Array = Cast.MAUD if who == "maud" else [Cast.PEOPLE[who][2]]; var beat := []
		for b in (q[5] if q.size() > 5 else []): beat.append(Vector2(b[0], b[1]))
		var f := Folk.make(a, Cast.PEOPLE[who][0], lines, Vector2(q[1], q[2]), deg_to_rad(q[3]), Land.floor_at, q[4] if q.size() > 4 else "", beat); f.hero = hero; layer[5].add_child(f); folk.append(f)
		for p in [Vector2(q[1], q[2])] + beat: taken.append([p, 0.45])

func _talk_ui(ui: CanvasLayer) -> void:
	for l in [ask, speaker, says]: l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	ask.add_theme_font_size_override("font_size", 22); ask.add_theme_color_override("font_color", Color("ffe0a8")); ask.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; ui.add_child(ask); ask.visible = false
	var st := StyleBoxFlat.new(); st.bg_color = Color(0.07, 0.075, 0.08, 0.86); st.border_color = Color("b08a48"); st.set_border_width_all(2); st.set_corner_radius_all(6); st.content_margin_left = 28; st.content_margin_right = 28; st.content_margin_top = 16; st.content_margin_bottom = 18; st.shadow_color = Color(0, 0, 0, 0.45); st.shadow_size = 12; box.add_theme_stylebox_override("panel", st)
	var v := VBoxContainer.new(); box.add_child(v); speaker.add_theme_font_size_override("font_size", 22); speaker.add_theme_color_override("font_color", Color("e8b860")); says.add_theme_font_size_override("font_size", 24); says.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; says.custom_minimum_size = Vector2(900, 66); v.add_child(speaker); v.add_child(says)
	box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); box.grow_horizontal = Control.GROW_DIRECTION_BOTH; box.grow_vertical = Control.GROW_DIRECTION_BEGIN; box.offset_bottom = -56; box.visible = false; ui.add_child(box)

func talk() -> void:   # begins to talk to who stands near, or goes on
	var f := partner if partner else near_one
	if f == null: return
	var s := f.talk(); partner = f if s else null; hero.busy = s != ""; box.visible = s != ""; hero.body.look_to(f.body if s else null)
	if s: speaker.text = f.who; says.text = s; hero.facing = atan2(f.global_position.x - hero.global_position.x, f.global_position.z - hero.global_position.z)

func _company(dt: float) -> void:
	near_one = null; var best := Folk.NEAR
	for f in folk: if f.distance() < best: best = f.distance(); near_one = f
	if near_one and partner == null and story.near and Vector2(story.near.global_position.x - hero.global_position.x, story.near.global_position.z - hero.global_position.z).length() < best: near_one = null      # what lies nearer comes first
	if partner and partner.distance() > 3.6: partner.hush(); partner = null; hero.busy = false; box.visible = false; hero.body.look_to(null)
	close = lerpf(close, 1.0 if partner else 0.0, 1.0 - exp(-3.5 * dt)); ask.visible = near_one != null and partner == null and layer[5].visible and hint.visible
	if ask.visible: ask.text = "E · " + near_one.who; var at := cam.unproject_position(near_one.global_position + Vector3(0, 2.15, 0)); ask.position = at - Vector2(ask.size.x / 2, ask.size.y)
	elif not partner and hint.visible and story.near: var l := story.near; ask.visible = true; ask.text = story.label(); var at := cam.unproject_position(l.global_position + Vector3(0, 1.0, 0)); ask.position = at - Vector2(ask.size.x / 2, ask.size.y)
	if ask.visible: ask.add_theme_color_override("font_color", Items.col(story.near.id) if near_one == null and story.near.gear() else Color("ffe0a8"))
	if Input.is_action_just_pressed("talk") and not hero.down:
		if partner or near_one or not story.act(): talk()
	if Input.is_action_just_pressed("bag"): story.bag_()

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
	for f0 in fires:
		var forge: bool = f0[0] == "forge"; var o := func(v: Vector3) -> Vector3: return f0[1] + v.rotated(Vector3.UP, f0[2])
		var size := Vector2(0.75, 0.5) if forge else Vector2(0.95, 1.05)
		for i in 2 if forge else 3: var f := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = size * (1.0 - 0.18 * i); f.mesh = m; f.material_override = sm("flame", {"seed": i * 3.7 + f0[1].x, "power": 2.0}); f.position = o.call(Vector3((i - 1) * 0.10, 0.74 if forge else 0.42, (0.55 if forge else 0.0) + 0.05 * i)); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(f)
		if forge: puffs(o.call(Vector3(0, 3.55, 0)), 34, 5.5, 1.5, 0.75, Color(0.36, 0.38, 0.40, 0.34)); puffs(o.call(Vector3(0, 0.85, 0.8)), 9, 1.1, 0.035, 0.9, Color(1.0, 0.6, 0.2), true, Vector3(0.3, 0.1, 0.1), 0.2, 0.9, false)
		else: puffs(o.call(Vector3(0, 1.45, 0)), 16, 3.6, 0.9, 0.65, Color(0.45, 0.45, 0.45, 0.13)); puffs(o.call(Vector3(0, 0.55, 0)), 22, 1.7, 0.045, 1.3, Color(1.0, 0.55, 0.15), true, Vector3(0.25, 0.1, 0.25), 0.3, 0.8, false)
	var wet := []
	for q in Land.PONDS: if q[4] < -0.8: wet.append(Vector3(q[0], 0.5, q[1]))
	for l in Land.STREAMS: for i in range(1, l.size(), 3): wet.append(Vector3(l[i].x, 0.5, l[i].y))
	if not is_nan(Land.north): wet.append(Vector3(2, 0.6, Land.north))
	if not is_nan(Land.south): wet.append(Vector3(5, 0.6, Land.south - 1))
	for q in wet.slice(0, 8): puffs(q, 16, 7.0, 0.075, 0.12, Color(0.78, 0.95, 0.45), true, Vector3(3.2, 0.5, 1.8), 0.0, 0.35, false)
	var nt := NoiseTexture3D.new(); nt.width = 48; nt.height = 24; nt.depth = 48; nt.seamless = true; var n := FastNoiseLite.new(); n.frequency = 0.05; nt.noise = n
	var banks := []
	if not is_nan(Land.north): banks.append([Vector3(0, -0.1, Land.north - 6.5), Vector3(74, 2.8, 17), 0.34])
	if not is_nan(Land.south): banks.append([Vector3(0, -0.2, Land.south + 4.4), Vector3(74, 1.7, 9), 0.22])
	for q in Land.PONDS: if q[4] < -0.8: banks.append([Vector3(q[0], -0.15, q[1]), Vector3(q[2] * 3, 1.1, q[3] * 3.6), 0.24])
	for q in banks: var f := FogVolume.new(); f.size = q[1]; f.position = q[0]; f.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID if q[1].x < 20 else RenderingServer.FOG_VOLUME_SHAPE_BOX; var m := FogMaterial.new(); m.density = q[2]; m.albedo = Color("c7d6d3"); m.height_falloff = 1.1; m.edge_fade = 0.35; m.density_texture = nt; f.material = m; layer[6].add_child(f)

# ---------------------------------------------------------------- every frame
func _camera(k: float) -> void:
	var to := hero.global_position + Vector3(0, 0.7, 0); var up := deg_to_rad(lerpf(43, 24, close))
	if partner: to = to.lerp(partner.global_position + Vector3(0, 1.1, 0), 0.55)
	if not free_cam: aim = aim.lerp(to, k); aim.x = clampf(aim.x, -17, 17)
	cam.global_position = aim + Vector3(0, sin(up), cos(up)) * lerpf(far, minf(far, 6.2), close); cam.look_at(aim)
	if Fx.shake > 0.01: var t := Time.get_ticks_msec() * 0.001; cam.h_offset = sin(t * 71.0) * Fx.shake * 0.10; cam.v_offset = sin(t * 83.0 + 1.0) * Fx.shake * 0.10
	else: cam.h_offset = 0.0; cam.v_offset = 0.0
	RenderingServer.global_shader_parameter_set("hero_pos", hero.global_position); RenderingServer.global_shader_parameter_set("cam_pos", cam.global_position)

func _process(dt: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	for l in lamps: var o: float = l[2]; var w := sin(t * 9.1 + o) * 0.5 + sin(t * 15.7 + o * 3) * 0.3 + sin(t * 4.3 + o * 7) * 0.4; l[0].light_energy = l[1] * (1 + 0.10 * w); l[0].position = l[3] + Vector3(w * 0.012, 0, sin(t * 7 + o) * 0.012)
	_company(dt); _camera(1 - exp(-7.0 * dt))

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: far = maxf(4.0, far * 0.92)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: far = minf(24.0, far * 1.08)
		if e.button_index == MOUSE_BUTTON_LEFT: hero.hit()
	if e is InputEventKey and e.pressed and e.keycode == KEY_G: get_tree().change_scene_to_file("res://bo-suu-tap.tscn")
	if e is InputEventKey and e.pressed and e.keycode >= KEY_1 and e.keycode <= KEY_7: show_layers(e.keycode - KEY_0)

# ---------------------------------------------------------------- pictures and tests
func snap(file: String, frames := 40) -> void:
	for i in frames: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(file); print("shot ", file.get_file())

func _do_layers(dir: String) -> void:
	hint.visible = false; story.hud.hide_ = true; hero.place(Vector3(-5.2, 0, 0.1), 0.9); far = 21; aim = hero.global_position
	for i in 7: show_layers(i + 1); await snap(dir + "/lop-%s.png" % LAYERS[i], 60 if i == 6 else 12)
	get_tree().quit()

func _do_shots(dir: String) -> void:
	hint.visible = false; story.hud.hide_ = true
	var only := Array(OS.get_cmdline_user_args()).filter(func(a): return not a.ends_with(".json")).slice(2)
	for q in [["trai", -11.6, 0.9, 0.5, 15.5], ["cau", -5.3, 0.0, 1.4, 14.0], ["bai-dat", 8.5, 0.6, 1.2, 15.5], ["ao", 9.4, 4.0, 2.6, 15.5], ["cong", 16.6, 0.1, 1.57, 15.5], ["ho", 2.0, -5.2, 3.0, 15.5], ["bo-nam", -12.0, 10.0, -1.57, 15.5], ["sau-cay", 14.7, -7.6 + 0.1, 0.3, 15.5], ["nhan-vat", -11.6, 1.1, 0.30, 4.6], ["nhan-vat-lung", -11.6, 1.1, 2.7, 4.6]]:
		if only and not q[0] in only: continue
		hero.place(Vector3(q[1], 0, q[2]), q[3]); far = q[4]; aim = hero.global_position + Vector3(0, 0.7, 0); await snap(dir + "/%s.png" % q[0])
	for q in [["chay", 4.6], ["dam", 6.0]]:   # moving: he runs, he strikes
		if only and not q[0] in only: continue
		hero.place(Vector3(-14.6, 0, 1.1), 1.4); hero.driven = true; far = q[1]
		for i in 34: hero.step(Vector2(1.0, 0.08), true, 1 / 60.0); await get_tree().physics_frame
		if q[0] == "dam":
			hero.velocity = Vector3.ZERO; hero.speed = 0; hero.hit()
			while hero.strike >= 0 and hero.strike < 0.50: await get_tree().process_frame
		aim = hero.global_position + Vector3(0, 0.7, 0); _camera(1.0); await snap(dir + "/%s.png" % q[0], 1); hero.driven = false
	get_tree().quit()

func _do_folk(dir: String) -> void:   # he goes to each one in the camp and talks
	hint.visible = false; story.hud.hide_ = true; hero.driven = true; var only := Array(OS.get_cmdline_user_args()).slice(2)
	for i in folk.size():
		if only and not str(i) in only: continue
		var f := folk[i]; var at := Vector2(f.global_position.x, f.global_position.z); var d := Vector2.ZERO
		for k: float in [0.7, 0.0, -0.7, 1.4, -1.4, 2.4, -2.4]: if d == Vector2.ZERO and Hero.dry(at + Vector2(sin(f.home + k), cos(f.home + k)) * 1.25): d = Vector2(sin(f.home + k), cos(f.home + k)) * 1.25
		hero.place(f.global_position + Vector3(d.x, 0, d.y), f.home + PI); await get_tree().physics_frame; near_one = f; talk(); close = 1.0; aim = hero.global_position.lerp(f.global_position, 0.55) + Vector3(0, 0.9, 0); await snap(dir + "/noi-chuyen-%d.png" % i, 45); f.hush(); partner = null
	get_tree().quit()

func _do_tour(dir: String) -> void:   # six pictures from the start to the exit
	hint.visible = false; story.hud.hide_ = true; var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1])
	for i in 6:
		var p := a.lerp(b, i / 5.0); var q := p
		for k in 200: if Hero.dry(q) and free_at(q, 0.2): break; q = p + Vector2(0, 0.15 * (k / 2) * (1 if k % 2 else -1))
		hero.place(Vector3(q.x, 0, q.y), 0.8); far = 19; aim = hero.global_position + Vector3(0, 0.7, 0); await snap(dir + "/tour-%d.png" % i, 45)
	get_tree().quit()

func _wait(s: float) -> void: await get_tree().create_timer(s).timeout

func _do_bag(dir: String) -> void:   # the bag, with many things in it
	hint.visible = false; var b := story.bag; var i := 0
	for id in Items.ALL:
		i += 1; if i % 3 == 0 or Items.rank(id) == 4: b.add(id, false)
	for id in ["vk-sao_bang", "tb-phu_hong", "tb-mu_gac", "tb-giap_bang", "tb-gang_bang", "tb-ung_gio", "tb-khien_trang", "tb-choang_sao"]: b.add(id); b.wear(b.things.size() - 1)
	for g in ["vp-manh_chuong", "vp-quang_sao", "vp-dong_vang", "vp-thao_duoc", "vp-chia_khoa"]: b.goods[g] = 60
	b.forge(b.worn.vk); hero.place(Vector3(-11.6, 0, 1.1), 0.3); await _wait(0.5); story.pack.open(); await snap(dir + "/tui-1.png", 14); b.wear(range(b.things.size()).filter(func(k): return b.things[k].id == "vk-riu_rong")[0]); story.pack.choose(b.worn.vk); await snap(dir + "/tui-2.png", 14); get_tree().quit()

func _do_play(dir: String) -> void:   # he plays by himself: opens the chest, picks up, fights with every kind of weapon; pictures now and then, nothing is drawn in between
	story.bag.silent = true; var only := Array(OS.get_cmdline_user_args()).slice(2)
	for q in [["ruong", "", Vector3(-9.0, 0, -0.35), ["talk", "talk", "talk"]], ["thuong", "vk-gac_ngoc", Vector3(2.4, 0, 1.0), ["hit", "hit", "hit", "bell"]], ["kiem", "vk-kiem_mau", Vector3(8.2, 0, -4.0), ["hit", "hit", "hit", "bell"]], ["dai", "vk-dai_lua", Vector3(6.4, 0, 0.7), ["hit", "hit", "hit", "dash"]], ["dao", "vk-dao_doc", Vector3(9.8, 0, 8.6), ["hit", "hit", "hit", "hit"]], ["cung", "vk-cung_trang", Vector3(9.6, 0, -2.0), ["hit", "hit", "hit", "drink"]], ["gay", "vk-gay_bang", Vector3(0.6, 0, 2.4), ["hit", "hit", "hit", "bell"]], ["vua", "vk-vo_danh", Vector3(13.8, 0, 0.3), ["hit", "bell", "hit", "hit", "hit", "dash"]]]:
		if only and not q[0] in only: continue
		if q[1]: story.bag.add(q[1]); story.bag.wear(story.bag.things.size() - 1)
		get_viewport().disable_3d = true; hero.hp = hero.top; hero.place(q[2], PI if q[0] == "ruong" else 1.4); far = 9.5; aim = hero.global_position; await _wait(0.8); var n := 0
		for a in q[3]:
			await get_tree().process_frame; Input.action_press(a); await get_tree().process_frame; await get_tree().process_frame; Input.action_release(a); await _wait(0.75 if a == "talk" else hero.body.mark_of(hero.move) + 0.02 - 0.1 if hero.strike >= 0 else 0.3); n += 1; get_viewport().disable_3d = false; await snap(dir + "/choi-%s-%d.png" % [q[0], n], 1); get_viewport().disable_3d = true; await _wait(0.4 if a == "talk" else 0.12); hero.hp = maxf(hero.hp, 40.0)
	print("bag ", story.bag.things.map(func(t): return t.id), " ", story.bag.goods, " hp ", hero.hp, " foes ", story.foes.map(func(f): return roundi(f.hp))); get_viewport().disable_3d = false; get_tree().quit()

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
	if plan.seed == 21: bad += walk.call("camp - bridge - gate", [Vector2(-11, 1.2), Vector2(-8.6, 0.1), Vector2(-2.3, 0), Vector2(5, 0.7), Vector2(13, -0.2), Vector2(19.0, 0.2)]); bad += walk.call("gate - bridge - camp", [Vector2(19.0, 0.2), Vector2(13, -0.2), Vector2(5, 0.7), Vector2(-2.3, 0), Vector2(-8.6, 0.1), Vector2(-11, 1.2)]); bad += walk.call("south road and small bridge", [Vector2(1.4, 0.4), Vector2(2.2, 4.2), Vector2(-2.4, 8.7), Vector2(-10.5, 9.9), Vector2(-14.4, 9.9), Vector2(-14.4, 4.6), Vector2(-14.0, 1.2)])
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
	if solids.get_child_count() < 25: print("FAIL too few things"); bad += 1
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
	# every monster, chest and lost thing stands where he can come to it
	var S := 0.3; var seen2 := {}; var todo := [Vector2i((Vector2(plan.start[0], plan.start[1]) / S).round())]
	while todo:
		var c: Vector2i = todo.pop_back()
		for e in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if seen2.has(c + e) or not Hero.dry(Vector2(c + e) * S): continue
			probe.transform = Transform3D(Basis.IDENTITY, Vector3(c.x + e.x, 1.0 / S, c.y + e.y) * S); cy.radius = 0.3; seen2[c + e] = space.intersect_shape(probe, 1).is_empty(); if seen2[c + e]: todo.append(c + e)
	cy.radius = 0.22; var lost := 0
	for q in plan.get("foes", []).map(func(q): return [q[0], q[2], q[3], 0.45]) + plan.get("loot", []).map(func(q): return [q[0], q[1], q[2], 1.1 if q[0].contains("ruong") else 0.5]):
		var p := Vector2(q[1], q[2]); var good := false; var close_ := Vector2(99, 99)
		for c in seen2: if seen2[c]: if (Vector2(c) * S).distance_to(p) < p.distance_to(close_): close_ = Vector2(c) * S
		good = close_.distance_to(p) < q[3] and Hero.dry(p)
		if not good: lost += 1; print("FAIL cannot come to ", q[0], " at ", p, ", nearest ", close_)
	print("ok   monsters and finds within reach" if lost == 0 else "FAIL %d out of reach" % lost); bad += lost
	var slow := 0.0; hero.place(Vector3(8.6, 0, -2.9)); for i in 30: hero.step(Vector2.RIGHT, false, dt)
	if plan.seed != 21: print("RESULT ", "OK" if bad == 0 else "%d FAULTS" % bad); get_tree().quit(int(bad > 0)); return
	slow = hero.speed; print("ok   puddle slows him: ", snappedf(slow, 0.01)) if slow < 1.6 and slow > 0.8 else print("FAIL puddle speed ", slow); bad += int(slow >= 1.6 or slow <= 0.8)
	print("RESULT ", "OK" if bad == 0 else "%d FAULTS" % bad); get_tree().quit(0 if bad == 0 else 1)

# ---------------------------------------------------------------- grading a plan: what a plan does wrong, told so that its maker can mend it
func _grade() -> void:
	var f := []; var hard := 0; var th: Array = plan.things; var feet := []; var kinds := {}; var P := func(x, z) -> String: return "(%s, %s)" % [snappedf(x, 0.1), snappedf(z, 0.1)]
	var add := func(cost: int, text: String) -> void: f.append([cost, text])
	for q in th:
		var K: Array = KINDS[q[0]]; var s: Vector2 = K[1]; var c := Vector2(q[1], q[2]); var rad := s.x if s.y == 0 else s.length() / 2; var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else 0.0; kinds[q[0]] = kinds.get(q[0], 0) + 1; var nm: String = "%s at %s" % [q[0], P.call(q[1], q[2])]; feet.append([c, s, turn, nm, rad])
		if K[4] == 1:
			if Land.depth(c.x, c.y) < 0.3: add.call(4, nm + " must stand in deep water, but here is land")
			continue
		if not Land.EDGE.grow(0.3).has_point(c): add.call(4, nm + " is outside the walkable part x -19..19, z %d..%d" % [Land.EDGE.position.y, Land.EDGE.end.y])
		for k in 5:
			var o := Vector2.ZERO if k == 0 else Vector2(s.x / 2 if s.y else s.x, 0 if s.y == 0 else s.y / 2 * (1 if k < 3 else -1)).rotated(k * PI / 2 if s.y == 0 else (PI if k % 2 else 0.0)).rotated(-turn)
			if Land.depth(c.x + o.x, c.y + o.y) > 0.0 or Land.deck(c.x + o.x, c.y + o.y) > -9: add.call(4, nm + " stands in water or on a bridge; move it to dry land"); break
	for i in feet.size(): for j in i: if feet[i][0].distance_to(feet[j][0]) < 0.8 * (feet[i][4] + feet[j][4]): add.call(4, "%s and %s stand inside each other" % [feet[i][3], feet[j][3]])
	var blocked := func(p: Vector2, r: float) -> String:
		for q in feet:
			var o: Vector2 = (p - q[0]).rotated(q[2])
			if q[1].y == 0:
				if o.length() < q[1].x + r: return q[3]
			elif absf(o.x) < q[1].x / 2 + r and absf(o.y) < q[1].y / 2 + r: return q[3]
		return ""
	var told := {}
	for l in Land.ROADS:
		for i in l.size() - 1:
			for k in 24:
				var a: Vector3 = l[i]; var p := Vector2(a.x, a.y).lerp(Vector2(l[i + 1].x, l[i + 1].y), k / 24.0)
				if absf(p.x) > 19.2: continue
				if Land.depth(p.x, p.y) > Land.DEEP and Land.deck(p.x, p.y) < -9: if not told.has("w%d%d" % [i, l.size()]): told["w%d%d" % [i, l.size()]] = 1; add.call(8, "a road runs through deep water at %s and there is no bridge there" % P.call(p.x, p.y))
				var b: String = blocked.call(p, 0.1)
				if b and not told.has(b): told[b] = 1; add.call(4, b + " stands on the middle line of a road; move it aside")
	for b in Land.BRIDGES:
		var nm := "bridge from %s to %s" % [P.call(b[0].x, b[0].y), P.call(b[1].x, b[1].y)]; var wet := 0
		for k in 20: var p: Vector2 = b[0].lerp(b[1], k / 19.0); wet += int(Land.depth(p.x, p.y) > 0.1)
		for e in [b[0], b[1]]: if Land.depth(e.x, e.y) > 0.0: add.call(8, nm + " ends in water at %s; make it longer" % P.call(e.x, e.y))
		if wet < 5: add.call(8, nm + " does not cross water")
		elif wet < 7: add.call(3, nm + " is far too long for the water under it")
	# can he walk from the start to the exit? a flood over a grid
	var S := 0.35; var open := func(c: Vector2i) -> bool: var p := Vector2(c) * S; return Hero.dry(p) and blocked.call(p, 0.3) == ""
	var from := Vector2i((Vector2(plan.start[0], plan.start[1]) / S).round()); var to := Vector2(plan.exit[0], plan.exit[1]); var seen := {from: 1}; var todo := [from]; var best := 99.0; var near := Vector2.ZERO
	if not open.call(from): add.call(20, "the start %s is in water, outside or inside a thing" % P.call(plan.start[0], plan.start[1])); hard += 1
	else:
		while todo:
			var c: Vector2i = todo.pop_back(); var d := (Vector2(c) * S).distance_to(to)
			if d < best: best = d; near = Vector2(c) * S
			for n in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: if not seen.has(c + n): seen[c + n] = 1; if open.call(c + n): todo.append(c + n)
		if best > 1.0: add.call(20, "the hero cannot walk from the start to the exit %s; he gets no nearer than %s" % [P.call(to.x, to.y), P.call(near.x, near.y)]); hard += 1
	if absf(to.x) < 16.5: add.call(6, "the exit must be at the left or right edge, |x| 17 to 19")
	if to.distance_to(Vector2(plan.start[0], plan.start[1])) < 18: add.call(6, "the start and the exit are too near each other")
	if plan.bridges.is_empty(): add.call(10, "no bridge")
	for k in plan.get("needs", {}): if kinds.get(k, 0) < plan.needs[k]: add.call(5, "the brief asks for %d %s, the plan has %d" % [plan.needs[k], k, kinds.get(k, 0)])
	if th.size() < 28: add.call(6, "only %d things; the map looks empty, set out at least 28" % th.size())
	for z in 4:
		var n := 0; var x0 := -19.2 + z * 9.6
		for q in th: n += int(q[1] >= x0 and q[1] < x0 + 9.7)
		if n < 4: add.call(4, "the part x %d..%d is nearly empty (%d things)" % [x0, x0 + 9.6, n])
	var lost := 0
	for q in f: lost += q[0]
	print("GRADE ", JSON.stringify({"score": maxi(0, 100 - lost), "walkable": hard == 0, "things": th.size(), "kinds": kinds.size(), "faults": f.map(func(q): return q[1])})); get_tree().quit()
