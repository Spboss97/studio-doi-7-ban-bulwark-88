class_name Party
extends CanvasLayer
## Who goes with Cai (P): one friend, or nobody. Whom he has not met yet is shown dark, with the chapter he lives in.

var story: Node3D; var root := PanelContainer.new(); var rows := VBoxContainer.new(); var note: Label; var views := []

func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS

func begin(s: Node3D) -> Party:
	story = s; var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.5); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.add_theme_stylebox_override("panel", s.pack._box(BagUi.INK, BagUi.GOLD, 2, 26)); add_child(root); root.add_child(rows); rows.add_theme_constant_override("separation", 12); return self

func open() -> void:
	if story.hero.down or story.hero.busy: return
	Sound.flat("nut"); visible = true; story.hero.busy = true; get_tree().paused = true; fill()
func close() -> void: Sound.flat("nut"); visible = false; story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_P, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()

func fill(why := "") -> void:
	for q in rows.get_children(): rows.remove_child(q); q.queue_free()
	var P: BagUi = story.pack; var bag: Bag = story.bag; var top := HBoxContainer.new(); rows.add_child(top); var t := P._label("Đồng đội đi cùng", 28, Color("f2e2c0")); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(t); top.add_child(P._button("Đóng  (P)", close))
	rows.add_child(P._label("Chỉ một người đi cùng Cai. Đổi người khi quanh đây không có quái đuổi theo.", 16, Color(1, 1, 1, 0.6)))
	var roll := ScrollContainer.new(); roll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; roll.custom_minimum_size = Vector2(980, minf(620.0, root.get_viewport_rect().size.y - 250.0)); rows.add_child(roll); var list := VBoxContainer.new(); list.size_flags_horizontal = Control.SIZE_EXPAND_FILL; list.add_theme_constant_override("separation", 10); roll.add_child(list)      # eight are more than the screen holds
	for id in Ally.ALL:
		var a: Dictionary = Ally.ALL[id]; var met: bool = bag.friends.has(id); var on: bool = bag.ally == id; var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 18); var card := PanelContainer.new(); card.add_theme_stylebox_override("panel", P._box(Color(0.16, 0.13, 0.08) if on else Color(0.10, 0.105, 0.115), BagUi.GOLD if on else Color(1, 1, 1, 0.12), 2 if on else 1, 14)); card.add_child(h); list.add_child(card)
		var pic := TextureRect.new(); pic.texture = Items.picture(a.pic); pic.custom_minimum_size = Vector2(72, 72); pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; pic.modulate = Color.WHITE if met else Color(0.25, 0.25, 0.28); h.add_child(pic)
		var v := VBoxContainer.new(); v.custom_minimum_size.x = 640; h.add_child(v); v.add_child(P._label("%s · %s" % [a.name, a.role], 22, Color("f0dcb4") if met else Color(1, 1, 1, 0.45)))
		if met:
			var n := int(bag.friends[id]); var k := Ally.level(n); v.add_child(P._label(a.does, 17, Color("e8e0d0"), 640)); v.add_child(P._label("R · %s: %s Hồi chiêu %d giây." % [a.skill, a.tells, roundi(a.cool * (1.0 - 0.05 * k))], 17, Color("9fd0ff"), 640))
			v.add_child(P._label("Thân thiết %d/5%s" % [k, "  (hạ thêm %d quái cùng nhau để lên bậc)" % (Ally.STEPS[k] - n) if k < 5 else ""], 15, Color("d8b45a")))
		else: v.add_child(P._label("Chưa gặp. Hãy nói chuyện với người này %s." % a.get("where", "ở chương %d" % a.land), 17, Color(1, 1, 1, 0.45)))
		var b := P._button("Đang đi cùng" if on else "Mời đi cùng", _take.bind(id), on, on or not met); b.custom_minimum_size.x = 150; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(b)
	var last := HBoxContainer.new(); last.add_theme_constant_override("separation", 18); rows.add_child(last); last.add_child(P._button("Đi một mình", _take.bind(""), bag.ally == "", bag.ally == ""))
	if why: rows.add_child(P._label(why, 18, Color("ff9a78")))
	root.reset_size(); root.position = (root.get_viewport_rect().size - root.get_combined_minimum_size()) * 0.5

func _take(id: String) -> void:
	var why: String = story.invite(id); if why: fill(why)
	else: close()
