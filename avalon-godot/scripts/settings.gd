class_name Settings
extends CanvasLayer
## The settings: F10 in every land, the button on the first screen. On the left what can be set, on the right the leaf of it. Gameplay holds the difficulty. Audio: how loud the music, the land and the effects are, heard at once and kept (Sound.put_level). The others wait for their work: _leaf(name) gives the box to fill.
## What is spoken goes with the effects: three bars, not four.

const TABS := ["Gameplay", "Video", "Graphics", "Audio", "Controls", "Language"]
const AUDIO := [["Nhac", "Music"], ["Canh", "Ambience"], ["Tieng", "Sound Effects"]]
var story: Node3D; var was := false; var root := PanelContainer.new(); var bars := {}; var tells := {}; var page: VBoxContainer; var tabs := VBoxContainer.new(); var leaves := {}; var on := ""

func _init() -> void: layer = 9; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS

func begin(s: Node3D = null) -> Settings:
	story = s; Sound.load_levels(); var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.add_theme_stylebox_override("panel", Frame.of("khung", 215.0, Vector2(46, 42))); add_child(root); var rows := VBoxContainer.new(); rows.add_theme_constant_override("separation", 16); root.add_child(rows)
	var top := HBoxContainer.new(); rows.add_child(top); var t := Frame.title(Label.new(), 34); t.text = "Settings"; t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(t); top.add_child(_button("Close  (Esc)", close))
	var both := HBoxContainer.new(); both.add_theme_constant_override("separation", 26); rows.add_child(both)
	tabs.custom_minimum_size.x = 170; tabs.add_theme_constant_override("separation", 8); both.add_child(tabs); var hold := VBoxContainer.new(); hold.custom_minimum_size = Vector2(620, 300); both.add_child(hold)
	for n in TABS: hold.add_child(_leaf(n))
	page = leaves.Audio; for q in AUDIO: _bar(q[0], q[1])
	leaves.Gameplay.add_child(Grade.choice(func(b: Button, _c: Color):      # how hard it is: the same four as on the first screen (grade.gd)
		for q in [["normal", "nut"], ["hover", "nut_re"], ["pressed", "nut_chinh"], ["hover_pressed", "nut_chinh"], ["focus", "nut"]]: b.add_theme_stylebox_override(q[0], Frame.of(q[1], 24.0, Vector2(8, 6)))
		b.focus_mode = Control.FOCUS_NONE)); leaves.Gameplay.add_child(_label("A new difficulty takes hold on the next map you enter.", 16, Color(1, 1, 1, 0.55)))
	for n in TABS: if leaves[n].get_child_count() == 1: leaves[n].add_child(_label("Coming soon", 19, Color(1, 1, 1, 0.45)))
	turn("Audio")
	if s: _cog.call_deferred()
	return self

func _cog() -> void:      # on a layer of its own, for this one is only seen while it is open
	var c := Cog.new(); var l := CanvasLayer.new(); l.layer = 2; l.name = "banh_rang"; story.add_child(l); l.add_child(c); c.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); c.offset_left = -282; c.offset_right = -236; c.offset_top = 22; c.offset_bottom = 68; c.pressed.connect(open); story.hud.visibility_changed.connect(func(): l.visible = story.hud.visible)

func _leaf(n: String) -> VBoxContainer: var v := VBoxContainer.new(); v.name = n; v.add_theme_constant_override("separation", 18); v.add_child(Frame.title(_label(n, 26), 26)); leaves[n] = v; return v
func turn(n: String) -> void:
	on = n; for k in leaves: leaves[k].visible = k == n
	for c in tabs.get_children(): tabs.remove_child(c); c.queue_free()
	for k in TABS: var b := _button(k, turn.bind(k), k == n); b.name = k; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; tabs.add_child(b)

func open() -> void:
	if visible or story and (story.hero.down or story.hero.busy): return
	Sound.flat("nut"); visible = true; for bus in bars: bars[bus].set_value_no_signal(Sound.level[bus]); _tell(bus)
	if story: story.hero.busy = true; get_tree().paused = true
	root.reset_size(); root.position = (root.get_viewport_rect().size - root.get_combined_minimum_size()) * 0.5
func close() -> void:
	Sound.flat("nut"); visible = false; if story: story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_F10, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()

func set_(bus: String, x: float) -> void:
	Sound.put_level(bus, x); _tell(bus); if bus == "Tieng": Sound.put_level("Loi", x)
func _tell(bus: String) -> void: tells[bus].text = "%d%%" % roundi(Sound.level[bus] * 100)

func _bar(bus: String, name_: String) -> void:      # name, less, the bar, more, how much
	var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); page.add_child(r); var l := _label(name_, 21); l.custom_minimum_size.x = 170; r.add_child(l)
	var s := HSlider.new(); s.name = bus; s.max_value = 1.0; s.step = 0.05; s.value = Sound.level[bus]; s.focus_mode = Control.FOCUS_NONE; s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; s.custom_minimum_size.y = 30; bars[bus] = s
	for q in [["slider", Color(0, 0, 0, 0.6), Color("7a5c30")], ["grabber_area", Color("b48c4c"), Color("7a5c30")], ["grabber_area_highlight", Color("d8b068"), Color("7a5c30")]]: var f := StyleBoxFlat.new(); f.bg_color = q[1]; f.border_color = q[2]; f.set_border_width_all(1); f.set_corner_radius_all(5); f.content_margin_top = 5; f.content_margin_bottom = 5; s.add_theme_stylebox_override(q[0], f)
	r.add_child(_step(s, "−", -0.05)); r.add_child(s); r.add_child(_step(s, "+", 0.05)); var n := _label("", 19, Color("d8b45a")); n.custom_minimum_size.x = 62; n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; r.add_child(n); tells[bus] = n; _tell(bus)
	s.value_changed.connect(func(x: float): set_(bus, x)); if bus == "Tieng": s.drag_ended.connect(func(_c): Sound.flat("nhat"))      # one hears how loud it is now
func _step(s: HSlider, t: String, by: float) -> Button: var b := _button(t, func(): s.value += by); b.custom_minimum_size.x = 44; return b
func _label(t: String, size: int, col := Color("e8e0d0")) -> Label: var l := Label.new(); l.text = t; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); return l
func _button(t: String, f: Callable, on := false) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.add_theme_font_size_override("font_size", 19); var n := "nut_chinh" if on else "nut"
	for q in [["normal", n], ["hover", n + "_re" if on else "nut_re"], ["pressed", "nut_an"]]: b.add_theme_stylebox_override(q[0], Frame.of(q[1], 24.0, Vector2(14, 7)))
	b.add_theme_color_override("font_color", Color("fff2d0") if on else Color("e0d2b8")); b.add_theme_color_override("font_hover_color", Color("fff6dc")); b.pressed.connect(f); b.pressed.connect(func(): Sound.flat("nut")); return b
