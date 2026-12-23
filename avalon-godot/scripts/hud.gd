class_name Hud
extends CanvasLayer
## What one sees beside the world: life, level, the four things he can do and how long until he can again, and what he has just found.

class Panel_ extends Control:
	var hud: Hud
	func _draw() -> void: hud.paint(self)

const SLOT := 62.0
var hero: Hero; var face := Panel_.new(); var news := VBoxContainer.new(); var font: Font; var shown := 120.0; var pics := {}; var king: Foe; var big := Label.new(); var soft := StyleBoxFlat.new(); var hide_ := false

func _init() -> void: layer = 2
func begin(h: Hero) -> Hud:
	hero = h; font = ThemeDB.fallback_font; face.hud = self; face.mouse_filter = Control.MOUSE_FILTER_IGNORE; face.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(face); news.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT); news.offset_left = -380; news.offset_right = -24; news.offset_top = -220; news.offset_bottom = 200; news.alignment = BoxContainer.ALIGNMENT_END; news.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(news)
	big.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); big.offset_left = -500; big.offset_right = 500; big.offset_top = 150; big.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; big.add_theme_font_size_override("font_size", 40); big.add_theme_color_override("font_color", Color("f2d8a0")); big.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); big.add_theme_constant_override("shadow_offset_y", 3); big.modulate.a = 0; big.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(big)
	soft.bg_color = Color(0.05, 0.055, 0.065, 0.80); soft.set_corner_radius_all(6); soft.content_margin_left = 8; soft.content_margin_right = 14; soft.content_margin_top = 5; soft.content_margin_bottom = 5; hero.told.connect(tell); return self

func _process(dt: float) -> void: shown = lerpf(shown, hero.hp, 1.0 - exp(-8.0 * dt)); face.queue_redraw(); visible = not hide_

func pic(id: String) -> Texture2D:
	if not pics.has(id): pics[id] = Items.picture(id)
	return pics[id]

func _text(c: Control, at: Vector2, t: String, size := 16, col := Color.WHITE, wide := -1.0, al := HORIZONTAL_ALIGNMENT_LEFT) -> void: c.draw_string(font, at + Vector2(1, 2), t, al, wide, size, Color(0, 0, 0, 0.75 * col.a)); c.draw_string(font, at, t, al, wide, size, col)

func paint(c: Control) -> void:
	var H := c.size.y; var o := Vector2(26, H - 104); var w := 330.0
	c.draw_rect(Rect2(o - Vector2(2, 2), Vector2(w + 4, 22)), Color(0, 0, 0, 0.75)); c.draw_rect(Rect2(o, Vector2(w, 18)), Color("2a1212")); var k := clampf(hero.hp / hero.top, 0, 1); var s := clampf(shown / hero.top, 0, 1); c.draw_rect(Rect2(o, Vector2(w * maxf(s, k), 18)), Color("e8c48a")); c.draw_rect(Rect2(o, Vector2(w * k, 18)), Color("b3261e") if k > 0.3 else Color("e0402a")); c.draw_rect(Rect2(o, Vector2(w * k, 7)), Color(1, 1, 1, 0.16)); _text(c, o + Vector2(0, 15), "%d / %d" % [roundi(hero.hp), roundi(hero.top)], 14, Color("fff1dc"), w, HORIZONTAL_ALIGNMENT_CENTER)
	var b := hero.bag; c.draw_rect(Rect2(o + Vector2(0, 21), Vector2(w, 4)), Color(0, 0, 0, 0.7)); c.draw_rect(Rect2(o + Vector2(0, 21), Vector2(w * float(b.xp) / b.need(), 4)), Color("62b8ff")); _text(c, o + Vector2(0, -8), "Cai · Cấp %d" % b.level, 19, Color("f0dcb4"))
	if hero.link: _text(c, o + Vector2(0, -8), "Cộng hưởng %d" % hero.link, 15, Color("ffc864"), w, HORIZONTAL_ALIGNMENT_RIGHT)
	var potion := "vp-thuoc_mau" if b.count("vp-thuoc_mau") > 0 or b.count("vp-thuoc_lon") == 0 else "vp-thuoc_lon"; var p := Vector2(o.x + w + 26, H - 122)
	for q in [[b.weapon(), "Space", 0.0, 1.0, ""], ["vp-chuong_tay", "Q", hero.wait.bell, hero.whole.bell, ""], ["tb-ung_gio", "C", hero.wait.dash, hero.whole.dash, ""], [potion, "R", hero.wait.drink, hero.whole.drink, str(b.count("vp-thuoc_mau") + b.count("vp-thuoc_lon"))], ["tb-choang_san", "I", 0.0, 1.0, "!" if b.things.any(func(t): return t.new) else ""]]:
		var r := Rect2(p, Vector2(SLOT, SLOT)); c.draw_rect(r.grow(2), Color(0, 0, 0, 0.7)); c.draw_rect(r, Color(0.11, 0.12, 0.14, 0.92)); var t := pic(q[0]) if q[0] else null; if t: c.draw_texture_rect(t, r.grow(-3), false)
		if q[2] > 0: var x: float = q[2] / q[3]; c.draw_rect(Rect2(p + Vector2(0, SLOT * (1.0 - x)), Vector2(SLOT, SLOT * x)), Color(0.02, 0.03, 0.05, 0.72)); _text(c, p + Vector2(0, 38), "%.1f" % q[2], 19, Color.WHITE, SLOT, HORIZONTAL_ALIGNMENT_CENTER)
		c.draw_rect(r, Color("b08a48") if q[2] <= 0 else Color(0.35, 0.35, 0.36), false, 1.6); _text(c, p + Vector2(0, SLOT + 17), q[1], 14, Color(1, 1, 1, 0.85), SLOT, HORIZONTAL_ALIGNMENT_CENTER); if q[4] != "": _text(c, p + Vector2(0, 16), q[4], 16, Color("ffd890"), SLOT - 5, HORIZONTAL_ALIGNMENT_RIGHT)
		p.x += SLOT + 12
	if is_instance_valid(king) and king.awake and not king.dead:
		var W_ := 620.0; var a := Vector2(c.size.x / 2 - W_ / 2, 58); _text(c, a + Vector2(0, -10), king.tag.text, 22, Color("f2d8a0"), W_, HORIZONTAL_ALIGNMENT_CENTER); c.draw_rect(Rect2(a - Vector2(2, 2), Vector2(W_ + 4, 16)), Color(0, 0, 0, 0.8)); c.draw_rect(Rect2(a, Vector2(W_ * king.late, 12)), Color("e8c48a")); c.draw_rect(Rect2(a, Vector2(W_ * king.hp / king.top, 12)), Color("a8201c"))

func tell(text: String, id := "") -> void:      # a line at the side, gone after a while
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", soft); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.size_flags_horizontal = Control.SIZE_SHRINK_END; var h := HBoxContainer.new(); p.add_child(h); h.add_theme_constant_override("separation", 10)
	if id: var t := TextureRect.new(); t.texture = pic(id); t.custom_minimum_size = Vector2(46, 46); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; h.add_child(t)
	var l := Label.new(); l.text = text; l.add_theme_font_size_override("font_size", 19); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if text.length() > 34 else TextServer.AUTOWRAP_OFF; if text.length() > 34: l.custom_minimum_size.x = 270
	l.add_theme_color_override("font_color", Items.col(id).lightened(0.15) if id and (Items.ALL.has(id) or Items.GOODS.has(id)) else Color("f0e6d2")); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(l); news.add_child(p)
	if news.get_child_count() > 6: news.get_child(0).free()
	var w := p.create_tween(); p.modulate.a = 0; w.tween_property(p, "modulate:a", 1.0, 0.18); w.tween_interval(3.4 + text.length() * 0.03); w.tween_property(p, "modulate:a", 0.0, 0.5); w.tween_callback(p.queue_free)

func shout(text: String, stay := 2.2) -> void: big.text = text; var w := big.create_tween(); w.tween_property(big, "modulate:a", 1.0, 0.3); w.tween_interval(stay); w.tween_property(big, "modulate:a", 0.0, 0.7)
