extends Control
## The first screen: ten lands on the left, the ten maps of the chosen land on the right, each with its small picture.
const GOLD := Color("e3c27a"); const DARK := Color("12171a")
static var land := 0
var list := []; var grid := GridContainer.new(); var head := Label.new(); var tabs := []

func _ready() -> void:
	Names.begin()
	var args := Array(OS.get_cmdline_user_args())
	if args and args[0] == "menu": _picture.call_deferred(args[1], int(args[2]))   # menu FILE LAND: a picture of this screen, then into the first map by the button
	elif args and not "chu" in args: get_tree().change_scene_to_file.call_deferred("res://main.tscn"); return   # tests and pictures go straight to a map
	list = JSON.parse_string(FileAccess.get_file_as_string("res://maps/danh-sach.json")); set_anchors_preset(PRESET_FULL_RECT)
	var bg := ColorRect.new(); bg.color = DARK; bg.set_anchors_preset(PRESET_FULL_RECT); add_child(bg)
	var out := MarginContainer.new(); out.set_anchors_preset(PRESET_FULL_RECT); for s in ["left", "right", "top", "bottom"]: out.add_theme_constant_override("margin_" + s, 36)
	add_child(out); var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 34); out.add_child(row)
	var left := VBoxContainer.new(); left.custom_minimum_size.x = 300; left.add_theme_constant_override("separation", 1); row.add_child(left)
	var t := Label.new(); t.text = "AVALON"; t.add_theme_font_size_override("font_size", 52); t.add_theme_color_override("font_color", GOLD); left.add_child(t); var u := Label.new(); u.text = "10 vùng đất, 128 map"; u.modulate = Color(1, 1, 1, 0.6); u.add_theme_font_size_override("font_size", 18); left.add_child(u); var gap := Control.new(); gap.custom_minimum_size.y = 14; left.add_child(gap)
	var tale := Button.new(); tale.text = "Bắt đầu câu chuyện"; tale.tooltip_text = "Trận trước Hắc Thành, rồi tỉnh dậy ở Làng Chài Sóng Ru. Đồ và cấp đang có vẫn giữ nguyên."; tale.custom_minimum_size.y = 48; tale.add_theme_font_size_override("font_size", 23); _dress(tale, Color(GOLD, 0.12)); tale.pressed.connect(func(): Prologue.start(get_tree())); left.add_child(tale)
	for i in list.size():
		var b := Button.new(); b.text = "%d.  %s" % [i + 1, list[i].name]; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.toggle_mode = true; b.custom_minimum_size.y = 36; b.add_theme_font_size_override("font_size", 19); _dress(b, Color(1, 1, 1, 0.03)); b.pressed.connect(show_land.bind(i)); left.add_child(b); tabs.append(b)
	var fill := Control.new(); fill.size_flags_vertical = SIZE_EXPAND_FILL; left.add_child(fill); _loud(left); var low := HBoxContainer.new(); low.add_theme_constant_override("separation", 8); left.add_child(low); var songs := Button.new(); songs.name = "Nhac20"; songs.text = "Music"; songs.size_flags_horizontal = SIZE_EXPAND_FILL; songs.custom_minimum_size.y = 44; songs.add_theme_font_size_override("font_size", 19); _dress(songs, Color(1, 1, 1, 0.03)); songs.pressed.connect(show_songs); low.add_child(songs); var q := Button.new(); q.text = "Thoát"; q.add_theme_font_size_override("font_size", 19); q.custom_minimum_size.y = 44; _dress(q, Color(1, 1, 1, 0.03)); q.pressed.connect(func(): get_tree().quit()); q.size_flags_horizontal = SIZE_EXPAND_FILL; low.add_child(q)
	var right := VBoxContainer.new(); right.size_flags_horizontal = SIZE_EXPAND_FILL; right.add_theme_constant_override("separation", 18); row.add_child(right); head.add_theme_font_size_override("font_size", 32); right.add_child(head)
	var sc := ScrollContainer.new(); sc.size_flags_vertical = SIZE_EXPAND_FILL; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; right.add_child(sc); grid.columns = 4; grid.size_flags_horizontal = SIZE_EXPAND_FILL; grid.add_theme_constant_override("h_separation", 16); grid.add_theme_constant_override("v_separation", 16); sc.add_child(grid)
	show_land(land); Sound.menu()

func _loud(to: Control) -> void:      # how loud the music, the blows and the land are
	Sound.load_levels()
	for bus in Sound.BUSES:
		var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); to.add_child(r); var l := Label.new(); l.text = Sound.BUSES[bus]; l.custom_minimum_size.x = 84; l.add_theme_font_size_override("font_size", 17); l.modulate = Color(1, 1, 1, 0.75); r.add_child(l)
		var s := HSlider.new(); s.name = bus; s.max_value = 1.0; s.step = 0.05; s.value = Sound.level[bus]; s.size_flags_horizontal = SIZE_EXPAND_FILL; s.size_flags_vertical = SIZE_SHRINK_CENTER; s.custom_minimum_size.y = 24; r.add_child(s)
		var n := Label.new(); n.text = "%d" % roundi(s.value * 100); n.custom_minimum_size.x = 34; n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; n.add_theme_font_size_override("font_size", 15); n.modulate = Color(1, 1, 1, 0.55); r.add_child(n)
		s.value_changed.connect(func(x: float): Sound.put_level(bus, x); n.text = "%d" % roundi(x * 100)); if bus == "Tieng": s.drag_ended.connect(func(_c): Sound.flat("nhat"))

func _dress(b: Button, col: Color) -> void:
	b.pressed.connect(func(): Sound.flat("nut"))
	for st in [["normal", col, Color(1, 1, 1, 0.10)], ["hover", Color(GOLD, 0.14), GOLD], ["pressed", Color(GOLD, 0.22), GOLD], ["hover_pressed", Color(GOLD, 0.26), GOLD], ["focus", Color(0, 0, 0, 0), GOLD]]:
		var s := StyleBoxFlat.new(); s.bg_color = st[1]; s.border_color = st[2]; s.set_border_width_all(1); s.set_corner_radius_all(6); s.set_content_margin_all(10); b.add_theme_stylebox_override(st[0], s)

func show_land(i: int) -> void:
	land = i; head.text = "Chương %d · %s" % [i + 1, list[i].name]
	for k in tabs.size(): tabs[k].set_pressed_no_signal(k == i)
	for c in grid.get_children(): c.queue_free()
	grid.columns = 4; var row := Land.row_of(i + 1, list[i].maps)
	var number := i * 10      # the hundred are counted through, as in Thu-tu-map.html
	for m: Dictionary in row:
		var k := -1; if not m.has("what"): number += 1; k = (number - 1) % 10
		var b := Button.new(); b.custom_minimum_size = Vector2(0, 208); b.size_flags_horizontal = SIZE_EXPAND_FILL; b.clip_contents = true; _dress(b, Color(1, 1, 1, 0.04)); b.pressed.connect(play.bind(m.key)); grid.add_child(b)
		var box := VBoxContainer.new(); box.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 8); box.mouse_filter = MOUSE_FILTER_IGNORE; b.add_child(box)
		var pic := TextureRect.new(); pic.texture = small(m.key); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; pic.size_flags_vertical = SIZE_EXPAND_FILL; pic.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(pic)
		var t := Label.new(); t.text = m.name if k < 0 else "%d. %s" % [number, m.name]; t.add_theme_font_size_override("font_size", 18); t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; t.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(t)
		var kind := Label.new(); kind.text = (String(m.what) if k < 0 else "Trại" if k == 0 else "Sân trùm" if k == 9 else "Bãi săn") + "  ·  " + Heaven.brief(m.key); b.tooltip_text = Heaven.of(m.key).get("y", ""); kind.add_theme_font_size_override("font_size", 14); kind.modulate = GOLD if k in [-1, 0, 9] else Color(1, 1, 1, 0.55); kind.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(kind)
	_hidden(i + 1)

func show_songs() -> void:      # all pieces of the game, to be listened to here
	head.text = "Music of the game  ·  press a piece to hear it"; for t in tabs: t.set_pressed_no_signal(false)
	for c in grid.get_children(): c.queue_free()
	grid.columns = 3
	for i in Songs.LIST.size():
		var q: Array = Songs.LIST[i]; var b := Button.new(); b.custom_minimum_size = Vector2(0, 78); b.size_flags_horizontal = SIZE_EXPAND_FILL; _dress(b, Color(1, 1, 1, 0.04)); grid.add_child(b)
		var box := VBoxContainer.new(); box.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 12); box.alignment = BoxContainer.ALIGNMENT_CENTER; box.mouse_filter = MOUSE_FILTER_IGNORE; b.add_child(box)
		var t := Label.new(); t.text = "%d. %s" % [i + 1, q[0]]; t.add_theme_font_size_override("font_size", 20); t.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(t)
		var u := Label.new(); u.text = "%s  ·  %s" % [q[2], q[1]]; u.add_theme_font_size_override("font_size", 14); u.modulate = Color(1, 1, 1, 0.6); u.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; u.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(u)
		var n := Songs.file(i + 1); b.disabled = not Sound.there(n); b.pressed.connect(_hear.bind(n, b))

func _hear(n: String, b: Button) -> void:
	Sound.listen(n); for c in grid.get_children(): c.modulate = Color.WHITE
	b.modulate = GOLD

func _hidden(n: int) -> void:      # the two hidden maps of this land: unknown until he has crept into them
	var found := Bag.load_().done
	for key: String in Hidden.of_chapter(n):
		var m: Dictionary = Hidden.all()[key]; var known := found.has(Hidden.mark(key)); var b := Button.new(); b.custom_minimum_size = Vector2(0, 208); b.size_flags_horizontal = SIZE_EXPAND_FILL; b.clip_contents = true; _dress(b, Color(0.35, 0.55, 0.75, 0.07)); b.disabled = not known; b.tooltip_text = Heaven.of(key).get("y", "") if known else m.hint; grid.add_child(b)
		var box := VBoxContainer.new(); box.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 8); box.mouse_filter = MOUSE_FILTER_IGNORE; b.add_child(box)
		if known: b.pressed.connect(play.bind(key)); var pic := TextureRect.new(); pic.texture = small(key); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; pic.size_flags_vertical = SIZE_EXPAND_FILL; pic.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(pic)
		else: var q := Label.new(); q.text = "?"; q.add_theme_font_size_override("font_size", 64); q.modulate = Color(1, 1, 1, 0.3); q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; q.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; q.size_flags_vertical = SIZE_EXPAND_FILL; box.add_child(q)
		var t := Label.new(); t.text = str(m.name) if known else "Chưa tìm ra"; t.add_theme_font_size_override("font_size", 18); t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; t.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(t)
		var kind := Label.new(); kind.text = ("Ẩn, " + ("có quái" if m.quai else "yên bình") + "  ·  " + Heaven.brief(key)) if known else "Map ẩn, giấu trong chương này"; kind.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; kind.add_theme_font_size_override("font_size", 14); kind.modulate = Color("9fd4f5"); kind.mouse_filter = MOUSE_FILTER_IGNORE; box.add_child(kind)

static func small(key: String) -> Texture2D:   # the pictures are kept as plain files, so that the export takes them as they are
	var f := "res://maps/nho/%s.thumb" % key
	if not FileAccess.file_exists(f): return null
	var im := Image.new(); return ImageTexture.create_from_image(im) if im.load_jpg_from_buffer(FileAccess.get_file_as_bytes(f)) == OK else null

func _picture(file: String, n: int) -> void:
	show_land(n - 1); for i in 20: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(file); print("menu: %d lands, %d maps shown" % [tabs.size(), grid.get_child_count()]); (grid.get_child(0) as Button).pressed.emit()

func play(key: String) -> void: Land.file = "res://maps/%s.json" % key; get_tree().change_scene_to_file("res://main.tscn")
