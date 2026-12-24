class_name Merit
extends CanvasLayer
## The points of Cai (Tab): two for every level, put by the player into five things. How much each gives grows slower the more is in it; none stands higher than his level. At a fire he can take them all back and choose again. Bag.stats adds what they give, so the blows, the bell, the friends and the creatures beside him all go by it.

const STATS := ["Sức mạnh", "Thể lực", "Bền bỉ", "Khéo léo", "Tinh thần"]
const PICS := ["vk-kiem_linh", "vp-thuoc_mau", "tb-khien_diem", "tb-ung_gio", "vp-chuong_tay"]
const GIVE := [{"cong": 60.0}, {"mau": 120.0}, {"thu": 20.0}, {"chi": 15.0, "nhanh": 10.0, "luot": 20.0}, {"nang": 60.0, "chuong": 30.0}]      # what each would come to with endless points; 15 points give half
const TELLS := ["Đòn đánh, chiêu và tiếng chuông mạnh hơn", "Nhiều máu hơn", "Mỗi đòn trúng người đau ít hơn", "Chí mạng nhiều hơn, chạy và lướt nhanh hơn", "Nhiều năng lượng hơn, tiếng chuông vang xa hơn"]
const EACH := 2; const HALF := 15.0
var story: Node3D; var root := PanelContainer.new(); var rows := VBoxContainer.new(); var sums := {}; var sure := false

# ---------------------------------------------------------------- the points themselves, in the bag
static func none() -> Array: return [0, 0, 0, 0, 0]
static func spent(l: Array) -> int: return l.reduce(func(a, b): return a + b, 0)
static func left(b: Bag) -> int: return 0 if b.dream else EACH * (b.level - 1) - spent(b.merit)
static func gives(l: Array) -> Dictionary:
	var s := {}; for i in STATS.size(): for k: String in GIVE[i]: s[k] = GIVE[i][k] * l[i] / (l[i] + HALF)
	return s
static func clean(v: Variant, level: int) -> Array:      # as it was saved; more than he could have is no choice at all
	if not v is Array or v.size() != STATS.size(): return none()
	var l: Array = v.map(func(x): return clampi(int(x), 0, level) if x is float or x is int else 0); return l if spent(l) <= EACH * (level - 1) else none()

func spend(i: int, n := 1) -> String:      # why not, or ""
	var b: Bag = story.bag; n = mini(n, mini(left(b), b.level - int(b.merit[i])))
	if n <= 0: return "Chưa có điểm. Mỗi cấp được 2 điểm." if left(b) <= 0 else "Mỗi chỉ số không cao hơn cấp của Cai."
	b.merit[i] += n; b.changed.emit(); return ""
func may_unlearn() -> bool: return story.brood.near_fire() and not story.brood.hunted()
func unlearn() -> String:
	if not may_unlearn(): return "Hãy đến bên lửa trại, lúc không có quái đuổi theo."
	story.bag.merit = none(); story.bag.changed.emit(); return ""
func risen() -> void: var n := left(story.bag); if n > 0: story.hud.tell("Có %d điểm chỉ số. Nhấn Tab để cộng." % n, PICS[0])

# ---------------------------------------------------------------- the window
func _init() -> void: layer = 5; visible = false; process_mode = Node.PROCESS_MODE_ALWAYS
func begin(s: Node3D) -> Merit:
	story = s; name = "diem"; add_to_group("diem"); var dim := ColorRect.new(); dim.color = Color(0, 0, 0, 0.5); dim.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(dim)
	root.add_theme_stylebox_override("panel", Frame.of("khung", 215.0, Vector2(46, 42))); add_child(root); root.add_child(rows); rows.add_theme_constant_override("separation", 12); return self
func open() -> void:
	if visible or story.hero.down or story.hero.busy or story.world.film != null: return
	Sound.flat("nut"); visible = true; story.hero.busy = true; get_tree().paused = true; sure = false; fill()
func close() -> void: Sound.flat("nut"); visible = false; story.hero.busy = false; get_tree().paused = false
func _input(e: InputEvent) -> void: if visible and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_TAB, KEY_ESCAPE]: close(); get_viewport().set_input_as_handled()
func _unhandled_input(e: InputEvent) -> void: if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_TAB and not e.alt_pressed: open()

func fill(why := "") -> void:
	for q in rows.get_children(): rows.remove_child(q); q.queue_free()
	var P: BagUi = story.pack; var b: Bag = story.bag; var n := left(b); var top := HBoxContainer.new(); rows.add_child(top); var t := Frame.title(P._label("Chỉ số của Cai"), 30); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; top.add_child(t); top.add_child(P._button("Đóng  (Tab)", close))
	var head := HBoxContainer.new(); head.add_theme_constant_override("separation", 26); rows.add_child(head); head.add_child(P._label("Cấp %d" % b.level, 21, Color("f0dcb4"))); head.add_child(P._label("Điểm chưa cộng: %d" % n, 21, Color("8fe0a0") if n > 0 else Color(1, 1, 1, 0.5))); head.add_child(P._label("Mỗi cấp được 2 điểm.", 16, Color(1, 1, 1, 0.5)))
	var two := HBoxContainer.new(); two.add_theme_constant_override("separation", 26); rows.add_child(two); var list := VBoxContainer.new(); list.add_theme_constant_override("separation", 8); two.add_child(list)
	for i in STATS.size(): list.add_child(_row(P, b, i, n))
	var side := PanelContainer.new(); side.add_theme_stylebox_override("panel", Frame.of("o_lom", 32.0, Vector2(24, 20))); two.add_child(side); var v := VBoxContainer.new(); v.custom_minimum_size.x = 330; v.add_theme_constant_override("separation", 13); side.add_child(v); v.add_child(P._label("Tổng cộng", 21, Color("f0dcb4"))); v.add_child(P._label("Từ cấp, trang bị và điểm", 14, Color(1, 1, 1, 0.5))); sums = {}
	for q in table(b.stats(), b.level): var h := HBoxContainer.new(); var a := P._label(q[0], 17, Color(1, 1, 1, 0.68)); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(a); var now := P._label(q[1], 17, Color("f2e2c0")); h.add_child(now); v.add_child(h); sums[q[0]] = [now, q[1]]
	var low := HBoxContainer.new(); low.add_theme_constant_override("separation", 18); rows.add_child(low); var some := spent(b.merit) > 0
	low.add_child(P._button("Cộng lại từ đầu?" if sure else "Cộng lại từ đầu", func():
		if not sure: sure = true; fill(); return
		sure = false; fill(unlearn()), false, not some or not may_unlearn()))
	var hint := P._label("Đổi lại điểm ở bên lửa trại, không mất gì.", 15, Color(1, 1, 1, 0.5)); hint.size_flags_vertical = Control.SIZE_SHRINK_CENTER; low.add_child(hint)
	rows.add_child(P._label(why if why else " ", 18, Color("ff9a78"))); root.reset_size(); root.position = (root.get_viewport_rect().size - root.get_combined_minimum_size()) * 0.5

func _row(P: BagUi, b: Bag, i: int, n: int) -> Control:
	var card := PanelContainer.new(); card.add_theme_stylebox_override("panel", Frame.of("o_lom", 32.0, Vector2(18, 10))); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 16); card.add_child(h); h.add_child(P._framed(PICS[i], 64))
	var v := VBoxContainer.new(); v.custom_minimum_size.x = 410; v.add_theme_constant_override("separation", 2); v.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(v); v.add_child(P._label(STATS[i], 20, Color("f0dcb4"))); v.add_child(P._label(TELLS[i], 15, Color(1, 1, 1, 0.55)))
	var g := gives(b.merit); var l := []; for k: String in GIVE[i]: l.append(Names.of(SHORT[k]) % roundi(g[k]))
	v.add_child(P._label("  ·  ".join(l), 15, Color("9fd0ff"))); var c := P._label(str(int(b.merit[i])), 26, Color.WHITE); c.custom_minimum_size.x = 44; c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; c.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(c)
	var full: bool = b.merit[i] >= b.level
	for more in [1, 5]:
		var u := P._button("+%d" % more, func(): sure = false; fill(spend(i, more)), n > 0 and not full, n <= 0 or full); u.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(u)
		u.mouse_entered.connect(foresee.bind(i, more)); u.mouse_exited.connect(foresee.bind(i, 0))
	return card
const SHORT := {"cong": "Tấn công +%d%%", "mau": "Máu +%d", "thu": "Giảm sát thương %d%%", "chi": "Chí mạng +%d%%", "nhanh": "Tốc độ +%d%%", "luot": "Hồi lướt -%d%%", "nang": "Năng lượng +%d", "chuong": "Tầm chuông +%d%%"}

static func table(s: Dictionary, level: int) -> Array: return [["Máu", "%d" % roundi(120 + s.mau)], ["Tấn công", "+%d%%" % roundi(s.cong)], ["Giảm sát thương", "%d%%" % roundi(minf(s.thu, 60))], ["Chí mạng", "%d%%" % roundi(s.chi)], ["Tốc độ", "%+d%%" % roundi(s.nhanh)], ["Hồi lướt", "-%d%%" % roundi(s.luot)], ["Năng lượng", "%d" % roundi(99 + level + s.nang)], ["Tầm chuông", "+%d%%" % roundi(s.chuong)]]
func foresee(i: int, n: int) -> void:      # with the pointer on a button: what he would be
	var b: Bag = story.bag; n = clampi(mini(n, b.level - int(b.merit[i])), 0, maxi(0, left(b))); b.merit[i] += n; var l := table(b.stats(), b.level); b.merit[i] -= n
	for q in l: var c: Array = sums.get(q[0], []); if c and is_instance_valid(c[0]): var on: bool = q[1] != c[1]; c[0].text = "%s → %s" % [c[1], q[1]] if on else c[1]; c[0].add_theme_color_override("font_color", Color("8fe0a0") if on else Color("f2e2c0"))
