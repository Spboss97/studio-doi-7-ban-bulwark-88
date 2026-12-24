class_name Sound
extends Node
## Everything that is heard. Whoever does something says so in one line: Sound.at("no-lua", place), Sound.flat("nut"); the music and what the land sounds like are chosen here, from what goes on.
## The files are am/NAME.ogg, or am/NAME-1.ogg, -2, -3 when there are several takes; all their names are in tuyen/am-thanh.py. What has no file is not heard, and nothing else changes.
## One node lives beside the scenes for as long as the game runs, so the music goes on from the menu into a map. Run with --headless there is none at all, unless a test asks for it (sound_trial.gd).

const DIR := "res://am/"; const FILE := "user://am-thanh.cfg"
const BUSES := {"Nhac": "Nhạc", "Tieng": "Tiếng", "Canh": "Cảnh", "Loi": "Lời"}      # what the player can turn up and down
const SPACE := 24; const FLAT := 8; const LOOPS := 5      # how many voices there are: in space, at the ear, sounds of the land
const APART := 0.06      # the same sound does not begin twice within this time
const FAR := 26.0
## the beginning of a name -> how loud (dB), how much it matters: when all voices are taken, the one that matters least gives way
const KINDS := {"loi/": [0, 3], "gom": [-9, 1], "no": [-4, 2], "vung": [-9, 1], "trung": [-5, 2], "keu": [-8, 1], "dau": [-8, 1], "chet": [-5, 2], "gam": [1, 4], "doi": [2, 4], "chan": [-15, 0], "cai": [-5, 3], "nhat": [-9, 1], "nut": [-10, 1], "noi": [-10, 1], "sam": [-3, 2], "ky": [-2, 4], "cap": [-3, 3], "bi": [-3, 3], "bao": [-4, 3]}
const OTHERS := [-6, 2]
## what a body sounds like when a blade meets it, by its kind and by its throne; the ten rivals after them
const HIDE := {"soi": "thit", "linh_khien": "giap", "cung_gai": "xuong", "hon_lanh": "linh", "tu_si_suong": "thit", "qua_sat": "giap", "linh_xuong": "xuong", "coc_dam": "thit", "doi_do": "thit", "ky_si": "giap", "dom_lua": "linh", "nhen_dem": "thit"}
const THRONES := ["thit", "xuong", "da", "giap", "thit", "da", "giap", "giap", "giap", "giap", "giap"]; const RIVALS := ["xuong", "xuong", "da", "thit", "thit", "xuong", "giap", "thit", "giap", "giap"]
const LENT := [8, 1, 3, 9, 5, 2, 7, 9, 4, 10]      # the rivals have no voices of their own yet: whose roar each of them borrows
const CLAWS := {"linh_khien": "kiem", "linh_xuong": "kiem", "ky_si": "nang", "tu_si_suong": "gay", "cung_gai": "cung"}      # what they strike with; the others with claws

static var me: Sound; static var fake := {}; static var note := false; static var asked := {}      # for tests: names that are to be there though no file is; count what is asked for
static var level := {"Nhac": 0.7, "Tieng": 0.9, "Canh": 0.7, "Loi": 1.0}; static var known := {}; static var book := {}; static var read_ := false
var clock := 0.0; var voices := []; var ears := []; var decks := []; var loops := []; var last := {}; var serial := 0; var tick := 0.0; var world: Node3D; var ear := AudioListener3D.new(); var at_menu := false
var tune := ""; var kept := {}; var fight := 0.0; var won := 0.0; var recall := 0.0; var hushed := 0.0; var quiet := 1.0; var growl := 5.0; var mouth: AudioStreamPlayer; var spots := []; var airs := {}; var rng := RandomNumberGenerator.new()

# ---------------------------------------------------------------- what the others call
## A sound at a place. from: begin so many seconds into it. Gives back a number by which it can be stopped, 0 when it is not heard.
static func at(name_: String, place: Vector3, db := 0.0, from := 0.0) -> int:
	_noted(name_); return me._say(me.voices, name_, place, db, from) if _up() else 0
## A sound at the ear: menus, signs, what he picks up.
static func flat(name_: String, db := 0.0) -> int:
	_noted(name_); return me._say(me.ears, name_, Vector3.INF, db, 0.0) if _up() else 0
static func later(name_: String, seconds: float, db := 0.0) -> void:
	if note or not _off(): (Engine.get_main_loop() as SceneTree).create_timer(seconds).timeout.connect(func(): flat(name_, db))
static func stop(n: int) -> void:
	if n > 0 and is_instance_valid(me): for v in me.voices + me.ears: if v.n == n: v.p.stop(); v.n = 0
## The world is built: from now on its weather, its fires, its water and its fights are listened to.
static func enter(w: Node3D) -> void:
	if _up(): me._enter(w)
	elif is_instance_valid(me): me._enter.call_deferred(w)      # it was made just now and joins the tree at the end of this frame
static func menu() -> void:
	if _up(): me._title()
	elif is_instance_valid(me): me._title.call_deferred()
static func hush(seconds: float) -> void: if _up(): me.hushed = seconds      # nothing is heard at all
static func victory() -> void: _noted("nhac-thang"); if _up(): me.won = me.clock + 16.0
static func remember(seconds: float) -> void: _noted("nhac-ky-uc"); if _up(): me.recall = me.clock + seconds

static func hide(f: Node3D) -> String:      # what a body is made of
	return RIVALS[f.who - 1] if f is Rival else THRONES[f.throne - 1] if f is Foe else HIDE.get(f.kind, "thit") if f is Beast else "da"
static func voice(f: Node3D) -> String: return "%02d" % (LENT[f.who - 1] if f is Rival else 3 if f.throne == 11 else f.throne) if f is Foe else f.kind
static func steps(w: Node3D, p: Vector3) -> String:      # what is under his feet
	if Land.deck(p.x, p.z) > -9: return "chan-da" if Land.stone_bridges else "chan-go"
	if Land.depth(p.x, p.z) > 0.03: return "chan-nuoc"
	if w == null: return "chan-dat"
	if not w.castle.is_empty(): return "chan-da"
	if float(w.B.get("snow", 0.0)) > 0.5 or w.heaven.lying > 0.4: return "chan-tuyet"
	var trod := Land.trodden(p.x, p.z) > 0.45
	if trod: return "chan-da" if float(w.B.get("paved", 0.0)) > 0.5 else "chan-dat"
	return "chan-co" if float(w.B.get("green", 1.0)) > 0.35 else "chan-dat"

static func put_level(bus: String, x: float, keep := true) -> void:
	level[bus] = clampf(x, 0.0, 1.0); _set_level(bus); if keep: save_levels()
static func save_levels(file := FILE) -> void:
	var c := ConfigFile.new(); for k in level: c.set_value("muc", k, level[k])
	c.save(file)
static func _set_level(bus: String) -> void:
	var i := AudioServer.get_bus_index(bus); if i < 0: return
	var x: float = level[bus] * (me.quiet if is_instance_valid(me) else 1.0); AudioServer.set_bus_mute(i, x < 0.005); AudioServer.set_bus_volume_db(i, linear_to_db(maxf(x, 0.005)))

# ---------------------------------------------------------------- the node and its voices
static func _noted(n: String) -> void: if note: asked[n] = asked.get(n, 0) + 1
static func _off() -> bool: return DisplayServer.get_name() == "headless" and fake.is_empty()
static func _up() -> bool:
	if is_instance_valid(me): return me.is_inside_tree()
	if _off(): return false
	me = Sound.new(); me.name = "Sound"; (Engine.get_main_loop() as SceneTree).root.add_child.call_deferred(me); return false

func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; load_levels()
	for b in BUSES: if AudioServer.get_bus_index(b) < 0: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	if AudioServer.get_bus_effect_count(0) == 0: var l := AudioEffectHardLimiter.new(); l.ceiling_db = -0.5; AudioServer.add_bus_effect(0, l)      # many blows at once do not crackle
	for b in BUSES: _set_level(b)
	add_child(ear); mouth = _player("Loi")
	for i in SPACE:
		var p := AudioStreamPlayer3D.new(); p.bus = "Tieng"; p.unit_size = 7.0; p.max_distance = FAR * 1.6; p.panning_strength = 0.7; p.attenuation_filter_cutoff_hz = 7000.0; p.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(p); voices.append({p = p, n = 0, much = 0, since = 0.0})
	for i in FLAT: ears.append({p = _player("Tieng"), n = 0, much = 0, since = 0.0})
	for i in 2: decks.append({p = _player("Nhac"), name = "", k = 0.0})
	for i in LOOPS: loops.append({p = _player("Canh"), name = "", k = 0.0})

func _player(bus: String) -> AudioStreamPlayer: var p := AudioStreamPlayer.new(); p.bus = bus; add_child(p); return p

static func load_levels(file := FILE) -> void:
	if read_: return
	read_ = true; var c := ConfigFile.new(); if c.load(file) != OK: return
	for k in level: var x: Variant = c.get_value("muc", k, level[k]); if x is float or x is int: level[k] = clampf(float(x), 0.0, 1.0)

static func there(n: String) -> bool:      # is there such a file?
	if not fake.is_empty(): return fake.has(n)
	if not known.has(n): known[n] = ResourceLoader.exists(DIR + n + ".ogg") or FileAccess.file_exists(DIR + n + ".ogg")
	return known[n]
static func takes(n: String) -> Array:      # NAME, or NAME-1, NAME-2 ...
	if book.has(n): return book[n]
	var l := [n] if there(n) else []; var i := 1
	while l.is_empty() or i > 1:
		if not there("%s-%d" % [n, i]): break
		l.append("%s-%d" % [n, i]); i += 1
	book[n] = l; return l

static var streams := {}
static func stream(n: String, round_ := false) -> AudioStream:      # round_: it goes on and on
	if streams.has(n): return streams[n]
	var s: AudioStream
	if not fake.is_empty(): var w := AudioStreamWAV.new(); w.mix_rate = 8000; var d := PackedByteArray(); d.resize(1600 if not round_ else 8000); w.data = d; s = w      # a fifth of a second of nothing
	elif ResourceLoader.exists(DIR + n + ".ogg"): s = load(DIR + n + ".ogg")
	else: s = AudioStreamOggVorbis.load_from_file(DIR + n + ".ogg")      # as am-thanh.py has laid it there, before Godot has taken it in
	if s is AudioStreamOggVorbis: s.loop = round_
	if s is AudioStreamWAV and round_: s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = 8000
	streams[n] = s; return s

func _here() -> Vector3:
	if is_instance_valid(world): return world.him()
	var c := get_viewport().get_camera_3d(); return c.global_position if c else Vector3.ZERO

func _say(among: Array, n: String, place: Vector3, db: float, from: float) -> int:
	var l := takes(n); if l.is_empty() or clock - float(last.get(n, -9.0)) < APART or hushed > 0: return 0
	if place.is_finite() and is_instance_valid(world) and place.distance_to(_here()) > FAR: return 0
	var k: Array = KINDS.get("loi/" if n.begins_with("loi/") else n.get_slice("-", 0), OTHERS); var much: int = k[1]; var best: Dictionary = {}
	for v in among:
		if not v.p.playing and not v.p.stream_paused: best = v; break
		if v.much <= much and (best.is_empty() or v.much < best.much or v.much == best.much and v.since < best.since): best = v
	if best.is_empty(): return 0
	last[n] = clock; serial += 1; best.n = serial; best.much = much; best.since = clock; var p = best.p; p.stream = stream(l[rng.randi() % l.size()]); if p.stream == null: return 0
	if p is AudioStreamPlayer3D: p.bus = "Loi" if n.begins_with("loi/") else "Tieng"
	p.volume_db = float(k[0]) + db
	p.pitch_scale = 1.0 if n.begins_with("cai-chuong") or n.begins_with("loi/") or among == ears else rng.randf_range(0.94, 1.07)
	if place.is_finite(): p.global_position = place; p.unit_size = 14.0 if much == 4 else 7.0
	p.play(from); return serial

# ---------------------------------------------------------------- the land, the fight, the music
func _enter(w: Node3D) -> void:
	_leave(); world = w; at_menu = false; spots.clear(); growl = rng.randf_range(4.0, 8.0)
	for f in w.fires: spots.append(["canh-lua", Vector2(f[1].x, f[1].z), 7.0])
	for q in w.plan.get("things", []): if q[0] == "vent": spots.append(["canh-soi-suc", Vector2(q[1], q[2]), 6.0])
	ear.make_current(); last.clear()

func _title() -> void: _leave(); at_menu = true
func _leave() -> void:
	world = null; ear.clear_current(); fight = 0.0; won = 0.0; recall = 0.0; hushed = 0.0; airs = {}
	for v in voices: v.p.stop(); v.n = 0

func _process(dt: float) -> void:
	clock += dt; hushed = maxf(0.0, hushed - dt); var q := move_toward(quiet, 0.0 if hushed > 0 else 1.0, dt * 2.5)
	if q != quiet: quiet = q; for b in BUSES: _set_level(b)
	if world and not is_instance_valid(world): _leave()
	if is_instance_valid(world) and world.is_inside_tree(): var c := get_viewport().get_camera_3d(); ear.global_transform = Transform3D(c.global_basis if c else Basis.IDENTITY, world.him() + Vector3(0, 1.4, 0))      # it is Cai who hears, left and right are those of the picture
	tick -= dt; if tick <= 0: tick = 0.25; _look()
	_mix(decks, dt, 0.7); _mix(loops, dt, 0.45)
	if world and not get_tree().paused: growl -= dt; if growl <= 0: growl = rng.randf_range(4.0, 9.0); _growl()

func _mix(l: Array, dt: float, quick: float) -> void:      # each goes towards how loud it is to be; what has faded is stopped
	for v in l:
		var to: float = (1.0 if v.name == tune and tune != "" else 0.0) if l == decks else float(airs.get(v.name, 0.0))
		v.k = move_toward(v.k, to, dt * quick); v.p.volume_db = linear_to_db(maxf(v.k, 0.0001)); if v.k <= 0.0 and v.p.playing: if l == decks: kept[v.name] = v.p.get_playback_position()
		if v.k <= 0.0 and v.p.playing: v.p.stop(); v.name = ""

func _look() -> void:
	if world: airs = _airs(); for k in airs.keys(): _noted(k); if not there(k): airs.erase(k)      # what has no file takes no place from another
	if world: var most := airs.keys(); most.sort_custom(func(a, b): return airs[a] > airs[b]); for k in most.slice(LOOPS): airs.erase(k)
	else: airs = {}
	for k in airs:
		if loops.any(func(v): return v.name == k): continue
		var free := loops.filter(func(v): return v.name == ""); if free.is_empty(): break
		free[0].name = k; free[0].k = 0.0; free[0].p.stream = stream(k, true); free[0].p.play(rng.randf() * 20.0 if fake.is_empty() else 0.0)
	var want := _wants(); if want == tune: return
	tune = want; if note and want: _noted(want)
	if want == "": return
	var d: Dictionary = {}
	for v in decks: if v.name == want: d = v
	if d.is_empty(): d = decks[0] if decks[0].k <= decks[1].k else decks[1]; if d.p.playing and d.name: kept[d.name] = d.p.get_playback_position()
	if d.name != want: d.name = want; d.k = 0.0; d.p.stream = stream(want, want != "nhac-thang"); d.p.play(float(kept.get(want, 0.0)) if want.begins_with("nhac-nen") else 0.0)      # the song of the land goes on from where a fight broke into it

func _wants() -> String:      # what is to be played now: the first of these that is there
	for n: String in songs(): if there(n): return n
	return ""
func songs() -> Array:
	if world == null: return ["nhac-menu"] if at_menu else []
	var land := int(world.plan.get("biome", world.plan.get("land", world.plan.get("chapter", 3)))); var l := ["nhac-nen-%02d" % land]
	if clock < recall: return ["nhac-ky-uc"] + l
	if clock < won: return ["nhac-thang"] + l
	for f in world.story.foes:
		if not is_instance_valid(f) or not f.awake or f.dead: continue
		if f is Rival: return ["nhac-danh-3"] + l
		return (["nhac-trum-%02d-2" % f.throne] if f.act > 1 else []) + ["nhac-trum-%02d" % f.throne, "nhac-danh-3"] + l
	var me_: Vector2 = world.herd.here(); if not world.hero.down and world.herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_to(me_) < 13.0): fight = clock + 5.0      # it does not break off between two of them
	return (["nhac-danh-%d" % (1 + land % 3)] if clock < fight else []) + l

func _growl() -> void:      # one of those who are near and at rest is heard now and then
	var p: Vector2 = world.herd.here(); var l: Array = world.herd.all.filter(func(b): return b.mood in ["rest", "stroll"] and b.at.distance_to(p) < 12.0)
	if l: var b: Beast = l[rng.randi() % l.size()]; at("keu-" + b.kind, b.global_position, -5.0)

func _water(p: Vector2) -> float:      # how far it is to the water
	for r: float in [0.0, 1.5, 3.0, 5.0, 7.5]:
		for i in (8 if r > 0 else 1): var q := p + Vector2.from_angle(i * TAU / 8) * r; if Land.depth(q.x, q.y) > 0.08: return r
	return INF

func _airs() -> Dictionary:      # what the land sounds like here and now: name -> how loud, 0 to 1
	var o := {}; var h: Heaven = world.heaven; var plan: Dictionary = world.plan; var land := int(plan.get("biome", plan.get("land", 3))); var p: Vector2 = world.herd.here(); var day := h.daylight(); var night := 1.0 - day; var add := func(k: String, x: float) -> void: if x > 0.03: o["canh-" + k] = maxf(o.get("canh-" + k, 0.0), clampf(x, 0.0, 1.0))
	var rain: float = h.now.air.get("rain", 0.0); var wind: float = h.now.wind; var under: bool = plan.has("hidden") and plan.get("quai", 0) and land in [1, 3, 4, 5]; var life := (1.0 - 0.9 * minf(rain * 1.5, 1.0)) * (0.25 if under else 1.0) * clampf(2.2 - wind, 0.15, 1.0)
	add.call("mua-to", smoothstep(0.7, 1.0, rain)); add.call("mua", smoothstep(0.05, 0.5, rain) * (1.0 - smoothstep(0.75, 1.0, rain))); if land in [2, 3, 10]: add.call("mua-la", rain * 0.6)
	add.call("gio-hu", 0.35 if land in [8, 11] else 0.0); add.call("gio-hu", smoothstep(1.5, 2.6, wind)); add.call("gio", clampf(wind * 0.22, 0.05, 0.6) * (0.4 if under else 1.0)); if land in [2, 3, 7, 10]: add.call("gio-cay", clampf(wind * 0.25, 0.0, 0.7))
	if under: add.call("giot", 0.55)
	match land:      # who lives there
		1: add.call("qua", 0.35 * day * life); add.call("de", 0.4 * night * life)
		2: add.call("chim", 0.7 * day * life); add.call("de", 0.45 * night * life); add.call("cu", 0.5 * night * life); add.call("rung", 0.15 * life)
		3: add.call("ech", (0.25 + 0.45 * night) * life); add.call("de", 0.4 * night * life); add.call("bot", 0.4 if _water(p) < 4.0 else 0.0)
		4: add.call("chim", 0.15 * day * life); add.call("de", 0.3 * night * life)
		5: add.call("nha-tho", 0.3); add.call("qua", 0.3 * day * life); add.call("cu", 0.45 * night * life)
		6: add.call("ech", 0.25 * life); add.call("thuyen", 0.5 if _water(p) < 4.0 else 0.0)
		7: add.call("qua", 0.35 * day * life); add.call("de", 0.35 * night * life); add.call("cu", 0.35 * night * life)
		8: add.call("soi", 0.3 * night * life)
		9: add.call("lua", 0.2)
		10: add.call("chim", 0.5 * day * life); add.call("chuong-gio", 0.25 * life); add.call("bat", 0.25 * night)
		11: add.call("bien", 0.55); add.call("den", 0.25)
		12: add.call("bien", 0.75); add.call("hai-au", 0.45 * day * life); add.call("lang", 0.4 * night * life)
	var d := _water(p); var near := clampf(1.0 - d / 9.0, 0.0, 1.0)
	if d < INF and float(world.B.get("lava", 0.0)) > 0.5: add.call("soi-suc", 0.7 * near)
	elif d < INF and land < 11 and float(world.B.get("ice", 0.0)) < 0.5: add.call("song", (0.7 if not Land.STREAMS.is_empty() else 0.2) * near)
	for q in spots: var x := clampf(1.0 - p.distance_to(q[1]) / float(q[2]), 0.0, 1.0); if x > 0.03: o[q[0]] = maxf(o.get(q[0], 0.0), x * 0.8)
	return o
