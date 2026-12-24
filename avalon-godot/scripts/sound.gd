class_name Sound
extends Node
## Everything that is heard. Whoever does something says so in one line: Sound.at("no-lua", place), Sound.flat("nut"); the music and what the land sounds like are chosen here, from what goes on.
## The files are am/NAME.ogg, or am/NAME-1.ogg, -2, -3 when there are several takes; all their names are in tuyen/am-thanh.py. What has no file is not heard, and nothing else changes.
## What am/ does not have may lie in am/trum/: the bosses and the elements, reckoned by tuyen/tieng-trum.py.
## One node lives beside the scenes for as long as the game runs, so the music goes on from the menu into a map. Run with --headless there is none at all, unless a test asks for it (sound_trial.gd).

const DIR := "res://am/"; const SPARE := "res://am/trum/"; const FILE := "user://am-thanh.cfg"
const BUSES := {"Nhac": "Nhạc", "Tieng": "Tiếng", "Canh": "Cảnh", "Loi": "Lời"}      # what the player can turn up and down
const SPACE := 24; const FLAT := 8; const LOOPS := 6      # how many voices there are: in space, at the ear, sounds of the land
const APART := 0.06      # the same sound does not begin twice within this time
const FAR := 26.0
## the beginning of a name -> how loud (dB), how much it matters: when all voices are taken, the one that matters least gives way
const KINDS := {"loi/": [0, 3], "buoc": [-10, 1], "dong": [-13, 0], "truot": [-11, 1], "chieu": [-9, 3], "gom": [-12, 1], "no": [-11, 2], "vung": [-14, 1], "trung": [-12, 2], "keu": [-13, 1], "dau": [-12, 1], "chet": [-12, 2], "gam": [-5, 4], "doi": [-4, 4], "chan": [-10, 0], "cai": [-10, 3], "nhat": [-13, 1], "nut": [-13, 1], "noi": [-13, 1], "sam": [-6, 2], "ky": [-7, 4], "cap": [-8, 3], "bi": [-8, 3], "bao": [-9, 3]}
const OTHERS := [-10, 2]
## what a body sounds like when a blade meets it, by its kind and by its throne; the ten rivals after them
const HIDE := {"soi": "thit", "linh_khien": "giap", "cung_gai": "xuong", "hon_lanh": "linh", "tu_si_suong": "thit", "qua_sat": "giap", "linh_xuong": "xuong", "coc_dam": "thit", "doi_do": "thit", "ky_si": "giap", "dom_lua": "linh", "nhen_dem": "thit"}
const THRONES := ["thit", "xuong", "da", "giap", "thit", "da", "giap", "giap", "giap", "giap", "giap"]; const RIVALS := ["xuong", "xuong", "da", "thit", "thit", "xuong", "giap", "thit", "giap", "giap"]
const CLAWS := {"linh_khien": "kiem", "linh_xuong": "kiem", "ky_si": "nang", "tu_si_suong": "gay", "cung_gai": "cung"}      # what they strike with; the others with claws

## Every part of a map has a sound of its own, by what stands there. what: the things that make such a place; need: so many of them make it whole, a single one is heard as its share; hall: how much the walls give back.
## airs: [names, how loud, when], the first name that has a file is heard. when: "" always, "ngay" by day, "dem" by night, "mua" in the rain; what lives there is silent in rain and storm.
const LIVES := ["chim", "de", "cu", "qua", "ech", "go-kien", "ong", "ga", "cho", "rung", "lang"]
const PLACES := {
	"mo": {"what": ["grave", "sword_grave", "crypt", "skull_pile", "cairn", "empty_grave", "c00_cairn", "c08_knight", "c10_kneeler", "horse_bones", "dragon_bones", "c01_names"], "need": 3, "hall": 0.0, "airs": [["gio-hu", 0.50, ""], ["qua", 0.55, "ngay"], ["cu", 0.55, "dem"]]},
	"rung": {"what": ["oak", "autumn_tree", "pine", "yew", "silver_tree", "hollow_oak", "willow"], "need": 4, "hall": 0.0, "airs": [["gio-cay", 0.60, ""], ["go-kien chim qua", 0.50, "ngay"], ["de", 0.50, "dem"]]},
	"vuon": {"what": ["apple_tree", "haystack", "scarecrow", "wattle", "sea_garden", "fence", "c01_press", "c01_cider"], "need": 3, "hall": 0.0, "airs": [["ong chim", 0.50, "ngay"], ["de", 0.55, "dem"]]},
	"cay-chet": {"what": ["dead_tree", "stump"], "need": 3, "hall": 0.0, "airs": [["gio-hu", 0.40, ""], ["qua", 0.35, "ngay"]]},
	"nha-chay": {"what": ["ash_tree", "burnt_house", "c01_roof", "firewood", "brazier"], "need": 2, "hall": 0.0, "airs": [["lua", 0.50, ""], ["gio-hu", 0.35, ""]]},
	"da-tang": {"what": ["rocks", "pebbles", "driftwood", "flagstones"], "need": 4, "hall": 0.10, "airs": [["gio-hu", 0.55, ""], ["giot", 0.35, ""]]},
	"san-trum": {"what": [], "need": 1, "hall": 0.25, "airs": [["den", 0.60, ""], ["bat", 0.35, ""]]},
	"bui-ram": {"what": [], "need": 1, "hall": 0.0, "airs": [["chim qua gio-hu", 0.50, "ngay"], ["de cu gio-hu", 0.50, "dem"]]},
	"luong-gio": {"what": [], "need": 1, "hall": 0.0, "airs": [["gio", 0.80, ""], ["gio-hu", 0.30, ""]]},
	"co-cao": {"what": [], "need": 1, "hall": 0.0, "airs": [["gio-cay chuong-gio lua", 0.55, ""], ["ong qua", 0.35, "ngay"], ["cu", 0.35, "dem"]]},
	"am-uot": {"what": ["mushrooms", "fallen_log", "c02_traps", "c02_den", "c03_cocoons"], "need": 2, "hall": 0.0, "airs": [["rung", 0.45, ""], ["giot", 0.30, ""]]},
	"tu-vien": {"what": ["altar", "abbey_wall", "chapel", "candles", "statue", "c05_bell", "c05_book", "c05_seven", "bell_tower", "thap_chuong", "c03_shrine", "c00_shrine"], "need": 2, "hall": 0.45, "airs": [["nha-tho", 0.60, ""]]},
	"da-thieng": {"what": ["standing_stone", "crystal", "white_tower", "c02_oath", "c03_lamps", "c10_mirror", "c10_font", "c10_bell", "c10_lamp", "c10_lamp_low", "c10_lamp_out", "ghost_lantern", "throne", "c09_crown"], "need": 2, "hall": 0.15, "airs": [["bat", 0.45, ""], ["chuong-gio", 0.35, ""]]},
	"mo-quang": {"what": ["ore", "mine_cart", "rail", "mine_gate", "c04_hand", "c04_winch", "c04_tags"], "need": 3, "hall": 0.40, "airs": [["giot", 0.60, ""], ["gio-hu", 0.30, ""]]},
	"trai": {"what": ["tent", "round_tent", "campfire", "bench", "cauldron", "crates", "barrels", "cart", "handcart"], "need": 3, "hall": 0.0, "airs": [["lang", 0.40, "dem"], ["cho lang", 0.30, "ngay"], ["mua-leu mua-to", 0.60, "mua"]]},
	"cho": {"what": ["stall", "sap_cho_*", "tiem_*", "nha_pho_*", "quan_tro_*", "dinh_thu", "house", "long_house", "fish_stall", "fisher_house", "sea_house", "tuong_dai", "feast_table"], "need": 2, "hall": 0.10, "airs": [["cho lang", 0.60, "ngay"], ["lang", 0.55, "dem"]]},
	"chuong-ga": {"what": ["hens", "hen_coop", "trough", "windmill"], "need": 1, "hall": 0.0, "airs": [["ga", 0.45, "ngay"], ["de", 0.35, "dem"]]},
	"ben": {"what": ["dock", "boat", "ship", "mooring", "net_rack", "wreck", "rowboat", "rowboat_ashore", "smack", "smack_afloat", "buoys", "stilt_hut", "boardwalk", "crane", "lighthouse", "c06_anchor", "c06_buoy", "c06_names", "c10_barge", "c00_wreck", "upturned_boat", "boat_shed"], "need": 2, "hall": 0.0, "airs": [["thuyen", 0.60, ""], ["buom", 0.40, ""]]},
	"lo-ren": {"what": ["forge", "anvil", "lo_duc", "lo_gom", "smokehouse"], "need": 2, "hall": 0.15, "airs": [["lua", 0.65, ""]]},
	"da-lua": {"what": ["obsidian", "basalt", "vent", "c09_nest", "c09_chain"], "need": 3, "hall": 0.10, "airs": [["lua", 0.45, ""], ["soi-suc", 0.35, ""]]},
	"bang": {"what": ["ice_spikes", "c08_drum", "c08_mammoth"], "need": 2, "hall": 0.25, "airs": [["chuong-gio", 0.70, ""], ["gio-hu", 0.25, ""]]},
	"thanh-luy": {"what": ["castle_wall", "tuong_thanh", "tuong_thap", "thap_goc", "tower", "arch", "gate_tall", "gate_broken", "cong_thanh", "co_thanh", "banner", "weapon_rack", "gia_vu_khi", "dummy", "c07_armour", "c07_crest", "c07_winch", "column"], "need": 3, "hall": 0.20, "airs": [["gio-hu", 0.45, ""], ["qua", 0.30, "ngay"]]},
	"gieng": {"what": ["well", "gieng_pho_*"], "need": 1, "hall": 0.0, "airs": [["giot", 0.50, ""]]},
	"dai-phun": {"what": ["dai_phun"], "need": 1, "hall": 0.0, "airs": [["thac", 0.60, ""]]}}
const REACH := 6.0      # so far outside of such a place it is still heard, weaker and weaker
const APART_ := 5.5     # things farther from each other than this are two places

static var me: Sound; static var fake := {}; static var note := false; static var asked := {}      # for tests: names that are to be there though no file is; count what is asked for
static var level := {"Nhac": 0.7, "Tieng": 0.9, "Canh": 0.7, "Loi": 1.0}; static var known := {}; static var book := {}; static var read_ := false
var clock := 0.0; var voices := []; var ears := []; var decks := []; var loops := []; var last := {}; var serial := 0; var tick := 0.0; var world: Node3D; var ear := AudioListener3D.new(); var at_menu := false
var tune := ""; var song := ""; var rest := 2.0; var turn := 0; var wish := ""; var kept := {}; var fight := 0.0; var won := 0.0; var recall := 0.0; var hushed := 0.0; var quiet := 1.0; var growl := 5.0; var mouth: AudioStreamPlayer; var spots := []; var places := []; var hall := 0.0; var echo := AudioEffectReverb.new(); var smith := 2.0; var airs := {}; var rng := RandomNumberGenerator.new()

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
static func voice(f: Node3D) -> String: return "p%02d" % f.who if f is Rival else "%02d" % f.throne if f is Foe else "ta_" + f.kind if f.elite else f.kind      # whose sounds they are: gam-, keu-, dau-, chet-, buoc-, vung-, dong-
static func near(p: Vector3, far := FAR) -> bool: return not is_instance_valid(me) or not is_instance_valid(me.world) or p.distance_to(me._here()) < far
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
	var on := AudioServer.get_bus_index("Tieng"); while AudioServer.get_bus_effect_count(on) > 0: AudioServer.remove_bus_effect(on, 0)
	echo.wet = 0.0; echo.dry = 1.0; echo.room_size = 0.7; echo.damping = 0.6; echo.hipass = 0.15; AudioServer.add_bus_effect(on, echo); AudioServer.set_bus_effect_enabled(on, 0, false)      # what stone walls give back, only where there are some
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
	if not known.has(n): known[n] = path(n) != ""
	return known[n]
static func path(n: String) -> String:
	for d in [DIR, SPARE]: if ResourceLoader.exists(d + n + ".ogg") or FileAccess.file_exists(d + n + ".ogg"): return d + n + ".ogg"
	return ""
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
	if not fake.is_empty(): var w := AudioStreamWAV.new(); w.mix_rate = 8000; var d := PackedByteArray(); d.resize(160000 if quiet_song(n) else 1600 if not round_ else 8000); w.data = d; s = w      # a fifth of a second of nothing
	elif ResourceLoader.exists(path(n)): s = load(path(n))
	else: s = AudioStreamOggVorbis.load_from_file(path(n))      # as am-thanh.py has laid it there, before Godot has taken it in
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
	if place.is_finite(): p.global_position = place; p.unit_size = 14.0 if much == 4 else 7.0; p.max_db = minf(p.volume_db + 6.0, 3.0)      # close by a sound grows by 6 dB and no more: he stands in the midst of his own blows
	p.play(from); return serial

# ---------------------------------------------------------------- the land, the fight, the music
func _enter(w: Node3D) -> void:
	_leave(); world = w; at_menu = false; spots.clear(); growl = rng.randf_range(4.0, 8.0)
	for f in w.fires: spots.append(["canh-lua", Vector2(f[1].x, f[1].z), 7.0])
	for q in w.plan.get("things", []): if q[0] == "vent": spots.append(["canh-soi-suc", Vector2(q[1], q[2]), 6.0])
	places = lay_out(w.plan.get("things", []) + w.smithy.things); if w.plan.get("boss"): places.append(["san-trum", Vector2(w.plan.boss[0], w.plan.boss[1]), 4.0, 1.0])      # where the king waits the air is another
	hall = 0.0; ear.make_current(); last.clear()

## Which places this map has, by what stands together: [kind, middle, how far its things reach, 0 to 1 how much of such a place it is].
static func lay_out(things: Array) -> Array:
	var o := []
	for kind: String in PLACES:
		var what: Array = PLACES[kind].what; var groups := []
		for q in things:
			if not (q[0] in what or what.any(func(n): return n.ends_with("*") and q[0].begins_with(n.trim_suffix("*")))): continue
			var p := Vector2(q[1], q[2]); var mine := groups.filter(func(g): return g.any(func(r): return r.distance_to(p) < APART_)); var one := [p]
			for g in mine: one += g; groups.erase(g)
			groups.append(one)
		for g in groups:
			for part in _halves(g): var mid: Vector2 = part.reduce(func(a, b): return a + b) / part.size(); var wide := 0.0; for p in part: wide = maxf(wide, p.distance_to(mid)); o.append([kind, mid, minf(wide, 6.0), clampf(float(part.size()) / PLACES[kind].need, 0.5, 1.0)])
	for i in 4: for j in 3:      # where nothing stands the land is not the same everywhere either: a thicket, a draught, high grass, and two alike never lie side by side
		var p := Vector2(-15.0 + 10.0 * i, -11.0 + 11.0 * j); if o.all(func(q): return p.distance_to(q[1]) > 3.0 + float(q[2]) * 0.6): o.append([["bui-ram", "luong-gio", "co-cao"][(i + j) % 3], p, 3.0, 0.8])
	return o
static func _halves(g: Array) -> Array:      # a wood all along the map is no one place: what is wider than 10 m is cut in two
	var box := Rect2(g[0], Vector2.ZERO); for p in g: box = box.expand(p)
	if maxf(box.size.x, box.size.y) < 10.0: return [g]
	var ax := 0 if box.size.x > box.size.y else 1; var cut := box.get_center()[ax]; return _halves(g.filter(func(p): return p[ax] <= cut)) + _halves(g.filter(func(p): return p[ax] > cut))

## What is heard of the places round him: name -> how loud; under "" how much he is in one of them at all.
func _round(p: Vector2, day: float, rain: float, life: float) -> Dictionary:
	var snowy := float(world.B.get("snow", 0.0)) > 0.5; var never: Array = ["chim", "de", "ong", "go-kien", "ech"] if snowy else (["chim", "de", "ong", "go-kien", "ech", "gio-cay", "chuong-gio", "cu"] if float(world.B.get("lava", 0.0)) > 0.5 else [])
	var o := {"": 0.0}; hall = 0.0; var near := []; var top := 0.0
	for q in places: var x := (1.0 - smoothstep(0.0, REACH, p.distance_to(q[1]) - float(q[2]) * 0.6)) * float(q[3]); if x > 0.03: near.append([q, x]); top = maxf(top, x)
	for one_ in near:
		var q: Array = one_[0]; var x: float = one_[1] * lerpf(0.35, 1.0, one_[1] / top)      # the place he stands in is the one he hears, its neighbours stay behind it
		var kind: Dictionary = PLACES[q[0]]; o[""] = maxf(o[""], x); hall = maxf(hall, x * float(kind.hall))
		for a in kind.airs:
			var n := ""; for one in a[0].split(" "): if there("canh-" + one) and not one in never and not (snowy and one == "gio-cay" and q[0] == "co-cao"): n = one; break
			if n == "": continue
			var k: float = a[1] * x * ({"": 1.0, "ngay": day, "dem": 1.0 - day, "mua": smoothstep(0.05, 0.5, rain)}[a[2]] as float) * (maxf(life, 0.35) if n in LIVES else 1.0)
			if k > 0.03: o["canh-" + n] = maxf(o.get("canh-" + n, 0.0), k)
	return o

## Towns and villages: people talk, softly, and there is an even hush under it; louder where many stand together, by night only behind the shutters.
func _street(p: Vector2, day: float, rain: float) -> Dictionary:
	var big := Songs.town(world.plan); var near := 0.0; for f in world.folk: if is_instance_valid(f): near += 1.0 - smoothstep(3.0, 11.0, p.distance_to(Vector2(f.global_position.x, f.global_position.z)))
	if not big and not Songs.village(world.plan) and near < 0.05: return {}
	var k := (0.26 if big else 0.14 if Songs.village(world.plan) else 0.0) + (0.34 if big else 0.28) * clampf(near / 3.0, 0.0, 1.0); k *= 1.0 - 0.6 * smoothstep(0.1, 0.6, rain); var what := "canh-pho" if big else "canh-xom"
	return {what + "-ngay": k * day, what + "-dem": k * 0.8 * (1.0 - day)}
var hour_ := -1; var street := 6.0
func _town(dt: float) -> void:      # single sounds of the street, one at a time and never near: a hammer, hoofs, somebody who cries his wares; the tower tells morning, noon, evening and midnight
	var big := Songs.town(world.plan); if not big and not Songs.village(world.plan): return
	var h := int(world.heaven.hour); if h != hour_: if hour_ >= 0 and h in [6, 12, 18, 0]: _bell(3)
	hour_ = h; street -= dt; if street > 0.0: return
	street = rng.randf_range(9.0, 20.0) if big else rng.randf_range(16.0, 34.0); if world.heaven.daylight() < 0.5 or float(world.heaven.now.air.get("rain", 0.0)) > 0.4: return
	var from: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, rng.randf() * TAU) * rng.randf_range(11.0, 17.0) + world.him(); at(["bua", "vo-ngua", "rao"][rng.randi() % 3] if big else ["vo-ngua", "bua"][rng.randi() % 2], from, -7.0)
func _bell(times: int) -> void:
	var w := world.get_instance_id(); for i in times: get_tree().create_timer(0.1 + 3.4 * i).timeout.connect(func(): if is_instance_valid(world) and w == world.get_instance_id(): flat("chuong-pho", -12.0))

func _hammer() -> void:      # where there is an anvil and it is day, somebody is at work: two or three blows, then a rest
	var p: Vector2 = world.herd.here()
	for q in places: if q[0] == "lo-ren" and p.distance_to(q[1]) < 13.0 and world.heaven.daylight() > 0.4: at("bua" if not takes("bua").is_empty() else "ren", Vector3(q[1].x, 1.0, q[1].y), -9.0); return

func _title() -> void: _leave(); at_menu = true
func _leave() -> void:
	world = null; places = []; hall = 0.0; ear.clear_current(); fight = 0.0; won = 0.0; recall = 0.0; hushed = 0.0; airs = {}
	for v in voices: v.p.stop(); v.n = 0

func _process(dt: float) -> void:
	clock += dt; hushed = maxf(0.0, hushed - dt); var q := move_toward(quiet, 0.0 if hushed > 0 else 1.0, dt * 2.5)
	if q != quiet: quiet = q; for b in BUSES: _set_level(b)
	if world and not is_instance_valid(world): _leave()
	if is_instance_valid(world) and world.is_inside_tree(): var c := get_viewport().get_camera_3d(); ear.global_transform = Transform3D(c.global_basis if c else Basis.IDENTITY, world.him() + Vector3(0, 1.4, 0))      # it is Cai who hears, left and right are those of the picture
	tick -= dt; if tick <= 0: tick = 0.25; _look()
	var wet := move_toward(echo.wet, (hall if world else 0.0) * 0.5, dt * 0.25); if wet != echo.wet: echo.wet = wet; AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Tieng"), 0, wet > 0.004)
	if is_instance_valid(world) and world.is_inside_tree() and not get_tree().paused: _town(dt)
	if world and not get_tree().paused: smith -= dt; if smith <= 0: smith = rng.randf_range(1.6, 2.4) if rng.randf() < 0.6 else rng.randf_range(5.0, 9.0); _hammer()
	_mix(decks, dt, 0.3 if tune == "" or quiet_song(tune) else 0.7); _mix(loops, dt, 0.45)
	if world and not get_tree().paused: growl -= dt; if growl <= 0: growl = rng.randf_range(4.0, 9.0); _growl()

func _mix(l: Array, dt: float, quick: float) -> void:      # each goes towards how loud it is to be; what has faded is stopped
	for v in l:
		var to: float = (1.0 if v.name == tune and tune != "" else 0.0) if l == decks else float(airs.get(v.name, 0.0))
		v.k = move_toward(v.k, to, dt * quick); v.p.volume_db = linear_to_db(maxf(v.k, 0.0001)); if v.k <= 0.0 and v.p.playing: if l == decks: kept[v.name] = v.p.get_playback_position()
		if v.k <= 0.0 and v.p.playing: v.p.stop(); v.name = ""

func _look() -> void:
	if world and not world.is_inside_tree(): return      # one map goes, the next comes
	if world: airs = _airs(); for k in airs.keys(): _noted(k); if not there(k): airs.erase(k)      # what has no file takes no place from another
	if world: var most := airs.keys(); most.sort_custom(func(a, b): return airs[a] > airs[b]); for k in most.slice(LOOPS): airs.erase(k)
	else: airs = {}
	for k in airs:
		if loops.any(func(v): return v.name == k): continue
		var free := loops.filter(func(v): return v.name == ""); if free.is_empty(): break
		free[0].name = k; free[0].k = 0.0; free[0].p.stream = stream(k, true); free[0].p.play(rng.randf() * 20.0 if fake.is_empty() else 0.0)
	for v in decks: if v.name != "" and v.name == song and v.k > 0.0 and not v.p.playing: kept.erase(song); v.name = ""; v.k = 0.0; song = ""; wish = ""; rest = clock + Songs.GAP      # played to its end: now the land alone is heard for a while
	var want := _wants(); if want == tune: return
	tune = want; if note and want: _noted(want)
	if want == "": return
	var d: Dictionary = {}
	for v in decks: if v.name == want: d = v
	if d.is_empty(): d = decks[0] if decks[0].k <= decks[1].k else decks[1]; if d.p.playing and d.name: kept[d.name] = d.p.get_playback_position()
	if d.name != want: d.name = want; d.k = 0.0; d.p.stream = stream(want, want != "nhac-thang" and not quiet_song(want)); d.p.play(float(kept.get(want, 0.0)) if want.begins_with("nhac-nen") or quiet_song(want) else 0.0)      # the song of the land goes on from where a fight broke into it

func _wants() -> String:      # what is to be played now: the first of these that is there
	for n: String in songs(): if there(n): return n
	return ""
func songs() -> Array:
	if world == null: return ([wish] if wish else ["nhac-menu"] + _ballad([10, 13].map(Songs.file).filter(there))) if at_menu else []
	var land := int(world.plan.get("biome", world.plan.get("land", world.plan.get("chapter", 3)))); var quiet_ := Songs.here(world.plan, world.heaven.daylight() > 0.5); var l := _ballad(quiet_) if not quiet_.is_empty() else ["nhac-nen-%02d" % land]
	if clock < recall: return ["nhac-ky-uc"] + l
	if clock < won: return ["nhac-thang"] + l
	for f in world.story.foes:
		if not is_instance_valid(f) or not f.awake or f.dead: continue
		if f is Rival: return ["nhac-danh-3"] + l
		return (["nhac-trum-%02d-2" % f.throne] if f.act > 1 else []) + ["nhac-trum-%02d" % f.throne, "nhac-danh-3"] + l
	var me_: Vector2 = world.herd.here(); if not world.hero.down and world.herd.all.any(func(b): return b.mood == "hunt" and b.at.distance_to(me_) < 13.0): fight = clock + 5.0      # it does not break off between two of them
	return (["nhac-danh-%d" % (1 + land % 3)] if clock < fight else []) + l

static func quiet_song(n: String) -> bool: return n.begins_with("nhac-co-") or n.begins_with("nhac-ai-")
func _ballad(l: Array) -> Array:      # one of these, or nothing while it is time to rest. From map to map of one land it goes on; day and night, town and field change it
	if song != "" and not song in l: kept.erase(song); song = ""; turn = 0; rest = clock + 4.0
	if song == "" and clock >= rest and not l.is_empty(): song = l[turn % l.size()]; turn += 1
	return [song] if song != "" else []
## A piece out of the list of the first screen, at once.
static func listen(n: String) -> void:
	if _up(): me.kept.erase(n); me.song = n; me.wish = n; me.tick = 0.0

func _growl() -> void:      # one of those who are near and at rest is heard now and then
	var p: Vector2 = world.herd.here(); var l: Array = world.herd.all.filter(func(b): return b.mood in ["rest", "stroll"] and b.at.distance_to(p) < 12.0)
	if l: var b: Beast = l[rng.randi() % l.size()]; at("keu-" + voice(b), b.global_position, -5.0)

func _water(p: Vector2) -> float:      # how far it is to the water
	for r: float in [0.0, 1.5, 3.0, 5.0, 7.5]:
		for i in (8 if r > 0 else 1): var q := p + Vector2.from_angle(i * TAU / 8) * r; if Land.depth(q.x, q.y) > 0.08: return r
	return INF

func _airs() -> Dictionary:      # what the land sounds like here and now: name -> how loud, 0 to 1
	var o := {}; var h: Heaven = world.heaven; var plan: Dictionary = world.plan; var land := int(plan.get("biome", plan.get("land", 3))); var p: Vector2 = world.herd.here(); var day := h.daylight(); var night := 1.0 - day; var add := func(k: String, x: float) -> void: if x > 0.03: o["canh-" + k] = maxf(o.get("canh-" + k, 0.0), clampf(x, 0.0, 1.0))
	var rain: float = h.now.air.get("rain", 0.0); var wind: float = h.now.wind; var under: bool = plan.has("hidden") and plan.get("quai", 0) and land in [1, 3, 4, 5]; var life := (1.0 - 0.9 * minf(rain * 1.5, 1.0)) * (0.25 if under else 1.0) * clampf(2.2 - wind, 0.15, 1.0)
	add.call("mua-to", smoothstep(0.7, 1.0, rain)); add.call("mua", smoothstep(0.05, 0.5, rain) * (1.0 - smoothstep(0.75, 1.0, rain))); if land in [2, 3, 10]: add.call("mua-la", rain * 0.6)
	add.call("gio-hu", 0.25 if land in [8, 11] else 0.0); add.call("gio", clampf(wind * 0.22, 0.05, 0.6) * (0.4 if under else 1.0)); if land in [2, 3, 7, 10]: add.call("gio-cay", clampf(wind * 0.25, 0.0, 0.7))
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
	var here := _round(p, day, rain, life); var most: float = here[""]; here.erase("")
	for k in o: if not k.begins_with("canh-mua"): o[k] *= 1.0 - 0.7 * most      # in such a place the land all round steps back
	var gale := smoothstep(1.3, 2.4, wind); add.call("gio", gale * lerpf(0.85, 0.35, most)); add.call("gio-hu", gale * lerpf(0.30, 0.75, most))      # a gale roars over open ground and howls between things
	add.call("gio", 0.42 * (1.0 - smoothstep(0.05, 0.45, most)) * (0.4 if under else 1.0))      # on open ground nothing breaks the wind
	for k in here: o[k] = maxf(o.get(k, 0.0), here[k])
	var town := _street(p, day, rain); for k in town: if town[k] > 0.03: o[k] = town[k]
	var d := _water(p); var near := clampf(1.0 - d / 9.0, 0.0, 1.0)
	if d < INF and float(world.B.get("lava", 0.0)) > 0.5: add.call("soi-suc", 0.7 * near)
	elif d < INF and land < 11 and float(world.B.get("ice", 0.0)) < 0.5: add.call("song", (0.7 if not Land.STREAMS.is_empty() else 0.2) * near)
	for q in spots: var x := clampf(1.0 - p.distance_to(q[1]) / float(q[2]), 0.0, 1.0); if x > 0.03: o[q[0]] = maxf(o.get(q[0], 0.0), x * 0.8)
	return o
