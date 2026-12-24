class_name Cog
extends Button
## The cogwheel beside the small map: opens the settings, as F10 does.
func _ready() -> void: custom_minimum_size = Vector2(46, 46); focus_mode = Control.FOCUS_NONE; flat = true; tooltip_text = "Cài đặt (F10)"; mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
func _draw() -> void:
	var c := size / 2; var on := is_hovered(); draw_circle(c, 22, Color(0.05, 0.045, 0.04, 0.78), true, -1, true); draw_arc(c, 21, 0, TAU, 40, Color("8a6a34") if not on else Color("e8bc64"), 2.0, true); var col := Color("d8b878") if not on else Color("fff0c8"); var p := PackedVector2Array()
	for i in 8: for q in [[-0.23, 9.5], [-0.15, 14.0], [0.15, 14.0], [0.23, 9.5]]: p.append(c + Vector2.from_angle(i * TAU / 8 + q[0]) * q[1])
	draw_colored_polygon(p, col); draw_circle(c, 4.6, Color(0.07, 0.06, 0.05), true, -1, true)
