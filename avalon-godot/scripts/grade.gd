class_name Grade
## How hard the game is: easy, middling, hard, very hard. Chosen on the first screen (menu.gd), kept in user://do-kho.cfg, and taken up by every creature and every boss when a map is opened.
## All its numbers stand here. HARD is the measure the bosses were made for (Rival.WHO, Foe.HARD, King.LIFE), MIDDLING the one of the creatures (maps/quai.json, choi). The warnings on the ground are the same everywhere: whoever sees them gets away.
## Measured with: python tuyen/thu-do-kho.py. A trial says kho=0..3 behind its map; without that it is played as TRIAL, whatever this machine has chosen.
enum {EASY, MIDDLING, HARD, CRUEL}
const NAMES := ["Dễ", "Trung bình", "Khó", "Siêu khó"]
const TELLS := ["Để xem truyện. Quái và trùm yếu hơn, đánh thưa, trùm không nối chiêu.", "Cho người mới. Trùm yếu hơn mức Khó một chút, thỉnh thoảng nối chiêu.", "Mức chuẩn. Trùm nổi giận khi còn nửa máu, quái áp sát đông hơn.", "Cho người đã quen tay. Trùm nổi giận ngay từ đầu, quái đông, trâu và đánh dồn."]
const START := MIDDLING; const TRIAL := HARD; const FILE := "user://do-kho.cfg"
# life, what a blow costs, how far they see, the rest between two blows (less is harder), how many more may press upon him at once, how many more there are
const CREATURES := [[0.8, 0.6, 0.85, 1.35, -1, 1.0], [1.0, 1.0, 1.0, 1.0, 0, 1.0], [1.2, 1.2, 1.1, 0.9, 1, 1.1], [1.5, 1.6, 1.2, 0.75, 2, 1.15]]
# what an elite has on top of that: life, what a blow costs, rest
const ELITES := [[1.0, 1.0, 1.0], [1.1, 1.1, 1.0], [1.6, 1.8, 0.77], [2.25, 1.75, 0.62]]
# life, what a blow costs, the rest between two skills, how often one skill follows hard upon another once he is roused, below which share of his life he is roused
const BOSSES := [[0.7, 0.6, 1.4, 0.0, 0.0], [0.85, 0.8, 1.15, 0.25, 0.5], [1.0, 1.0, 1.0, 0.45, 0.5], [1.1, 1.1, 0.9, 0.55, 2.0]]
enum {LIFE, HARM, SEES, REST, PRESS, MANY}      # of CREATURES
enum {B_LIFE, B_HARM, B_REST, B_LINK, B_ROUSED}      # of BOSSES
static var now := -1; static var file := FILE      # file: a trial puts its own here

static func at() -> int:
	if now < 0: now = _read()
	return now
## guard: they stand on the map of a boss. There he is what is hard, and from HARD on they are one measure lower.
static func crowd(guard: bool) -> int: return at() - 1 if guard and at() >= HARD else at()
static func creature(what: int, guard := false) -> float: return CREATURES[crowd(guard)][what]
static func of(b: Beast, what: int, guard := false) -> float: return creature(what, guard) * (ELITES[crowd(guard)][{LIFE: 0, HARM: 1, REST: 2}[what]] if b.elite else 1.0)
static func boss(what: int) -> float: return BOSSES[at()][what]
static func _read() -> int:
	var words := Array(OS.get_cmdline_user_args()); for a: String in words: if a.begins_with("kho="): return clampi(int(a.substr(4)), 0, 3)
	if not "menu" in words and words.any(func(a: String): return not a.ends_with(".json")): return TRIAL
	var c := ConfigFile.new(); return clampi(int(c.get_value("do_kho", "muc", START)), 0, 3) if c.load(file) == OK else START
static func choose(n: int, keep := true) -> void:
	now = clampi(n, 0, 3); if not keep: return
	var c := ConfigFile.new(); c.set_value("do_kho", "muc", now); c.save(file)

## The choice as the first screen shows it: four buttons, and below them what the chosen one means. dress: how the buttons of that screen look.
static func choice(dress: Callable) -> Control:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 3); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 6); h.alignment = BoxContainer.ALIGNMENT_END; v.add_child(h)
	var t := Label.new(); t.text = "Độ khó"; t.add_theme_font_size_override("font_size", 17); t.modulate = Color(1, 1, 1, 0.75); h.add_child(t); var said := Label.new(); said.add_theme_font_size_override("font_size", 14); said.modulate = Color(1, 1, 1, 0.55); said.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; v.add_child(said); var all: Array[Button] = []
	var show := func() -> void: said.text = TELLS[at()]; for i in 4: all[i].set_pressed_no_signal(i == at())
	for i in 4:
		var b := Button.new(); b.name = "kho%d" % i; b.text = NAMES[i]; b.tooltip_text = TELLS[i]; b.toggle_mode = true; b.add_theme_font_size_override("font_size", 16); b.custom_minimum_size = Vector2(104, 32); dress.call(b, Color(1, 1, 1, 0.03))
		for st in ["normal", "hover", "pressed", "hover_pressed", "focus"]: b.get_theme_stylebox(st).set_content_margin_all(4)
		b.pressed.connect(func(): choose(i); show.call()); h.add_child(b); all.append(b)
	show.call(); return v
