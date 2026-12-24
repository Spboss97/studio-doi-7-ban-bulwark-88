class_name BagUi
extends CanvasLayer
## The bag: Cai as he stands, the eight places on him, everything he has found, and what the chosen thing would change.

signal closed
const GOLD := Color("d8a858"); const INK := Color(0.065, 0.07, 0.08, 0.97)
const TABS := [["Tất cả", []], ["Vũ khí", ["vk"]], ["Khiên", ["khien"]], ["Giáp mũ", ["mu", "giap", "gang", "ung", "choang"]], ["Hộ phù", ["phu"]], ["Vật phẩm", ["-"]]]
var bag: Bag; var hero: Hero; var root := Panel.new(); var grid := GridContainer.new(); var slots := {}; var tabs := HBoxContainer.new(); var tab := 0; var pick := -1; var good := ""; var info := VBoxContainer.new(); var goods := HBoxContainer.new(); var stats := GridContainer.new(); var doll: Actor; var view := SubViewport.new(); var turn := 0.35; var gear_of := {}; var note := Label.new(); var drag := false; var title := Label.new()

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS

func _box(c: Color, line := Color(0, 0, 0, 0), wide := 1, pad := 8) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = c; s.border_color = line; s.set_border_width_all(wide if line.a > 0 else 0); s.set_corner_radius_all(5); s.content_margin_left = pad; s.content_margin_right = pad; s.content_margin_top = pad * 0.6; s.content_margin_bottom = pad * 0.6; return s
func _label(t: String, size := 17, col := Color("e8e0d0"), wrap := 0) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = wrap
	return l
func _button(t: String, f: Callable, on := false, off_ := false) -> Button:
	var b := Button.new(); b.text = t; b.pressed.connect(func(): Sound.flat("nut")); b.focus_mode = Control.FOCUS_NONE; b.disabled = off_; b.add_theme_font_size_override("font_size", 18); b.add_theme_stylebox_override("normal", _box(Color("8a5f28") if on else Color(0.14, 0.15, 0.17), GOLD if on else Color(1, 1, 1, 0.14), 1, 14)); b.add_theme_stylebox_override("hover", _box(Color("a87434") if on else Color(0.22, 0.235, 0.26), GOLD, 1, 14)); b.add_theme_stylebox_override("pressed", _box(Color("6a4518"), Color("ffd890"), 1, 14)); b.add_theme_stylebox_override("disabled", _box(Color(0.10, 0.105, 0.115), Color(1, 1, 1, 0.07), 1, 14)); b.pressed.connect(f); return b

func begin(h: Hero) -> BagUi:
	hero = h; bag = h.bag; var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.55); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim); root.size = Vector2(1480, 800); root.set_anchors_preset(Control.PRESET_CENTER); root.position = Vector2(-740, -400); root.offset_left = -740; root.offset_top = -400; root.offset_right = 740; root.offset_bottom = 400; root.add_theme_stylebox_override("panel", _box(INK, Color("8a6a34"), 2)); add_child(root)
	title = _label("Túi đồ của Cai", 28, Color("f2e2c0")); title.position = Vector2(28, 16); root.add_child(title); var x := _button("Đóng  (I)", close); x.position = Vector2(1340, 16); root.add_child(x)
	var c := SubViewportContainer.new(); c.position = Vector2(104, 72); c.size = Vector2(312, 520); c.stretch = true; root.add_child(c); view.own_world_3d = true; view.transparent_bg = false; view.msaa_3d = Viewport.MSAA_4X; view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE; c.add_child(view); _studio()
	c.gui_input.connect(func(e: InputEvent): if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: turn += e.relative.x * 0.01)
	var i := 0
	for p in ["vk", "mu", "giap", "gang", "khien", "choang", "ung", "phu"]: var b := _cell(-1); b.position = Vector2(20 if i < 4 else 424, 84 + (i % 4) * 112); root.add_child(b); b.pressed.connect(_slot.bind(p)); slots[p] = b; var l := _label(Items.PLACE_NAMES[p], 14, Color(1, 1, 1, 0.6)); l.position = b.position + Vector2(0, 78); l.size.x = 76; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; root.add_child(l); i += 1
	stats.columns = 2; stats.position = Vector2(24, 610); stats.add_theme_constant_override("h_separation", 26); stats.add_theme_constant_override("v_separation", 3); root.add_child(stats)
	tabs.position = Vector2(530, 74); tabs.add_theme_constant_override("separation", 7); root.add_child(tabs); var sc := ScrollContainer.new(); sc.position = Vector2(530, 124); sc.size = Vector2(520, 540); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; root.add_child(sc); grid.columns = 6; grid.add_theme_constant_override("h_separation", 8); grid.add_theme_constant_override("v_separation", 8); sc.add_child(grid)
	goods.position = Vector2(530, 684); goods.add_theme_constant_override("separation", 6); root.add_child(goods); info.position = Vector2(1086, 78); info.size = Vector2(366, 640); info.add_theme_constant_override("separation", 6); root.add_child(info)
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
	var b := Button.new(); b.custom_minimum_size = Vector2(76, 76); b.size = Vector2(76, 76); b.focus_mode = Control.FOCUS_NONE; b.set_meta("i", i); return b

func _paint(b: Button, i: int, place := "") -> void:      # its picture, and the colour of its rank round it
	_clear(b)
	var t: Dictionary = bag.things[i] if i >= 0 else {}; var c: Color = Items.col(t.id) if t else Color(1, 1, 1, 0.12); var sel := i >= 0 and i == pick
	b.add_theme_stylebox_override("normal", _box(Color(c.r, c.g, c.b, 0.13) if t else Color(0.09, 0.095, 0.105), c if t else Color(1, 1, 1, 0.12), 3 if sel else 1, 2)); b.add_theme_stylebox_override("hover", _box(Color(c.r, c.g, c.b, 0.26), Color("ffe6b0"), 2, 2)); b.add_theme_stylebox_override("pressed", _box(Color(c.r, c.g, c.b, 0.35), Color("ffe6b0"), 2, 2)); b.tooltip_text = Items.name_of(t.id) if t else Items.PLACE_NAMES.get(place, "")
	if not t: return
	var r := TextureRect.new(); r.texture = Items.picture(t.id); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.position = Vector2(4, 4); r.size = Vector2(68, 68); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r)
	if t.forge > 0: var l := _label("+%d" % t.forge, 15, Color("ffd890")); l.position = Vector2(50, 52); b.add_child(l)
	if place == "" and bag.is_worn(i): var w := ColorRect.new(); w.color = Color("e8b860"); w.position = Vector2(4, 4); w.size = Vector2(9, 9); w.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(w)
	elif t.new: var n := _label("mới", 13, Color("8cf08a")); n.position = Vector2(4, 0); b.add_child(n)

func fill() -> void:
	_clear(tabs)
	for i in TABS.size(): tabs.add_child(_button(TABS[i][0], func(): tab = i; fill(), i == tab))
	_clear(grid)
	if TABS[tab][1] == ["-"]: _goods()
	var l := range(bag.things.size()).filter(func(i): return TABS[tab][1].is_empty() or Items.place(bag.things[i].id) in TABS[tab][1]); l.sort_custom(func(a, b): var x := Items.rank(bag.things[a].id); var y := Items.rank(bag.things[b].id); return x > y if x != y else a < b)
	for i in l: var b := _cell(i); _paint(b, i); b.gui_input.connect(func(e: InputEvent): if e is InputEventMouseButton and e.double_click: _wear(i)); b.pressed.connect(choose.bind(i)); grid.add_child(b)
	for k in maxi(0, 30 - grid.get_child_count()): var b := _cell(-1); _paint(b, -1); b.disabled = true; b.add_theme_stylebox_override("disabled", _box(Color(0.085, 0.09, 0.10), Color(1, 1, 1, 0.06), 1, 2)); grid.add_child(b)
	for p in slots: _paint(slots[p], bag.worn.get(p, -1), p)
	_clear(goods)
	for k in Items.GOODS:
		if not k in ["vp-manh_chuong", "vp-quang_sao", "vp-dong_vang", "vp-thuoc_mau", "vp-thuoc_lon", "vp-thuoc_xanh", "vp-chia_khoa", "vp-da_may"]: continue      # the rest under its own tab
		var v := VBoxContainer.new(); var r := TextureRect.new(); r.texture = Items.picture(k); r.custom_minimum_size = Vector2(48, 48); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.tooltip_text = "%s\n%s" % [Items.GOODS[k][0], Items.GOODS[k][2]]; v.add_child(r); var n := _label(str(bag.count(k)), 16, Items.COLS[Items.GOODS[k][1]]); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(n); goods.add_child(v)
	_clear(stats)
	var s := bag.stats(); var rows := [["Máu", "%d" % roundi(120 + s.mau)], ["Tấn công", "+%d%%" % roundi(s.cong)], ["Giảm sát thương", "%d%%" % roundi(minf(s.thu, 60))], ["Chí mạng", "%d%%" % roundi(s.chi)], ["Tốc độ", "%+d%%" % roundi(s.nhanh)], ["Tầm chuông", "+%d%%" % roundi(s.chuong)], ["Hồi lướt", "-%d%%" % roundi(s.luot)], ["Cản đạn", "%d%%" % roundi(minf(s.dan, 50))]]
	for i in 4: for k in 2: var q: Array = rows[i + 4 * k]; var h := HBoxContainer.new(); h.custom_minimum_size.x = 222; var a := _label(q[0], 17, Color(1, 1, 1, 0.68)); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(a); h.add_child(_label(q[1], 17, Color("f2e2c0"))); stats.add_child(h)
	title.text = "Túi đồ của Cai · Cấp %d" % bag.level + ("    Cộng hưởng hồi %d: %s" % [bag.resonance(), Spells.RESONANCE[bag.resonance() - 1]] if bag.resonance() else "")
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
		var b := _cell(-1); _paint(b, -1); var c := Items.col(k); b.add_theme_stylebox_override("normal", _box(Color(c.r, c.g, c.b, 0.13), c, 3 if k == good else 1, 2)); b.tooltip_text = Items.name_of(k); var r := TextureRect.new(); r.texture = Items.picture(k); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.position = Vector2(4, 4); r.size = Vector2(68, 68); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; b.add_child(r)
		var n := _label(str(bag.count(k)), 16, Color("ffe6b0")); n.position = Vector2(6, 50); b.add_child(n); b.pressed.connect(func(): Sound.flat("nut"); good = k; pick = -1; fill()); grid.add_child(b)
func _tell_good() -> void:
	var r := TextureRect.new(); r.texture = Items.picture(good); r.custom_minimum_size = Vector2(108, 108); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; info.add_child(r); info.add_child(_label("%s  × %d" % [Items.name_of(good), bag.count(good)], 24, Items.col(good), 350)); info.add_child(_label(Items.GOODS[good][2], 18, Color("e8e0d0"), 350))
	var at := Craft.BELT.find(good); if at >= 0: info.add_child(_label("Uống bằng phím %d." % (at + 1), 17, Color(1, 1, 1, 0.65)))
	elif Craft.ELIXIR.has(good): info.add_child(_label("Uống bằng phím 8." if bag.flask() == good else "Phím 8 đang dành cho %s." % Items.name_of(bag.flask()), 17, Color(1, 1, 1, 0.65), 350)); if bag.flask() != good: info.add_child(_button("Đặt vào phím 8", func(): bag.elixir = good; bag.changed.emit(); fill(), true))
	elif good in ["vp-thuoc_mau", "vp-thuoc_lon"]: info.add_child(_label("Uống bằng phím H.", 17, Color(1, 1, 1, 0.65)))
	var into := Craft.BREW.keys().filter(func(k): return Craft.BREW[k].has(good) and good != "vp-dong_vang"); if into: info.add_child(_label("Bào chế được: " + ", ".join(into.map(func(k): return Items.name_of(k).to_lower())) + ".", 16, Color("9cc8ff"), 350))
func _shine(c: Color) -> void: view.add_child(Spells.shine(Vector3.ZERO, c, 0.8))

func _tell() -> void:      # the chosen thing
	_clear(info)
	if good and bag.count(good): _tell_good(); return
	if pick < 0 or pick >= bag.things.size(): info.add_child(_label("Chọn một món để xem.\nBấm đúp để mặc ngay.", 18, Color(1, 1, 1, 0.55), 350)); return
	var t: Dictionary = bag.things[pick]; var id: String = t.id; var place := Items.place(id); var c := Items.col(id); var r := TextureRect.new(); r.texture = Items.picture(id); r.custom_minimum_size = Vector2(108, 108); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; info.add_child(r)
	info.add_child(_label(Items.name_of(id) + (" +%d" % t.forge if t.forge else ""), 25, c, 350)); var sub: String = "%s · %s" % [Items.RANKS[Items.rank(id)], Items.PLACE_NAMES[place]]; if place == "vk": sub = "%s · %s · %s" % [Items.RANKS[Items.rank(id)], Items.KINDS[Gear.kind_of(id)], Items.NATURES[Items.element(id)]]
	info.add_child(_label(sub, 17, Color(1, 1, 1, 0.65))); var g := Items.gives(id, t.forge, t.get("extra", []))
	var cur := bag.at(place); var mine := Items.worth(id, t.forge, t.get("extra", [])); var his: float = Items.worth(cur.id, cur.forge, cur.get("extra", [])) if cur else 0.0; var d := roundi(mine - his)
	info.add_child(_label("Sức mạnh %d" % roundi(mine) + ("" if bag.is_worn(pick) or d == 0 else "  (%s %d so với món đang mặc)" % ["hơn" if d > 0 else "kém", absi(d)]), 19, Color("f2e2c0") if bag.is_worn(pick) or d == 0 else Color("a8e89a") if d > 0 else Color("f09080"), 350))
	if place == "vk": var k := Gear.kind_of(id); info.add_child(_label("%d sát thương · %s đòn/giây · tầm %s" % [roundi(15.0 * Hero.FORCE[k] * (1.0 + (bag.stats(pick) if not bag.is_worn(pick) else bag.stats()).cong / 100.0)), ("%.1f" % Items.PACE[k]).replace(".", ","), "xa" if k in ["cung", "gay"] else Gifts._m(Hero.REACH[k])], 16, Color(1, 1, 1, 0.75), 350))
	var two := GridContainer.new(); two.columns = 2; two.add_theme_constant_override("h_separation", 18); info.add_child(two)
	for k in g: if g[k] != 0: two.add_child(_label(Craft.tell(k, g[k]), 17, Color("a8e89a") if g[k] > 0 else Color("f09080")))
	if Gifts.of(id): info.add_child(_label("Nội tại · %s\n%s" % [Gifts.of(id)[0], Gifts.say(id)], 17, c.lightened(0.25), 350))
	if Items.chapter(id): var pair: Array = Items.RES[Items.chapter(id) - 1]; var other: String = ("vk-" + pair[1]) if place == "phu" else ("tb-" + pair[0]); info.add_child(_label("Cộng hưởng với %s: %s. Sóng chuông mạnh hơn 15%% và hồi sớm 12%%." % [Items.name_of(other), Spells.RESONANCE[Items.chapter(id) - 1].to_lower()], 16, Color("ffc864"), 350))
	if not bag.is_worn(pick):      # what would change
		var a := bag.stats(); var b := bag.stats(pick); var diff := []; for k in Items.GIVES: if absf(b[k] - a[k]) > 0.4: diff.append("%s %+d" % [Items.GIVES[k], roundi(b[k] - a[k])])
		if diff: info.add_child(_label("Khi mặc: " + ", ".join(diff), 16, Color("9cc8ff"), 350))
	info.add_child(_label(Items.ALL[id][3], 16, Color("d8cbb0"), 350)); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); info.add_child(h); h.add_child(_button("Tháo ra" if bag.is_worn(pick) else "Trang bị", _wear.bind(pick), not bag.is_worn(pick)))
	if not bag.is_worn(pick): h.add_child(_button("Rã", func(): bag.melt(pick); pick = -1; fill()))
	info.add_child(_label("Đã rèn đến +10." if t.forge >= Craft.TOP else "Nâng lên +%d ở thợ rèn (đứng gần, nhấn F): %s thành công." % [t.forge + 1, Craft.pct(Craft.chance(t))], 15, Color(1, 1, 1, 0.6), 350))

func _doll() -> void:
	if doll == null: doll = Actor.make("cai"); doll.tempo = 1.0; doll.process_mode = Node.PROCESS_MODE_ALWAYS; view.add_child(doll)
	for p in Items.PLACES:
		var t := bag.at(p); var k := "%s:%d" % [t.get("id", ""), t.get("forge", 0)]; if gear_of.get(p, ":0") == k: continue
		gear_of[p] = k
		if t.is_empty(): Gear.off(doll, p)
		elif p == "vk": Gear.arm(doll, t.id, Items.glow(t.forge))
		else: Gear.put(doll, t.id, Items.glow(t.forge))

func open() -> void: Sound.flat("tui"); good = ""; bag = hero.bag; pick = -1 if bag.things.is_empty() else (bag.worn.get("vk", 0)); visible = true; hero.busy = true; get_tree().paused = true; fill()
func close() -> void: Sound.flat("tui-dong"); visible = false; hero.busy = false; get_tree().paused = false; closed.emit()
func _process(_dt: float) -> void: if visible and doll: doll.rotation.y = lerp_angle(doll.rotation.y, turn, 0.2)
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and (e.physical_keycode in [KEY_I, KEY_B, KEY_ESCAPE]): close(); get_viewport().set_input_as_handled()
