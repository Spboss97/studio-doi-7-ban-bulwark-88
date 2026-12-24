class_name BagUi
extends CanvasLayer
## The bag: Cai as he stands, the eight places on him, everything he has found, and what the chosen thing would change.

signal closed
const GOLD := Color("d8a858"); const INK := Color(0.065, 0.07, 0.08, 0.97)
const TABS := [["Tất cả", []], ["Vũ khí", ["vk"]], ["Khiên", ["khien"]], ["Giáp mũ", ["mu", "giap", "gang", "ung", "choang"]], ["Hộ phù", ["phu"]], ["Vật phẩm", ["-"]]]
var bag: Bag; var hero: Hero; var root := Panel.new(); var grid := GridContainer.new(); var slots := {}; var tabs := HBoxContainer.new(); var tab := 0; var pick := -1; var good := ""; var info := VBoxContainer.new(); var goods := HBoxContainer.new(); var stats := GridContainer.new(); var doll: Actor; var view := SubViewport.new(); var turn := 0.35; var gear_of := {}; var drag := false; var title := Label.new()

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS

func _box(c: Color, line := Color(0, 0, 0, 0), wide := 1, pad := 8) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = line; s.set_border_width_all(wide if line.a > 0 else 0); s.set_corner_radius_all(5); s.content_margin_left = pad; s.content_margin_right = pad; s.content_margin_top = pad * 0.6; s.content_margin_bottom = pad * 0.6; return s
func _label(t: String, size := 17, col := Color("e8e0d0"), wrap := 0) -> Label:
	var l := Label.new(); l.text = Called.fit(t); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = wrap
	return l
func _button(t: String, f: Callable, on := false, off_ := false) -> Button:
	var b := Button.new(); b.text = t; b.pressed.connect(func(): Sound.flat("nut")); b.focus_mode = Control.FOCUS_NONE; b.disabled = off_; b.add_theme_font_size_override("font_size", 17); var pad := Vector2(14, 7); var n := "nut_chinh" if on else "nut"
	for q in [["normal", n], ["hover", n + "_re" if on else "nut_re"], ["pressed", "nut_an"], ["disabled", "nut_tat"]]: b.add_theme_stylebox_override(q[0], Frame.of(q[1], 24.0, pad))
	b.add_theme_color_override("font_color", Color("fff2d0") if on else Color("e0d2b8")); b.add_theme_color_override("font_hover_color", Color("fff6dc")); b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.34)); b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.55)); b.add_theme_constant_override("outline_size", 3); b.pressed.connect(f); return b
## A row or a square to choose from: sunk, lit when it is the chosen one.
func _tile(f: Callable, on := false, off_ := false) -> Button:
	var b := _button("", f, false, off_); b.add_theme_stylebox_override("normal", Frame.of("nut_re" if on else "nut", 24.0)); b.add_theme_stylebox_override("disabled", Frame.of("nut_tat", 24.0)); return b
## A framed picture of a thing; count and what is written under it are the caller's.
func _framed(id: String, side: float, light := "", have := true) -> Panel:
	var p := Panel.new(); p.custom_minimum_size = Vector2(side, side); p.size = p.custom_minimum_size; p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_theme_stylebox_override("panel", Frame.cell(Items.rank(id) if have else -2, light, side)); _icon(p, id, side, 1.0 if have else 0.35); return p
func _icon(on: Control, id: String, side: float, a := 1.0) -> void: var r := TextureRect.new(); r.texture = Items.picture(id); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; var m := side * 0.12; r.position = Vector2(m, m); r.size = Vector2(side - 2 * m, side - 2 * m); r.modulate.a = a; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; on.add_child(r)
func _count(on: Control, t: String, side: float, size := 14, col := Color("fff0cc")) -> void: var l := _label(t, size, col); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.95)); l.add_theme_constant_override("outline_size", 5); l.position = Vector2(4, side - size * 1.45 - 3); l.size.x = side - 10; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; on.add_child(l)

func begin(h: Hero) -> BagUi:
	hero = h; bag = h.bag; var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim); root.size = Vector2(1480, 800); root.set_anchors_preset(Control.PRESET_CENTER); root.position = Vector2(-740, -400); root.offset_left = -740; root.offset_top = -400; root.offset_right = 740; root.offset_bottom = 400; add_child(root); Frame.window(root, "tui", 1480)
	title = Frame.title(_label(""), 25); title.position = Vector2(490, -13); title.size = Vector2(500, 44); title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; root.add_child(title)
	for q in [[Vector2(124, 46), Vector2(312, 508)], [Vector2(38, 566), Vector2(484, 196)], [Vector2(534, 92), Vector2(546, 566)], [Vector2(534, 668), Vector2(546, 94)], [Vector2(1092, 46), Vector2(350, 716)]]: root.add_child(Frame.field(q[0], q[1]))
	var x := _button("Đóng  (I)", close); x.position = Vector2(1330, 56); x.z_index = 1; root.add_child(x)
	var c := SubViewportContainer.new(); c.position = Vector2(131, 53); c.size = Vector2(298, 494); c.stretch = true; root.add_child(c); view.own_world_3d = true; view.transparent_bg = false; view.msaa_3d = Viewport.MSAA_4X; view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE; c.add_child(view); _studio()
	c.gui_input.connect(func(e: InputEvent): if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: turn += e.relative.x * 0.01)
	var i := 0
	for p in ["vk", "mu", "giap", "gang", "khien", "choang", "ung", "phu"]: var b := _cell(-1); b.position = Vector2(42 if i < 4 else 442, 52 + (i % 4) * 126); root.add_child(b); b.pressed.connect(_slot.bind(p)); slots[p] = b; var l := _label(Items.PLACE_NAMES[p], 14, Color(1, 1, 1, 0.6)); l.position = b.position + Vector2(-8, 79); l.size.x = 92; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; root.add_child(l); i += 1
	stats.columns = 2; stats.position = Vector2(60, 584); stats.add_theme_constant_override("h_separation", 30); stats.add_theme_constant_override("v_separation", 15); root.add_child(stats)
	tabs.position = Vector2(536, 48); tabs.add_theme_constant_override("separation", 5); root.add_child(tabs); var sc := ScrollContainer.new(); sc.position = Vector2(545, 102); sc.size = Vector2(526, 546); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; root.add_child(sc); grid.columns = 6; grid.add_theme_constant_override("h_separation", 6); grid.add_theme_constant_override("v_separation", 6); var room := MarginContainer.new(); for m in ["left", "right", "top", "bottom"]: room.add_theme_constant_override("margin_" + m, 9)
	sc.add_child(room); room.add_child(grid)
	goods.position = Vector2(549, 683); goods.add_theme_constant_override("separation", 6); root.add_child(goods); info.position = Vector2(1110, 62); info.size = Vector2(316, 684); info.add_theme_constant_override("separation", 6); root.add_child(info); x.move_to_front()      # the mouse asks the last one first, whatever z_index says: what lies over it would keep the click for itself
	return self

func _slot(p: String) -> void:      # what is worn there, or everything that could be
	if bag.worn.has(p): choose(bag.worn[p]); return
	for i in TABS.size(): if p in TABS[i][1]: tab = i
	fill()
func _clear(n: Node) -> void: for q in n.get_children(): n.remove_child(q); q.queue_free()

func _studio() -> void:
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("171b20"); var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color("536b84"); sm.sky_horizon_color = Color("b9a88e"); sm.ground_bottom_color = Color("26221f"); sm.ground_horizon_color = Color("80705e"); sky.sky_material = sm; v.sky = sky; v.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; v.ambient_light_energy = 0.6; v.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.3; v.glow_enabled = true; v.glow_intensity = 0.4; e.environment = v; view.add_child(e)
	for q in [[Vector3(-35, 36, 0), Color("ffe0b8"), 1.9], [Vector3(-22, -150, 0), Color("8fbcff"), 1.7]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; view.add_child(l)
	var fl := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.72; cy.bottom_radius = 0.80; cy.height = 0.10; fl.mesh = cy; fl.position.y = -0.05; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("4c463c"); fm.roughness = 0.8; fl.material_override = fm; view.add_child(fl); var cam := Camera3D.new(); cam.fov = 30; cam.position = Vector3(0, 1.12, 4.7); view.add_child(cam); cam.look_at_from_position(cam.position, Vector3(0, 1.02, 0)); cam.current = true

func _cell(i: int) -> Button:
	var b := Button.new(); b.custom_minimum_size = Vector2(76, 76); b.size = Vector2(76, 76); b.focus_mode = Control.FOCUS_NONE; b.set_meta("i", i); b.add_theme_stylebox_override("disabled", Frame.cell(-2)); return b

func _paint(b: Button, i: int, place := "") -> void:      # its picture, and the colour of its rank round it
	_clear(b)
	var t: Dictionary = bag.things[i] if i >= 0 else {}; var c: Color = Items.col(t.id) if t else Color(1, 1, 1, 0.12); var sel := i >= 0 and i == pick
	var rank := Items.rank(t.id) if t else -1; b.add_theme_stylebox_override("normal", Frame.cell(rank, "o_chon" if sel else "")); b.add_theme_stylebox_override("hover", Frame.cell(rank, "o_chon" if sel else "o_re")); b.add_theme_stylebox_override("pressed", Frame.cell(rank, "o_chon")); b.tooltip_text = Items.name_of(t.id) if t else Items.PLACE_NAMES.get(place, "")
	if not t: return
	_icon(b, t.id, 76)
	if t.forge > 0: _count(b, "+%d" % t.forge, 76, 15, Color("ffd890"))
	if place == "" and bag.is_worn(i): var w := ColorRect.new(); w.color = Color("e8b860"); w.position = Vector2(11, 13); w.size = Vector2(9, 9); w.rotation = PI / 4; w.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(w)
	elif t.new: var n := _label("mới", 13, Color("8cf08a")); n.position = Vector2(10, 6); n.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9)); n.add_theme_constant_override("outline_size", 4); b.add_child(n)

func fill() -> void:
	_clear(tabs)
	for i in TABS.size(): var b := _button(TABS[i][0], func(): tab = i; fill(), i == tab); b.add_theme_font_size_override("font_size", 16); b.custom_minimum_size.y = 38; tabs.add_child(b)
	_clear(grid)
	if TABS[tab][1] == ["-"]: _goods()
	var l := range(bag.things.size()).filter(func(i): return TABS[tab][1].is_empty() or Items.place(bag.things[i].id) in TABS[tab][1]); l.sort_custom(func(a, b): var x := Items.rank(bag.things[a].id); var y := Items.rank(bag.things[b].id); return x > y if x != y else a < b)
	for i in l: var b := _cell(i); _paint(b, i); b.gui_input.connect(func(e: InputEvent): if e is InputEventMouseButton and e.double_click: _wear(i)); b.pressed.connect(choose.bind(i)); grid.add_child(b)
	for k in maxi(0, 36 - grid.get_child_count()): var b := _cell(-1); _paint(b, -1); b.disabled = true; grid.add_child(b)
	for p in slots: _paint(slots[p], bag.worn.get(p, -1), p)
	_clear(goods)
	for k in Items.GOODS:
		if not k in ["vp-manh_chuong", "vp-quang_sao", "vp-dong_vang", "vp-thuoc_mau", "vp-thuoc_lon", "vp-thuoc_xanh", "vp-chia_khoa", "vp-da_may"]: continue      # the rest under its own tab
		var v := _framed(k, 60, "", bag.count(k) > 0); v.mouse_filter = Control.MOUSE_FILTER_STOP; v.tooltip_text = "%s\n%s" % [Items.GOODS[k][0], Items.GOODS[k][2]]; _count(v, str(bag.count(k)), 60, 15); goods.add_child(v)
	_clear(stats)
	var s := bag.stats(); var rows := [["Máu", "%d" % roundi(120 + s.mau)], ["Tấn công", "+%d%%" % roundi(s.cong)], ["Giảm sát thương", "%d%%" % roundi(minf(s.thu, 60))], ["Chí mạng", "%d%%" % roundi(s.chi)], ["Tốc độ", "%+d%%" % roundi(s.nhanh)], ["Tầm chuông", "+%d%%" % roundi(s.chuong)], ["Hồi lướt", "-%d%%" % roundi(s.luot)], ["Cản đạn", "%d%%" % roundi(minf(s.dan, 50))]]
	for i in 4: for k in 2: var q: Array = rows[i + 4 * k]; var h := HBoxContainer.new(); h.custom_minimum_size.x = 205; var a := _label(q[0], 17, Color(1, 1, 1, 0.68)); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(a); h.add_child(_label(q[1], 17, Color("f2e2c0"))); stats.add_child(h)
	title.text = "Túi đồ của %s · Cấp %d" % [Called.shown(), bag.level] + (" · Cộng hưởng %d" % bag.resonance() if bag.resonance() else ""); title.tooltip_text = Spells.RESONANCE[bag.resonance() - 1] if bag.resonance() else ""
	_tell(); _doll()

func choose(i: int) -> void: Sound.flat("nut"); pick = i; good = ""; bag.things[i].new = false; fill()
func _wear(i: int) -> void:
	Sound.flat("mac")
	if bag.is_worn(i): bag.off(Items.place(bag.things[i].id))
	else: bag.wear(i); _shine(Items.col(bag.things[i].id))
	fill()
func _goods() -> void:      # what is counted: for the smith, for the healer, to drink, and what somebody is looking for
	for k in Items.GOODS:
		if bag.count(k) == 0: continue
		var b := _cell(-1); _paint(b, -1); var light := "o_chon" if k == good else ""; b.add_theme_stylebox_override("normal", Frame.cell(Items.rank(k), light)); b.add_theme_stylebox_override("hover", Frame.cell(Items.rank(k), light if light else "o_re")); b.tooltip_text = Items.name_of(k); _icon(b, k, 76); _count(b, str(bag.count(k)), 76, 16); b.pressed.connect(func(): Sound.flat("nut"); good = k; pick = -1; fill()); grid.add_child(b)
func _tell_good() -> void:
	var r := _framed(good, 112); r.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; info.add_child(r); info.add_child(Frame.title(_label("%s  × %d" % [Items.name_of(good), bag.count(good)], 24, Items.col(good), 312), 27, Items.col(good))); info.add_child(Frame.rule(312)); info.add_child(_label(Items.GOODS[good][2], 18, Color("e8e0d0"), 312))
	var at := Craft.BELT.find(good); if at >= 0: info.add_child(_label("Uống bằng phím %d." % (at + 1), 17, Color(1, 1, 1, 0.65)))
	elif Craft.ELIXIR.has(good): info.add_child(_label("Uống bằng phím 8." if bag.flask() == good else "Phím 8 đang dành cho %s." % Items.name_of(bag.flask()), 17, Color(1, 1, 1, 0.65), 312)); if bag.flask() != good: info.add_child(_button("Đặt vào phím 8", func(): bag.elixir = good; bag.changed.emit(); fill(), true))
	elif good in ["vp-thuoc_mau", "vp-thuoc_lon"]: info.add_child(_label("Uống bằng phím H.", 17, Color(1, 1, 1, 0.65)))
	var into := Craft.BREW.keys().filter(func(k): return Craft.BREW[k].has(good) and good != "vp-dong_vang"); if into: info.add_child(_label("Bào chế được: " + ", ".join(into.map(func(k): return Items.name_of(k).to_lower())) + ".", 16, Color("9cc8ff"), 312))
func _shine(c: Color) -> void: view.add_child(Spells.shine(Vector3.ZERO, c, 0.8))

func _tell() -> void:      # the chosen thing
	_clear(info)
	if good and bag.count(good): _tell_good(); return
	if pick < 0 or pick >= bag.things.size(): info.add_child(_label("Chọn một món để xem.\nBấm đúp để mặc ngay.", 18, Color(1, 1, 1, 0.55), 312)); return
	var t: Dictionary = bag.things[pick]; var id: String = t.id; var place := Items.place(id); var c := Items.col(id); var r := _framed(id, 112); r.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; info.add_child(r)
	info.add_child(Frame.title(_label(Items.name_of(id) + (" +%d" % t.forge if t.forge else ""), 26, c, 312), 27, c)); info.add_child(Frame.rule(312)); var sub: String = "%s · %s" % [Items.RANKS[Items.rank(id)], Items.PLACE_NAMES[place]]; if place == "vk": sub = "%s · %s · %s" % [Items.RANKS[Items.rank(id)], Items.KINDS[Gear.kind_of(id)], Items.NATURES[Items.element(id)]]
	info.add_child(_label(sub, 17, Color(1, 1, 1, 0.65))); var g := Items.gives(id, t.forge, t.get("extra", []))
	var cur := bag.at(place); var mine := Items.worth(id, t.forge, t.get("extra", [])); var his: float = Items.worth(cur.id, cur.forge, cur.get("extra", [])) if cur else 0.0; var d := roundi(mine - his)
	info.add_child(_label("Sức mạnh %d" % roundi(mine) + ("" if bag.is_worn(pick) or d == 0 else "  (%s %d so với món đang mặc)" % ["hơn" if d > 0 else "kém", absi(d)]), 19, Color("f2e2c0") if bag.is_worn(pick) or d == 0 else Color("a8e89a") if d > 0 else Color("f09080"), 312))
	if place == "vk": var k := Gear.kind_of(id); info.add_child(_label("%d sát thương · %s đòn/giây · tầm %s" % [roundi(15.0 * Hero.FORCE[k] * (1.0 + (bag.stats(pick) if not bag.is_worn(pick) else bag.stats()).cong / 100.0)), ("%.1f" % Items.PACE[k]).replace(".", ","), "xa" if k in ["cung", "gay"] else Gifts._m(Hero.REACH[k])], 16, Color(1, 1, 1, 0.75), 312))
	var two := GridContainer.new(); two.columns = 2; two.add_theme_constant_override("h_separation", 12); info.add_child(two)
	for k in g: if g[k] != 0: two.add_child(_label(Craft.tell(k, g[k]), 17, Color("a8e89a") if g[k] > 0 else Color("f09080")))
	if Gifts.of(id): info.add_child(_label("Nội tại · %s\n%s" % [Gifts.of(id)[0], Gifts.say(id)], 17, c.lightened(0.25), 312))
	if Items.chapter(id): var pair: Array = Items.RES[Items.chapter(id) - 1]; var other: String = ("vk-" + pair[1]) if place == "phu" else ("tb-" + pair[0]); info.add_child(_label("Cộng hưởng với %s: %s. Sóng chuông mạnh hơn 15%% và hồi sớm 12%%." % [Items.name_of(other), Spells.RESONANCE[Items.chapter(id) - 1].to_lower()], 16, Color("ffc864"), 312))
	if not bag.is_worn(pick):      # what would change
		var a := bag.stats(); var b := bag.stats(pick); var diff := []; for k in Items.GIVES: if absf(b[k] - a[k]) > 0.4: diff.append("%s %+d" % [Items.GIVES[k], roundi(b[k] - a[k])])
		if diff: info.add_child(_label("Khi mặc: " + ", ".join(diff), 16, Color("9cc8ff"), 312))
	info.add_child(_label(Items.ALL[id][3], 16, Color("d8cbb0"), 312)); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); info.add_child(h); h.add_child(_button("Tháo ra" if bag.is_worn(pick) else "Trang bị", _wear.bind(pick), not bag.is_worn(pick)))
	if not bag.is_worn(pick): h.add_child(_button("Rã", func(): bag.melt(pick); pick = -1; fill()))
	info.add_child(_label("Đã rèn đến +10." if t.forge >= Craft.TOP else "Nâng lên +%d ở thợ rèn (đứng gần, nhấn F): %s thành công." % [t.forge + 1, Craft.pct(Craft.chance(t))], 15, Color(1, 1, 1, 0.6), 312))

func _doll() -> void:
	if doll == null: doll = Actor.make("cai"); doll.tempo = 1.0; doll.process_mode = Node.PROCESS_MODE_ALWAYS; view.add_child(doll)
	Gear.own(doll, bag.count(Bag.OWN) > 0)
	for p in Items.PLACES:
		var t := bag.at(p); var k := "%s:%d" % [t.get("id", ""), t.get("forge", 0)]; if gear_of.get(p, ":0") == k: continue
		gear_of[p] = k
		if t.is_empty(): Gear.off(doll, p)
		elif p == "vk": Gear.arm(doll, t.id, Items.glow(t.forge))
		else: Gear.put(doll, t.id, Items.glow(t.forge))

func open() -> void: Sound.flat("tui"); good = ""; bag = hero.bag; pick = -1 if bag.things.is_empty() else (bag.worn.get("vk", 0)); visible = true; hero.busy = true; get_tree().paused = true; fill()
var shut := -9      # the picture in which it was closed: the key that shuts it must not open it again at once
func close() -> void: Sound.flat("tui-dong"); visible = false; shut = Engine.get_process_frames(); hero.busy = false; get_tree().paused = false; closed.emit()
func _process(_dt: float) -> void: if visible and doll: doll.rotation.y = lerp_angle(doll.rotation.y, turn, 0.2)
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and (e.physical_keycode in [KEY_I, KEY_B, KEY_ESCAPE]): close(); get_viewport().set_input_as_handled()
