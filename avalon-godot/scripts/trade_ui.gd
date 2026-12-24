class_name TradeUi
extends CanvasLayer
## The smith's anvil and the healer's kettle (F beside them). Left what he has or what can be brewed, right the chosen one: how likely it holds, what it gains, what it costs.

const INK := Color("e8e0d0"); const DIM := Color(1, 1, 1, 0.6); const GOOD := Color("a8e89a"); const BAD := Color("f09080")
var story: Node3D; var bag: Bag; var root := Panel.new(); var title := Label.new(); var left := GridContainer.new(); var right := VBoxContainer.new(); var purse := HFlowContainer.new(); var what := "ren"; var bell := -1; var smith := true; var pick := 0; var brew_ := "vp-thuoc_mau"; var help := ""; var ore := ""; var word := ""; var word_col := INK; var ui: BagUi; var wall: TextureRect

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS

func begin(s: Node3D) -> TradeUi:
	story = s; ui = s.pack; var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.set_anchors_preset(Control.PRESET_CENTER); root.offset_left = -640; root.offset_right = 640; root.offset_top = -380; root.offset_bottom = 380; add_child(root); wall = Frame.window(root, "ren", 1280)
	title = Frame.title(ui._label(""), 25); title.position = Vector2(390, -13); title.size = Vector2(500, 44); title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; root.add_child(title)
	for q in [[Vector2(38, 46), Vector2(556, 584)], [Vector2(38, 640), Vector2(556, 86)], [Vector2(604, 46), Vector2(638, 680)]]: root.add_child(Frame.field(q[0], q[1]))
	var x := ui._button("Đóng  (F)", close); x.position = Vector2(1130, 56); x.z_index = 1; root.add_child(x)
	var sc := ScrollContainer.new(); sc.position = Vector2(49, 56); sc.size = Vector2(536, 564); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; root.add_child(sc); left.add_theme_constant_override("h_separation", 7); left.add_theme_constant_override("v_separation", 7); var room := MarginContainer.new(); for m in ["left", "right", "top", "bottom"]: room.add_theme_constant_override("margin_" + m, 9)
	sc.add_child(room); room.add_child(left)
	purse.position = Vector2(49, 646); purse.size = Vector2(538, 74); purse.add_theme_constant_override("h_separation", 3); purse.add_theme_constant_override("v_separation", 2); root.add_child(purse); right.position = Vector2(625, 60); right.size = Vector2(598, 654); right.add_theme_constant_override("separation", 5); root.add_child(right); x.move_to_front(); return self      # above what lies over it, or the click never reaches it

func open(what_: String, bell_ := -1) -> void:      # ren: the anvil, thuoc: the kettle, trai: a campfire, with the bell that hangs there
	if story.hero.down or story.hero.busy: return
	what = what_; bell = bell_; smith = what == "ren"; if not brew_ in _list(): brew_ = _list()[0]
	bag = story.hero.bag; word = ""; help = ""; ore = ""; pick = bag.worn.get("vk", 0) if not bag.things.is_empty() else -1; Sound.flat("nut"); visible = true; story.hero.busy = true; get_tree().paused = true; fill()
func close() -> void: Sound.flat("nut"); visible = false; story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_F, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()

func _pic(id: String, size: float) -> TextureRect: var r := TextureRect.new(); r.texture = Items.picture(id); r.custom_minimum_size = Vector2(size, size); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; return r
func _row(kids: Array, gap := 10) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", gap); for k in kids: h.add_child(k)
	return h

func fill() -> void:
	for n in [left, right, purse]: ui._clear(n)
	wall.texture = Frame.art(what); title.text = "Thợ rèn · Nâng cấp trang bị" if smith else "Bào chế thuốc" if what == "thuoc" else "Lửa trại · Nghỉ chân, nấu nướng"
	var shown: Array = ["vp-dong_vang", "vp-manh_chuong", "vp-quang_sao", "vp-dau_toi", "vp-da_may", "vp-an_tho"] if smith else ["vp-dong_vang", "vp-thao_duoc", "vp-nam_dem", "vp-noc_nhen", "vp-mat_ong", "vp-thit", "vp-ca", "vp-cu_rung"] if what == "trai" else ["vp-dong_vang", "vp-thao_duoc", "vp-nam_dem", "vp-hoa_suong", "vp-mat_ong", "vp-re_son", "vp-tro_lua", "vp-vo_soi", "vp-long_gio", "vp-noc_nhen", "vp-mat_qua"] + range(1, 11).map(func(i): return "vp-co_%02d" % i).filter(func(k): return bag.count(k) > 0)
	for k in shown: var side := 70.0 if shown.size() <= 7 else 56.0 if shown.size() <= 9 else 36.0; var v := ui._framed(k, side, "", bag.count(k) > 0); ui._count(v, str(bag.count(k)), side, 15 if side > 40 else 12); v.tooltip_text = "%s\n%s" % [Items.name_of(k), Items.GOODS[k][2]]; v.mouse_filter = Control.MOUSE_FILTER_STOP; purse.add_child(v)
	if smith: _things(); _anvil()
	else: _recipes(); _kettle()

func _things() -> void:
	left.columns = 6; var l := range(bag.things.size()); l.sort_custom(func(a, b): var x := bag.is_worn(a); var y := bag.is_worn(b); return x if x != y else Items.rank(bag.things[a].id) > Items.rank(bag.things[b].id) if Items.rank(bag.things[a].id) != Items.rank(bag.things[b].id) else a < b)
	ui.bag = bag; var was := ui.pick; ui.pick = pick
	for i in l: var b := ui._cell(i); ui._paint(b, i); b.pressed.connect(func(): pick = i; word = ""; Sound.flat("nut"); fill()); left.add_child(b)
	for k in maxi(0, 36 - l.size()): var b := ui._cell(-1); ui._paint(b, -1); b.disabled = true; left.add_child(b)
	ui.pick = was

func _anvil() -> void:
	if pick < 0 or pick >= bag.things.size(): return
	var t: Dictionary = bag.things[pick]; var f: int = t.forge; var c := Items.col(t.id); var top := f >= Craft.TOP; if not top and (ore == "" or bag.count(ore) < Craft.FEE[f][0]): ore = bag.ore_for(pick)
	if help and bag.count(help) == 0: help = ""
	right.add_child(_row([ui._framed(t.id, 96), Frame.title(ui._label("%s +%d%s" % [Items.name_of(t.id), f, "" if top else "  →  +%d" % (f + 1)], 25, c, 370), 28, c)], 16))
	var steps := HBoxContainer.new(); steps.add_theme_constant_override("separation", 3); right.add_child(steps)      # the whole ladder, with the chance of every rung
	for i in Craft.TOP:
		var p := PanelContainer.new(); var done := i < f; var now := i == f; p.add_theme_stylebox_override("panel", Frame.cell(3 if done else -1 if now else -2, "o_chon" if now else "", 57)); p.custom_minimum_size = Vector2(57, 57)
		var l := ui._label("+%d\n%s" % [i + 1, "xong" if done else Craft.pct(Craft.chance(t, ore, help) if now else Craft.CHANCE[i])], 14, Color("ffe6b0") if done or now else Color("c8a8ff") if i + 1 >= Craft.EXTRA_FROM else DIM); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; p.add_child(l); steps.add_child(p)
	if not top:
		var q := Craft.chance(t, ore, help); var why := ["gốc %s" % Craft.pct(Craft.CHANCE[f])]; if Craft.ORES[ore] > 0: why.append("+%s %s" % [Craft.pct(Craft.ORES[ore]), Items.name_of(ore).to_lower()])
		if help: why.append("+%s %s" % [Craft.pct(Craft.HELPS[help]), Items.name_of(help).to_lower()])
		if Craft.pity(t) > 0: why.append("+%s bù %d lần hụt" % [Craft.pct(Craft.pity(t)), int(t.luck)])
		right.add_child(ui._label("Tỉ lệ thành công: %s" % Craft.pct(q), 24, GOOD if q >= 60 else Color("ffd070") if q >= 15 else BAD, 598)); right.add_child(ui._label(", ".join(why), 15, DIM, 598))
	var a := Items.gives(t.id, f, t.get("extra", [])); var b := Items.gives(t.id, f + 1, t.get("extra", [])) if not top else a; var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 30); right.add_child(g); var keys := a.keys(); for k in b: if not k in keys: keys.append(k)
	for k in keys:
		var x := float(a.get(k, 0)); var y := float(b.get(k, 0)); if x == 0 and y == 0: continue
		g.add_child(ui._label(Items.GIVES[k], 18, DIM)); g.add_child(ui._label((Craft.num(x) if absf(y - x) < 0.05 else "%s  →  %s   (%s)" % [Craft.num(x), Craft.num(y), Craft.num(y - x)]) if k == "mau" else (Craft.num(x) + "%" if absf(y - x) < 0.05 else "%s%%  →  %s%%   (%s%%)" % [Craft.num(x), Craft.num(y), Craft.num(y - x)]), 18, INK if absf(y - x) < 0.05 else GOOD))
	var more := GridContainer.new(); more.columns = 2; more.add_theme_constant_override("h_separation", 26); right.add_child(more)
	for i in 4:      # the four gifts that wake from +7 on
		var e: Array = t.get("extra", []); var n: int = Craft.EXTRA_FROM + i; more.add_child(ui._label("Chỉ số phụ +%d:  %s" % [n, Craft.tell(e[i][0], e[i][1]) if i < e.size() else "chưa mở" if f < n else "không có"], 17, Color("d8b8ff") if i < e.size() else Color(1, 1, 1, 0.38)))
	if top: right.add_child(ui._label("Đã rèn đến cấp cao nhất.", 20, Color("ffd890"))); _say(); return
	_choice(f); var h := _fee(Craft.fee(f, ore)); var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(v); var go := ui._button("Đập lên +%d" % (f + 1), strike_, true, not bag.can_forge(pick, ore, help)); go.add_theme_font_size_override("font_size", 21); go.custom_minimum_size = Vector2(170, 50); go.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; v.add_child(go)
	var tell := ui._label("Hụt: mất nguyên liệu, giữ cấp.", 14, DIM); tell.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(tell)
	_say()

## Which ore goes into the fire, and what is laid beside it: each square tells what it adds.
func _choice(f: int) -> void:
	var line := func(name_: String, all: Dictionary, chosen: String, need: int, take: Callable) -> void:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 5); right.add_child(h); var l := ui._label(name_, 15, DIM); l.custom_minimum_size.x = 56; h.add_child(l)
		for k in all:
			var have := bag.count(k) >= need; var b := ui._button("", take.bind(k), false, not have); var fr := Items.rank(k); for q in [["normal", Frame.cell(fr, "o_chon" if k == chosen else "", 48)], ["hover", Frame.cell(fr, "o_chon" if k == chosen else "o_re", 48)], ["pressed", Frame.cell(fr, "o_chon", 48)], ["disabled", Frame.cell(-2, "", 48)]]: b.add_theme_stylebox_override(q[0], q[1])
			var cl := VBoxContainer.new(); cl.add_theme_constant_override("separation", 0); h.add_child(cl); cl.add_child(b); b.custom_minimum_size = Vector2(48, 48); b.tooltip_text = "%s (có %d)\n%s" % [Items.name_of(k), bag.count(k), Items.GOODS[k][2]]; ui._icon(b, k, 48, 1.0 if have else 0.3)
			var m := ui._label("+" + Craft.pct(all[k]), 13, INK if have else Color(1, 1, 1, 0.3)); m.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cl.add_child(m)
	line.call("Quặng", Craft.ORES, ore, Craft.FEE[f][0], func(k): ore = k; fill()); line.call("Trợ lực", Craft.HELPS, help, 1, func(k): help = "" if help == k else k; fill())

func _fee(fee: Dictionary) -> HBoxContainer:
	right.add_child(Frame.rule(598))
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); right.add_child(h)
	for k in fee: var v := VBoxContainer.new(); var p: Panel = ui._framed(k, 62, "", bag.count(k) >= fee[k]); p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; v.add_child(p); var l := ui._label("%s\n%d / %d" % [Items.name_of(k), bag.count(k), fee[k]], 14, GOOD if bag.count(k) >= fee[k] else BAD); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(l); h.add_child(v)
	return h
func _say() -> void: if word: right.add_child(ui._label(word, 22, word_col, 598))

func strike_() -> void:
	var t: Dictionary = bag.things[pick]; var n := bag.forge(pick, ore, help)
	if n < 0: return
	if n == 1: Sound.flat("ren"); word = "Thành công! %s +%d%s" % [Items.name_of(t.id), t.forge, ".  Mở chỉ số phụ: " + Craft.tell(t.extra[-1][0], t.extra[-1][1]) if t.forge >= Craft.EXTRA_FROM else ""]; word_col = Color("ffe08a")
	else: Sound.flat("khoa"); word = "Đập hụt. Cấp vẫn giữ nguyên, tỉ lệ lần sau: %s." % Craft.pct(Craft.chance(t, ore, help)); word_col = BAD
	fill()

func _list() -> Array: return Craft.SIMPLE + Craft.MEALS.keys() if what == "trai" else Craft.BREW.keys()
func _recipes() -> void:
	left.columns = 1
	if what == "trai" and bell >= 0: var on: bool = story.trade.last == bell; var s := ui._button("Điểm hồi sinh này đã lưu" if on else "Lưu điểm hồi sinh ở đây", func(): story.trade.bind(bell); word = "Đã lưu. Nếu gục xuống, Cai sẽ tỉnh lại ở đây."; word_col = Color("ffe08a"); fill(), not on, on); s.custom_minimum_size = Vector2(510, 58); left.add_child(s)
	for id in _list():
		var open_ := bag.knows(id); var b := ui._tile(func(): brew_ = id; word = ""; fill(), id == brew_); b.custom_minimum_size = Vector2(510, 66); var p: Panel = ui._framed(id, 52, "o_chon" if id == brew_ else "", open_); p.position = Vector2(9, 7); b.add_child(p); if not open_: b.disabled = true
		var l := ui._label(Items.name_of(id) if Craft.MEALS.has(id) else "%s  (có %d)" % [Items.name_of(id), bag.count(id)], 18, Items.col(id) if open_ and bag.can_brew(id) else DIM); l.position = Vector2(74, 8); b.add_child(l); var m := ui._label(Craft.does(id) if open_ else "Lái buôn ở hồi %d mới biết công thức này." % Craft.learnt(id), 14, DIM); m.size.x = 424; m.clip_text = true; m.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; m.position = Vector2(74, 35); b.add_child(m); left.add_child(b)

func _kettle() -> void:
	var id := brew_; right.add_child(_row([ui._framed(id, 116), Frame.title(ui._label(Items.name_of(id), 27, Items.col(id), 370), 31, Items.col(id))], 18)); right.add_child(Frame.rule(598)); right.add_child(ui._label(Craft.does(id), 19, INK, 598)); var at := Craft.BELT.find(id); var meal := Craft.MEALS.has(id); right.add_child(ui._label("Nấu xong ăn ngay bên lửa." if meal else "Đặt lên đe ở thợ rèn." if Craft.HELPS.has(id) else "Uống bằng phím %s." % ("8" if Craft.ELIXIR.has(id) else "H" if at < 0 else str(at + 1)), 17, DIM)); _fee(Craft.needs(id))
	if meal: right.add_child(_row([ui._button("Nấu và ăn", _cook.bind(1), true, not bag.can_brew(id))])); _say(); return
	var most := 99; for k in Craft.needs(id): most = mini(most, bag.count(k) / int(Craft.needs(id)[k]))
	right.add_child(_row([ui._button("Bào chế 1", _cook.bind(1), true, most < 1), ui._button("Bào chế hết (%d)" % most, _cook.bind(most), false, most < 2)])); _say()
func _cook(n: int) -> void:
	var made := 0; for i in n: made += int(bag.brew(brew_))
	if made and Craft.MEALS.has(brew_): story.hero.eat(brew_); Sound.flat("cap"); word = "Ngon. " + Craft.does(brew_); word_col = Color("ffe08a"); fill(); return
	if made: Sound.flat("bao"); word = "Được %d %s." % [made, Items.name_of(brew_).to_lower()]; word_col = Color("ffe08a"); fill()
