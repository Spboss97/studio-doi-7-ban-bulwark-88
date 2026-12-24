extends Node3D
## The swamp camp, put together layer by layer: 1 land, 2 low plants, 3 water, 4 bridges, 5 standing things, 6 hero, 7 light and mist.
## Keys 1 to 7 in the game show the picture up to that layer. After "--": test | quai | quest [part] | play DIR | bag DIR | shots DIR | layers DIR | fps ...; quai=100 sets out that many creatures.

const LAYERS := ["1-nen-dat", "2-co-va-cay-thap", "3-nuoc", "4-cau", "5-cay-va-do-vat", "6-nhan-vat", "7-anh-sang-va-suong"]
var layer: Array[Node3D] = []
var hero := Hero.new(); var cam := Camera3D.new(); var far := 15.5; var aim := Vector3.ZERO; var free_cam := false; var film: Entrance
var sun := DirectionalLight3D.new(); var env := Environment.new(); var plain := Environment.new(); var we := WorldEnvironment.new()
var ground_mat: ShaderMaterial; var taken := []; var lamps := []; var rng := RandomNumberGenerator.new(); var solids := StaticBody3D.new(); var hint := Label.new()
var heaven := Heaven.new(); var clock := Label.new(); var pm := ProceduralSkyMaterial.new()
var things := {}; var plan := {}; var B := {}; var fires := []; var smokes := []; var herd := Herd.new(); var tally := Label.new(); var tall_ := 0.0
var folk: Array[Folk] = []; var partner: Folk; var quiet := 0.0; var key := ""; var near_one: Folk; var close := 0.0; var ask := Label.new(); var box := Speech.new(); var says := box.words; var speaker := box.name_
var menu := MenuTalk.new(); var errand := Errand.new(); var aside_ := 0.0      # who has more to say than one line; what people ask for (scripts/menu_talk.gd, errand.gd); how long a word of his own still stands there
var legend := Legend.new()                     # the tales told on the quiet hidden maps, and what is asked for (scripts/legend.gd)
var repose := Repose.new()                     # fires, benches and chairs he can sit by (scripts/repose.gd)
var smithy := Smithy.new()                     # where the smith works: his hearth, anvil and tools (scripts/smithy.gd)
var hidden := Hidden.new()                     # the ways into the hidden maps and out of them (scripts/hidden.gd)
var castle := {}                               # the dark castle, if this map has it (scripts/castle.gd)
var works := Workplace.new()                   # anvil, table, sieve: what people work at (scripts/workplace.gd)
var story := Adventure.new()                   # monsters, chests, the bag (scripts/adventure.gd)

const AMBER := Color("ffa24a"); const GHOST := Color("6fd8c4")
# kind -> stuff, foot (radius, 0) or (width, depth), middle of the foot, lamps [place, colour, strength, reach, shadow], where: 0 dry land, 1 water
const KINDS := {
	"tent": ["clean", Vector2(2.75, 3.1), Vector2.ZERO, [[Vector3(0.2, 0.95, 0.7), Color("ffac55"), 0.9, 3.6, false]], 0], "round_tent": ["clean", Vector2(1.72, 0), Vector2.ZERO, [[Vector3(0.2, 0.9, 0.9), Color("ffa04a"), 0.8, 3.4, false]], 0], "stall": ["clean", Vector2(2.75, 1.5), Vector2(0, 0.05), [], 0], "forge": ["tall", Vector2(1.85, 1.45), Vector2.ZERO, [[Vector3(0.05, 0.95, 0.95), Color("ff7a2c"), 2.2, 5.6, true]], 0],
	"anvil": ["low", Vector2(0.33, 0), Vector2.ZERO, [], 0], "trough": ["low", Vector2(1.1, 0.5), Vector2.ZERO, [], 0], "campfire": ["low", Vector2(0.74, 0), Vector2.ZERO, [[Vector3(0, 0.85, 0), Color("ff8a35"), 4.2, 8.5, true]], 0], "bench": ["low", Vector2(1.5, 0.42), Vector2.ZERO, [], 0], "crates": ["low", Vector2(1.55, 1.15), Vector2(0, 0.12), [], 0], "barrels": ["low", Vector2(1.3, 1.0), Vector2(0.08, 0.15), [], 0],
	"lantern": ["tall", Vector2(0.17, 0), Vector2.ZERO, [[Vector3(0.6, 1.93, 0), AMBER, 2.3, 6.2, true]], 0], "ghost_lantern": ["tall", Vector2(0.17, 0), Vector2.ZERO, [[Vector3(0.6, 1.93, 0), GHOST, 2.3, 6.2, true]], 0], "stilt_hut": ["tall", Vector2(3.6, 3.2), Vector2.ZERO, [[Vector3(0.7, 1.75, 2.2), Color("ffb052"), 2.0, 5.5, false]], 1], "boat": ["low", Vector2(2.6, 0.8), Vector2.ZERO, [], 1],
	"gate_tall": ["old", Vector2(1.05, 1.05), Vector2.ZERO, [], 0], "gate_broken": ["old", Vector2(1.05, 1.05), Vector2.ZERO, [], 0], "sign": ["low", Vector2(0.14, 0), Vector2.ZERO, [], 0], "willow": ["old", Vector2(0.62, 0), Vector2.ZERO, [], 0], "autumn_tree": ["old", Vector2(0.48, 0), Vector2.ZERO, [], 0], "dead_tree": ["old", Vector2(0.48, 0), Vector2.ZERO, [], 0],
	"rocks": ["stone", Vector2(0.78, 0), Vector2.ZERO, [], 0], "stump": ["stone", Vector2(0.44, 0), Vector2.ZERO, [], 0], "fallen_log": ["stone", Vector2(3.0, 0.55), Vector2.ZERO, [], 0],
	# the other lands (props2.gd)
	"house": ["tall", Vector2(3.5, 2.9), Vector2.ZERO, [[Vector3(1.0, 1.1, 1.9), Color("ffb658"), 1.3, 4.5, false]], 0], "burnt_house": ["tall", Vector2(3.4, 2.8), Vector2.ZERO, [[Vector3(0.1, 0.6, 0.8), Color("ff6a2a"), 1.6, 4.6, false]], 0], "well": ["tall", Vector2(0.86, 0), Vector2.ZERO, [], 0], "windmill": ["tall", Vector2(1.45, 0), Vector2.ZERO, [], 0], "haystack": ["low", Vector2(1.02, 0), Vector2.ZERO, [], 0], "scarecrow": ["low", Vector2(0.16, 0), Vector2.ZERO, [], 0], "fence": ["low", Vector2(2.95, 0.3), Vector2.ZERO, [], 0], "cart": ["low", Vector2(2.1, 1.35), Vector2(0.1, 0), [], 0],
	"grave": ["stone", Vector2(0.66, 0.34), Vector2.ZERO, [], 0], "chest": ["clean", Vector2(0.9, 0.62), Vector2.ZERO, [], 0], "banner": ["clean", Vector2(0.14, 0), Vector2.ZERO, [], 0], "standing_stone": ["old", Vector2(0.52, 0), Vector2.ZERO, [], 0], "mushrooms": ["clean", Vector2(0.4, 0), Vector2.ZERO, [], 0], "altar": ["low", Vector2(2.0, 1.25), Vector2.ZERO, [[Vector3(0, 1.5, 0.3), Color("ffc070"), 1.5, 4.5, false]], 0], "skull_pile": ["clean", Vector2(0.52, 0), Vector2.ZERO, [], 0], "net_rack": ["low", Vector2(2.2, 0.25), Vector2.ZERO, [], 0],
	"mine_gate": ["tall", Vector2(3.7, 1.7), Vector2(0, -0.4), [[Vector3(0.62, 2.0, 0.6), Color("ffb04e"), 2.2, 6.0, true]], 0], "mine_cart": ["low", Vector2(1.3, 0.85), Vector2.ZERO, [], 0], "rail": ["low", Vector2.ZERO, Vector2.ZERO, [], 0], "ore": ["clean", Vector2(0.85, 0), Vector2.ZERO, [], 0], "crystal": ["clean", Vector2(0.66, 0), Vector2.ZERO, [[Vector3(0, 0.9, 0.5), Color("ffa070"), 1.0, 3.6, false]], 0], "crane": ["tall", Vector2(1.55, 1.4), Vector2.ZERO, [], 0],
	"statue": ["old", Vector2(0.98, 0.98), Vector2.ZERO, [], 0], "swan": ["stone", Vector2(1.2, 1.2), Vector2.ZERO, [], 0], "candles": ["clean", Vector2(0.5, 0), Vector2.ZERO, [[Vector3(0, 0.8, 0), Color("ffc060"), 1.8, 4.6, false]], 0], "chapel": ["tall", Vector2(3.6, 3.2), Vector2.ZERO, [[Vector3(0, 1.35, 1.9), Color("ffc873"), 1.6, 5.0, false]], 0], "bell_tower": ["tall", Vector2(2.35, 2.35), Vector2.ZERO, [], 0], "abbey_wall": ["old", Vector2(3.5, 0.6), Vector2.ZERO, [], 0], "crypt": ["old", Vector2(2.6, 2.6), Vector2(0, 0.1), [], 0],
	"castle_wall": ["old", Vector2(3.5, 1.0), Vector2.ZERO, [], 0], "tower": ["old", Vector2(1.62, 0), Vector2.ZERO, [], 0], "white_tower": ["tall", Vector2(1.4, 0), Vector2.ZERO, [[Vector3(0, 2.3, 1.7), Color("ffe2a0"), 1.2, 4.5, false]], 0], "lighthouse": ["tall", Vector2(1.4, 0), Vector2.ZERO, [[Vector3(0, 5.5, 1.3), Color("ffd27a"), 5.0, 12.0, false]], 0], "column": ["old", Vector2(0.98, 0.98), Vector2.ZERO, [], 0], "dummy": ["low", Vector2(0.3, 0), Vector2.ZERO, [], 0], "weapon_rack": ["low", Vector2(2.0, 0.6), Vector2.ZERO, [], 0],
	"sword_grave": ["clean", Vector2(0.6, 0), Vector2.ZERO, [], 0], "horse_bones": ["low", Vector2(2.2, 0.75), Vector2(0.2, 0), [], 0], "ice_spikes": ["clean", Vector2(0.78, 0), Vector2.ZERO, [], 0], "obsidian": ["clean", Vector2(0.82, 0), Vector2.ZERO, [[Vector3(0, 0.6, 0.7), Color("ff5a1c"), 1.0, 3.4, false]], 0], "cairn": ["stone", Vector2(0.58, 0), Vector2.ZERO, [], 0], "basalt": ["clean", Vector2(1.45, 0), Vector2.ZERO, [], 0], "dragon_bones": ["low", Vector2(4.7, 1.8), Vector2(0.4, 0), [], 0], "vent": ["clean", Vector2(0.86, 0), Vector2.ZERO, [[Vector3(0, 0.8, 0), Color("ff6a1e"), 2.6, 5.5, false]], 0],
	"arch": ["old", Vector2(3.3, 0.85), Vector2.ZERO, [[Vector3(0, 1.4, 0.9), Color("bfe8ea"), 1.4, 5.0, false]], 0], "throne": ["low", Vector2(2.4, 2.0), Vector2.ZERO, [], 0], "dock": ["low", Vector2.ZERO, Vector2.ZERO, [], 1], "wreck": ["low", Vector2(1.9, 0), Vector2.ZERO, [], 1], "ship": ["tall", Vector2(5.4, 1.9), Vector2.ZERO, [[Vector3(2.4, 1.75, 0.3), GHOST, 2.0, 6.0, false]], 1],
	"oak": ["old", Vector2(0.52, 0), Vector2.ZERO, [], 0], "hollow_oak": ["old", Vector2(0.92, 0), Vector2.ZERO, [], 0], "apple_tree": ["old", Vector2(0.5, 0), Vector2.ZERO, [], 0], "silver_tree": ["old", Vector2(0.5, 0), Vector2.ZERO, [], 0], "pine": ["old", Vector2(0.34, 0), Vector2.ZERO, [], 0], "yew": ["old", Vector2(0.34, 0), Vector2.ZERO, [], 0], "ash_tree": ["old", Vector2(0.48, 0), Vector2.ZERO, [], 0]}
const TREES := ["willow", "autumn_tree", "dead_tree", "oak", "hollow_oak", "apple_tree", "silver_tree", "pine", "yew", "ash_tree"]; const TURNED := ["rocks", "stump", "ore", "crystal", "basalt", "ice_spikes", "obsidian", "vent", "mushrooms", "skull_pile", "sword_grave"]

static func words() -> Array: return Array(OS.get_cmdline_user_args()).filter(func(a): return not a.ends_with(".json") and not a.begins_with("quai="))   # what is asked for after "--", without the map and the number of creatures

func sm(file: String, set_ := {}) -> ShaderMaterial:
	var tall: bool = set_.get("window", 0.0) > 0; var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s%s.gdshader" % [file, "_window" if tall else ""]); set_.erase("window")   # window: may stand before the hero
	for k in set_: m.set_shader_parameter(k, set_[k])
	return m

func _ready() -> void:
	Names.begin()
	var t0 := Time.get_ticks_msec(); rng.seed = 2100
	for a in [["left", KEY_A, KEY_LEFT], ["right", KEY_D, KEY_RIGHT], ["up", KEY_W, KEY_UP], ["down", KEY_S, KEY_DOWN], ["run", KEY_SHIFT, KEY_SHIFT], ["hit", KEY_SPACE, KEY_J], ["bell", KEY_Q, KEY_K], ["dash", KEY_C, KEY_L], ["talk", KEY_E, KEY_E], ["drink", KEY_H, KEY_X], ["bag", KEY_I, KEY_B], ["dialogic_default_action", KEY_ENTER, KEY_E]]:
		if InputMap.has_action(a[0]): continue   # the second map of a game, or back from the gallery
		InputMap.add_action(a[0])
		for k in [a[1], a[2]]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a[0], e)
	for nm in LAYERS: var q := Node3D.new(); q.name = nm; add_child(q); layer.append(q)
	layer[4].add_child(solids)
	var args := OS.get_cmdline_user_args(); var file := Land.file if Land.file else "res://maps/trai-dam-lay.json"
	if args and args[0] in ["album", "works", "yen"] and Land.file == "": file = "res://maps/%s.json" % args[2]; Land.file = file
	for a in args: if a.ends_with(".json"): file = a
	key = file.get_file().get_basename()
	args = PackedStringArray(words()); plan = JSON.parse_string(FileAccess.get_file_as_string(file)); _enter(); Land.read(plan); Land.make(); B = Biome.of(plan); Biome.paint(B)
	if args and args[0] == "grade": _grade(); return
	_light(); _land(); _bridges(); _things(); _folk(); _plants(); _air()
	_who_casts(); hero.build(); layer[5].add_child(hero); hero.place(Vector3(plan.start[0], 0, plan.start[1]), 0.45)
	cam.fov = 32; cam.near = 0.5; cam.far = 120.0 if castle.is_empty() else 560.0; add_child(cam); cam.make_current(); aim = hero.global_position; _camera(1.0)
	var ui := CanvasLayer.new(); add_child(ui); hint.text = "WASD walk    Shift run    Space strike    Q bell    C dash    E take, talk    F forge, camp, save    I bag    M map    N quests    O nest    U great skill    Y order    F10 settings    Esc maps"; hint.anchor_top = 1.0; hint.anchor_bottom = 1.0; hint.offset_left = 24; hint.offset_top = -26; hint.add_theme_font_size_override("font_size", 15); hint.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); hint.modulate = Color(1, 1, 1, 0.75); ui.add_child(hint); _talk_ui(ui)
	heaven.begin(self, plan, file, pm); heaven.still = not args.is_empty() and not args[0] in ["fps", "day"]; add_child(heaven); add_child(Traces.new().begin(float(B.get("snow", 0.0)) > 0))
	clock.add_theme_font_size_override("font_size", 22); clock.add_theme_color_override("font_color", Color("f0e6cc")); clock.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85)); clock.add_theme_constant_override("outline_size", 6); clock.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.55)); clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; ui.add_child(clock); clock.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 24); clock.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_marks(); _title(ui); _herd(ui)
	smooth(DisplayServer.screen_get_refresh_rate() > 75.0); Sound.enter(self)
	print("built in ", Time.get_ticks_msec() - t0, " ms")
	if args and args[0] == "am": await get_tree().process_frame; await SoundTrial.new().run(self); return
	if args and args[0] == "khu": await get_tree().process_frame; await PlaceTrial.new().run(self); return
	if args and args[0] == "quest": await get_tree().process_frame; await Trial.new().run(self, args[1] if args.size() > 1 else ""); return
	if args and has_method("_do_" + args[0]): await get_tree().process_frame; call("_do_" + args[0], args[1] if args.size() > 1 else "")

## The game itself goes on in sixty steps a second. A screen that shows more pictures sees everybody glide between two steps; the land, the plants and the parts of a body are left out of that reckoning.
func smooth(on: bool) -> void:
	get_tree().physics_interpolation = on; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; hero.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON; hero.body.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF   # his body turns in every picture anyway
	for o in herd.all + folk + story.foes + ([ally] if ally else []): _glide(o)

func _glide(o: Node3D) -> void:
	o.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON
	for q in o.body.get_children(): q.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	o.reset_physics_interpolation()

func him() -> Vector3: return hero.get_global_transform_interpolated().origin if get_tree().physics_interpolation else hero.global_position   # where he is seen

# F: how many pictures a second; again: at most 60, at most 120, as many as the card can draw, as the screen shows them
const PACES := [["theo màn hình", 0, DisplayServer.VSYNC_ADAPTIVE], ["tối đa 60", 60, DisplayServer.VSYNC_DISABLED], ["tối đa 120", 120, DisplayServer.VSYNC_DISABLED], ["không giới hạn", 0, DisplayServer.VSYNC_DISABLED]]
static var pace := -1
func _pace() -> void: pace = (pace + 1) % PACES.size(); Engine.max_fps = PACES[pace][1]; DisplayServer.window_set_vsync_mode(PACES[pace][2])

func _who_casts() -> void:   # the land and all leaves stand in the sun's shadows only (visual layer 2); lamps throw shadows of made things, trunks and people
	for n in layer[0].find_children("*", "GeometryInstance3D", true, false) + layer[1].find_children("*", "GeometryInstance3D", true, false): n.layers = 2
	for n in layer[4].find_children("*", "MeshInstance3D", true, false):
		var m: Material = n.material_override if n.material_override else n.mesh.surface_get_material(0)
		if m is ShaderMaterial and m.shader.resource_path.contains("/plant"): n.layers = 2

func show_layers(n: int) -> void:
	for i in 7: layer[i].visible = i < n
	ground_mat.set_shader_parameter("grass_on", 1.0 if n > 1 else 0.0); we.environment = env if n > 6 else plain; sun.shadow_enabled = n > 6; sun.light_energy = 0.55; sun.light_color = Color.WHITE; heaven.viewed = n > 6; if n > 6: heaven.apply()

# ---------------------------------------------------------------- light
func _light() -> void:
	sun.light_color = B.sun; sun.light_energy = B.sun_e; sun.shadow_enabled = true; sun.shadow_blur = 1.3; sun.shadow_bias = 0.03; sun.shadow_normal_bias = 1.2; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_fade_start = 0.96; sun.light_angular_distance = 0.0; sun.light_volumetric_fog_energy = 1.3; sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(sun)   # one light that is the sun by day and the moon by night; heaven.gd moves it. Its one shadow picture reaches just as far as the camera sees (_camera): finer than two that reach too far, and half the work
	var sky := Sky.new(); sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL; sky.radiance_size = Sky.RADIANCE_SIZE_128; pm.sky_top_color = Color("5b7484"); pm.sky_horizon_color = Color("c9b08c"); pm.ground_bottom_color = Color("37413c"); pm.ground_horizon_color = Color("8d8470"); pm.sun_angle_max = 12; sky.sky_material = pm
	env.background_mode = Environment.BG_COLOR; env.background_color = B.bg; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = B.amb; env.ambient_light_energy = B.amb_e; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_exposure = 1.12; env.tonemap_white = 5.0; env.ssao_enabled = true; env.ssao_radius = 0.9; env.ssao_intensity = 2.4; env.ssao_power = 1.4; env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_bloom = 0.03; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true; env.adjustment_saturation = 1.06; env.adjustment_contrast = 1.10
	env.fog_enabled = true; env.fog_light_color = B.fog; env.fog_light_energy = 0.95; env.fog_density = 0.0; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_depth_begin = B.near; env.fog_depth_end = B.far; env.fog_depth_curve = 1.05; env.fog_density = 0.82; env.fog_sun_scatter = 0.1
	env.volumetric_fog_enabled = true; env.volumetric_fog_density = B.vol; env.volumetric_fog_albedo = B.fog.lightened(0.35); env.volumetric_fog_length = 46; env.volumetric_fog_anisotropy = 0.25; env.volumetric_fog_ambient_inject = 0.35
	plain.background_mode = Environment.BG_COLOR; plain.background_color = Color("b9bfbb"); plain.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; plain.ambient_light_color = Color.WHITE; plain.ambient_light_energy = 0.75; plain.tonemap_mode = Environment.TONE_MAPPER_FILMIC; plain.sky = sky; plain.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	we.environment = env; add_child(we)

func lamp(p: Vector3, col: Color, energy: float, reach: float, shadow := true) -> void:
	var l := OmniLight3D.new(); l.position = p; l.light_color = col; l.light_energy = energy; l.omni_range = reach; l.omni_attenuation = 1.25; l.shadow_enabled = shadow; l.shadow_bias = 0.04; l.shadow_blur = 1.6; l.light_size = 0.0; l.shadow_caster_mask = 1; l.light_volumetric_fog_energy = 1.6; l.distance_fade_enabled = true; l.distance_fade_begin = 34; l.distance_fade_length = 6; layer[6].add_child(l); lamps.append([l, energy, rng.randf() * 10, p])

# ---------------------------------------------------------------- land, water, bridges
func _land() -> void:
	ground_mat = sm("ground", Biome.ground(B) if plan.has("land") else {}); var g := MeshInstance3D.new(); var m := Land.mesh(); m.surface_set_material(0, ground_mat); g.mesh = m; layer[0].add_child(g)
	if not is_nan(Land.sea): return   # the sea far below belongs to the castle
	var w := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2((Land.NX - 1) * Land.STEP, (Land.NZ - 1) * Land.STEP); w.mesh = pl; w.position = Vector3(Land.X0 + pl.size.x / 2, Land.WATER, Land.Z0 + pl.size.y / 2); w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var wm: Dictionary = Biome.water(B) if plan.has("land") else {}; wm.merge({"land": Land.picture(), "area": Vector4(Land.X0 - Land.STEP / 2, Land.Z0 - Land.STEP / 2, Land.NX * Land.STEP, Land.NZ * Land.STEP), "level": Land.WATER}); w.material_override = sm("water", wm); layer[2].add_child(w)

func solid(p: Vector3, turn: float, size: Vector2) -> void:   # what stops feet: a round foot (size.y = 0) or a square one
	var c := CollisionShape3D.new()
	if size.y == 0: var s := CylinderShape3D.new(); s.radius = size.x; s.height = 5; c.shape = s
	else: var s := BoxShape3D.new(); s.size = Vector3(size.x, 5, size.y); c.shape = s
	c.position = p + Vector3(0, 0.8, 0); c.rotation.y = turn; solids.add_child(c); taken.append([Vector2(p.x, p.z), maxf(size.x, size.x / 2 if size.y else 0.0) * (0.62 if size.y else 1.0) + 0.05])

func _bridges() -> void:
	var mt := sm("thing", {"mossy": 0.45, "grounded": 0.0})
	for b in Land.BRIDGES:
		var a: Vector2 = b[0]; var e: Vector2 = b[1]; var q := MeshInstance3D.new(); var turn := atan2(e.x - a.x, e.y - a.y); q.mesh = (Props2.bridge(31 + int(a.x), a.distance_to(e), b[2], Color(B.rock[1])) if Land.stone_bridges else Props.bridge(31 + int(a.x), a.distance_to(e), b[2])).mesh(mt); q.position = Vector3(a.x, 0, a.y); q.rotation.y = turn; layer[3].add_child(q)
		var d := (e - a).normalized(); var mid := (a + e) / 2
		for sg in [-1.0, 1.0]: var o: Vector2 = mid + d.orthogonal() * sg * (b[2] + 0.02); solid(Vector3(o.x, 0, o.y), turn, Vector2(0.16, a.distance_to(e) - 0.1))
		for i in 6: taken.append([a.lerp(e, i / 5.0), b[2] + 0.35])

# ---------------------------------------------------------------- standing things
const LIGHT_AT := 17.0; var far_of := {}      # so far from the eye (metres) a pine or a yew is shown with a quarter of its faces: first body of the tree -> bodies of the light one
func put(m: Array, x: float, z: float, turn := 0.0, size := Vector2.ZERO, scale_ := 1.0, y := INF, off := Vector2.ZERO) -> Node3D:
	var q := Node3D.new(); q.position = Vector3(x, Land.h(x, z) if y == INF else y, z); q.rotation.y = turn; q.scale = Vector3.ONE * scale_; layer[4].add_child(q)
	for me in m: var i := MeshInstance3D.new(); i.mesh = me; q.add_child(i); if far_of.has(m[0]): i.visibility_range_end = LIGHT_AT; i.visibility_range_end_margin = 0.6
	for me in far_of.get(m[0], []): var i := MeshInstance3D.new(); i.mesh = me; i.visibility_range_begin = LIGHT_AT; i.visibility_range_begin_margin = 0.6; q.add_child(i)
	if size != Vector2.ZERO: var o := off.rotated(-turn); solid(Vector3(x + o.x, 0, z + o.y), turn, size * scale_)
	return q

static func own_(kind: String) -> GDScript:      # things of one land only: c10_NAME lives in vat_c10.gd
	return load("res://scripts/vat_%s.gd" % kind.left(3)) if kind.length() > 4 and kind[0] == "c" and kind[3] == "_" and kind.substr(1, 2).is_valid_int() else null
static func known(kind: String) -> Array: return own_(kind).KINDS[kind] if own_(kind) else Crops.KINDS[kind] if kind in Crops.KINDS else KINDS[kind] if kind in KINDS else Haven.KINDS[kind] if kind in Haven.KINDS else Joinery.KINDS[kind] if kind in Joinery.KINDS else Pho.KINDS[kind] if kind in Pho.KINDS else Thanh.KINDS[kind] if kind in Thanh.KINDS else Shore.KINDS[kind]

func _make(kind: String, i: int) -> Array:   # the bodies of one thing
	match kind:
		"tent": return [Props.tent(3 + i, true)]
		"round_tent": return [Props.yurt(4 + i)]
		"stall": return [Props.stall(5 + i)]
		"forge": return [Props.forge(6 + i)]
		"anvil": return [Wares.anvil(99)]      # bare: whoever works at it brings the iron (workplace.gd)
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
		"dead_tree": return Props.tree("snag", [63, 68][i])
		_: return own_(kind).make(kind, i) if own_(kind) else Crops.make(kind, i) if kind in Crops.KINDS else Haven.make(kind, i) if kind in Haven.KINDS else Joinery.make(kind, i) if kind in Joinery.KINDS else Pho.make(kind, i) if kind in Pho.KINDS else Thanh.make(kind, i) if kind in Thanh.KINDS else Shore.make(kind, i) if kind in Shore.KINDS else Props2.make(kind, i)

func _foot(x: float, z: float) -> float:   # on a slope a tree stands as deep as its lowest root
	var y := Land.h(x, z); for i in 8: var d := Vector2.from_angle(i * TAU / 8) * 0.75; y = minf(y, Land.h(x + d.x, z + d.y) + 0.10)
	return y

func _things() -> void:
	var stuff := {"low": sm("thing", {"mossy": 0.35}), "tall": sm("thing", {"mossy": 0.30, "window": 1.0}), "old": sm("thing", {"mossy": 1.0, "window": 1.0}), "stone": sm("thing", {"mossy": 1.0}), "clean": sm("thing", {"mossy": 0.0, "window": 1.0})}; var leaves := sm("plant", {"sway": 0.30, "push": 0.0, "window": 1.0, "lucent": 0.55}); var made := {}; var count := {}
	var bodies := func(kind: String) -> Array:   # two shapes of a kind (three of those that have them) are built, then turned and sized
		var i: int = count.get(kind, 0) % (3 if kind in Wares.THREE or kind in Relics.THREE or kind in Thanh.THREE or kind in Pho.KINDS or kind in ["rocks", "stump", "fallen_log"] or own_(kind) != null else 2); count[kind] = i + 1; var key := kind + str(i)
		if not made.has(key): var b := _make(kind, i); made[key] = [b[0].mesh(stuff[known(kind)[0]])] + ([b[1].mesh(leaves)] if b.size() > 1 and b[1].v.size() else []); if kind in ["pine", "yew"]: b = _make(kind + "_far", i); far_of[made[key][0]] = [b[0].mesh(stuff[known(kind)[0]]), b[1].mesh(leaves)]
		return made[key]
	for q in plan.things:   # [kind, x, z, turn in degrees, size]
		if q[0] == "chest": continue   # adventure.gd sets it down: it can be opened
		var kind: String = q[0]; var K: Array = known(kind); var tree := kind in TREES or kind in TURNED; var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else (rng.randf() * TAU if tree else 0.0); var sc: float = q[4] if q.size() > 4 else 1.0; var y := INF if K[4] == 0 else (-0.35 if kind == "stilt_hut" else -0.36)
		var thing := put(bodies.call(kind), q[1], q[2], turn, K[1], sc, y, K[2])
		if kind in ["lantern", "ghost_lantern", "mine_gate"]: for n in thing.get_children(): n.layers = 2   # the light burns inside its glass: a lantern must not stand in its own light
		var y0: float = Land.h(q[1], q[2]) if y == INF else y
		for l in K[3]: lamp(Vector3(q[1], y0, q[2]) + (l[0] * sc).rotated(Vector3.UP, turn), l[1], l[2], l[3], l[4])
		for book: Dictionary in [Pho.SMOKE, Thanh.SMOKE]: if kind in book: smokes.append([Vector3(q[1], y0, q[2]) + ((book[kind][0] as Vector3) * sc).rotated(Vector3.UP, turn), book[kind][1]])
		if kind in Haven.SMOKE: smokes.append([Vector3(q[1], y0, q[2]) + ((Haven.SMOKE[kind][0] as Vector3) * Vector3(-1.0 if kind == "fisher_house" and count[kind] % 2 == 0 else 1.0, 1, 1) * sc).rotated(Vector3.UP, turn), Haven.SMOKE[kind][1]])
		if kind == "campfire" or kind == "forge": fires.append([kind, Vector3(q[1], y0, q[2]), turn])
	if plan.get("castle", false): castle = Castle.build(self)
	var out: Array = plan.get("border", [])
	if not castle.is_empty(): return
	var heart := Rect2(-19.8, -13.6, 39.8, 28.2)      # what the plan of the map speaks of; round it lies open wood, and round that the rim
	if Land.RIM or out.is_empty():
		for i in 620 if Land.RIM else 400:
			var p := Vector2(rng.randf_range(-33, 33), rng.randf_range(-27, 20)) if Land.RIM else Vector2(rng.randf_range(-31, 31), rng.randf_range(-24, 20)); var e := heart if Land.RIM else Land.EDGE.grow(1.6)
			if Land.RIM and (Land.trodden(p.x, p.y) > 0.12 or [plan.start, plan.exit].any(func(q): return p.distance_to(Vector2(q[0], q[1])) < 4.0)): continue
			if e.has_point(p) or p.y > Land.EDGE.end.y + 0.5 or not out.all(func(q): return p.distance_to(Vector2(q[1], q[2])) > 3.4) or not free_at(p, 1.0): continue
			var d := Land.depth(p.x, p.y)
			if d < 0.1: out.append([B.trees[rng.randi() % B.trees.size()], p.x, p.y])
			elif i % 4 == 0 and int(plan.get("land", 3)) in [3, 6]: out.append(["dead_tree", p.x, p.y])
	if Land.RIM: _gaps(bodies)
	for q in out: put(bodies.call(q[0]), q[1], q[2], rng.randf() * TAU, known(q[0])[1] if Land.RIM and Land.EDGE.grow(0.6).has_point(Vector2(q[1], q[2])) else Vector2.ZERO, rng.randf_range(0.9, 1.15), maxf(_foot(q[1], q[2]), -0.75))

## Where a road goes out through the rim a fence bars it: he sees why he goes no further.
func _gaps(bodies: Callable) -> void:
	for l in Land.ROADS: for i in l.size() - 1:
		var a: Vector3 = l[i]; var b: Vector3 = l[i + 1]
		for side in [Land.EDGE.position.x + 0.2, Land.EDGE.end.x - 0.2]:
			if (a.x - side) * (b.x - side) >= 0.0: continue
			var z := lerpf(a.y, b.y, (side - a.x) / (b.x - a.x)); var n := ceili(lerpf(a.z, b.z, 0.5) + 0.6)
			if not is_nan(Land.north) and z < Land.EDGE.position.y or Land.depth(side, z) > 0.1: continue
			for k in range(-n + 1, n): put(bodies.call("fence"), side, z + k * 1.9, PI / 2, known("fence")[1])
	if not is_nan(Land.south): return      # a lake shows by itself where the land ends
	var x := Land.EDGE.position.x + 1.0; var low := Land.EDGE.end.y - 0.55; var own := RandomNumberGenerator.new(); own.seed = hash("rao" + key)      # the bank nearest to the eye is seen from above and would hardly show
	while x < Land.EDGE.end.x - 1.0:
		var kind := "rocks" if own.randf() < 0.3 else "fence"; var K: Array = known(kind)
		if Land.depth(x, low) < 0.0 and Land.trodden(x, low) < 0.4 and free_at(Vector2(x, low), 0.5): put(bodies.call(kind), x, low, own.randf_range(-0.06, 0.06) if kind == "fence" else own.randf() * TAU, K[1])
		x += 1.9 if kind == "fence" else 2.3

# ---------------------------------------------------------------- the people of the camp
const GUESTS := {"c03-m01": "lunet"}      # someone met on one map only
const OF_LAND := ["bram", "odo", "maud", "gunnar", "anselm", "pip", "edric", "linh_ma", "hien_gia", "elen"]
var roads: Way; var trail := []; var walked := PackedInt32Array()      # walked: how far every spot is from the way out; FAR: nobody gets there
func _trail() -> Array:   # the shortest way through the map, from where he comes in to where he leaves: nobody is to stand on it
	roads = Way.new().build(solids); var w := roads; var goal := Vector2(plan.exit[0], plan.exit[1]); var far := w.spread(goal, 0.34); walked = w.spread(goal, Folk.ROOM); var p := Vector2(plan.start[0], plan.start[1]); var out := [p]
	for i in 400:
		var q := w.lead(p, far, 0.34); if q == p: break
		for k in 4: out.append(p.lerp(q, (k + 1) / 4.0))
		p = q
	return out

func _dwellers() -> Array:   # who lives here: as the plan says, or the merchant at his stall, the smith at the forge, the one of this chapter by the fire, and villagers who stroll
	works.w = self
	if plan.has("folk"): trail = _trail(); return plan.folk
	var n := clampi(int(plan.get("land", plan.get("chapter", 1))), 1, 10); var out := []; var main := false; var vil := 0; var r := RandomNumberGenerator.new(); r.seed = n if plan.get("people") else n * 100 + int(plan.get("stage", 1)); trail = _trail()
	var clear := func(p: Vector2, room: float) -> bool: return Hero.dry(p) and Land.deck(p.x, p.y) < -9 and free_at(p, room) and out.all(func(q): return p.distance_to(Vector2(q[1], q[2])) > 1.3) and roads.room(p) > 0.5 and walked[roads.cell(p)] < Way.FAR and trail.all(func(q): return p.distance_to(q) > 1.1)
	for q in plan.get("people", []):
		var who := "lai_buon" if q[2] == "stall" else "tho_ren" if q[2] == "forge" else ""
		if who == "": who = "dan_%d" % (vil % 3) if main else OF_LAND[n - 1]; vil += int(main); main = true
		var best := Vector2(0, 1); var least := 99.0
		for l in Land.ROADS: for a in l: if Vector2(a.x - q[0], a.y - q[1]).length() < least: least = Vector2(a.x - q[0], a.y - q[1]).length(); best = Vector2(a.x - q[0], a.y - q[1])
		out.append([who, q[0], q[1], rad_to_deg(atan2(best.x, best.y)), "work" if who in ["tho_ren", "gunnar"] else ""]); _dress(out[-1])
	var wild: bool = (plan.get("spawns", []).size() > 0 or not plan.has("quai")) and not plan.has("hidden") and not plan.has("city")
	var hub := Vector2(out[0][1], out[0][2]) if out else Vector2(plan.start[0], plan.start[1])   # a map without a camp: they are met near the place where he comes in
	for k in 300:   # three more, each with a straight free way of a few steps
		if vil >= 3: break
		var a := hub + Vector2.RIGHT.rotated(r.randf() * TAU) * r.randf_range(2.0, 7.5); var b := a + Vector2.RIGHT.rotated(r.randf() * TAU) * r.randf_range(2.2, 4.0); var ok := true
		for i in 13: ok = ok and clear.call(a.lerp(b, i / 12.0), 0.42)
		if not ok or a.distance_to(Vector2(plan.start[0], plan.start[1])) < 1.5: continue
		if not main: out.append([OF_LAND[n - 1], a.x, a.y, rad_to_deg(atan2(plan.start[0] - a.x, plan.start[1] - a.y)), "work" if n == 4 else ""]); _dress(out[-1]); main = true
		else: out.append(["dan_%d" % maxi(vil, 0), a.x, a.y, r.randf() * 360.0, "", [[a.x, a.y], [b.x, b.y]]]); vil += 1
	var own := "npc_%02d" % n
	if Cast.PEOPLE.has(own) and ResourceLoader.exists("res://nhan-vat/%s.res" % own):   # the one found in this chapter only, busy with a trade of their own near the camp
		for k in 400:
			var a := hub + Vector2.RIGHT.rotated(r.randf() * TAU) * r.randf_range(1.8, 4.0 + k * 0.02)
			if clear.call(a, 0.75) and a.distance_to(Vector2(plan.start[0], plan.start[1])) > 1.5 and works.good(own, a, 0.0, 1.0 if k < 200 else 0.4 if k < 330 else 0.0): out.append([own, a.x, a.y, rad_to_deg(atan2(plan.start[0] - a.x, plan.start[1] - a.y)), "work"]); _dress(out[-1]); break
	if GUESTS.has(key):
		var who: String = GUESTS[key]
		for k in 600:
			var a := hub + Vector2.RIGHT.rotated(r.randf() * TAU) * r.randf_range(2.2, 5.0 + k * 0.02); var free: bool = clear.call(a, 0.9) and a.distance_to(Vector2(plan.start[0], plan.start[1])) > 2.0
			for o in out: free = free and a.distance_to(Vector2(o[1], o[2])) > 1.8
			if free and works.good(who, a, 0.0, 1.0 if k < 300 else 0.0): out.append([who, a.x, a.y, rad_to_deg(atan2(plan.start[0] - a.x, plan.start[1] - a.y)), "work"]); _dress(out[-1]); break
	if wild: smithy.yard(self, hub, out)      # a walled yard for both, if the land has room (scripts/yard.gd)
	if not plan.has("hidden") and not plan.has("city"):      # wherever there are people, there is a smith to strike and a healer to brew
		for who in ["tho_ren", "lai_buon"]:
			if out.any(func(q): return q[0] == who): continue
			if wild and who == "lai_buon": var spot: Array = smithy.beside(out); if spot: out.append([who, spot[0].x, spot[0].y, rad_to_deg(spot[1]), ""]); _dress(out[-1]); continue
			for k in 1400:
				var a := hub + Vector2.RIGHT.rotated(r.randf() * TAU) * r.randf_range(1.8, 4.5 + k * 0.02)
				if clear.call(a, 0.75) and a.distance_to(Vector2(plan.start[0], plan.start[1])) > 1.8 and works.good(who, a, 0.0, 1.0 if k < 400 else 0.4 if k < 1200 else 0.0): out.append([who, a.x, a.y, rad_to_deg(atan2(plan.start[0] - a.x, plan.start[1] - a.y)), "work" if who == "tho_ren" else ""]); _dress(out[-1]); break
	if wild: smithy.wall(out); smithy._aside(out)
	return out

func _dress(q: Array, who := "", may_turn := true) -> void:   # his anvil, his table, his sieve: they are set down with him, and he stands before them
	var l := works.dress(who if who else q[0], Vector2(q[1], q[2]), deg_to_rad(q[3]), may_turn); q[1] = l[0].x; q[2] = l[0].y; q[3] = rad_to_deg(l[1])
	if q.size() > 4 and q[4] == "work" and works.last.is_empty() and not ((who if who else q[0]).ends_with("dan_1") and _on_field(q)): q[4] = ""      # no room for what he works at, or nothing made for his trade: then he only stands there. Nobody works at the air

## The farmer hoes only on a field: a thing of the map whose name begins with "field" (none is made yet).
func _on_field(q: Array) -> bool: return plan.get("things", []).any(func(t): return str(t[0]).begins_with("field") and Vector2(t[1], t[2]).distance_to(Vector2(q[1], q[2])) < 3.0)

func _folk() -> void:   # [who, x, z, turn in degrees, what they do, places to stroll between]
	var talks := "res://maps/loi/%s.json" % key; var chat: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(talks)) if FileAccess.file_exists(talks) else {}      # who -> ten lines of small talk
	chat.merge(JSON.parse_string(FileAccess.get_file_as_string("res://maps/loi/chuong.json")))   # what the ones of a chapter say is the same on all its maps
	var tale := Legend.of(key)      # a quiet hidden map: who lives there tells a hidden tale (scripts/legend.gd)
	var all_ := _dwellers()
	if tale: for q in all_: if q.size() > 4 and q[4] == "work": _dress(q, "ke_" + q[0] if q[0].begins_with("dan_") else q[0])
	if plan.has("folk") and not tale:
		all_ = all_.duplicate(true)
		for q in all_: taken.append([Vector2(q[1], q[2]), 0.45])
		for q in all_: var t: Dictionary = MenuTalk.person(key, q[0].substr(6)) if q[0].begins_with("nguoi:") else {}; _dress(q, "" if t.is_empty() else str(t.code) if t.code in ["thuoc", "quang"] else "tho_ren" if t.code == "ren" else str(t.get("body", t.get("like", ""))), false)
	for q in all_:
		if q[0].begins_with("nguoi:"): _townsman(q); continue
		if not tale and not q[0].begins_with("dan_") and not ResourceLoader.exists("res://nhan-vat/%s.res" % q[0]): continue      # their body is still being made
		var who: String = q[0]; var vil := who.begins_with("dan_") and not tale; var a := Legend.body(tale, int(plan.land)) if tale else Cast.villager(int(who.right(1)), int(plan.get("wear", plan.get("land", plan.get("chapter", 1))))) if vil else Actor.make(who); var lines: Array = Cast.MAUD if who == "maud" else [Cast.PEOPLE[who][2]]; var beat := []; var small: Array = chat.get(who, [])
		for b in (q[5] if q.size() > 5 else []): beat.append(Vector2(b[0], b[1]))
		var f := Folk.make(a, tale.name if tale else Cast.PEOPLE[who][0], lines, Vector2(q[1], q[2]), deg_to_rad(q[3]), Land.floor_at, q[4] if q.size() > 4 else "", beat); f.hero = hero; f.collision_layer = 4; layer[5].add_child(f); folk.append(f); f.small = small; f.id = who
		if small and who not in OF_LAND: f.lines = chat.get(who + "/truyen", [])      # only the one of this land has a tale to tell first
		for p in [Vector2(q[1], q[2])] + beat: taken.append([p, 0.45])
		if vil: f.roam_on(roads, folk, trail, herd)      # the villagers go where they like; the others stay where he can find them

## Somebody of a town or a city (maps/pho/*.json): he has a name, a trade and things one can ask him (scripts/menu_talk.gd).
func _townsman(q: Array) -> void:
	var p := MenuTalk.person(key, q[0].substr(6)); if p.is_empty(): return
	add_folk(p, Vector2(q[1], q[2]), deg_to_rad(q[3]), q[4] if q.size() > 4 else "")

func add_folk(p: Dictionary, at: Vector2, turn: float, does := "") -> Folk:
	var b: String = p.get("body", ""); if b == "" or not ResourceLoader.exists("res://nhan-vat/%s.res" % b) and not b.begins_with("dan_"): b = p.like
	var land := int(plan.get("land", 1)); var a: Actor = Actor.make(b, -1, {"pal": p.pal}) if p.get("pal") else Cast.villager(int(b.right(1)), int(p.get("wear", land))) if b.begins_with("dan_") else Actor.make(b)
	if p.get("age", 40) < 14 and b != "pip" and not b.begins_with("tre_"): a.size = 0.8; a.skel.scale = Vector3.ONE * 0.8      # a child in a grown one's body
	if does and not a.player.has_animation(does): does = ""
	var f := Folk.make(a, p.name, [], at, turn, Land.floor_at, does); f.hero = hero; f.collision_layer = 4; layer[5].add_child(f); folk.append(f); f.id = p.id; f.person = p; taken.append([at, 0.45]); return f

func _talk_ui(ui: CanvasLayer) -> void:
	ask.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	ask.add_theme_font_size_override("font_size", 22); ask.add_theme_color_override("font_color", Color("ffe0a8")); ask.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; ui.add_child(ask); ask.visible = false
	box.visible = false; box.bag = story.bag if story else null; ui.add_child(box)

func _trade(f: Folk) -> String:      # what he is, under his name; not where he lives, that the sign says
	var p: Array = Cast.PEOPLE.get(f.id, []); var t: String = Called.fit(p[1]) if p.size() > 1 else ""; return t.get_slice(" · ", 1) if " · " in t else t

func talk(quick := true) -> void:   # begins to talk to who stands near, or goes on
	var f := partner if partner else near_one
	if f == null: return
	if f.person: menu.open(f); return
	if partner and box.visible and box.typing() and not quick: box.finish(); return      # first the whole of what he says
	var s := f.talk(); partner = f if s else null; hero.busy = s != "" and f.telling; quiet = 3.0 + 0.055 * s.length(); box.visible = s != ""; hero.body.look_to(f.body if s else null)
	if s and not Legend.of(key): story.meet(f.id)      # who tells a hidden tale only looks like one of them
	if s: Sound.flat("noi"); quiet = maxf(quiet, Voice.say("ke-" + key if Legend.of(key) else f.id, s) + 0.8)
	else: Voice.hush()
	if s: var his := s.begins_with("Cai: "); box.show_(Called.shown() if his else f.who, "" if his else _trade(f), Called.tale(s), hero.body if his else f.body)
	if s == Called.ASKS: box.visible = false; Called.open(self, story.bag, says.text, [hero.body, f.body], talk)
	if s and hero.sits.is_empty(): hero.facing = atan2(f.global_position.x - hero.global_position.x, f.global_position.z - hero.global_position.z)

func aside(line: String, name_ := "", voice := "cai") -> void:      # said in passing, while he goes on
	if partner: return
	box.show_(name_ if name_ else Called.shown(), "", Called.tale(line), hero.body if voice == "cai" else null, true); Sound.flat("noi"); aside_ = maxf(2.2 + 0.055 * line.length(), Voice.say(voice, line) + 0.6)

func _company(dt: float) -> void:
	near_one = null; var best := Folk.NEAR
	for f in folk: var d := f.distance(); if d < Folk.NEAR and d - (0.6 if f.person else 0.0) < best: best = d - (0.6 if f.person else 0.0); near_one = f      # who has something to ask comes before who only strolls by
	if near_one and partner == null and story.near and Vector2(story.near.global_position.x - hero.global_position.x, story.near.global_position.z - hero.global_position.z).length() < best: near_one = null      # what lies nearer comes first
	if partner == null and (legend.on_it() or errand.on_it()): near_one = null
	if aside_ > 0 and partner == null: aside_ -= dt; if aside_ <= 0: box.visible = false
	quiet -= dt
	if partner and (partner.distance() > 3.6 or not partner.telling and quiet < 0): partner.hush(); Voice.hush(); partner = null; hero.busy = false; box.visible = false; hero.body.look_to(null)
	close = lerpf(close, 1.0 if partner else 0.0, 1.0 - exp(-3.5 * dt)); ask.visible = near_one != null and partner == null and layer[5].visible and hint.visible
	if ask.visible: ask.text = "E · " + near_one.who; var at := cam.unproject_position(near_one.global_position + Vector3(0, 2.15, 0)); ask.position = at - Vector2(ask.size.x / 2, ask.size.y)
	elif not partner and hint.visible and story.near: var l := story.near; ask.visible = true; ask.text = story.label(); var at := cam.unproject_position(l.global_position + Vector3(0, 1.0, 0)); ask.position = at - Vector2(ask.size.x / 2, ask.size.y)
	elif not partner and hint.visible and story.brood.bond.near(): var p: Pet = story.brood.pet; ask.visible = true; ask.text = "E · " + Names.of(Cast.KINDS[p.kind][0]); var at := cam.unproject_position(p.global_position + Vector3(0, p.tall + 0.25, 0)); ask.position = at - Vector2(ask.size.x / 2, ask.size.y)
	if not partner and hint.visible and is_instance_valid(ally) and ally.down and ally.flat().distance_to(herd.here()) < 1.7 and not hero.down:
		ask.visible = true; ask.text = "Giữ E · Đỡ %s dậy%s" % [ally.called(), "  %d%%" % roundi(ally.help * 50.0) if ally.help > 0 else ""]; var at := cam.unproject_position(ally.global_position); ask.position = at + Vector2(-ask.size.x / 2, 14); ask.add_theme_color_override("font_color", Color("bfe8a0")); return
	if ask.visible: ask.add_theme_color_override("font_color", Items.col(story.near.id) if near_one == null and story.near and story.near.gear() else Color("ffe0a8"))
	if story.brood.bond.keeps(): ask.visible = false
	if Input.is_action_just_pressed("talk") and not hero.down:
		if story.brood.bond.keeps(): pass
		elif partner or near_one: talk(false)
		elif not story.act(): repose.use() if hero.sits or repose.near else talk(false)
	if Input.is_action_just_pressed("bag"): story.bag_()

# ---------------------------------------------------------------- plants
func free_at(p: Vector2, r := 0.0) -> bool:
	for q in taken: if p.distance_squared_to(q[0]) < (q[1] + r) * (q[1] + r): return false
	return true

func scatter(kinds: Array, where: Dictionary, holder: Node3D, shadow: bool, sees := 0.0, bends := true) -> void:   # where: chunk -> list of [kind, Transform3D]
	for ch in where:
		for k in kinds.size():
			var l: Array = where[ch].filter(func(q): return q[0] == k)
			if l.is_empty(): continue
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = kinds[k]; mm.instance_count = l.size()
			for i in l.size(): mm.set_instance_transform(i, l[i][1])
			var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 0.6; holder.add_child(n)
			if bends and holder == layer[1]:
				var box_ := Rect2(l[0][1].origin.x, l[0][1].origin.z, 0, 0)
				for q in l: box_ = box_.expand(Vector2(q[1].origin.x, q[1].origin.z))
				lawn.append([mm, box_, l])

var lawn := []      # [MultiMesh, where it stands, its plants]: until what grows wild has made room for itself
## The grass gives way round p: gone where the thing stands, low about it, and lower still on the side of the eye (+z).
func part(p: Vector2, r: float) -> void:
	for b in lawn:
		if not b[1].grow(r * 2.4).has_point(p): continue
		for i in b[2].size():
			var t: Transform3D = b[2][i][1]; var d := Vector2(t.origin.x, t.origin.z) - p; if d.y > 0: d.y *= 0.62
			var far_ := d.length() / r; if far_ < 1.75: var k := lerpf(0.30, 1.0, smoothstep(0.95, 1.75, far_)) if far_ > 0.8 else 0.001; b[2][i][1] = Transform3D(t.basis * k, t.origin); b[0].set_instance_transform(i, b[2][i][1])

func _tufts(add: Callable) -> void:   # where the grass ends: single tufts out on the bare earth, along the roads and in the joints of the paving, and taller ones that have gone to seed among the rest
	var own := RandomNumberGenerator.new(); own.seed = 77 + Land.shift; var keep := rng; rng = own   # its own dice, so that nothing else on the map moves
	for i in int(9000 * minf(B.green, 1.0)):
		var x := own.randf_range(-27, 27); var z := own.randf_range(-19, 17); var g := Land.grassiness(x, z); var t := Land.trodden(x, z); var lone := Land._n.get_noise_2d(x * 2.6 + 410, z * 2.6)
		if Land.depth(x, z) > -0.05 or Land.h(x, z) > 0.7 or Land.deck(x, z) > -9: continue
		if g > 0.75:
			if own.randf() < 0.16 and free_at(Vector2(x, z)): add.call("g", 4 + own.randi() % 2, x, z, Land.h(x, z), own.randf_range(0.8, 1.2))
		elif lone > lerpf(0.02, 0.34, t) and own.randf() < 0.75 and free_at(Vector2(x, z)):
			for j in own.randi_range(2, 6): var q := Vector2(x, z) + Vector2.from_angle(own.randf() * TAU) * own.randf_range(0.0, 0.16); add.call("g", own.randi() % 4 if own.randf() < 0.75 else 5, q.x, q.y, Land.h(q.x, q.y), own.randf_range(0.38, 0.85) * (1.0 - 0.45 * t))
	for q in plan.get("things", []):   # and round the foot of what lies in the grass
		if not q[0] in ["rocks", "stump", "fallen_log"]: continue
		var sc: float = q[4] if q.size() > 4 else 1.0; var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else 0.0
		for i in 60 if q[0] == "fallen_log" else 26:
			var a := own.randf() * TAU; var o := Vector2(own.randf_range(-1.6, 1.6), own.randf_range(0.24, 0.55) * (1.0 if i % 2 else -1.0)) if q[0] == "fallen_log" else Vector2.from_angle(a) * own.randf_range(0.62, 1.0); o *= sc
			var p := Vector2(q[1], q[2]) + o.rotated(-turn); if Land.depth(p.x, p.y) < -0.03 and Land.trodden(p.x, p.y) < 0.5 and Land.grassiness(p.x, p.y) > own.randf() * 0.6: add.call("g", own.randi() % 6, p.x, p.y, Land.h(p.x, p.y), own.randf_range(0.45, 0.9))
	rng = keep

func _plants() -> void:
	var gm := sm("plant", {"grassy": 1.0, "sway": 0.13, "lucent": 0.35}); var rm := sm("plant", {"sway": 0.34, "lucent": 0.4}); var fm := sm("plant", {"sway": 0.12, "lucent": 0.35}); var lm := sm("plant", {"sway": 0.0, "push": 0.0, "lucent": 0.1})
	var sets := {"g": {}, "r": {}, "f": {}, "l": {}, "d": {}}
	var add := func(s: String, k: int, x: float, z: float, y: float, sc: float) -> void:
		if s in ["g", "f", "w", "r"] and fposmod(x * 7.3 + z * 11.1, 1.0) > 0.14 and smithy.holds(Vector2(x, z)): return      # trodden down where people come and go all day
		var side := 4.5 if s == "g" else 9.0; var ch := Vector2i(floori(x / side), floori(z / side))   # grass lies in small squares, so that little of it is reckoned outside the picture
		if not sets[s].has(ch): sets[s][ch] = []
		sets[s][ch].append([k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc * rng.randf_range(0.85, 1.2), sc)), Vector3(x, y, z))])
	var few := int(104000 * B.green)
	for i in few:
		var x := rng.randf_range(-27, 27); var z := rng.randf_range(-19, 17); var g := Land.grassiness(x, z)
		if pow(g, 1.7) * 1.08 - 0.03 > rng.randf() and free_at(Vector2(x, z)): add.call("g", rng.randi() % 4, x, z, Land.h(x, z), rng.randf_range(0.75, 1.25) * (0.52 + 0.63 * g))
	_tufts(add)
	for i in int(7000 * B.reed):   # reeds stand along the banks, in groups
		var x := rng.randf_range(-27, 27); var z := rng.randf_range(-12.5, 18); var d := Land.depth(x, z); var gr := Land._n.get_noise_2d(x * 2.2 + 90, z * 2.2)
		if d > -0.13 and d < 0.42 and gr > 0.05 and rng.randf() < 0.62 and Land.trodden(x, z) < 0.1 and free_at(Vector2(x, z), 0.15): add.call("r", rng.randi() % 3, x, z, Land.h(x, z), rng.randf_range(0.65, 1.05))
	for i in int(1900 * B.fern):
		var x := rng.randf_range(-26, 26); var z := rng.randf_range(-14, 14)
		if Land.grassiness(x, z) > 0.55 and Land._n.get_noise_2d(x * 1.7 - 70, z * 1.7) > 0.12 and rng.randf() < 0.5 and free_at(Vector2(x, z), 0.05): add.call("f", rng.randi() % 3, x, z, Land.h(x, z), rng.randf_range(0.6, 1.1))
	var pads := []
	for i in int(5000 * minf(B.lily, 1.0)):
		var x := rng.randf_range(-26, 26); var z := rng.randf_range(-19, 19); var d := Land.depth(x, z)
		if d > 0.45 and Land._n.get_noise_2d(x * 1.5 + 300, z * 1.5) > 0.16 and Land.deck(x, z) < -9 and pads.all(func(q): return q.distance_to(Vector2(x, z)) > 0.85) and pads.size() < 130: pads.append(Vector2(x, z)); add.call("l", rng.randi() % 4, x, z, Land.WATER + 0.005, rng.randf_range(0.8, 1.25))
	for i in 5200 if B.litter[0] or int(plan.get("land", 3)) == 3 else 0:
		var x := rng.randf_range(-24, 24); var z := rng.randf_range(-9, 15)
		if Land.depth(x, z) < 0 and Land.deck(x, z) < -9 and Land._n.get_noise_2d(x * 1.2 + 30, z * 1.2) > -0.05: add.call("d", rng.randi() % 2, x, z, Land.h(x, z), rng.randf_range(0.7, 1.3))
	sets.w = {}; sets.s = {}
	for i in int(2600 * B.flower):   # flowers stand in drifts
		var x := rng.randf_range(-26, 26); var z := rng.randf_range(-10, 15); if Land.grassiness(x, z) > 0.45 and Land._n.get_noise_2d(x * 1.9 + 500, z * 1.9) > 0.02 and free_at(Vector2(x, z), 0.05): add.call("w", (rng.randi() % 2) + (2 if Land._n.get_noise_2d(x + 900, z) > 0.1 else 0), x, z, Land.h(x, z), rng.randf_range(0.8, 1.3))
	for i in int(1500 * B.rubble):
		var x := rng.randf_range(-26, 26); var z := rng.randf_range(-12, 15); if Land.depth(x, z) < 0.1 and Land.deck(x, z) < -9 and rng.randf() > Land.trodden(x, z) * 0.8 and Land._n.get_noise_2d(x * 1.6 + 700, z * 1.6) > -0.1: add.call("s", rng.randi() % 3, x, z, Land.h(x, z), rng.randf_range(0.7, 1.8))
	scatter([1, 2, 3, 4].map(func(i): return Props2.flower(i).mesh(fm)), sets.w, layer[1], false); scatter([1, 2, 3].map(func(i): return Props2.rubble(i, Color(B.rock[1])).mesh(sm("thing", {"mossy": 0.5, "grounded": 0.0}))), sets.s, layer[1], true, 0.0, false)
	scatter([1, 2, 3, 4, 5, 6].map(func(i): return Props.grass(i).mesh(gm)), sets.g, layer[1], false); scatter([1, 2, 3].map(func(i): return Props.reed(i).mesh(rm)), sets.r, layer[1], true); scatter([1, 2, 3].map(func(i): return Props.fern(i).mesh(fm)), sets.f, layer[1], true); scatter([1, 2, 3, 4].map(func(i): return Props.lily(i).mesh(lm)), sets.l, layer[2], false); scatter([1, 2].map(func(i): return Props.litter(i, B.litter).mesh(lm)), sets.d, layer[1], false)
	for s in sets: var n := 0; for ch in sets[s]: n += sets[s][ch].size(); things[s] = n
	print("plants ", things)

# ---------------------------------------------------------------- fire, smoke, sparks, mist
func _soft(c: Color) -> GradientTexture2D: var g := Gradient.new(); g.colors = PackedColorArray([c, Color(c, c.a * 0.45), Color(c, 0)]); g.offsets = PackedFloat32Array([0, 0.45, 1]); var t := GradientTexture2D.new(); t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1.0, 0.5); return t

func puffs(p: Vector3, n: int, life: float, size: float, rise: float, col: Color, add_ := false, box := Vector3(0.08, 0.02, 0.08), wind := 0.45, turb := 0.0, grow := true) -> GPUParticles3D:
	var g := GPUParticles3D.new(); g.position = p; g.amount = n; g.lifetime = life; g.preprocess = life; g.visibility_aabb = AABB(Vector3(-9, -3, -9), Vector3(18, 14, 18)); var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; m.emission_box_extents = box; m.direction = Vector3.UP; m.spread = 12; m.initial_velocity_min = rise * 0.7; m.initial_velocity_max = rise; m.gravity = Vector3(wind, 0, wind * 0.25); m.angle_min = 0; m.angle_max = 360; m.scale_min = 0.7; m.scale_max = 1.3
	if grow: var c := Curve.new(); c.add_point(Vector2(0, 0.25)); c.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = c; m.scale_curve = ct
	var gr := Gradient.new(); gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); gr.offsets = PackedFloat32Array([0, 0.18, 1]); var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt
	if turb > 0: m.turbulence_enabled = true; m.turbulence_noise_strength = turb; m.turbulence_noise_scale = 2.5
	var q := QuadMesh.new(); q.size = Vector2.ONE * size; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.albedo_texture = _soft(Color.WHITE); mt.albedo_color = col; mt.vertex_color_use_as_albedo = true; mt.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if add_ else BaseMaterial3D.BLEND_MODE_MIX
	q.material = mt; g.process_material = m; g.draw_pass_1 = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(g); return g

func _air() -> void:
	for f0 in fires:
		if f0[0] == "hearth":      # a smith's small fire (workplace.gd)
			var f := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(0.46, 0.34); f.mesh = m; f.material_override = sm("flame", {"seed": f0[1].x, "power": 2.0}); f.position = f0[1] + Vector3(0, 0.86, 0.04).rotated(Vector3.UP, f0[2]); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(f); puffs(f0[1] + Vector3(0, 0.95, 0), 6, 1.1, 0.03, 0.9, Color(1.0, 0.6, 0.2), true, Vector3(0.2, 0.05, 0.12), 0.2, 0.9, false); continue
		var forge: bool = f0[0] == "forge"; var o := func(v: Vector3) -> Vector3: return f0[1] + v.rotated(Vector3.UP, f0[2])
		var size := Vector2(0.75, 0.5) if forge else Vector2(0.95, 1.05)
		for i in 2 if forge else 3: var f := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = size * (1.0 - 0.18 * i); f.mesh = m; f.material_override = sm("flame", {"seed": i * 3.7 + f0[1].x, "power": 2.0}); f.position = o.call(Vector3((i - 1) * 0.10, 0.74 if forge else 0.42, (0.55 if forge else 0.0) + 0.05 * i)); f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(f)
		if forge: puffs(o.call(Vector3(0, 3.55, 0)), 34, 5.5, 1.5, 0.75, Color(0.36, 0.38, 0.40, 0.34)); puffs(o.call(Vector3(0, 0.85, 0.8)), 9, 1.1, 0.035, 0.9, Color(1.0, 0.6, 0.2), true, Vector3(0.3, 0.1, 0.1), 0.2, 0.9, false)
		else: puffs(o.call(Vector3(0, 1.45, 0)), 16, 3.6, 0.9, 0.65, Color(0.45, 0.45, 0.45, 0.13)); puffs(o.call(Vector3(0, 0.55, 0)), 22, 1.7, 0.045, 1.3, Color(1.0, 0.55, 0.15), true, Vector3(0.25, 0.1, 0.25), 0.3, 0.8, false)
	for q in smokes: puffs(q[0], int(10 + 10 * q[1]), 5.0, 0.75 + 0.45 * q[1], 0.55, Color(0.88, 0.88, 0.87, 0.12 + 0.07 * q[1]), false, Vector3(0.06, 0.02, 0.06), 0.5)
	var wet := []
	for q in Land.PONDS: if q[4] < -0.8: wet.append(Vector3(q[0], 0.5, q[1]))
	for l in Land.STREAMS: for i in range(1, l.size(), 3): wet.append(Vector3(l[i].x, 0.5, l[i].y))
	if not is_nan(Land.north): wet.append(Vector3(2, 0.6, Land.north))
	if not is_nan(Land.south): wet.append(Vector3(5, 0.6, Land.south - 1))
	if true:   # they fly in the night only
		for z in [-7, 1, 8]: for x in [-14, -5, 5, 14]: wet.append(Vector3(x + z * 0.3, 0.7, z))
		var many: int = B.air.get("fireflies", 80); for q in wet.slice(-12): heaven.glow.append(puffs(q, many / 2, 7.0, 0.15, 0.12, Color(1.9, 2.5, 0.8) if int(plan.get("land", 3)) != 10 else Color(1.4, 1.9, 2.6), true, Vector3(4.6, 0.6, 3.6), 0.0, 0.35, false))
	if B.get("lava", 0.0) > 0: for q in wet.slice(0, 9): lamp(Vector3(q.x, 0.7, q.z), Color("ff6a1e"), 1.7, 6.5, false)
	var nt := NoiseTexture3D.new(); nt.width = 48; nt.height = 24; nt.depth = 48; nt.seamless = true; var n := FastNoiseLite.new(); n.frequency = 0.05; nt.noise = n
	var banks := []
	if not is_nan(Land.north): banks.append([Vector3(0, -0.1, Land.north - 6.5), Vector3(74, 2.8, 17), 0.34])
	if not is_nan(Land.south): banks.append([Vector3(0, -0.2, Land.south + 4.4), Vector3(74, 1.7, 9), 0.22])
	for q in Land.PONDS: if q[4] < -0.8: banks.append([Vector3(q[0], -0.15, q[1]), Vector3(q[2] * 3, 1.1, q[3] * 3.6), 0.24])
	for q in banks: var f := FogVolume.new(); f.size = q[1]; f.position = q[0]; f.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID if q[1].x < 20 else RenderingServer.FOG_VOLUME_SHAPE_BOX; var m := FogMaterial.new(); m.density = q[2]; m.albedo = B.fog.lightened(0.4); m.height_falloff = 1.1; m.edge_fade = 0.35; m.density_texture = nt; f.material = m; layer[6].add_child(f)

## What falls or drifts through the whole map: ash, leaves, embers, dust, snow, rain, petals.
func weather(kind: String, n: int) -> Array:   # the particles, their stuff, whether the light of the hour falls on them, their colour
	var F: Array = {"ash": [8.0, 0.055, Vector3(0.35, -0.75, 0.1), 0.5, Color(0.62, 0.60, 0.58, 0.8), false], "leaves": [9.0, 0.15, Vector3(0.8, -0.85, 0.2), 1.1, Color(B.litter[0] if B.litter[0] else "8a5a2c").lightened(0.15), false], "embers": [5.0, 0.05, Vector3(0.4, 0.85, 0.0), 0.9, Color(1.0, 0.45, 0.12), true], "dust": [9.0, 0.05, Vector3(0.3, -0.04, 0.05), 0.35, Color(B.fog.lightened(0.4), 0.5), true], "snow": [7.0, 0.09, Vector3(0.75, -1.25, 0.15), 0.45, Color(0.97, 0.98, 1.0, 0.95), false], "rain": [0.8, 0.02, Vector3(1.6, -13.0, 0.4), 0.0, Color(0.70, 0.80, 0.92, 0.34), false], "petals": [9.0, 0.10, Vector3(0.6, -0.7, 0.15), 0.9, Color(0.96, 0.90, 0.96), false], "blizzard": [3.2, 0.07, Vector3(8.5, -1.9, 0.8), 0.0, Color(1.0, 1.0, 1.0, 0.80), false], "drift": [5.0, 5.0, Vector3(7.0, 0.05, 0.5), 0.3, Color(0.93, 0.96, 1.0, 0.20), false], "sand": [6.0, 3.6, Vector3(5.0, 0.05, 0.4), 0.3, Color(Color(B.earth[1]).lightened(0.45), 0.10), false], "steam": [6.0, 3.0, Vector3(0.4, 0.5, 0.1), 0.4, Color(0.86, 0.86, 0.90, 0.10), false]}[kind]
	var g := GPUParticles3D.new(); g.amount = maxi(1, n); g.lifetime = F[0]; g.preprocess = F[0]; g.visibility_aabb = AABB(Vector3(-32, -12, -26), Vector3(64, 26, 52)); g.fixed_fps = 0 if kind == "rain" else 30; var m := ParticleProcessMaterial.new(); m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; var up: float = -F[2].y * F[0]; var high := clampf(up * 0.5, 0.6, 4.6)
	m.emission_box_extents = Vector3(25, high, 17); g.position = Vector3(-F[2].x * F[0] * 0.5, high + (0.4 if up > 0 else 0.0) + (up * 0.42 if up > 0 else 0.0), 0); m.direction = F[2].normalized(); m.spread = 4 if kind == "rain" else 7 if kind == "blizzard" else 14; var sp: float = F[2].length(); m.initial_velocity_min = sp * 0.75; m.initial_velocity_max = sp * 1.25; m.gravity = Vector3.ZERO; m.scale_min = 0.6; m.scale_max = 1.4
	if F[3] > 0: m.turbulence_enabled = true; m.turbulence_noise_strength = F[3]; m.turbulence_noise_scale = 3.0; m.turbulence_influence_min = 0.04; m.turbulence_influence_max = 0.12
	var gr := Gradient.new(); gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); gr.offsets = PackedFloat32Array([0, 0.12, 0.85, 1]); var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt
	var q := QuadMesh.new(); q.size = Vector2.ONE * F[1]; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.albedo_color = F[4]; mt.vertex_color_use_as_albedo = true; mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if F[5] else BaseMaterial3D.BLEND_MODE_MIX; mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	if kind == "rain": q.size = Vector2(0.018, 0.75); g.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	elif kind in ["leaves", "petals"]: q.size = Vector2(F[1], F[1] * 0.6); m.particle_flag_rotate_y = true; m.angle_min = 0; m.angle_max = 360; m.angular_velocity_min = -160; m.angular_velocity_max = 160; q.orientation = PlaneMesh.FACE_Y; mt.albedo_texture = _leaf_picture()
	else: mt.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; mt.albedo_texture = _soft(Color.WHITE)
	if kind == "blizzard": q.size = Vector2(0.05, 0.42); mt.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; g.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	if kind in ["rain", "snow", "blizzard"]: mt.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; mt.distance_fade_min_distance = 3.5; mt.distance_fade_max_distance = 11.0   # no thick bars before the lens
	if F[5]: mt.albedo_color = F[4] * (2.4 if kind == "embers" else 1.0)
	q.material = mt; g.process_material = m; g.draw_pass_1 = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; layer[6].add_child(g); return [g, mt, not F[5], mt.albedo_color]
func _leaf_picture() -> ImageTexture:
	var im := Image.create_empty(24, 16, false, Image.FORMAT_RGBA8)
	for y in 16: for x in 24: var u := (x + 0.5) / 24.0; var w := absf((y + 0.5) / 8.0 - 1.0); var a := 1.0 if w < sin(PI * u) * 0.95 else 0.0; im.set_pixel(x, y, Color(1, 1, 1, a) * (0.8 if w < 0.12 else 1.0))
	im.fix_alpha_edges(); return ImageTexture.create_from_image(im)

# ---------------------------------------------------------------- every frame
func _camera(k: float) -> void:
	var h := him(); var to := h + Vector3(0, 0.7, 0); var up := deg_to_rad(lerpf(43, 24, close))
	if partner: to = to.lerp(partner.global_position + Vector3(0, 1.1, 0), 0.55)
	if not free_cam: aim = aim.lerp(to, k); aim.x = clampf(aim.x, Land.EDGE.position.x + 2.2, Land.EDGE.end.x - 2.4) if Land.RIM else clampf(aim.x, -17, 17)
	var away := lerpf(far, minf(far, 6.2), close); cam.global_position = aim + Vector3(0, sin(up), cos(up)) * away; cam.look_at(aim)
	if film: film.look(cam)
	if Fx.shake > 0.01: var t := Time.get_ticks_msec() * 0.001; cam.h_offset = sin(t * 71.0) * Fx.shake * 0.10; cam.v_offset = sin(t * 83.0 + 1.0) * Fx.shake * 0.10
	else: cam.h_offset = 0.0; cam.v_offset = 0.0
	sun.directional_shadow_max_distance = clampf((away * sin(up) + 1.2) / sin(up - deg_to_rad(cam.fov / 2)) * 1.04, 10, 60)   # as far as the upper edge of the picture sees the ground
	var fight := herd != null and herd.all.any(func(b): return b.mood == "hunt" and b.gap < 7.0); wide_ = lerpf(wide_, 2.1 if fight else 1.35 if ally else 1.0, 0.04); RenderingServer.global_shader_parameter_set("g_see", wide_)
	RenderingServer.global_shader_parameter_set("hero_pos", h); RenderingServer.global_shader_parameter_set("cam_pos", cam.global_position)

func _process(dt: float) -> void:
	if at_exit and plan.has("doors"):
		var d := _door(); at_exit.visible = not d.is_empty()
		if d and at_door != d[2]: at_door = d[2]; after = "res://maps/%s.json" % d[2]; at_exit.text = "Enter  ·  " + Names.of(name_of(d[2]))
	elif at_exit: at_exit.visible = after != "" and Vector2(hero.global_position.x - plan.exit[0], hero.global_position.z - plan.exit[1]).length() < 2.6 or Land.RIM and after != "" and absf(hero.global_position.x - Land.EDGE.end.x) < 2.2 and plan.exit[0] > 0 and Land.trodden(hero.global_position.x, hero.global_position.z) > 0.3
	var t := Time.get_ticks_msec() / 1000.0; clock.modulate.a = 0.0 if Speech.on else 1.0; hint.modulate.a = clock.modulate.a; clock.text = heaven.words() + ("" if pace < 0 else "\n%d FPS, %s" % [Engine.get_frames_per_second(), PACES[pace][0]]); tally.position.y = tall_ + (0 if pace < 0 else 28); RenderingServer.global_shader_parameter_set("g_time", t)
	for l in lamps: var o: float = l[2]; var w := sin(t * 9.1 + o) * 0.5 + sin(t * 15.7 + o * 3) * 0.3 + sin(t * 4.3 + o * 7) * 0.4; l[0].light_energy = l[1] * heaven.lamps * (1 + 0.10 * w)   # only the brightness flickers: a lamp that moves would draw its shadows anew in every frame
	_company(dt); _camera(1 - exp(-7.0 * dt))

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: far = maxf(4.0, far * 0.92)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: far = minf(24.0, far * 1.08)
		if e.button_index == MOUSE_BUTTON_LEFT: hero.hit()
	if e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE: get_tree().change_scene_to_file("res://menu.tscn")
	if e is InputEventKey and e.pressed and at_exit and at_exit.visible and e.keycode in [KEY_ENTER, KEY_E]: Land.file = after; get_tree().change_scene_to_file("res://main.tscn")
	if e is InputEventKey and e.pressed and e.keycode == KEY_T: heaven.skip += 1.0
	if e is InputEventKey and e.pressed and e.keycode == KEY_F9: creatures(50 if many < 50 else 75 if many < 75 else 100 if many < 100 else 0)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F3: _pace()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F: story.trade.use()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_M: story.chart.open()
	if e is InputEventKey and e.pressed and e.keycode == KEY_F8: heaven.turn_next(3.0)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_Z, KEY_CTRL]: hero.bend(not hero.low)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_V: repose.use()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_P: story.party.open()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F10: story.settings.open()
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_R and is_instance_valid(ally): var why := ally.use(); if why: story.hud.tell(why, Ally.ALL[ally.who].pic)
	if e is InputEventKey and e.pressed and e.keycode == KEY_G: get_tree().change_scene_to_file("res://bo-suu-tap.tscn")
	if e is InputEventKey and e.pressed and not e.echo and e.keycode >= KEY_1 and e.keycode <= KEY_8:
		if e.keycode == KEY_8: (hero.sip_of(hero.bag.flask()) if hero.bag.flask() else story.hud.tell("Chưa có linh dược nào"))
		elif e.ctrl_pressed: show_layers(e.keycode - KEY_0)      # for whoever builds the map
		else: hero.sip_of(Craft.BELT[e.keycode - KEY_1])

# ---------------------------------------------------------------- creatures
var many := 0
func _herd(ui: CanvasLayer) -> void:   # in the game 50 on the first map of a chapter, 100 on the last; in tests and pictures none, unless quai=N asks for them
	hero.collision_layer = 8; hero.collision_mask = 1 | 2 | 4; layer[5].add_child(herd); herd.begin(self, solids, folk); var args := OS.get_cmdline_user_args(); layer[5].add_child(story); story.begin(self, hero, plan, words().is_empty() or words()[0] in ["play", "quest", "nv", "fps", "quai", "choi", "hud", "ruong", "ban", "an", "loi-an", "am", "ket"] or "phu" in words() or "loi" in words(), words().is_empty()); herd.settle(); many = 0 if words() else -1; hidden.begin(self, ui); legend.begin(self, ui); add_child(menu); menu.begin(self); errand.begin(self); repose.begin(self, ui)
	for a in args: if a.begins_with("quai="): many = int(a.trim_prefix("quai="))
	tally.add_theme_font_size_override("font_size", 20); tally.add_theme_color_override("font_color", Color("f0e6cc")); tally.add_theme_constant_override("outline_size", 6); tally.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.55)); tally.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; ui.add_child(tally); tally.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 24); tally.grow_horizontal = Control.GROW_DIRECTION_BEGIN; tally.position.y += 62; tall_ = tally.position.y; tally.visible = many != 0
	for a in args: if a.begins_with("ban="): story.bag.friends[a.substr(4)] = 0; story.bag.ally = a.substr(4)      # for tests: who goes with him
	bring_ally()
	herd.count_changed.connect(func(n: int): tally.text = "Quái: %d" % n if n else ("Đã dọn sạch quái" if herd.made else ""))
	if many < 0: creatures(-1, true)
	else: creatures(many)

## The friend Cai has chosen comes to him; if he lives on this map he walks up from where he stands.
var ally: Ally; var wide_ := 1.0
func bring_ally(new := false) -> void:
	if is_instance_valid(ally): hero.cast(Spells.shine(ally.global_position, Color("cfe0b0"), 0.6)); ally.queue_free()
	ally = null; var id: String = story.bag.ally; if id == "": return
	var at := Ally.beside(self); var turn := hero.facing
	for f in folk.duplicate():
		if f.id != id or Legend.of(key): continue
		if new and f.distance() < 9.0: at = Vector2(f.global_position.x, f.global_position.z); turn = f.facing
		if partner == f: partner = null; hero.busy = false; box.visible = false
		if near_one == f: near_one = null
		folk.erase(f); f.queue_free()
	ally = Ally.make(id, self, at, turn); layer[5].add_child(ally); _glide(ally); if new: ally.say("come"); hero.cast(Spells.shine(ally.global_position, Color("ffd890"), 0.8))

func off(p: Vector2) -> float:   # how far from the way through the map
	var d := 99.0
	for q in trail: d = minf(d, p.distance_to(q))
	return d

func creatures(n: int, play := false) -> void:   # play: packs, elites and senses as quai.json has them for this chapter; else a crowd of n
	if plan.has("quai"): n = int(plan.quai) if n < 0 else mini(n, int(plan.quai) * 3); play = play and n > 0      # a hidden map says itself how many it holds; it is too small for a crowd
	if play: herd.people_it(n, plan.get("spawns", []), int(plan.get("land", 3)), int(plan.get("stage", 1))); many = herd.made
	else: herd.play = {}; herd.ring = Herd.RING; many = n; herd.fill(n, plan.get("spawns", []), int(plan.get("land", 3)), int(plan.get("stage", 1)))
	tally.visible = many > 0
	for o in herd.all: _glide(o)

# ---------------------------------------------------------------- places for those who live here; the way on
var after := ""; var at_exit: Label
## A map with several ways out: "doors": [[x, z, key of the map it leads to], ...]. One goes in where the way from the last map comes out.
var at_door := ""
static var left := ""      # the map he came from
func _door() -> Array:      # the way out he stands at
	for q in plan.get("doors", []): if Vector2(hero.global_position.x - q[0], hero.global_position.z - q[1]).length() < 2.8 and FileAccess.file_exists("res://maps/%s.json" % q[2]): return q
	return []
func _enter() -> void:      # he comes in by the door that leads back to where he was
	for q in plan.get("doors", []): if q[2] == left: plan.start = [q[0], q[1]]
	left = key
static func name_of(k: String) -> String: var f := "res://maps/%s.json" % k; return str(JSON.parse_string(FileAccess.get_file_as_string(f)).get("name", "")) if FileAccess.file_exists(f) else ""

func _marks() -> void:   # empty places for creatures, people and the boss: whoever makes them finds these by group and puts his scenes there
	for q in [["cho_quai", plan.get("spawns", [])], ["cho_nguoi", plan.get("people", [])], ["cho_trum", [plan.boss] if plan.get("boss") else []], ["cho_vao", [plan.start]], ["cho_ra", [plan.exit]]]:
		for i in q[1].size():
			var p: Array = q[1][i]; var m := Marker3D.new(); m.name = "%s_%d" % [q[0], i + 1]; m.position = Vector3(p[0], Land.floor_at(p[0], p[1]), p[1]); m.add_to_group(q[0]); add_child(m)
			if p.size() > 2 and p[2] is String: m.set_meta("canh", p[2])   # the thing this person belongs to

func _title(ui: CanvasLayer) -> void:
	var last: Array = Land.ENDS.get(key, []); if not plan.has("stage") and last.is_empty(): return
	var n := int(plan.get("land", plan.get("chapter", 3))); var s := int(plan.get("stage", 1)); var to := Land.next_of(key, n, s); after = "res://maps/%s.json" % to if to else ""
	if after and not FileAccess.file_exists(after) or plan.has("hidden"): after = ""
	at_exit = Label.new(); at_exit.text = "Enter: đi tiếp sang map kế"; at_exit.visible = false; ui.add_child(at_exit); at_exit.add_theme_font_size_override("font_size", 26); at_exit.add_theme_color_override("font_shadow_color", Color.BLACK); at_exit.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 210); at_exit.add_theme_font_size_override("font_size", 34); at_exit.add_theme_color_override("font_color", Color("ffe9b0")); at_exit.add_theme_constant_override("shadow_outline_size", 12)      # above the row of skills, which used to cover it
	if words().size() > 1: return
	var t := Label.new(); t.text = "%s\n%s" % [last[1], plan.name] if last else "Chương %d · %s\n%s" % [n, "map ẩn" if plan.has("hidden") else "màn %d" % s, plan.name]; t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; t.add_theme_font_size_override("font_size", 40); t.add_theme_color_override("font_color", Color("f0dca8")); t.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85)); t.add_theme_constant_override("shadow_offset_y", 3); ui.add_child(t); t.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 80)
	if heaven.idea: var y := Label.new(); y.text = heaven.idea; y.add_theme_font_size_override("font_size", 21); y.add_theme_color_override("font_color", Color("efe9da")); y.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); y.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; y.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; y.custom_minimum_size = Vector2(860, 0); t.add_child(y); y.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE); y.position.y += 64
	var w := create_tween(); w.tween_interval(4.6); w.tween_property(t, "modulate:a", 0.0, 1.2); w.tween_callback(t.queue_free)

# ---------------------------------------------------------------- pictures and tests
func snap(file: String, frames := 40) -> void:
	for i in frames: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(file); print("shot ", file.get_file())

func _do_layers(dir: String) -> void:
	hint.visible = false; story.hud.hide_ = true; hero.place(Vector3(-5.2, 0, 0.1), 0.9); far = 21; aim = hero.global_position
	for i in 7: show_layers(i + 1); await snap(dir + "/lop-%s.png" % LAYERS[i], 60 if i == 6 else 12)
	get_tree().quit()

func _do_shots(dir: String) -> void:
	hint.visible = false
	var only := words().slice(2)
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

func _do_anhban(dir: String) -> void:   # anhban DIR map.json ban=bram: the friend at his side, in a fight, doing his skill, on his knees; the window where he is chosen
	var id: String = story.bag.ally; story._ready_for(int(plan.get("land", 3))); hero.wear(); hero.bag.friends = {"bram": 130, "odo": 40}; await get_tree().create_timer(1.0).timeout; var shot := func(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/ban-%s-%s.jpg" % [dir, id, n], 0.92)
	var a := herd.here(); var q := Vector2(plan.exit[0], plan.exit[1]); var ways := roads.spread(q, 0.36); hero.driven = true
	for k in 150: var me := herd.here(); var l := roads.lead(me, ways, 0.36); hero.step((l - me).normalized(), false, 1 / 60.0); await get_tree().physics_frame
	hero.step(Vector2.ZERO, false, 1 / 60.0); await get_tree().create_timer(0.5).timeout; await shot.call("di"); a = herd.here(); hero.driven = false; Spells.peace = false; herd.clear_all(); var n := 0
	for k in 60:
		var p := a + Vector2(2.6 + (k % 3) * 0.7, 0).rotated(k * 0.7); if n < 4 and roads.room(p) > 0.6 and Land.open(p.x, p.y): var b: Beast = herd.add(["linh_xuong", "soi", "tu_si_suong", "linh_khien"][n], n, p); b.top = 900.0; b.life = 900.0; b.mood = "hunt"; _glide(b); n += 1
	for k in 4: hero.hp = hero.top; await get_tree().create_timer(0.55).timeout; hero.hit(); await shot.call("danh%d" % (k + 1))
	ally.wait = 0.0; while ally.body.acting != "": await get_tree().process_frame
	ally.use(); await get_tree().create_timer(0.62 if id == "bram" else 1.0).timeout; await shot.call("kynang"); await get_tree().create_timer(2.6).timeout; ally.safe = 0.0; ally.guard = 0.0; ally.suffer(9999.0, a3(a)); hero.hp = hero.top; Spells.peace = true; herd.clear_all(); hero.place(ally.global_position + Vector3(0.9, 0, 0.4)); await get_tree().create_timer(1.9).timeout; await shot.call("quy")
	story.party.open(); await get_tree().process_frame; story.party.fill(); await get_tree().process_frame; await get_tree().process_frame; await shot.call("bang"); get_tree().quit()
func a3(p: Vector2) -> Vector3: return Vector3(p.x, 0, p.y)

func _do_ban(_d: String) -> void:   # ban map.json, headless: Cai walks to the way out and to six places all over the map; does the friend keep up, does he get stuck, does he stand in anything?
	var bad := {}; var a := Vector2(plan.start[0], plan.start[1]); var r := RandomNumberGenerator.new(); r.seed = 5; var goals := [Vector2(plan.exit[0], plan.exit[1])]; var from := roads.spread(a, 0.34); Spells.peace = true; hero.set_physics_process(false); hero.driven = true; hero.place(Vector3(a.x, 0, a.y))
	for k in 4000: if goals.size() < 7: var p := Vector2(r.randf_range(Land.EDGE.position.x, Land.EDGE.end.x), r.randf_range(Land.EDGE.position.y, Land.EDGE.end.y)); if roads.room(p) > 0.5 and from[roads.cell(p)] != Way.FAR: goals.append(p)
	var leaps := 0; var worst := 0.0; var walked_ := 0.0; var met := 0
	for id: String in Ally.ALL.keys().slice(0, 1 if key.ends_with("1") or key.ends_with("3") or key.ends_with("5") else 2).slice(-1):
		story.bag.friends[id] = 0; story.bag.ally = id; bring_ally(); var pal := ally; await get_tree().physics_frame
		for g: Vector2 in goals:
			var ways := roads.spread(g, 0.34); var last := 0.0
			for k in 1500:
				var me := herd.here(); var q := roads.lead(me, ways, 0.34); if me.distance_to(g) < 0.8: break
				if q == me: break
				hero.step((q - me).normalized(), k % 400 < 260, 1 / 60.0); await get_tree().physics_frame; walked_ += me.distance_to(herd.here()); last = last + 1 if me.distance_to(herd.here()) < 0.004 else 0.0; if last > 60: break
				var gap := pal.flat().distance_to(herd.here()); worst = maxf(worst, gap); if gap < 0.35: met += 1
				if roads.room(pal.flat()) < 0.12: bad["he stands in something at %.1f %.1f" % [pal.flat().x, pal.flat().y]] = 1
				if not Land.open(pal.flat().x, pal.flat().y): bad["he stands in deep water at %.1f %.1f" % [pal.flat().x, pal.flat().y]] = 1
		leaps += pal.leaps
	if leaps > 1: bad["left behind %d times" % leaps] = 1
	if met > 20: bad["%d steps inside Cai" % met] = 1
	for q in bad.keys().slice(0, 4): print("FAIL ", q)
	print("BAN %s: %s, %.0f m, at most %.1f m behind, left behind %d, too near %d" % ["OK" if bad.is_empty() else "BAD", story.bag.ally, walked_, worst, leaps, met]); get_tree().quit(int(not bad.is_empty()))

func _do_ket(_d: String) -> void: await StuckTrial.new().run(self)      # ket map.json, headless: is there a place where he gets stuck?

func _do_ruong(_d: String) -> void:   # ruong map.json, headless: can every chest be walked to, and the way out still? how well are the hidden ones hidden?
	var bad := 0; var a := Vector2(plan.start[0], plan.start[1]); var far := roads.spread(a, 0.34); var l := []; if far[roads.cell(Vector2(plan.exit[0], plan.exit[1]))] == Way.FAR: bad += 1; print("FAIL the way out is shut")
	for b in story.boxes:
		if b.breaks(): continue
		var p := Vector2(b.to.x, b.to.z); var ok := false; for i in 24: for r: float in [0.8, 1.0, 1.25, 1.5]: ok = ok or far[roads.cell(p + Vector2.from_angle(i * TAU / 24) * r)] != Way.FAR
		if not ok: bad += 1; print("FAIL nobody gets to the chest at %.1f %.1f" % [p.x, p.y])
		if b.secret: l.append([b.secret, snappedf(b.get_meta("hidden"), 0.01), snappedf(off(p), 0.1), snappedf(p.x, 0.1), snappedf(p.y, 0.1)])
	if l.size() < (1 if plan.has("hidden") else 3): bad += 1; print("FAIL only %d hidden" % l.size())
	print("RUONG %s: %d hidden %s" % ["OK" if bad == 0 else "%d FAULTS" % bad, l.size(), l]); get_tree().quit(int(bad > 0))

func _do_hud(file: String) -> void:   # hud FILE map.json X Z: the screen with everything on it: strength, waiting, good and bad things, on him and on creatures
	hint.visible = false; var a := words().slice(2); Spells.peace = true; hero.place(Vector3(float(a[0]), 0, float(a[1])), 0.8); far = 11.0; aim = hero.global_position + Vector3(0, 0.7, 0); var p := herd.here(); hero.vigor = 30.0; hero.hp = hero.top * 0.62; hero.wait.bell = 2.3; hero.wait.dash = 0.5
	for q in [["chay", 3.0], ["doc", 5.0], ["yeu", 2.5], ["cham", 1.2], ["hoi", 5.0], ["manh", 11.0]]: hero.ills.put(q[0], float(Ills.ALL[q[0]][2])); hero.ills.on[q[0]].left = q[1]
	for i in 3: var q := beside(p, 2.0 + i * 0.7) if i == 0 else p + Vector2(-2.2 + 4.4 * (i - 1), -1.4); var b := herd.add(["linh_khien", "soi", "linh_xuong"][i], i * 3, q); _glide(b); b.suffer(6.0, hero.global_position); b.ills.put("chay", 9.0); b.ills.put(["giap", "cham", "doc"][i], 9.0)
	hero.set_process(false); await snap(file, 12); get_tree().quit()

func beside(p: Vector2, off: float) -> Vector2:   # a free spot beside this one, first towards the camera
	for k in 16: var q := p + Vector2(0, 1).rotated((k + 1) / 2 * (1 if k % 2 else -1) * TAU / 16) * off; if Hero.dry(q) and herd.way.room(q) > 0.3: return q
	return p + Vector2(0, off)

func _do_look(file: String) -> void:   # one picture: look FILE map.json X Z FAR
	hint.visible = false; var a := words().slice(2)
	if a[0] == "ta":   # look FILE map.json ta 1.6 FAR quai=50: beside the first elite, a little before it
		for b in herd.all:
			if not b.elite: continue
			var q: Vector2 = b.at + b.look.rotated(0.5) * (b.wide + float(a[1])); if not free_at(q, 0.3): q = b.at + b.look.rotated(-0.5) * (b.wide + float(a[1]))
			a[0] = str(q.x); a[1] = str(q.y); print("elite ", b.called(), " life ", b.life, " skills ", b.skills); break
	if a[0] == "ai":   # look FILE map.json ai npc_07 FAR: in front of one of the people here
		Spells.peace = true
		for f in folk:
			if f.id != str(a[1]): continue
			for g in folk: if g != f: g.visible = g.position.distance_to(f.position) > 2.5
			hero.visible = false; hero.collision_layer = 0; hero.collision_mask = 0; hero.set_physics_process(false); hero.place(Vector3(f.position.x, 0, f.position.z), 0.8); far = float(a[2]); aim = f.position + Vector3(0, 0.95, 0); f.look_at(f.position + Vector3(0.25, 0, 1), Vector3.UP, true); f.set_process(false); f.set_physics_process(false); print("met ", f.id, " at ", f.position, " room ", snappedf(roads.room(Vector2(f.position.x, f.position.z)), 0.01)); await snap(file, 2); get_tree().quit(); return
		if a[0] == "ai": print("FAIL nobody of that name here"); get_tree().quit(1); return
	if a[0] == "loi":   # look FILE map.json loi FAR: before the way into the hidden map, where it is in the game itself
		Spells.peace = true
		if hidden.doors.is_empty(): print("FAIL no way in here"); get_tree().quit(1); return
		var d: Dictionary = hidden.doors[0]; var q: Vector2 = d.front + Vector2(0.9, 0.5); print("LOI ", d.key, " at ", d.at, " off the way ", snappedf(off(d.at), 0.1)); hero.place(Vector3(q.x, 0, q.y), PI); far = float(a[1]); aim = Vector3(d.front.x, Land.h(d.front.x, d.front.y) + 0.6, d.front.y); await snap(file, 2); get_tree().quit(); return
	if a[0] == "ky":   # look FILE map.json ky 8: the shard of memory of a chapter
		var m := Memory.new(); story.add_child(m); m.tell(int(a[1])); await get_tree().create_timer(4.0).timeout; await snap(file, 2); get_tree().quit(); return
	if a[0] == "phu":   # look FILE map.json phu 2 FAR: beside the side boss
		Spells.peace = true
		for f in story.foes: if f is Rival: var q := beside(f.flat(), f.wide + float(a[1])); a[0] = str(q.x); a[1] = str(q.y); print("rival ", f.tag.text, " at ", f.flat(), " room ", snappedf(herd.way.room(f.flat()), 0.01), " off the way %.1f from the start %.1f from the exit %.1f" % [off(f.flat()), f.flat().distance_to(Vector2(plan.start[0], plan.start[1])), f.flat().distance_to(Vector2(plan.exit[0], plan.exit[1]))]); break
	hero.place(Vector3(float(a[0]), 0, float(a[1])), 0.8); far = float(a[2]); aim = hero.global_position + Vector3(0, 0.7, 0); await snap(file, 2); get_tree().quit()

func _do_canh(dir: String) -> void:   # canh DIR map.json name:x,y,z:x,y,z:fov ... : pictures from any place, looking at any place, as the films see it. name:x,z:far is the view of the game with Cai at x z
	hint.visible = false; clock.visible = false; story.hud.hide_ = true; free_cam = true
	for w in words().slice(2):
		var a: PackedStringArray = w.split(":"); var p := a[1].split_floats(",")
		if p.size() == 2: set_physics_process(true); cam.fov = 32; hero.place(Vector3(p[0], 0, p[1]), 0.8); far = float(a[2]); aim = hero.global_position + Vector3(0, 0.7, 0); _camera(1.0)
		else: var q := a[2].split_floats(","); set_physics_process(false); set_process(false); far = 40.0; cam.fov = float(a[3]); cam.look_at_from_position(Vector3(p[0], p[1], p[2]), Vector3(q[0], q[1], q[2])); sun.directional_shadow_max_distance = 90; RenderingServer.global_shader_parameter_set("cam_pos", cam.global_position)
		if "ngoi" in a[0]: hero.stand(true); repose.always = true; hero.sit(repose.seats[int(a[0])])      # 3ngoi: he sits on the fourth seat
		if a.size() > 4:      # ... :MOVE@second@x,y,z : the first foe of the map stands there in that moment of the move
			var o := a[4].split("@"); var at := o[2].split_floats(","); var b: Actor = story.foes[0].body; story.foes[0].set_physics_process(false); story.foes[0].set_process(false); story.foes[0].global_position = Vector3(at[0], at[1], at[2]); story.foes[0].rotation.y = 0; b.rotation.y = 0; b.set_process(false); b.tree.active = false; b.player.play(o[0]); b.player.seek(float(o[1]), true); b.player.pause(); b.settle()
		await snap(dir + "/%s.png" % a[0], 30 if "ngoi" in a[0] else 14 if a.size() > 4 else 3)
	get_tree().quit()

func _do_album(dir: String) -> void:   # album DIR c01-m01 c01-m02 ... : three views of every map and its small picture for the menu
	var keys := words().slice(2); var key := Land.file.get_file().get_basename(); hint.visible = false
	for c: CanvasLayer in find_children("*", "CanvasLayer", true, false): c.visible = false      # the land alone
	clock.visible = false; var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1])
	for q in [["-1", 0.16], ["-2", 0.5], ["-3", 0.84]]:
		var p := a.lerp(b, q[1]); var o := p
		if q[1] == 0.5 and plan.get("boss"): p = Vector2(plan.boss[0], plan.boss[1]); o = p
		for k in 200: if Hero.dry(o) and free_at(o, 0.2): break; o = p + Vector2(0, 0.15 * (k / 2) * (1 if k % 2 else -1))
		hero.place(Vector3(o.x, 0, o.y), 0.8); far = 25; free_cam = true; aim = Vector3(p.x, 0.5, 0.2); _camera(1.0)
		for i in 30: await get_tree().process_frame
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.save_jpg(dir + "/" + key + q[0] + ".jpg", 0.9)
		if q[0] == "-2": im.resize(400, 225, Image.INTERPOLATE_LANCZOS); var f := FileAccess.open("res://maps/nho/%s.thumb" % key, FileAccess.WRITE); f.store_buffer(im.save_jpg_to_buffer(0.86)); f.close()
	print("album ", key); var n := keys.find(key) + 1
	if n >= keys.size(): get_tree().quit()
	else: Land.file = "res://maps/%s.json" % keys[n]; get_tree().change_scene_to_file("res://main.tscn")
## yen - MAP MAP … quai=N: is the ground where people live safe? He stirs up the creatures, runs into the camp and waits there: none may come in, none may go on hunting him, and the people stay inside.
func _do_yen(_dir := "") -> void:
	var keys := words().slice(2); var key := Land.file.get_file().get_basename(); var bad := {}; var say := func(what: String, at: String) -> void: bad[what] = bad.get(what, 0) + 1; if bad[what] == 1: print("  FAIL ", key, " ", what, " ", at)
	hero.driven = true; if herd.all.is_empty() and herd.refuge: creatures(-1, true)
	for b in herd.all: if herd.safe(b.at): say.call("set out inside", b.name)
	for f in folk: if not herd.safe(Vector2(f.position.x, f.position.z)): say.call("somebody lives outside", f.id)
	if herd.refuge and herd.all:
		var first: Beast = herd.all[0]; for b in herd.all: if b.at.distance_to(herd.refuge[0][0]) < first.at.distance_to(herd.refuge[0][0]): first = b
		hero.place(Vector3(first.at.x + 1.6, 0, first.at.y), 0.0); hero.hp = 1e9; for b in herd.all: b.mood = "hunt"
		for i in 60: await get_tree().physics_frame
		var c: Vector2 = herd.refuge[0][0]; hero.place(Vector3(c.x, 0, c.y), 0.0); var hunted := 0
		for i in 60 * 16:
			await get_tree().physics_frame
			if i % 10: continue
			for b in herd.all:
				if herd.safe(b.at, -0.05): say.call("a creature inside", "%s at %.1f %.1f after %.1f s" % [b.name, b.at.x, b.at.y, i / 60.0])
				if i > 300 and b.mood == "hunt": hunted += 1
			for f in folk: if f.roads and not herd.safe(Vector2(f.position.x, f.position.z), 0.1): say.call("somebody went out", "%s at %.1f %.1f" % [f.id, f.position.x, f.position.z])
		if hunted: say.call("still hunted in the camp", str(hunted))
	print("YEN ", key, " OK" if bad.is_empty() else " FAIL " + str(bad), " circles ", herd.refuge.map(func(q): return "%.1f %.1f r%.1f" % [q[0].x, q[0].y, q[1]]), " creatures ", herd.all.size()); var n := keys.find(key) + 1
	if n >= keys.size(): get_tree().quit()
	else: Land.file = "res://maps/%s.json" % keys[n]; get_tree().change_scene_to_file("res://main.tscn")

func _do_works(dir: String) -> void:   # works DIR c01-m01 ... : has everybody who works something to work at, and a smith his anvil under the hammer? DIR "-": no pictures
	var keys := words().slice(2); var key := Land.file.get_file().get_basename(); var bad := []; hint.visible = false; clock.visible = false; hero.driven = true
	for c: CanvasLayer in find_children("*", "CanvasLayer", true, false): c.visible = false
	for f: Folk in folk:
		var me := Vector2(f.position.x, f.position.z); var had := []; var kind := f.id
		for k: String in works.done: var l := k.split(" "); if Vector2(float(l[1]), float(l[2])).distance_to(me) < 0.05: had = works.done[k][1].map(func(q): return q[0]); kind = l[0]
		if f.chore == "work" and had.is_empty() and not f.roads: bad.append("%s works at nothing" % f.id)
		if kind == "tho_ren" and not ("anvil" in had or "bar" in had): bad.append("a smith without an anvil: " + f.id)
		if kind in Workplace.KIT or Workplace.of(kind) in Workplace.KIT: print("  %s %s: %s of %d" % [key, f.id, ", ".join(had), Workplace.KIT[Workplace.of(kind)].size()])
		if dir == "-" or had.is_empty(): continue
		heaven.set_now(11.0, "quang"); var t := f.home; var at_ := Workplace.out(me, t, 2.3, 3.3); hero.place(Vector3(me.x - sin(t) * 1.6, 0, me.y - cos(t) * 1.6), 0.8); hero.visible = false; free_cam = true; f.talking = false; f.body.hold("work" if f.chore else "", 0.0)
		for i in 14: await get_tree().process_frame
		var y := f.position.y; set_process(false); cam.look_at_from_position(Vector3(at_.x, y + 2.2, at_.y), f.position + Vector3(sin(t) * 0.5, 0.75, cos(t) * 0.5)); cam.fov = 42; for i in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s-%s.jpg" % [dir, key, f.id.replace(":", "_")], 0.9); set_process(true)
	print("WORKS ", key, " OK" if bad.is_empty() else " FAIL " + "; ".join(bad)); var n := keys.find(key) + 1
	if n >= keys.size(): get_tree().quit()
	else: Land.file = "res://maps/%s.json" % keys[n]; get_tree().change_scene_to_file("res://main.tscn")
func _do_folk(dir: String) -> void:   # he goes to each one in the camp and talks
	hint.visible = false; hero.driven = true; var only := words().slice(2)
	for i in folk.size():
		if only and not str(i) in only: continue
		var f := folk[i]; var at := Vector2(f.global_position.x, f.global_position.z); var d := Vector2.ZERO
		for k: float in [0.7, 0.0, -0.7, 1.4, -1.4, 2.4, -2.4]: if d == Vector2.ZERO and Hero.dry(at + Vector2(sin(f.home + k), cos(f.home + k)) * 1.25): d = Vector2(sin(f.home + k), cos(f.home + k)) * 1.25
		hero.place(f.global_position + Vector3(d.x, 0, d.y), f.home + PI); await get_tree().physics_frame; near_one = f; talk(); close = 1.0; aim = hero.global_position.lerp(f.global_position, 0.55) + Vector3(0, 0.9, 0); await snap(dir + "/noi-chuyen-%d.png" % i, 45); f.hush(); partner = null
	get_tree().quit()

## Everybody goes about: n villagers for a number of minutes, and nobody may get caught, stand in a thing, in deep water or in another. dao [MINUTES] [PEOPLE] map.json [quai=N]
func _do_dao(_dir := "") -> void:
	var w := words(); seed(5 + hash(w[-1])); var mins := float(w[1]) if w.size() > 1 else 4.0; var n := int(w[2]) if w.size() > 2 else 8; var bad := {}; var space := get_world_3d().direct_space_state; var probe := PhysicsShapeQueryParameters3D.new(); var cy := CylinderShape3D.new(); cy.height = 1.2; cy.radius = 0.22; probe.shape = cy; probe.collision_mask = 1
	var free_: Array = folk.filter(func(f): return f.roads); var from := Vector2(plan.start[0], plan.start[1]); var reach := walked; hero.driven = true; hero.visible = false; hero.collision_layer = 0; hero.place(Vector3(from.x, 0, from.y), 0.0); Spells.peace = true
	for k in 4000:
		if free_.size() >= n: break
		var p := Vector2(randf_range(Land.EDGE.position.x, Land.EDGE.end.x), randf_range(Land.EDGE.position.y, Land.EDGE.end.y)); if roads.room(p) < 0.6 or reach[roads.cell(p)] == Way.FAR or folk.any(func(f): return Vector2(f.position.x, f.position.z).distance_to(p) < 1.2): continue
		var f := Folk.make(Cast.villager(free_.size() % 3, int(plan.get("land", plan.get("chapter", 1)))), "Người %d" % free_.size(), [], p, randf() * TAU, Land.floor_at); f.hero = hero; f.collision_layer = 4; layer[5].add_child(f); folk.append(f); f.roam_on(roads, folk, trail, herd); free_.append(f)
	var say := func(what: String, where: String) -> void: bad[what] = bad.get(what, 0) + 1; if bad[what] <= 3: print("FAIL ", what, " ", where)
	var tread := {}; var slow := {}; var pair := {}; var y := {}; var seen := {}; var open_ := 0
	for k in reach.size(): open_ += int(reach[k] < Way.FAR)
	for i in int(mins * 3600):
		await get_tree().physics_frame
		if i % 6: continue
		for a in free_.size():
			var f: Folk = free_[a]; var p := f.global_position; var v := Vector2(p.x, p.z); var nm := "%s at %.2f %.2f" % [f.who, v.x, v.y]; seen[Vector2i(v / 2.0)] = 1
			probe.transform = Transform3D(Basis.IDENTITY, p + Vector3(0, 1.0, 0)); slow[f] = slow.get(f, 0) + 1 if space.intersect_shape(probe, 1) else 0; if slow[f] == 5: say.call("inside a thing", nm)
			if not Land.open(v.x, v.y): say.call("in deep water or on rock", nm)
			if absf(p.y - Land.floor_at(v.x, v.y)) > 0.05: say.call("not on the ground", nm)
			if y.has(f) and absf(p.y - y[f]) > 0.45: say.call("a jump in height", nm + " by %.2f" % (p.y - y[f]))
			y[f] = p.y; var tr: Array = tread.get_or_add(f, [v, 0])      # his legs go, and he does not
			if f.body.held_k > 0.6 and tr[0].distance_to(v) > 0.08: say.call("slides while it works or talks", nm)
			if f.body.pace < 0.3 or tr[0].distance_to(v) > 0.25: tread[f] = [v, 0]
			else: tr[1] += 1; if tr[1] == 14: say.call("treads on the spot", nm)
			for o in folk:
				if o == f: continue
				var d := Vector2(o.global_position.x - p.x, o.global_position.z - p.z).length(); var key_ := [f, o]; pair[key_] = pair.get(key_, 0) + 1 if d < 0.40 else 0; if pair[key_] == 5: say.call("one inside another", nm + " and " + o.who)
			for b in herd.all: var d := Herd.spine(b, v).distance_to(v); var key_ := [f, b]; pair[key_] = pair.get(key_, 0) + 1 if d < b.r + 0.12 else 0; if pair[key_] == 5: say.call("inside a creature", nm + " and " + b.name)
	var trips := 0; var gone := 0.0; var up := 0; var least := 9999
	for f: Folk in free_: trips += f.trips; gone += f.gone; up += f.given_up; least = mini(least, f.trips); if f.trips == 0 and f.gone < 15.0: say.call("got nowhere", "%s at %.2f %.2f, gone %.1f m" % [f.who, f.position.x, f.position.z, f.gone])
	print("DAO %s: %d people, %.0f minutes, %d places reached (the least %d), %.0f m walked, %d times given up, %d patches of 2 m seen of about %d%s" % ["OK" if bad.is_empty() else "BAD", free_.size(), mins, trips, least, gone, up, seen.size(), open_ * 0.09 / 4.0, "" if bad.is_empty() else " | " + str(bad)]); get_tree().quit()

func _do_tour(dir: String) -> void:   # six pictures from the start to the exit
	hint.visible = false; story.hud.hide_ = true; var a := Vector2(plan.start[0], plan.start[1]); var b := Vector2(plan.exit[0], plan.exit[1])
	for i in 6:
		var p := a.lerp(b, i / 5.0); var q := p
		for k in 200: if Hero.dry(q) and free_at(q, 0.2): break; q = p + Vector2(0, 0.15 * (k / 2) * (1 if k % 2 else -1))
		hero.place(Vector3(q.x, 0, q.y), 0.8); far = 19; aim = hero.global_position + Vector3(0, 0.7, 0); await snap(dir + "/tour-%d.png" % i, 45)
	get_tree().quit()

func _wait(s: float) -> void: await get_tree().create_timer(s).timeout

func _do_khung(dir: String) -> void:      # every window, without the land behind it
	hint.visible = false; get_viewport().disable_3d = true; var b := story.bag; for g in Items.GOODS: b.goods[g] = 0 if hash(g) % 7 == 0 else 3 + hash(g) % 19
	b.goods["vp-dong_vang"] = 2400; b.done["den"] = 6; var i := 0
	for id in Items.ALL: i += 1; if i % 5 == 0: b.add(id, false)
	for id in ["vk-kiem_bang", "tb-giap_vay", "tb-mu_qua", "tb-khien_trang", "tb-choang_sao"]: b.add(id, false); b.wear(b.things.size() - 1)
	var t: Dictionary = b.things[b.worn.vk]; t.forge = 7; t.extra = [["chi", 5]]; t.luck = 2; hero.wear(); await _wait(0.2); var u := story.trade.ui; u.ore = "vp-qu_06"
	story.pack.open(); await snap(dir + "/tui.png", 5); story.pack.tab = 5; story.pack.good = "vp-tl_03"; story.pack.fill(); await snap(dir + "/tui-vat.png", 4); story.pack.close(); u.open("ren"); u.ore = "vp-qu_06"; u.help = "vp-da_may"; u.fill(); await snap(dir + "/ren.png", 4); u.close(); u.brew_ = "vp-tl_03"; u.open("thuoc"); await snap(dir + "/thuoc.png", 4); u.close(); u.brew_ = "vp-mon_ham"; u.open("trai", 0); await snap(dir + "/trai.png", 4); u.close()
	b.friends["bram"] = 9; story.party.open(); await snap(dir + "/ban.png", 4); story.party.close(); box.show_("Bà Nesta", "", "Cháu lại đây sưởi một lát. Gió đêm nay lạnh hơn mọi đêm."); await snap(dir + "/noi.png", 4); get_tree().quit()

func _do_trade(dir: String) -> void:   # the smith, the healer, the campfire, and what grows here
	hint.visible = false; var b := story.bag
	if "hai" in words():      # only what grows wild: all of it at once, in the thickest grass of this map
		var ids := []; for h in Craft.HERBS + [["vp-thao_duoc", "vp-nam_dem", "vp-cu_rung"]]: for id in h: if not id in ids: ids.append(id)
		for k in 10: ids.append("vp-co_%02d" % (k + 1))
		var at := Vector2.ZERO; var thick := -9.0; var way: Way = herd.way; var w := 6; var row := ceili(ids.size() / float(w))
		for c in way.nx * way.nz:
			if walked[c] == Way.FAR or c % 5 or (c / way.nx) % 3: continue
			var p := way.spot(c); var g := 0.0
			for k in w * row: var q := p + Vector2((k % w - w / 2.0 + 0.5) * 1.15, (k / w - row / 2.0) * 1.25); g += Land.grassiness(q.x, q.y) - 2.0 * float(Land.depth(q.x, q.y) > -0.05 or not free_at(q, 0.15))
			if g > thick: thick = g; at = p
		for l in story.garden: l.queue_free()
		story.garden.clear()
		for k in ids.size(): var q := at + Vector2((k % w - w / 2.0 + 0.5) * 1.15, (k / w - row / 2.0) * 1.25); story.sprout(ids[k], q, k * 0.9, "")
		hero.place(Vector3(at.x, 0, at.y - 0.6), 0.0); hero.visible = false; far = 10; aim = Vector3(at.x, Land.h(at.x, at.y) + 0.3, at.y); print("HAI ", thick / ids.size(), " ", ids); await snap(dir + "/hai.png", 8); get_tree().quit(); return
	for g in Items.GOODS: b.goods[g] = 3 + hash(g) % 9
	b.goods["vp-dong_vang"] = 2400; b.done["den"] = 6; b.add("vk-kiem_bang", false); b.wear(b.things.size() - 1); b.add("tb-giap_vay", false); b.wear(b.things.size() - 1); b.add("tb-mu_qua", false)
	var t: Dictionary = b.things[b.worn.vk]; t.forge = 7; t.extra = [["chi", 5]]; t.luck = 2; story.trade.ui.ore = "vp-qu_06"
	hero.wear(); await _wait(0.3); story.trade.ui.open("ren"); await snap(dir + "/ren.png", 6); story.trade.ui.close(); story.trade.ui.brew_ = "vp-tl_03"; story.trade.ui.open("thuoc"); await snap(dir + "/thuoc.png", 6); story.trade.ui.close(); story.trade.ui.brew_ = "vp-mon_ham"
	get_viewport().disable_3d = true
	if story.trade.bells: story.trade.ui.open("trai", 0); await snap(dir + "/trai.png", 6); story.trade.ui.close(); get_viewport().disable_3d = false; hint.visible = true; hero.place(story.trade.bells[0].global_position + Vector3(0.9, 0, 0.5), -2.0); far = 7; aim = hero.global_position + Vector3(0, 0.8, 0); await snap(dir + "/chuong.png", 12)
	if story.garden: var l: Loot = story.garden[0]; hero.place(l.to + Vector3(0.9, 0, 0.3), -1.8); far = 6; aim = hero.global_position + Vector3(0, 0.7, 0); await snap(dir + "/hai.png", 12)
	get_tree().quit()

func _do_trace(dir: String) -> void:      # what feet leave behind, where he wades and on the ground
	hint.visible = false; var wet_ := Vector2.INF; var dry := Vector2(plan.start[0], plan.start[1]); get_viewport().disable_3d = true
	for r in range(4, 120): for k in 12:
		var p := dry + Vector2(sin(k * TAU / 12), cos(k * TAU / 12)) * r * 0.25
		if wet_ == Vector2.INF and Land.EDGE.has_point(p) and Land.depth(p.x, p.y) > 0.15 and Land.depth(p.x, p.y + 1.4) > 0.06 and Land.depth(p.x, p.y) < 0.33 and Land.deck(p.x, p.y) < -9 and Hero.dry(p): wet_ = p
	Air.damp = 1.0; far = 6.5
	for q in [["can", dry], ["loi", wet_]]:
		if q[1] == Vector2.INF: continue
		hero.place(Vector3(q[1].x, 0, q[1].y), PI); await _wait(0.4)
		for i in 7: Traces.me.step(hero.global_position + Vector3(0.10 * (1 if i % 2 else -1), 0, 0.2 + (6 - i) * 0.42), PI, 1.0, 3.0, true); await _wait(0.12)
		print("made ", Traces.me.made); aim = hero.global_position + Vector3(0, 0.1, 1.2); get_viewport().disable_3d = false; await snap(dir + "/%s.png" % q[0], 2); get_viewport().disable_3d = true
	get_tree().quit()

func _do_map(dir: String) -> void:      # the small map, the great one, all lands
	hint.visible = false; get_viewport().disable_3d = true; await _wait(0.4); story.chart.open(); await snap(dir + "/lon.png", 4); story.chart.turn(1); await snap(dir + "/tat-ca.png", 4); story.chart.close(); get_viewport().disable_3d = false; await snap(dir + "/nho.png", 2); get_tree().quit()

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
		get_viewport().disable_3d = true; hero.hp = hero.top; hero.place(q[2], PI if q[0] == "ruong" else 1.4); far = 9.5; aim = hero.global_position; var n := 0; herd.clear_all(); var k := Cast.KINDS.keys()
		for i in 5 if not q[0] in ["ruong", "vua"] else 0: var p := Vector2.from_angle(0.17 + (i - 2) * 0.42) * (1.9 + 0.8 * (i % 3)) + Vector2(q[2].x, q[2].z); if herd.way.room(p) > 0.4: _glide(herd.add(k[(i * 5 + q[0].length()) % 12], (i * 3 + 1) % 11, p))      # a handful of monsters before him
		await _wait(0.6)
		for a in q[3]:
			await get_tree().process_frame; Input.action_press(a); await get_tree().process_frame; await get_tree().process_frame; Input.action_release(a); await _wait(0.75 if a == "talk" else hero.body.mark_of(hero.move) + 0.02 - 0.1 if hero.strike >= 0 else 0.3); n += 1; get_viewport().disable_3d = false; await snap(dir + "/choi-%s-%d.png" % [q[0], n], 1); get_viewport().disable_3d = true; await _wait(0.4 if a == "talk" else 0.12); hero.hp = maxf(hero.hp, 40.0)
	print("bag ", story.bag.things.map(func(t): return t.id), " ", story.bag.goods, " hp ", hero.hp, " foes ", story.foes.map(func(f): return roundi(f.hp))); get_viewport().disable_3d = false; get_tree().quit()

func _do_sky(dir: String) -> void:   # sky DIR map.json [weathers]: the map through one day, then in its weathers (or in those named)
	hint.visible = false; clock.position.y += 0; var only := words().slice(2); var p := Vector2(plan.start[0], plan.start[1]).lerp(Vector2(plan.exit[0], plan.exit[1]), 0.36); var o := p; var n := 0
	for k in 200: if Hero.dry(o) and free_at(o, 0.2): break; o = p + Vector2(0, 0.15 * (k / 2) * (1 if k % 2 else -1))
	hero.place(Vector3(o.x, 0, o.y), 0.8); far = 19; aim = hero.global_position + Vector3(0, 0.7, 0); var h0: float = heaven.hour; var jobs := []
	if only.is_empty(): for h in [6.2, 9.0, 12.5, 16.5, 18.3, 19.2, 22.0, 5.0]: jobs.append([h, "quang"])
	for k in only if only else heaven.list: jobs.append([h0 if not "@" in k else float(k.split("@")[1]), k.split("@")[0]])
	for j in jobs:
		for a in Heaven.KINDS[j[1]].get("air", {}): heaven.need(a)
		heaven.set_now(j[0], j[1]); heaven.flash = 0.0
		for i in 50: await get_tree().process_frame
		if Heaven.KINDS[j[1]].has("bolts"): heaven.thunderbolt(Vector3(o.x + 4, 0, -10)); heaven.flash = 1.0
		await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(dir + "/sky-%02d.jpg" % n, 0.9); print("sky %02d %.1f %s" % [n, j[0], j[1]]); n += 1
	get_tree().quit()

func _do_menu(_d: String) -> void: print("into: ", plan.name, ", places for creatures ", get_tree().get_nodes_in_group("cho_quai").size(), ", people ", get_tree().get_nodes_in_group("cho_nguoi").size()); get_tree().quit()   # the menu test ends here

func _do_fps(_d: String) -> void:   # frames a second at four places; also the slowest hundredth of the frames, and what the processor needs beside the picture
	var parts: Parts = Parts.new().begin(self) if "phan" in OS.get_cmdline_user_args() else null      # phan: where on the main thread the time goes
	var quick := "nhanh" in OS.get_cmdline_user_args(); await get_tree().create_timer(2.0 if quick else 3.0).timeout   # the first seconds build the shaders; nhanh: two places, two seconds each
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	for q in [["trai", -11.6, 0.9, 0], ["cau", -5.3, 0.0, 1], ["bai-dat", 8.5, 0.6, 2], ["ho", 2.0, -5.2, 0]].slice(2 if quick else 0) + story.foes.filter(func(f): return is_instance_valid(f)).map(func(f): var o := beside(f.flat(), f.wide + 2.0); return ["trum-phu" if f is Rival else "trum", o.x, o.y, 1]):
		hero.safe = 99.0
		heaven.set_now(heaven.hour, heaven.list[q[3] % heaven.list.size()]); hero.place(Vector3(q[1], 0, q[2])); aim = hero.global_position; await get_tree().create_timer(1.0 if quick else 1.5).timeout
		var all := PackedFloat64Array(); var gpu := 0.0; var game := 0.0; var phys := 0.0; var t0 := Time.get_ticks_usec(); var t := t0
		if parts: parts.sum = {}
		while t - t0 < (2000000 if quick else 4000000): await get_tree().process_frame; var n := Time.get_ticks_usec(); all.append((n - t) / 1000.0); t = n; gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp); game += Performance.get_monitor(Performance.TIME_PROCESS) * 1000; phys += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000
		var k := all.size(); all.sort(); print("fps %-8s %-10s %6.1f  slowest hundredth %6.1f  picture %5.2f ms  game %5.2f ms  steps %5.2f ms  near him %d" % [q[0], heaven.kind, k * 1e6 / (t - t0), 1000.0 / all[int(k * 0.99)], gpu / k, game / k, phys / k, herd.all.filter(func(o): return o.body.seen.is_on_screen()).size()])
		if parts: print("    ", parts.told(k))
	get_tree().quit()

func _do_smooth(_d: String) -> void:   # run with --fixed-fps 120: whoever walks must go equally far from each picture to the next
	smooth(true); hero.driven = true; var out := []
	for on: bool in [false, true]:
		get_tree().physics_interpolation = on; hero.place(Vector3(plan.start[0], 0, plan.start[1])); var was := him(); var least := 9.0; var most := 0.0; var a := Vector2(plan.start[0], plan.start[1]).direction_to(Vector2(plan.exit[0], plan.exit[1]))
		var go := func() -> void: hero.step(a, false, 1 / 60.0)
		get_tree().physics_frame.connect(go)
		for i in 80: await get_tree().process_frame; var p := him(); var l := Vector2(p.x - was.x, p.z - was.z).length(); was = p; if i > 40: least = minf(least, l); most = maxf(most, l)
		get_tree().physics_frame.disconnect(go); out.append([least, most])
	print("SMOOTH %s: way between two pictures without gliding %.4f to %.4f m, with it %.4f to %.4f m" % ["OK" if out[1][0] > 0.7 * out[1][1] and out[1][1] > 0.01 else "BAD", out[0][0], out[0][1], out[1][0], out[1][1]]); get_tree().quit()

func _do_day(_d: String) -> void:   # one whole day and all weathers of the map pass while the game runs; light must never jump
	var seen := {}; var n := [0, 0]; var worst := 0.0; var at_h := 0.0; heaven.night_came.connect(func(): n[0] += 1); heaven.day_came.connect(func(): n[1] += 1); heaven.weather_changed.connect(func(k): seen[k] = 1); seen[heaven.kind] = 1; await get_tree().create_timer(0.5).timeout
	heaven.set_process(false); var step := 1.0 / 30.0; var old := -1.0; var dark := 9.0; var t := 0.0; heaven.left = 20.0
	while t < 720.0:   # twelve minutes of play, reckoned in steps of a thirtieth of a second
		heaven._process(step); t += step; var lum: float = sun.light_energy * sun.light_color.get_luminance() * 0.55 + (env.ambient_light_energy - heaven.flash * 0.5) * env.ambient_light_color.get_luminance()
		if old >= 0 and absf(lum - old) > worst: worst = absf(lum - old); at_h = heaven.hour
		old = lum; dark = minf(dark, lum); if int(t * 30) % 900 == 0: await get_tree().process_frame
	print("DAY %s: nights %d, mornings %d, weathers %s, darkest %.2f, greatest jump of light in one step %.4f at %.2f h" % ["OK" if n[0] == 1 and n[1] == 1 and seen.size() >= heaven.list.reduce(func(a, k): a[k] = 1; return a, {}).size() and worst < 0.03 else "BAD", n[0], n[1], ",".join(seen.keys()), dark, worst, at_h]); get_tree().quit()

func _do_why(_d: String) -> void:   # what costs the time: the picture is measured with one thing after the other switched off
	await get_tree().create_timer(3.0).timeout; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; heaven.set_process(false)
	var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true); hero.place(Vector3(-11.6, 0, 0.9)); aim = hero.global_position
	var lights := lamps.map(func(l): return l[0]).filter(func(l): return l.shadow_enabled); var drops := find_children("*", "GPUParticles3D", true, false); var trees := layer[4].find_children("*", "GeometryInstance3D", true, false); var fogs := layer[6].find_children("*", "FogVolume", true, false)
	var bodies := herd.all.map(func(o): return o.body); var skins := []; for o in bodies: skins.append(o.skin); if o.kit: skins.append(o.kit)
	var off := {"nothing": func(_v): pass, "creatures": func(v): herd.visible = v, "their shadows": func(v): for q in skins: q.cast_shadow = int(v), "their moves": func(v): for o in bodies: o.process_mode = Node.PROCESS_MODE_INHERIT if v else Node.PROCESS_MODE_DISABLED, "the herd": func(v): herd.live = v, "sun shadow": func(v): sun.shadow_enabled = v, "lamp shadows": func(v): for l in lights: l.shadow_enabled = v, "lamps": func(v): for l in lamps: l[0].visible = v, "ssao": func(v): env.ssao_enabled = v, "volumetric": func(v): env.volumetric_fog_enabled = v, "fog volumes": func(v): for q in fogs: q.visible = v, "glow": func(v): env.glow_enabled = v, "particles": func(v): for q in drops: q.visible = v,
		"msaa": func(v): get_viewport().msaa_3d = Viewport.MSAA_4X if v else Viewport.MSAA_DISABLED, "msaa 4 (2)": func(v): get_viewport().msaa_3d = Viewport.MSAA_4X if v else Viewport.MSAA_2X, "land": func(v): layer[0].visible = v, "low plants": func(v): layer[1].visible = v, "water": func(v): layer[2].visible = v, "things": func(v): for q in trees: q.visible = v}
	var soft := func(q: int) -> void: RenderingServer.directional_soft_shadow_filter_set_quality(q)
	off.merge({"filter 3 (2)": func(v): soft.call(3 if v else 2), "filter 3 (1)": func(v): soft.call(3 if v else 1), "leaves' shadows": func(v): for q in layer[1].find_children("*", "GeometryInstance3D", true, false): if q.has_meta("casts") or q.cast_shadow: q.set_meta("casts", 1); q.cast_shadow = int(v), "fine meshes (lod 3)": func(v): get_viewport().mesh_lod_threshold = 1.0 if v else 3.0})
	var chosen := ",".join(words().slice(1)).split(",", false)   # why map.json "msaa,sun shadow": only these
	var heap := "heap" in chosen; if heap: hero.place(Vector3(2.0, 0, -5.2)); aim = hero.global_position   # why map.json "heap,...": at the pond, and what is switched off stays off
	for k in chosen if heap else off.keys():
		if k == "heap" or not chosen.is_empty() and not k in chosen: continue
		off[k].call(false); await get_tree().create_timer(0.5).timeout; var sum := 0.0; var cpu := 0.0; var n := 0; var t := Time.get_ticks_msec(); while Time.get_ticks_msec() - t < 900: await get_tree().process_frame; sum += RenderingServer.viewport_get_measured_render_time_gpu(vp); cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp); n += 1
		print("why without %-13s gpu %5.2f ms  cpu %5.2f ms  frame %5.2f ms  triangles %d  calls %d" % [k, sum / n, cpu / n, 900.0 / n, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
		if not heap: off[k].call(true)
	get_tree().quit()

func _do_bay(_d: String) -> void:      # bay map.json quai=100: what a step of the herd costs, part by part, when all are after him
	for b in herd.all: b.mood = "hunt"; b.wait = 99.0
	for i in 240: hero.hp = hero.top; await get_tree().physics_frame
	var near := {}; for b in herd.all: near.get_or_add(Vector2i(floori(b.at.x / 2.2), floori(b.at.y / 2.2)), []).append(b)
	var p := herd.here(); var part := func(name_: String, f: Callable) -> void:
		var u := Time.get_ticks_usec(); for i in 20: for b in herd.all: f.call(b)
		print("%-8s %6.1f us each, %6.2f ms for %d" % [name_, (Time.get_ticks_usec() - u) / 20.0 / herd.all.size(), (Time.get_ticks_usec() - u) / 20000.0, herd.all.size()])
	print("after him: ", herd.all.filter(func(b): return b.mood == "hunt").size(), "  crowded: ", herd.all.filter(func(b): return b.crowd).size()); part.call("nothing", func(_b): pass); part.call("apart", func(b): herd._apart(b, near, p)); part.call("move", func(b): herd._move(b, 0.0001, p)); part.call("clear", func(b): herd._clear(b, b.at)); part.call("stands", func(b): herd._stands(b, b.at, 0.03)); part.call("turn_to", func(b): b.body.turn_to(b.facing, 0.0001)); part.call("place", func(b): b.global_position = b.global_position + Vector3(0.0001, 0, 0)); part.call("body", func(b): b._process(0.0001)); part.call("stir", func(b): for c in b.get_children(): if c is Stir: c._process(0.017)); part.call("think", func(b): if is_instance_valid(b): herd._think(b, p, 0.0001))
	var u := Time.get_ticks_usec(); for i in 60: herd._physics_process(1 / 60.0)
	print("a whole step %.2f ms" % ((Time.get_ticks_usec() - u) / 60000.0)); get_tree().quit()

func _do_loan(_d: String) -> void: var b := Brawl.new(); await b.run(self); b.foes.clear()

func _do_quai(_d: String) -> void:   # quai map.json quai=100, with --headless --fixed-fps 60: creatures stroll, hunt, strike and fall while the hero crosses the map; everything is checked by feeling for it, not by what the herd believes
	var dt := 1 / 60.0; var space := get_world_3d().direct_space_state; var probe := PhysicsShapeQueryParameters3D.new(); var cy := CylinderShape3D.new(); cy.height = 1.2; probe.shape = cy; probe.collision_mask = 1; var bad := {}; var done := {"frames": 0, "looks": 0, "spent": 0}; var laps := {}; var pair := {}; var still := {}; var slow := {}; var worst := {}; var asked := many; var way := herd.way   # done: a dictionary, for a number would be copied anew into every call of the small functions below
	var say := func(what: String, where: String) -> void: bad[what] = bad.get(what, 0) + 1; if bad[what] <= 2: print("FAIL ", what, " ", where)
	var look := func() -> void:   # one look at everybody
		var h := herd.here()
		for i in herd.all.size():
			var b: Beast = herd.all[i]; var p := b.global_position; var nm := "%s at %.2f %.2f" % [b.name, p.x, p.z]
			if not p.is_finite(): say.call("nowhere", nm); continue
			var touch := false
			for s: float in ([1.0, -1.0] if b.long > 0 else [0.0]): cy.radius = b.r * 0.86; probe.transform = Transform3D(Basis.IDENTITY, p + Vector3(sin(b.facing) * b.long * s, 1.0, cos(b.facing) * b.long * s)); touch = touch or space.intersect_shape(probe, 1).size() > 0
			slow[b] = slow.get(b, 0) + 1 if touch else 0
			if slow[b] == 6: say.call("inside a thing", nm)
			if not b.fly and not Land.open(p.x, p.z): say.call("in deep water or on rock", nm)
			if not Land.EDGE.grow(0.1).has_point(Vector2(p.x, p.z)): say.call("outside the map", nm)
			var over := p.y - herd._floor(b, b.at); if b.fly: for a in 8: var e := b.at + Vector2.RIGHT.rotated(a * PI / 4) * 1.2; over = minf(over, maxf(p.y - herd._floor(b, e), 0.0)) if over > 0.35 else over   # whoever flies may be as high as the bank beside it
			if over < -0.35 or over > 0.6 + (float(b.leapt[4]) + 0.1 if b.leapt else 0.0): say.call("not on the ground", nm + " by %.2f" % over)
			for j in range(i + 1, herd.all.size()):
				var o: Beast = herd.all[j]; if absf(o.at.x - b.at.x) > 3.2 or absf(o.at.y - b.at.y) > 3.2: continue
				var k := [b, o]; var q := Herd.between(b, o); var l := q.length(); var full := b.r + o.r; var M: Dictionary = pair.get(k, {}); if M.is_empty(): pair[k] = M
				if l > full or [b, o].any(func(u): return u.leapt and (float(u.leapt[4]) > 0.5 or float(u.leapt[3]) < 0.05)): M.erase("from"); M.low = 9.0; M.deep = 0   # one of them leaps over the other, or steps through the shadow
				elif not M.has("from"): M["from"] = o.at.direction_to(b.at); M.low = l / full
				if l <= full and not M.has("from"): continue
				M.low = minf(M.get("low", 9.0), l / full); if M.low < 0.6 and M.has("from") and o.at.direction_to(b.at).dot(M["from"]) < -0.6: M["from"] = -M["from"]; say.call("one goes through another", nm + " and " + o.name)
				M.deep = M.get("deep", 0) + 1 if l < full * 0.65 else 0; if M.deep == 8: say.call("one inside another", nm + " and " + o.name)   # for two thirds of a second on end
				M.held = M.get("held", 0) + 1 if l < full * 1.02 and b.stuck > 0.5 and o.stuck > 0.5 and b.at.distance_to(h) > 3.5 else 0; if M.held == 48: say.call("two hold each other fast", nm + " and " + o.name)   # four seconds, and not because they crowd round him
			still[b] = still.get(b, 0) + 1 if b.stuck > 0.3 and b.want.length() > 0.5 and b.at.distance_to(b.get_meta("was", Vector2.INF)) < 0.02 and b.at.distance_to(h) > 3.5 else 0; b.set_meta("was", b.at); if still[b] == 60: say.call("caught on the map", nm + " wants to go %.1f %.1f" % [b.want.x, b.want.y])   # five seconds on one spot though it wants to go
			var H: Dictionary = pair.get([b, hero], {}); if H.is_empty(): pair[[b, hero]] = H
			var hl := Herd.spine(b, h).distance_to(h); var hf := b.r + 0.27
			if hl > hf or hero.dash > 0 or (b.leapt and (float(b.leapt[4]) > 0.5 or float(b.leapt[3]) < 0.05)): H.erase("from"); H.low = 9.0
			elif not H.has("from"): H["from"] = b.at.direction_to(h); H.low = hl / hf
			H.low = minf(H.get("low", 9.0), hl / hf); if H.has("from") and H.low < 0.6 and b.at.direction_to(h).dot(H["from"]) < -0.5: H["from"] = -H["from"]; say.call("the hero goes through a creature", nm)
			var kh := [b, hero]; var near_h := Herd.spine(b, h).distance_to(h); laps[kh] = laps.get(kh, 0) + 1 if near_h < b.r + 0.08 else 0; if laps[kh] == 8: say.call("inside the hero", nm)
			for f in folk:
				var kf := [b, f]; laps[kf] = laps.get(kf, 0) + 1 if Herd.spine(b, Vector2(f.position.x, f.position.z)).distance_to(Vector2(f.position.x, f.position.z)) < b.r + 0.2 else 0; if laps[kf] == 3: say.call("inside a villager", nm + " and " + f.who)   # a quarter of a second on end
		cy.radius = 0.22; probe.transform = Transform3D(Basis.IDENTITY, hero.global_position + Vector3(0, 1, 0)); if space.intersect_shape(probe, 1): say.call("hero inside a thing", str(hero.global_position))
		if not Hero.dry(h): say.call("hero in deep water", str(h))
	var step := func(d: Vector2) -> void:
		hero.step(d, true, dt); var t := Time.get_ticks_usec(); await get_tree().physics_frame; done.spent += Time.get_ticks_usec() - t; done.frames += 1; if done.frames % 5 == 0: done.looks += 1; look.call()
	hero.driven = true; for i in 3: await get_tree().physics_frame
	if herd.made < asked: say.call("creatures without room", "%d of %d" % [asked - herd.made, asked])
	var kinds := {}; for b in herd.all: kinds["%s-%02d" % [b.kind, b.clan]] = 1
	var from := {}; for b in herd.all: from[b] = b.at
	for i in 600: await step.call(Vector2.ZERO)   # ten quiet seconds: they stroll
	var strolled := 0; for b in from: strolled += int(is_instance_valid(b) and b.at.distance_to(from[b]) > 0.5)
	if asked and strolled < herd.made / 4: say.call("they do not stroll", "%d of %d" % [strolled, herd.made])
	var goal := Vector2(plan.exit[0], plan.exit[1]); var far := way.spread(goal, 0.34); var n := 0; var held := 0; var dashes := 0; var most := 0
	while herd.here().distance_to(goal) > 0.8 and n < 3600:   # he runs through all of them to the exit, and only dashes when they hold him
		var q := way.lead(herd.here(), far, 0.34); var was := herd.here(); if q == was: q = goal
		await step.call((q - herd.here()).normalized()); n += 1; held = held + 1 if herd.here().distance_to(was) < 0.012 else maxi(0, held - 2); most = maxi(most, herd.all.filter(func(b): return b.mood == "hunt").size())
		if held > 20: hero.facing = atan2(q.x - was.x, q.y - was.y); hero.leap(); dashes += 1; held = 0
	if n >= 3600: say.call("hero does not get to the exit", "%s near %s" % [herd.here(), folk.map(func(f): return [f.who, snappedf(f.distance(), 0.1)]).filter(func(q): return q[1] < 1.5) + herd.all.filter(func(b): return b.at.distance_to(herd.here()) < b.wide + 0.8).map(func(b): return b.name)])
	var took := n * dt
	for i in 480: await step.call(Vector2.ZERO)   # eight seconds in the middle of them
	var stuck := herd.all.filter(func(b): return b.mood == "hunt" and b.stuck > 2.5).size(); var hurt := herd.blows
	if asked and hurt == 0: say.call("nobody strikes him", "")
	for i in 1500:   # he fights: goes to the nearest and strikes
		var near: Beast = null; for b in herd.all: if near == null or b.at.distance_to(herd.here()) < near.at.distance_to(herd.here()): near = b
		if near == null: break
		var d := near.at - herd.here(); var in_reach := d.length() < near.wide + 1.2; if in_reach: hero.facing = atan2(d.x, d.y)
		if in_reach and i % 240 > 200: hero.bell()
		elif in_reach: hero.hit()
		var go := d.normalized() if way.straight(herd.here(), near.at, 0.3) else Vector2.ZERO; await step.call(Vector2.ZERO if in_reach else go)
	var fell := herd.fallen; if asked and fell == 0: say.call("nobody falls", "%d hits" % herd.hits)
	for b in herd.all.duplicate(): b.hurt(99, herd.here())
	for i in 330: await step.call(Vector2.ZERO)
	var left := herd.get_child_count(); if left or not herd.all.is_empty() or get_tree().get_nodes_in_group("quai").size(): say.call("fallen ones stay", str(left))
	if done.looks < 400: say.call("nobody was looked at", str(done))
	print("KINDS ", ",".join(kinds.keys())); print("QUAI %s: %d of %d set out, %d kinds, %d strolled, crossing %.1f s with %d dashes, at most %d hunted him, %d stuck, %d blows on him, he felled %d with %d hits, step %.1f ms, people %d, everybody looked at %d times%s" % ["OK" if bad.is_empty() else "BAD", herd.made, asked, kinds.size(), strolled, took, dashes, most, stuck, hurt, fell, herd.hits, done.spent / 1000.0 / maxi(done.frames, 1), folk.size(), done.looks, "" if bad.is_empty() else " | " + str(bad)]); get_tree().quit()

## A middling player clears the map: choi map.json [con=N] [lot=K] [do=day: with all the gear of that chapter]: goes to the nearest creature, strikes, steps aside from every other skill, drinks when he is low. As strong as one is by that chapter (Adventure._ready_for), with three flasks. The king and the side boss are away: they have their own trials.
func _do_choi(_d: String) -> void:
	var dt := 1 / 60.0; var n := -1; var lot := 1
	for a in OS.get_cmdline_user_args():
		if a.begins_with("con="): n = int(a.substr(4))
		if a.begins_with("lot="): lot = int(a.substr(4))
		if a.begins_with("chuong="): plan["land"] = int(a.substr(7))      # as if the map lay in that chapter, or were that stage of it
		if a.begins_with("man="): plan["stage"] = int(a.substr(4))
	var land := int(plan.get("land", plan.get("chapter", 3)))
	seed(lot); var rng := RandomNumberGenerator.new(); rng.seed = lot; story.hud.king = null; creatures(n, true); for f in story.foes: herd.big.erase(f); f.queue_free()
	story.foes.clear(); (story.full_gear if "do=day" in OS.get_cmdline_user_args() else story._ready_for).call(land); hero.bag.goods["vp-thuoc_mau"] = 3; hero.wear(); hero.hp = hero.top; hero.set_physics_process(false); hero.place(Vector3(plan.start[0], 0, plan.start[1])); await get_tree().physics_frame
	var made := herd.made; var elites := herd.all.filter(func(b): return b.elite).map(func(b): return [b.kind, snappedf(b.at.x, 0.1), snappedf(b.at.y, 0.1), snappedf(off(b.at), 0.1)]); var t := 0; var lost := 0.0; var was := hero.hp; var drunk := 0; var most := 0; var met := {}; var goal: Beast = null; var far: PackedInt32Array; var asked := 0; var first := -1.0; var before := Vector2.INF; var held := 0; var turns := 0; var aside := 0; var left_ := {}; var same := 0; var way_ := Vector2.ZERO
	while not hero.down and herd.all.size() and t < 60 * 240:
		var p := herd.here(); var hunt := herd.all.filter(func(b): return b.mood == "hunt" and b.at.distance_to(p) < 9.0); most = maxi(most, hunt.size()); if hunt and first < 0: first = t * dt
		var foe: Beast = null
		for b in left_.keys(): if not is_instance_valid(b) or left_[b] < t: left_.erase(b)
		for b in (hunt if hunt else herd.all):
			if left_.get(b, 0) > t and b.mood != "hunt" and herd.all.size() > left_.size(): continue      # over the water, out of his reach: later
			if foe == null or Herd.spine(b, p).distance_to(p) - (1.5 if b == goal else 0.0) < Herd.spine(foe, p).distance_to(p) - (1.5 if foe == goal else 0.0): foe = b
		for b in hunt:   # a skill is on its way: every other time he sees it early enough
			if b.gathers() and not met.has(b.spell) and b.at.distance_to(p) < b.reaches() + 0.6: met[b.spell] = rng.randf() < 0.5
			if b.gathers() and met.get(b.spell, false) and b.spell.age > 0.35 and hero.wait.dash <= 0:
				met[b.spell] = false; var side: Vector2 = (p - b.at).orthogonal().normalized() * (1.0 if rng.randf() < 0.5 else -1.0)
				if not Hero.dry(p + side * 2.0) or way_blocked(p, p + side * 2.0): side = -side
				hero.facing = atan2(side.x, side.y); hero.leap()
		if hero.hp < hero.top * 0.4 and hero.bag.count("vp-thuoc_mau") > 0 and hero.wait.drink <= 0 and hero.strike < 0: hero.drink(); drunk += 1
		var dir := Vector2.ZERO; var q := Herd.spine(foe, p); var d := q.distance_to(p); var sees := herd.way.straight(p, foe.at, 0.3); var reach_: float = foe.r + Hero.stands(hero.kind)
		if sees and d < reach_ or same > 1 and d < reach_ + 0.9:      # or it sits in a nook too narrow for him: in with the blade
			hero.facing = lerp_angle(hero.facing, atan2(q.x - p.x, q.y - p.y), 0.3)
			if hunt.filter(func(b): return b.at.distance_to(p) < 3.0).size() >= 3 and hero.wait.bell <= 0: hero.bell()
			elif t % 9 == 0: hero.hit()
		elif sees: dir = (q - p).normalized()
		else:
			if goal != foe or asked <= 0 and far.size(): far = herd.way.spread(foe.at, 0.34); asked = 60
			asked -= 1; goal = foe; var l := herd.way.lead(p, far, 0.34); dir = (l - p).normalized() if l != p else roads.out(p) if t % 80 < 40 else (foe.at - p).normalized()      # no way from this nook: out of it, or on by feel
		if dir != Vector2.ZERO and p.distance_to(before) < 0.012: held += 1
		else: held = maxi(0, held - 2)
		before = p
		if held > 25:   # somebody stands in his way: round him, now to one side, now to the other
			held = 0; turns += 1; aside = 24; same += 1
			if same > 4: same = 0; left_[foe] = t + 1200
			way_ = dir.rotated(1.3 if turns % 2 else -1.3); if turns % 3 == 0: hero.facing = atan2(dir.x, dir.y); hero.leap()
		if aside > 0: aside -= 1; dir = way_
		if "ke" in words() and t % 300 == 0: print("KE ", t / 60, " cai ", p.snapped(Vector2(0.1, 0.1)), " nham ", foe.name, " ", foe.mood, " ", foe.at.snapped(Vector2(0.1, 0.1)), " cach ", snappedf(d, 0.1), " tam ", snappedf(reach_, 0.1), " thay ", sees, " huong ", dir.snapped(Vector2(0.1, 0.1)), " strike ", hero.strike, " move ", hero.move, " cho ", snappedf(herd.way.room(p), 0.01), " mau ", snappedf(foe.life, 1))      # choi MAP ke: tells every five seconds what he is about
		hero.step(dir, true, dt); await get_tree().physics_frame; t += 1; if hero.hp < was: lost += was - hero.hp
		was = hero.hp
	var end := "THUA" if hero.down else "THANG" if herd.all.is_empty() else "HETGIO"
	print("CHOI ", JSON.stringify({"kq": end, "con": made, "ha": herd.fallen, "giay": snappedf(t * dt, 1), "mat": snappedf(lost / hero.top, 0.01), "binh": drunk, "dong": most, "gap": snappedf(first, 0.1), "tinh_anh": elites, "cap": hero.bag.level, "con_lai": herd.all.slice(0, 3).map(func(b): return [String(b.name), b.mood, snappedf(b.at.x, 0.1), snappedf(b.at.y, 0.1)]), "cai": [snappedf(herd.here().x, 0.1), snappedf(herd.here().y, 0.1)], "vk": hero.bag.weapon(), "vang": hero.link, "mau": roundi(hero.top), "cong": roundi(hero.give.cong), "thu": roundi(hero.give.thu)})); get_tree().quit()

func way_blocked(a: Vector2, b: Vector2) -> bool: return not herd.way.straight(a, b, 0.3)

func _do_test(_d: String) -> void:
	hero.driven = true; hero.collision_mask = 1; await get_tree().physics_frame; await get_tree().physics_frame; var bad := 0; var dt := 1 / 60.0; var space := get_world_3d().direct_space_state; var probe := PhysicsShapeQueryParameters3D.new(); var cy := CylinderShape3D.new(); cy.radius = 0.22; cy.height = 1.2; probe.shape = cy; probe.collision_mask = 1; probe.exclude = [hero.get_rid()]
	var wrong := func() -> String:
		var p := hero.global_position; probe.transform = Transform3D(Basis.IDENTITY, p + Vector3(0, 1.0, 0))
		var hit := space.intersect_shape(probe, 1)
		if hit: var c := solids.shape_owner_get_owner(solids.shape_find_owner(hit[0].shape)) as CollisionShape3D; return "inside a thing at %s: the one at %s, %s" % [p, c.position, c.shape.size if c.shape is BoxShape3D else c.shape.radius]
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
	var n := 0; var seen := {}; rng.seed = 5; for a in OS.get_cmdline_user_args(): if a.begins_with("seed="): rng.seed = int(a.substr(5))   # other wanderings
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
	if solids.get_child_count() < (8 if plan.has("hidden") else 25 if castle.is_empty() else 20):   # the court of the castle is meant to be empty
		print("FAIL too few things"); bad += 1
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
	for q in story.foes.map(func(f): return [f.name, f.home.x, f.home.y, 0.45]) + story.laid.map(func(q): return [q[0], q[1], q[2], 1.1 if q[0].contains("ruong") else 0.5]):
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
		var K: Array = known(q[0]); var s: Vector2 = K[1]; var c := Vector2(q[1], q[2]); var rad := s.x if s.y == 0 else s.length() / 2; var turn := deg_to_rad(q[3]) if q.size() > 3 and q[3] != null else 0.0; kinds[q[0]] = kinds.get(q[0], 0) + 1; var nm: String = "%s at %s" % [q[0], P.call(q[1], q[2])]; feet.append([c, s, turn, nm, rad])
		if K[4] == 1:
			if Land.depth(c.x, c.y) < 0.3 and q[0] != "dock": add.call(4, nm + " must stand in deep water, but here is land")
			continue
		if not Land.EDGE.grow(0.3).has_point(c): add.call(4, nm + " is outside the walkable part x -19..19, z %d..%d" % [Land.EDGE.position.y, Land.EDGE.end.y])
		for k in 5:
			var o := Vector2.ZERO if k == 0 else Vector2(s.x / 2 if s.y else s.x, 0 if s.y == 0 else s.y / 2 * (1 if k < 3 else -1)).rotated(k * PI / 2 if s.y == 0 else (PI if k % 2 else 0.0)).rotated(-turn)
			if Land.depth(c.x + o.x, c.y + o.y) > 0.0 or Land.deck(c.x + o.x, c.y + o.y) > -9: add.call(4, nm + " stands in water or on a bridge; move it to dry land"); break
			if Land.h(c.x + o.x, c.y + o.y) > 0.6 and q[0] != "mine_gate": add.call(4, nm + " stands on a rock face; move it to level ground"); break
	feet = feet.filter(func(q): return q[1] != Vector2.ZERO)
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
				if absf(p.x) > Land.EDGE.end.x: continue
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
	if to.distance_to(Vector2(plan.start[0], plan.start[1])) < 18: add.call(6, "the start and the exit are too near each other")
	for q in plan.get("spawns", []):
		var c := Vector2i((Vector2(q[0], q[1]) / S).round()); var there := false
		for a in range(-1, 2): for b in range(-1, 2): if seen.has(c + Vector2i(a, b)) and open.call(c + Vector2i(a, b)): there = true
		if not there: add.call(3, "nobody can walk to the place %s kept free for a creature" % P.call(q[0], q[1]))
	for k in plan.get("needs", {}): if kinds.get(k, 0) < plan.needs[k]: add.call(5, "the brief asks for %d %s, the plan has %d" % [plan.needs[k], k, kinds.get(k, 0)])
	var least: int = plan.get("least", 28)
	if th.size() < least: add.call(6, "only %d things; the map looks empty, set out at least %d" % [th.size(), least])
	for z in 4:
		var n := 0; var x0 := -19.2 + z * 9.6
		for q in th: n += int(q[1] >= x0 and q[1] < x0 + 9.7)
		if n < (4 if least >= 28 else 2): add.call(4, "the part x %d..%d is nearly empty (%d things)" % [x0, x0 + 9.6, n])
	var lost := 0
	for q in f: lost += q[0]
	print("GRADE ", JSON.stringify({"score": maxi(0, 100 - lost), "walkable": hard == 0, "things": th.size(), "kinds": kinds.size(), "faults": f.map(func(q): return q[1])})); get_tree().quit()
