class_name Speech
extends Control
## What is said, as it is shown: his words, large, that come one after another; small in the lower left corner the face of whoever speaks, alive, in a round frame, with his name and what he is; and what one may answer, above it at the right.
## scripts/world.gd has one for those who say a line and go on, scripts/menu_talk.gd one for those one stays with. The frames are painted by nan/khung.py (noi, anh, chon).

const WIDE := Vector2(620, 1300); const FACE := 64.0; const FOOT := 54.0; const HEAD := 36.0; const LETTER := 35; const MOST := 5      # it is as wide as what is said needs, between these two; FOOT: from the middle of the strip where he is named to the lower edge; MOST: so many lines, then the letters grow smaller
const FAST := 34.0      # how many letters come in a second, one by one; with a voice as many as he needs to end with it
static var hand: Font; static var on := false      # on: one stays and talks, so the bars, the map and the clock step aside
var words := Label.new(); var name_ := Label.new(); var title := Label.new(); var bag: Bag
var shade := TextureRect.new(); var card := Control.new(); var foot := HBoxContainer.new(); var portrait := TextureRect.new(); var ring := TextureRect.new(); var more := Label.new(); var list := Control.new()
var view := SubViewport.new(); var eye := Camera3D.new(); var dolls := {}; var doll: Actor; var shown := 999.0; var life := 0.0; var passing := false; var at_ := Vector3.ZERO; var rows := []; var glow := 0.0; var now_ := Vector2(620, 180); var goal := Vector2(620, 180); var back := Panel.new(); var line := Frame.rule(500); var pace := FAST; var paced := false

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; visible = false
	if hand == null: hand = load("res://giao-dien/chu/loi.tres")
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.45, 1.0]); g.colors = PackedColorArray([Color(0.01, 0.01, 0.02, 0.0), Color(0.01, 0.01, 0.02, 0.42), Color(0.01, 0.01, 0.02, 0.86)]); var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill_from = Vector2(0, 0); gt.fill_to = Vector2(0, 1); gt.width = 8; gt.height = 256
	shade.texture = gt; shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; shade.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); shade.offset_top = -430; add_child(shade)
	add_child(card); back.add_theme_stylebox_override("panel", Frame.of("noi", 170.0, Vector2.ZERO)); card.add_child(back)
	portrait.size = Vector2(FACE, FACE); portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; portrait.pivot_offset = portrait.size / 2; var m := ShaderMaterial.new(); m.shader = Shader.new()
	m.shader.code = "shader_type canvas_item;\nvoid fragment() { vec2 p = UV - 0.5; float r = length(p) * 2.0; vec3 c = texture(TEXTURE, UV).rgb; c *= 1.0 - 0.62 * smoothstep(0.55, 1.0, r); COLOR = vec4(c, 1.0 - smoothstep(0.985, 1.0, r)); }"
	portrait.material = m; card.add_child(portrait); ring = _pic("anh", Vector2(FACE, FACE) * 1.5); card.add_child(ring)
	line.custom_minimum_size = Vector2(10, 10); line.modulate.a = 0.75; card.add_child(line); foot.add_theme_constant_override("separation", 14); foot.size = Vector2(900, 40); card.add_child(foot); Frame.title(name_, 22); name_.size_flags_vertical = Control.SIZE_SHRINK_CENTER; foot.add_child(name_)
	title.add_theme_font_override("font", hand); title.add_theme_font_size_override("font_size", 17); title.add_theme_color_override("font_color", Color("b89c6c")); title.size_flags_vertical = Control.SIZE_SHRINK_CENTER; foot.add_child(title)
	words.add_theme_font_override("font", hand); words.add_theme_color_override("font_color", Color("f6ecd8")); words.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); words.add_theme_constant_override("shadow_offset_y", 2); words.add_theme_constant_override("line_spacing", 0); words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; words.clip_text = true; words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; words.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING; card.add_child(words)
	more.text = "E  ◆"; Frame.title(more, 20, Color("ffd98a")); card.add_child(more); add_child(list)
	for n in [back, ring, portrait, foot, card, list, shade]: n.mouse_filter = MOUSE_FILTER_IGNORE
	view.own_world_3d = true; view.size = Vector2i(192, 192); view.msaa_3d = Viewport.MSAA_4X; view.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(view); portrait.texture = view.get_texture(); _studio(); visibility_changed.connect(_seen)

func _pic(n: String, s: Vector2) -> TextureRect: var t := TextureRect.new(); t.texture = Frame.art(n); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.size = s; return t
func _studio() -> void:      # a lamp before him, the evening behind him
	var e := WorldEnvironment.new(); var v := Environment.new(); v.background_mode = Environment.BG_COLOR; v.background_color = Color("2a2430"); v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_color = Color("8f93a8"); v.ambient_light_energy = 0.55; v.tonemap_mode = Environment.TONE_MAPPER_AGX; v.tonemap_exposure = 1.35; e.environment = v; view.add_child(e)
	for q in [[Vector3(-28, 38, 0), Color("ffdcae"), 2.1], [Vector3(-18, -148, 0), Color("ff9a4c"), 2.0], [Vector3(-10, -60, 0), Color("7fa8e8"), 0.7]]: var l := DirectionalLight3D.new(); l.rotation_degrees = q[0]; l.light_color = q[1]; l.light_energy = q[2]; view.add_child(l)
	eye.fov = 24; view.add_child(eye); eye.current = true

## Somebody says this. of: his body on the map, whose like is set before the lamp; without one only his name is shown. by: said in passing, smaller and higher, for the game goes on.
func show_(who: String, what: String, text: String, of: Actor = null, by := false) -> void:
	text = Names.of(text); who = Names.of(who); what = Names.of(what)
	var same := visible and name_.text == who and passing == by; passing = by; name_.text = who; title.text = what; words.text = text; title.visible = what != ""; more.visible = not by; shade.visible = not by
	_face(of); shown = 0.0; words.visible_characters = 0; pace = FAST; paced = false; goal = _need(text)
	if not same: life = 0.0; now_ = goal * Vector2(0.9, 1.0)
	visible = true; on = not by; _fit(); _place()

## How large the window must be for this: a short word gets a small one, a long tale a wide and high one. Sets the letters too.
func _need(t: String) -> Vector2:
	var n := LETTER; var most := WIDE.y - 128.0; var one := hand.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, n).x; var room := one + 8.0
	if one > most: room = most
	elif one > 900.0: room = maxf(one * 0.56, 760.0)      # two full lines rather than one long
	var tall := func(m: int) -> float: return hand.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, room, m).y
	while n > 20 and tall.call(n) > hand.get_height(n) * MOST + 2.0: n -= 1
	words.add_theme_font_size_override("font_size", n)
	var least := maxf(WIDE.x, name_.get_minimum_size().x + (title.get_minimum_size().x + 14.0 if title.visible else 0.0) + FACE + 26.0 + 62.0 + 150.0)
	words.size = Vector2(maxf(room, least - 128.0), tall.call(n) + 6.0); return Vector2(clampf(room + 128.0, least, WIDE.y), words.size.y + HEAD + FOOT + 62.0)
func _fit() -> void:      # everything in its place in a window of this size
	var low := now_.y - FOOT; card.size = now_; back.size = now_; words.position = Vector2(64, HEAD + (now_.y - goal.y) * 0.5); line.position = Vector2(60, low - 45); line.size = Vector2(now_.x - 120, 10)
	portrait.position = Vector2(62, low - FACE / 2); ring.position = portrait.position + portrait.size / 2 - ring.size / 2; foot.position = Vector2(62.0 + (FACE + 26.0 if portrait.visible else 0.0), low - 20); more.position = Vector2(now_.x - 112, low - 16)

func typing() -> bool: return visible and shown < words.text.length()
static func _cost(c: String) -> float: return 9.0 if c in ".!?…" else 4.0 if c in ",;:" else 1.0      # so many letters' time
func _beats() -> float:
	var n := 0.0; for c in words.text: n += _cost(c)
	return n
func finish() -> void: shown = 9999.0; words.visible_characters = -1

func _face(of: Actor) -> void:
	portrait.visible = of != null; ring.visible = of != null
	if doll: doll.visible = false; doll.process_mode = Node.PROCESS_MODE_DISABLED
	doll = null; if of == null: return
	var k := of.get_instance_id()
	if not dolls.has(k):
		if dolls.size() > 2: var old = dolls.keys().filter(func(q): return dolls[q].id != "cai")[0]; dolls[old].queue_free(); dolls.erase(old)
		var a := Actor.make(of.id, of.variant, of.looks); view.add_child(a); a.size = of.size; a.skel.scale = of.skel.scale; dolls[k] = a
	doll = dolls[k]; doll.visible = true; doll.process_mode = Node.PROCESS_MODE_INHERIT; doll.rotation.y = 0.28; doll.hold("talk"); _dress(); at_ = Vector3.ZERO
func _dress() -> void:      # Cai as he goes now, but for what would hide his face
	if doll.id != "cai" or bag == null: return
	for p in ["giap", "khien", "choang"]:
		var t := bag.at(p); var k := "%s:%d" % [t.get("id", ""), t.get("forge", 0)]; if doll.get_meta(p, ":0") == k: continue
		doll.set_meta(p, k)
		if t.is_empty(): Gear.off(doll, p)
		else: Gear.put(doll, t.id, Items.glow(t.forge))

func _exit_tree() -> void: on = false
func _seen() -> void:
	on = visible and not passing
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if visible and doll else SubViewport.UPDATE_DISABLED
	if not visible: life = 0.0; if doll: doll.process_mode = Node.PROCESS_MODE_DISABLED
func _place() -> void:
	var s := size if size.x > 0 else Vector2(1600, 900); var k := 1.0 - pow(1.0 - clampf(life / 0.34, 0.0, 1.0), 3.0); var z := minf(1.0, s.x / 1390.0) * (0.72 if passing else 1.0)
	card.scale = Vector2(z, z); card.position = Vector2(s.x / 2 - now_.x * z / 2, s.y - now_.y * z - (188.0 if passing else 34.0) + (1.0 - k) * 46.0); card.modulate.a = k; shade.modulate.a = k
	if not rows.is_empty(): list.position = Vector2(s.x / 2 + WIDE.y * z / 2, s.y - now_.y * z - 34.0 - 14.0); list.scale = Vector2(z, z)

func _process(dt: float) -> void:
	if not visible: return
	life += dt; now_ = now_.lerp(goal, 1.0 - exp(-13.0 * dt)); if now_.distance_to(goal) < 0.5: now_ = goal
	_fit(); _place(); view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if doll else SubViewport.UPDATE_DISABLED
	if shown < words.text.length():      # one letter after another; he draws breath where a sentence ends
		if not paced and is_instance_valid(Sound.me) and Sound.me.mouth.playing and Sound.me.mouth.stream: paced = true; pace = clampf(_beats() / maxf(Sound.me.mouth.stream.get_length() * 0.92, 0.3), 20.0, 70.0)
		var left := dt * pace
		while left > 0.0 and shown < words.text.length():
			var c := words.text[int(shown)]; var cost := _cost(c); var part := minf(left / cost, floorf(shown) + 1.0 - shown + 0.0001); shown += part; left -= part * cost
		words.visible_characters = int(shown) if shown < words.text.length() else -1
	more.modulate.a = 0.0 if typing() or rows else 0.62 + 0.38 * sin(life * 4.5)
	var speaks := typing() or is_instance_valid(Sound.me) and Sound.me.mouth.playing
	if doll:
		if (doll.held == "talk") != speaks: doll.hold("talk" if speaks else "")
		var b := doll.skel.find_bone("head"); var q := doll.skel.global_transform * doll.skel.get_bone_global_pose(b).origin if b >= 0 else Vector3(0, doll.face.position.y, 0); at_ = q if at_ == Vector3.ZERO else at_.lerp(q, 1.0 - exp(-3.0 * dt)); var z := doll.size
		eye.look_at_from_position(at_ + Vector3(0.0, 0.10 * z, 1.02 * z), at_ + Vector3(0, 0.065 * z, 0))
	for i in rows.size():
		var r: Button = rows[i]; var k := 1.0 - pow(1.0 - clampf((life - float(r.get_meta("born")) - i * 0.045) / 0.26, 0.0, 1.0), 3.0); r.modulate.a = k; r.position.x = -r.size.x + (1.0 - k) * 70.0 - (10.0 if r.is_hovered() else 0.0)

## What one may answer: [text, ..., its colour], counted from 1; then is told which.
func offer(l: Array, then := Callable()) -> void:
	for r in rows: r.queue_free()
	rows = []; var wide := 420.0; var high := 46.0
	for i in l.size():
		var b := Button.new(); b.text = String(l[i][0]); b.focus_mode = Control.FOCUS_NONE; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_override("font", hand); b.add_theme_font_size_override("font_size", 22); var col: Color = l[i][2] if l[i].size() > 2 else Color("efe2c8")
		for q in [["normal", "chon"], ["hover", "chon_re"], ["pressed", "chon_re"]]: var f := Frame.of(q[1], 44.0, Vector2(58, 4)); b.add_theme_stylebox_override(q[0], f)
		b.add_theme_color_override("font_color", col); b.add_theme_color_override("font_hover_color", Color("fff4d2")); b.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85)); b.add_theme_constant_override("shadow_offset_y", 1); b.pressed.connect(func(): Sound.flat("nut"); then.call(i)); b.set_meta("born", life + 0.08); b.modulate.a = 0.0; list.add_child(b); rows.append(b)
		var n := Label.new(); n.text = str(i + 1) if i < 9 else "·"; Frame.title(n, 20, Color("ffcf7a")); n.position = Vector2(20, 0); n.size = Vector2(30, high - 6); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; n.mouse_filter = MOUSE_FILTER_IGNORE; b.add_child(n); wide = maxf(wide, b.get_minimum_size().x + 14)
	list.size = Vector2.ZERO
	for i in rows.size(): rows[i].size = Vector2(wide, high - 4); rows[i].position = Vector2(-wide, (i - rows.size()) * high)
