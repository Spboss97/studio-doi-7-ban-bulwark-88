class_name Frame
extends StyleBox
## A painted frame (giao-dien/, made by nan/khung.py) round a window, a field, a button or a cell. The picture is drawn at twice its size on the screen; its rim keeps its width, its middle is stretched.
static var made := {}; static var face: Font
var pic: Texture2D; var cut := 24.0; var scale := 0.5; var out := 0.0; var over: Frame      # cut: width of the rim in the picture; out: how far it reaches beyond the thing; over: laid on top

static func art(n: String) -> Texture2D: return load("res://giao-dien/%s.png" % n)
static func of(n: String, cut_ := 24.0, pad := Vector2(8, 5), scale_ := 0.5, out_ := 0.0) -> Frame:
	var k := "%s %s %s %s %s" % [n, cut_, pad, scale_, out_]; if made.has(k): return made[k]
	var f := Frame.new(); f.pic = art(n); f.cut = cut_; f.scale = scale_; f.out = out_; f.content_margin_left = pad.x; f.content_margin_right = pad.x; f.content_margin_top = pad.y; f.content_margin_bottom = pad.y; made[k] = f; return f
## A cell: rank -1 empty, -2 shut, 0 to 4 as the thing in it is rare; light: "" | "o_re" under the mouse | "o_chon" chosen
static func cell(rank: int, light := "", side := 76.0) -> Frame:
	var k := "cell %d %s %d" % [rank, light, side]; if made.has(k): return made[k]
	var f := Frame.new(); f.pic = art("o_trong" if rank == -1 else "o_khoa" if rank == -2 else "o_%d" % rank); f.cut = 34.0; f.scale = clampf(side / 160.0, 0.3, 0.6); f.set_content_margin_all(5)
	if light: f.over = of(light, 44.0, Vector2.ZERO, f.scale, 16.0 * f.scale)
	made[k] = f; return f
static func title(l: Label, size: int, col := Color("ffe2a4")) -> Label:      # letters as a carver would cut them
	if face == null: var v := FontVariation.new(); v.base_font = load("res://giao-dien/chu/Alegreya.ttf"); v.variation_opentype = {"wght": 700}; face = v
	l.add_theme_font_override("font", face); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85)); l.add_theme_constant_override("shadow_offset_y", 2); return l
static func rule(wide: float) -> TextureRect: var t := TextureRect.new(); t.texture = art("vach"); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.custom_minimum_size = Vector2(wide, 10); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; return t
static func field(at: Vector2, size: Vector2) -> Panel: var p := Panel.new(); p.position = at; p.size = size; p.add_theme_stylebox_override("panel", of("o_lom", 32.0)); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; return p
## A whole painted window, with the plate for its name that stands 30 above it.
static func window(root: Control, n: String, wide: float) -> TextureRect:
	var t := TextureRect.new(); t.texture = art(n); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.position = Vector2(0, -30); t.size = Vector2(wide, t.texture.get_height() * wide / t.texture.get_width()); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(t); root.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var th := Theme.new(); th.set_stylebox("panel", "TooltipPanel", of("bang", 32.0, Vector2(16, 11))); th.set_font_size("font_size", "TooltipLabel", 16); th.set_color("font_color", "TooltipLabel", Color("f0e4cc"))
	for k in [["scroll", Color(0, 0, 0, 0.45)], ["grabber", Color("7a5c30")], ["grabber_highlight", Color("b48c4c")], ["grabber_pressed", Color("d8b068")]]: var s := StyleBoxFlat.new(); s.bg_color = k[1]; s.set_corner_radius_all(4); s.content_margin_left = 4; s.content_margin_right = 4; th.set_stylebox(k[0], "VScrollBar", s)
	root.theme = th; return t

func _draw(ci: RID, rect: Rect2) -> void:
	var r := rect.grow(out); var e := minf(cut * scale, minf(r.size.x, r.size.y) / 2.0); var w := Vector2(pic.get_size()); var id := pic.get_rid()
	var X := [r.position.x, r.position.x + e, r.end.x - e, r.end.x]; var Y := [r.position.y, r.position.y + e, r.end.y - e, r.end.y]; var U := [0.0, cut, w.x - cut, w.x]; var V := [0.0, cut, w.y - cut, w.y]
	for i in 3: for j in 3: if X[i + 1] > X[i] and Y[j + 1] > Y[j]: RenderingServer.canvas_item_add_texture_rect_region(ci, Rect2(X[i], Y[j], X[i + 1] - X[i], Y[j + 1] - Y[j]), id, Rect2(U[i], V[j], U[i + 1] - U[i], V[j + 1] - V[j]), Color.WHITE, false, true)
	if over: over._draw(ci, rect)
