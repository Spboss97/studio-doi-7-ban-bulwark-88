class_name TradeUi
extends CanvasLayer
## The smith's anvil and the healer's kettle (F beside them). Left what he has or what can be brewed, right the chosen one: how likely it holds, what it gains, what it costs.

const INK := Color("e8e0d0"); const DIM := Color(1, 1, 1, 0.6); const GOOD := Color("a8e89a"); const BAD := Color("f09080")
var story: Node3D; var bag: Bag; var root := Panel.new(); var title := Label.new(); var left := GridContainer.new(); var right := VBoxContainer.new(); var purse := HBoxContainer.new(); var what := "ren"; var bell := -1; var smith := true; var pick := 0; var brew_ := "vp-thuoc_mau"; var stone := false; var word := ""; var word_col := INK; var ui: BagUi

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS

func begin(s: Node3D) -> TradeUi:
	story = s; ui = s.pack; var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.set_anchors_preset(Control.PRESET_CENTER); root.offset_left = -640; root.offset_right = 640; root.offset_top = -380; root.offset_bottom = 380; root.add_theme_stylebox_override("panel", ui._box(BagUi.INK, Color("8a6a38"), 2, 20)); add_child(root)
	title = ui._label("", 28, Color("f2e2c0")); title.position = Vector2(28, 16); root.add_child(title); var x := ui._button("Đóng  (F)", close); x.position = Vector2(1140, 16); root.add_child(x)
	var sc := ScrollContainer.new(); sc.position = Vector2(28, 76); sc.size = Vector2(530, 590); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; root.add_child(sc); left.add_theme_constant_override("h_separation", 8); left.add_theme_constant_override("v_separation", 8); sc.add_child(left)
	purse.position = Vector2(28, 690); purse.add_theme_constant_override("separation", 14); root.add_child(purse); right.position = Vector2(600, 72); right.size = Vector2(650, 660); right.add_theme_constant_override("separation", 7); root.add_child(right); return self

func open(what_: String, bell_ := -1) -> void:      # ren: the anvil, thuoc: the kettle, trai: a campfire, with the bell that hangs there
	if story.hero.down or story.hero.busy: return
	what = what_; bell = bell_; smith = what == "ren"; if not brew_ in _list(): brew_ = _list()[0]
	bag = story.hero.bag; word = ""; stone = false; pick = bag.worn.get("vk", 0) if not bag.things.is_empty() else -1; Sound.flat("nut"); visible = true; story.hero.busy = true; get_tree().paused = true; fill()
func close() -> void: Sound.flat("nut"); visible = false; story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_F, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()

func _pic(id: String, size: float) -> TextureRect: var r := TextureRect.new(); r.texture = Items.picture(id); r.custom_minimum_size = Vector2(size, size); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; return r
func _row(kids: Array, gap := 10) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", gap); for k in kids: h.add_child(k)
	return h

func fill() -> void:
	for n in [left, right, purse]: ui._clear(n)
	title.text = "Thợ rèn · Nâng cấp trang bị" if smith else "Lái buôn · Bào chế thuốc" if what == "thuoc" else "Lửa trại · Nghỉ chân, nấu nướng"
	var shown: Array = ["vp-dong_vang", "vp-manh_chuong", "vp-quang_sao", "vp-da_may"] + range(1, 11).map(func(i): return "vp-qu_%02d" % i) if smith else ["vp-dong_vang", "vp-thao_duoc", "vp-nam_dem", "vp-noc_nhen", "vp-mat_ong", "vp-thit", "vp-ca", "vp-cu_rung"] if what == "trai" else ["vp-dong_vang", "vp-thao_duoc", "vp-nam_dem", "vp-hoa_suong", "vp-mat_ong", "vp-re_son", "vp-tro_lua", "vp-vo_soi", "vp-long_gio", "vp-noc_nhen", "vp-mat_qua"] + range(1, 11).map(func(i): return "vp-co_%02d" % i).filter(func(k): return bag.count(k) > 0)
	for k in shown: var v := _row([_pic(k, 36), ui._label(str(bag.count(k)), 16, Items.col(k) if bag.count(k) else DIM)], 4); v.tooltip_text = "%s\n%s" % [Items.name_of(k), Items.GOODS[k][2]]; v.mouse_filter = Control.MOUSE_FILTER_STOP; purse.add_child(v)
	if smith: _things(); _anvil()
	else: _recipes(); _kettle()

func _things() -> void:
	left.columns = 6; var l := range(bag.things.size()); l.sort_custom(func(a, b): var x := bag.is_worn(a); var y := bag.is_worn(b); return x if x != y else Items.rank(bag.things[a].id) > Items.rank(bag.things[b].id) if Items.rank(bag.things[a].id) != Items.rank(bag.things[b].id) else a < b)
	ui.bag = bag; var was := ui.pick; ui.pick = pick
	for i in l: var b := ui._cell(i); ui._paint(b, i); b.pressed.connect(func(): pick = i; word = ""; Sound.flat("nut"); fill()); left.add_child(b)
	ui.pick = was

func _anvil() -> void:
	if pick < 0 or pick >= bag.things.size(): return
	var t: Dictionary = bag.things[pick]; var f: int = t.forge; var c := Items.col(t.id); var top := f >= Craft.TOP
	right.add_child(_row([_pic(t.id, 92), ui._label("%s +%d%s" % [Items.name_of(t.id), f, "" if top else "  →  +%d" % (f + 1)], 25, c, 520)]))
	var steps := HBoxContainer.new(); steps.add_theme_constant_override("separation", 5); right.add_child(steps)      # the whole ladder, with the chance of every rung
	for i in Craft.TOP:
		var p := PanelContainer.new(); var done := i < f; var now := i == f; p.add_theme_stylebox_override("panel", ui._box(Color("7a5424") if done else Color("3a3020") if now else Color(0.10, 0.105, 0.115), Color("ffd890") if now else Color(1, 1, 1, 0.12), 1, 4)); p.custom_minimum_size = Vector2(59, 50)
		var l := ui._label("+%d\n%s" % [i + 1, "xong" if done else "%d%%" % (Craft.chance(t, stone) if now else Craft.CHANCE[i])], 14, Color("ffe6b0") if done or now else Color("c8a8ff") if i + 1 >= Craft.EXTRA_FROM else DIM); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; p.add_child(l); steps.add_child(p)
	if not top:
		var q := Craft.chance(t, stone); var why := []; if int(t.get("luck", 0)): why.append("+%d%% bù %d lần hụt" % [Craft.PITY * int(t.luck), int(t.luck)])
		if stone: why.append("+%d%% đá may mắn" % Craft.CHARM)
		right.add_child(ui._label("Tỉ lệ thành công: %d%%%s" % [q, "   (gồm " + ", ".join(why) + ")" if why else ""], 23, GOOD if q >= 75 else Color("ffd070") if q >= 40 else BAD, 640))
	var a := Items.gives(t.id, f, t.get("extra", [])); var b := Items.gives(t.id, f + 1, t.get("extra", [])) if not top else a; var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 30); right.add_child(g); var keys := a.keys(); for k in b: if not k in keys: keys.append(k)
	for k in keys:
		var x := float(a.get(k, 0)); var y := float(b.get(k, 0)); if x == 0 and y == 0: continue
		g.add_child(ui._label(Items.GIVES[k], 18, DIM)); g.add_child(ui._label((Craft.num(x) if absf(y - x) < 0.05 else "%s  →  %s   (%s)" % [Craft.num(x), Craft.num(y), Craft.num(y - x)]) if k == "mau" else (Craft.num(x) + "%" if absf(y - x) < 0.05 else "%s%%  →  %s%%   (%s%%)" % [Craft.num(x), Craft.num(y), Craft.num(y - x)]), 18, INK if absf(y - x) < 0.05 else GOOD))
	for i in 4:      # the four gifts that wake from +7 on
		var e: Array = t.get("extra", []); var n: int = Craft.EXTRA_FROM + i; right.add_child(ui._label("Chỉ số phụ +%d:  %s" % [n, Craft.tell(e[i][0], e[i][1]) if i < e.size() else "chưa mở" if f < n else "không có"], 17, Color("d8b8ff") if i < e.size() else Color(1, 1, 1, 0.38)))
	if top: right.add_child(ui._label("Đã rèn đến cấp cao nhất.", 20, Color("ffd890"))); _say(); return
	_fee(Craft.FEE[f]); var h := _row([ui._button("Đập lên +%d" % (f + 1), strike_, true, not bag.can_forge(pick, stone))]); right.add_child(h)
	if bag.count("vp-da_may"): h.add_child(ui._button(("Bỏ đá may mắn" if stone else "Đặt đá may mắn (+%d%%)" % Craft.CHARM), func(): stone = not stone; fill(), stone))
	if Craft.chance(t, stone) < 100: right.add_child(ui._label("Đập hụt: mất nguyên liệu, giữ nguyên cấp, lần sau thêm %d%%." % Craft.PITY, 15, DIM))
	_say()

func _fee(fee: Dictionary) -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); right.add_child(h)
	for k in fee: var v := VBoxContainer.new(); var p := _pic(k, 50); v.add_child(p); var l := ui._label("%s\n%d / %d" % [Items.name_of(k), bag.count(k), fee[k]], 14, GOOD if bag.count(k) >= fee[k] else BAD); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l); h.add_child(v)
func _say() -> void: if word: right.add_child(ui._label(word, 22, word_col, 640))

func strike_() -> void:
	var t: Dictionary = bag.things[pick]; var n := bag.forge(pick, stone)
	if n < 0: return
	if stone and bag.count("vp-da_may") == 0: stone = false
	if n == 1: Sound.flat("ren"); word = "Thành công! %s +%d%s" % [Items.name_of(t.id), t.forge, ".  Mở chỉ số phụ: " + Craft.tell(t.extra[-1][0], t.extra[-1][1]) if t.forge >= Craft.EXTRA_FROM else ""]; word_col = Color("ffe08a")
	else: Sound.flat("khoa"); word = "Đập hụt. Cấp vẫn giữ nguyên, lần sau dễ hơn %d%%." % Craft.PITY; word_col = BAD
	fill()

func _list() -> Array: return Craft.SIMPLE + Craft.MEALS.keys() if what == "trai" else Craft.BREW.keys()
func _recipes() -> void:
	left.columns = 1
	if what == "trai" and bell >= 0: var on: bool = story.trade.last == bell; var s := ui._button("Điểm hồi sinh này đã lưu" if on else "Lưu điểm hồi sinh ở đây", func(): story.trade.bind(bell); word = "Đã lưu. Nếu gục xuống, Cai sẽ tỉnh lại ở đây."; word_col = Color("ffe08a"); fill(), not on, on); s.custom_minimum_size = Vector2(510, 58); left.add_child(s)
	for id in _list():
		var b := ui._button("", func(): brew_ = id; word = ""; fill(), id == brew_); b.custom_minimum_size = Vector2(510, 58); var p := _pic(id, 46); p.position = Vector2(8, 6); p.size = Vector2(46, 46); b.add_child(p)
		var open_ := bag.knows(id); if not open_: b.disabled = true
		var l := ui._label(Items.name_of(id) if Craft.MEALS.has(id) else "%s  (có %d)" % [Items.name_of(id), bag.count(id)], 18, Items.col(id) if open_ and bag.can_brew(id) else DIM); l.position = Vector2(66, 6); b.add_child(l); var m := ui._label(Craft.does(id) if open_ else "Lái buôn ở hồi %d mới biết công thức này." % Craft.learnt(id), 14, DIM, 436); m.position = Vector2(66, 32); b.add_child(m); left.add_child(b)

func _kettle() -> void:
	var id := brew_; right.add_child(_row([_pic(id, 110), ui._label(Items.name_of(id), 27, Items.col(id), 500)])); right.add_child(ui._label(Craft.does(id), 19, INK, 640)); var at := Craft.BELT.find(id); var meal := Craft.MEALS.has(id); right.add_child(ui._label("Nấu xong ăn ngay bên lửa." if meal else "Uống bằng phím %s." % ("8" if Craft.ELIXIR.has(id) else "H" if at < 0 else str(at + 1)), 17, DIM)); _fee(Craft.needs(id))
	if meal: right.add_child(_row([ui._button("Nấu và ăn", _cook.bind(1), true, not bag.can_brew(id))])); _say(); return
	var most := 99; for k in Craft.needs(id): most = mini(most, bag.count(k) / int(Craft.needs(id)[k]))
	right.add_child(_row([ui._button("Bào chế 1", _cook.bind(1), true, most < 1), ui._button("Bào chế hết (%d)" % most, _cook.bind(most), false, most < 2)])); _say()
func _cook(n: int) -> void:
	var made := 0; for i in n: made += int(bag.brew(brew_))
	if made and Craft.MEALS.has(brew_): story.hero.eat(brew_); Sound.flat("cap"); word = "Ngon. " + Craft.does(brew_); word_col = Color("ffe08a"); fill(); return
	if made: Sound.flat("bao"); word = "Được %d %s." % [made, Items.name_of(brew_).to_lower()]; word_col = Color("ffe08a"); fill()
