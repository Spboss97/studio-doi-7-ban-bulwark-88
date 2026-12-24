class_name Hud
extends CanvasLayer
## What one sees beside the world: life, level, the four things he can do and how long until he can again, and what he has just found.

class Panel_ extends Control:
	var hud: Hud
	func _draw() -> void: hud.paint(self)

const SLOT := 62.0
var hero: Hero; var face := Panel_.new(); var news := VBoxContainer.new(); var font: Font; var shown := 120.0; var pics := {}; var king: Foe; var big := Label.new(); var soft := StyleBoxFlat.new(); var hide_ := false; var lack := 0.0; var was := {}; var ready_ := {}; var strength := 100.0

func _init() -> void: layer = 2
func begin(h: Hero) -> Hud:
	hero = h; font = ThemeDB.fallback_font; face.hud = self; face.mouse_filter = Control.MOUSE_FILTER_IGNORE; face.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(face); news.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT); news.offset_left = -380; news.offset_right = -24; news.offset_top = -220; news.offset_bottom = 200; news.alignment = BoxContainer.ALIGNMENT_END; news.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(news)
	big.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); big.offset_left = -500; big.offset_right = 500; big.offset_top = 150; big.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; big.add_theme_font_size_override("font_size", 40); big.add_theme_color_override("font_color", Color("f2d8a0")); big.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); big.add_theme_constant_override("shadow_offset_y", 3); big.modulate.a = 0; big.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(big)
	soft.bg_color = Color(0.05, 0.055, 0.065, 0.80); soft.set_corner_radius_all(6); soft.content_margin_left = 8; soft.content_margin_right = 14; soft.content_margin_top = 5; soft.content_margin_bottom = 5; hero.told.connect(tell); hero.lacking.connect(func(): lack = 0.6); hero.ills.new.connect(_first); return self

func _first(id: String) -> void:      # the first time something befalls him, it is explained
	if Ills.ALL[id][4] == "" or hero.known.has(id): return
	hero.known[id] = 1; tell(Ills.ALL[id][4])

func _process(dt: float) -> void:
	lack = maxf(0.0, lack - dt); strength = lerpf(strength, hero.vigor, 1.0 - exp(-10.0 * dt))
	for k in ready_: ready_[k] = maxf(0.0, ready_[k] - dt)
	shown = lerpf(shown, hero.hp, 1.0 - exp(-8.0 * dt)); face.queue_redraw(); visible = not hide_ and not Speech.on

func pic(id: String) -> Texture2D:
	if not pics.has(id): pics[id] = Brood.picture(id) if id.begins_with("thu-") or id.begins_with("trung-") else Items.picture(id)
	return pics[id]

func _text(c: Control, at: Vector2, t: String, size := 16, col := Color.WHITE, wide := -1.0, al := HORIZONTAL_ALIGNMENT_LEFT) -> void: t = Names.of(t); c.draw_string(font, at + Vector2(1, 2), t, al, wide, size, Color(0, 0, 0, 0.75 * col.a)); c.draw_string(font, at, t, al, wide, size, col)

func paint(c: Control) -> void:
	var H := c.size.y; var o := Vector2(26, H - 104); var w := 330.0
	c.draw_style_box(Frame.of("bang", 32.0, Vector2.ZERO, 0.3), Rect2(o - Vector2(10, 10), Vector2(w + 20, 62))); c.draw_rect(Rect2(o - Vector2(2, 2), Vector2(w + 4, 22)), Color(0, 0, 0, 0.75)); c.draw_rect(Rect2(o, Vector2(w, 18)), Color("2a1212")); var k := clampf(hero.hp / hero.top, 0, 1); var s := clampf(shown / hero.top, 0, 1); c.draw_rect(Rect2(o, Vector2(w * maxf(s, k), 18)), Color("e8c48a")); c.draw_rect(Rect2(o, Vector2(w * k, 18)), Color("b3261e") if k > 0.3 else Color("e0402a")); c.draw_rect(Rect2(o, Vector2(w * k, 7)), Color(1, 1, 1, 0.16)); _text(c, o + Vector2(0, 15), "%d / %d" % [roundi(hero.hp), roundi(hero.top)], 14, Color("fff1dc"), w, HORIZONTAL_ALIGNMENT_CENTER)
	var b := hero.bag; _vigor(c, o + Vector2(0, 22), w); c.draw_rect(Rect2(o + Vector2(0, 38), Vector2(w, 4)), Color(0, 0, 0, 0.7)); c.draw_rect(Rect2(o + Vector2(0, 38), Vector2(w * float(b.xp) / b.need(), 4)), Color("d8b45a")); var on_ := hero.ills.on.duplicate(); if hero.link: on_["vang"] = {left = 1.0, whole = 99.0}
	_signs(c, o + Vector2(0, -72), w, on_); _text(c, o + Vector2(0, -15), "%s · Cấp %d" % [Called.shown(), b.level], 19, Color("f0dcb4")); var free_ := Merit.left(b); if free_ > 0: _text(c, o + Vector2(12 + font.get_string_size(Names.of("%s · Cấp %d" % [Called.shown(), b.level]), HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x, -15), "+%d Tab" % free_, 15, Color("8fe0a0"))
	if hero.link: _text(c, o + Vector2(0, -15), "Cộng hưởng %d" % hero.link, 15, Color("ffc864"), w, HORIZONTAL_ALIGNMENT_RIGHT)
	var potion := "vp-thuoc_mau" if b.count("vp-thuoc_mau") > 0 or b.count("vp-thuoc_lon") == 0 else "vp-thuoc_lon"; var p := Vector2(o.x + w + 26, H - 122)
	var pal: Ally = hero.get_tree().get_first_node_in_group("ban"); var slots := [[b.weapon(), "Space", 0.0, 1.0, ""], ["vp-chuong_tay", "Q", hero.wait.bell, hero.whole.bell, ""], ["tb-ung_gio", "C", hero.wait.dash, hero.whole.dash, ""], [potion, "H", hero.wait.drink, hero.whole.drink, str(b.count("vp-thuoc_mau") + b.count("vp-thuoc_lon"))], ["tb-choang_san", "I", 0.0, 1.0, "!" if b.things.any(func(t): return t.new) else ""]]
	if pal: slots.append([Ally.ALL[pal.who].pic, "R", pal.wait, pal.whole(), ""]); _friend(c, o + Vector2(0, -124), pal)
	var thu: Pet = hero.get_tree().get_first_node_in_group("thu"); if thu: _pet(c, o + Vector2(0, -160 if pal else -124), thu); if Pet.age(int(thu.data.lv)) == 3: slots.append([Brood.pic_of("thu", thu.data), "U", thu.wait_, thu.cool(), ""])
	for q in slots:
		var r := Rect2(p, Vector2(SLOT, SLOT)); c.draw_style_box(Frame.cell(Items.rank(q[0]) if q[1] == "Space" and Items.ALL.has(q[0]) else -1, "", SLOT), r.grow(3)); var t := pic(q[0]) if q[0] else null; if t: c.draw_texture_rect(t, r.grow(-6), false)
		var cost: float = {"Q": Hero.COST.bell, "C": Hero.COST.dash}.get(q[1], 0.0); var poor: bool = cost > hero.vigor
		if poor: c.draw_rect(r.grow(-4), Color(0.03, 0.10, 0.26, 0.62))
		if q[2] > 0: _pie(c, r, q[2] / q[3], Color(0.02, 0.03, 0.05, 0.74)); _text(c, p + Vector2(0, 40), "%.1f" % q[2] if q[2] < 3 else str(ceili(q[2])), 22, Color.WHITE, SLOT, HORIZONTAL_ALIGNMENT_CENTER)
		elif was.get(q[1], 0.0) > 0: ready_[q[1]] = 0.45
		was[q[1]] = q[2]; if ready_.get(q[1], 0.0) > 0: c.draw_rect(r.grow(3.0 * ready_[q[1]] / 0.45), Color(1.0, 0.9, 0.55, ready_[q[1]] / 0.45), false, 4.0)      # it can be used again: a flash round it
		if q[1] == "Space": var g := Gifts.of(hero.bag.weapon()); if g and g[1] == "hit": for j in int(g[2]): c.draw_rect(Rect2(p + Vector2(5 + j * (SLOT - 10.0) / g[2], 4), Vector2((SLOT - 10.0) / g[2] - 2, 5)), Items.col(hero.bag.weapon()) if j < hero.gifts.count.get(hero.bag.weapon(), 0) else Color(0, 0, 0, 0.6))      # how many blows are gathered for what sleeps in the weapon
		if cost > 0: _text(c, p + Vector2(5, SLOT - 5), str(int(cost)), 14, Color("ff8a70") if poor else Color("8fd0ff"))
		_text(c, p + Vector2(0, SLOT + 17), q[1], 14, Color(1, 1, 1, 0.85), SLOT, HORIZONTAL_ALIGNMENT_CENTER); if q[4] != "": _text(c, p + Vector2(0, 16), q[4], 16, Color("ffd890"), SLOT - 5, HORIZONTAL_ALIGNMENT_RIGHT)
		p.x += SLOT + 12
	var belt := Vector2(o.x + w + 26, H - 182)      # the belt: only the draughts he has
	for i in Craft.BELT.size() + 1:
		var id: String = Craft.BELT[i] if i < Craft.BELT.size() else b.flask(); if b.count(id) == 0: continue
		var r := Rect2(belt, Vector2(42, 42)); c.draw_style_box(Frame.cell(Items.rank(id), "", 46), r.grow(2)); var t := pic(id); if t: c.draw_texture_rect(t, r.grow(-4), false)
		_text(c, belt + Vector2(3, 14), str(i + 1), 13, Color("ffd890")); _text(c, belt + Vector2(0, 39), str(b.count(id)), 14, Color.WHITE, 39, HORIZONTAL_ALIGNMENT_RIGHT); belt.x += 49
	if is_instance_valid(king) and king.awake and not king.dead:
		var W_ := 620.0; var a := Vector2(c.size.x / 2 - W_ / 2, 58); _text(c, a + Vector2(0, -10), king.tag.text, 22, Color("f2d8a0"), W_, HORIZONTAL_ALIGNMENT_CENTER); c.draw_rect(Rect2(a - Vector2(2, 2), Vector2(W_ + 4, 16)), Color(0, 0, 0, 0.8)); var two: bool = king.lives() > 1; if two and king.act == 1: c.draw_rect(Rect2(a, Vector2(W_, 12)), Color("5b1f78"))      # the second bar lies under the first
		c.draw_rect(Rect2(a, Vector2(W_ * king.late, 12)), Color("e8c48a")); c.draw_rect(Rect2(a, Vector2(W_ * king.hp / king.top, 12)), Color("a8201c") if king.act == 1 else Color("8d34b8"))
		if two: for i in 2: var z := a + Vector2(W_ / 2 - 14 + i * 28, 21); c.draw_colored_polygon(PackedVector2Array([z + Vector2(0, -7), z + Vector2(7, 0), z + Vector2(0, 7), z + Vector2(-7, 0)]), Color(0, 0, 0, 0.8)); c.draw_colored_polygon(PackedVector2Array([z + Vector2(0, -5), z + Vector2(5, 0), z + Vector2(0, 5), z + Vector2(-5, 0)]), [Color("a8201c"), Color("8d34b8")][i] if king.act <= i + 1 else Color("3a3436"))
		if king is King and king.said > 0: _text(c, a + Vector2(0, 48), Decree.CALLED.get(king.doing, ""), 20, Color(1.0, 0.72, 0.42, minf(1.0, king.said)), W_, HORIZONTAL_ALIGNMENT_CENTER)      # what he does now
		var on := {}; if king.stun > 0: on["choang"] = {left = king.stun, whole = maxf(king.stun, 99.0)}
		if king.slow > 0: on["cham"] = {left = 1.0, whole = 99.0}
		if king.rage > 0 or king is Rival and (king.haste > 1.05 or king.burning): on["no"] = {left = 1.0, whole = 99.0}
		if king is Rival and king.weak > 1.0: on["giap"] = {left = 1.0, whole = 99.0}
		if king is Rival and king.guard > 0: on["khien"] = {left = 1.0, whole = 99.0}
		_signs(c, a + Vector2(0, 56 if king is King else 32 if two else 20), W_, on, 32.0, true)

## The friend beside him: name, how close they are, life.
func _friend(c: Control, o: Vector2, a: Ally) -> void:
	var w := 210.0; var k := clampf(a.hp / a.top, 0, 1); _text(c, o + Vector2(0, 0), a.called(), 17, Color("cfe0b0")); for i in a.bond(): c.draw_circle(o + Vector2(w - 6 - i * 13, -6), 4.0, Color("e8b860"))
	c.draw_rect(Rect2(o + Vector2(-2, 6), Vector2(w + 4, 14)), Color(0, 0, 0, 0.75)); c.draw_rect(Rect2(o + Vector2(0, 8), Vector2(w, 10)), Color("1c2414"))
	if a.down: c.draw_rect(Rect2(o + Vector2(0, 8), Vector2(w * clampf(maxf(a.help / 2.0, a.lying / 25.0), 0, 1), 10)), Color("8a8f7a")); _text(c, o + Vector2(0, 17), "đang quỵ", 12, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER)
	else: c.draw_rect(Rect2(o + Vector2(0, 8), Vector2(w * k, 10)), Color("e8c070") if a.guard > 0 else Color("6fae4a") if k > 0.3 else Color("d8702e"))

## The creature that goes with him: name, level, life, and under it how full it is.
func _pet(c: Control, o: Vector2, a: Pet) -> void:
	var w := 210.0; var k := clampf(a.life / a.top, 0, 1); _text(c, o, Cast.KINDS[a.kind][0], 17, Color(Spells.CLANS[a.clan]).lightened(0.35)); _text(c, o, Names.of("Cấp %d" % a.data.lv) + (" +" if Pet.left(a.data) > 0 else ""), 14, Color("ffd890"), w, HORIZONTAL_ALIGNMENT_RIGHT)
	c.draw_rect(Rect2(o + Vector2(-2, 6), Vector2(w + 4, 17)), Color(0, 0, 0, 0.75)); c.draw_rect(Rect2(o + Vector2(0, 8), Vector2(w, 9)), Color("1c2414")); c.draw_rect(Rect2(o + Vector2(0, 8), Vector2(w * k, 9)), Color("8a8f7a") if a.down else Color("4a9e8a") if k > 0.3 else Color("d8702e")); c.draw_rect(Rect2(o + Vector2(0, 19), Vector2(w * float(a.data.full) / 100.0, 2.5)), Color("d8b45a") if not a.hungry() else Color("e0402a"))
	if a.down: _text(c, o + Vector2(0, 17), "đang nằm nghỉ", 12, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER)
	elif a.order != "theo": _text(c, o + Vector2(0, 17), Pet.ORDERS[a.order], 12, Color("ffe6a0"), w, HORIZONTAL_ALIGNMENT_CENTER)

## His strength: the bell and the dash take of it. It turns red for a moment when it is not enough.
func _vigor(c: Control, o: Vector2, w: float) -> void:
	var k := clampf(strength / hero.full, 0, 1); var red := lack > 0 and fmod(lack, 0.2) > 0.1
	c.draw_rect(Rect2(o - Vector2(2, 1), Vector2(w + 4, 14)), Color(0, 0, 0, 0.75)); c.draw_rect(Rect2(o, Vector2(w, 12)), Color("5a1616") if red else Color("0e1a2c")); c.draw_rect(Rect2(o, Vector2(w * k, 12)), Color("e0503a") if red else Color("7a8a98") if hero.ills.has("te") else Color("2f8fe0")); c.draw_rect(Rect2(o, Vector2(w * k, 4)), Color(1, 1, 1, 0.18))
	for k2: String in ["dash", "bell"]: var x: float = w * Hero.COST[k2] / hero.full; c.draw_rect(Rect2(o + Vector2(x, 0), Vector2(1.5, 12)), Color(1, 1, 1, 0.35))      # so much one dash takes, so much the bell
	_text(c, o + Vector2(0, 11), "%d / %d" % [roundi(hero.vigor), roundi(hero.full)], 12, Color("e4f2ff"), w, HORIZONTAL_ALIGNMENT_CENTER)

## What clings to somebody: the bad from the left with a red edge, the good after it with a green one; a shade sinks over each as its time runs out.
func _signs(c: Control, o: Vector2, w: float, on: Dictionary, size := 36.0, middle := false) -> void:
	var ids := on.keys(); ids.sort_custom(func(a, b): return int(Ills.ALL[a][1]) < int(Ills.ALL[b][1])); ids = ids.slice(0, int(w / (size + 6)))
	var p := o + Vector2((w - ids.size() * (size + 6) + 6) * 0.5 if middle else 0.0, 0)
	for id in ids:
		var q: Dictionary = on[id]; var r := Rect2(p, Vector2(size, size)); var blink := 0.55 if q.left < 1.0 and fmod(q.left, 0.3) > 0.15 and q.whole > 1.5 else 1.0; c.draw_texture_rect(Ills.icon(id), r, false, Color(1, 1, 1, blink))
		if q.whole < 90.0:
			_pie(c, r.grow(-2), 1.0 - clampf(q.left / q.whole, 0, 1), Color(0.01, 0.02, 0.03, 0.62)); if q.whole > 1.5: _text(c, p + Vector2(0, size - 3), "%d" % ceili(q.left), 14, Color.WHITE, size - 3, HORIZONTAL_ALIGNMENT_RIGHT)
		p.x += size + 6

func _pie(c: Control, r: Rect2, k: float, col: Color) -> void:      # the part k of a square, turning from the top like the hand of a clock
	if k <= 0.004: return
	if k >= 0.996: c.draw_rect(r, col); return
	var m := r.get_center(); var h := r.size * 0.5; var pts := PackedVector2Array([m]); var last := k * TAU
	var at := func(a: float) -> Vector2: var d := Vector2(sin(a), -cos(a)); return m + d * minf(h.x / maxf(absf(d.x), 0.0001), h.y / maxf(absf(d.y), 0.0001))
	for a in [0.0, PI / 4, PI * 3 / 4, PI * 5 / 4, PI * 7 / 4]: if a < last: pts.append(at.call(a))
	pts.append(at.call(last)); c.draw_colored_polygon(pts, col)

func tell(text: String, id := "") -> void:      # a line at the side, gone after a while
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", soft); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.size_flags_horizontal = Control.SIZE_SHRINK_END; var h := HBoxContainer.new(); p.add_child(h); h.add_theme_constant_override("separation", 10)
	if id: var t := TextureRect.new(); t.texture = pic(id); t.custom_minimum_size = Vector2(46, 46); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; h.add_child(t)
	var l := Label.new(); text = Called.fit(text); l.text = text; l.add_theme_font_size_override("font_size", 19); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if text.length() > 34 else TextServer.AUTOWRAP_OFF; if text.length() > 34: l.custom_minimum_size.x = 270
	l.add_theme_color_override("font_color", Items.col(id).lightened(0.15) if id and (Items.ALL.has(id) or Items.GOODS.has(id)) else Color("f0e6d2")); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(l); news.add_child(p)
	if news.get_child_count() > 6: news.get_child(0).free()
	var w := p.create_tween(); p.modulate.a = 0; w.tween_property(p, "modulate:a", 1.0, 0.18); w.tween_interval(3.4 + text.length() * 0.03); w.tween_property(p, "modulate:a", 0.0, 0.5); w.tween_callback(p.queue_free)

func shout(text: String, stay := 2.2) -> void: big.text = Called.fit(text); var w := big.create_tween(); w.tween_property(big, "modulate:a", 1.0, 0.3); w.tween_interval(stay); w.tween_property(big, "modulate:a", 0.0, 0.7)
