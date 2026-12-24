class_name Called extends CanvasLayer
## He has forgotten his name. Mari asks for it, he says that he does not remember, "just call me...", and the player writes what he shall be called. It is kept in the bag and stands wherever
## the game speaks of him. Cai is his true name: only the tale says it (Bram, Elen, the ninth memory), never a sign, a title or a description.
## Texts may hold {ten}. What is heard is made from the line as it is written, with {ten} in it, so the English never says a name.
const ASKS := "Cai: Tôi... không nhớ. Hay là cứ gọi tôi là..."      # the line in maps/loi/mo-dau-song-ru.json at which he is given one
const LONG := 16
static var now := ""; static var me: Called; static var true_name: RegEx

static func shown() -> String: return now if now else Names.of("Người Lạ")
static func fit(t: String) -> String:      # for all that is not the tale itself
	t = Names.of(t); if "{ten}" in t: t = t.replace("{ten}", now if now else Names.of("người lạ"))
	if not "Cai" in t: return t
	if true_name == null: true_name = RegEx.create_from_string("\\bCai\\b")
	return true_name.sub(t, shown().replace("$", "$$"), true)
static func tale(t: String) -> String: return Names.of(t).trim_prefix("Cai: ").replace("{ten}", now if now else Names.of("người lạ"))
static func clean(t: String) -> String:
	var o := ""; for c in t: o += c if c.unicode_at(0) >= 32 and not c in "{}[]\\\u007f" else " "
	while "  " in o: o = o.replace("  ", " ")
	return o.strip_edges().left(LONG).strip_edges()

var field := LineEdit.new(); var ok: Button; var bag: Bag; var then := Callable(); var awake := []; var was := false

## The world waits while he is named; those in awake (bodies) go on breathing.
static func open(over: Node, bag_: Bag, words: String, awake_ := [], then_ := Callable()) -> Called:
	if is_instance_valid(me): return me
	me = Called.new(); me.bag = bag_; me.then = then_; over.add_child(me); me._build(over, words)
	for n in awake_ + [Sound.me]: if is_instance_valid(n): me.awake.append([n, n.process_mode]); n.process_mode = Node.PROCESS_MODE_ALWAYS
	me.was = over.get_tree().paused; over.get_tree().paused = true; return me

func _init() -> void: layer = 9; process_mode = Node.PROCESS_MODE_ALWAYS
func _build(over: Node, words: String) -> void:
	var dim := ColorRect.new(); dim.color = Color(0.01, 0.015, 0.03, 0.35); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", Frame.of("bang", 32.0, Vector2(40, 26))); p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); p.grow_horizontal = Control.GROW_DIRECTION_BOTH; p.grow_vertical = Control.GROW_DIRECTION_BEGIN; p.offset_bottom = -170; add_child(p)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 14); p.add_child(v); var t := Label.new(); t.text = "Đặt tên cho nhân vật"; Frame.title(t, 25); v.add_child(t)
	var l := Label.new(); l.text = words; l.add_theme_font_size_override("font_size", 24); l.add_theme_color_override("font_color", Color("efe6d4")); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 760; v.add_child(l); v.add_child(Frame.rule(760))
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); v.add_child(h)
	field.text = now; field.placeholder_text = "Nhập tên, tối đa %d chữ cái" % LONG; field.max_length = LONG; field.custom_minimum_size = Vector2(560, 56); field.size_flags_horizontal = Control.SIZE_EXPAND_FILL; field.add_theme_font_size_override("font_size", 27); field.add_theme_color_override("font_color", Color("ffe2a4")); field.caret_blink = true; field.select_all_on_focus = true
	for s in ["normal", "focus"]: field.add_theme_stylebox_override(s, Frame.of("o_lom", 32.0, Vector2(20, 10)))
	h.add_child(field); ok = over.story.pack._button("Gọi tên này", accept, true); ok.custom_minimum_size = Vector2(186, 56); h.add_child(ok)
	field.text_changed.connect(func(x: String): ok.disabled = clean(x) == ""); field.text_submitted.connect(func(_x): accept()); ok.disabled = clean(now) == ""; field.grab_focus.call_deferred()

func accept() -> void:
	var n := clean(field.text); if n == "": field.grab_focus(); return
	bag.called = n; now = n; bag.changed.emit(); bag.save(); me = null; Sound.flat("nut"); get_tree().paused = was
	for q in awake: if is_instance_valid(q[0]): q[0].process_mode = q[1]
	queue_free(); if then.is_valid(): then.call()
