class_name Setting
extends CanvasLayer
## The settings, reached from everywhere in the game: F10, or the cogwheel in the corner of the screen; on the first screen there is a button for them. The game stands still meanwhile, and goes on just as it was.
## On the left what can be set, on the right the leaf of it (fill). Graphics and Language are empty until somebody makes them: a leaf with nothing on it says so. What is spoken goes with the effects: three bars, not four.
## Kept in user://cai-dat.cfg; how loud everything is stays with Sound (user://).

const TABS := ["Video", "Graphics", "Audio", "Controls", "Language"]; const AUDIO := [["Nhac", "Music"], ["Canh", "Ambience"], ["Tieng", "Sound Effects"]]
const FILE := "user://cai-dat.cfg"
const PACES := [["Theo màn hình", 0, DisplayServer.VSYNC_ADAPTIVE], ["60", 60, DisplayServer.VSYNC_DISABLED], ["120", 120, DisplayServer.VSYNC_DISABLED], ["Không giới hạn", 0, DisplayServer.VSYNC_DISABLED]]
const KEYS := [["WASD", "Đi"], ["Shift", "Chạy"], ["Space", "Đánh"], ["Q", "Chuông"], ["C", "Lướt"], ["Z", "Đi rón rén"], ["V", "Ngồi"], ["H", "Uống máu"], ["1–8", "Bình thuốc"], ["E", "Nhặt, nói chuyện"], ["F", "Rèn, trại, lưu"], ["M", "Bản đồ"], ["I", "Túi đồ"], ["N", "Nhiệm vụ"], ["P", "Bạn đường"], ["R", "Kỹ năng bạn đường"], ["O", "Tổ ấp và quái đồng minh"], ["U", "Đại chiêu của quái"], ["Y", "Ra lệnh cho quái"], ["F10", "Cài đặt"], ["Esc", "Màn hình chọn map"]]
static var shake := true; static var hints := true; static var full := false; static var pace := 0; static var read_ := false

class Cog extends Button:      # the cogwheel, drawn
	func _ready() -> void: custom_minimum_size = Vector2(46, 46); focus_mode = Control.FOCUS_NONE; flat = true; tooltip_text = "Cài đặt (F10)"; mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
	func _draw() -> void:
		var c := size / 2; var on := is_hovered(); draw_circle(c, 22, Color(0.05, 0.045, 0.04, 0.78), true, -1, true); draw_arc(c, 21, 0, TAU, 40, Color("8a6a34") if not on else Color("e8bc64"), 2.0, true); var col := Color("d8b878") if not on else Color("fff0c8"); var p := PackedVector2Array()
		for i in 8: for q in [[-0.23, 9.5], [-0.15, 14.0], [0.15, 14.0], [0.23, 9.5]]: p.append(c + Vector2.from_angle(i * TAU / 8 + q[0]) * q[1])
		draw_colored_polygon(p, col); draw_circle(c, 4.6, Color(0.07, 0.06, 0.05), true, -1, true)

var cog := Cog.new(); var root := PanelContainer.new(); var dim := ColorRect.new(); var rows := VBoxContainer.new(); var was := false; var world: Node; var sure := ""; static var on := "Video"
var page := VBoxContainer.new(); var tabs := VBoxContainer.new(); var bars := {}; var tells := {}

static func load_() -> void:
	if read_: return
	read_ = true; var c := ConfigFile.new(); if c.load(FILE) == OK: shake = bool(c.get_value("choi", "rung", true)); hints = bool(c.get_value("choi", "nhac_phim", true)); full = bool(c.get_value("hinh", "toan_man", false)); pace = clampi(int(c.get_value("hinh", "nhip", 0)), 0, PACES.size() - 1)
static func save() -> void: var c := ConfigFile.new(); c.set_value("choi", "rung", shake); c.set_value("choi", "nhac_phim", hints); c.set_value("hinh", "toan_man", full); c.set_value("hinh", "nhip", pace); c.save(FILE)
static func use(window := true) -> void:
	if DisplayServer.get_name() == "headless": return
	if window: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if full else DisplayServer.WINDOW_MODE_WINDOWED)
	Engine.max_fps = PACES[pace][1]; DisplayServer.window_set_vsync_mode(PACES[pace][2])

func _init() -> void: layer = 20; process_mode = Node.PROCESS_MODE_ALWAYS; name = "cai_dat"
## w: the map, or null on the first screen. Tests and pictures (arguments after --) are left at their own pace.
func begin(w: Node = null) -> Setting:
	world = w; load_(); if read_ and OS.get_cmdline_user_args().is_empty() and OS.get_environment("CHUP") == "" and (full or pace > 0) and not Engine.has_meta("cai_dat"): Engine.set_meta("cai_dat", 1); use(full)
	dim.color = Color(0, 0, 0, 0.6); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim); root.add_theme_stylebox_override("panel", Frame.of("khung", 215.0, Vector2(50, 44))); root.add_child(rows); add_child(root); rows.add_theme_constant_override("separation", 12); dim.visible = false; root.visible = false
	if w: cog.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); cog.offset_left = -282; cog.offset_right = -236; cog.offset_top = 22; cog.offset_bottom = 68; cog.pressed.connect(open); add_child(cog)
	return self
func is_open() -> bool: return root.visible
func open() -> void: if not root.visible: was = get_tree().paused; get_tree().paused = true; sure = ""; dim.visible = true; root.visible = true; Sound.flat("nut"); fill()
func close() -> void: if root.visible: root.visible = false; dim.visible = false; get_tree().paused = was; save(); Sound.flat("nut")
func _process(_dt: float) -> void: cog.visible = not root.visible and world != null and world.get("film") == null and not (world.get("story") and world.story.hud.hide_)
func _input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo): return
	var k: int = e.physical_keycode if e.physical_keycode else e.keycode
	if not root.visible and k != KEY_F10: return
	get_viewport().set_input_as_handled()
	if not root.visible: open()
	elif k in [KEY_F10, KEY_ESCAPE]: close()

func _text(t: String, size := 18, col := Color("e8e0d0")) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func _button(t: String, f: Callable, on := false) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_size_override("font_size", 18); var n := "nut_chinh" if on else "nut"; b.pressed.connect(func(): Sound.flat("nut")); b.pressed.connect(f)
	for q in [["normal", n], ["hover", n + "_re"], ["pressed", "nut_an"]]: b.add_theme_stylebox_override(q[0], Frame.of(q[1], 24.0, Vector2(16, 8)))
	b.add_theme_color_override("font_color", Color("fff2d0") if on else Color("d0c2a8")); b.add_theme_color_override("font_hover_color", Color("fff6dc")); return b
func _row(t: String) -> HBoxContainer: var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); var l := _text(t); l.custom_minimum_size.x = 190; h.add_child(l); return h
func _choice(t: String, l: Array, at: int, f: Callable) -> Control:
	var h := _row(t); for i in l.size(): h.add_child(_button(l[i], func(): f.call(i); save(); fill(), i == at))
	return h

func turn(n: String) -> void: on = n; fill()

func fill() -> void:
	bars = {}; tells = {}; for q in rows.get_children(): rows.remove_child(q); q.queue_free()
	var top := HBoxContainer.new(); rows.add_child(top); var ti := Frame.title(_text("Settings"), 34); ti.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(ti); top.add_child(_button("Close  (Esc)", close))
	var two := HBoxContainer.new(); two.add_theme_constant_override("separation", 26); rows.add_child(two); tabs = VBoxContainer.new(); tabs.custom_minimum_size.x = 170; tabs.add_theme_constant_override("separation", 8); two.add_child(tabs)
	for n in TABS: var b := _button(n, turn.bind(n), n == on); b.name = n; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; tabs.add_child(b)
	page = VBoxContainer.new(); page.custom_minimum_size = Vector2(680, 400); page.add_theme_constant_override("separation", 16); two.add_child(page); page.add_child(Frame.title(_text(on), 26))
	match on:
		"Video":
			page.add_child(_choice("Screen", ["Window", "Full Screen"], int(full), func(i): full = i == 1; use())); page.add_child(_choice("Frame Rate", ["As the Screen", "60", "120", "Unlimited"], pace, func(i): pace = i; use(false)))
			page.add_child(_choice("Screen Shake", ["Off", "On"], int(shake), func(i): shake = i == 1))
		"Audio": Sound.load_levels(); for q in AUDIO: _bar(q[0], q[1])
		"Controls":
			page.add_child(_choice("Line of Keys", ["Hidden", "Shown"], int(hints), func(i): hints = i == 1))
			var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 14); g.add_theme_constant_override("v_separation", 5); page.add_child(g)
			for q in KEYS: g.add_child(_text(q[0], 16, Color("ffd98a"))); var l := _text(q[1], 16, Color("d8d0c0")); l.custom_minimum_size.x = 230; g.add_child(l)
	if page.get_child_count() == 1: page.add_child(_text("Coming soon", 19, Color(1, 1, 1, 0.45)))
	var low := HBoxContainer.new(); low.add_theme_constant_override("separation", 12); low.alignment = BoxContainer.ALIGNMENT_END; rows.add_child(low); low.add_child(_button("Back to the Game" if world else "Done", close, true))
	if world: low.add_child(_button("Really leave the map?" if sure == "menu" else "Choose a Map", _twice.bind("menu", "res://menu.tscn")))
	low.add_child(_button("Really quit?" if sure == "thoat" else "Quit Game", _twice.bind("thoat", "")))
	root.reset_size(); root.position = (root.get_viewport_rect().size - root.get_combined_minimum_size()) * 0.5

func set_(bus: String, x: float) -> void:
	Sound.put_level(bus, x); _tell(bus); if bus == "Tieng": Sound.put_level("Loi", x)
func _tell(bus: String) -> void: tells[bus].text = "%d%%" % roundi(Sound.level[bus] * 100)
func _bar(bus: String, name_: String) -> void:      # name, less, the bar, more, how much
	var r := _row(name_); page.add_child(r); var s := HSlider.new(); s.name = bus; s.max_value = 1.0; s.step = 0.05; s.value = Sound.level[bus]; s.focus_mode = Control.FOCUS_NONE; s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; s.custom_minimum_size.y = 30; bars[bus] = s
	for q in [["slider", Color(0, 0, 0, 0.6)], ["grabber_area", Color("b48c4c")], ["grabber_area_highlight", Color("d8b068")]]: var f := StyleBoxFlat.new(); f.bg_color = q[1]; f.border_color = Color("7a5c30"); f.set_border_width_all(1); f.set_corner_radius_all(5); f.content_margin_top = 5; f.content_margin_bottom = 5; s.add_theme_stylebox_override(q[0], f)
	r.add_child(_step(s, "−", -0.05)); r.add_child(s); r.add_child(_step(s, "+", 0.05)); var n := _text("", 19, Color("d8b45a")); n.custom_minimum_size.x = 62; n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; r.add_child(n); tells[bus] = n; _tell(bus)
	s.value_changed.connect(func(x: float): set_(bus, x)); if bus == "Tieng": s.drag_ended.connect(func(_c): Sound.flat("nhat"))      # one hears how loud it is now
func _step(s: HSlider, t: String, by: float) -> Button: var b := _button(t, func(): s.value += by); b.custom_minimum_size.x = 44; return b
func _twice(what: String, to: String) -> void:      # asked once more before he goes
	if sure == what: leave(to)
	else: sure = what; fill()
func leave(to: String) -> void:      # what he has is written down first
	if world and world.get("story"): world.story.bag.save()
	save(); root.visible = false; get_tree().paused = false
	if to: get_tree().change_scene_to_file(to)
	else: get_tree().quit()
