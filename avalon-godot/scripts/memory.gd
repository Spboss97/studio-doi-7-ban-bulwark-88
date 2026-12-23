class_name Memory extends CanvasLayer
## The ten shards of what Cai has forgotten (COT-TRUYEN-MO-DAU.md, 6). The king of a chapter falls, its bell rings again, the picture darkens and one line comes back to him.
## Shown once for each chapter; what was seen is kept in the bag under "ky-uc-N". The world goes on behind it: nothing is taken from the player's hands.
const LINES := ["Ta đã bước trên một mảnh sân đá đen.", "Có người đếm. Đến chín thì ngừng.", "Có kẻ gọi ta là Người Giữ Cổng.", "\"Nó là do ta tạo ra.\"", "Trên tháp có một bóng áo trắng.",
	"Nước khép lại trên đầu ta.", "Ghế ấy vẫn trống.", "Mỗi lần chuông ngân, giáp ta lại sáng.", "Dưới vương miện không có ai."]
const AFTER := {8: [["Kỵ Sĩ Quạ", "Đừng giơ thương. Lần này ta đến để tháo mũ."], ["Cai", "...Cha?"], ["Kỵ Sĩ Quạ", "Cha không ra lệnh đốt. Nhưng cha đã không kịp ngăn."]]}      # who else speaks once this chapter is won
const STAY := 4.2
var dark := ColorRect.new(); var small := Label.new(); var line := Label.new()

static func key(chapter: int) -> String: return "ky-uc-%d" % chapter

func _init() -> void:
	layer = 6
	dark.color = Color(0.015, 0.02, 0.035, 0.0); dark.set_anchors_preset(Control.PRESET_FULL_RECT); dark.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(dark)
	for l in [small, line]:
		l.set_anchors_preset(Control.PRESET_HCENTER_WIDE); l.anchor_top = 0.42; l.anchor_bottom = 0.42; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.modulate.a = 0.0
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); l.add_theme_constant_override("shadow_offset_y", 2); add_child(l)
	small.offset_top = -46; small.add_theme_font_size_override("font_size", 20); small.add_theme_color_override("font_color", Color("c9a55c"))
	line.add_theme_font_size_override("font_size", 36); line.add_theme_color_override("font_color", Color("f3ead6"))

func tell(chapter: int) -> void:
	var all: Array = [["Hồi chuông thứ %d ngân lại" % chapter, LINES[chapter - 1]]] + AFTER.get(chapter, [])
	var w := create_tween(); w.tween_interval(1.6); w.tween_property(dark, "color:a", 0.72, 0.9)
	for q in all:
		w.tween_callback(func(): small.text = q[0]; line.text = q[1])
		w.tween_property(small, "modulate:a", 1.0, 0.5); w.parallel().tween_property(line, "modulate:a", 1.0, 0.9); w.tween_interval(STAY - 1.6)
		w.tween_property(small, "modulate:a", 0.0, 0.5); w.parallel().tween_property(line, "modulate:a", 0.0, 0.5)
	w.tween_property(dark, "color:a", 0.0, 1.0); w.tween_callback(queue_free)
