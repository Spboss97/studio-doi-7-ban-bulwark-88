class_name MenuTalk
extends CanvasLayer
## To talk with somebody who has more to say than one line: the people of the towns and cities (maps/pho/*.json) and whoever asks for something (scripts/errand.gd).
## What he says stands above, what Cai may answer below it: the keys 1 to 9, the mouse, E to go on, Esc to leave.

static var book := {}
static func person(map: String, code: String) -> Dictionary:      # name, title, body, like, shop, rest, hello, ask, idle, sex, age; and id, voice
	if book.is_empty(): for f in ["tran", "thanh"]: book.merge(JSON.parse_string(FileAccess.get_file_as_string("res://maps/pho/%s.json" % f)))
	if not book.has(map) or not book[map].has(code): return {}
	var p: Dictionary = book[map][code].duplicate(); p.id = "nguoi:" + code; p.code = code; p.voice = "%s-%s" % [map, code]; return p

const TRADES := {"ren": ["Rèn trang bị", "ren"], "thuoc": ["Bào chế thuốc", "thuoc"]}
var world: Node3D; var story: Adventure; var who: Folk; var queue := []; var then := Callable(); var choices := []; var shut := 0.0; var life := 0.0; var said := ""; static var heard := {}
var root := PanelContainer.new(); var name_ := Label.new(); var trade := Label.new(); var words := Label.new(); var list := GridContainer.new()

func _init() -> void: layer = 3; visible = false
func begin(w: Node3D) -> void:
	world = w; story = w.story; root.add_theme_stylebox_override("panel", Frame.of("bang", 32.0, Vector2(34, 22))); root.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); root.grow_horizontal = Control.GROW_DIRECTION_BOTH; root.grow_vertical = Control.GROW_DIRECTION_BEGIN; root.offset_bottom = -34; add_child(root)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 9); root.add_child(v); var top := HBoxContainer.new(); top.add_theme_constant_override("separation", 14); v.add_child(top); Frame.title(name_, 25); top.add_child(name_)
	trade.add_theme_font_size_override("font_size", 17); trade.add_theme_color_override("font_color", Color("b9a684")); trade.size_flags_vertical = Control.SIZE_SHRINK_END; top.add_child(trade)
	words.add_theme_font_size_override("font_size", 23); words.add_theme_color_override("font_color", Color("efe6d4")); words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; words.custom_minimum_size = Vector2(980, 64); v.add_child(words)
	v.add_child(Frame.rule(980)); list.columns = 2; list.add_theme_constant_override("h_separation", 12); list.add_theme_constant_override("v_separation", 6); v.add_child(list)

func open(f: Folk) -> void:
	if visible or shut > 0 or story.hero.down or story.hero.busy: return
	who = f; world.partner = f; world.box.visible = false; world.aside_ = 0.0; f.talking = true; f.telling = true; f.body.hold("talk"); f.body.look_to(story.hero.body, 0.9); story.hero.busy = true; story.hero.body.look_to(f.body); life = story.hero.hp
	if story.hero.sits.is_empty(): story.hero.facing = atan2(f.global_position.x - story.hero.global_position.x, f.global_position.z - story.hero.global_position.z)
	visible = true; Sound.flat("noi"); trade.text = f.person.get("title", "")
	if f.person.has("quest"): world.errand.speak(f.person.quest, close)
	else: var met: bool = heard.has(f.person.voice); heard[f.person.voice] = 1; home(f.person.hello[1 if met and f.person.hello.size() > 1 else 0])

func close() -> void:
	if not visible: return
	visible = false; shut = 0.3; queue = []; choices = []; Voice.hush(); story.hero.busy = false; story.hero.body.look_to(null)
	if is_instance_valid(who): who.telling = false; who.hush()
	if world.partner == who: world.partner = null

# ---------------------------------------------------------------- what is shown
func _show(t: String) -> void:
	said = t; name_.text = Called.shown() if t.begins_with("Cai: ") else who.person.name; trade.visible = not t.begins_with("Cai: "); words.text = Called.tale(t); Voice.say(who.person.voice, t)

func say(l: Array, then_: Callable) -> void:      # line after line, then that
	queue = l.duplicate(); then = then_; next()
func next() -> void:
	if queue: _show(queue.pop_front()); _offer([["Tiếp", next]], true); return
	var f := then; then = Callable()
	if f.is_valid(): f.call()

func ask(t: String, l: Array) -> void: _show(t); _offer(l)      # l: [what Cai answers, what then, its colour]
func _offer(l: Array, plain := false) -> void:
	choices = l; story.pack._clear(list); list.columns = 1 if plain or l.size() < 3 else 2
	for i in l.size():
		var b: Button = story.pack._button(("E   " if plain else "%d.  " % (i + 1) if i < 9 else "") + String(l[i][0]), choose.bind(i)); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.custom_minimum_size = Vector2(980 if list.columns == 1 else 484, 38); if l[i].size() > 2: b.add_theme_color_override("font_color", l[i][2])
		list.add_child(b)
	root.reset_size()
func choose(i: int) -> void:
	if visible and i < choices.size(): var f: Callable = choices[i][1]; f.call()

# ---------------------------------------------------------------- somebody of a town
func home(t := "") -> void:
	var p := who.person; var l := []
	if p.get("shop", "") in Shop.KINDS: l.append(["Mua bán", func(): close(); story.shop.open(p, world.key), Color("ffd98a")])
	if TRADES.has(p.code): l.append([TRADES[p.code][0], func(): close(); story.trade.ui.open(TRADES[p.code][1]), Color("ffd98a")])
	if p.get("rest"): l.append(["Thuê phòng nghỉ (%d vàng)" % int(p.rest), _rest, Color("bfe4ff")])
	l.append_array(world.errand.offers(p.code, home))
	for q in p.get("ask", []): var k: String = p.voice + q[0]; l.append([q[0], func(): heard[k] = 1; say(q.slice(1), home), Color(1, 1, 1, 0.5) if heard.has(k) else Color("e8dcc4")])
	if p.get("idle"): l.append(["Chuyện phiếm", func(): _show(p.idle[(p.idle.find(said) + 1 + randi() % maxi(1, p.idle.size() - 1)) % p.idle.size()])])
	l.append(["Tạm biệt", close])
	if t: ask(t, l)
	else: _offer(l)

func _rest() -> void:
	var h: Hero = story.hero; var fee := int(who.person.rest)
	if not story.bag.take("vp-dong_vang", fee): story.hud.tell("Không đủ vàng, cần %d" % fee, "vp-dong_vang"); return
	close(); h.hp = h.top; h.vigor = h.full; h.ills.clear(); story.unsaved = 0.5; Sound.flat("mac"); story.hud.shout("Cai ngủ một giấc ngon", 1.8); story.hud.tell("Máu và sức đã đầy lại"); h.cast(Spells.shine(h.global_position, Color("bfe8ff"), 0.9))

func _process(dt: float) -> void:
	shut = maxf(0.0, shut - dt); if not visible: return
	if not is_instance_valid(who) or story.hero.down or story.hero.hp < life - 0.5: close(); return      # struck while he talks: he is free at once
	life = minf(life, story.hero.hp)

func _input(e: InputEvent) -> void:
	if not visible or not (e is InputEventKey and e.pressed): return
	var k: Key = e.keycode if e.keycode != KEY_NONE else e.physical_keycode
	if e.echo and k != KEY_ESCAPE: get_viewport().set_input_as_handled(); return
	if k >= KEY_1 and k <= KEY_9: choose(k - KEY_1)
	elif k == KEY_ESCAPE: close()
	elif k not in [KEY_E, KEY_ENTER, KEY_SPACE]: return
	elif choices.size() == 1: choose(0)
	get_viewport().set_input_as_handled()
