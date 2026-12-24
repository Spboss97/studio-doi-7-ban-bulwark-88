class_name Prefs
extends RefCounted
## What the player has set of the picture and of the hand: Prefs.put(world) lays it on the lights, the plants and the screen. setting.gd shows it and keeps it in its file; which key does what stands with Keys.
## Tests and pictures (words after "--") always see the game as it was made: nothing is read for them and nothing kept.

## name -> [what stands in the row, its choices (or [least, most, step] of a bar in %), as the game was made]
const LOOK := {"scale": ["Render Scale", [50, 150, 5], 100], "up": ["Upscaling", ["Smooth", "FSR 1.0"], 0], "aa": ["Anti-Aliasing", ["Off", "FXAA", "MSAA 2x", "MSAA 4x", "MSAA 8x"], 3], "filter": ["Texture Filter", ["Off", "2x", "4x", "8x", "16x"], 2],
	"sun": ["Sunlight Shadows", ["Off", "Low", "Medium", "High", "Ultra"], 3], "lamps": ["Lamp Shadows", ["Off", "On"], 1], "ao": ["Ambient Occlusion", ["Off", "Low", "Medium", "High"], 2], "fog": ["Volumetric Fog", ["Off", "Low", "High"], 2], "bloom": ["Bloom", ["Off", "On"], 1],
	"grass": ["Grass and Flowers", ["Off", "Low", "Medium", "High"], 3], "trees": ["Tree Detail", ["Low", "Medium", "High"], 1], "bits": ["Weather and Smoke", ["Off", "Low", "Medium", "High"], 3], "tracks": ["Footprints, Ripples", ["Off", "On"], 1], "bright": ["Brightness", [70, 140, 5], 100]}
const HAND := {"run": ["Run", ["Hold", "Toggle", "Always"], 0], "sneak": ["Sneak", ["Toggle", "Hold"], 0], "left": ["Left Mouse Button", ["Nothing", "Strike", "Bell", "Dash"], 1], "right": ["Right Mouse Button", ["Nothing", "Strike", "Bell", "Dash"], 0], "zoom": ["Zoom Speed", [50, 200, 10], 100], "turned": ["Mouse Wheel", ["Normal", "Reversed"], 0]}
const GRADED := ["scale", "aa", "filter", "sun", "lamps", "ao", "fog", "bloom", "grass", "trees", "bits", "tracks"]      # what a grade of quality sets; High is the game as it was made
const GRADES := {"Low": [70, 1, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0], "Medium": [85, 2, 2, 2, 0, 1, 1, 1, 2, 1, 2, 1], "High": [100, 3, 2, 3, 1, 2, 2, 1, 3, 1, 3, 1], "Ultra": [100, 4, 4, 4, 1, 3, 2, 1, 3, 2, 3, 1]}

static var now := plain(); static var ran := false

static func plain() -> Dictionary:
	var d := {}; for t in [LOOK, HAND]: for k in t: d[k] = t[k][2]
	return d
static func own() -> bool: return OS.get_cmdline_user_args().is_empty() and OS.get_environment("CHUP") == ""      # a player sits before it
static func fits(k: String, x: Variant) -> bool:
	var q: Array = (LOOK if LOOK.has(k) else HAND)[k][1]; return x is int and (x >= q[0] and x <= q[1] if q[0] is int else x >= 0 and x < q.size())
static func read(c: ConfigFile) -> void:      # a spoilt file, or one from another day: what does not fit stays plain
	for k in now: var x: Variant = c.get_value("chinh", k, now[k]); if fits(k, x): now[k] = x
	var l := Keys.plain(); var used := {}
	for a in l:
		var x: Variant = c.get_value("phim", a, l[a]); if not (x is Array and x.size() == 2 and x[0] is int and x[1] is int and x[0] != 0): return
		for k in x: if k in Keys.FIXED or k != 0 and used.has(k): return      # one key for two: all keys stay plain
		used[x[0]] = 1; used[x[1]] = 1; l[a] = x
	Keys.now = l
static func write(c: ConfigFile) -> void:
	for k in now: c.set_value("chinh", k, now[k])
	for a in Keys.now: c.set_value("phim", a, Keys.now[a])

static func grade() -> String:      # "": the player's own mixture
	for g in GRADES: if range(GRADED.size()).all(func(i): return now[GRADED[i]] == GRADES[g][i]): return g
	return ""
static func take(g: String) -> void: for i in GRADED.size(): now[GRADED[i]] = GRADES[g][i]

# ---------------------------------------------------------------- how it reaches the game
static func put(w: Node3D) -> void:      # w: the land (world.gd)
	var v := w.get_tree().root; var S := RenderingServer
	v.scaling_3d_scale = now.scale / 100.0; v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if now.up == 1 and now.scale < 100 else Viewport.SCALING_3D_MODE_BILINEAR
	v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_8X][now.aa]; v.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if now.aa == 1 else Viewport.SCREEN_SPACE_AA_DISABLED; v.anisotropic_filtering_level = now.filter
	S.directional_shadow_atlas_set_size([1024, 1024, 2048, 4096, 8192][now.sun], true); S.directional_soft_shadow_filter_set_quality([S.SHADOW_QUALITY_HARD, S.SHADOW_QUALITY_SOFT_VERY_LOW, S.SHADOW_QUALITY_SOFT_LOW, S.SHADOW_QUALITY_SOFT_MEDIUM, S.SHADOW_QUALITY_SOFT_HIGH][now.sun])
	S.environment_set_ssao_quality([S.ENV_SSAO_QUALITY_VERY_LOW, S.ENV_SSAO_QUALITY_VERY_LOW, S.ENV_SSAO_QUALITY_MEDIUM, S.ENV_SSAO_QUALITY_HIGH][now.ao], now.ao < 3, 0.5, 2, 50, 300); S.environment_set_volumetric_fog_volume_size(40 if now.fog == 1 else 64, 32 if now.fog == 1 else 64)
	var e: Environment = w.env; w.sun.shadow_enabled = now.sun > 0; e.ssao_enabled = now.ao > 0; e.glow_enabled = now.bloom == 1; e.volumetric_fog_enabled = now.fog > 0; e.adjustment_brightness = now.bright / 100.0
	for l in w.lamps:
		if not l[0].has_meta("casts"): l[0].set_meta("casts", l[0].shadow_enabled)
		l[0].shadow_enabled = l[0].get_meta("casts") and now.lamps == 1
	var part: float = [0.0, 0.35, 0.65, 1.0][now.grass]; w.ground_mat.set_shader_parameter("grass_on", 1.0 if part > 0 else 0.0)
	for n in w.layer[1].find_children("*", "MultiMeshInstance3D", true, false): n.visible = part > 0; n.multimesh.visible_instance_count = -1 if part == 1.0 else ceili(n.multimesh.instance_count * part)
	for t in w.leafy: if is_instance_valid(t[0]): t[0].set("visibility_range_begin" if t[1] else "visibility_range_end", [9.0, w.LIGHT_AT, 30.0][now.trees])
	for g in w.layer[6].find_children("*", "GPUParticles3D", true, false): if not w.heaven.has_own(g): g.amount_ratio = bits()
	w.heaven.apply()
static func bits() -> float: return [0.0, 0.35, 0.65, 1.0][now.bits]      # the share of what falls and flies that is drawn

static func runs() -> bool:      # asked once in every step of the game
	if now.run == 1:
		if Input.is_action_just_pressed("run"): ran = not ran
		return ran
	return Input.is_action_pressed("run") != (now.run == 2)
