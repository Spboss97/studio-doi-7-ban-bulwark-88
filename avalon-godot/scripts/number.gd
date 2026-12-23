class_name Number
extends Label3D
## How hard a blow was: rises, and is gone.

static func show_(where: Node, at: Vector3, n: float, strong := false, col := Color("fff0d0")) -> void:
	var l := Number.new(); l.text = str(roundi(n)); l.font_size = 72 if strong else 52; l.pixel_size = 0.0046; l.outline_size = 14; l.modulate = Color("ffc04a") if strong else col; l.outline_modulate = Color(0.05, 0.02, 0.0, 0.9); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 60; l.outline_render_priority = 59; where.add_child(l); l.global_position = at + Vector3(randf_range(-0.2, 0.2), 0, 0)
	var t := l.create_tween().set_parallel(); t.tween_property(l, "position:y", at.y + 0.75, 0.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); t.tween_property(l, "modulate:a", 0.0, 0.3).set_delay(0.42); t.tween_property(l, "outline_modulate:a", 0.0, 0.3).set_delay(0.42); t.chain().tween_callback(l.queue_free)
